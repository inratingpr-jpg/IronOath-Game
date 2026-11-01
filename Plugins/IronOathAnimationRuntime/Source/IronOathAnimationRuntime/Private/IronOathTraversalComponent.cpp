#include "IronOathTraversalComponent.h"
#include "IronOathClimbingComponent.h"
#include "IronOathCombatComboComponent.h"
#include "IronOathFallDamageComponent.h"
#include "IronOathHealthDefenseComponent.h"
#include "IronOathHitReactionComponent.h"
#include "IronOathLedgeComponent.h"
#include "IronOathSwimmingComponent.h"
#include "IronOathAgilityComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "Net/UnrealNetwork.h"

UIronOathTraversalComponent::UIronOathTraversalComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    SetIsReplicatedByDefault(true);
}

void UIronOathTraversalComponent::BeginPlay()
{
    Super::BeginPlay();
    CharacterOwner = Cast<ACharacter>(GetOwner());
}

void UIronOathTraversalComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (bIsTraversing) RestoreMovement(false);
    Super::EndPlay(EndPlayReason);
}

void UIronOathTraversalComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UIronOathTraversalComponent, bIsTraversing);
    DOREPLIFETIME(UIronOathTraversalComponent, CurrentTraversalType);
    DOREPLIFETIME(UIronOathTraversalComponent, CurrentTraversalState);
    DOREPLIFETIME(UIronOathTraversalComponent, ObstacleHeightCm);
    DOREPLIFETIME(UIronOathTraversalComponent, ObstacleDepthCm);
    DOREPLIFETIME(UIronOathTraversalComponent, TraversalTopTargetWS);
    DOREPLIFETIME(UIronOathTraversalComponent, TraversalEndTargetWS);
    DOREPLIFETIME(UIronOathTraversalComponent, TraversalTargetRotation);
    DOREPLIFETIME(UIronOathTraversalComponent, TraversalProgress01);
}

bool UIronOathTraversalComponent::CanStartTraversal() const
{
    if (!CharacterOwner || bIsTraversing) return false;
    if (const UIronOathHealthDefenseComponent* H = CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>()) if (!H->IsAlive()) return false;
    if (const UIronOathHitReactionComponent* R = CharacterOwner->FindComponentByClass<UIronOathHitReactionComponent>()) if (R->bInRagdoll || R->bRecoveryInProgress) return false;
    if (const UIronOathClimbingComponent* C = CharacterOwner->FindComponentByClass<UIronOathClimbingComponent>()) if (C->bIsClimbing) return false;
    if (const UIronOathSwimmingComponent* S = CharacterOwner->FindComponentByClass<UIronOathSwimmingComponent>()) if (S->bIsSwimming) return false;
    if (const UIronOathAgilityComponent* A = CharacterOwner->FindComponentByClass<UIronOathAgilityComponent>()) if (A->bAgilityActive) return false;
    if (const UIronOathLedgeComponent* L = CharacterOwner->FindComponentByClass<UIronOathLedgeComponent>()) if (L->bLedgeActive) return false;
    if (const UIronOathFallDamageComponent* F = CharacterOwner->FindComponentByClass<UIronOathFallDamageComponent>()) if (F->bLandingReactionActive) return false;
    const UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement();
    if (!M) return false;
    if (M->IsFalling() && (!bAllowAirMantle || M->Velocity.Z < -AirMantleMaxDownSpeed)) return false;
    return M->IsMovingOnGround() || M->IsFalling();
}

bool UIronOathTraversalComponent::TryTraversal()
{
    if (!CanStartTraversal()) return false;
    FIronOathTraversalCandidate Candidate;
    if (!DetectTraversal(Candidate)) return false;
    if (GetOwnerRole() != ROLE_Authority)
    {
        ServerTryTraversal();
        return true;
    }
    return StartTraversalServer(Candidate);
}

void UIronOathTraversalComponent::ServerTryTraversal_Implementation()
{
    if (!CanStartTraversal()) return;
    FIronOathTraversalCandidate Candidate;
    if (DetectTraversal(Candidate)) StartTraversalServer(Candidate);
}

