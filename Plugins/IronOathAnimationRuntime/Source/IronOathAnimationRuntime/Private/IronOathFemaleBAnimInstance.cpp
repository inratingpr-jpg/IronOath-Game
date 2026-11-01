#include "IronOathFemaleBAnimInstance.h"
#include "IronOathWeaponEquipComponent.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "IronOathHitReactionComponent.h"
#include "IronOathFallDamageComponent.h"
#include "IronOathSwimmingComponent.h"
#include "IronOathClimbingComponent.h"
#include "IronOathTraversalComponent.h"
#include "IronOathAgilityComponent.h"
#include "IronOathLedgeComponent.h"

void UIronOathFemaleBAnimInstance::NativeInitializeAnimation()
{
    Super::NativeInitializeAnimation();
    bWasInAir = false;
    MostNegativeFallSpeed = 0.f;
    LandingFlagRemaining = 0.f;
    bLastLandingWasHard = false;
    FootIKAlpha = 0.f;
    PelvisIKOffsetZ = 0.f;
    LeftFootIKOffset = RightFootIKOffset = FVector::ZeroVector;
    LeftFootIKRotation = RightFootIKRotation = FRotator::ZeroRotator;
    LeftFootGroundNormal = RightFootGroundNormal = FVector::UpVector;
    bLeftFootGrounded = bRightFootGrounded = false;
    GroundSlopeAngle = 0.f;
    LocomotionPlayRate = 1.f;
    StrideScaleSuggested = 1.f;
    LeftFootPlantCurve = RightFootPlantCurve = 0.f;
    LeftFootLockAlpha = RightFootLockAlpha = 0.f;
    LeftFootLockOffset = RightFootLockOffset = FVector::ZeroVector;
    bLeftFootLocked = bRightFootLocked = false;
    bLeftFootLockedInternal = bRightFootLockedInternal = false;
    LeftFootLockWorld = RightFootLockWorld = FVector::ZeroVector;
    PreviousSpeed = 0.f;
    StartFlagRemaining = StopFlagRemaining = PivotFlagRemaining = 0.f;
    bHadMovementInput = bStartLatched = bStopLatched = false;
    LastPivotAngle = 0.f;
    DesiredDirection = DirectionDeltaToInput = PivotAngle = MovementInputAmount = StopDistancePredicted = SpeedDelta = 0.f;
    bHasMovementInput = bIsStarting = bIsStopping = bIsPivoting = false;
    bPivotLeft = bPivotRight = bPivot180 = false;
    LocomotionPhase = EIronOathLocomotionPhase::Idle;
    CardinalDirection = EIronOathCardinalDirection::Forward;
    DirectionalBlendAngle = DirectionalWarpAngle = DirectionalWarpAlpha = 0.f;
    LowerBodyYawOffset = SpineCounterYaw01 = SpineCounterYaw02 = SpineCounterYaw03 = 0.f;
    DirectionalLeanRoll = DirectionalLeanPitch = 0.f;
    bDirectionalWarpActive = false;
    OctantDirection = EIronOathOctantDirection::Forward;
    AimYawRaw = AimPitchRaw = AimOffsetYaw = AimOffsetPitch = 0.f;
    AimOffsetAlpha = LookYaw = LookPitch = LookAlpha = UpperBodyLayerAlpha = 0.f;
    SpineLookYaw = SpineLookPitch = NeckLookYaw = NeckLookPitch = HeadLookYaw = HeadLookPitch = 0.f;
    bUpperBodyActive = false;
    AimModeBlendAlphaInternal = 0.f;
    HandIKAlpha = LeftHandIKAlpha = RightHandIKAlpha = 0.f;
    LeftHandGripTargetCS = RightHandGripTargetCS = FTransform::Identity;
    LeftElbowPoleCS = FVector(20.f,-35.f,5.f);
    RightElbowPoleCS = FVector(20.f,35.f,5.f);
    bTwoHandGripActive = bHandIKActive = false;
    RecoilAlpha = ToolImpactAlpha = 0.f;
    UpperBodyImpulseTranslationCS = FVector::ZeroVector;
    UpperBodyImpulseRotation = FRotator::ZeroRotator;
    RecoilStrengthInternal = ToolImpactStrengthInternal = 0.f;
    LeftFingerPoseResolved = RightFingerPoseResolved = EIronOathFingerPose::Relaxed;
    LeftFingerChannels = GetFingerPoseChannels(EIronOathFingerPose::Relaxed);
    RightFingerChannels = GetFingerPoseChannels(EIronOathFingerPose::Relaxed);
    LeftFingerPoseAlpha = RightFingerPoseAlpha = 0.f;
    bLeftFingerPoseActive = bRightFingerPoseActive = false;
    bManualLeftFingerPose = bManualRightFingerPose = false;
    bManualLeftFingerChannels = bManualRightFingerChannels = false;
    ManualLeftFingerWeight = ManualRightFingerWeight = 1.f;
    ActiveCombatAction = EIronOathCombatAction::None;
    CombatPhase = EIronOathCombatPhase::Idle;
    bCombatActionActive = bHitWindowOpen = bComboWindowOpen = bComboQueued = false;
    CombatComboIndex = CombatImpactSerial = 0;
    LastCombatImpactStrength = CombatLayerAlpha = CombatActionElapsed = 0.f;
    CombatStrengthInternal = 1.f;
    bRagdollPhysicsActive = false;
    bRagdollRecoveryActive = false;
    GetUpOrientationIndex = 0;
    bAgilityActive = bSprintVaultActive = false;
    AgilityAction = EIronOathAgilityAction::None;
    AgilityState = EIronOathAgilityState::Idle;
    AgilityProgress01 = AgilityLayerAlpha = AgilityActionSpeed = 0.f;
    bLedgeActive = false; LedgeState = EIronOathLedgeState::None; LedgeShimmyInput = LedgeProgress01 = LedgeLayerAlpha = LedgeIKAlpha = 0.f; bLedgeCanClimbUp = false;
    LedgeTopTargetCS = LedgeClimbTargetCS = LeftLedgeHandTargetCS = RightLedgeHandTargetCS = LeftLedgeFootTargetCS = RightLedgeFootTargetCS = FVector::ZeroVector;
    bLedgeCornerTurnActive = bLedgeTransferActive = false; LedgeCornerDirectionSign = 0; bLedgeCornerOuter = false; LedgeTransferInput = FVector2D::ZeroVector; LedgeTransferTargetCS = FVector::ZeroVector;
    bIsClimbing = false; ClimbState = EIronOathClimbState::None; ClimbAxis = ClimbSpeed = ClimbProgress01 = ClimbPhase01 = ClimbingLayerAlpha = ClimbIKAlpha = 0.f;
    LeftClimbHandTargetCS = RightClimbHandTargetCS = LeftClimbFootTargetCS = RightClimbFootTargetCS = FVector::ZeroVector;
    bIsSwimming = bIsUnderwater = bIsSurfaceSwimming = bHasWaterSurface = false;
    WaterSurfaceZ = SwimHeadDepth = SwimSpeed = SwimVerticalSpeed = SwimDirection = SwimPitch = SwimmingLayerAlpha = 0.f;
    SwimState = EIronOathSwimState::Dry;
}

bool UIronOathFemaleBAnimInstance::TraceFoot(const FName FootBone, FVector& OutOffsetCS, FRotator& OutRotationCS, FVector& OutNormalWS, FVector& OutPlantWorld, float& OutSlopeDeg) const
{
    USkeletalMeshComponent* Mesh = GetSkelMeshComponent();
    APawn* Pawn = TryGetPawnOwner();
    UWorld* World = GetWorld();
    if (!Mesh || !Pawn || !World || !Mesh->DoesSocketExist(FootBone))
    {
        return false;
    }

    const FVector FootWS = Mesh->GetSocketLocation(FootBone);
    const FVector Start = FootWS + FVector::UpVector * FootTraceUp;
    const FVector End = FootWS - FVector::UpVector * FootTraceDown;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(IronOathFootIK), false, Pawn);
    Params.AddIgnoredActor(Pawn);

    FHitResult Hit;
    if (!World->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Params) || !Hit.bBlockingHit)
    {
        return false;
    }

    const FVector N = Hit.ImpactNormal.GetSafeNormal();
    OutNormalWS = N;
    OutPlantWorld = FVector(FootWS.X, FootWS.Y, Hit.ImpactPoint.Z + FootSoleHeight);
    OutSlopeDeg = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(N, FVector::UpVector), -1.f, 1.f)));

    const float RawZ = OutPlantWorld.Z - FootWS.Z;
    const float ClampedZ = FMath::Clamp(RawZ, -MaxFootDown, MaxFootUp);
    const FVector WorldOffset = FVector::UpVector * ClampedZ;
    OutOffsetCS = Mesh->GetComponentTransform().InverseTransformVectorNoScale(WorldOffset);

    const FVector LocalN = Mesh->GetComponentTransform().InverseTransformVectorNoScale(N).GetSafeNormal();
    const float Pitch = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(-LocalN.X, FMath::Max(0.001f, LocalN.Z))), -MaxFootPitch, MaxFootPitch);
    const float Roll = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(LocalN.Y, FMath::Max(0.001f, LocalN.Z))), -MaxFootRoll, MaxFootRoll);
    OutRotationCS = FRotator(Pitch, 0.f, Roll);
    return true;
}

void UIronOathFemaleBAnimInstance::ResetFootIK(float DeltaSeconds)
{
    FootIKAlpha = FMath::FInterpTo(FootIKAlpha, 0.f, DeltaSeconds, FootIKAlphaInterpSpeed);
    PelvisIKOffsetZ = FMath::FInterpTo(PelvisIKOffsetZ, 0.f, DeltaSeconds, PelvisInterpSpeed);
    LeftFootIKOffset = FMath::VInterpTo(LeftFootIKOffset, FVector::ZeroVector, DeltaSeconds, FootLocationInterpSpeed);
    RightFootIKOffset = FMath::VInterpTo(RightFootIKOffset, FVector::ZeroVector, DeltaSeconds, FootLocationInterpSpeed);
    LeftFootIKRotation = FMath::RInterpTo(LeftFootIKRotation, FRotator::ZeroRotator, DeltaSeconds, FootRotationInterpSpeed);
    RightFootIKRotation = FMath::RInterpTo(RightFootIKRotation, FRotator::ZeroRotator, DeltaSeconds, FootRotationInterpSpeed);
    bLeftFootGrounded = bRightFootGrounded = false;
    GroundSlopeAngle = 0.f;
}

void UIronOathFemaleBAnimInstance::ResetFootLock(float DeltaSeconds)
{
    bLeftFootLockedInternal = bRightFootLockedInternal = false;
    bLeftFootLocked = bRightFootLocked = false;
    LeftFootLockAlpha = FMath::FInterpTo(LeftFootLockAlpha, 0.f, DeltaSeconds, FootUnlockInterpSpeed);
    RightFootLockAlpha = FMath::FInterpTo(RightFootLockAlpha, 0.f, DeltaSeconds, FootUnlockInterpSpeed);
    LeftFootLockOffset = FMath::VInterpTo(LeftFootLockOffset, FVector::ZeroVector, DeltaSeconds, FootUnlockInterpSpeed);
    RightFootLockOffset = FMath::VInterpTo(RightFootLockOffset, FVector::ZeroVector, DeltaSeconds, FootUnlockInterpSpeed);
}

float UIronOathFemaleBAnimInstance::GetReferenceGaitSpeed() const
{
    if (bIsCrouching) return FMath::Max(1.f, CrouchReferenceSpeed);
    if (bIsSprinting) return FMath::Max(1.f, SprintReferenceSpeed);
    return FMath::Max(1.f, Speed < RunGaitSwitchSpeed ? WalkReferenceSpeed : RunReferenceSpeed);
}

