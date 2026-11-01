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
    Dropping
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
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="20.0")) float ForwardReach = 92.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="1.0")) float WallProbeRadius = 14.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection") float ForwardProbeHeight = 46.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="20.0")) float TopProbeUp = 145.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="20.0")) float TopProbeDown = 190.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="0.0")) float TopProbeInset = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection") float MinRelativeTopHeight = 15.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection") float MaxRelativeTopHeight = 125.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="1.0", ClampMax="60.0")) float MaxTopSlopeDegrees = 25.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="0.0", ClampMax="0.8")) float MaxWallNormalZ = 0.30f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="0.0")) float MaxGrabDownSpeed = 1050.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection") float MaxGrabUpSpeed = 220.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection") bool bAllowGroundGrab = false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection") bool bAutoGrabWhileFalling = false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Detection", meta=(ClampMin="0.05")) float AutoGrabRetrySeconds = 0.12f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Alignment", meta=(ClampMin="20.0")) float HangWallOffset = 56.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Alignment", meta=(ClampMin="20.0")) float HangCenterBelowTop = 74.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Alignment", meta=(ClampMin="10.0")) float TopStandInset = 58.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Alignment", meta=(ClampMin="0.0")) float StandHeightClearance = 3.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Alignment", meta=(ClampMin="1.0")) float AlignmentInterpSpeed = 18.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Shimmy", meta=(ClampMin="10.0")) float ShimmySpeed = 76.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Shimmy", meta=(ClampMin="1.0")) float ShimmyProbeStep = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Shimmy", meta=(ClampMin="1.0", ClampMax="75.0")) float MaxShimmyNormalChangeDegrees = 28.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Shimmy") bool bAllowCornerShimmy = false;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|IK", meta=(ClampMin="8.0")) float HandSpacing = 36.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|IK", meta=(ClampMin="20.0")) float FootBraceDrop = 112.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|IK", meta=(ClampMin="5.0")) float FootSpacing = 30.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|IK") float SurfaceIKOffset = 2.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Motion", meta=(ClampMin="0.05")) float GrabSeconds = 0.22f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Motion", meta=(ClampMin="0.1")) float ClimbUpSeconds = 0.92f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Motion", meta=(ClampMin="0.0")) float ClimbArcHeight = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Motion") bool bUseProceduralClimbUp = true;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") bool bAutoLoadFemaleBV199Montages = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> GrabMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> ClimbUpMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ledge|Assets") TSoftObjectPtr<UAnimMontage> DropMontage;

    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") bool bLedgeActive = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") EIronOathLedgeState LedgeState = EIronOathLedgeState::None;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") FVector LedgeWallNormalWS = FVector::ForwardVector;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") FVector LedgeTopPointWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") FVector HangTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") FVector ClimbTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") float ShimmyInput = 0.f;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") bool bCanClimbUp = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ledge") float LedgeProgress01 = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") float LedgeLayerAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") float LedgeIKAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector LeftHandLedgeTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector RightHandLedgeTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector LeftFootLedgeTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Ledge") FVector RightFootLedgeTargetWS = FVector::ZeroVector;

    UPROPERTY(BlueprintAssignable, Category="IronOath|Ledge") FIronOathLedgeStateChangedSignature OnLedgeStateChanged;

    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") bool TryGrabLedge();
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") bool DetectLedge(FIronOathLedgeCandidate& OutCandidate) const;
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") void SetShimmyInput(float AxisValue);
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") bool TryClimbUp();
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") void DropFromLedge();
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") void CancelLedge(bool bDropToFall = true);
    UFUNCTION(BlueprintCallable, Category="IronOath|Ledge") void LoadDefaultFemaleBV199Montages();
    UFUNCTION(BlueprintPure, Category="IronOath|Ledge") FName GetClimbUpWarpTargetName() const { return TEXT("LedgeClimbEnd"); }

protected:
    UFUNCTION(Server, Reliable) void ServerTryGrabLedge();
    UFUNCTION(Server, Unreliable) void ServerSetShimmyInput(float AxisValue);
    UFUNCTION(Server, Reliable) void ServerTryClimbUp();
    UFUNCTION(Server, Reliable) void ServerDropFromLedge();
    UFUNCTION(Server, Reliable) void ServerCancelLedge(bool bDropToFall);
    UFUNCTION(NetMulticast, Reliable) void MulticastPlayLedgeMontage(EIronOathLedgeState State);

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

    bool CanStartLedge() const;
    bool StartLedgeServer(const FIronOathLedgeCandidate& Candidate);
    void SetLedgeState(EIronOathLedgeState NewState);
    void TickGrabServer(float DeltaTime);
    void TickHangServer(float DeltaTime);
    void TickShimmyServer(float DeltaTime);
    void TickClimbUpServer(float DeltaTime);
    void FinishLedgeServer(bool bDropToFall, bool bPreserveExternalMovement = false);
    void CacheMovement();
    void ApplyHangMovementMode();
    void RestoreMovement(bool bDropToFall);
    bool BuildCandidateFromWallHit(const FHitResult& WallHit, FIronOathLedgeCandidate& OutCandidate) const;
    bool FindContinuation(const FVector& ProposedHangCenter, FIronOathLedgeCandidate& OutCandidate) const;
    bool IsCapsuleLocationClear(const FVector& CapsuleCenter) const;
    bool IsTopStandTargetClear(const FVector& TopPoint, const FVector& WallNormal, FVector& OutCenter) const;
    void UpdateIKTargets();
};
