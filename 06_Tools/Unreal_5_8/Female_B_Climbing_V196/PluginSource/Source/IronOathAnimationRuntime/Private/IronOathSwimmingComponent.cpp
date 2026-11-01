#include "IronOathSwimmingComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PhysicsVolume.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Net/UnrealNetwork.h"

UIronOathSwimmingComponent::UIronOathSwimmingComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    SetIsReplicatedByDefault(true);
}

void UIronOathSwimmingComponent::BeginPlay()
{
    Super::BeginPlay();
    CharacterOwner = Cast<ACharacter>(GetOwner());
    CacheMovementDefaults();
}

void UIronOathSwimmingComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    RestoreMovementDefaults();
    Super::EndPlay(EndPlayReason);
}

void UIronOathSwimmingComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UIronOathSwimmingComponent, bIsSwimming);
    DOREPLIFETIME(UIronOathSwimmingComponent, bIsUnderwater);
    DOREPLIFETIME(UIronOathSwimmingComponent, bIsSurfaceSwimming);
    DOREPLIFETIME(UIronOathSwimmingComponent, bHasWaterSurface);
    DOREPLIFETIME(UIronOathSwimmingComponent, WaterSurfaceZ);
    DOREPLIFETIME(UIronOathSwimmingComponent, HeadDepthCm);
    DOREPLIFETIME(UIronOathSwimmingComponent, CurrentSwimState);
}

void UIronOathSwimmingComponent::CacheMovementDefaults()
{
    if (!CharacterOwner) CharacterOwner = Cast<ACharacter>(GetOwner());
    UCharacterMovementComponent* Move = CharacterOwner ? CharacterOwner->GetCharacterMovement() : nullptr;
    if (!Move || bHadMovementDefaults) return;
    OriginalMaxSwimSpeed = Move->MaxSwimSpeed;
    OriginalBrakingDecelerationSwimming = Move->BrakingDecelerationSwimming;
    OriginalBuoyancy = Move->Buoyancy;
    bHadMovementDefaults = true;
}

void UIronOathSwimmingComponent::RestoreMovementDefaults()
{
    if (!bHadMovementDefaults || !CharacterOwner) return;
    if (UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement())
    {
        Move->MaxSwimSpeed = OriginalMaxSwimSpeed;
        Move->BrakingDecelerationSwimming = OriginalBrakingDecelerationSwimming;
        Move->Buoyancy = OriginalBuoyancy;
    }
}

float UIronOathSwimmingComponent::ResolveHeadWorldZ() const
{
    if (!CharacterOwner) return 0.f;
    if (USkeletalMeshComponent* Mesh = CharacterOwner->GetMesh())
    {
        if (Mesh->GetBoneIndex(HeadBoneName) != INDEX_NONE) return Mesh->GetBoneLocation(HeadBoneName).Z;
    }
    const float HalfHeight = CharacterOwner->GetCapsuleComponent() ? CharacterOwner->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 88.f;
    return CharacterOwner->GetActorLocation().Z + HalfHeight * 0.72f;
}

void UIronOathSwimmingComponent::UpdateWaterSurface()
{
    if (!CharacterOwner) return;
    if (bExternalSurfaceOverride)
    {
        bHasWaterSurface = true;
        WaterSurfaceZ = ExternalSurfaceZ;
        return;
    }

    bHasWaterSurface = false;
    if (!bAutoInferSurfaceFromPhysicsVolume) return;
    if (APhysicsVolume* Volume = CharacterOwner->GetPhysicsVolume())
    {
        if (Volume->bWaterVolume)
        {
            const FBox Bounds = Volume->GetComponentsBoundingBox(true);
            if (Bounds.IsValid)
            {
                bHasWaterSurface = true;
                WaterSurfaceZ = Bounds.Max.Z;
            }
        }
    }
}

void UIronOathSwimmingComponent::ApplyMovementTuning()
{
    if (!CharacterOwner || !bAutoTuneCharacterMovement) return;
    UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement();
    if (!Move) return;
    if (!bIsSwimming)
    {
        if (bMovementTuningApplied)
        {
            RestoreMovementDefaults();
            bMovementTuningApplied = false;
        }
        return;
    }
    const float BaseSpeed = bIsUnderwater ? UnderwaterSwimSpeed : SurfaceSwimSpeed;
    Move->MaxSwimSpeed = (bAllowFastSwim && bFastSwimRequested) ? FMath::Max(BaseSpeed, FastSwimSpeed) : BaseSpeed;
    Move->BrakingDecelerationSwimming = SwimmingBrakingDeceleration;
    Move->Buoyancy = bIsUnderwater ? UnderwaterBuoyancy : SurfaceBuoyancy;
    bMovementTuningApplied = true;
}

