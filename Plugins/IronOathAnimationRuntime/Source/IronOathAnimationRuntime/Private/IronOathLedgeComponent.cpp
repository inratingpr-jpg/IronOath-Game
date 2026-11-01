#include "IronOathLedgeComponent.h"
#include "IronOathAgilityComponent.h"
#include "IronOathClimbingComponent.h"
#include "IronOathCombatComboComponent.h"
#include "IronOathFallDamageComponent.h"
#include "IronOathHealthDefenseComponent.h"
#include "IronOathHitReactionComponent.h"
#include "IronOathSwimmingComponent.h"
#include "IronOathTraversalComponent.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Net/UnrealNetwork.h"

UIronOathLedgeComponent::UIronOathLedgeComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    SetIsReplicatedByDefault(true);
}

void UIronOathLedgeComponent::BeginPlay()
{
    Super::BeginPlay();
    CharacterOwner = Cast<ACharacter>(GetOwner());
    if (bAutoLoadFemaleBV200Montages) LoadDefaultFemaleBV200Montages();
}

void UIronOathLedgeComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (GetOwner() && GetOwner()->HasAuthority() && bLedgeActive) FinishLedgeServer(true, false);
    Super::EndPlay(EndPlayReason);
}

void UIronOathLedgeComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UIronOathLedgeComponent, bLedgeActive);
    DOREPLIFETIME(UIronOathLedgeComponent, LedgeState);
    DOREPLIFETIME(UIronOathLedgeComponent, LedgeWallNormalWS);
    DOREPLIFETIME(UIronOathLedgeComponent, LedgeTopPointWS);
    DOREPLIFETIME(UIronOathLedgeComponent, HangTargetWS);
    DOREPLIFETIME(UIronOathLedgeComponent, ClimbTargetWS);
    DOREPLIFETIME(UIronOathLedgeComponent, ShimmyInput);
    DOREPLIFETIME(UIronOathLedgeComponent, bCanClimbUp);
    DOREPLIFETIME(UIronOathLedgeComponent, LedgeProgress01);
    DOREPLIFETIME(UIronOathLedgeComponent, CornerDirectionSign);
    DOREPLIFETIME(UIronOathLedgeComponent, bCornerOuter);
    DOREPLIFETIME(UIronOathLedgeComponent, TransferInput);
    DOREPLIFETIME(UIronOathLedgeComponent, TransferTargetTopWS);
}

void UIronOathLedgeComponent::LoadDefaultFemaleBV200Montages()
{
    GrabMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(TEXT("/Game/IronOath/Characters/Female/Animations/LedgeV199/Montages/AM_FemaleB_Ledge_Grab_V199.AM_FemaleB_Ledge_Grab_V199")));
    ClimbUpMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(TEXT("/Game/IronOath/Characters/Female/Animations/LedgeV199/Montages/AM_FemaleB_Ledge_ClimbUp_V199.AM_FemaleB_Ledge_ClimbUp_V199")));
    DropMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(TEXT("/Game/IronOath/Characters/Female/Animations/LedgeV199/Montages/AM_FemaleB_Ledge_Drop_V199.AM_FemaleB_Ledge_Drop_V199")));
    const FString B = TEXT("/Game/IronOath/Characters/Female/Animations/LedgeTransferV200/Montages/");
    CornerInnerLeftMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(B + TEXT("AM_FemaleB_Ledge_CornerInnerL_V200.AM_FemaleB_Ledge_CornerInnerL_V200")));
    CornerInnerRightMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(B + TEXT("AM_FemaleB_Ledge_CornerInnerR_V200.AM_FemaleB_Ledge_CornerInnerR_V200")));
    CornerOuterLeftMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(B + TEXT("AM_FemaleB_Ledge_CornerOuterL_V200.AM_FemaleB_Ledge_CornerOuterL_V200")));
    CornerOuterRightMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(B + TEXT("AM_FemaleB_Ledge_CornerOuterR_V200.AM_FemaleB_Ledge_CornerOuterR_V200")));
    TransferLeftMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(B + TEXT("AM_FemaleB_Ledge_TransferL_V200.AM_FemaleB_Ledge_TransferL_V200")));
    TransferRightMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(B + TEXT("AM_FemaleB_Ledge_TransferR_V200.AM_FemaleB_Ledge_TransferR_V200")));
    TransferUpMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(B + TEXT("AM_FemaleB_Ledge_TransferUp_V200.AM_FemaleB_Ledge_TransferUp_V200")));
    TransferDownMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(B + TEXT("AM_FemaleB_Ledge_TransferDown_V200.AM_FemaleB_Ledge_TransferDown_V200")));
    TransferCatchMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(B + TEXT("AM_FemaleB_Ledge_TransferCatch_V200.AM_FemaleB_Ledge_TransferCatch_V200")));
}

bool UIronOathLedgeComponent::CanStartLedge() const
{
    if (!CharacterOwner || bLedgeActive) return false;
    const UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement();
    if (!Move) return false;
    const bool bFalling = Move->IsFalling();
    if (!bFalling && !bAllowGroundGrab) return false;
    if (bFalling && (Move->Velocity.Z < -MaxGrabDownSpeed || Move->Velocity.Z > MaxGrabUpSpeed)) return false;
    if (const UIronOathHealthDefenseComponent* H = CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>()) if (!H->IsAlive()) return false;
    if (const UIronOathHitReactionComponent* R = CharacterOwner->FindComponentByClass<UIronOathHitReactionComponent>()) if (R->bInRagdoll || R->bRecoveryInProgress) return false;
    if (const UIronOathTraversalComponent* T = CharacterOwner->FindComponentByClass<UIronOathTraversalComponent>()) if (T->bIsTraversing) return false;
    if (const UIronOathAgilityComponent* A = CharacterOwner->FindComponentByClass<UIronOathAgilityComponent>()) if (A->bAgilityActive) return false;
    if (const UIronOathClimbingComponent* C = CharacterOwner->FindComponentByClass<UIronOathClimbingComponent>()) if (C->bIsClimbing) return false;
    if (const UIronOathSwimmingComponent* S = CharacterOwner->FindComponentByClass<UIronOathSwimmingComponent>()) if (S->bIsSwimming) return false;
    if (const UIronOathFallDamageComponent* F = CharacterOwner->FindComponentByClass<UIronOathFallDamageComponent>()) if (F->bLandingReactionActive) return false;
    return true;
}

