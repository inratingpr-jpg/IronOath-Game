#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/EngineTypes.h"
#include "IronOathLedgeComponent.generated.h"

class ACharacter;
class UAnimMontage;

UENUM(BlueprintType)
enum class EIronOathLedgeState : uint8
{
    None,
    Grabbing,
    Hanging,
    Shimmying,
    ClimbingUp,
    Dropping,
    CornerTurning,
    Transferring
};

USTRUCT(BlueprintType)
struct FIronOathLedgeCandidate
{
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly) bool bValid = false;
    UPROPERTY(BlueprintReadOnly) FVector WallPoint = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly) FVector WallNormal = FVector::ForwardVector;
    UPROPERTY(BlueprintReadOnly) FVector TopPoint = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly) FVector HangTarget = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly) FVector ClimbTarget = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly) FRotator FaceRotation = FRotator::ZeroRotator;
    UPROPERTY(BlueprintReadOnly) float RelativeTopHeightCm = 0.f;
    UPROPERTY(BlueprintReadOnly) bool bCanClimbUp = false;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FIronOathLedgeStateChangedSignature, EIronOathLedgeState, PreviousState, EIronOathLedgeState, NewState);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FIronOathLedgeCornerSignature, int32, DirectionSign, bool, bOuterCorner, FVector, TargetTopWS);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FIronOathLedgeTransferSignature, FVector2D, Input, FVector, TargetTopWS, float, DistanceCm);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathLedgeComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathLedgeComponent();
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection") TEnumAsByte<ECollisionChannel> TraceChannel = ECC_Visibility;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="20.0")) float ForwardReach = 78.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="1.0")) float WallProbeRadius = 14.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection") float ForwardProbeHeight = 46.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="20.0")) float TopProbeUp = 145.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="20.0")) float TopProbeDown = 190.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="0.0")) float TopProbeInset = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection") float MinRelativeTopHeight = 15.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection") float MaxRelativeTopHeight = 125.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="1.0", ClampMax="60.0")) float MaxTopSlopeDegrees = 25.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="0.0", ClampMax="0.8")) float MaxWallNormalZ = 0.30f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="0.0")) float MaxGrabDownSpeed = 850.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection") float MaxGrabUpSpeed = 220.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection") bool bAllowGroundGrab = false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection") bool bAutoGrabWhileFalling = false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="0.05")) float AutoGrabRetrySeconds = 0.12f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Alignment", meta=(ClampMin="20.0")) float HangWallOffset = 56.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Alignment", meta=(ClampMin="20.0")) float HangCenterBelowTop = 74.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Alignment", meta=(ClampMin="10.0")) float TopStandInset = 58.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Alignment", meta=(ClampMin="0.0")) float StandHeightClearance = 3.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Alignment", meta=(ClampMin="1.0")) float AlignmentInterpSpeed = 18.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Shimmy", meta=(ClampMin="10.0")) float ShimmySpeed = 45.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Shimmy", meta=(ClampMin="1.0")) float ShimmyProbeStep = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Shimmy", meta=(ClampMin="1.0", ClampMax="75.0")) float MaxShimmyNormalChangeDegrees = 28.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Shimmy") bool bAllowCornerShimmy = false;

    // V200 corner turns.
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Corner") bool bAutoCornerFromShimmy = false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Corner", meta=(ClampMin="10.0")) float CornerProbeSide = 42.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Corner", meta=(ClampMin="10.0", ClampMax="80.0")) float MinCornerAngleDegrees = 35.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Corner", meta=(ClampMin="45.0", ClampMax="150.0")) float MaxCornerAngleDegrees = 120.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Corner", meta=(ClampMin="0.1")) float CornerTurnSeconds = 0.75f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Corner", meta=(ClampMin="0.0")) float OuterCornerArcCm = 24.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Corner", meta=(ClampMin="0.0")) float MaxCornerTopDeltaCm = 48.f;

    // V200 ledge-to-ledge transfer.
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Transfer", meta=(ClampMin="40.0")) float MinTransferDistanceCm = 60.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Transfer", meta=(ClampMin="100.0")) float MaxTransferHorizontalCm = 155.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Transfer", meta=(ClampMin="0.0")) float MaxTransferUpCm = 65.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Transfer", meta=(ClampMin="0.0")) float MaxTransferDownCm = 100.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Transfer", meta=(ClampMin="0.1")) float TransferBaseSeconds = 0.68f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Transfer", meta=(ClampMin="0.0")) float TransferArcHeightCm = 28.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Transfer", meta=(ClampMin="3", ClampMax="24")) int32 TransferArcSamples = 9;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Transfer") bool bDropIfTransferInterrupted = true;

    // V201 historical rock-climbing risk. A valid trace is only an opportunity, not a guaranteed catch.
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical") bool bHistoricalRiskModelV201 = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0", ClampMax="1.0")) float GripSkill01 = 0.55f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0", ClampMax="1.0")) float ExternalGripCondition01 = 1.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0", ClampMax="1.0")) float BaseFallingGrabChance = 0.86f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0", ClampMax="1.0")) float BaseTransferCatchChance = 0.80f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0", ClampMax="1.0")) float MinimumCatchChance = 0.12f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0")) float GrabStaminaCost = 7.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0")) float TransferStaminaCost = 16.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0")) float ClimbUpStaminaCost = 12.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0")) float HangStaminaPerSecond = 2.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0")) float ShimmyStaminaPerSecond = 5.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0")) float MinimumStaminaForTransfer = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0")) float FailedTransferHorizontalSpeed = 225.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0")) float FailedTransferUpSpeed = 115.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Historical", meta=(ClampMin="0.0")) float FailedTransferLateralErrorDegrees = 18.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|IK", meta=(ClampMin="8.0")) float HandSpacing = 36.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|IK", meta=(ClampMin="20.0")) float FootBraceDrop = 112.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|IK", meta=(ClampMin="5.0")) float FootSpacing = 30.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|IK") float SurfaceIKOffset = 2.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Motion", meta=(ClampMin="0.05")) float GrabSeconds = 0.36f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Motion", meta=(ClampMin="0.1")) float ClimbUpSeconds = 1.45f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Motion", meta=(ClampMin="0.0")) float ClimbArcHeight = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Motion") bool bUseProceduralClimbUp = true;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") bool bAutoLoadFemaleBV200Montages = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> GrabMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> ClimbUpMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> DropMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> CornerInnerLeftMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> CornerInnerRightMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> CornerOuterLeftMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> CornerOuterRightMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> TransferLeftMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> TransferRightMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> TransferUpMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> TransferDownMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> TransferCatchMontage;

    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") bool bLedgeActive = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") EIronOathLedgeState LedgeState = EIronOathLedgeState::None;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") FVector LedgeWallNormalWS = FVector::ForwardVector;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") FVector LedgeTopPointWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") FVector HangTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") FVector ClimbTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") float ShimmyInput = 0.f;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") bool bCanClimbUp = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") float LedgeProgress01 = 0.f;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge|V200") int32 CornerDirectionSign = 0;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge|V200") bool bCornerOuter = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge|V200") FVector2D TransferInput = FVector2D::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge|V200") FVector TransferTargetTopWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") float LedgeLayerAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") float LedgeIKAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector LeftHandLedgeTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector RightHandLedgeTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector LeftFootLedgeTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector RightFootLedgeTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge|Historical") float LastGripChance01 = 1.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge|Historical") bool bLastGripSucceeded = true;

    UPROPERTY(BlueprintAssignable, Category="IronOath|Ledge") FIronOathLedgeStateChangedSignature OnLedgeStateChanged;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Ledge|V200") FIronOathLedgeCornerSignature OnCornerTurnStarted;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Ledge|V200") FIronOathLedgeTransferSignature OnTransferStarted;

    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") bool TryGrabLedge();
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") bool DetectLedge(FIronOathLedgeCandidate& OutCandidate) const;
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") void SetShimmyInput(float AxisValue);
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") bool TryClimbUp();
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") void DropFromLedge();
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") void CancelLedge(bool bDropToFall = true);
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge|V200") bool TryCornerTurn(float DirectionSign);
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge|V200") bool DetectCornerCandidate(float DirectionSign, FIronOathLedgeCandidate& OutCandidate, bool& bOutOuterCorner) const;
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge|V200") bool TryLedgeTransfer(float SideInput, float VerticalInput);
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge|V200") bool DetectTransferTarget(float SideInput, float VerticalInput, FIronOathLedgeCandidate& OutCandidate) const;
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") void LoadDefaultFemaleBV200Montages();
    UFUNCTION(BlueprintPure, Category="IronOath|Ledge") FName GetClimbUpWarpTargetName() const { return TEXT("LedgeClimbEnd"); }
    UFUNCTION(BlueprintPure, Category="IronOath|Ledge|V200") FName GetCornerWarpTargetName() const { return TEXT("LedgeCornerEnd"); }
    UFUNCTION(BlueprintPure, Category="IronOath|Ledge|V200") FName GetTransferWarpTargetName() const { return TEXT("LedgeTransferEnd"); }