void UIronOathFemaleBAnimInstance::UpdateStrideCalibration(float DeltaSeconds)
{
    float TargetPlayRate = 1.f;
    float TargetStride = 1.f;
    if (bShouldMove && !bIsInAir && !bIsStarting && !bIsStopping && !bIsPivoting)
    {
        const float RefSpeed = GetReferenceGaitSpeed();
        const float Ratio = Speed / FMath::Max(1.f, RefSpeed);
        TargetPlayRate = FMath::Clamp(Ratio, MinLocomotionPlayRate, MaxLocomotionPlayRate);
        TargetStride = FMath::Clamp(Ratio, MinSuggestedStrideScale, MaxSuggestedStrideScale);
    }
    LocomotionPlayRate = FMath::FInterpTo(LocomotionPlayRate, TargetPlayRate, DeltaSeconds, PlayRateInterpSpeed);
    StrideScaleSuggested = FMath::FInterpTo(StrideScaleSuggested, TargetStride, DeltaSeconds, PlayRateInterpSpeed);
}


EIronOathCardinalDirection UIronOathFemaleBAnimInstance::ResolveCardinal(float AngleDeg) const
{
    const float A = FMath::UnwindDegrees(AngleDeg);
    if (A >= -45.f && A < 45.f) return EIronOathCardinalDirection::Forward;
    if (A >= 45.f && A < 135.f) return EIronOathCardinalDirection::Right;
    if (A <= -45.f && A > -135.f) return EIronOathCardinalDirection::Left;
    return EIronOathCardinalDirection::Backward;
}

void UIronOathFemaleBAnimInstance::UpdateDirectionalTransitions(APawn* Pawn, UCharacterMovementComponent* Move, float DeltaSeconds)
{
    const float SafeDt = FMath::Max(0.0001f, DeltaSeconds);
    SpeedDelta = (Speed - PreviousSpeed) / SafeDt;

    const FVector InputAccel = Move ? FVector(Move->GetCurrentAcceleration().X, Move->GetCurrentAcceleration().Y, 0.f) : FVector::ZeroVector;
    const float MaxAccel = Move ? FMath::Max(1.f, Move->GetMaxAcceleration()) : 1.f;
    MovementInputAmount = FMath::Clamp(InputAccel.Size() / MaxAccel, 0.f, 1.f);
    bHasMovementInput = MovementInputAmount >= MovementInputThreshold;

    if (bHasMovementInput && Pawn)
    {
        const FVector LocalInput = Pawn->GetActorTransform().InverseTransformVectorNoScale(InputAccel.GetSafeNormal());
        DesiredDirection = FMath::RadiansToDegrees(FMath::Atan2(LocalInput.Y, LocalInput.X));
    }
    else
    {
        DesiredDirection = bShouldMove ? Direction : 0.f;
    }

    DirectionDeltaToInput = (bHasMovementInput && bShouldMove) ? FMath::FindDeltaAngleDegrees(Direction, DesiredDirection) : 0.f;
    CardinalDirection = ResolveCardinal(bHasMovementInput ? DesiredDirection : Direction);

    const bool bGroundedTransitionAllowed = !bIsInAir && !bIsCrouching && !bJustLanded;
    const bool bStartEdge = bGroundedTransitionAllowed && !bHadMovementInput && bHasMovementInput && Speed <= StartMaxSpeed;
    const bool bStopEdge = bGroundedTransitionAllowed && bHadMovementInput && !bHasMovementInput && PreviousSpeed >= StopMinSpeed;
    const float AbsDirDelta = FMath::Abs(DirectionDeltaToInput);
    const bool bPivotTrigger = bGroundedTransitionAllowed && bHasMovementInput && Speed >= PivotMinSpeed && AbsDirDelta >= PivotAngleThreshold;

    if (bStartEdge)
    {
        bStartLatched = true;
        bStopLatched = false;
        StartFlagRemaining = StartHoldTime;
    }
    if (bStopEdge)
    {
        bStopLatched = true;
        bStartLatched = false;
        StopFlagRemaining = StopHoldTime;
    }
    if (bPivotTrigger)
    {
        PivotFlagRemaining = FMath::Max(PivotFlagRemaining, PivotHoldTime);
        LastPivotAngle = DirectionDeltaToInput;
        bStartLatched = false;
        bStopLatched = false;
        StartFlagRemaining = 0.f;
        StopFlagRemaining = 0.f;
    }

    StartFlagRemaining = FMath::Max(0.f, StartFlagRemaining - DeltaSeconds);
    StopFlagRemaining = FMath::Max(0.f, StopFlagRemaining - DeltaSeconds);
    PivotFlagRemaining = FMath::Max(0.f, PivotFlagRemaining - DeltaSeconds);

    if (!bGroundedTransitionAllowed)
    {
        bStartLatched = bStopLatched = false;
        StartFlagRemaining = StopFlagRemaining = PivotFlagRemaining = 0.f;
    }
    if (!bHasMovementInput || Speed >= StartExitSpeed)
    {
        bStartLatched = false;
        if (Speed >= StartExitSpeed) StartFlagRemaining = 0.f;
    }
    if (bHasMovementInput || Speed <= MoveThreshold)
    {
        bStopLatched = false;
        if (bHasMovementInput || Speed <= MoveThreshold) StopFlagRemaining = 0.f;
    }

    bIsPivoting = PivotFlagRemaining > 0.f;
    bIsStarting = !bIsPivoting && (bStartLatched || StartFlagRemaining > 0.f) && bHasMovementInput;
    bIsStopping = !bIsPivoting && (bStopLatched || StopFlagRemaining > 0.f) && !bHasMovementInput && Speed > MoveThreshold;

    PivotAngle = bIsPivoting ? LastPivotAngle : 0.f;
    bPivotLeft = bIsPivoting && PivotAngle < 0.f;
    bPivotRight = bIsPivoting && PivotAngle > 0.f;
    bPivot180 = bIsPivoting && FMath::Abs(PivotAngle) >= Pivot180Threshold;

    const float BrakingDecel = Move ? FMath::Max(MinimumBrakingDeceleration, Move->BrakingDecelerationWalking) : MinimumBrakingDeceleration;
    StopDistancePredicted = (!bHasMovementInput && Speed > MoveThreshold) ? (Speed * Speed) / (2.f * FMath::Max(1.f, BrakingDecel)) : 0.f;

    if (bIsInAir) LocomotionPhase = EIronOathLocomotionPhase::Airborne;
    else if (bIsPivoting) LocomotionPhase = EIronOathLocomotionPhase::Pivoting;
    else if (bIsStarting) LocomotionPhase = EIronOathLocomotionPhase::Starting;
    else if (bIsStopping) LocomotionPhase = EIronOathLocomotionPhase::Stopping;
    else if (bShouldMove) LocomotionPhase = EIronOathLocomotionPhase::Moving;
    else LocomotionPhase = EIronOathLocomotionPhase::Idle;

    bHadMovementInput = bHasMovementInput;
    PreviousSpeed = Speed;
}


EIronOathOctantDirection UIronOathFemaleBAnimInstance::ResolveOctant(float AngleDeg) const
{
    const float A = FMath::UnwindDegrees(AngleDeg);
    if (A >= -22.5f && A < 22.5f) return EIronOathOctantDirection::Forward;
    if (A >= 22.5f && A < 67.5f) return EIronOathOctantDirection::ForwardRight;
    if (A >= 67.5f && A < 112.5f) return EIronOathOctantDirection::Right;
    if (A >= 112.5f && A < 157.5f) return EIronOathOctantDirection::BackwardRight;
    if (A >= 157.5f || A < -157.5f) return EIronOathOctantDirection::Backward;
    if (A >= -157.5f && A < -112.5f) return EIronOathOctantDirection::BackwardLeft;
    if (A >= -112.5f && A < -67.5f) return EIronOathOctantDirection::Left;
    return EIronOathOctantDirection::ForwardLeft;
}

void UIronOathFemaleBAnimInstance::UpdateDirectionalWarp(UCharacterMovementComponent* Move, float DeltaSeconds)
{
    const float SourceAngle = bHasMovementInput ? DesiredDirection : Direction;
    const float TargetBlend = FMath::UnwindDegrees(SourceAngle);
    const float BlendAlpha = FMath::Clamp(DeltaSeconds * DirectionalWarpInterpSpeed, 0.f, 1.f);
    DirectionalBlendAngle = FMath::UnwindDegrees(DirectionalBlendAngle + FMath::FindDeltaAngleDegrees(DirectionalBlendAngle, TargetBlend) * BlendAlpha);
    OctantDirection = ResolveOctant(DirectionalBlendAngle);

    // The 8-way Blend Space already supplies the steady directional pose. Warp only the transient steering mismatch
    // between current velocity direction and requested input direction; this avoids double-warping diagonals.
    const float SteeringResidual = FMath::Clamp(DirectionDeltaToInput, -MaxDirectionalWarpAngle, MaxDirectionalWarpAngle);

    const bool bTransitioning = bIsStarting || bIsStopping || bIsPivoting || bTurnLeft90 || bTurnRight90;
    const bool bAllowed = !bIsInAir && !bTransitioning && Speed >= DirectionalWarpMinSpeed;
    float TargetAlpha = bAllowed ? 1.f : 0.f;
    if (bIsSprinting) TargetAlpha *= FMath::Clamp(SprintDirectionalWarpWeight,0.f,1.f);
    if (bIsCrouching) TargetAlpha *= FMath::Clamp(CrouchDirectionalWarpWeight,0.f,1.f);
    DirectionalWarpAlpha = FMath::FInterpTo(DirectionalWarpAlpha, TargetAlpha, DeltaSeconds, DirectionalWarpInterpSpeed);
    DirectionalWarpAngle = FMath::FInterpTo(DirectionalWarpAngle, bAllowed ? SteeringResidual : 0.f, DeltaSeconds, DirectionalWarpInterpSpeed);
    bDirectionalWarpActive = DirectionalWarpAlpha > 0.05f && FMath::Abs(DirectionalWarpAngle) > 0.25f;

    LowerBodyYawOffset = DirectionalWarpAngle * LowerBodyWarpWeight;
    const float CounterTotal = -LowerBodyYawOffset * SpineCounterWeight;
    SpineCounterYaw01 = CounterTotal * 0.46f;
    SpineCounterYaw02 = CounterTotal * 0.34f;
    SpineCounterYaw03 = CounterTotal * 0.20f;

    const FVector CurrentAccel = Move ? Move->GetCurrentAcceleration() : FVector::ZeroVector;
    FVector LocalAccel = FVector::ZeroVector;
    if (APawn* Pawn = TryGetPawnOwner()) LocalAccel = Pawn->GetActorTransform().InverseTransformVectorNoScale(CurrentAccel);
    const float MaxAccel = Move ? FMath::Max(1.f, Move->GetMaxAcceleration()) : 1.f;
    const float TargetRoll = bAllowed ? FMath::Clamp(-(LocalAccel.Y/MaxAccel)*MaxDirectionalLeanRoll,-MaxDirectionalLeanRoll,MaxDirectionalLeanRoll) : 0.f;
    const float TargetPitch = bAllowed ? FMath::Clamp((LocalAccel.X/MaxAccel)*MaxDirectionalLeanPitch,-MaxDirectionalLeanPitch,MaxDirectionalLeanPitch) : 0.f;
    DirectionalLeanRoll = FMath::FInterpTo(DirectionalLeanRoll, TargetRoll, DeltaSeconds, DirectionalLeanInterpSpeed);
    DirectionalLeanPitch = FMath::FInterpTo(DirectionalLeanPitch, TargetPitch, DeltaSeconds, DirectionalLeanInterpSpeed);
}

