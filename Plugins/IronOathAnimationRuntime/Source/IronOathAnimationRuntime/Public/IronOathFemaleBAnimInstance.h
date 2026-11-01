#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "IronOathSwimmingComponent.h"
#include "IronOathClimbingComponent.h"
#include "IronOathTraversalComponent.h"
#include "IronOathAgilityComponent.h"
#include "IronOathLedgeComponent.h"
#include "IronOathFemaleBAnimInstance.generated.h"

UENUM(BlueprintType)
enum class EIronOathLocomotionPhase : uint8
{
    Idle UMETA(DisplayName="Idle"),
    Starting UMETA(DisplayName="Starting"),
    Moving UMETA(DisplayName="Moving"),
    Stopping UMETA(DisplayName="Stopping"),
    Pivoting UMETA(DisplayName="Pivoting"),
    Airborne UMETA(DisplayName="Airborne")
};

UENUM(BlueprintType)
enum class EIronOathCardinalDirection : uint8
{
    Forward UMETA(DisplayName="Forward"),
    Right UMETA(DisplayName="Right"),
    Backward UMETA(DisplayName="Backward"),
    Left UMETA(DisplayName="Left")
};

UENUM(BlueprintType)
enum class EIronOathOctantDirection : uint8
{
    Forward UMETA(DisplayName="Forward"),
    ForwardRight UMETA(DisplayName="ForwardRight"),
    Right UMETA(DisplayName="Right"),
    BackwardRight UMETA(DisplayName="BackwardRight"),
    Backward UMETA(DisplayName="Backward"),
    BackwardLeft UMETA(DisplayName="BackwardLeft"),
    Left UMETA(DisplayName="Left"),
    ForwardLeft UMETA(DisplayName="ForwardLeft")
};

UENUM(BlueprintType)
enum class EIronOathHandGripMode : uint8
{
    None UMETA(DisplayName="None"),
    Knife UMETA(DisplayName="Knife"),
    Sword UMETA(DisplayName="Sword"),
    Axe UMETA(DisplayName="Axe"),
    Pickaxe UMETA(DisplayName="Pickaxe"),
    Spear UMETA(DisplayName="Spear"),
    CustomOneHand UMETA(DisplayName="CustomOneHand"),
    CustomTwoHand UMETA(DisplayName="CustomTwoHand")
};

UENUM(BlueprintType)
enum class EIronOathFingerPose : uint8
{
    Relaxed, OpenPalm, Fist, Knife1H, Sword1H, Axe1H, Hammer1H,
    TwoHandPrimary, TwoHandSupport, SpearPrimary, SpearSupport,
    BowSupport, BowDrawString, CrossbowPrimary, CrossbowSupport,
    ShieldGrip, TorchGrip, LanternHandle, BottleSmall, MedicinePinch,
    BandageWork, PickaxePrimary, PickaxeSupport, FishingPrimary,
    FishingSupport, EdgeGrip, CarryBox, PointIndex
};


UENUM(BlueprintType)
enum class EIronOathCombatPhase : uint8
{
    Idle UMETA(DisplayName="Idle"),
    Windup UMETA(DisplayName="Windup"),
    Active UMETA(DisplayName="Active"),
    Recovery UMETA(DisplayName="Recovery")
};

UENUM(BlueprintType)
enum class EIronOathCombatAction : uint8
{
    None,
    KnifeLight1, KnifeLight2, KnifeHeavy,
    SwordLight1, SwordLight2, SwordHeavy,
    AxeLight, AxeHeavy, AxeChopWood,
    PickaxeMine, PickaxeCombat,
    SpearThrust1, SpearThrust2, SpearHeavyThrust, SpearSweep
};