protected:
    UFUNCTION(Server, Reliable) void ServerTryGrabLedge();
    UFUNCTION(Server, Unreliable) void ServerSetShimmyInput(float AxisValue);
    UFUNCTION(Server, Reliable) void ServerTryClimbUp();
    UFUNCTION(Server, Reliable) void ServerDropFromLedge();
    UFUNCTION(Server, Reliable) void ServerCancelLedge(bool bDropToFall);
    UFUNCTION(Server, Reliable) void ServerTryCornerTurn(float DirectionSign);
    UFUNCTION(Server, Reliable) void ServerTryLedgeTransfer(float SideInput, float VerticalInput);
    UFUNCTION(NetMulticast, Reliable) void MulticastPlayLedgeMontage(EIronOathLedgeState State);
    UFUNCTION(NetMulticast, Reliable) void MulticastPlayV200Montage(EIronOathLedgeState State, int32 DirectionSign, bool bOuter, FVector2D InTransferInput);

private:
    UPROPERTY(Transient) TObjectPtr<ACharacter> CharacterOwner = nullptr;
    FRotator FaceRotation = FRotator::ZeroRotator;
    FTransform TransitionStart = FTransform::Identity;
    float TransitionElapsed = 0.f;
    float TransitionDuration = 0.f;
    float AutoGrabCooldownRemaining = 0.f;
    bool bMovementCached = false;
    uint8 PreviousMovementMode = 0;
    uint8 PreviousCustomMode = 0;
    float PreviousMaxFlySpeed = 600.f;
    float PreviousBrakingFlying = 0.f;
    FIronOathLedgeCandidate PendingCandidate;
    FVector TransitionArcDirection = FVector::ZeroVector;

    bool CanStartLedge() const;
    bool StartLedgeServer(const FIronOathLedgeCandidate& Candidate);
    bool AttemptGrabServer(const FIronOathLedgeCandidate& Candidate);
    float ComputeGrabChance01() const;
    float ComputeTransferChance01(const FIronOathLedgeCandidate& Candidate) const;
    bool RollGrip(float Chance01);
    bool SpendStamina(float Cost);
    void DrainGripStamina(float Cost);
    void FailTransferToFall(float SideInput, float VerticalInput);
    bool StartCornerTurnServer(const FIronOathLedgeCandidate& Candidate, int32 DirectionSign, bool bOuter);
    bool StartTransferServer(const FIronOathLedgeCandidate& Candidate, float SideInput, float VerticalInput);
    void CommitCandidate(const FIronOathLedgeCandidate& Candidate);
    void SetLedgeState(EIronOathLedgeState NewState);
    void TickGrabServer(float DeltaTime);
    void TickHangServer(float DeltaTime);
    void TickShimmyServer(float DeltaTime);
    void TickClimbUpServer(float DeltaTime);
    void TickCornerTurnServer(float DeltaTime);
    void TickTransferServer(float DeltaTime);
    void FinishLedgeServer(bool bDropToFall, bool bPreserveExternalMovement = false);
    void CacheMovement();
    void ApplyHangMovementMode();
    void RestoreMovement(bool bDropToFall);
    bool BuildCandidateFromWallHit(const FHitResult& WallHit, FIronOathLedgeCandidate& OutCandidate) const;
    bool FindContinuation(const FVector& ProposedHangCenter, FIronOathLedgeCandidate& OutCandidate) const;
    bool IsTransferArcClear(const FVector& Start, const FVector& End, float ArcHeight) const;
    bool IsCapsuleLocationClear(const FVector& CapsuleCenter) const;
    bool IsTopStandTargetClear(const FVector& TopPoint, const FVector& WallNormal, FVector& OutCenter) const;
    void UpdateIKTargets();
};