void UIronOathFemaleBAnimInstance::UpdateUpperBodyAimLook(APawn* Pawn, float DeltaSeconds)
{
    if (!Pawn)
    {
        AimYawRaw = AimPitchRaw = AimOffsetYaw = AimOffsetPitch = 0.f;
        AimOffsetAlpha = LookYaw = LookPitch = LookAlpha = UpperBodyLayerAlpha = 0.f;
        SpineLookYaw = SpineLookPitch = NeckLookYaw = NeckLookPitch = HeadLookYaw = HeadLookPitch = 0.f;
        bUpperBodyActive = false;
        AimModeBlendAlphaInternal = 0.f;
        return;
    }

    const FRotator ActorRot = Pawn->GetActorRotation();
    const FRotator BaseAim = Pawn->GetBaseAimRotation();
    AimYawRaw = FMath::FindDeltaAngleDegrees(ActorRot.Yaw, BaseAim.Yaw);
    AimPitchRaw = FRotator::NormalizeAxis(BaseAim.Pitch);

    float YawLimit = bShouldMove ? MaxAimYawMoving : MaxAimYawIdle;
    if (bIsSprinting) YawLimit = FMath::Min(YawLimit, MaxAimYawSprint);
    if (bIsStarting || bIsStopping || bIsPivoting || bTurnLeft90 || bTurnRight90)
        YawLimit = FMath::Min(YawLimit, MaxAimYawTransition);

    const float TargetAimYaw = FMath::Clamp(AimYawRaw, -YawLimit, YawLimit);
    const float TargetAimPitch = FMath::Clamp(AimPitchRaw, -MaxAimPitchDown, MaxAimPitchUp);
    AimOffsetYaw = FMath::FInterpTo(AimOffsetYaw, TargetAimYaw, DeltaSeconds, UpperBodyInterpSpeed);
    AimOffsetPitch = FMath::FInterpTo(AimOffsetPitch, TargetAimPitch, DeltaSeconds, UpperBodyInterpSpeed);

    const float TargetAimMode = (bEnableAimOffset && bAimModeRequested && !bIsInAir) ? 1.f : 0.f;
    AimModeBlendAlphaInternal = FMath::FInterpTo(AimModeBlendAlphaInternal, TargetAimMode, DeltaSeconds, AimModeBlendSpeed);
    float AimWeight = AimModeBlendAlphaInternal;
    if (bIsSprinting) AimWeight *= FMath::Clamp(SprintAimWeight, 0.f, 1.f);
    if (bIsCrouching) AimWeight *= FMath::Clamp(CrouchAimWeight, 0.f, 1.f);
    AimOffsetAlpha = FMath::Clamp(AimWeight, 0.f, 1.f);

    const float PassiveTarget = (bEnableCameraLook && !bIsInAir) ? (1.f - AimModeBlendAlphaInternal) * PassiveLookWeight : 0.f;
    LookAlpha = FMath::FInterpTo(LookAlpha, PassiveTarget, DeltaSeconds, AimModeBlendSpeed);
    const float TargetLookYaw = FMath::Clamp(AimYawRaw, -MaxLookYaw, MaxLookYaw);
    const float TargetLookPitch = FMath::Clamp(AimPitchRaw, -MaxLookPitchDown, MaxLookPitchUp);
    LookYaw = FMath::FInterpTo(LookYaw, TargetLookYaw, DeltaSeconds, UpperBodyInterpSpeed);
    LookPitch = FMath::FInterpTo(LookPitch, TargetLookPitch, DeltaSeconds, UpperBodyInterpSpeed);

    // Passive look distribution. These values are zero-weighted as Aim Offset fades in to avoid double rotation.
    const float L = FMath::Clamp(LookAlpha, 0.f, 1.f);
    SpineLookYaw = LookYaw * 0.24f * L;
    SpineLookPitch = LookPitch * 0.22f * L;
    NeckLookYaw = LookYaw * 0.31f * L;
    NeckLookPitch = LookPitch * 0.31f * L;
    HeadLookYaw = LookYaw * 0.45f * L;
    HeadLookPitch = LookPitch * 0.47f * L;

    const float CombatSuppression = FMath::Clamp(1.f - CombatLayerAlpha * CombatAimSuppression, 0.f, 1.f);
    AimOffsetAlpha *= CombatSuppression;
    LookAlpha *= CombatSuppression;
    SpineLookYaw *= CombatSuppression; SpineLookPitch *= CombatSuppression;
    NeckLookYaw *= CombatSuppression; NeckLookPitch *= CombatSuppression;
    HeadLookYaw *= CombatSuppression; HeadLookPitch *= CombatSuppression;
    UpperBodyLayerAlpha = FMath::Clamp(FMath::Max(FMath::Max(AimOffsetAlpha, LookAlpha), CombatLayerAlpha), 0.f, 1.f);
    bUpperBodyActive = UpperBodyLayerAlpha > 0.01f;
}

FIronOathFingerChannels UIronOathFemaleBAnimInstance::ClampFingerChannels(FIronOathFingerChannels In) const
{
    In.ThumbCurl = FMath::Clamp(In.ThumbCurl, 0.f, 1.f);
    In.IndexCurl = FMath::Clamp(In.IndexCurl, 0.f, 1.f);
    In.MiddleCurl = FMath::Clamp(In.MiddleCurl, 0.f, 1.f);
    In.RingCurl = FMath::Clamp(In.RingCurl, 0.f, 1.f);
    In.PinkyCurl = FMath::Clamp(In.PinkyCurl, 0.f, 1.f);
    In.Spread = FMath::Clamp(In.Spread, -1.f, 1.f);
    In.ThumbOpposition = FMath::Clamp(In.ThumbOpposition, 0.f, 1.f);
    return In;
}

FIronOathFingerChannels UIronOathFemaleBAnimInstance::InterpFingerChannels(const FIronOathFingerChannels& Current, const FIronOathFingerChannels& Target, float DeltaSeconds, float SpeedValue) const
{
    FIronOathFingerChannels O;
    O.ThumbCurl = FMath::FInterpTo(Current.ThumbCurl, Target.ThumbCurl, DeltaSeconds, SpeedValue);
    O.IndexCurl = FMath::FInterpTo(Current.IndexCurl, Target.IndexCurl, DeltaSeconds, SpeedValue);
    O.MiddleCurl = FMath::FInterpTo(Current.MiddleCurl, Target.MiddleCurl, DeltaSeconds, SpeedValue);
    O.RingCurl = FMath::FInterpTo(Current.RingCurl, Target.RingCurl, DeltaSeconds, SpeedValue);
    O.PinkyCurl = FMath::FInterpTo(Current.PinkyCurl, Target.PinkyCurl, DeltaSeconds, SpeedValue);
    O.Spread = FMath::FInterpTo(Current.Spread, Target.Spread, DeltaSeconds, SpeedValue);
    O.ThumbOpposition = FMath::FInterpTo(Current.ThumbOpposition, Target.ThumbOpposition, DeltaSeconds, SpeedValue);
    return ClampFingerChannels(O);
}

FIronOathFingerChannels UIronOathFemaleBAnimInstance::GetFingerPoseChannels(EIronOathFingerPose Pose) const
{
    FIronOathFingerChannels C;
    auto Set=[&](float T,float I,float M,float R,float P,float S,float O){C.ThumbCurl=T;C.IndexCurl=I;C.MiddleCurl=M;C.RingCurl=R;C.PinkyCurl=P;C.Spread=S;C.ThumbOpposition=O;};
    switch(Pose)
    {
        case EIronOathFingerPose::OpenPalm: Set(.04f,.02f,.02f,.02f,.03f,.45f,.18f); break;
        case EIronOathFingerPose::Fist: Set(.82f,.96f,.98f,.98f,1.f,-.05f,.86f); break;
        case EIronOathFingerPose::Knife1H: Set(.66f,.84f,.88f,.90f,.92f,-.06f,.76f); break;
        case EIronOathFingerPose::Sword1H: Set(.70f,.88f,.92f,.94f,.96f,-.08f,.78f); break;
        case EIronOathFingerPose::Axe1H: Set(.74f,.92f,.95f,.97f,.98f,-.10f,.80f); break;
        case EIronOathFingerPose::Hammer1H: Set(.76f,.92f,.96f,.97f,.99f,-.12f,.82f); break;
        case EIronOathFingerPose::TwoHandPrimary: Set(.74f,.90f,.94f,.96f,.98f,-.10f,.80f); break;
        case EIronOathFingerPose::TwoHandSupport: Set(.66f,.84f,.88f,.90f,.92f,-.05f,.76f); break;
        case EIronOathFingerPose::SpearPrimary: Set(.72f,.88f,.91f,.93f,.94f,-.04f,.76f); break;
        case EIronOathFingerPose::SpearSupport: Set(.60f,.76f,.80f,.82f,.84f,.02f,.70f); break;
        case EIronOathFingerPose::BowSupport: Set(.52f,.70f,.74f,.76f,.78f,.08f,.68f); break;
        case EIronOathFingerPose::BowDrawString: Set(.40f,.64f,.66f,.52f,.28f,.02f,.58f); break;
        case EIronOathFingerPose::CrossbowPrimary: Set(.70f,.86f,.90f,.92f,.94f,-.05f,.78f); break;
        case EIronOathFingerPose::CrossbowSupport: Set(.62f,.78f,.82f,.84f,.86f,.02f,.72f); break;
        case EIronOathFingerPose::ShieldGrip: Set(.76f,.92f,.94f,.96f,.98f,-.10f,.82f); break;
        case EIronOathFingerPose::TorchGrip: Set(.68f,.84f,.88f,.90f,.92f,-.02f,.76f); break;
        case EIronOathFingerPose::LanternHandle: Set(.45f,.58f,.64f,.66f,.68f,.08f,.55f); break;
        case EIronOathFingerPose::BottleSmall: Set(.62f,.72f,.76f,.78f,.80f,.04f,.72f); break;
        case EIronOathFingerPose::MedicinePinch: Set(.28f,.30f,.16f,.18f,.20f,.12f,.74f); break;
        case EIronOathFingerPose::BandageWork: Set(.34f,.42f,.46f,.48f,.50f,.18f,.58f); break;
        case EIronOathFingerPose::PickaxePrimary: Set(.78f,.94f,.96f,.98f,.99f,-.12f,.84f); break;
        case EIronOathFingerPose::PickaxeSupport: Set(.68f,.86f,.90f,.92f,.94f,-.06f,.78f); break;
        case EIronOathFingerPose::FishingPrimary: Set(.66f,.82f,.86f,.88f,.90f,-.02f,.74f); break;
        case EIronOathFingerPose::FishingSupport: Set(.56f,.70f,.74f,.76f,.78f,.06f,.68f); break;
        case EIronOathFingerPose::EdgeGrip: Set(.72f,.90f,.94f,.96f,.98f,-.10f,.82f); break;
        case EIronOathFingerPose::CarryBox: Set(.36f,.50f,.54f,.56f,.58f,.18f,.54f); break;
        case EIronOathFingerPose::PointIndex: Set(.54f,.04f,.82f,.88f,.92f,-.02f,.64f); break;
        case EIronOathFingerPose::Relaxed:
        default: Set(.18f,.14f,.16f,.18f,.22f,.12f,.28f); break;
    }
    return ClampFingerChannels(C);
}

EIronOathFingerPose UIronOathFemaleBAnimInstance::ResolveAutoFingerPose(bool bLeft) const
{
    switch(GripModeRequested)
    {
        case EIronOathHandGripMode::Knife: return bLeft ? EIronOathFingerPose::Relaxed : EIronOathFingerPose::Knife1H;
        case EIronOathHandGripMode::Sword: return bLeft ? EIronOathFingerPose::Relaxed : EIronOathFingerPose::Sword1H;
        case EIronOathHandGripMode::Axe: return bLeft ? EIronOathFingerPose::TwoHandSupport : EIronOathFingerPose::Axe1H;
        case EIronOathHandGripMode::Pickaxe: return bLeft ? EIronOathFingerPose::PickaxeSupport : EIronOathFingerPose::PickaxePrimary;
        case EIronOathHandGripMode::Spear: return bLeft ? EIronOathFingerPose::SpearSupport : EIronOathFingerPose::SpearPrimary;
        case EIronOathHandGripMode::CustomOneHand: return bLeft ? EIronOathFingerPose::Relaxed : EIronOathFingerPose::TwoHandPrimary;
        case EIronOathHandGripMode::CustomTwoHand: return bLeft ? EIronOathFingerPose::TwoHandSupport : EIronOathFingerPose::TwoHandPrimary;
        default: return EIronOathFingerPose::Relaxed;
    }
}