bool UIronOathTraversalComponent::DetectTraversal(FIronOathTraversalCandidate& OutCandidate) const
{
    OutCandidate = FIronOathTraversalCandidate();
    if (!CharacterOwner || !GetWorld()) return false;
    const UCapsuleComponent* Capsule = CharacterOwner->GetCapsuleComponent();
    const UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement();
    if (!Capsule || !Move) return false;

    FVector Forward = CharacterOwner->GetActorForwardVector(); Forward.Z = 0.f; Forward.Normalize();
    const FVector Right = FVector::CrossProduct(FVector::UpVector, Forward).GetSafeNormal();
    const FVector ActorLocation = CharacterOwner->GetActorLocation();
    const float HalfHeight = Capsule->GetScaledCapsuleHalfHeight();
    const float FeetZ = ActorLocation.Z - HalfHeight;

    // Probe at just above the minimum traversable height so tall walls are also detected.
    const float ProbeZ = FeetZ + MinObstacleHeight + ForwardProbeRadius + 4.f;
    const FVector FrontStart(ActorLocation.X, ActorLocation.Y, ProbeZ);
    const FVector FrontEnd = FrontStart + Forward * DetectionDistance;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathTraversalFront), false, CharacterOwner);
    Params.AddIgnoredActor(CharacterOwner);
    FHitResult FrontHit;
    if (!GetWorld()->SweepSingleByChannel(FrontHit, FrontStart, FrontEnd, FQuat::Identity, TraceChannel,
        FCollisionShape::MakeSphere(ForwardProbeRadius), Params) || !FrontHit.bBlockingHit) return false;

    // Reject floor/ramps. We need a mostly vertical obstacle face.
    const FVector WallNormal = FrontHit.ImpactNormal.GetSafeNormal();
    if (FMath::Abs(FVector::DotProduct(WallNormal, FVector::UpVector)) > 0.45f) return false;

    // Top trace slightly inside the obstacle footprint, from safely above max climb height downward.
    const FVector TopProbeXY = FrontHit.ImpactPoint + Forward * (ForwardProbeRadius + 8.f);
    const FVector TopStart(TopProbeXY.X, TopProbeXY.Y, FeetZ + ClimbOverMaxHeight + 90.f);
    const FVector TopEnd(TopProbeXY.X, TopProbeXY.Y, FeetZ + MinObstacleHeight - 10.f);
    FHitResult TopHit;
    if (!GetWorld()->LineTraceSingleByChannel(TopHit, TopStart, TopEnd, TraceChannel, Params) || !TopHit.bBlockingHit) return false;
    const float TopSlope = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(TopHit.ImpactNormal.GetSafeNormal(), FVector::UpVector), -1.f, 1.f)));
    if (TopSlope > MaxTopSlopeDegrees) return false;

    const float Height = TopHit.ImpactPoint.Z - FeetZ;
    if (Height < MinObstacleHeight || Height > ClimbOverMaxHeight) return false;

    float Depth = 0.f; FVector FarEdge = TopHit.ImpactPoint;
    const bool bHasFarEdge = FindObstacleFarEdge(Forward, Right, TopHit.ImpactPoint, Depth, FarEdge);
    const float HorizontalSpeed = FVector(Move->Velocity.X, Move->Velocity.Y, 0.f).Size();
    const bool bFastEnoughToVault = HorizontalSpeed >= MinVaultSpeed;

    EIronOathTraversalType Type = EIronOathTraversalType::None;
    FVector EndPoint = FVector::ZeroVector;

    // V201 historical survival: no sprint-vault/high-vault parkour. Low obstacle is a cautious step-over.
    if (bHistoricalChinaV201 && bHasFarEdge && Depth <= MaxVaultDepth && Height <= LowVaultMaxHeight)
    {
        Type = EIronOathTraversalType::LowVault;
        if (!FindLandingBeyond(Forward, FarEdge, EndPoint)) return false;
    }
    else if (!bHistoricalChinaV201 && bHasFarEdge && Depth <= MaxVaultDepth && HorizontalSpeed >= SprintVaultMinSpeed && Height <= SprintVaultMaxHeight)
    {
        Type = EIronOathTraversalType::SprintVault;
        if (!FindLandingBeyond(Forward, FarEdge, EndPoint)) return false;
    }
    else if (!bHistoricalChinaV201 && bHasFarEdge && Depth <= MaxVaultDepth && bFastEnoughToVault && Height <= LowVaultMaxHeight)
    {
        Type = EIronOathTraversalType::LowVault;
        if (!FindLandingBeyond(Forward, FarEdge, EndPoint)) return false;
    }
    else if (!bHistoricalChinaV201 && bHasFarEdge && Depth <= MaxVaultDepth && bFastEnoughToVault && Height <= HighVaultMaxHeight)
    {
        Type = EIronOathTraversalType::HighVault;
        if (!FindLandingBeyond(Forward, FarEdge, EndPoint)) return false;
    }
    else if (Height <= MantleLowMaxHeight)
    {
        Type = EIronOathTraversalType::MantleLow;
        EndPoint = TopHit.ImpactPoint + Forward * 32.f;
        EndPoint.Z += HalfHeight + 2.f;
        if (!IsCapsuleLocationClear(EndPoint)) return false;
    }
    else if (Height <= MantleHighMaxHeight)
    {
        Type = EIronOathTraversalType::MantleHigh;
        EndPoint = TopHit.ImpactPoint + Forward * 32.f;
        EndPoint.Z += HalfHeight + 2.f;
        if (!IsCapsuleLocationClear(EndPoint)) return false;
    }
    else if (bHasFarEdge && Depth <= MaxClimbOverDepth && Height <= ClimbOverMaxHeight)
    {
        Type = EIronOathTraversalType::ClimbOver;
        if (!FindLandingBeyond(Forward, FarEdge, EndPoint)) return false;
    }
    else return false;

    OutCandidate.bValid = true;
    OutCandidate.Type = Type;
    OutCandidate.ObstacleHeightCm = Height;
    OutCandidate.ObstacleDepthCm = Depth;
    OutCandidate.WallPoint = FrontHit.ImpactPoint;
    OutCandidate.WallNormal = WallNormal;
    OutCandidate.TopPoint = TopHit.ImpactPoint;
    OutCandidate.EndPoint = EndPoint;
    OutCandidate.TargetRotation = Forward.Rotation();
    return true;
}

