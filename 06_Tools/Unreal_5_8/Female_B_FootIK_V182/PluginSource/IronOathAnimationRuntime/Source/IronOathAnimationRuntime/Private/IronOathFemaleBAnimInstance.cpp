#include "IronOathFemaleBAnimInstance.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "DrawDebugHelpers.h"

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
}

bool UIronOathFemaleBAnimInstance::TraceFoot(const FName FootBone, FVector& OutOffsetCS, FRotator& OutRotationCS, FVector& OutNormalWS, float& OutSlopeDeg) const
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
    OutSlopeDeg = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(N, FVector::UpVector), -1.f, 1.f)));

    const float RawZ = (Hit.ImpactPoint.Z + FootSoleHeight) - FootWS.Z;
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

void UIronOathFemaleBAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
    Super::NativeUpdateAnimation(DeltaSeconds);

    APawn* Pawn = TryGetPawnOwner();
    if (!Pawn)
    {
        Speed = Direction = VerticalSpeed = Acceleration = YawDelta = 0.f;
        bIsInAir = bIsCrouching = bIsSprinting = bShouldMove = false;
        bJustLanded = bHardLand = bTurnLeft90 = bTurnRight90 = false;
        ResetFootIK(DeltaSeconds);
        return;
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
    else
    {
        Direction = 0.f;
    }

    ACharacter* Character = Cast<ACharacter>(Pawn);
    UCharacterMovementComponent* Move = Character ? Character->GetCharacterMovement() : nullptr;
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

    const bool bWalkableFloor = Move && Move->CurrentFloor.IsWalkableFloor();
    if (bIsInAir || !bWalkableFloor)
    {
        ResetFootIK(DeltaSeconds);
        return;
    }

    FVector LOff=FVector::ZeroVector, ROff=FVector::ZeroVector;
    FRotator LRot=FRotator::ZeroRotator, RRot=FRotator::ZeroRotator;
    FVector LNorm=FVector::UpVector, RNorm=FVector::UpVector;
    float LSlope=0.f, RSlope=0.f;
    const bool LHit=TraceFoot(TEXT("foot_l"), LOff, LRot, LNorm, LSlope);
    const bool RHit=TraceFoot(TEXT("foot_r"), ROff, RRot, RNorm, RSlope);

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

    const FVector LTarget = LHit ? LOff : FVector::ZeroVector;
    const FVector RTarget = RHit ? ROff : FVector::ZeroVector;
    LeftFootIKOffset = FMath::VInterpTo(LeftFootIKOffset, LTarget, DeltaSeconds, FootLocationInterpSpeed);
    RightFootIKOffset = FMath::VInterpTo(RightFootIKOffset, RTarget, DeltaSeconds, FootLocationInterpSpeed);
    LeftFootIKRotation = FMath::RInterpTo(LeftFootIKRotation, LHit ? LRot : FRotator::ZeroRotator, DeltaSeconds, FootRotationInterpSpeed);
    RightFootIKRotation = FMath::RInterpTo(RightFootIKRotation, RHit ? RRot : FRotator::ZeroRotator, DeltaSeconds, FootRotationInterpSpeed);

    float RawPelvis = 0.f;
    if (LHit && RHit) RawPelvis = FMath::Min(LOff.Z, ROff.Z);
    else if (LHit) RawPelvis = FMath::Min(0.f, LOff.Z);
    else if (RHit) RawPelvis = FMath::Min(0.f, ROff.Z);
    RawPelvis = FMath::Clamp(RawPelvis, -MaxPelvisDown, MaxPelvisUp);
    PelvisIKOffsetZ = FMath::FInterpTo(PelvisIKOffsetZ, RawPelvis * FootIKAlpha, DeltaSeconds, PelvisInterpSpeed);
}
