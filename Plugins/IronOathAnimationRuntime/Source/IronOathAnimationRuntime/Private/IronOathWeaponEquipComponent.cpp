#include "IronOathWeaponEquipComponent.h"
#include "IronOathWeaponTraceComponent.h"
#include "Components/SceneComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Actor.h"
#if ENABLE_DRAW_DEBUG && !UE_BUILD_SHIPPING
#include "DrawDebugHelpers.h"
#endif

UIronOathWeaponEquipComponent::UIronOathWeaponEquipComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
}

void UIronOathWeaponEquipComponent::BeginPlay()
{
    Super::BeginPlay();
    if (ActiveWeaponProfile)
    {
        GripInterpSpeed = ActiveWeaponProfile->Profile.GripProfile.GripInterpSpeed;
        HandSocket = ActiveWeaponProfile->Profile.ActiveHandSocket;
        StorageSocket = ActiveWeaponProfile->Profile.StoredSocket;
        StoredWeaponRelativeTransform = ActiveWeaponProfile->Profile.StoredTransform;
    }
    if (bAutoFindComponents) AutoFindEquipmentComponents();
    if (CharacterMesh && ScabbardComponent) AttachScabbardToHip();
}

void UIronOathWeaponEquipComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    const float Target = (GripPhase == EIOWeaponGripPhase::Grip) ? 1.0f :
        (GripPhase == EIOWeaponGripPhase::Contact ? 0.35f : 0.0f);
    GripAlpha = FMath::FInterpTo(GripAlpha, Target, DeltaTime, FMath::Max(GripInterpSpeed, 0.01f));
#if ENABLE_DRAW_DEBUG && !UE_BUILD_SHIPPING
    if (bEnableWeaponDebugDraw && IsValid(CharacterMesh))
    {
        const FVector TextAt = CharacterMesh->GetComponentLocation() + FVector(0, 0, 60);
        const FString DebugText = FString::Printf(TEXT("Weapon: %s | State: %d | Grip: %.2f"),
            *GetActiveProfileName().ToString(), static_cast<int32>(CarryState), GripAlpha);
        DrawDebugString(GetWorld(), TextAt, DebugText, nullptr, FColor::White, 0.0f, true);
        const FTransform Stored = CharacterMesh->GetSocketTransform(GetResolvedStorageSocket());
        const FTransform Active = CharacterMesh->GetSocketTransform(GetResolvedHandSocket());
        DrawDebugCoordinateSystem(GetWorld(), Stored.GetLocation(), Stored.Rotator(), 18.0f, false, 0.0f, 0, 1.0f);
        DrawDebugCoordinateSystem(GetWorld(), Active.GetLocation(), Active.Rotator(), 18.0f, false, 0.0f, 0, 1.0f);
        if (IsValid(WeaponComponent) && ActiveWeaponProfile)
        {
            const FTransform Grip = ActiveWeaponProfile->Profile.GripProfile.PalmGripOffset * WeaponComponent->GetComponentTransform();
            DrawDebugCoordinateSystem(GetWorld(), Grip.GetLocation(), Grip.Rotator(), 12.0f, false, 0.0f, 0, 1.0f);
            if (ActiveWeaponProfile->Profile.bEnableSupportHandIK)
            {
                const FTransform Support = ActiveWeaponProfile->Profile.SupportHandIKTarget * CharacterMesh->GetComponentTransform();
                DrawDebugCoordinateSystem(GetWorld(), Support.GetLocation(), Support.Rotator(), 12.0f, false, 0.0f, 0, 1.0f);
            }
        }
    }
#endif
}

FName UIronOathWeaponEquipComponent::GetResolvedHandSocket() const
{
    return ActiveWeaponProfile ? ActiveWeaponProfile->Profile.ActiveHandSocket : HandSocket;
}

FName UIronOathWeaponEquipComponent::GetResolvedStorageSocket() const
{
    return ActiveWeaponProfile ? ActiveWeaponProfile->Profile.StoredSocket : StorageSocket;
}

FTransform UIronOathWeaponEquipComponent::GetResolvedStoredTransform() const
{
    return ActiveWeaponProfile ? ActiveWeaponProfile->Profile.StoredTransform : StoredWeaponRelativeTransform;
}

FName UIronOathWeaponEquipComponent::GetActiveProfileName() const
{
    return ActiveWeaponProfile ? ActiveWeaponProfile->GetFName() : NAME_None;
}

USceneComponent* UIronOathWeaponEquipComponent::FindTaggedSceneComponent(FName Tag) const
{
    AActor* Owner = GetOwner();
    if (!Owner) return nullptr;
    TArray<USceneComponent*> Components;
    Owner->GetComponents<USceneComponent>(Components);
    for (USceneComponent* Comp : Components)
    {
        if (IsValid(Comp) && Comp->ComponentHasTag(Tag)) return Comp;
    }
    return nullptr;
}

