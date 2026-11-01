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
    if (bAutoLoadFemaleBV199Montages) LoadDefaultFemaleBV199Montages();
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
}

void UIronOathLedgeComponent::LoadDefaultFemaleBV199Montages()
{
    GrabMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(TEXT("/Game/IronOath/Characters/Female/Animations/LedgeV199/Montages/AM_FemaleB_Ledge_Grab_V199.AM_FemaleB_Ledge_Grab_V199")));
    ClimbUpMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(TEXT("/Game/IronOath/Characters/Female/Animations/LedgeV199/Montages/AM_FemaleB_Ledge_ClimbUp_V199.AM_FemaleB_Ledge_ClimbUp_V199")));
    DropMontage = TSoftObjectPtr<UAnimMontage>(FSoftObjectPath(TEXT("/Game/IronOath/Characters/Female/Animations/LedgeV199/Montages/AM_FemaleB_Ledge_Drop_V199.AM_FemaleB_Ledge_Drop_V199")));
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
    if (RelativeTop < MinRelativeTopHeight || RelativeTop > MaxRelativeTopHeight) return false;

    const FVector HangCenter = TopHit.ImpactPoint + WallNormal * HangWallOffset - FVector::UpVector * HangCenterBelowTop;
    if (!IsCapsuleLocationClear(HangCenter)) return false;

    FVector ClimbCenter = FVector::ZeroVector;
    const bool bStandClear = IsTopStandTargetClear(TopHit.ImpactPoint, WallNormal, ClimbCenter);
    const FVector FaceDir = -WallNormal;
    OutCandidate.bValid = true;
    OutCandidate.WallPoint = WallHit.ImpactPoint;
    OutCandidate.WallNormal = WallNormal;
    OutCandidate.TopPoint = TopHit.ImpactPoint;
    OutCandidate.HangTarget = HangCenter;
    OutCandidate.ClimbTarget = bStandClear ? ClimbCenter : FVector::ZeroVector;
    OutCandidate.FaceRotation = FaceDir.Rotation();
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

void UIronOathLedgeComponent::CacheMovement()
{
    if (bMovementCached || !CharacterOwner) return;
    if (UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement())
    {
        PreviousMovementMode = static_cast<uint8>(M->MovementMode);
        PreviousCustomMode = M->CustomMovementMode;
        PreviousMaxFlySpeed = M->MaxFlySpeed;
        PreviousBrakingFlying = M->BrakingDecelerationFlying;
        bMovementCached = true;
    }
}

void UIronOathLedgeComponent::ApplyHangMovementMode()
{
    if (!CharacterOwner) return;
    if (UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement())
    {
        M->StopMovementImmediately();
        M->SetMovementMode(MOVE_Flying);
        M->MaxFlySpeed = FMath::Max(ShimmySpeed, 100.f);
        M->BrakingDecelerationFlying = 4096.f;
        M->Velocity = FVector::ZeroVector;
    }
}

void UIronOathLedgeComponent::RestoreMovement(bool bDropToFall)
{
    if (!CharacterOwner || !bMovementCached) return;
    if (UCharacterMovementComponent* M = CharacterOwner->GetCharacterMovement())
    {
        M->MaxFlySpeed = PreviousMaxFlySpeed;
        M->BrakingDecelerationFlying = PreviousBrakingFlying;
        if (bDropToFall) M->SetMovementMode(MOVE_Falling);
        else if (PreviousMovementMode == MOVE_Falling || PreviousMovementMode == MOVE_Flying) M->SetMovementMode(MOVE_Walking);
        else M->SetMovementMode(static_cast<EMovementMode>(PreviousMovementMode), PreviousCustomMode);
    }
    bMovementCached = false;
}

void UIronOathLedgeComponent::SetLedgeState(EIronOathLedgeState NewState)
{
    if (LedgeState == NewState) return;
    const EIronOathLedgeState Prev = LedgeState;
    LedgeState = NewState;
    OnLedgeStateChanged.Broadcast(Prev, NewState);
}