bool UIronOathLedgeComponent::IsCapsuleLocationClear(const FVector& CapsuleCenter) const
{
    if (!CharacterOwner || !GetWorld() || !CharacterOwner->GetCapsuleComponent()) return false;
    const UCapsuleComponent* Capsule = CharacterOwner->GetCapsuleComponent();
    const float Radius = FMath::Max(1.f, Capsule->GetScaledCapsuleRadius() - 1.5f);
    const float Half = FMath::Max(Radius + 1.f, Capsule->GetScaledCapsuleHalfHeight() - 1.5f);
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathLedgeCapsule), false, CharacterOwner);
    Params.AddIgnoredActor(CharacterOwner);
    return !GetWorld()->OverlapBlockingTestByChannel(CapsuleCenter, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(Radius, Half), Params);
}

bool UIronOathLedgeComponent::IsTopStandTargetClear(const FVector& TopPoint, const FVector& WallNormal, FVector& OutCenter) const
{
    if (!CharacterOwner || !CharacterOwner->GetCapsuleComponent()) return false;
    const float Half = CharacterOwner->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    OutCenter = TopPoint - WallNormal.GetSafeNormal2D() * TopStandInset + FVector::UpVector * (Half + StandHeightClearance);
    return IsCapsuleLocationClear(OutCenter);
}

bool UIronOathLedgeComponent::BuildCandidateFromWallHit(const FHitResult& WallHit, FIronOathLedgeCandidate& OutCandidate) const
{
    OutCandidate = FIronOathLedgeCandidate();
    if (!CharacterOwner || !GetWorld() || !WallHit.bBlockingHit) return false;
    FVector WallNormal = WallHit.ImpactNormal.GetSafeNormal();
    if (FMath::Abs(WallNormal.Z) > MaxWallNormalZ) return false;
    WallNormal.Z = 0.f; WallNormal.Normalize();
    if (WallNormal.IsNearlyZero()) return false;
    const FVector TopStart = WallHit.ImpactPoint - WallNormal * TopProbeInset + FVector::UpVector * TopProbeUp;
    const FVector TopEnd = TopStart - FVector::UpVector * (TopProbeUp + TopProbeDown);
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathLedgeTop), false, CharacterOwner); Params.AddIgnoredActor(CharacterOwner);
    FHitResult TopHit;
    if (!GetWorld()->LineTraceSingleByChannel(TopHit, TopStart, TopEnd, TraceChannel, Params) || !TopHit.bBlockingHit) return false;
    const FVector TopNormal = TopHit.ImpactNormal.GetSafeNormal();
    const float TopSlope = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(TopNormal, FVector::UpVector), -1.f, 1.f)));
    if (TopSlope > MaxTopSlopeDegrees) return false;
    const float RelativeTop = TopHit.ImpactPoint.Z - CharacterOwner->GetActorLocation().Z;
    if (!bLedgeActive)
    {
        if (RelativeTop < MinRelativeTopHeight || RelativeTop > MaxRelativeTopHeight) return false;
    }
    else
    {
        const float DeltaFromCurrentLedge = TopHit.ImpactPoint.Z - LedgeTopPointWS.Z;
        if (DeltaFromCurrentLedge > MaxTransferUpCm + 20.f || DeltaFromCurrentLedge < -MaxTransferDownCm - 20.f) return false;
    }
    const FVector HangCenter = TopHit.ImpactPoint + WallNormal * HangWallOffset - FVector::UpVector * HangCenterBelowTop;
    if (!IsCapsuleLocationClear(HangCenter)) return false;
    FVector ClimbCenter = FVector::ZeroVector;
    const bool bStandClear = IsTopStandTargetClear(TopHit.ImpactPoint, WallNormal, ClimbCenter);
    OutCandidate.bValid = true;
    OutCandidate.WallPoint = WallHit.ImpactPoint;
    OutCandidate.WallNormal = WallNormal;
    OutCandidate.TopPoint = TopHit.ImpactPoint;
    OutCandidate.HangTarget = HangCenter;
    OutCandidate.ClimbTarget = bStandClear ? ClimbCenter : FVector::ZeroVector;
    OutCandidate.FaceRotation = (-WallNormal).Rotation();
    OutCandidate.RelativeTopHeightCm = RelativeTop;
    OutCandidate.bCanClimbUp = bStandClear;
    return true;
}

bool UIronOathLedgeComponent::DetectLedge(FIronOathLedgeCandidate& OutCandidate) const
{
    OutCandidate = FIronOathLedgeCandidate();
    if (!CharacterOwner || !GetWorld()) return false;
    FVector Forward = CharacterOwner->GetActorForwardVector().GetSafeNormal2D();
    if (Forward.IsNearlyZero()) return false;
    const FVector Start = CharacterOwner->GetActorLocation() + FVector::UpVector * ForwardProbeHeight;
    const FVector End = Start + Forward * ForwardReach;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathLedgeWall), false, CharacterOwner); Params.AddIgnoredActor(CharacterOwner);
    FHitResult WallHit;
    if (!GetWorld()->SweepSingleByChannel(WallHit, Start, End, FQuat::Identity, TraceChannel, FCollisionShape::MakeSphere(WallProbeRadius), Params) || !WallHit.bBlockingHit) return false;
    const FVector HorizontalNormal = FVector(WallHit.ImpactNormal.X, WallHit.ImpactNormal.Y, 0.f).GetSafeNormal();
    if (HorizontalNormal.IsNearlyZero()) return false;
    if (FVector::DotProduct(Forward, -HorizontalNormal) < 0.30f) return false;
    return BuildCandidateFromWallHit(WallHit, OutCandidate);
}

bool UIronOathLedgeComponent::FindContinuation(const FVector& ProposedHangCenter, FIronOathLedgeCandidate& OutCandidate) const
{
    OutCandidate = FIronOathLedgeCandidate();
    if (!CharacterOwner || !GetWorld() || LedgeWallNormalWS.IsNearlyZero()) return false;
    const FVector TopRef = ProposedHangCenter + FVector::UpVector * HangCenterBelowTop;
    const FVector Start = TopRef + LedgeWallNormalWS * (HangWallOffset + 16.f) - FVector::UpVector * 8.f;
    const FVector End = TopRef - LedgeWallNormalWS * 36.f - FVector::UpVector * 8.f;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathLedgeShimmyWall), false, CharacterOwner); Params.AddIgnoredActor(CharacterOwner);
    FHitResult WallHit;
    if (!GetWorld()->SweepSingleByChannel(WallHit, Start, End, FQuat::Identity, TraceChannel, FCollisionShape::MakeSphere(WallProbeRadius * 0.7f), Params) || !WallHit.bBlockingHit) return false;
    FIronOathLedgeCandidate Candidate;
    if (!BuildCandidateFromWallHit(WallHit, Candidate)) return false;
    const float NormalAngle = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(Candidate.WallNormal, LedgeWallNormalWS), -1.f, 1.f)));
    if (!bAllowCornerShimmy && NormalAngle > MaxShimmyNormalChangeDegrees) return false;
    OutCandidate = Candidate;
    return true;
}

