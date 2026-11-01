#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "IronOathFemaleBAnimInstance.generated.h"

UCLASS(BlueprintType, Blueprintable)
class IRONOATHANIMATIONRUNTIME_API UIronOathFemaleBAnimInstance : public UAnimInstance
{
    GENERATED_BODY()
public:
    virtual void NativeInitializeAnimation() override;
    virtual void NativeUpdateAnimation(float DeltaSeconds) override;

    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") float Speed = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") float Direction = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") float VerticalSpeed = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") float Acceleration = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") float YawDelta = 0.f;

    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bIsInAir = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bIsCrouching = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bIsSprinting = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bShouldMove = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bJustLanded = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bHardLand = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bTurnLeft90 = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bTurnRight90 = false;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Tuning") float MoveThreshold = 3.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Tuning") float SprintSpeedThreshold = 520.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Tuning") float TurnInPlaceThreshold = 55.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Tuning") float HardLandingVelocityThreshold = -900.f;

private:
    bool bWasInAir = false;
    float MostNegativeFallSpeed = 0.f;
    float LandingFlagRemaining = 0.f;
    bool bLastLandingWasHard = false;
};
