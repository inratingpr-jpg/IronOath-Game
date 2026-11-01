#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/EngineTypes.h"
#include "IronOathCombatDamageTypes.h"
#include "IronOathHitReactionComponent.generated.h"

class UAnimMontage;
class USkeletalMeshComponent;
class UIronOathHealthDefenseComponent;

UENUM(BlueprintType)
enum class EIronOathReactionKind : uint8
{
    None,
    LightHit,
    HeavyHit,
    GuardBreak,
    PoiseBreak,
    ParriedStagger,
    Knockback,
    Death
};

UENUM(BlueprintType)
enum class EIronOathReactionDirection : uint8
{
    Front,
    Back,
    Left,
    Right
};

UENUM(BlueprintType)
enum class EIronOathRagdollPurpose : uint8
{
    None,
    Knockdown,
    Death
};

UENUM(BlueprintType)
enum class EIronOathGetUpOrientation : uint8
{
    Back,
    Front,
    LeftSide,
    RightSide
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FIronOathReactionStartedSignature, EIronOathReactionKind, Reaction, EIronOathReactionDirection, Direction, float, Strength);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FIronOathRagdollStateSignature, bool, bRagdollActive);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FIronOathRecoveryStartedSignature, EIronOathGetUpOrientation, Orientation);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FIronOathRecoveryFinishedSignature);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathHitReactionComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathHitReactionComponent();
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction") bool bAuthorityOnly = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction") bool bAutoLoadFemaleBV192Montages = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction") bool bEnableKnockback = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction") bool bEnableDeathRagdoll = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction") bool bEnablePartialPhysicsHitReact = false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction") bool bAutoKnockdownOnHeavyImpact = true;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float HeavyReactionThreshold = 1.15f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float KnockbackThreshold = 1.35f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float HeadReactionBonus = 0.15f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float KnockbackVelocity = 380.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float KnockbackUpVelocity = 85.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float MaxKnockbackVelocity = 720.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float KnockdownReactionThreshold = 1.75f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float KnockdownImpulseScale = 6500.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ragdoll", meta=(ClampMin="0.0")) float DeathRagdollDelay = 0.42f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ragdoll", meta=(ClampMin="0.0")) float DeathImpulseScale = 115.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ragdoll") FName RagdollRootBone = TEXT("pelvis");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ragdoll") FName RagdollCollisionProfile = TEXT("Ragdoll");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ragdoll", meta=(ClampMin="0.02")) float PartialPhysicsDuration = 0.16f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ragdoll", meta=(ClampMin="0.0", ClampMax="1.0")) float PartialPhysicsBlendWeight = 0.35f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery") bool bEnableKnockdownRecovery = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery") bool bAutoRecoverKnockdown = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery", meta=(ClampMin="0.0")) float KnockdownMinRagdollTime = 0.85f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery", meta=(ClampMin="0.0")) float RecoverySettleSpeedThreshold = 42.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery", meta=(ClampMin="0.0")) float RecoverySettleHoldTime = 0.32f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery", meta=(ClampMin="0.1")) float RecoveryMaxWait = 4.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery", meta=(ClampMin="0.1")) float RecoveryFallbackDuration = 1.45f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery", meta=(ClampMin="10.0")) float RecoveryGroundTraceDistance = 180.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery", meta=(ClampMin="0.0")) float RecoveryCapsuleExtraClearance = 2.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery") FName RecoverySnapshotName = TEXT("IronOathRagdollPose");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery") FName RecoverySlotName = TEXT("FullBodyRecovery");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery|Bones") FName RecoveryPelvisBone = TEXT("pelvis");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery|Bones") FName RecoveryChestBone = TEXT("spine_03");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery|Bones") FName RecoveryLeftShoulderBone = TEXT("clavicle_l");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Recovery|Bones") FName RecoveryRightShoulderBone = TEXT("clavicle_r");

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Assets") TMap<EIronOathReactionDirection, TSoftObjectPtr<UAnimMontage>> LightHitMontages;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Assets") TMap<EIronOathReactionDirection, TSoftObjectPtr<UAnimMontage>> HeavyHitMontages;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Assets") TMap<EIronOathReactionDirection, TSoftObjectPtr<UAnimMontage>> DeathMontages;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Assets") TSoftObjectPtr<UAnimMontage> GuardBreakMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Assets") TSoftObjectPtr<UAnimMontage> PoiseBreakMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Assets") TSoftObjectPtr<UAnimMontage> ParriedStaggerMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Assets") TMap<EIronOathGetUpOrientation, TSoftObjectPtr<UAnimMontage>> GetUpMontages;

    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Reaction") EIronOathReactionKind CurrentReaction = EIronOathReactionKind::None;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Reaction") EIronOathReactionDirection CurrentDirection = EIronOathReactionDirection::Front;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Reaction") int32 ReactionSerial = 0;
    UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_Ragdoll, Category="IronOath|Ragdoll") bool bInRagdoll = false;

    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Ragdoll") EIronOathRagdollPurpose RagdollPurpose = EIronOathRagdollPurpose::None;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Recovery") EIronOathGetUpOrientation CurrentGetUpOrientation = EIronOathGetUpOrientation::Back;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Recovery") bool bRecoveryInProgress = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Recovery") int32 RecoverySerial = 0;

    UPROPERTY(BlueprintAssignable, Category="IronOath|Reaction") FIronOathReactionStartedSignature OnReactionStarted;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Ragdoll") FIronOathRagdollStateSignature OnRagdollStateChanged;

    UPROPERTY(BlueprintAssignable, Category="IronOath|Recovery") FIronOathRecoveryStartedSignature OnRecoveryStarted;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Recovery") FIronOathRecoveryFinishedSignature OnRecoveryFinished;

    UFUNCTION(BlueprintCallable, Category="IronOath|Reaction")
    void HandleResolvedCombatHit(const FIronOathResolvedHit& Result, AActor* DamageCauser, const FHitResult& HitResult, FVector AttackDirectionWS, float ReactionStrength);

    UFUNCTION(BlueprintCallable, Category="IronOath|Reaction")
    void HandleParriedBy(AActor* Defender, FVector DefenderDirectionWS, float Strength = 1.f);

    UFUNCTION(BlueprintCallable, Category="IronOath|Reaction")
    void TriggerEnvironmentalDeath(FVector ImpulseWS, FVector HitLocationWS, FName HitBone = NAME_None);

    UFUNCTION(BlueprintCallable, Category="IronOath|Reaction") void LoadDefaultFemaleBV192Montages();
    UFUNCTION(BlueprintCallable, Category="IronOath|Recovery") void LoadDefaultFemaleBV193GetUpMontages();
    UFUNCTION(BlueprintCallable, Category="IronOath|Ragdoll") void TriggerKnockdown(FVector ImpulseWS, FVector HitLocationWS, FName HitBone = NAME_None, float MinimumDownTime = -1.f);
    UFUNCTION(BlueprintCallable, Category="IronOath|Recovery") void RequestRagdollRecovery();
    UFUNCTION(BlueprintPure, Category="IronOath|Recovery") bool CanRecoverFromRagdoll() const;
    UFUNCTION(BlueprintPure, Category="IronOath|Recovery") EIronOathGetUpOrientation DetectGetUpOrientation() const;
    UFUNCTION(BlueprintCallable, Category="IronOath|Ragdoll") bool CanRagdoll() const;
    UFUNCTION(BlueprintCallable, Category="IronOath|Ragdoll") void ForceDeathRagdoll(FVector ImpulseWS, FVector HitLocationWS, FName HitBone = NAME_None);
    UFUNCTION(BlueprintCallable, Category="IronOath|Ragdoll") void StopRagdollForTesting();
    UFUNCTION(BlueprintCallable, Category="IronOath|Reaction") void ResetReactionStateAfterRespawn();