USTRUCT(BlueprintType)
struct IRONOATHANIMATIONRUNTIME_API FIronOathFingerChannels
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float ThumbCurl = 0.18f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float IndexCurl = 0.14f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float MiddleCurl = 0.16f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float RingCurl = 0.18f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float PinkyCurl = 0.22f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float Spread = 0.12f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float ThumbOpposition = 0.28f;
};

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
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") float DesiredDirection = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") float DirectionDeltaToInput = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") float PivotAngle = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") float MovementInputAmount = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") float StopDistancePredicted = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") float SpeedDelta = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") EIronOathLocomotionPhase LocomotionPhase = EIronOathLocomotionPhase::Idle;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") EIronOathCardinalDirection CardinalDirection = EIronOathCardinalDirection::Forward;

    UPROPERTY(BlueprintReadOnly, Category="IronOath|DirectionalWarp") float DirectionalBlendAngle = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|DirectionalWarp") float DirectionalWarpAngle = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|DirectionalWarp") float DirectionalWarpAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|DirectionalWarp") float LowerBodyYawOffset = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|DirectionalWarp") float SpineCounterYaw01 = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|DirectionalWarp") float SpineCounterYaw02 = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|DirectionalWarp") float SpineCounterYaw03 = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|DirectionalWarp") float DirectionalLeanRoll = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|DirectionalWarp") float DirectionalLeanPitch = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|DirectionalWarp") bool bDirectionalWarpActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|DirectionalWarp") EIronOathOctantDirection OctantDirection = EIronOathOctantDirection::Forward;


    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bIsInAir = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bIsCrouching = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bIsSprinting = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bShouldMove = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bJustLanded = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bHardLand = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bTurnLeft90 = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Locomotion") bool bTurnRight90 = false;

    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") bool bHasMovementInput = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") bool bIsStarting = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") bool bIsStopping = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") bool bIsPivoting = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") bool bPivotLeft = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") bool bPivotRight = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Transitions") bool bPivot180 = false;



    // V186 Upper Body / Aim Offset / passive camera look
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody") bool bAimModeRequested = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float AimYawRaw = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float AimPitchRaw = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float AimOffsetYaw = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float AimOffsetPitch = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float AimOffsetAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float LookYaw = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float LookPitch = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float LookAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float UpperBodyLayerAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float SpineLookYaw = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float SpineLookPitch = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float NeckLookYaw = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float NeckLookPitch = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float HeadLookYaw = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") float HeadLookPitch = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|UpperBody") bool bUpperBodyActive = false;


    // V187 Hand IK / equipment grip / recoil
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands") bool bHandIKRequested = false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands") bool bRightHandIKRequested = false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands") EIronOathHandGripMode GripModeRequested = EIronOathHandGripMode::None;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Hands") float HandIKAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Hands") float LeftHandIKAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Hands") float RightHandIKAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Hands") FTransform LeftHandGripTargetCS = FTransform::Identity;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Hands") FTransform RightHandGripTargetCS = FTransform::Identity;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Hands") FVector LeftElbowPoleCS = FVector(20.f,-35.f,5.f);
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Hands") FVector RightElbowPoleCS = FVector(20.f,35.f,5.f);
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Hands") bool bTwoHandGripActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Hands") bool bHandIKActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Hands") float RecoilAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Hands") float ToolImpactAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Hands") FVector UpperBodyImpulseTranslationCS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Hands") FRotator UpperBodyImpulseRotation = FRotator::ZeroRotator;

    UFUNCTION(BlueprintCallable, Category="IronOath|Hands")
    void SetHandGripMode(EIronOathHandGripMode NewMode, bool bEnabled = true, bool bUseRightHandIK = false);

    UFUNCTION(BlueprintCallable, Category="IronOath|Hands")
    void SetHandGripTargetsComponentSpace(FTransform InRightTargetCS, FTransform InLeftTargetCS, FVector InRightElbowPoleCS, FVector InLeftElbowPoleCS);

    UFUNCTION(BlueprintCallable, Category="IronOath|Hands")
    void SetHandGripTargetsWorldSpace(FTransform InRightTargetWS, FTransform InLeftTargetWS, FVector InRightElbowPoleWS, FVector InLeftElbowPoleWS);

    UFUNCTION(BlueprintCallable, Category="IronOath|Hands")
    void ClearHandGrip();

    UFUNCTION(BlueprintCallable, Category="IronOath|Hands")
    void TriggerUpperBodyRecoil(float Strength = 1.f);

    UFUNCTION(BlueprintCallable, Category="IronOath|Hands")
    void TriggerToolImpact(float Strength = 1.f);


    // V188 Finger Grip / 30-bone procedural hand poses
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fingers") bool bEnableFingerGrip = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fingers") bool bAutoFingerPoseFromGripMode = true;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Fingers") EIronOathFingerPose LeftFingerPoseResolved = EIronOathFingerPose::Relaxed;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Fingers") EIronOathFingerPose RightFingerPoseResolved = EIronOathFingerPose::Relaxed;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Fingers") FIronOathFingerChannels LeftFingerChannels;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Fingers") FIronOathFingerChannels RightFingerChannels;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Fingers") float LeftFingerPoseAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Fingers") float RightFingerPoseAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Fingers") bool bLeftFingerPoseActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Fingers") bool bRightFingerPoseActive = false;

    UFUNCTION(BlueprintCallable, Category="IronOath|Fingers")
    void SetFingerPose(EIronOathFingerPose NewPose, bool bLeftHand = true, bool bRightHand = true, float BlendWeight = 1.f);

    UFUNCTION(BlueprintCallable, Category="IronOath|Fingers")
    void SetFingerChannels(bool bLeftHand, FIronOathFingerChannels Channels, float BlendWeight = 1.f);

    UFUNCTION(BlueprintCallable, Category="IronOath|Fingers")
    void ClearFingerPoseOverride(bool bLeftHand = true, bool bRightHand = true);



    // V189 Combat / Tool action windows
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Combat") EIronOathCombatAction ActiveCombatAction = EIronOathCombatAction::None;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Combat") EIronOathCombatPhase CombatPhase = EIronOathCombatPhase::Idle;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Combat") bool bCombatActionActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Combat") bool bHitWindowOpen = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Combat") bool bComboWindowOpen = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Combat") bool bComboQueued = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Combat") int32 CombatComboIndex = 0;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Combat") int32 CombatImpactSerial = 0;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Combat") float LastCombatImpactStrength = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Combat") float CombatLayerAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Combat") float CombatActionElapsed = 0.f;

    // V193 Ragdoll recovery bridge for AnimGraph Pose Snapshot / FullBodyRecovery slot
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Recovery") bool bRagdollPhysicsActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Recovery") bool bRagdollRecoveryActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Recovery") int32 GetUpOrientationIndex = 0;

    // V194 Fall impact bridge. Montage playback is handled by UIronOathFallDamageComponent.
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Fall") bool bFallLandingReactionActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Fall") bool bLandingRollActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Fall") float LastFallImpactSpeed = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Fall") float LastFallDamage = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Fall") int32 LastFallOutcomeIndex = 0;

    // V197 obstacle traversal bridge. V199 overall priority: Death/Ragdoll > Recovery > Ledge > Traversal > Agility > Climbing > Swimming > Ground.
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Traversal") bool bIsTraversing = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Traversal") EIronOathTraversalType TraversalType = EIronOathTraversalType::None;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Traversal") EIronOathTraversalState TraversalState = EIronOathTraversalState::Idle;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Traversal") float TraversalHeightCm = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Traversal") float TraversalDepthCm = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Traversal") float TraversalProgress01 = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Traversal") float TraversalLayerAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Traversal") FVector TraversalTopTargetCS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Traversal") FVector TraversalEndTargetCS = FVector::ZeroVector;


    // V198 agility bridge. SprintVault remains a TraversalType; Slide/DiveRoll use AgilityComponent.
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Agility") bool bAgilityActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Agility") bool bSprintVaultActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Agility") EIronOathAgilityAction AgilityAction = EIronOathAgilityAction::None;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Agility") EIronOathAgilityState AgilityState = EIronOathAgilityState::Idle;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Agility") float AgilityProgress01 = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Agility") float AgilityLayerAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Agility") float AgilityActionSpeed = 0.f;

    // V199 ledge hang bridge. Priority: Death/Ragdoll > Recovery > Ledge > Traversal > Agility > Ladder > Swimming > Ground.
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") bool bLedgeActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") EIronOathLedgeState LedgeState = EIronOathLedgeState::None;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") float LedgeShimmyInput = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") float LedgeProgress01 = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") float LedgeLayerAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") float LedgeIKAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") bool bLedgeCanClimbUp = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector LedgeTopTargetCS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector LedgeClimbTargetCS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector LeftLedgeHandTargetCS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector RightLedgeHandTargetCS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector LeftLedgeFootTargetCS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector RightLedgeFootTargetCS = FVector::ZeroVector;
    // V200 ledge corner/transfer bridge.
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge|V200") bool bLedgeCornerTurnActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge|V200") bool bLedgeTransferActive = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge|V200") int32 LedgeCornerDirectionSign = 0;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge|V200") bool bLedgeCornerOuter = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge|V200") FVector2D LedgeTransferInput = FVector2D::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge|V200") FVector LedgeTransferTargetCS = FVector::ZeroVector;

    // V196 Ladder climbing bridge. Full-body climbing overrides swimming/ground locomotion while active.
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") bool bIsClimbing = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") EIronOathClimbState ClimbState = EIronOathClimbState::None;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") float ClimbAxis = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") float ClimbSpeed = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") float ClimbProgress01 = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") float ClimbPhase01 = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") float ClimbingLayerAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") float ClimbIKAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") FVector LeftClimbHandTargetCS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") FVector RightClimbHandTargetCS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") FVector LeftClimbFootTargetCS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Climbing") FVector RightClimbFootTargetCS = FVector::ZeroVector;

    // V195 Swimming / diving bridge. Full-body water locomotion overrides grounded Foot IK.
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") bool bIsSwimming = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") bool bIsUnderwater = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") bool bIsSurfaceSwimming = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") bool bHasWaterSurface = false;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") float WaterSurfaceZ = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") float SwimHeadDepth = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") float SwimSpeed = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") float SwimVerticalSpeed = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") float SwimDirection = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") float SwimPitch = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") float SwimmingLayerAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Swimming") EIronOathSwimState SwimState = EIronOathSwimState::Dry;

    UFUNCTION(BlueprintCallable, Category="IronOath|Combat")
    void BeginCombatAction(EIronOathCombatAction NewAction, int32 NewComboIndex = 0, float Strength = 1.f);
    UFUNCTION(BlueprintCallable, Category="IronOath|Combat")
    void EndCombatAction(bool bInterrupted = false);
    UFUNCTION(BlueprintCallable, Category="IronOath|Combat")
    void SetCombatHitWindow(bool bOpen);
    UFUNCTION(BlueprintCallable, Category="IronOath|Combat")
    void SetCombatComboWindow(bool bOpen);
    UFUNCTION(BlueprintCallable, Category="IronOath|Combat")
    bool QueueComboInput();
    UFUNCTION(BlueprintCallable, Category="IronOath|Combat")
    bool ConsumeQueuedCombo();
    UFUNCTION(BlueprintCallable, Category="IronOath|Combat")
    void NotifyCombatImpact(float Strength = 1.f);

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

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Transitions|Tuning") float MovementInputThreshold = 0.08f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Transitions|Tuning") float StartMaxSpeed = 90.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Transitions|Tuning") float StartExitSpeed = 145.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Transitions|Tuning") float StopMinSpeed = 110.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Transitions|Tuning") float PivotMinSpeed = 180.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Transitions|Tuning") float PivotAngleThreshold = 100.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Transitions|Tuning") float Pivot180Threshold = 155.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Transitions|Tuning") float StartHoldTime = 0.18f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Transitions|Tuning") float StopHoldTime = 0.24f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Transitions|Tuning") float PivotHoldTime = 0.30f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Transitions|Tuning") float MinimumBrakingDeceleration = 450.f;


    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|DirectionalWarp|Tuning") float DirectionalWarpMinSpeed = 65.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|DirectionalWarp|Tuning") float MaxDirectionalWarpAngle = 45.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|DirectionalWarp|Tuning") float DirectionalWarpInterpSpeed = 10.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|DirectionalWarp|Tuning") float LowerBodyWarpWeight = 0.72f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|DirectionalWarp|Tuning") float SpineCounterWeight = 0.64f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|DirectionalWarp|Tuning") float SprintDirectionalWarpWeight = 0.72f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|DirectionalWarp|Tuning") float CrouchDirectionalWarpWeight = 0.58f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|DirectionalWarp|Tuning") float MaxDirectionalLeanRoll = 5.5f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|DirectionalWarp|Tuning") float MaxDirectionalLeanPitch = 3.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|DirectionalWarp|Tuning") float DirectionalLeanInterpSpeed = 7.f;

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


    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") bool bEnableCameraLook = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") bool bEnableAimOffset = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float MaxAimYawIdle = 90.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float MaxAimYawMoving = 65.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float MaxAimYawSprint = 35.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float MaxAimYawTransition = 40.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float MaxAimPitchUp = 60.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float MaxAimPitchDown = 55.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float MaxLookYaw = 55.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float MaxLookPitchUp = 35.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float MaxLookPitchDown = 30.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float UpperBodyInterpSpeed = 10.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float AimModeBlendSpeed = 12.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float PassiveLookWeight = 0.78f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float SprintAimWeight = 0.65f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|UpperBody|Tuning") float CrouchAimWeight = 0.90f;


    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands|Tuning") float HandGripInterpSpeed = 14.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands|Tuning") float HandReleaseInterpSpeed = 12.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands|Tuning") float SprintHandGripWeight = 0.72f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands|Tuning") float AirborneHandGripWeight = 0.90f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands|Tuning") float TransitionHandGripWeight = 0.85f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands|Tuning") float MaxRecoilBackCm = 8.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands|Tuning") float MaxRecoilPitchDeg = 7.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands|Tuning") float RecoilRecoverySpeed = 16.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands|Tuning") float MaxToolImpactForwardCm = 5.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands|Tuning") float MaxToolImpactPitchDeg = 9.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Hands|Tuning") float ToolImpactRecoverySpeed = 12.f;


    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fingers|Tuning") float FingerPoseInterpSpeed = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fingers|Tuning") float FingerReleaseInterpSpeed = 12.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fingers|Tuning") float DefaultFingerLayerWeight = 1.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fingers|Tuning") float SprintFingerWeight = 1.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fingers|Tuning") float AirborneFingerWeight = 1.f;



    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Combat|Tuning") float CombatLayerInterpSpeed = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Combat|Tuning") float CombatFailSafeSeconds = 2.5f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Combat|Tuning") float CombatAimSuppression = 0.85f;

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

    float PreviousSpeed = 0.f;
    float StartFlagRemaining = 0.f;
    float StopFlagRemaining = 0.f;
    float PivotFlagRemaining = 0.f;
    bool bHadMovementInput = false;
    bool bStartLatched = false;
    bool bStopLatched = false;
    float LastPivotAngle = 0.f;


    bool TraceFoot(const FName FootBone, FVector& OutOffsetCS, FRotator& OutRotationCS, FVector& OutNormalWS, FVector& OutPlantWorld, float& OutSlopeDeg) const;
    void ResetFootIK(float DeltaSeconds);
    void ResetFootLock(float DeltaSeconds);
    float GetReferenceGaitSpeed() const;
    void UpdateStrideCalibration(float DeltaSeconds);
    void UpdateDirectionalTransitions(class APawn* Pawn, class UCharacterMovementComponent* Move, float DeltaSeconds);
    EIronOathCardinalDirection ResolveCardinal(float AngleDeg) const;






    float CombatStrengthInternal = 1.f;
    void UpdateCombatAction(float DeltaSeconds);
    EIronOathHandGripMode GripModeForCombatAction(EIronOathCombatAction Action) const;

    bool bManualLeftFingerPose = false;
    bool bManualRightFingerPose = false;
    bool bManualLeftFingerChannels = false;
    bool bManualRightFingerChannels = false;
    EIronOathFingerPose ManualLeftFingerPose = EIronOathFingerPose::Relaxed;
    EIronOathFingerPose ManualRightFingerPose = EIronOathFingerPose::Relaxed;
    FIronOathFingerChannels ManualLeftFingerChannels;
    FIronOathFingerChannels ManualRightFingerChannels;
    float ManualLeftFingerWeight = 1.f;
    float ManualRightFingerWeight = 1.f;
    EIronOathFingerPose ResolveAutoFingerPose(bool bLeft) const;
    FIronOathFingerChannels GetFingerPoseChannels(EIronOathFingerPose Pose) const;
    FIronOathFingerChannels ClampFingerChannels(FIronOathFingerChannels In) const;
    FIronOathFingerChannels InterpFingerChannels(const FIronOathFingerChannels& Current, const FIronOathFingerChannels& Target, float DeltaSeconds, float Speed) const;
    void UpdateFingerGrip(float DeltaSeconds);
    void ResetFingerGrip(float DeltaSeconds);

    float RecoilStrengthInternal = 0.f;
    float ToolImpactStrengthInternal = 0.f;
    bool IsTwoHandGripMode(EIronOathHandGripMode Mode) const;
    float GetGripModeRecoilScale(EIronOathHandGripMode Mode) const;
    float GetGripModeImpactScale(EIronOathHandGripMode Mode) const;
    void UpdateHandIKAndImpulses(float DeltaSeconds);
    void ResetHandIK(float DeltaSeconds);

    float AimModeBlendAlphaInternal = 0.f;
    void UpdateUpperBodyAimLook(class APawn* Pawn, float DeltaSeconds);

    void UpdateDirectionalWarp(class UCharacterMovementComponent* Move, float DeltaSeconds);
    EIronOathOctantDirection ResolveOctant(float AngleDeg) const;
    void UpdateFootLockForSide(bool bLeft, const FVector& CurrentFootWorld, const FVector& PlantWorld, bool bHasGround, float PlantCurve, float DeltaSeconds);
};