bool UIronOathLedgeComponent::DetectCornerCandidate(float DirectionSign, FIronOathLedgeCandidate& OutCandidate, bool& bOutOuterCorner) const
{
    OutCandidate = FIronOathLedgeCandidate(); bOutOuterCorner = false;
    if (!bLedgeActive || !CharacterOwner || !GetWorld() || LedgeWallNormalWS.IsNearlyZero()) return false;
    const int32 Dir = DirectionSign >= 0.f ? 1 : -1;
    const FVector Tangent = FVector::CrossProduct(LedgeWallNormalWS, FVector::UpVector).GetSafeNormal();
    const FVector ApproxTop = LedgeTopPointWS + Tangent * (CornerProbeSide * Dir);
    static const float Angles[] = {40.f, 55.f, 70.f, 85.f, 100.f, 115.f};
    float BestScore = TNumericLimits<float>::Max();
    for (float A : Angles)
    {
        const float Signed = A * static_cast<float>(Dir);
        const FVector ProbeNormal = FQuat(FVector::UpVector, FMath::DegreesToRadians(Signed)).RotateVector(LedgeWallNormalWS).GetSafeNormal2D();
        if (ProbeNormal.IsNearlyZero()) continue;
        const FVector Start = ApproxTop + ProbeNormal * (HangWallOffset + 52.f) - FVector::UpVector * 10.f;
        const FVector End = ApproxTop - ProbeNormal * 72.f - FVector::UpVector * 10.f;
        FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathLedgeCorner), false, CharacterOwner); Params.AddIgnoredActor(CharacterOwner);
        FHitResult Hit;
        if (!GetWorld()->SweepSingleByChannel(Hit, Start, End, FQuat::Identity, TraceChannel, FCollisionShape::MakeSphere(WallProbeRadius * .72f), Params) || !Hit.bBlockingHit) continue;
        FIronOathLedgeCandidate C;
        if (!BuildCandidateFromWallHit(Hit, C)) continue;
        const float Dot = FMath::Clamp(FVector::DotProduct(C.WallNormal, LedgeWallNormalWS), -1.f, 1.f);
        const float NormalAngle = FMath::RadiansToDegrees(FMath::Acos(Dot));
        if (NormalAngle < MinCornerAngleDegrees || NormalAngle > MaxCornerAngleDegrees) continue;
        if (FMath::Abs(C.TopPoint.Z - LedgeTopPointWS.Z) > MaxCornerTopDeltaCm) continue;
        const float HangDistance = FVector::Dist(C.HangTarget, HangTargetWS);
        if (HangDistance > 150.f) continue;
        const float Score = FMath::Abs(NormalAngle - 90.f) + HangDistance * .08f + FMath::Abs(C.TopPoint.Z - LedgeTopPointWS.Z) * .15f;
        if (Score < BestScore)
        {
            BestScore = Score; OutCandidate = C;
            const FVector Delta = C.HangTarget - HangTargetWS;
            bOutOuterCorner = FVector::DotProduct(Delta, LedgeWallNormalWS) > 4.f;
        }
    }
    return OutCandidate.bValid;
}

bool UIronOathLedgeComponent::IsTransferArcClear(const FVector& Start, const FVector& End, float ArcHeight) const
{
    if (!CharacterOwner || !CharacterOwner->GetCapsuleComponent()) return false;
    const int32 Samples = FMath::Clamp(TransferArcSamples, 3, 24);
    for (int32 I=1; I<Samples; ++I)
    {
        const float T = static_cast<float>(I) / static_cast<float>(Samples);
        FVector P = FMath::Lerp(Start, End, T);
        P.Z += FMath::Sin(PI*T) * ArcHeight;
        if (!IsCapsuleLocationClear(P)) return false;
    }
    return true;
}

bool UIronOathLedgeComponent::DetectTransferTarget(float SideInput, float VerticalInput, FIronOathLedgeCandidate& OutCandidate) const
{
    OutCandidate = FIronOathLedgeCandidate();
    if (!bLedgeActive || !CharacterOwner || !GetWorld()) return false;
    const float Side = FMath::Clamp(SideInput, -1.f, 1.f);
    const float Vert = FMath::Clamp(VerticalInput, -1.f, 1.f);
    if (FMath::Abs(Side) < .10f && FMath::Abs(Vert) < .10f) return false;
    const FVector Tangent = FVector::CrossProduct(LedgeWallNormalWS, FVector::UpVector).GetSafeNormal();
    const float SideSign = FMath::Abs(Side) >= .10f ? (Side >= 0.f ? 1.f : -1.f) : 0.f;
    const float TargetVertical = Vert >= 0.f ? Vert * MaxTransferUpCm : Vert * MaxTransferDownCm;
    const float Distances[] = {95.f, 140.f, 190.f, 240.f, 280.f};
    const float YawSamples[] = {0.f, 35.f, -35.f, 70.f, -70.f, 105.f, -105.f};
    float BestScore = TNumericLimits<float>::Max();
    for (float D : Distances)
    {
        if (D > MaxTransferHorizontalCm + .1f) continue;
        const FVector ApproxTop = LedgeTopPointWS + Tangent * (SideSign * D) + FVector::UpVector * TargetVertical;
        for (float Yaw : YawSamples)
        {
            FVector ProbeNormal = FQuat(FVector::UpVector, FMath::DegreesToRadians(Yaw)).RotateVector(LedgeWallNormalWS).GetSafeNormal2D();
            if (ProbeNormal.IsNearlyZero()) continue;
            const FVector Start = ApproxTop + ProbeNormal * (HangWallOffset + 78.f) - FVector::UpVector * 8.f;
            const FVector End = ApproxTop - ProbeNormal * 92.f - FVector::UpVector * 8.f;
            FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathLedgeTransferTarget), false, CharacterOwner); Params.AddIgnoredActor(CharacterOwner);
            FHitResult Hit;
            if (!GetWorld()->SweepSingleByChannel(Hit, Start, End, FQuat::Identity, TraceChannel, FCollisionShape::MakeSphere(WallProbeRadius * .78f), Params) || !Hit.bBlockingHit) continue;
            FIronOathLedgeCandidate C;
            if (!BuildCandidateFromWallHit(Hit, C)) continue;
            const FVector DeltaTop = C.TopPoint - LedgeTopPointWS;
            const float Horizontal = FVector(DeltaTop.X, DeltaTop.Y, 0.f).Size();
            const float Vertical = DeltaTop.Z;
            const float TravelDistance = DeltaTop.Size();
            if (TravelDistance < MinTransferDistanceCm || Horizontal > MaxTransferHorizontalCm + 15.f) continue;
            if (Vertical > MaxTransferUpCm + 10.f || Vertical < -MaxTransferDownCm - 10.f) continue;
            const FVector DesiredSide = Tangent * SideSign;
            if (SideSign != 0.f && FVector::DotProduct(FVector(DeltaTop.X,DeltaTop.Y,0.f).GetSafeNormal(), DesiredSide) < .25f) continue;
            const float Arc = TransferArcHeightCm + FMath::Max(0.f, Vertical * .20f);
            if (!IsTransferArcClear(CharacterOwner->GetActorLocation(), C.HangTarget, Arc)) continue;
            const float DesiredHorizontal = FMath::Abs(Side) * MaxTransferHorizontalCm;
            const float DesiredVertical = TargetVertical;
            const float Score = FMath::Abs(Horizontal - DesiredHorizontal) * .35f + FMath::Abs(Vertical - DesiredVertical) * .6f + FMath::Abs(Yaw) * .15f;
            if (Score < BestScore) { BestScore=Score; OutCandidate=C; }
        }
    }
    return OutCandidate.bValid;
}