bool UIronOathTraversalComponent::FindObstacleFarEdge(const FVector& Forward, const FVector& Right, const FVector& TopPoint, float& OutDepth, FVector& OutFarEdge) const
{
    if (!GetWorld() || !CharacterOwner) return false;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathTraversalDepth), false, CharacterOwner); Params.AddIgnoredActor(CharacterOwner);
    const float Step = 10.f;
    FVector LastTop = TopPoint;
    for (float D = Step; D <= MaxDepthProbe; D += Step)
    {
        const FVector XY = TopPoint + Forward * D;
        const FVector S = XY + FVector::UpVector * 35.f;
        const FVector E = XY - FVector::UpVector * 55.f;
        FHitResult H;
        const bool bHit = GetWorld()->LineTraceSingleByChannel(H, S, E, TraceChannel, Params) && H.bBlockingHit;
        if (!bHit)
        {
            OutDepth = D;
            OutFarEdge = LastTop + Forward * (Step * 0.5f);
            return true;
        }
        const float Slope = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(H.ImpactNormal.GetSafeNormal(), FVector::UpVector), -1.f, 1.f)));
        if (Slope > MaxTopSlopeDegrees)
        {
            OutDepth = D;
            OutFarEdge = LastTop;
            return true;
        }
        LastTop = H.ImpactPoint;
    }
    OutDepth = MaxDepthProbe;
    OutFarEdge = LastTop;
    return false;
}

bool UIronOathTraversalComponent::FindLandingBeyond(const FVector& Forward, const FVector& FarEdge, FVector& OutLandingPoint) const
{
    if (!CharacterOwner || !GetWorld()) return false;
    const UCapsuleComponent* Capsule = CharacterOwner->GetCapsuleComponent();
    if (!Capsule) return false;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathTraversalLanding), false, CharacterOwner); Params.AddIgnoredActor(CharacterOwner);
    const FVector XY = FarEdge + Forward * EndForwardClearance;
    const FVector S = XY + FVector::UpVector * 90.f;
    const FVector E = XY - FVector::UpVector * 260.f;
    FHitResult H;
    if (!GetWorld()->LineTraceSingleByChannel(H, S, E, TraceChannel, Params) || !H.bBlockingHit) return false;
    const float Slope = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(H.ImpactNormal.GetSafeNormal(), FVector::UpVector), -1.f, 1.f)));
    if (Slope > MaxTopSlopeDegrees) return false;
    OutLandingPoint = H.ImpactPoint + FVector::UpVector * (Capsule->GetScaledCapsuleHalfHeight() + 2.f);
    return IsCapsuleLocationClear(OutLandingPoint);
}

bool UIronOathTraversalComponent::IsCapsuleLocationClear(const FVector& CapsuleCenter) const
{
    if (!CharacterOwner || !GetWorld()) return false;
    const UCapsuleComponent* Capsule = CharacterOwner->GetCapsuleComponent();
    if (!Capsule) return false;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathTraversalClearance), false, CharacterOwner); Params.AddIgnoredActor(CharacterOwner);
    const float Radius = FMath::Max(1.f, Capsule->GetScaledCapsuleRadius() + CapsuleClearanceInflation);
    const float Half = FMath::Max(Radius + 1.f, Capsule->GetScaledCapsuleHalfHeight() + CapsuleClearanceInflation);
    return !GetWorld()->OverlapBlockingTestByChannel(CapsuleCenter, FQuat::Identity, TraceChannel, FCollisionShape::MakeCapsule(Radius, Half), Params);
}

