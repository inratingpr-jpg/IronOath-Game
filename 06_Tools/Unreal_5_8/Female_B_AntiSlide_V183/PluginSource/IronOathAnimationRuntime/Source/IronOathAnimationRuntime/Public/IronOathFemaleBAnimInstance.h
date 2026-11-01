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
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") float LocomotionPlayRate = 1.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") float StrideScaleSuggested = 1.f;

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

    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootLock") float LeftFootPlantCurve = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootLock") float RightFootPlantCurve = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootLock") float LeftFootLockAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootLock") float RightFootLockAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootLock") FVector LeftFootLockOffset = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootLock") FVector RightFootLockOffset = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootLock") bool bLeftFootLocked = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|FootLock") bool bRightFootLocked = false;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Tuning") float MoveThreshold = 3.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Tuning") float SprintSpeedThreshold = 520.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Tuning") float TurnInPlaceThreshold = 55.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Tuning") float HardLandingVelocityThreshold = -900.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Stride|Tuning") float WalkReferenceSpeed = 170.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Stride|Tuning") float RunReferenceSpeed = 380.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Stride|Tuning") float SprintReferenceSpeed = 600.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Stride|Tuning") float CrouchReferenceSpeed = 150.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Stride|Tuning") float RunGaitSwitchSpeed = 275.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Stride|Tuning") float MinLocomotionPlayRate = 0.72f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Stride|Tuning") float MaxLocomotionPlayRate = 1.30f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Stride|Tuning") float PlayRateInterpSpeed = 8.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Stride|Tuning") float MinSuggestedStrideScale = 0.78f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Stride|Tuning") float MaxSuggestedStrideScale = 1.22f;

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

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootLock|Tuning") float FootPlantCurveThreshold = 0.55f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootLock|Tuning") float FootLockInterpSpeed = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootLock|Tuning") float FootUnlockInterpSpeed = 12.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootLock|Tuning") float MaxFootLockCorrection = 22.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootLock|Tuning") float SprintFootLockWeight = 0.55f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootLock|Tuning") float CrouchFootLockWeight = 0.88f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|FootLock|Tuning") bool bEnableCurveFootLock = true;

private:
    bool bWasInAir = false;
    float MostNegativeFallSpeed = 0.f;
    float LandingFlagRemaining = 0.f;
    bool bLastLandingWasHard = false;

    bool bLeftFootLockedInternal = false;
    bool bRightFootLockedInternal = false;
    FVector LeftFootLockWorld = FVector::ZeroVector;
    FVector RightFootLockWorld = FVector::ZeroVector;

    bool TraceFoot(const FName FootBone, FVector& OutOffsetCS, FRotator& OutRotationCS, FVector& OutNormalWS, FVector& OutPlantWorld, float& OutSlopeDeg) const;
    void ResetFootIK(float DeltaSeconds);
    void ResetFootLock(float DeltaSeconds);
    float GetReferenceGaitSpeed() const;
    void UpdateStrideCalibration(float DeltaSeconds);
    void UpdateFootLockForSide(bool bLeft, const FVector& CurrentFootWorld, const FVector& PlantWorld, bool bHasGround, float PlantCurve, float DeltaSeconds);
};