void UIronOathLedgeComponent::CacheMovement()
{
    if (bMovementCached || !CharacterOwner) return;
    if (UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement())
    {
        PreviousMovementMode = static_cast<uint8>(M->MovementMode); PreviousCustomMode = M->CustomMovementMode;
        PreviousMaxFlySpeed = M->MaxFlySpeed; PreviousBrakingFlying = M->BrakingDecelerationFlying; bMovementCached = true;
    }
}
void UIronOathLedgeComponent::ApplyHangMovementMode()
{
    if (!CharacterOwner) return;
    if (UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement())
    { M->StopMovementImmediately(); M->SetMovementMode(MOVE_Flying); M->MaxFlySpeed=FMath::Max(ShimmySpeed,100.f); M->BrakingDecelerationFlying=4096.f; M->Velocity=FVector::ZeroVector; }
}
void UIronOathLedgeComponent::RestoreMovement(bool bDropToFall)
{
    if (!CharacterOwner || !bMovementCached) return;
    if (UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement())
    {
        M->MaxFlySpeed=PreviousMaxFlySpeed; M->BrakingDecelerationFlying=PreviousBrakingFlying;
        if (bDropToFall) M->SetMovementMode(MOVE_Falling);
        else if (PreviousMovementMode==MOVE_Falling || PreviousMovementMode==MOVE_Flying) M->SetMovementMode(MOVE_Walking);
        else M->SetMovementMode(static_cast<EMovementMode>(PreviousMovementMode),PreviousCustomMode);
    }
    bMovementCached=false;
}
void UIronOathLedgeComponent::SetLedgeState(EIronOathLedgeState NewState)
{
    if (LedgeState==NewState) return; const EIronOathLedgeState Prev=LedgeState; LedgeState=NewState; OnLedgeStateChanged.Broadcast(Prev,NewState);
}
void UIronOathLedgeComponent::CommitCandidate(const FIronOathLedgeCandidate& C)
{
    LedgeWallNormalWS=C.WallNormal; LedgeTopPointWS=C.TopPoint; HangTargetWS=C.HangTarget; ClimbTargetWS=C.ClimbTarget; FaceRotation=C.FaceRotation; bCanClimbUp=C.bCanClimbUp;
}
void UIronOathLedgeComponent::UpdateIKTargets()
{
    if (!bLedgeActive) { LeftHandLedgeTargetWS=RightHandLedgeTargetWS=LeftFootLedgeTargetWS=RightFootLedgeTargetWS=FVector::ZeroVector; return; }
    const FVector Tangent=FVector::CrossProduct(LedgeWallNormalWS,FVector::UpVector).GetSafeNormal(); const FVector SurfaceOut=LedgeWallNormalWS*SurfaceIKOffset;
    LeftHandLedgeTargetWS=LedgeTopPointWS-Tangent*(HandSpacing*.5f)+SurfaceOut; RightHandLedgeTargetWS=LedgeTopPointWS+Tangent*(HandSpacing*.5f)+SurfaceOut;
    const FVector FeetBase=LedgeTopPointWS-FVector::UpVector*FootBraceDrop+SurfaceOut; LeftFootLedgeTargetWS=FeetBase-Tangent*(FootSpacing*.5f); RightFootLedgeTargetWS=FeetBase+Tangent*(FootSpacing*.5f);
}


float UIronOathLedgeComponent::ComputeGrabChance01() const
{
    if (!bHistoricalRiskModelV201 || !CharacterOwner) return 1.f;
    const UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement();
    const float DownSpeed = Move ? FMath::Max(0.f, -Move->Velocity.Z) : 0.f;
    const float Speed01 = FMath::Clamp(DownSpeed / FMath::Max(1.f, MaxGrabDownSpeed), 0.f, 1.f);
    float Stamina01 = 1.f;
    if (const UIronOathHealthDefenseComponent* H = CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>())
        Stamina01 = H->MaxStamina > KINDA_SMALL_NUMBER ? FMath::Clamp(H->Stamina / H->MaxStamina, 0.f, 1.f) : 0.f;
    const float SkillFactor = FMath::Lerp(0.68f, 1.00f, FMath::Clamp(GripSkill01,0.f,1.f));
    const float StaminaFactor = FMath::Lerp(0.48f, 1.00f, Stamina01);
    const float SpeedPenalty = 0.44f * Speed01;
    return FMath::Clamp((BaseFallingGrabChance - SpeedPenalty) * SkillFactor * StaminaFactor * FMath::Clamp(ExternalGripCondition01,0.f,1.f), MinimumCatchChance, 0.92f);
}

float UIronOathLedgeComponent::ComputeTransferChance01(const FIronOathLedgeCandidate& Candidate) const
{
    if (!bHistoricalRiskModelV201 || !CharacterOwner) return 1.f;
    const FVector Delta = Candidate.TopPoint - LedgeTopPointWS;
    const float Horizontal = FVector(Delta.X,Delta.Y,0.f).Size();
    const float Distance01 = FMath::Clamp(Horizontal / FMath::Max(1.f, MaxTransferHorizontalCm), 0.f, 1.f);
    const float Up01 = FMath::Clamp(FMath::Max(0.f, Delta.Z) / FMath::Max(1.f, MaxTransferUpCm), 0.f, 1.f);
    const float Down01 = FMath::Clamp(FMath::Max(0.f, -Delta.Z) / FMath::Max(1.f, MaxTransferDownCm), 0.f, 1.f);
    float Stamina01 = 1.f;
    if (const UIronOathHealthDefenseComponent* H = CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>())
        Stamina01 = H->MaxStamina > KINDA_SMALL_NUMBER ? FMath::Clamp(H->Stamina / H->MaxStamina, 0.f, 1.f) : 0.f;
    const float SkillFactor = FMath::Lerp(0.62f, 1.00f, FMath::Clamp(GripSkill01,0.f,1.f));
    const float StaminaFactor = FMath::Lerp(0.42f, 1.00f, Stamina01);
    const float Penalty = Distance01 * 0.34f + Up01 * 0.22f + Down01 * 0.08f;
    return FMath::Clamp((BaseTransferCatchChance - Penalty) * SkillFactor * StaminaFactor * FMath::Clamp(ExternalGripCondition01,0.f,1.f), MinimumCatchChance, 0.88f);
}