void UIronOathLedgeComponent::UpdateIKTargets()
{
    if (!bLedgeActive) { LeftHandLedgeTargetWS = RightHandLedgeTargetWS = LeftFootLedgeTargetWS = RightFootLedgeTargetWS = FVector::ZeroVector; return; }
    const FVector Tangent = FVector::CrossProduct(LedgeWallNormalWS, FVector::UpVector).GetSafeNormal();
    const FVector SurfaceOut = LedgeWallNormalWS * SurfaceIKOffset;
    LeftHandLedgeTargetWS = LedgeTopPointWS - Tangent * (HandSpacing * 0.5f) + SurfaceOut;
    RightHandLedgeTargetWS = LedgeTopPointWS + Tangent * (HandSpacing * 0.5f) + SurfaceOut;
    const FVector FeetBase = LedgeTopPointWS - FVector::UpVector * FootBraceDrop + SurfaceOut;
    LeftFootLedgeTargetWS = FeetBase - Tangent * (FootSpacing * 0.5f);
    RightFootLedgeTargetWS = FeetBase + Tangent * (FootSpacing * 0.5f);
}

bool UIronOathLedgeComponent::StartLedgeServer(const FIronOathLedgeCandidate& Candidate)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || !Candidate.bValid || !CanStartLedge()) return false;
    if (UIronOathCombatComboComponent* Combat = CharacterOwner->FindComponentByClass<UIronOathCombatComboComponent>()) Combat->CancelCombat(true);
    if (UIronOathFallDamageComponent* Fall = CharacterOwner->FindComponentByClass<UIronOathFallDamageComponent>()) Fall->ResetFallState();
    CacheMovement(); ApplyHangMovementMode();
    LedgeWallNormalWS = Candidate.WallNormal;
    LedgeTopPointWS = Candidate.TopPoint;
    HangTargetWS = Candidate.HangTarget;
    ClimbTargetWS = Candidate.ClimbTarget;
    FaceRotation = Candidate.FaceRotation;
    bCanClimbUp = Candidate.bCanClimbUp;
    bLedgeActive = true; ShimmyInput = 0.f; LedgeProgress01 = 0.f;
    TransitionStart = CharacterOwner->GetActorTransform(); TransitionElapsed = 0.f; TransitionDuration = FMath::Max(0.05f, GrabSeconds);
    SetLedgeState(EIronOathLedgeState::Grabbing);
    MulticastPlayLedgeMontage(EIronOathLedgeState::Grabbing);
    UpdateIKTargets();
    return true;
}

bool UIronOathLedgeComponent::TryGrabLedge()
{
    if (!CharacterOwner) CharacterOwner = Cast<ACharacter>(GetOwner());
    if (!CanStartLedge()) return false;
    if (!GetOwner() || !GetOwner()->HasAuthority()) { ServerTryGrabLedge(); return true; }
    FIronOathLedgeCandidate Candidate; if (!DetectLedge(Candidate)) return false; return StartLedgeServer(Candidate);
}
void UIronOathLedgeComponent::ServerTryGrabLedge_Implementation() { FIronOathLedgeCandidate C; if (CanStartLedge() && DetectLedge(C)) StartLedgeServer(C); }

void UIronOathLedgeComponent::SetShimmyInput(float AxisValue)
{
    const float V = FMath::Clamp(AxisValue, -1.f, 1.f);
    if (!GetOwner() || !GetOwner()->HasAuthority()) { ShimmyInput = V; ServerSetShimmyInput(V); return; }
    ShimmyInput = V;
}
void UIronOathLedgeComponent::ServerSetShimmyInput_Implementation(float AxisValue) { ShimmyInput = FMath::Clamp(AxisValue, -1.f, 1.f); }

bool UIronOathLedgeComponent::TryClimbUp()
{
    if (!bLedgeActive || !bCanClimbUp || (LedgeState != EIronOathLedgeState::Hanging && LedgeState != EIronOathLedgeState::Shimmying)) return false;
    if (!GetOwner() || !GetOwner()->HasAuthority()) { ServerTryClimbUp(); return true; }
    FVector StandCenter; if (!IsTopStandTargetClear(LedgeTopPointWS, LedgeWallNormalWS, StandCenter)) { bCanClimbUp=false; return false; }
    ClimbTargetWS = StandCenter; ShimmyInput=0.f; TransitionStart=CharacterOwner->GetActorTransform(); TransitionElapsed=0.f; TransitionDuration=FMath::Max(.1f,ClimbUpSeconds);
    SetLedgeState(EIronOathLedgeState::ClimbingUp); MulticastPlayLedgeMontage(EIronOathLedgeState::ClimbingUp); return true;
}
void UIronOathLedgeComponent::ServerTryClimbUp_Implementation() { TryClimbUp(); }