float UIronOathTraversalComponent::GetDurationForType(EIronOathTraversalType Type) const
{
    switch (Type)
    {
        case EIronOathTraversalType::SprintVault: return SprintVaultDuration;
        case EIronOathTraversalType::LowVault: return LowVaultDuration;
        case EIronOathTraversalType::HighVault: return HighVaultDuration;
        case EIronOathTraversalType::MantleLow: return MantleLowDuration;
        case EIronOathTraversalType::MantleHigh: return MantleHighDuration;
        case EIronOathTraversalType::ClimbOver: return ClimbOverDuration;
        default: return 0.6f;
    }
}

void UIronOathTraversalComponent::CacheMovement()
{
    if (bCachedMovement || !CharacterOwner) return;
    if (UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement())
    {
        PreviousMovementMode = static_cast<uint8>(M->MovementMode);
        PreviousCustomMode = M->CustomMovementMode;
        PreviousMaxFlySpeed = M->MaxFlySpeed;
        PreviousBrakingFlying = M->BrakingDecelerationFlying;
        bCachedMovement = true;
    }
}

void UIronOathTraversalComponent::ApplyTraversalMovementMode()
{
    if (!CharacterOwner) return;
    if (UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement())
    {
        M->SetMovementMode(MOVE_Flying);
        M->MaxFlySpeed = 1.f;
        M->BrakingDecelerationFlying = 4096.f;
        M->Velocity = FVector::ZeroVector;
        M->StopMovementImmediately();
    }
}

void UIronOathTraversalComponent::RestoreMovement(bool bDropToFall)
{
    if (!CharacterOwner) return;
    if (UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement())
    {
        M->MaxFlySpeed = PreviousMaxFlySpeed;
        M->BrakingDecelerationFlying = PreviousBrakingFlying;
        if (bDropToFall) M->SetMovementMode(MOVE_Falling);
        else if (M->IsMovingOnGround()) M->SetMovementMode(MOVE_Walking);
        else M->SetMovementMode(MOVE_Walking);
    }
    bCachedMovement = false;
}

bool UIronOathTraversalComponent::StartTraversalServer(const FIronOathTraversalCandidate& Candidate)
{
    if (GetOwnerRole() != ROLE_Authority || !Candidate.bValid || !CanStartTraversal()) return false;
    CacheMovement();
    if (UIronOathCombatComboComponent* Combat = CharacterOwner->FindComponentByClass<UIronOathCombatComboComponent>()) Combat->CancelCombat(true);
    if (UIronOathFallDamageComponent* Fall = CharacterOwner->FindComponentByClass<UIronOathFallDamageComponent>()) Fall->ResetFallState();

    bIsTraversing = true;
    CurrentTraversalType = Candidate.Type;
    CurrentTraversalState = EIronOathTraversalState::Traversing;
    ObstacleHeightCm = Candidate.ObstacleHeightCm;
    ObstacleDepthCm = Candidate.ObstacleDepthCm;
    TraversalTopTargetWS = Candidate.TopPoint;
    TraversalEndTargetWS = Candidate.EndPoint;
    TraversalTargetRotation = Candidate.TargetRotation;
    TraversalProgress01 = 0.f;
    TraversalLayerAlpha = 1.f;
    TraversalElapsed = 0.f;
    TraversalDuration = FMath::Max(0.1f, GetDurationForType(Candidate.Type));
    TraversalStartTransform = CharacterOwner->GetActorTransform();
    ApplyTraversalMovementMode();
    OnTraversalStarted.Broadcast(CurrentTraversalType, ObstacleHeightCm);
    return true;
}