bool UIronOathLedgeComponent::RollGrip(float Chance01)
{
    LastGripChance01 = FMath::Clamp(Chance01,0.f,1.f);
    bLastGripSucceeded = !bHistoricalRiskModelV201 || FMath::FRand() <= LastGripChance01;
    return bLastGripSucceeded;
}

bool UIronOathLedgeComponent::SpendStamina(float Cost)
{
    if (!CharacterOwner || Cost <= 0.f) return true;
    if (UIronOathHealthDefenseComponent* H = CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>()) return H->ConsumeStamina(Cost);
    return true;
}

void UIronOathLedgeComponent::DrainGripStamina(float Cost)
{
    if (!bHistoricalRiskModelV201 || Cost <= 0.f || !CharacterOwner) return;
    if (!SpendStamina(Cost)) FinishLedgeServer(true,false);
}

bool UIronOathLedgeComponent::AttemptGrabServer(const FIronOathLedgeCandidate& Candidate)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || !Candidate.bValid) return false;
    if (!SpendStamina(GrabStaminaCost)) { bLastGripSucceeded=false; LastGripChance01=0.f; return false; }
    if (!RollGrip(ComputeGrabChance01())) return false;
    return StartLedgeServer(Candidate);
}

void UIronOathLedgeComponent::FailTransferToFall(float SideInput, float VerticalInput)
{
    if (!CharacterOwner) return;
    const FVector Tangent = FVector::CrossProduct(LedgeWallNormalWS,FVector::UpVector).GetSafeNormal();
    FVector Dir = Tangent * FMath::Clamp(SideInput,-1.f,1.f) - LedgeWallNormalWS * (0.30f + 0.20f*FMath::Abs(VerticalInput));
    if (Dir.IsNearlyZero()) Dir = CharacterOwner->GetActorForwardVector().GetSafeNormal2D();
    const float Error = FMath::FRandRange(-FailedTransferLateralErrorDegrees, FailedTransferLateralErrorDegrees);
    MulticastPlayV200Montage(EIronOathLedgeState::Transferring,0,false,FVector2D(SideInput,VerticalInput));
    Dir = FQuat(FVector::UpVector,FMath::DegreesToRadians(Error)).RotateVector(Dir.GetSafeNormal2D());
    FinishLedgeServer(true,false);
    if (UCharacterMovementComponent* Move = CharacterOwner->GetCharacterMovement())
    {
        Move->SetMovementMode(MOVE_Falling);
        Move->Velocity = Dir * FailedTransferHorizontalSpeed + FVector::UpVector * FailedTransferUpSpeed;
    }
}

bool UIronOathLedgeComponent::StartLedgeServer(const FIronOathLedgeCandidate& Candidate)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || !Candidate.bValid || !CanStartLedge()) return false;
    if (UIronOathCombatComboComponent* Combat=CharacterOwner->FindComponentByClass<UIronOathCombatComboComponent>()) Combat->CancelCombat(true);
    if (UIronOathFallDamageComponent* Fall=CharacterOwner->FindComponentByClass<UIronOathFallDamageComponent>()) Fall->ResetFallState();
    CacheMovement(); ApplyHangMovementMode(); CommitCandidate(Candidate);
    if (UIronOathHealthDefenseComponent* H=CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>()) H->SetStaminaRegenSuppressed(true);
    bLedgeActive=true; ShimmyInput=0.f; LedgeProgress01=0.f; CornerDirectionSign=0; bCornerOuter=false; TransferInput=FVector2D::ZeroVector; TransferTargetTopWS=FVector::ZeroVector;
    TransitionStart=CharacterOwner->GetActorTransform(); TransitionElapsed=0.f; TransitionDuration=FMath::Max(.05f,GrabSeconds);
    SetLedgeState(EIronOathLedgeState::Grabbing); MulticastPlayLedgeMontage(EIronOathLedgeState::Grabbing); UpdateIKTargets(); return true;
}
bool UIronOathLedgeComponent::TryGrabLedge()
{
    if (!CharacterOwner) CharacterOwner=Cast<ACharacter>(GetOwner()); if (!CanStartLedge()) return false;
    if (!GetOwner() || !GetOwner()->HasAuthority()) { ServerTryGrabLedge(); return true; }
    FIronOathLedgeCandidate C; if (!DetectLedge(C)) return false; return AttemptGrabServer(C);
}
void UIronOathLedgeComponent::ServerTryGrabLedge_Implementation(){ FIronOathLedgeCandidate C; if (CanStartLedge() && DetectLedge(C)) AttemptGrabServer(C); }

void UIronOathLedgeComponent::SetShimmyInput(float AxisValue)
{
    const float V=FMath::Clamp(AxisValue,-1.f,1.f); if (!GetOwner() || !GetOwner()->HasAuthority()) { ShimmyInput=V; ServerSetShimmyInput(V); return; } ShimmyInput=V;
}
void UIronOathLedgeComponent::ServerSetShimmyInput_Implementation(float AxisValue){ ShimmyInput=FMath::Clamp(AxisValue,-1.f,1.f); }

bool UIronOathLedgeComponent::TryClimbUp()
{
    if (!bLedgeActive || !bCanClimbUp || (LedgeState!=EIronOathLedgeState::Hanging && LedgeState!=EIronOathLedgeState::Shimmying)) return false;
    if (!GetOwner() || !GetOwner()->HasAuthority()) { ServerTryClimbUp(); return true; }
    FVector StandCenter; if (!IsTopStandTargetClear(LedgeTopPointWS,LedgeWallNormalWS,StandCenter)) { bCanClimbUp=false; return false; }
    if (bHistoricalRiskModelV201 && !SpendStamina(ClimbUpStaminaCost)) return false;
    ClimbTargetWS=StandCenter; ShimmyInput=0.f; TransitionStart=CharacterOwner->GetActorTransform(); TransitionElapsed=0.f; TransitionDuration=FMath::Max(.1f,ClimbUpSeconds);
    SetLedgeState(EIronOathLedgeState::ClimbingUp); MulticastPlayLedgeMontage(EIronOathLedgeState::ClimbingUp); return true;
}
void UIronOathLedgeComponent::ServerTryClimbUp_Implementation(){ TryClimbUp(); }