void UIronOathLedgeComponent::DropFromLedge()
{
    if (!bLedgeActive) return;
    if (!GetOwner() || !GetOwner()->HasAuthority()) { ServerDropFromLedge(); return; }
    SetLedgeState(EIronOathLedgeState::Dropping); MulticastPlayLedgeMontage(EIronOathLedgeState::Dropping); FinishLedgeServer(true,false);
}
void UIronOathLedgeComponent::ServerDropFromLedge_Implementation() { DropFromLedge(); }

void UIronOathLedgeComponent::CancelLedge(bool bDropToFall)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) { ServerCancelLedge(bDropToFall); return; }
    FinishLedgeServer(bDropToFall,false);
}
void UIronOathLedgeComponent::ServerCancelLedge_Implementation(bool bDropToFall) { FinishLedgeServer(bDropToFall,false); }

void UIronOathLedgeComponent::FinishLedgeServer(bool bDropToFall, bool bPreserveExternalMovement)
{
    if (!bLedgeActive && !bMovementCached) return;
    bLedgeActive=false; ShimmyInput=0.f; bCanClimbUp=false; LedgeProgress01=0.f;
    SetLedgeState(EIronOathLedgeState::None);
    if (!bPreserveExternalMovement) RestoreMovement(bDropToFall); else bMovementCached=false;
    UpdateIKTargets();
}

void UIronOathLedgeComponent::TickGrabServer(float DeltaTime)
{
    TransitionElapsed += DeltaTime; LedgeProgress01=FMath::Clamp(TransitionElapsed/FMath::Max(.01f,TransitionDuration),0.f,1.f);
    const float A = FMath::SmoothStep(0.f,1.f,LedgeProgress01);
    const FVector L = FMath::Lerp(TransitionStart.GetLocation(),HangTargetWS,A);
    const FQuat R = FQuat::Slerp(TransitionStart.GetRotation(),FaceRotation.Quaternion(),A);
    CharacterOwner->SetActorLocationAndRotation(L,R.Rotator(),false,nullptr,ETeleportType::None);
    if (LedgeProgress01>=1.f) { CharacterOwner->SetActorLocationAndRotation(HangTargetWS,FaceRotation,false,nullptr,ETeleportType::None); LedgeProgress01=0.f; SetLedgeState(EIronOathLedgeState::Hanging); }
}

void UIronOathLedgeComponent::TickShimmyServer(float DeltaTime)
{
    if (FMath::Abs(ShimmyInput)<.05f) { SetLedgeState(EIronOathLedgeState::Hanging); return; }
    const FVector Tangent = FVector::CrossProduct(LedgeWallNormalWS,FVector::UpVector).GetSafeNormal();
    const FVector Proposed = HangTargetWS + Tangent * (ShimmyInput * ShimmySpeed * DeltaTime);
    FIronOathLedgeCandidate Candidate;
    if (!FindContinuation(Proposed,Candidate)) { ShimmyInput=0.f; SetLedgeState(EIronOathLedgeState::Hanging); return; }
    LedgeWallNormalWS=Candidate.WallNormal; LedgeTopPointWS=Candidate.TopPoint; HangTargetWS=Candidate.HangTarget; ClimbTargetWS=Candidate.ClimbTarget; FaceRotation=Candidate.FaceRotation; bCanClimbUp=Candidate.bCanClimbUp;
    const FVector NewLoc=FMath::VInterpTo(CharacterOwner->GetActorLocation(),HangTargetWS,DeltaTime,AlignmentInterpSpeed);
    const FRotator NewRot=FMath::RInterpTo(CharacterOwner->GetActorRotation(),FaceRotation,DeltaTime,AlignmentInterpSpeed);
    CharacterOwner->SetActorLocationAndRotation(NewLoc,NewRot,false,nullptr,ETeleportType::None);
    UpdateIKTargets();
}

