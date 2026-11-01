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

    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootIK") float FootIKAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootIK") float PelvisIKOffsetZ = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootIK") FVector LeftFootIKOffset = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootIK") FVector RightFootIKOffset = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootIK") FRotator LeftFootIKRotation = FRotator::ZeroRotator;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootIK") FRotator RightFootIKRotation = FRotator::ZeroRotator;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootIK") FVector LeftFootGroundNormal = FVector::UpVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootIK") FVector RightFootGroundNormal = FVector::UpVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootIK") bool bLeftFootGrounded = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootIK") bool bRightFootGrounded = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootIK") float GroundSlopeAngle = 0.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Tuning") float MoveThreshold = 3.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Tuning") float SprintSpeedThreshold = 520.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Tuning") float TurnInPlaceThreshold = 55.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Tuning") float HardLandingVelocityThreshold = -900.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float FootTraceUp = 45.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float FootTraceDown = 55.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float FootSoleHeight = 3.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float MaxFootDown = 30.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float MaxFootUp = 34.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float MaxPelvisDown = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float MaxPelvisUp = 8.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float MaxFootPitch = 28.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float MaxFootRoll = 22.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float SlopeFadeStart = 38.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float SlopeFadeEnd = 52.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float FootLocationInterpSpeed = 12.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float FootRotationInterpSpeed = 14.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float PelvisInterpSpeed = 10.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float FootIKAlphaInterpSpeed = 12.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float SprintFootIKWeight = 0.62f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootIK|Tuning") float CrouchFootIKWeight = 0.90f;

private:
    bool bWasInAir = false;
    float MostNegativeFallSpeed = 0.f;
    float LandingFlagRemaining = 0.f;
    bool bLastLandingWasHard = false;

    bool TraceFoot(const FName FootBone, FVector& OutOffsetCS, FRotator& OutRotationCS, FVector& OutNormalWS, float& OutSlopeDeg) const;
    void ResetFootIK(float DeltaSeconds);
};
