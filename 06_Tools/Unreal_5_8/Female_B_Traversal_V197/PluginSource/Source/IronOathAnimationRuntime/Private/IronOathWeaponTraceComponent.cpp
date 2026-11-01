#include "IronOathWeaponTraceComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "DrawDebugHelpers.h"

UIronOathWeaponTraceComponent::UIronOathWeaponTraceComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.bStartWithTickEnabled = true;
}

void UIronOathWeaponTraceComponent::BeginPlay()
{
    Super::BeginPlay();
    if (bAutoFindWeaponSource && !HasValidTraceSource()) AutoFindTraceSource();
}

bool UIronOathWeaponTraceComponent::CanRunAuthoritativeTrace() const
{
    const AActor* Owner = GetOwner();
    return Owner && (!bAuthorityOnly || Owner->HasAuthority());
}

bool UIronOathWeaponTraceComponent::HasValidTraceSource() const
{
    return IsValid(WeaponSourceComponent) && WeaponSourceComponent->DoesSocketExist(TraceBaseSocket) && WeaponSourceComponent->DoesSocketExist(TraceTipSocket);
}

bool UIronOathWeaponTraceComponent::SetWeaponSource(USceneComponent* NewSource, FName NewBaseSocket, FName NewTipSocket)
{
    if (!IsValid(NewSource)) return false;
    TraceBaseSocket = NewBaseSocket;
    TraceTipSocket = NewTipSocket;
    if (!NewSource->DoesSocketExist(TraceBaseSocket) || !NewSource->DoesSocketExist(TraceTipSocket)) return false;
    WeaponSourceComponent = NewSource;
    bHasPreviousSample = false;
    return true;
}

void UIronOathWeaponTraceComponent::ClearWeaponSource()
{
    EndWeaponTrace();
    WeaponSourceComponent = nullptr;
    bHasPreviousSample = false;
}

bool UIronOathWeaponTraceComponent::AutoFindTraceSource()
{
    AActor* Owner = GetOwner();
    if (!Owner) return false;

    auto TryActor = [this](AActor* Actor)->bool
    {
        if (!Actor) return false;
        TArray<USceneComponent*> Components;
        Actor->GetComponents<USceneComponent>(Components);
        USceneComponent* Fallback = nullptr;
        for (USceneComponent* Comp : Components)
        {
            if (!IsValid(Comp) || !Comp->DoesSocketExist(TraceBaseSocket) || !Comp->DoesSocketExist(TraceTipSocket)) continue;
            if (Comp->ComponentHasTag(TEXT("IronOathWeaponTraceSource"))) { WeaponSourceComponent = Comp; return true; }
            if (!Fallback) Fallback = Comp;
        }
        if (Fallback) { WeaponSourceComponent = Fallback; return true; }
        return false;
    };

    if (TryActor(Owner)) return true;
    TArray<AActor*> Attached;
    Owner->GetAttachedActors(Attached, true, true);
    for (AActor* A : Attached) if (TryActor(A)) return true;
    return false;
}

void UIronOathWeaponTraceComponent::ConfigureForGripMode(EIronOathHandGripMode GripMode)
{
    switch (GripMode)
    {
        case EIronOathHandGripMode::Knife: TraceRadius=3.0f; BladeSamples=4; break;
        case EIronOathHandGripMode::Sword: TraceRadius=4.5f; BladeSamples=5; break;
        case EIronOathHandGripMode::Axe: TraceRadius=6.0f; BladeSamples=5; break;
        case EIronOathHandGripMode::Pickaxe: TraceRadius=5.0f; BladeSamples=5; break;
        case EIronOathHandGripMode::Spear: TraceRadius=3.5f; BladeSamples=6; break;
        default: TraceRadius=4.0f; BladeSamples=5; break;
    }
}

bool UIronOathWeaponTraceComponent::ResolveCurrentEndpoints(FVector& OutBaseWS, FVector& OutTipWS) const
{
    if (!HasValidTraceSource()) return false;
    OutBaseWS = WeaponSourceComponent->GetSocketLocation(TraceBaseSocket);
    OutTipWS = WeaponSourceComponent->GetSocketLocation(TraceTipSocket);
    return true;
}