protected:
    UFUNCTION(NetMulticast, Reliable) void MulticastPlayReaction(EIronOathReactionKind Reaction, EIronOathReactionDirection Direction, float Strength);
    UFUNCTION(NetMulticast, Reliable) void MulticastStartRagdoll(FVector_NetQuantize ImpulseWS, FVector_NetQuantize HitLocationWS, FName HitBone);
    UFUNCTION(NetMulticast, Reliable) void MulticastStopRagdoll();
    UFUNCTION(NetMulticast, Reliable) void MulticastBeginRecovery(EIronOathGetUpOrientation Orientation, FVector_NetQuantize TargetCapsuleLocation);
    UFUNCTION(NetMulticast, Reliable) void MulticastFinishRecovery();
    UFUNCTION(NetMulticast, Unreliable) void MulticastPartialPhysicsHit(FName HitBone, FVector_NetQuantize ImpulseWS, FVector_NetQuantize HitLocationWS);

private:
    FTimerHandle DeathRagdollTimer;
    FTimerHandle PartialPhysicsTimer;
    FTimerHandle RecoveryFinishTimer;
    float RagdollStartWorldTime = 0.f;
    float SettledAccumulatedTime = 0.f;
    float RequestedMinimumDownTime = -1.f;
    bool bRecoveryRequested = false;
    float TorsoNormalCalibrationSign = 1.f;
    FVector PendingRagdollImpulse = FVector::ZeroVector;
    FVector PendingRagdollLocation = FVector::ZeroVector;
    FName PendingRagdollBone = NAME_None;
    bool bDeathReactionStarted = false;
    bool bLocalRagdollApplied = false;
    FName SavedMeshCollisionProfile = NAME_None;
    ECollisionEnabled::Type SavedCapsuleCollision = ECollisionEnabled::QueryAndPhysics;

    UFUNCTION() void OnRep_Ragdoll();
    void StartPendingDeathRagdoll();
    void BeginRecoveryServer();
    void FinishRecoveryServer();
    void CaptureTorsoCalibration();
    bool ComputeRecoveryCapsuleLocation(FVector& OutLocation) const;
    void PlayGetUpLocal(EIronOathGetUpOrientation Orientation);
    UAnimMontage* ResolveGetUpMontage(EIronOathGetUpOrientation Orientation) const;
    void EndPartialPhysicsHit();
    void ApplyRagdollLocal(bool bEnable, const FVector& ImpulseWS, const FVector& HitLocationWS, FName HitBone);
    void ApplyPartialPhysicsLocal(FName HitBone, const FVector& ImpulseWS, const FVector& HitLocationWS);
    void ApplyKnockbackServer(const FVector& AttackDirectionWS, float Strength);
    void PlayReactionLocal(EIronOathReactionKind Reaction, EIronOathReactionDirection Direction, float Strength);
    UAnimMontage* ResolveMontage(EIronOathReactionKind Reaction, EIronOathReactionDirection Direction) const;
    USkeletalMeshComponent* ResolveMesh() const;
    EIronOathReactionDirection ResolveDirection(const FVector& AttackDirectionWS) const;
    EIronOathReactionKind ResolveReactionKind(const FIronOathResolvedHit& Result, float EffectiveStrength) const;
};