void UIronOathTraversalComponent::TickTraversal(float DeltaTime)
{
    if (!CharacterOwner || !bIsTraversing) return;
    if (const UIronOathHealthDefenseComponent* H = CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>()) if (!H->IsAlive()) { FinishTraversal(false, true); return; }
    if (const UIronOathHitReactionComponent* R = CharacterOwner->FindComponentByClass<UIronOathHitReactionComponent>()) if (R->bInRagdoll) { FinishTraversal(false, true); return; }

    TraversalElapsed += FMath::Max(0.f, DeltaTime);
    TraversalProgress01 = FMath::Clamp(TraversalElapsed / FMath::Max(0.01f, TraversalDuration), 0.f, 1.f);

    if (bUseProceduralTraversalMotion && GetOwnerRole() == ROLE_Authority)
    {
        const float A = FMath::InterpEaseInOut(0.f, 1.f, TraversalProgress01, 2.f);
        const FVector Start = TraversalStartTransform.GetLocation();
        FVector Target = TraversalEndTargetWS;
        FVector Pos = FMath::Lerp(Start, Target, A);

        const bool bVaultLike = CurrentTraversalType == EIronOathTraversalType::SprintVault || CurrentTraversalType == EIronOathTraversalType::LowVault || CurrentTraversalType == EIronOathTraversalType::HighVault || CurrentTraversalType == EIronOathTraversalType::ClimbOver;
        if (bVaultLike)
        {
            const float BaseTopZ = FMath::Max(Start.Z, TraversalTopTargetWS.Z + CharacterOwner->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() * 0.60f);
            const float Arc = 4.f * A * (1.f - A) * (VaultArcHeight + FMath::Max(0.f, BaseTopZ - FMath::Lerp(Start.Z, Target.Z, A)));
            Pos.Z = FMath::Lerp(Start.Z, Target.Z, A) + Arc;
        }
        else
        {
            // Mantle rises first, then settles on the top surface.
            const float Rise = FMath::Clamp(A / 0.62f, 0.f, 1.f);
            const float Settle = FMath::Clamp((A - 0.42f) / 0.58f, 0.f, 1.f);
            Pos.X = FMath::Lerp(Start.X, Target.X, Settle);
            Pos.Y = FMath::Lerp(Start.Y, Target.Y, Settle);
            Pos.Z = FMath::Lerp(Start.Z, Target.Z, FMath::InterpEaseOut(0.f, 1.f, Rise, 2.f));
        }

        FHitResult SweepHit;
        const bool bMoved = CharacterOwner->SetActorLocationAndRotation(Pos, TraversalTargetRotation, true, &SweepHit, ETeleportType::None);
        if (!bMoved && SweepHit.bBlockingHit && TraversalProgress01 > 0.15f)
        {
            FinishTraversal(false, true);
            return;
        }
    }

    if (TraversalProgress01 >= 1.f)
    {
        CurrentTraversalState = EIronOathTraversalState::Recovering;
        RecoveryRemaining = RecoverySeconds;
        RestoreMovement(false);
        if (RecoveryRemaining <= 0.f) FinishTraversal(true, false);
    }
}

void UIronOathTraversalComponent::FinishTraversal(bool bCompleted, bool bDropToFall)
{
    if (!bIsTraversing) return;
    const EIronOathTraversalType FinishedType = CurrentTraversalType;
    RestoreMovement(bDropToFall);
    bIsTraversing = false;
    CurrentTraversalType = EIronOathTraversalType::None;
    CurrentTraversalState = EIronOathTraversalState::Idle;
    TraversalProgress01 = 0.f;
    TraversalLayerAlpha = 0.f;
    TraversalElapsed = TraversalDuration = RecoveryRemaining = 0.f;
    OnTraversalFinished.Broadcast(FinishedType, bCompleted);
}

void UIronOathTraversalComponent::CancelTraversal(bool bDropToFall)
{
    if (GetOwnerRole() != ROLE_Authority) { ServerCancelTraversal(bDropToFall); return; }
    FinishTraversal(false, bDropToFall);
}

void UIronOathTraversalComponent::ServerCancelTraversal_Implementation(bool bDropToFall)
{
    FinishTraversal(false, bDropToFall);
}

FName UIronOathTraversalComponent::GetRecommendedMotionWarpTargetName() const
{
    switch (CurrentTraversalType)
    {
        case EIronOathTraversalType::MantleLow:
        case EIronOathTraversalType::MantleHigh: return TEXT("TraversalTop");
        case EIronOathTraversalType::SprintVault:
        case EIronOathTraversalType::LowVault:
        case EIronOathTraversalType::HighVault: return TEXT("TraversalEnd");
        case EIronOathTraversalType::ClimbOver: return TEXT("TraversalEnd");
        default: return NAME_None;
    }
}

void UIronOathTraversalComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (!bIsTraversing) { TraversalLayerAlpha = FMath::FInterpTo(TraversalLayerAlpha, 0.f, DeltaTime, 12.f); return; }
    TraversalLayerAlpha = FMath::FInterpTo(TraversalLayerAlpha, 1.f, DeltaTime, 16.f);
    if (CurrentTraversalState == EIronOathTraversalState::Traversing) TickTraversal(DeltaTime);
    else if (CurrentTraversalState == EIronOathTraversalState::Recovering)
    {
        RecoveryRemaining = FMath::Max(0.f, RecoveryRemaining - DeltaTime);
        if (RecoveryRemaining <= 0.f) FinishTraversal(true, false);
    }
}