bool UIronOathWeaponEquipComponent::AutoFindEquipmentComponents()
{
    AActor* Owner = GetOwner();
    if (!Owner) return false;
    if (!CharacterMesh)
    {
        TArray<USkeletalMeshComponent*> Meshes;
        Owner->GetComponents<USkeletalMeshComponent>(Meshes);
        for (USkeletalMeshComponent* Mesh : Meshes)
        {
            if (IsValid(Mesh) && Mesh->DoesSocketExist(GetResolvedHandSocket()) && Mesh->DoesSocketExist(GetResolvedStorageSocket()))
            { CharacterMesh = Mesh; break; }
        }
    }
    if (!WeaponComponent)
    {
        const FName Tag = ActiveWeaponProfile && !ActiveWeaponProfile->Profile.WeaponId.IsNone()
            ? ActiveWeaponProfile->Profile.WeaponId : WeaponComponentTag;
        WeaponComponent = FindTaggedSceneComponent(Tag);
        if (!WeaponComponent) WeaponComponent = FindTaggedSceneComponent(WeaponComponentTag);
    }
    if (!ScabbardComponent)
    {
        const FName HolderTag = ActiveWeaponProfile ? ActiveWeaponProfile->Profile.HolderComponentTag : ScabbardComponentTag;
        ScabbardComponent = FindTaggedSceneComponent(HolderTag.IsNone() ? ScabbardComponentTag : HolderTag);
    }
    return IsValid(CharacterMesh) && IsValid(WeaponComponent) && IsValid(ScabbardComponent);
}

void UIronOathWeaponEquipComponent::ConfigureEquipment(USkeletalMeshComponent* InCharacterMesh, USceneComponent* InWeapon, USceneComponent* InScabbard)
{
    CharacterMesh = InCharacterMesh; WeaponComponent = InWeapon; ScabbardComponent = InScabbard;
}

void UIronOathWeaponEquipComponent::SetCarryState(EIronOathWeaponCarryState NewState)
{
    if (CarryState == NewState) return;
    CarryState = NewState;
    OnCarryStateChanged.Broadcast(CarryState);
}

void UIronOathWeaponEquipComponent::SetGripPhase(EIOWeaponGripPhase NewPhase)
{
    GripPhase = NewPhase;
}

void UIronOathWeaponEquipComponent::DispatchWeaponNotify(FName EventName)
{
    if (EventName == TEXT("GripContact")) SetGripPhase(EIOWeaponGripPhase::Contact);
    else if (EventName == TEXT("GripClosed")) SetGripPhase(EIOWeaponGripPhase::Grip);
    else if (EventName == TEXT("GripRelease")) SetGripPhase(EIOWeaponGripPhase::Release);
    OnWeaponNotifyEvent.Broadcast(EventName, GripAlpha);
}

bool UIronOathWeaponEquipComponent::AttachScabbardToHip()
{
    if (!IsValid(CharacterMesh) || !IsValid(ScabbardComponent)) return false;
    const FName HolderSocket = ActiveWeaponProfile ? ActiveWeaponProfile->Profile.HolderSocket : GetResolvedStorageSocket();
    if (!CharacterMesh->DoesSocketExist(HolderSocket)) return false;
    if (!ScabbardComponent->AttachToComponent(CharacterMesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale, HolderSocket)) return false;
    const FTransform HolderTransform = ActiveWeaponProfile ? ActiveWeaponProfile->Profile.HolderTransform : ScabbardRelativeTransform;
    ScabbardComponent->SetRelativeTransform(HolderTransform);
    return true;
}

bool UIronOathWeaponEquipComponent::AttachWeaponToHand()
{
    if (!IsValid(CharacterMesh) || !IsValid(WeaponComponent) || !CharacterMesh->DoesSocketExist(GetResolvedHandSocket())) return false;
    if (!WeaponComponent->AttachToComponent(CharacterMesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale, GetResolvedHandSocket())) return false;
    if (ActiveWeaponProfile) WeaponComponent->SetRelativeTransform(ActiveWeaponProfile->Profile.HandGripTransform);
    SetCarryState(EIronOathWeaponCarryState::InHand);
    if (AActor* Owner = GetOwner())
    {
        if (UIronOathWeaponTraceComponent* Trace = Owner->FindComponentByClass<UIronOathWeaponTraceComponent>())
            Trace->SetWeaponSource(WeaponComponent, TEXT("Trace_Base"), TEXT("Trace_Tip"));
    }
    return true;
}

bool UIronOathWeaponEquipComponent::AttachWeaponToStorage()
{
    if (!IsValid(CharacterMesh) || !IsValid(WeaponComponent) || !CharacterMesh->DoesSocketExist(GetResolvedStorageSocket())) return false;
    if (AActor* Owner = GetOwner())
    {
        if (UIronOathWeaponTraceComponent* Trace = Owner->FindComponentByClass<UIronOathWeaponTraceComponent>())
        { Trace->EndWeaponTrace(); Trace->ClearWeaponSource(); }
    }
    if (!WeaponComponent->AttachToComponent(CharacterMesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale, GetResolvedStorageSocket())) return false;
    WeaponComponent->SetRelativeTransform(GetResolvedStoredTransform());
    SetGripPhase(EIOWeaponGripPhase::Open);
    SetCarryState(EIronOathWeaponCarryState::Stored);
    return true;
}

bool UIronOathWeaponEquipComponent::BeginDraw()
{
    if (!AutoFindEquipmentComponents()) return false;
    if (CarryState != EIronOathWeaponCarryState::Stored) return false;
    SetGripPhase(EIOWeaponGripPhase::Contact);
    SetCarryState(EIronOathWeaponCarryState::Drawing);
    return true;
}

bool UIronOathWeaponEquipComponent::BeginSheath()
{
    if (!AutoFindEquipmentComponents()) return false;
    if (CarryState != EIronOathWeaponCarryState::InHand) return false;
    SetGripPhase(EIOWeaponGripPhase::Release);
    SetCarryState(EIronOathWeaponCarryState::Sheathing);
    return true;
}