void UIronOathWeaponTraceComponent::ResetHitRegistry()
{
    HitActorsThisSwing.Reset();
    UniqueHitCount = 0;
}

bool UIronOathWeaponTraceComponent::BeginWeaponTrace()
{
    if (bTraceActive) return true;
    if (!HasValidTraceSource() && bAutoFindWeaponSource) AutoFindTraceSource();
    if (!HasValidTraceSource()) return false;
    if (!CanRunAuthoritativeTrace()) return false;

    ResetHitRegistry();
    ++SwingSerial;
    bTraceActive = true;
    bHasPreviousSample = ResolveCurrentEndpoints(PreviousBaseWS, PreviousTipWS);
    OnSwingStarted.Broadcast(SwingSerial);
    return true;
}

void UIronOathWeaponTraceComponent::EndWeaponTrace()
{
    if (!bTraceActive) return;
    bTraceActive = false;
    bHasPreviousSample = false;
    OnSwingEnded.Broadcast(SwingSerial);
}

bool UIronOathWeaponTraceComponent::IsValidNewHit(const FHitResult& Hit) const
{
    AActor* HitActor = Hit.GetActor();
    if (!IsValid(HitActor) || HitActor == GetOwner()) return false;
    if (WeaponSourceComponent && HitActor == WeaponSourceComponent->GetOwner()) return false;
    return !HitActorsThisSwing.Contains(TWeakObjectPtr<AActor>(HitActor));
}

void UIronOathWeaponTraceComponent::PerformSweptTrace(const FVector& CurrentBaseWS, const FVector& CurrentTipWS)
{
    UWorld* World = GetWorld();
    AActor* Owner = GetOwner();
    if (!World || !Owner) return;

    const int32 Samples = FMath::Clamp(BladeSamples, 2, 12);
    const float Radius = FMath::Clamp(TraceRadius, 0.5f, 30.f);
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathWeaponTrace), false, Owner);
    Params.bReturnPhysicalMaterial = true;
    if (WeaponSourceComponent && WeaponSourceComponent->GetOwner()) Params.AddIgnoredActor(WeaponSourceComponent->GetOwner());
    const FCollisionShape Shape = FCollisionShape::MakeSphere(Radius);

    for (int32 Index=0; Index<Samples; ++Index)
    {
        const float Alpha = Samples <= 1 ? 0.f : static_cast<float>(Index)/static_cast<float>(Samples-1);
        const FVector Start = FMath::Lerp(PreviousBaseWS, PreviousTipWS, Alpha);
        const FVector End = FMath::Lerp(CurrentBaseWS, CurrentTipWS, Alpha);
        TArray<FHitResult> Hits;
        World->SweepMultiByChannel(Hits, Start, End, FQuat::Identity, TraceChannel, Shape, Params);

        if (bDebugDraw)
        {
            DrawDebugLine(World, Start, End, FColor::Cyan, false, DebugDrawTime, 0, 1.2f);
            DrawDebugSphere(World, End, Radius, 10, FColor::Yellow, false, DebugDrawTime);
        }

        for (const FHitResult& Hit : Hits)
        {
            if (!IsValidNewHit(Hit)) continue;
            AActor* HitActor = Hit.GetActor();
            HitActorsThisSwing.Add(TWeakObjectPtr<AActor>(HitActor));
            ++UniqueHitCount;
            OnWeaponTraceHit.Broadcast(HitActor, Hit);
        }
    }
}

void UIronOathWeaponTraceComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (!bTraceActive || !CanRunAuthoritativeTrace()) return;

    FVector CurrentBase, CurrentTip;
    if (!ResolveCurrentEndpoints(CurrentBase, CurrentTip)) { EndWeaponTrace(); return; }
    if (!bHasPreviousSample)
    {
        PreviousBaseWS=CurrentBase; PreviousTipWS=CurrentTip; bHasPreviousSample=true; return;
    }
    PerformSweptTrace(CurrentBase, CurrentTip);
    PreviousBaseWS=CurrentBase;
    PreviousTipWS=CurrentTip;
}