void UIronOathSwimmingComponent::ResolveSwimState(float DeltaTime)
{
    if (!CharacterOwner) return;
    UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement();
    if (!Move) return;

    const FVector Velocity = CharacterOwner->GetVelocity();
    SwimSpeed = Velocity.Size();
    SwimVerticalSpeed = Velocity.Z;
    const FVector Local = CharacterOwner->GetActorTransform().InverseTransformVectorNoScale(Velocity);
    SwimDirection = FVector2D(Local.X, Local.Y).SizeSquared() > 1.f ? FMath::RadiansToDegrees(FMath::Atan2(Local.Y, Local.X)) : 0.f;
    const float Horizontal = FVector(Velocity.X, Velocity.Y, 0.f).Size();
    SwimPitch = FMath::RadiansToDegrees(FMath::Atan2(Velocity.Z, FMath::Max(1.f, Horizontal)));

    const bool bSimulatedProxy = GetOwner() && GetOwner()->GetLocalRole() == ROLE_SimulatedProxy;
    if (bSimulatedProxy)
    {
        bIsSwimming = Move->IsSwimming();
        if (!bIsSwimming)
        {
            bIsUnderwater = false;
            bIsSurfaceSwimming = false;
            CurrentSwimState = EIronOathSwimState::Dry;
        }
        SwimLayerAlpha = FMath::FInterpTo(SwimLayerAlpha, bIsSwimming ? 1.f : 0.f, DeltaTime, SwimStateInterpSpeed);
        return;
    }

    bIsSwimming = Move->IsSwimming();
    UpdateWaterSurface();
    HeadDepthCm = bHasWaterSurface ? (WaterSurfaceZ - ResolveHeadWorldZ()) : 0.f;

    if (!bIsSwimming)
    {
        bIsUnderwater = false;
        bIsSurfaceSwimming = false;
        CurrentSwimState = EIronOathSwimState::Dry;
        SwimLayerAlpha = FMath::FInterpTo(SwimLayerAlpha, 0.f, DeltaTime, SwimStateInterpSpeed);
        return;
    }

    if (bHasWaterSurface)
    {
        if (!bIsUnderwater && HeadDepthCm >= UnderwaterEnterHeadDepth) bIsUnderwater = true;
        else if (bIsUnderwater && HeadDepthCm <= SurfaceReturnHeadDepth) bIsUnderwater = false;
    }
    else
    {
        bIsUnderwater = bAllowDive && bDiveRequested;
    }
    bIsSurfaceSwimming = !bIsUnderwater;

    const float MoveThreshold = 20.f;
    if (bIsUnderwater)
    {
        if (SwimVerticalSpeed > 80.f) CurrentSwimState = EIronOathSwimState::Ascending;
        else if (SwimVerticalSpeed < -80.f) CurrentSwimState = EIronOathSwimState::Descending;
        else CurrentSwimState = SwimSpeed > MoveThreshold ? EIronOathSwimState::UnderwaterMove : EIronOathSwimState::UnderwaterIdle;
    }
    else
    {
        if (bAllowDive && bDiveRequested) CurrentSwimState = EIronOathSwimState::DiveTransition;
        else CurrentSwimState = Horizontal > MoveThreshold ? EIronOathSwimState::SurfaceMove : EIronOathSwimState::SurfaceIdle;
    }
    SwimLayerAlpha = FMath::FInterpTo(SwimLayerAlpha, 1.f, DeltaTime, SwimStateInterpSpeed);
}

void UIronOathSwimmingComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (!CharacterOwner) CharacterOwner = Cast<ACharacter>(GetOwner());
    if (!CharacterOwner) return;
    CacheMovementDefaults();

    PreviousState = CurrentSwimState;
    ResolveSwimState(DeltaTime);
    ApplyMovementTuning();

    if (bIsSwimming && bAllowDive && bDiveRequested && CharacterOwner->IsLocallyControlled())
    {
        CharacterOwner->AddMovementInput(FVector::DownVector, FMath::Clamp(DiveAutoInputScale, 0.f, 1.f));
    }
    if (PreviousState != CurrentSwimState) OnSwimStateChanged.Broadcast(PreviousState, CurrentSwimState);
}

void UIronOathSwimmingComponent::SetExternalWaterSurface(float InSurfaceZ, bool bValid)
{
    bExternalSurfaceOverride = bValid;
    ExternalSurfaceZ = InSurfaceZ;
    if (GetOwner() && !GetOwner()->HasAuthority()) ServerSetExternalWaterSurface(InSurfaceZ, bValid);
}

void UIronOathSwimmingComponent::ClearExternalWaterSurface()
{
    SetExternalWaterSurface(0.f, false);
}

void UIronOathSwimmingComponent::ServerSetExternalWaterSurface_Implementation(float InSurfaceZ, bool bValid)
{
    bExternalSurfaceOverride = bValid;
    ExternalSurfaceZ = InSurfaceZ;
}

void UIronOathSwimmingComponent::SetDiveRequested(bool bRequested)
{
    bDiveRequested = bAllowDive && bRequested;
    if (GetOwner() && !GetOwner()->HasAuthority()) ServerSetDiveRequested(bDiveRequested);
}

void UIronOathSwimmingComponent::ServerSetDiveRequested_Implementation(bool bRequested)
{
    bDiveRequested = bAllowDive && bRequested;
}

void UIronOathSwimmingComponent::SetFastSwimRequested(bool bRequested)
{
    bFastSwimRequested = bAllowFastSwim && bRequested;
    if (GetOwner() && !GetOwner()->HasAuthority()) ServerSetFastSwimRequested(bFastSwimRequested);
}

void UIronOathSwimmingComponent::ServerSetFastSwimRequested_Implementation(bool bRequested)
{
    bFastSwimRequested = bAllowFastSwim && bRequested;
}

void UIronOathSwimmingComponent::AddSwimVerticalInput(float ScaleValue)
{
    if (!CharacterOwner || !bIsSwimming) return;
    CharacterOwner->AddMovementInput(FVector::UpVector, FMath::Clamp(ScaleValue, -1.f, 1.f));
}

void UIronOathSwimmingComponent::ResetSwimmingState()
{
    bDiveRequested = false;
    bFastSwimRequested = false;
    bIsUnderwater = false;
    bIsSurfaceSwimming = false;
    bIsSwimming = false;
    CurrentSwimState = EIronOathSwimState::Dry;
    SwimLayerAlpha = 0.f;
    if (bMovementTuningApplied)
    {
        RestoreMovementDefaults();
        bMovementTuningApplied = false;
    }
}