void UIronOathFemaleBAnimInstance::SetFingerPose(EIronOathFingerPose NewPose, bool bLeftHand, bool bRightHand, float BlendWeight)
{
    const float W=FMath::Clamp(BlendWeight,0.f,1.f);
    if(bLeftHand){ bManualLeftFingerPose=true; bManualLeftFingerChannels=false; ManualLeftFingerPose=NewPose; ManualLeftFingerWeight=W; }
    if(bRightHand){ bManualRightFingerPose=true; bManualRightFingerChannels=false; ManualRightFingerPose=NewPose; ManualRightFingerWeight=W; }
}

void UIronOathFemaleBAnimInstance::SetFingerChannels(bool bLeftHand, FIronOathFingerChannels Channels, float BlendWeight)
{
    const float W=FMath::Clamp(BlendWeight,0.f,1.f);
    if(bLeftHand){ bManualLeftFingerChannels=true; bManualLeftFingerPose=false; ManualLeftFingerChannels=ClampFingerChannels(Channels); ManualLeftFingerWeight=W; }
    else { bManualRightFingerChannels=true; bManualRightFingerPose=false; ManualRightFingerChannels=ClampFingerChannels(Channels); ManualRightFingerWeight=W; }
}

void UIronOathFemaleBAnimInstance::ClearFingerPoseOverride(bool bLeftHand, bool bRightHand)
{
    if(bLeftHand){ bManualLeftFingerPose=false; bManualLeftFingerChannels=false; ManualLeftFingerWeight=1.f; }
    if(bRightHand){ bManualRightFingerPose=false; bManualRightFingerChannels=false; ManualRightFingerWeight=1.f; }
}

void UIronOathFemaleBAnimInstance::ResetFingerGrip(float DeltaSeconds)
{
    LeftFingerPoseAlpha=FMath::FInterpTo(LeftFingerPoseAlpha,0.f,DeltaSeconds,FingerReleaseInterpSpeed);
    RightFingerPoseAlpha=FMath::FInterpTo(RightFingerPoseAlpha,0.f,DeltaSeconds,FingerReleaseInterpSpeed);
    bLeftFingerPoseActive=LeftFingerPoseAlpha>0.01f;
    bRightFingerPoseActive=RightFingerPoseAlpha>0.01f;
    if (APawn* OwnerPawn = TryGetPawnOwner())
    {
        if (UIronOathWeaponEquipComponent* Equip = OwnerPawn->FindComponentByClass<UIronOathWeaponEquipComponent>())
        {
            if (Equip->ActiveWeaponProfile)
            {
                const FIOFingerCurlProfile& L = Equip->LeftHandPose;
                const FIOFingerCurlProfile& R = Equip->RightHandPose;
                LeftFingerChannels.ThumbCurl=L.ThumbCurl; LeftFingerChannels.ThumbOpposition=L.ThumbOpposition;
                LeftFingerChannels.IndexCurl=L.IndexCurl; LeftFingerChannels.MiddleCurl=L.MiddleCurl;
                LeftFingerChannels.RingCurl=L.RingCurl; LeftFingerChannels.PinkyCurl=L.PinkyCurl;
                RightFingerChannels.ThumbCurl=R.ThumbCurl; RightFingerChannels.ThumbOpposition=R.ThumbOpposition;
                RightFingerChannels.IndexCurl=R.IndexCurl; RightFingerChannels.MiddleCurl=R.MiddleCurl;
                RightFingerChannels.RingCurl=R.RingCurl; RightFingerChannels.PinkyCurl=R.PinkyCurl;
                LeftFingerPoseAlpha=Equip->GripAlpha; RightFingerPoseAlpha=Equip->GripAlpha;
                bLeftFingerPoseActive=Equip->GripAlpha>0.01f; bRightFingerPoseActive=Equip->GripAlpha>0.01f;
            }
        }
    }
}

void UIronOathFemaleBAnimInstance::UpdateFingerGrip(float DeltaSeconds)
{
    if(!bEnableFingerGrip){ ResetFingerGrip(DeltaSeconds); return; }
    EIronOathFingerPose LP = bAutoFingerPoseFromGripMode ? ResolveAutoFingerPose(true) : EIronOathFingerPose::Relaxed;
    EIronOathFingerPose RP = bAutoFingerPoseFromGripMode ? ResolveAutoFingerPose(false) : EIronOathFingerPose::Relaxed;
    FIronOathFingerChannels LT=GetFingerPoseChannels(LP), RT=GetFingerPoseChannels(RP);
    float LW=DefaultFingerLayerWeight, RW=DefaultFingerLayerWeight;
    if(bManualLeftFingerPose){ LP=ManualLeftFingerPose; LT=GetFingerPoseChannels(LP); LW*=ManualLeftFingerWeight; }
    else if(bManualLeftFingerChannels){ LT=ManualLeftFingerChannels; LW*=ManualLeftFingerWeight; }
    if(bManualRightFingerPose){ RP=ManualRightFingerPose; RT=GetFingerPoseChannels(RP); RW*=ManualRightFingerWeight; }
    else if(bManualRightFingerChannels){ RT=ManualRightFingerChannels; RW*=ManualRightFingerWeight; }
    if(bIsSprinting){ LW*=SprintFingerWeight; RW*=SprintFingerWeight; }
    if(bIsInAir){ LW*=AirborneFingerWeight; RW*=AirborneFingerWeight; }
    LW=FMath::Clamp(LW,0.f,1.f); RW=FMath::Clamp(RW,0.f,1.f);
    LeftFingerPoseResolved=LP; RightFingerPoseResolved=RP;
    LeftFingerChannels=InterpFingerChannels(LeftFingerChannels,LT,DeltaSeconds,FingerPoseInterpSpeed);
    RightFingerChannels=InterpFingerChannels(RightFingerChannels,RT,DeltaSeconds,FingerPoseInterpSpeed);
    LeftFingerPoseAlpha=FMath::FInterpTo(LeftFingerPoseAlpha,LW,DeltaSeconds,FingerPoseInterpSpeed);
    RightFingerPoseAlpha=FMath::FInterpTo(RightFingerPoseAlpha,RW,DeltaSeconds,FingerPoseInterpSpeed);
    bLeftFingerPoseActive=LeftFingerPoseAlpha>0.01f;
    bRightFingerPoseActive=RightFingerPoseAlpha>0.01f;
}

bool UIronOathFemaleBAnimInstance::IsTwoHandGripMode(EIronOathHandGripMode Mode) const
{
    return Mode == EIronOathHandGripMode::Axe ||
           Mode == EIronOathHandGripMode::Pickaxe ||
           Mode == EIronOathHandGripMode::Spear ||
           Mode == EIronOathHandGripMode::CustomTwoHand;
}

float UIronOathFemaleBAnimInstance::GetGripModeRecoilScale(EIronOathHandGripMode Mode) const
{
    switch (Mode)
    {
        case EIronOathHandGripMode::Knife: return 0.15f;
        case EIronOathHandGripMode::Sword: return 0.10f;
        case EIronOathHandGripMode::Axe: return 0.10f;
        case EIronOathHandGripMode::Pickaxe: return 0.05f;
        case EIronOathHandGripMode::Spear: return 0.10f;
        case EIronOathHandGripMode::CustomOneHand:
        case EIronOathHandGripMode::CustomTwoHand: return 1.f;
        default: return 0.f;
    }
}

float UIronOathFemaleBAnimInstance::GetGripModeImpactScale(EIronOathHandGripMode Mode) const
{
    switch (Mode)
    {
        case EIronOathHandGripMode::Knife: return 0.45f;
        case EIronOathHandGripMode::Sword: return 0.65f;
        case EIronOathHandGripMode::Axe: return 1.f;
        case EIronOathHandGripMode::Pickaxe: return 1.f;
        case EIronOathHandGripMode::Spear: return 0.70f;
        case EIronOathHandGripMode::CustomOneHand:
        case EIronOathHandGripMode::CustomTwoHand: return 1.f;
        default: return 0.f;
    }
}

void UIronOathFemaleBAnimInstance::SetHandGripMode(EIronOathHandGripMode NewMode, bool bEnabled, bool bUseRightHandIK)
{
    GripModeRequested = NewMode;
    bHandIKRequested = bEnabled && NewMode != EIronOathHandGripMode::None;
    bRightHandIKRequested = bHandIKRequested && bUseRightHandIK;
}

void UIronOathFemaleBAnimInstance::SetHandGripTargetsComponentSpace(FTransform InRightTargetCS, FTransform InLeftTargetCS, FVector InRightElbowPoleCS, FVector InLeftElbowPoleCS)
{
    RightHandGripTargetCS = InRightTargetCS;
    LeftHandGripTargetCS = InLeftTargetCS;
    RightElbowPoleCS = InRightElbowPoleCS;
    LeftElbowPoleCS = InLeftElbowPoleCS;
}

void UIronOathFemaleBAnimInstance::SetHandGripTargetsWorldSpace(FTransform InRightTargetWS, FTransform InLeftTargetWS, FVector InRightElbowPoleWS, FVector InLeftElbowPoleWS)
{
    USkeletalMeshComponent* Mesh = GetSkelMeshComponent();
    if (!Mesh) return;
    const FTransform ComponentWorld = Mesh->GetComponentTransform();
    RightHandGripTargetCS = InRightTargetWS.GetRelativeTransform(ComponentWorld);
    LeftHandGripTargetCS = InLeftTargetWS.GetRelativeTransform(ComponentWorld);
    RightElbowPoleCS = ComponentWorld.InverseTransformPosition(InRightElbowPoleWS);
    LeftElbowPoleCS = ComponentWorld.InverseTransformPosition(InLeftElbowPoleWS);
}

void UIronOathFemaleBAnimInstance::ClearHandGrip()
{
    bHandIKRequested = false;
    bRightHandIKRequested = false;
    GripModeRequested = EIronOathHandGripMode::None;
}

void UIronOathFemaleBAnimInstance::TriggerUpperBodyRecoil(float Strength)
{
    const float Scaled = FMath::Clamp(Strength, 0.f, 2.f) * GetGripModeRecoilScale(GripModeRequested);
    RecoilStrengthInternal = FMath::Max(RecoilStrengthInternal, Scaled);
}

void UIronOathFemaleBAnimInstance::TriggerToolImpact(float Strength)
{
    const float Scaled = FMath::Clamp(Strength, 0.f, 2.f) * GetGripModeImpactScale(GripModeRequested);
    ToolImpactStrengthInternal = FMath::Max(ToolImpactStrengthInternal, Scaled);
}



EIronOathHandGripMode UIronOathFemaleBAnimInstance::GripModeForCombatAction(EIronOathCombatAction Action) const
{
    switch (Action)
    {
        case EIronOathCombatAction::KnifeLight1:
        case EIronOathCombatAction::KnifeLight2:
        case EIronOathCombatAction::KnifeHeavy: return EIronOathHandGripMode::Knife;
        case EIronOathCombatAction::SwordLight1:
        case EIronOathCombatAction::SwordLight2:
        case EIronOathCombatAction::SwordHeavy: return EIronOathHandGripMode::Sword;
        case EIronOathCombatAction::AxeLight:
        case EIronOathCombatAction::AxeHeavy:
        case EIronOathCombatAction::AxeChopWood: return EIronOathHandGripMode::Axe;
        case EIronOathCombatAction::PickaxeMine:
        case EIronOathCombatAction::PickaxeCombat: return EIronOathHandGripMode::Pickaxe;
        case EIronOathCombatAction::SpearThrust1:
        case EIronOathCombatAction::SpearThrust2:
        case EIronOathCombatAction::SpearHeavyThrust:
        case EIronOathCombatAction::SpearSweep: return EIronOathHandGripMode::Spear;
        default: return EIronOathHandGripMode::None;
    }
}

