#include "IronOathFemaleBAnimInstance.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

void UIronOathFemaleBAnimInstance::NativeInitializeAnimation()
{
    Super::NativeInitializeAnimation();
    bWasInAir = false;
    MostNegativeFallSpeed = 0.f;
    LandingFlagRemaining = 0.f;
    bLastLandingWasHard = false;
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
}