void UIronOathLedgeComponent::TickHangServer(float DeltaTime)
{
    if (FMath::Abs(ShimmyInput)>=.05f) { SetLedgeState(EIronOathLedgeState::Shimmying); TickShimmyServer(DeltaTime); return; }
    const FVector NewLoc=FMath::VInterpTo(CharacterOwner->GetActorLocation(),HangTargetWS,DeltaTime,AlignmentInterpSpeed);
    const FRotator NewRot=FMath::RInterpTo(CharacterOwner->GetActorRotation(),FaceRotation,DeltaTime,AlignmentInterpSpeed);
    CharacterOwner->SetActorLocationAndRotation(NewLoc,NewRot,false,nullptr,ETeleportType::None);
    if (UCharacterMovementComponent* M=CharacterOwner->GetCharacterMovement()) M->Velocity=FVector::ZeroVector;
    UpdateIKTargets();
}

void UIronOathLedgeComponent::TickClimbUpServer(float DeltaTime)
{
    TransitionElapsed += DeltaTime; LedgeProgress01=FMath::Clamp(TransitionElapsed/FMath::Max(.01f,TransitionDuration),0.f,1.f);
    const float A=FMath::SmoothStep(0.f,1.f,LedgeProgress01);
    FVector L=FMath::Lerp(TransitionStart.GetLocation(),ClimbTargetWS,A);
    if (bUseProceduralClimbUp) L.Z += FMath::Sin(PI*A)*ClimbArcHeight;
    CharacterOwner->SetActorLocationAndRotation(L,FaceRotation,false,nullptr,ETeleportType::None);
    if (LedgeProgress01>=1.f) { CharacterOwner->SetActorLocationAndRotation(ClimbTargetWS,FaceRotation,false,nullptr,ETeleportType::None); FinishLedgeServer(false,false); }
}

void UIronOathLedgeComponent::MulticastPlayLedgeMontage_Implementation(EIronOathLedgeState State)
{
    if (!CharacterOwner) CharacterOwner=Cast<ACharacter>(GetOwner());
    if (!CharacterOwner || !CharacterOwner->GetMesh()) return;
    UAnimInstance* Anim=CharacterOwner->GetMesh()->GetAnimInstance(); if (!Anim) return;
    UAnimMontage* M=nullptr;
    if (State==EIronOathLedgeState::Grabbing && !GrabMontage.IsNull()) M=GrabMontage.LoadSynchronous();
    else if (State==EIronOathLedgeState::ClimbingUp && !ClimbUpMontage.IsNull()) M=ClimbUpMontage.LoadSynchronous();
    else if (State==EIronOathLedgeState::Dropping && !DropMontage.IsNull()) M=DropMontage.LoadSynchronous();
    if (M) Anim->Montage_Play(M,1.f);
}

void UIronOathLedgeComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime,TickType,ThisTickFunction);
    if (!CharacterOwner) CharacterOwner=Cast<ACharacter>(GetOwner());
    AutoGrabCooldownRemaining=FMath::Max(0.f,AutoGrabCooldownRemaining-DeltaTime);
    const float TargetAlpha=bLedgeActive?1.f:0.f;
    LedgeLayerAlpha=FMath::FInterpTo(LedgeLayerAlpha,TargetAlpha,DeltaTime,bLedgeActive?18.f:12.f);
    LedgeIKAlpha=FMath::FInterpTo(LedgeIKAlpha,(bLedgeActive && LedgeState!=EIronOathLedgeState::Dropping)?1.f:0.f,DeltaTime,16.f);
    if (!GetOwner() || !GetOwner()->HasAuthority() || !CharacterOwner) return;

    if (!bLedgeActive)
    {
        if (bAutoGrabWhileFalling && AutoGrabCooldownRemaining<=0.f && CanStartLedge())
        {
            AutoGrabCooldownRemaining=AutoGrabRetrySeconds; FIronOathLedgeCandidate C; if (DetectLedge(C)) StartLedgeServer(C);
        }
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
        default: break;
    }
}