void UIronOathFemaleBAnimInstance::BeginCombatAction(EIronOathCombatAction NewAction, int32 NewComboIndex, float Strength)
{
    ActiveCombatAction = NewAction;
    CombatComboIndex = FMath::Max(0, NewComboIndex);
    CombatStrengthInternal = FMath::Clamp(Strength, 0.05f, 2.f);
    CombatPhase = NewAction == EIronOathCombatAction::None ? EIronOathCombatPhase::Idle : EIronOathCombatPhase::Windup;
    bCombatActionActive = NewAction != EIronOathCombatAction::None;
    bHitWindowOpen = false;
    bComboWindowOpen = false;
    bComboQueued = false;
    CombatActionElapsed = 0.f;
    if (bCombatActionActive)
    {
        const EIronOathHandGripMode AutoGrip = GripModeForCombatAction(NewAction);
        if (AutoGrip != EIronOathHandGripMode::None) SetHandGripMode(AutoGrip, true, false);
    }
}

void UIronOathFemaleBAnimInstance::EndCombatAction(bool bInterrupted)
{
    bCombatActionActive = false;
    bHitWindowOpen = false;
    bComboWindowOpen = false;
    bComboQueued = false;
    CombatPhase = EIronOathCombatPhase::Idle;
    ActiveCombatAction = EIronOathCombatAction::None;
    CombatComboIndex = 0;
    CombatActionElapsed = 0.f;
    CombatStrengthInternal = 1.f;
    if (bInterrupted) ToolImpactStrengthInternal = 0.f;
}

void UIronOathFemaleBAnimInstance::SetCombatHitWindow(bool bOpen)
{
    if (!bCombatActionActive) return;
    bHitWindowOpen = bOpen;
    CombatPhase = bOpen ? EIronOathCombatPhase::Active : EIronOathCombatPhase::Recovery;
}

void UIronOathFemaleBAnimInstance::SetCombatComboWindow(bool bOpen)
{
    if (!bCombatActionActive) return;
    bComboWindowOpen = bOpen;
    if (!bOpen && bComboQueued)
    {
        // Keep queued input latched until gameplay consumes it or action ends.
    }
}

bool UIronOathFemaleBAnimInstance::QueueComboInput()
{
    if (!bCombatActionActive) return false;
    bComboQueued = true;
    return bComboWindowOpen;
}

bool UIronOathFemaleBAnimInstance::ConsumeQueuedCombo()
{
    if (!bCombatActionActive || !bComboWindowOpen || !bComboQueued) return false;
    bComboQueued = false;
    return true;
}

void UIronOathFemaleBAnimInstance::NotifyCombatImpact(float Strength)
{
    if (!bCombatActionActive) return;
    LastCombatImpactStrength = FMath::Clamp(Strength * CombatStrengthInternal, 0.f, 2.f);
    ++CombatImpactSerial;
    TriggerToolImpact(LastCombatImpactStrength);
}

void UIronOathFemaleBAnimInstance::UpdateCombatAction(float DeltaSeconds)
{
    const float Target = bCombatActionActive ? 1.f : 0.f;
    CombatLayerAlpha = FMath::FInterpTo(CombatLayerAlpha, Target, DeltaSeconds, CombatLayerInterpSpeed);
    if (!bCombatActionActive) return;
    CombatActionElapsed += FMath::Max(0.f, DeltaSeconds);
    if (CombatActionElapsed >= FMath::Max(0.25f, CombatFailSafeSeconds))
    {
        EndCombatAction(true);
    }
}

void UIronOathFemaleBAnimInstance::ResetHandIK(float DeltaSeconds)
{
    HandIKAlpha = FMath::FInterpTo(HandIKAlpha, 0.f, DeltaSeconds, HandReleaseInterpSpeed);
    LeftHandIKAlpha = FMath::FInterpTo(LeftHandIKAlpha, 0.f, DeltaSeconds, HandReleaseInterpSpeed);
    RightHandIKAlpha = FMath::FInterpTo(RightHandIKAlpha, 0.f, DeltaSeconds, HandReleaseInterpSpeed);
    bTwoHandGripActive = false;
    bHandIKActive = HandIKAlpha > 0.01f || LeftHandIKAlpha > 0.01f || RightHandIKAlpha > 0.01f;
}

void UIronOathFemaleBAnimInstance::UpdateHandIKAndImpulses(float DeltaSeconds)
{
    if (APawn* OwnerPawn = TryGetPawnOwner())
    {
        if (UIronOathWeaponEquipComponent* Equip = OwnerPawn->FindComponentByClass<UIronOathWeaponEquipComponent>())
        {
            if (Equip->ActiveWeaponProfile)
            {
                const FIOWeaponAttachmentProfile& Profile = Equip->ActiveWeaponProfile->Profile;
                const EIronOathHandGripMode WeaponGripMode =
                    Profile.EquipMode == EIOWeaponEquipMode::TwoHanded ? EIronOathHandGripMode::CustomTwoHand :
                    (Profile.WeaponType == EIOWeaponType::Sword ? EIronOathHandGripMode::Sword :
                    (Profile.WeaponType == EIOWeaponType::Axe ? EIronOathHandGripMode::Axe :
                    (Profile.WeaponType == EIOWeaponType::Spear || Profile.WeaponType == EIOWeaponType::Polearm ? EIronOathHandGripMode::Spear :
                    (Profile.WeaponType == EIOWeaponType::Dagger ? EIronOathHandGripMode::Knife : EIronOathHandGripMode::CustomOneHand))));
                GripModeRequested = WeaponGripMode;
                bHandIKRequested = Profile.bEnableSupportHandIK;
                bRightHandIKRequested = Profile.bEnableSupportHandIK && Profile.SupportHand == EIOWeaponHand::Right;
                if (Profile.bEnableSupportHandIK)
                {
                    USkeletalMeshComponent* Mesh = GetSkelMeshComponent();
                    if (Mesh)
                    {
                        const FTransform PrimaryTarget = Mesh->GetSocketTransform(Profile.ActiveHandSocket);
                        const FTransform SupportTarget = Equip->GetSupportHandIKWorldTransform();
                        const FTransform LeftSocket = Mesh->GetSocketTransform(TEXT("SCK_Hand_L_Primary"));
                        const FTransform RightSocket = Mesh->GetSocketTransform(TEXT("SCK_Hand_R_Primary"));
                        const FTransform RightTarget = Profile.SupportHand == EIOWeaponHand::Right ? SupportTarget : PrimaryTarget;
                        const FTransform LeftTarget = Profile.SupportHand == EIOWeaponHand::Left ? SupportTarget : LeftSocket;
                        const FVector RightPole = Mesh->GetComponentTransform().TransformPosition(FVector(20.f, 35.f, 5.f));
                        const FVector LeftPole = Mesh->GetComponentTransform().TransformPosition(FVector(20.f, -35.f, 5.f));
                        SetHandGripTargetsWorldSpace(RightTarget, LeftTarget, RightPole, LeftPole);
                    }
                }
            }
        }
    }
    const bool bValidMode = GripModeRequested != EIronOathHandGripMode::None;
    const bool bRequested = bHandIKRequested && bValidMode;
    bTwoHandGripActive = bRequested && IsTwoHandGripMode(GripModeRequested);

    float ModeWeight = 1.f;
    if (bIsSprinting) ModeWeight *= FMath::Clamp(SprintHandGripWeight, 0.f, 1.f);
    if (bIsInAir) ModeWeight *= FMath::Clamp(AirborneHandGripWeight, 0.f, 1.f);
    if (bIsStarting || bIsStopping || bIsPivoting) ModeWeight *= FMath::Clamp(TransitionHandGripWeight, 0.f, 1.f);

    const float TargetHand = bRequested ? ModeWeight : 0.f;
    const float TargetLeft = (bTwoHandGripActive && !bRightHandIKRequested) ? ModeWeight : 0.f;
    const float TargetRight = (bRequested && bRightHandIKRequested) ? ModeWeight : 0.f;
    const float InterpHand = TargetHand > HandIKAlpha ? HandGripInterpSpeed : HandReleaseInterpSpeed;
    const float InterpLeft = TargetLeft > LeftHandIKAlpha ? HandGripInterpSpeed : HandReleaseInterpSpeed;
    const float InterpRight = TargetRight > RightHandIKAlpha ? HandGripInterpSpeed : HandReleaseInterpSpeed;

    HandIKAlpha = FMath::FInterpTo(HandIKAlpha, TargetHand, DeltaSeconds, InterpHand);
    LeftHandIKAlpha = FMath::FInterpTo(LeftHandIKAlpha, TargetLeft, DeltaSeconds, InterpLeft);
    RightHandIKAlpha = FMath::FInterpTo(RightHandIKAlpha, TargetRight, DeltaSeconds, InterpRight);
    bHandIKActive = HandIKAlpha > 0.01f || LeftHandIKAlpha > 0.01f || RightHandIKAlpha > 0.01f;

    RecoilStrengthInternal = FMath::FInterpTo(RecoilStrengthInternal, 0.f, DeltaSeconds, RecoilRecoverySpeed);
    ToolImpactStrengthInternal = FMath::FInterpTo(ToolImpactStrengthInternal, 0.f, DeltaSeconds, ToolImpactRecoverySpeed);
    RecoilAlpha = FMath::Clamp(RecoilStrengthInternal, 0.f, 1.f);
    ToolImpactAlpha = FMath::Clamp(ToolImpactStrengthInternal, 0.f, 1.f);

    const float RecoilBack = -MaxRecoilBackCm * RecoilStrengthInternal;
    const float ImpactForward = MaxToolImpactForwardCm * ToolImpactStrengthInternal;
    UpperBodyImpulseTranslationCS = FVector(RecoilBack + ImpactForward, 0.f, 0.f);
    UpperBodyImpulseRotation = FRotator(
        -MaxRecoilPitchDeg * RecoilStrengthInternal + MaxToolImpactPitchDeg * ToolImpactStrengthInternal,
        0.f,
        0.f);
}