bool UIronOathLedgeComponent::StartCornerTurnServer(const FIronOathLedgeCandidate& Candidate, int32 DirectionSign, bool bOuter)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || !bLedgeActive || !Candidate.bValid) return false;
    if (LedgeState!=EIronOathLedgeState::Hanging && LedgeState!=EIronOathLedgeState::Shimmying) return false;
    if (bHistoricalRiskModelV201 && bOuter) return false;
    PendingCandidate=Candidate; CornerDirectionSign=DirectionSign>=0?1:-1; bCornerOuter=bOuter; ShimmyInput=0.f;
    TransferInput=FVector2D::ZeroVector; TransferTargetTopWS=FVector::ZeroVector;
    TransitionStart=CharacterOwner->GetActorTransform(); TransitionElapsed=0.f; TransitionDuration=FMath::Max(.1f,CornerTurnSeconds);
    TransitionArcDirection=(LedgeWallNormalWS+Candidate.WallNormal).GetSafeNormal2D();
    SetLedgeState(EIronOathLedgeState::CornerTurning); MulticastPlayV200Montage(EIronOathLedgeState::CornerTurning,CornerDirectionSign,bCornerOuter,FVector2D::ZeroVector);
    OnCornerTurnStarted.Broadcast(CornerDirectionSign,bCornerOuter,Candidate.TopPoint); return true;
}
bool UIronOathLedgeComponent::TryCornerTurn(float DirectionSign)
{
    if (!bLedgeActive || (LedgeState!=EIronOathLedgeState::Hanging && LedgeState!=EIronOathLedgeState::Shimmying)) return false;
    const float S=DirectionSign>=0.f?1.f:-1.f;
    if (!GetOwner() || !GetOwner()->HasAuthority()) { ServerTryCornerTurn(S); return true; }
    FIronOathLedgeCandidate C; bool bOuter=false; if (!DetectCornerCandidate(S,C,bOuter)) return false; return StartCornerTurnServer(C,S>=0.f?1:-1,bOuter);
}
void UIronOathLedgeComponent::ServerTryCornerTurn_Implementation(float DirectionSign){ TryCornerTurn(DirectionSign); }

bool UIronOathLedgeComponent::StartTransferServer(const FIronOathLedgeCandidate& Candidate, float SideInput, float VerticalInput)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || !bLedgeActive || !Candidate.bValid) return false;
    if (LedgeState!=EIronOathLedgeState::Hanging && LedgeState!=EIronOathLedgeState::Shimmying) return false;
    PendingCandidate=Candidate; TransferInput=FVector2D(FMath::Clamp(SideInput,-1.f,1.f),FMath::Clamp(VerticalInput,-1.f,1.f)); TransferTargetTopWS=Candidate.TopPoint;
    CornerDirectionSign=0; bCornerOuter=false; ShimmyInput=0.f; TransitionStart=CharacterOwner->GetActorTransform(); TransitionElapsed=0.f;
    const float Distance=FVector::Dist(CharacterOwner->GetActorLocation(),Candidate.HangTarget); TransitionDuration=FMath::Clamp(TransferBaseSeconds + Distance/900.f,.34f,.82f);
    TransitionArcDirection=FVector::UpVector; SetLedgeState(EIronOathLedgeState::Transferring);
    MulticastPlayV200Montage(EIronOathLedgeState::Transferring,0,false,TransferInput); OnTransferStarted.Broadcast(TransferInput,Candidate.TopPoint,Distance); return true;
}
bool UIronOathLedgeComponent::TryLedgeTransfer(float SideInput, float VerticalInput)
{
    if (!bLedgeActive || (LedgeState!=EIronOathLedgeState::Hanging && LedgeState!=EIronOathLedgeState::Shimmying)) return false;
    if (FMath::Abs(SideInput)<.10f && FMath::Abs(VerticalInput)<.10f) return false;
    if (!GetOwner() || !GetOwner()->HasAuthority()) { ServerTryLedgeTransfer(SideInput,VerticalInput); return true; }
    FIronOathLedgeCandidate C; if (!DetectTransferTarget(SideInput,VerticalInput,C)) return false;
    if (bHistoricalRiskModelV201)
    {
        if (const UIronOathHealthDefenseComponent* H=CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>()) if (H->Stamina < MinimumStaminaForTransfer) return false;
        if (!SpendStamina(TransferStaminaCost)) return false;
        if (!RollGrip(ComputeTransferChance01(C))) { FailTransferToFall(SideInput,VerticalInput); return false; }
    }
    return StartTransferServer(C,SideInput,VerticalInput);
}
void UIronOathLedgeComponent::ServerTryLedgeTransfer_Implementation(float SideInput,float VerticalInput){ TryLedgeTransfer(SideInput,VerticalInput); }

void UIronOathLedgeComponent::DropFromLedge()
{
    if (!bLedgeActive) return; if (!GetOwner() || !GetOwner()->HasAuthority()) { ServerDropFromLedge(); return; }
    SetLedgeState(EIronOathLedgeState::Dropping); MulticastPlayLedgeMontage(EIronOathLedgeState::Dropping); FinishLedgeServer(true,false);
}
void UIronOathLedgeComponent::ServerDropFromLedge_Implementation(){ DropFromLedge(); }
void UIronOathLedgeComponent::CancelLedge(bool bDropToFall){ if (!GetOwner() || !GetOwner()->HasAuthority()) { ServerCancelLedge(bDropToFall); return; } FinishLedgeServer(bDropToFall,false); }
void UIronOathLedgeComponent::ServerCancelLedge_Implementation(bool bDropToFall){ FinishLedgeServer(bDropToFall,false); }

void UIronOathLedgeComponent::FinishLedgeServer(bool bDropToFall, bool bPreserveExternalMovement)
{
    if (!bLedgeActive && !bMovementCached) return;
    if (CharacterOwner) if (UIronOathHealthDefenseComponent* H=CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>()) H->SetStaminaRegenSuppressed(false);
    bLedgeActive=false; ShimmyInput=0.f; bCanClimbUp=false; LedgeProgress01=0.f; CornerDirectionSign=0; bCornerOuter=false; TransferInput=FVector2D::ZeroVector; TransferTargetTopWS=FVector::ZeroVector; PendingCandidate=FIronOathLedgeCandidate();
    SetLedgeState(EIronOathLedgeState::None); if (!bPreserveExternalMovement) RestoreMovement(bDropToFall); else bMovementCached=false; UpdateIKTargets();
}

