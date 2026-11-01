#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/EngineTypes.h"
#include "IronOathTraversalComponent.generated.h"

class ACharacter;

UENUM(BlueprintType)
enum class EIronOathTraversalType : uint8
{
    None,
    LowVault,
    HighVault,
    MantleLow,
    MantleHigh,
    ClimbOver,
    SprintVault
};

UENUM(BlueprintType)
enum class EIronOathTraversalState : uint8
{
    Idle,
    Detecting,
    Traversing,
    Recovering
};

USTRUCT(BlueprintType)
struct FIronOathTraversalCandidate
{
    GENERATED_BODY()

    UPROPERTY(BlueprintReadOnly) bool bValid = false;
    UPROPERTY(BlueprintReadOnly) EIronOathTraversalType Type = EIronOathTraversalType::None;
    UPROPERTY(BlueprintReadOnly) float ObstacleHeightCm = 0.f;
    UPROPERTY(BlueprintReadOnly) float ObstacleDepthCm = 0.f;
    UPROPERTY(BlueprintReadOnly) FVector WallPoint = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly) FVector WallNormal = FVector::ForwardVector;
    UPROPERTY(BlueprintReadOnly) FVector TopPoint = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly) FVector EndPoint = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly) FRotator TargetRotation = FRotator::ZeroRotator;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FIronOathTraversalStartedSignature, EIronOathTraversalType, Type, float, ObstacleHeightCm);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FIronOathTraversalFinishedSignature, EIronOathTraversalType, Type, bool, bCompleted);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathTraversalComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathTraversalComponent();
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    // Detection. 1 uu = 1 cm. Designed for human-scale Female B.
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Historical") bool bHistoricalChinaV201 = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection") TEnumAsByte<ECollisionChannel> TraceChannel = ECC_Visibility;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="40.0")) float DetectionDistance = 125.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="4.0")) float ForwardProbeRadius = 16.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="20.0")) float MinObstacleHeight = 38.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="50.0")) float LowVaultMaxHeight = 78.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="60.0")) float HighVaultMaxHeight = 95.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="80.0")) float MantleLowMaxHeight = 150.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="100.0")) float MantleHighMaxHeight = 190.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="120.0")) float ClimbOverMaxHeight = 225.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="20.0")) float MaxVaultDepth = 65.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="20.0")) float MaxClimbOverDepth = 85.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="20.0")) float MaxDepthProbe = 150.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="1.0", ClampMax="60.0")) float MaxTopSlopeDegrees = 28.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="0.0")) float MinVaultSpeed = 0.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="0.0")) float SprintVaultMinSpeed = 9999.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="50.0")) float SprintVaultMaxHeight = 110.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection", meta=(ClampMin="0.0")) float AirMantleMaxDownSpeed = 650.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Detection") bool bAllowAirMantle = false;

    // Procedural scaffold movement. Disable after production root-motion + Motion Warping montages are wired.
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Motion") bool bUseProceduralTraversalMotion = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Motion", meta=(ClampMin="0.1")) float SprintVaultDuration = 1.10f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Motion", meta=(ClampMin="0.1")) float LowVaultDuration = 0.95f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Motion", meta=(ClampMin="0.1")) float HighVaultDuration = 1.20f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Motion", meta=(ClampMin="0.1")) float MantleLowDuration = 1.15f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Motion", meta=(ClampMin="0.1")) float MantleHighDuration = 1.55f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Motion", meta=(ClampMin="0.1")) float ClimbOverDuration = 2.10f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Motion", meta=(ClampMin="0.0")) float VaultArcHeight = 10.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Motion", meta=(ClampMin="0.0")) float EndForwardClearance = 42.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Motion", meta=(ClampMin="0.0")) float CapsuleClearanceInflation = 3.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Traversal|Motion", meta=(ClampMin="0.01")) float RecoverySeconds = 0.10f;

    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Traversal") bool bIsTraversing = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Traversal") EIronOathTraversalType CurrentTraversalType = EIronOathTraversalType::None;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Traversal") EIronOathTraversalState CurrentTraversalState = EIronOathTraversalState::Idle;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Traversal") float ObstacleHeightCm = 0.f;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Traversal") float ObstacleDepthCm = 0.f;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Traversal") FVector TraversalTopTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Traversal") FVector TraversalEndTargetWS = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Traversal") FRotator TraversalTargetRotation = FRotator::ZeroRotator;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Traversal") float TraversalProgress01 = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Traversal") float TraversalLayerAlpha = 0.f;

    UPROPERTY(BlueprintAssignable, Category="IronOath|Traversal") FIronOathTraversalStartedSignature OnTraversalStarted;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Traversal") FIronOathTraversalFinishedSignature OnTraversalFinished;

    UFUNCTION(BlueprintCallable, Category="IronOath|Traversal") bool TryTraversal();
    UFUNCTION(BlueprintCallable, Category="IronOath|Traversal") bool DetectTraversal(FIronOathTraversalCandidate& OutCandidate) const;
    UFUNCTION(BlueprintCallable, Category="IronOath|Traversal") void CancelTraversal(bool bDropToFall = false);
    UFUNCTION(BlueprintPure, Category="IronOath|Traversal") FName GetRecommendedMotionWarpTargetName() const;

protected:
    UFUNCTION(Server, Reliable) void ServerTryTraversal();
    UFUNCTION(Server, Reliable) void ServerCancelTraversal(bool bDropToFall);

private:
    UPROPERTY(Transient) TObjectPtr<ACharacter> CharacterOwner = nullptr;
    FTransform TraversalStartTransform = FTransform::Identity;
    float TraversalElapsed = 0.f;
    float TraversalDuration = 0.f;
    float RecoveryRemaining = 0.f;
    bool bCachedMovement = false;
    uint8 PreviousMovementMode = 0;
    uint8 PreviousCustomMode = 0;
    float PreviousMaxFlySpeed = 600.f;
    float PreviousBrakingFlying = 0.f;

    bool CanStartTraversal() const;
    bool StartTraversalServer(const FIronOathTraversalCandidate& Candidate);
    void FinishTraversal(bool bCompleted, bool bDropToFall);
    void TickTraversal(float DeltaTime);
    float GetDurationForType(EIronOathTraversalType Type) const;
    void CacheMovement();
    void ApplyTraversalMovementMode();
    void RestoreMovement(bool bDropToFall);
    bool IsCapsuleLocationClear(const FVector& CapsuleCenter) const;
    bool FindObstacleFarEdge(const FVector& Forward, const FVector& Right, const FVector& TopPoint, float& OutDepth, FVector& OutFarEdge) const;
    bool FindLandingBeyond(const FVector& Forward, const FVector& FarEdge, FVector& OutLandingPoint) const;
};