void UIronOathFemaleBAnimInstance::UpdateFootLockForSide(bool bLeft, const FVector& CurrentFootWorld, const FVector& PlantWorld, bool bHasGround, float PlantCurve, float DeltaSeconds)
{
    USkeletalMeshComponent* Mesh = GetSkelMeshComponent();
    if (!Mesh) return;

    bool& bLockedInternal = bLeft ? bLeftFootLockedInternal : bRightFootLockedInternal;
    FVector& LockWorld = bLeft ? LeftFootLockWorld : RightFootLockWorld;
    float& LockAlpha = bLeft ? LeftFootLockAlpha : RightFootLockAlpha;
    FVector& LockOffset = bLeft ? LeftFootLockOffset : RightFootLockOffset;
    bool& bLockedPublic = bLeft ? bLeftFootLocked : bRightFootLocked;

    const bool bTurning = bTurnLeft90 || bTurnRight90 || bIsPivoting;
    const bool bCurvePlant = bEnableCurveFootLock && PlantCurve >= FootPlantCurveThreshold;
    const bool bAllowLock = bHasGround && !bIsInAir && !bTurning && FootIKAlpha > 0.05f && bCurvePlant;

    float ModeWeight = 1.f;
    if (bIsSprinting) ModeWeight *= FMath::Clamp(SprintFootLockWeight, 0.f, 1.f);
    if (bIsCrouching) ModeWeight *= FMath::Clamp(CrouchFootLockWeight, 0.f, 1.f);

    if (bAllowLock && !bLockedInternal)
    {
        bLockedInternal = true;
        LockWorld = FVector(CurrentFootWorld.X, CurrentFootWorld.Y, PlantWorld.Z);
    }

    FVector DesiredOffsetCS = FVector::ZeroVector;
    float TargetAlpha = 0.f;
    if (bLockedInternal)
    {
        FVector DeltaWS = LockWorld - CurrentFootWorld;
        DeltaWS.Z = 0.f; // vertical contact remains owned by FIX3 ground placement
        const float Correction = FVector(DeltaWS.X, DeltaWS.Y, 0.f).Size();
        const bool bForceRelease = !bAllowLock || Correction > MaxFootLockCorrection;
        if (bForceRelease)
        {
            bLockedInternal = false;
        }
        else
        {
            DesiredOffsetCS = Mesh->GetComponentTransform().InverseTransformVectorNoScale(DeltaWS);
            TargetAlpha = FMath::Clamp(PlantCurve * ModeWeight * FootIKAlpha, 0.f, 1.f);
        }
    }

    if (!bLockedInternal)
    {
        TargetAlpha = 0.f;
        DesiredOffsetCS = FVector::ZeroVector;
    }

    const float AlphaSpeed = TargetAlpha > LockAlpha ? FootLockInterpSpeed : FootUnlockInterpSpeed;
    LockAlpha = FMath::FInterpTo(LockAlpha, TargetAlpha, DeltaSeconds, AlphaSpeed);
    LockOffset = FMath::VInterpTo(LockOffset, DesiredOffsetCS, DeltaSeconds, AlphaSpeed);
    bLockedPublic = bLockedInternal && LockAlpha > 0.05f;
}

void UIronOathFemaleBAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
    Super::NativeUpdateAnimation(DeltaSeconds);

    APawn* Pawn = TryGetPawnOwner();
    if (!Pawn)
    {
        Speed = Direction = VerticalSpeed = Acceleration = YawDelta = 0.f;
        DesiredDirection = DirectionDeltaToInput = PivotAngle = MovementInputAmount = StopDistancePredicted = SpeedDelta = 0.f;
        bIsInAir = bIsCrouching = bIsSprinting = bShouldMove = false;
        bJustLanded = bHardLand = bTurnLeft90 = bTurnRight90 = false;
        bHasMovementInput = bIsStarting = bIsStopping = bIsPivoting = false;
        bPivotLeft = bPivotRight = bPivot180 = false;
        LocomotionPhase = EIronOathLocomotionPhase::Idle;
        CardinalDirection = EIronOathCardinalDirection::Forward;
        DirectionalBlendAngle = DirectionalWarpAngle = DirectionalWarpAlpha = 0.f;
        LowerBodyYawOffset = SpineCounterYaw01 = SpineCounterYaw02 = SpineCounterYaw03 = 0.f;
        DirectionalLeanRoll = DirectionalLeanPitch = 0.f;
        bDirectionalWarpActive = false;
        OctantDirection = EIronOathOctantDirection::Forward;
        AimYawRaw = AimPitchRaw = AimOffsetYaw = AimOffsetPitch = 0.f;
        AimOffsetAlpha = LookYaw = LookPitch = LookAlpha = UpperBodyLayerAlpha = 0.f;
        SpineLookYaw = SpineLookPitch = NeckLookYaw = NeckLookPitch = HeadLookYaw = HeadLookPitch = 0.f;
        bUpperBodyActive = false;
        AimModeBlendAlphaInternal = 0.f;
        HandIKAlpha = LeftHandIKAlpha = RightHandIKAlpha = 0.f;
        bTwoHandGripActive = bHandIKActive = false;
        RecoilAlpha = ToolImpactAlpha = 0.f;
        UpperBodyImpulseTranslationCS = FVector::ZeroVector;
        UpperBodyImpulseRotation = FRotator::ZeroRotator;
        RecoilStrengthInternal = ToolImpactStrengthInternal = 0.f;
        LeftFingerPoseResolved = RightFingerPoseResolved = EIronOathFingerPose::Relaxed;
        LeftFingerChannels = GetFingerPoseChannels(EIronOathFingerPose::Relaxed);
        RightFingerChannels = GetFingerPoseChannels(EIronOathFingerPose::Relaxed);
        LeftFingerPoseAlpha = RightFingerPoseAlpha = 0.f;
        bLeftFingerPoseActive = bRightFingerPoseActive = false;
        ActiveCombatAction = EIronOathCombatAction::None; CombatPhase = EIronOathCombatPhase::Idle;
        bCombatActionActive = bHitWindowOpen = bComboWindowOpen = bComboQueued = false;
        CombatComboIndex = 0; LastCombatImpactStrength = CombatLayerAlpha = CombatActionElapsed = 0.f; CombatStrengthInternal = 1.f;
        bRagdollPhysicsActive = false; bRagdollRecoveryActive = false; GetUpOrientationIndex = 0;
        bIsTraversing = false; TraversalType = EIronOathTraversalType::None; TraversalState = EIronOathTraversalState::Idle;
        TraversalHeightCm = TraversalDepthCm = TraversalProgress01 = TraversalLayerAlpha = 0.f;
        TraversalTopTargetCS = TraversalEndTargetCS = FVector::ZeroVector;
        bAgilityActive = bSprintVaultActive = false; AgilityAction = EIronOathAgilityAction::None; AgilityState = EIronOathAgilityState::Idle;
        AgilityProgress01 = AgilityLayerAlpha = AgilityActionSpeed = 0.f;
        bLedgeActive=false; LedgeState=EIronOathLedgeState::None; LedgeShimmyInput=LedgeProgress01=LedgeLayerAlpha=LedgeIKAlpha=0.f; bLedgeCanClimbUp=false;
        LedgeTopTargetCS=LedgeClimbTargetCS=LeftLedgeHandTargetCS=RightLedgeHandTargetCS=LeftLedgeFootTargetCS=RightLedgeFootTargetCS=FVector::ZeroVector;
        bIsClimbing = false; ClimbState = EIronOathClimbState::None; ClimbAxis = ClimbSpeed = ClimbProgress01 = ClimbPhase01 = ClimbingLayerAlpha = ClimbIKAlpha = 0.f;
        LeftClimbHandTargetCS = RightClimbHandTargetCS = LeftClimbFootTargetCS = RightClimbFootTargetCS = FVector::ZeroVector;
        bIsSwimming = bIsUnderwater = bIsSurfaceSwimming = bHasWaterSurface = false;
        WaterSurfaceZ = SwimHeadDepth = SwimSpeed = SwimVerticalSpeed = SwimDirection = SwimPitch = SwimmingLayerAlpha = 0.f;
        SwimState = EIronOathSwimState::Dry;
        PreviousSpeed = 0.f;
        StartFlagRemaining = StopFlagRemaining = PivotFlagRemaining = 0.f;
        bHadMovementInput = bStartLatched = bStopLatched = false;
        LocomotionPlayRate = StrideScaleSuggested = 1.f;
        LeftFootPlantCurve = RightFootPlantCurve = 0.f;
        ResetFootIK(DeltaSeconds);
        ResetFootLock(DeltaSeconds);
        return;
    }

    if (const UIronOathHitReactionComponent* Reaction = Pawn->FindComponentByClass<UIronOathHitReactionComponent>())
    {
        bRagdollPhysicsActive = Reaction->bInRagdoll;
        bRagdollRecoveryActive = Reaction->bRecoveryInProgress;
        GetUpOrientationIndex = static_cast<int32>(Reaction->CurrentGetUpOrientation);
    }
    else
    {
        bRagdollPhysicsActive = false;
        bRagdollRecoveryActive = false;
        GetUpOrientationIndex = 0;
    }

    if (const UIronOathFallDamageComponent* Fall = Pawn->FindComponentByClass<UIronOathFallDamageComponent>())
    {
        bFallLandingReactionActive = Fall->bLandingReactionActive;
        bLandingRollActive = Fall->bLandingRollActive;
        LastFallImpactSpeed = Fall->LastImpactSpeed;
        LastFallDamage = Fall->LastFallDamage;
        LastFallOutcomeIndex = static_cast<int32>(Fall->LastFallOutcome);
    }
    else
    {
        bFallLandingReactionActive = false;
        bLandingRollActive = false;
        LastFallImpactSpeed = 0.f;
        LastFallDamage = 0.f;
        LastFallOutcomeIndex = 0;
    }

    const FVector Velocity = Pawn->GetVelocity();
    const FVector GroundVelocity(Velocity.X, Velocity.Y, 0.f);
    Speed = GroundVelocity.Size();
    VerticalSpeed = Velocity.Z;
    bShouldMove = Speed > MoveThreshold;

    if (bShouldMove)
    {
        const FVector LocalVelocity = Pawn->GetActorTransform().InverseTransformVectorNoScale(GroundVelocity);
        Direction = FMath::RadiansToDegrees(FMath::Atan2(LocalVelocity.Y, LocalVelocity.X));
    }
    else Direction = 0.f;

    ACharacter* Character = Cast<ACharacter>(Pawn);
    UCharacterMovementComponent* Move = Character ? Character->GetCharacterMovement() : nullptr;

    if (const UIronOathTraversalComponent* Traversal = Pawn->FindComponentByClass<UIronOathTraversalComponent>())
    {
        bIsTraversing = Traversal->bIsTraversing;
        TraversalType = Traversal->CurrentTraversalType;
        TraversalState = Traversal->CurrentTraversalState;
        TraversalHeightCm = Traversal->ObstacleHeightCm;
        TraversalDepthCm = Traversal->ObstacleDepthCm;
        TraversalProgress01 = Traversal->TraversalProgress01;
        TraversalLayerAlpha = Traversal->TraversalLayerAlpha;
        if (USkeletalMeshComponent* Mesh = GetSkelMeshComponent())
        {
            const FTransform Inv = Mesh->GetComponentTransform().Inverse();
            TraversalTopTargetCS = Inv.TransformPosition(Traversal->TraversalTopTargetWS);
            TraversalEndTargetCS = Inv.TransformPosition(Traversal->TraversalEndTargetWS);
        }
    }
    else
    {
        bIsTraversing = false; TraversalType = EIronOathTraversalType::None; TraversalState = EIronOathTraversalState::Idle;
        TraversalHeightCm = TraversalDepthCm = TraversalProgress01 = TraversalLayerAlpha = 0.f;
        TraversalTopTargetCS = TraversalEndTargetCS = FVector::ZeroVector;
    }
    bSprintVaultActive = bIsTraversing && TraversalType == EIronOathTraversalType::SprintVault;

    if (const UIronOathAgilityComponent* Agility = Pawn->FindComponentByClass<UIronOathAgilityComponent>())
    {
        bAgilityActive = Agility->bAgilityActive;
        AgilityAction = Agility->CurrentAction;
        AgilityState = Agility->CurrentState;
        AgilityProgress01 = Agility->AgilityProgress01;
        AgilityLayerAlpha = Agility->AgilityLayerAlpha;
        AgilityActionSpeed = Agility->CurrentActionSpeed;
    }
    else
    {
        bAgilityActive = false; AgilityAction = EIronOathAgilityAction::None; AgilityState = EIronOathAgilityState::Idle;
        AgilityProgress01 = AgilityLayerAlpha = AgilityActionSpeed = 0.f;
    }

    if (const UIronOathLedgeComponent* Ledge = Pawn->FindComponentByClass<UIronOathLedgeComponent>())
    {
        bLedgeActive = Ledge->bLedgeActive; LedgeState = Ledge->LedgeState; LedgeShimmyInput = Ledge->ShimmyInput;
        LedgeProgress01 = Ledge->LedgeProgress01; LedgeLayerAlpha = Ledge->LedgeLayerAlpha; LedgeIKAlpha = Ledge->LedgeIKAlpha; bLedgeCanClimbUp = Ledge->bCanClimbUp;
        bLedgeCornerTurnActive = LedgeState == EIronOathLedgeState::CornerTurning; bLedgeTransferActive = LedgeState == EIronOathLedgeState::Transferring;
        LedgeCornerDirectionSign = Ledge->CornerDirectionSign; bLedgeCornerOuter = Ledge->bCornerOuter; LedgeTransferInput = Ledge->TransferInput;
        if (USkeletalMeshComponent* Mesh = GetSkelMeshComponent())
        {
            const FTransform Inv = Mesh->GetComponentTransform().Inverse();
            LedgeTopTargetCS = Inv.TransformPosition(Ledge->LedgeTopPointWS); LedgeClimbTargetCS = Inv.TransformPosition(Ledge->ClimbTargetWS);
            LeftLedgeHandTargetCS = Inv.TransformPosition(Ledge->LeftHandLedgeTargetWS); RightLedgeHandTargetCS = Inv.TransformPosition(Ledge->RightHandLedgeTargetWS);
            LeftLedgeFootTargetCS = Inv.TransformPosition(Ledge->LeftFootLedgeTargetWS); RightLedgeFootTargetCS = Inv.TransformPosition(Ledge->RightFootLedgeTargetWS);
            LedgeTransferTargetCS = Inv.TransformPosition(Ledge->TransferTargetTopWS);
        }
    }
    else
    {
        bLedgeActive=false; LedgeState=EIronOathLedgeState::None; LedgeShimmyInput=LedgeProgress01=LedgeLayerAlpha=LedgeIKAlpha=0.f; bLedgeCanClimbUp=false;
        LedgeTopTargetCS=LedgeClimbTargetCS=LeftLedgeHandTargetCS=RightLedgeHandTargetCS=LeftLedgeFootTargetCS=RightLedgeFootTargetCS=FVector::ZeroVector;
    }

    if (const UIronOathClimbingComponent* Climb = Pawn->FindComponentByClass<UIronOathClimbingComponent>())
    {
        bIsClimbing = Climb->bIsClimbing;
        ClimbState = Climb->CurrentClimbState;
        ClimbAxis = Climb->ClimbAxis;
        ClimbSpeed = Climb->CurrentClimbSpeed;
        ClimbProgress01 = Climb->ClimbProgress01;
        ClimbPhase01 = Climb->ClimbPhase01;
        ClimbingLayerAlpha = Climb->ClimbLayerAlpha;
        ClimbIKAlpha = Climb->ClimbIKAlpha;
        if (USkeletalMeshComponent* Mesh = GetSkelMeshComponent())
        {
            const FTransform Inv = Mesh->GetComponentTransform().Inverse();
            LeftClimbHandTargetCS = Inv.TransformPosition(Climb->LeftHandRungTargetWS);
            RightClimbHandTargetCS = Inv.TransformPosition(Climb->RightHandRungTargetWS);
            LeftClimbFootTargetCS = Inv.TransformPosition(Climb->LeftFootRungTargetWS);
            RightClimbFootTargetCS = Inv.TransformPosition(Climb->RightFootRungTargetWS);
        }
    }
    else
    {
        bIsClimbing = false; ClimbState = EIronOathClimbState::None; ClimbAxis = ClimbSpeed = ClimbProgress01 = ClimbPhase01 = ClimbingLayerAlpha = ClimbIKAlpha = 0.f;
        LeftClimbHandTargetCS = RightClimbHandTargetCS = LeftClimbFootTargetCS = RightClimbFootTargetCS = FVector::ZeroVector;
    }

    if (const UIronOathSwimmingComponent* Swim = Pawn->FindComponentByClass<UIronOathSwimmingComponent>())
    {
        bIsSwimming = Swim->bIsSwimming;
        bIsUnderwater = Swim->bIsUnderwater;
        bIsSurfaceSwimming = Swim->bIsSurfaceSwimming;
        bHasWaterSurface = Swim->bHasWaterSurface;
        WaterSurfaceZ = Swim->WaterSurfaceZ;
        SwimHeadDepth = Swim->HeadDepthCm;
        SwimSpeed = Swim->SwimSpeed;
        SwimVerticalSpeed = Swim->SwimVerticalSpeed;
        SwimDirection = Swim->SwimDirection;
        SwimPitch = Swim->SwimPitch;
        SwimmingLayerAlpha = Swim->SwimLayerAlpha;
        SwimState = Swim->CurrentSwimState;
    }
    else
    {
        bIsSwimming = Move ? Move->IsSwimming() : false;
        bIsUnderwater = false;
        bIsSurfaceSwimming = bIsSwimming;
        bHasWaterSurface = false;
        WaterSurfaceZ = SwimHeadDepth = 0.f;
        SwimSpeed = Velocity.Size();
        SwimVerticalSpeed = Velocity.Z;
        SwimDirection = Direction;
        SwimPitch = FMath::RadiansToDegrees(FMath::Atan2(Velocity.Z, FMath::Max(1.f, GroundVelocity.Size())));
        SwimmingLayerAlpha = bIsSwimming ? 1.f : 0.f;
        SwimState = bIsSwimming ? (SwimSpeed > MoveThreshold ? EIronOathSwimState::SurfaceMove : EIronOathSwimState::SurfaceIdle) : EIronOathSwimState::Dry;
    }

    const bool bNowInAir = Move ? Move->IsFalling() : false;
    bIsInAir = bNowInAir;
    bIsCrouching = Character ? Character->bIsCrouched : false;
    Acceleration = Move ? Move->GetCurrentAcceleration().Size() : 0.f;
    bIsSprinting = bShouldMove && !bIsInAir && !bIsCrouching && Speed >= SprintSpeedThreshold;

    const float ActorYaw = Pawn->GetActorRotation().Yaw;
    const float AimYaw = Pawn->GetBaseAimRotation().Yaw;
    YawDelta = FMath::FindDeltaAngleDegrees(ActorYaw, AimYaw);
    bTurnLeft90 = !bShouldMove && !bIsInAir && !bIsCrouching && YawDelta <= -TurnInPlaceThreshold;
    bTurnRight90 = !bShouldMove && !bIsInAir && !bIsCrouching && YawDelta >= TurnInPlaceThreshold;

    if (bLedgeActive)
    {
        Speed = FMath::Abs(LedgeShimmyInput) * 76.f; Direction = LedgeShimmyInput >= 0.f ? 90.f : -90.f; VerticalSpeed = 0.f; bShouldMove = FMath::Abs(LedgeShimmyInput) > 0.05f;
        bIsInAir = false; bIsCrouching = false; bIsSprinting = false; bJustLanded = bHardLand = bTurnLeft90 = bTurnRight90 = false;
        bHasMovementInput = bIsStarting = bIsStopping = bIsPivoting = false; bPivotLeft = bPivotRight = bPivot180 = false;
        LocomotionPhase = bShouldMove ? EIronOathLocomotionPhase::Moving : EIronOathLocomotionPhase::Idle;
        DirectionalBlendAngle = DirectionalWarpAngle = DirectionalWarpAlpha = 0.f; LowerBodyYawOffset = SpineCounterYaw01 = SpineCounterYaw02 = SpineCounterYaw03 = 0.f;
        DirectionalLeanRoll = DirectionalLeanPitch = 0.f; bDirectionalWarpActive = false; LocomotionPlayRate = StrideScaleSuggested = 1.f;
        bIsTraversing=false; TraversalType=EIronOathTraversalType::None; TraversalState=EIronOathTraversalState::Idle; TraversalLayerAlpha=0.f;
        bAgilityActive=false; AgilityAction=EIronOathAgilityAction::None; AgilityState=EIronOathAgilityState::Idle; AgilityLayerAlpha=0.f;
        bIsClimbing=false; ClimbState=EIronOathClimbState::None; ClimbingLayerAlpha=ClimbIKAlpha=0.f;
        bIsSwimming=bIsUnderwater=bIsSurfaceSwimming=false; SwimmingLayerAlpha=0.f; SwimState=EIronOathSwimState::Dry;
        bWasInAir=false; MostNegativeFallSpeed=0.f; LandingFlagRemaining=0.f;
        ActiveCombatAction=EIronOathCombatAction::None; CombatPhase=EIronOathCombatPhase::Idle; bCombatActionActive=bHitWindowOpen=bComboWindowOpen=bComboQueued=false; CombatLayerAlpha=0.f;
        AimOffsetAlpha=LookAlpha=UpperBodyLayerAlpha=0.f; bUpperBodyActive=false; HandIKAlpha=LeftHandIKAlpha=RightHandIKAlpha=0.f; bHandIKActive=bTwoHandGripActive=false;
        LeftFingerPoseResolved=RightFingerPoseResolved=EIronOathFingerPose::EdgeGrip; LeftFingerChannels=GetFingerPoseChannels(EIronOathFingerPose::EdgeGrip); RightFingerChannels=GetFingerPoseChannels(EIronOathFingerPose::EdgeGrip);
        LeftFingerPoseAlpha=RightFingerPoseAlpha=1.f; bLeftFingerPoseActive=bRightFingerPoseActive=true; LeftFootPlantCurve=RightFootPlantCurve=0.f; ResetFootIK(DeltaSeconds); ResetFootLock(DeltaSeconds); return;
    }

    if (bIsTraversing)
    {
        Speed = 0.f; Direction = 0.f; VerticalSpeed = 0.f; bShouldMove = false;
        bIsInAir = false; bIsCrouching = false; bIsSprinting = false;
        bJustLanded = bHardLand = bTurnLeft90 = bTurnRight90 = false;
        bHasMovementInput = bIsStarting = bIsStopping = bIsPivoting = false;
        bPivotLeft = bPivotRight = bPivot180 = false;
        LocomotionPhase = EIronOathLocomotionPhase::Idle;
        DirectionalBlendAngle = DirectionalWarpAngle = DirectionalWarpAlpha = 0.f;
        LowerBodyYawOffset = SpineCounterYaw01 = SpineCounterYaw02 = SpineCounterYaw03 = 0.f;
        DirectionalLeanRoll = DirectionalLeanPitch = 0.f; bDirectionalWarpActive = false;
        LocomotionPlayRate = StrideScaleSuggested = 1.f;
        bIsClimbing = false; ClimbingLayerAlpha = ClimbIKAlpha = 0.f; ClimbState = EIronOathClimbState::None;
        bIsSwimming = bIsUnderwater = bIsSurfaceSwimming = false; SwimmingLayerAlpha = 0.f; SwimState = EIronOathSwimState::Dry;
        bWasInAir = false; MostNegativeFallSpeed = 0.f; LandingFlagRemaining = 0.f;
        ActiveCombatAction = EIronOathCombatAction::None; CombatPhase = EIronOathCombatPhase::Idle;
        bCombatActionActive = bHitWindowOpen = bComboWindowOpen = bComboQueued = false; CombatLayerAlpha = 0.f;
        AimOffsetAlpha = LookAlpha = UpperBodyLayerAlpha = 0.f; bUpperBodyActive = false;
        HandIKAlpha = LeftHandIKAlpha = RightHandIKAlpha = 0.f; bHandIKActive = bTwoHandGripActive = false;
        LeftFootPlantCurve = RightFootPlantCurve = 0.f;
        ResetFootIK(DeltaSeconds); ResetFootLock(DeltaSeconds);
        return;
    }

    if (bAgilityActive)
    {
        Speed = AgilityActionSpeed;
        Direction = 0.f;
        VerticalSpeed = 0.f;
        bShouldMove = AgilityActionSpeed > MoveThreshold;
        bIsInAir = false;
        bIsCrouching = true;
        bIsSprinting = false;
        bJustLanded = bHardLand = bTurnLeft90 = bTurnRight90 = false;
        bHasMovementInput = bIsStarting = bIsStopping = bIsPivoting = false;
        bPivotLeft = bPivotRight = bPivot180 = false;
        LocomotionPhase = bShouldMove ? EIronOathLocomotionPhase::Moving : EIronOathLocomotionPhase::Idle;
        DirectionalBlendAngle = DirectionalWarpAngle = DirectionalWarpAlpha = 0.f;
        LowerBodyYawOffset = SpineCounterYaw01 = SpineCounterYaw02 = SpineCounterYaw03 = 0.f;
        DirectionalLeanRoll = DirectionalLeanPitch = 0.f; bDirectionalWarpActive = false;
        LocomotionPlayRate = StrideScaleSuggested = 1.f;
        bIsClimbing = false; ClimbingLayerAlpha = ClimbIKAlpha = 0.f; ClimbState = EIronOathClimbState::None;
        bIsSwimming = bIsUnderwater = bIsSurfaceSwimming = false; SwimmingLayerAlpha = 0.f; SwimState = EIronOathSwimState::Dry;
        bWasInAir = false; MostNegativeFallSpeed = 0.f; LandingFlagRemaining = 0.f;
        ActiveCombatAction = EIronOathCombatAction::None; CombatPhase = EIronOathCombatPhase::Idle;
        bCombatActionActive = bHitWindowOpen = bComboWindowOpen = bComboQueued = false; CombatLayerAlpha = 0.f;
        AimOffsetAlpha = LookAlpha = UpperBodyLayerAlpha = 0.f; bUpperBodyActive = false;
        HandIKAlpha = LeftHandIKAlpha = RightHandIKAlpha = 0.f; bHandIKActive = bTwoHandGripActive = false;
        LeftFootPlantCurve = RightFootPlantCurve = 0.f;
        ResetFootIK(DeltaSeconds); ResetFootLock(DeltaSeconds);
        return;
    }

    if (bIsClimbing)
    {
        Speed = ClimbSpeed;
        Direction = 0.f;
        VerticalSpeed = ClimbAxis * ClimbSpeed;
        bShouldMove = FMath::Abs(ClimbAxis) > 0.05f;
        bIsInAir = false; bIsCrouching = false; bIsSprinting = false;
        bJustLanded = bHardLand = bTurnLeft90 = bTurnRight90 = false;
        bHasMovementInput = bIsStarting = bIsStopping = bIsPivoting = false;
        bPivotLeft = bPivotRight = bPivot180 = false;
        LocomotionPhase = bShouldMove ? EIronOathLocomotionPhase::Moving : EIronOathLocomotionPhase::Idle;
        DirectionalBlendAngle = DirectionalWarpAngle = DirectionalWarpAlpha = 0.f;
        LowerBodyYawOffset = SpineCounterYaw01 = SpineCounterYaw02 = SpineCounterYaw03 = 0.f;
        DirectionalLeanRoll = DirectionalLeanPitch = 0.f; bDirectionalWarpActive = false;
        LocomotionPlayRate = StrideScaleSuggested = 1.f;
        bIsSwimming = bIsUnderwater = bIsSurfaceSwimming = false; SwimmingLayerAlpha = 0.f; SwimState = EIronOathSwimState::Dry;
        bWasInAir = false; MostNegativeFallSpeed = 0.f; LandingFlagRemaining = 0.f;
        // Climbing owns both hands/feet: suppress weapon IK, combat and camera aim layers.
        ActiveCombatAction = EIronOathCombatAction::None; CombatPhase = EIronOathCombatPhase::Idle;
        bCombatActionActive = bHitWindowOpen = bComboWindowOpen = bComboQueued = false; CombatLayerAlpha = 0.f;
        AimOffsetAlpha = LookAlpha = UpperBodyLayerAlpha = 0.f; bUpperBodyActive = false;
        HandIKAlpha = LeftHandIKAlpha = RightHandIKAlpha = 0.f; bHandIKActive = bTwoHandGripActive = false;
        LeftFingerPoseResolved = RightFingerPoseResolved = EIronOathFingerPose::EdgeGrip;
        LeftFingerChannels = GetFingerPoseChannels(EIronOathFingerPose::EdgeGrip);
        RightFingerChannels = GetFingerPoseChannels(EIronOathFingerPose::EdgeGrip);
        LeftFingerPoseAlpha = RightFingerPoseAlpha = 1.f; bLeftFingerPoseActive = bRightFingerPoseActive = true;
        LeftFootPlantCurve = RightFootPlantCurve = 0.f;
        ResetFootIK(DeltaSeconds); ResetFootLock(DeltaSeconds);
        return;
    }

    if (bIsSwimming)
    {
        Speed = SwimSpeed;
        Direction = SwimDirection;
        VerticalSpeed = SwimVerticalSpeed;
        bShouldMove = SwimSpeed > MoveThreshold;
        bIsInAir = false;
        bIsCrouching = false;
        bIsSprinting = false;
        bJustLanded = bHardLand = bTurnLeft90 = bTurnRight90 = false;
        bHasMovementInput = bIsStarting = bIsStopping = bIsPivoting = false;
        bPivotLeft = bPivotRight = bPivot180 = false;
        LocomotionPhase = bShouldMove ? EIronOathLocomotionPhase::Moving : EIronOathLocomotionPhase::Idle;
        DirectionalBlendAngle = DirectionalWarpAngle = DirectionalWarpAlpha = 0.f;
        LowerBodyYawOffset = SpineCounterYaw01 = SpineCounterYaw02 = SpineCounterYaw03 = 0.f;
        DirectionalLeanRoll = DirectionalLeanPitch = 0.f;
        bDirectionalWarpActive = false;
        LocomotionPlayRate = StrideScaleSuggested = 1.f;
        bWasInAir = false;
        MostNegativeFallSpeed = 0.f;
        LandingFlagRemaining = 0.f;
        UpdateCombatAction(DeltaSeconds);
        UpdateUpperBodyAimLook(Pawn, DeltaSeconds);
        UpdateHandIKAndImpulses(DeltaSeconds);
        UpdateFingerGrip(DeltaSeconds);
        LeftFootPlantCurve = RightFootPlantCurve = 0.f;
        ResetFootIK(DeltaSeconds);
        ResetFootLock(DeltaSeconds);
        return;
    }

    if (bNowInAir)
    {
        if (!bWasInAir) MostNegativeFallSpeed = VerticalSpeed;
        MostNegativeFallSpeed = FMath::Min(MostNegativeFallSpeed, VerticalSpeed);
    }
    else if (bWasInAir)
    {
        bLastLandingWasHard = MostNegativeFallSpeed <= HardLandingVelocityThreshold;
        LandingFlagRemaining = 0.25f;
        MostNegativeFallSpeed = 0.f;
    }
    LandingFlagRemaining = FMath::Max(0.f, LandingFlagRemaining - FMath::Max(0.f, DeltaSeconds));
    bJustLanded = LandingFlagRemaining > 0.f;
    bHardLand = bJustLanded && bLastLandingWasHard;
    bWasInAir = bNowInAir;

    UpdateDirectionalTransitions(Pawn, Move, DeltaSeconds);
    UpdateDirectionalWarp(Move, DeltaSeconds);
    UpdateCombatAction(DeltaSeconds);
    UpdateUpperBodyAimLook(Pawn, DeltaSeconds);
    UpdateHandIKAndImpulses(DeltaSeconds);
    UpdateFingerGrip(DeltaSeconds);
    UpdateStrideCalibration(DeltaSeconds);
    LeftFootPlantCurve = FMath::Clamp(GetCurveValue(TEXT("FootPlant_L")), 0.f, 1.f);
    RightFootPlantCurve = FMath::Clamp(GetCurveValue(TEXT("FootPlant_R")), 0.f, 1.f);

    const bool bWalkableFloor = Move && Move->CurrentFloor.IsWalkableFloor();
    if (bIsInAir || !bWalkableFloor)
    {
        ResetFootIK(DeltaSeconds);
        ResetFootLock(DeltaSeconds);
        return;
    }

    USkeletalMeshComponent* Mesh = GetSkelMeshComponent();
    FVector LOff=FVector::ZeroVector, ROff=FVector::ZeroVector;
    FRotator LRot=FRotator::ZeroRotator, RRot=FRotator::ZeroRotator;
    FVector LNorm=FVector::UpVector, RNorm=FVector::UpVector;
    FVector LPlant=FVector::ZeroVector, RPlant=FVector::ZeroVector;
    float LSlope=0.f, RSlope=0.f;
    const bool LHit=TraceFoot(TEXT("foot_l"), LOff, LRot, LNorm, LPlant, LSlope);
    const bool RHit=TraceFoot(TEXT("foot_r"), ROff, RRot, RNorm, RPlant, RSlope);

    bLeftFootGrounded = LHit;
    bRightFootGrounded = RHit;
    LeftFootGroundNormal = LHit ? LNorm : FVector::UpVector;
    RightFootGroundNormal = RHit ? RNorm : FVector::UpVector;
    GroundSlopeAngle = FMath::Max(LSlope, RSlope);

    float SlopeWeight = 1.f;
    if (GroundSlopeAngle > SlopeFadeStart)
    {
        SlopeWeight = 1.f - FMath::GetRangePct(SlopeFadeStart, FMath::Max(SlopeFadeStart + 0.01f, SlopeFadeEnd), FMath::Min(GroundSlopeAngle, SlopeFadeEnd));
        SlopeWeight = FMath::Clamp(SlopeWeight, 0.f, 1.f);
    }
    float ModeWeight = 1.f;
    if (bIsSprinting) ModeWeight *= FMath::Clamp(SprintFootIKWeight, 0.f, 1.f);
    if (bIsCrouching) ModeWeight *= FMath::Clamp(CrouchFootIKWeight, 0.f, 1.f);
    const float TargetAlpha = (LHit || RHit) ? (SlopeWeight * ModeWeight) : 0.f;
    FootIKAlpha = FMath::FInterpTo(FootIKAlpha, TargetAlpha, DeltaSeconds, FootIKAlphaInterpSpeed);

    LeftFootIKOffset = FMath::VInterpTo(LeftFootIKOffset, LHit ? LOff : FVector::ZeroVector, DeltaSeconds, FootLocationInterpSpeed);
    RightFootIKOffset = FMath::VInterpTo(RightFootIKOffset, RHit ? ROff : FVector::ZeroVector, DeltaSeconds, FootLocationInterpSpeed);
    LeftFootIKRotation = FMath::RInterpTo(LeftFootIKRotation, LHit ? LRot : FRotator::ZeroRotator, DeltaSeconds, FootRotationInterpSpeed);
    RightFootIKRotation = FMath::RInterpTo(RightFootIKRotation, RHit ? RRot : FRotator::ZeroRotator, DeltaSeconds, FootRotationInterpSpeed);

    float RawPelvis = 0.f;
    if (LHit && RHit) RawPelvis = FMath::Min(LOff.Z, ROff.Z);
    else if (LHit) RawPelvis = FMath::Min(0.f, LOff.Z);
    else if (RHit) RawPelvis = FMath::Min(0.f, ROff.Z);
    RawPelvis = FMath::Clamp(RawPelvis, -MaxPelvisDown, MaxPelvisUp);
    PelvisIKOffsetZ = FMath::FInterpTo(PelvisIKOffsetZ, RawPelvis * FootIKAlpha, DeltaSeconds, PelvisInterpSpeed);

    if (Mesh && Mesh->DoesSocketExist(TEXT("foot_l")) && Mesh->DoesSocketExist(TEXT("foot_r")))
    {
        UpdateFootLockForSide(true, Mesh->GetSocketLocation(TEXT("foot_l")), LPlant, LHit, LeftFootPlantCurve, DeltaSeconds);
        UpdateFootLockForSide(false, Mesh->GetSocketLocation(TEXT("foot_r")), RPlant, RHit, RightFootPlantCurve, DeltaSeconds);
    }
    else ResetFootLock(DeltaSeconds);
}