void UIronOathLedgeComponent::TickGrabServer(float DeltaTime)
{
    TransitionElapsed+=DeltaTime; LedgeProgress01=FMath::Clamp(TransitionElapsed/FMath::Max(.01f,TransitionDuration),0.f,1.f); const float A=FMath::SmoothStep(0.f,1.f,LedgeProgress01);
    const FVector L=FMath::Lerp(TransitionStart.GetLocation(),HangTargetWS,A); const FQuat R=FQuat::Slerp(TransitionStart.GetRotation(),FaceRotation.Quaternion(),A);
    CharacterOwner->SetActorLocationAndRotation(L,R.Rotator(),false,nullptr,ETeleportType::None); if (LedgeProgress01>=1.f) { CharacterOwner->SetActorLocationAndRotation(HangTargetWS,FaceRotation,false,nullptr,ETeleportType::None); LedgeProgress01=0.f; SetLedgeState(EIronOathLedgeState::Hanging); }
}

void UIronOathLedgeComponent::TickShimmyServer(float DeltaTime)
{
    if (bHistoricalRiskModelV201) { DrainGripStamina(ShimmyStaminaPerSecond * FMath::Max(0.f,DeltaTime)); if (!bLedgeActive) return; }
    if (FMath::Abs(ShimmyInput)<.05f) { SetLedgeState(EIronOathLedgeState::Hanging); return; }
    const int32 Dir=ShimmyInput>=0.f?1:-1; const FVector Tangent=FVector::CrossProduct(LedgeWallNormalWS,FVector::UpVector).GetSafeNormal(); const FVector Proposed=HangTargetWS+Tangent*(ShimmyInput*ShimmySpeed*DeltaTime);
    FIronOathLedgeCandidate Candidate;
    if (!FindContinuation(Proposed,Candidate))
    {
        if (bAutoCornerFromShimmy) { FIronOathLedgeCandidate Corner; bool bOuter=false; if (DetectCornerCandidate(static_cast<float>(Dir),Corner,bOuter)) { StartCornerTurnServer(Corner,Dir,bOuter); return; } }
        ShimmyInput=0.f; SetLedgeState(EIronOathLedgeState::Hanging); return;
    }
    CommitCandidate(Candidate); const FVector NewLoc=FMath::VInterpTo(CharacterOwner->GetActorLocation(),HangTargetWS,DeltaTime,AlignmentInterpSpeed); const FRotator NewRot=FMath::RInterpTo(CharacterOwner->GetActorRotation(),FaceRotation,DeltaTime,AlignmentInterpSpeed);
    CharacterOwner->SetActorLocationAndRotation(NewLoc,NewRot,false,nullptr,ETeleportType::None); UpdateIKTargets();
}

void UIronOathLedgeComponent::TickHangServer(float DeltaTime)
{
    if (bHistoricalRiskModelV201) { DrainGripStamina(HangStaminaPerSecond * FMath::Max(0.f,DeltaTime)); if (!bLedgeActive) return; }
    if (FMath::Abs(ShimmyInput)>=.05f) { SetLedgeState(EIronOathLedgeState::Shimmying); TickShimmyServer(DeltaTime); return; }
    const FVector NewLoc=FMath::VInterpTo(CharacterOwner->GetActorLocation(),HangTargetWS,DeltaTime,AlignmentInterpSpeed); const FRotator NewRot=FMath::RInterpTo(CharacterOwner->GetActorRotation(),FaceRotation,DeltaTime,AlignmentInterpSpeed);
    CharacterOwner->SetActorLocationAndRotation(NewLoc,NewRot,false,nullptr,ETeleportType::None); if (UCharacterMovementComponent* M=CharacterOwner->GetCharacterMovement()) M->Velocity=FVector::ZeroVector; UpdateIKTargets();
}

void UIronOathLedgeComponent::TickClimbUpServer(float DeltaTime)
{
    TransitionElapsed+=DeltaTime; LedgeProgress01=FMath::Clamp(TransitionElapsed/FMath::Max(.01f,TransitionDuration),0.f,1.f); const float A=FMath::SmoothStep(0.f,1.f,LedgeProgress01); FVector L=FMath::Lerp(TransitionStart.GetLocation(),ClimbTargetWS,A);
    if (bUseProceduralClimbUp) L.Z+=FMath::Sin(PI*A)*ClimbArcHeight; CharacterOwner->SetActorLocationAndRotation(L,FaceRotation,false,nullptr,ETeleportType::None);
    if (LedgeProgress01>=1.f) { CharacterOwner->SetActorLocationAndRotation(ClimbTargetWS,FaceRotation,false,nullptr,ETeleportType::None); FinishLedgeServer(false,false); }
}

void UIronOathLedgeComponent::TickCornerTurnServer(float DeltaTime)
{
    if (!PendingCandidate.bValid) { SetLedgeState(EIronOathLedgeState::Hanging); return; }
    TransitionElapsed+=DeltaTime; LedgeProgress01=FMath::Clamp(TransitionElapsed/FMath::Max(.01f,TransitionDuration),0.f,1.f); const float A=FMath::SmoothStep(0.f,1.f,LedgeProgress01);
    FVector Target=FMath::Lerp(TransitionStart.GetLocation(),PendingCandidate.HangTarget,A); if (bCornerOuter && !TransitionArcDirection.IsNearlyZero()) Target += TransitionArcDirection * (FMath::Sin(PI*A)*OuterCornerArcCm);
    const FQuat R=FQuat::Slerp(TransitionStart.GetRotation(),PendingCandidate.FaceRotation.Quaternion(),A); FHitResult Hit;
    if (!CharacterOwner->SetActorLocationAndRotation(Target,R.Rotator(),true,&Hit,ETeleportType::None) && Hit.bBlockingHit) { CharacterOwner->SetActorTransform(TransitionStart,false,nullptr,ETeleportType::TeleportPhysics); PendingCandidate=FIronOathLedgeCandidate(); LedgeProgress01=0.f; CornerDirectionSign=0; bCornerOuter=false; SetLedgeState(EIronOathLedgeState::Hanging); return; }
    if (LedgeProgress01>=1.f) { CommitCandidate(PendingCandidate); CharacterOwner->SetActorLocationAndRotation(HangTargetWS,FaceRotation,false,nullptr,ETeleportType::None); PendingCandidate=FIronOathLedgeCandidate(); LedgeProgress01=0.f; CornerDirectionSign=0; bCornerOuter=false; SetLedgeState(EIronOathLedgeState::Hanging); UpdateIKTargets(); }
}

void UIronOathLedgeComponent::TickTransferServer(float DeltaTime)
{
    if (!PendingCandidate.bValid) { FinishLedgeServer(true,false); return; }
    TransitionElapsed+=DeltaTime; LedgeProgress01=FMath::Clamp(TransitionElapsed/FMath::Max(.01f,TransitionDuration),0.f,1.f); const float A=FMath::SmoothStep(0.f,1.f,LedgeProgress01);
    FVector Target=FMath::Lerp(TransitionStart.GetLocation(),PendingCandidate.HangTarget,A); Target.Z += FMath::Sin(PI*A)*(TransferArcHeightCm+FMath::Max(0.f,(PendingCandidate.HangTarget.Z-TransitionStart.GetLocation().Z)*.15f));
    const FQuat R=FQuat::Slerp(TransitionStart.GetRotation(),PendingCandidate.FaceRotation.Quaternion(),A); FHitResult Hit;
    const bool bMoved=CharacterOwner->SetActorLocationAndRotation(Target,R.Rotator(),true,&Hit,ETeleportType::None);
    if (!bMoved && Hit.bBlockingHit) { FinishLedgeServer(bDropIfTransferInterrupted,false); return; }
    if (LedgeProgress01>=1.f)
    {
        if (!IsCapsuleLocationClear(PendingCandidate.HangTarget)) { FinishLedgeServer(true,false); return; }
        CommitCandidate(PendingCandidate); CharacterOwner->SetActorLocationAndRotation(HangTargetWS,FaceRotation,false,nullptr,ETeleportType::None); PendingCandidate=FIronOathLedgeCandidate(); LedgeProgress01=0.f; TransferInput=FVector2D::ZeroVector; TransferTargetTopWS=FVector::ZeroVector; SetLedgeState(EIronOathLedgeState::Hanging); UpdateIKTargets();
        MulticastPlayV200Montage(EIronOathLedgeState::Hanging,0,false,FVector2D::ZeroVector);
    }
}

void UIronOathLedgeComponent::MulticastPlayLedgeMontage_Implementation(EIronOathLedgeState State)
{
    if (!CharacterOwner) CharacterOwner=Cast<ACharacter>(GetOwner()); if (!CharacterOwner || !CharacterOwner->GetMesh()) return; UAnimInstance* Anim=CharacterOwner->GetMesh()->GetAnimInstance(); if (!Anim) return; UAnimMontage* M=nullptr;
    if (State==EIronOathLedgeState::Grabbing && !GrabMontage.IsNull()) M=GrabMontage.LoadSynchronous(); else if (State==EIronOathLedgeState::ClimbingUp && !ClimbUpMontage.IsNull()) M=ClimbUpMontage.LoadSynchronous(); else if (State==EIronOathLedgeState::Dropping && !DropMontage.IsNull()) M=DropMontage.LoadSynchronous(); if (M) Anim->Montage_Play(M,1.f);
}

void UIronOathLedgeComponent::MulticastPlayV200Montage_Implementation(EIronOathLedgeState State, int32 DirectionSign, bool bOuter, FVector2D InTransferInput)
{
    if (!CharacterOwner) CharacterOwner=Cast<ACharacter>(GetOwner()); if (!CharacterOwner || !CharacterOwner->GetMesh()) return; UAnimInstance* Anim=CharacterOwner->GetMesh()->GetAnimInstance(); if (!Anim) return; UAnimMontage* M=nullptr;
    if (State==EIronOathLedgeState::CornerTurning)
    {
        if (bOuter) M=(DirectionSign<0?CornerOuterLeftMontage:CornerOuterRightMontage).LoadSynchronous(); else M=(DirectionSign<0?CornerInnerLeftMontage:CornerInnerRightMontage).LoadSynchronous();
    }
    else if (State==EIronOathLedgeState::Transferring)
    {
        if (FMath::Abs(InTransferInput.Y) > FMath::Abs(InTransferInput.X)) M=(InTransferInput.Y>=0.f?TransferUpMontage:TransferDownMontage).LoadSynchronous();
        else M=(InTransferInput.X<0.f?TransferLeftMontage:TransferRightMontage).LoadSynchronous();
    }
    else if (State==EIronOathLedgeState::Hanging && !TransferCatchMontage.IsNull()) M=TransferCatchMontage.LoadSynchronous();
    if (M) Anim->Montage_Play(M,1.f);
}

void UIronOathLedgeComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime,TickType,ThisTickFunction); if (!CharacterOwner) CharacterOwner=Cast<ACharacter>(GetOwner()); AutoGrabCooldownRemaining=FMath::Max(0.f,AutoGrabCooldownRemaining-DeltaTime);
    const float TargetAlpha=bLedgeActive?1.f:0.f; LedgeLayerAlpha=FMath::FInterpTo(LedgeLayerAlpha,TargetAlpha,DeltaTime,bLedgeActive?18.f:12.f);
    const bool bIKAllowed=bLedgeActive && LedgeState!=EIronOathLedgeState::Dropping && LedgeState!=EIronOathLedgeState::Transferring; LedgeIKAlpha=FMath::FInterpTo(LedgeIKAlpha,bIKAllowed?1.f:0.f,DeltaTime,16.f);
    if (!GetOwner() || !GetOwner()->HasAuthority() || !CharacterOwner) return;
    if (!bLedgeActive)
    {
        if (bAutoGrabWhileFalling && AutoGrabCooldownRemaining<=0.f && CanStartLedge()) { AutoGrabCooldownRemaining=AutoGrabRetrySeconds; FIronOathLedgeCandidate C; if (DetectLedge(C)) AttemptGrabServer(C); }
        return;
    }
    if (const UIronOathHealthDefenseComponent* H=CharacterOwner->FindComponentByClass<UIronOathHealthDefenseComponent>()) if (!H->IsAlive()) { FinishLedgeServer(false,true); return; }
    if (const UIronOathHitReactionComponent* R=CharacterOwner->FindComponentByClass<UIronOathHitReactionComponent>()) if (R->bInRagdoll || R->bRecoveryInProgress) { FinishLedgeServer(false,true); return; }
    if (const UIronOathSwimmingComponent* S=CharacterOwner->FindComponentByClass<UIronOathSwimmingComponent>()) if (S->bIsSwimming) { FinishLedgeServer(false,true); return; }
    switch(LedgeState)
    {
        case EIronOathLedgeState::Grabbing: TickGrabServer(DeltaTime); break;
        case EIronOathLedgeState::Hanging: TickHangServer(DeltaTime); break;
        case EIronOathLedgeState::Shimmying: TickShimmyServer(DeltaTime); break;
        case EIronOathLedgeState::ClimbingUp: TickClimbUpServer(DeltaTime); break;
        case EIronOathLedgeState::CornerTurning: TickCornerTurnServer(DeltaTime); break;
        case EIronOathLedgeState::Transferring: TickTransferServer(DeltaTime); break;
        default: break;
    }
}
