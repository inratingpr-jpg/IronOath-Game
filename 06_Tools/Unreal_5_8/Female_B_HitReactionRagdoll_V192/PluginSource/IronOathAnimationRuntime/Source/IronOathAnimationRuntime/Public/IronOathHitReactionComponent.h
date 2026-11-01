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

DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FIronOathReactionStartedSignature, EIronOathReactionKind, Reaction, EIronOathReactionDirection, Direction, float, Strength);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FIronOathRagdollStateSignature, bool, bRagdollActive);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathHitReactionComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathHitReactionComponent();
    virtual void BeginPlay() override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction") bool bAuthorityOnly = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction") bool bAutoLoadFemaleBV192Montages = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction") bool bEnableKnockback = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction") bool bEnableDeathRagdoll = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction") bool bEnablePartialPhysicsHitReact = false;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float HeavyReactionThreshold = 1.15f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float KnockbackThreshold = 1.35f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float HeadReactionBonus = 0.15f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float KnockbackVelocity = 380.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float KnockbackUpVelocity = 85.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Reaction|Thresholds", meta=(ClampMin="0.0")) float MaxKnockbackVelocity = 720.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ragdoll", meta=(ClampMin="0.0")) float DeathRagdollDelay = 0.42f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ragdoll", meta=(ClampMin="0.0")) float DeathImpulseScale = 115.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ragdoll") FName RagdollRootBone = TEXT("pelvis");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ragdoll") FName RagdollCollisionProfile = TEXT("Ragdoll");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ragdoll", meta=(ClampMin="0.02")) float PartialPhysicsDuration = 0.16f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Ragdoll", meta=(ClampMin="0.0", ClampMax="1.0")) float PartialPhysicsBlendWeight = 0.35f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Assets") TMap<EIronOathReactionDirection, TSoftObjectPtr<UAnimMontage>> LightHitMontages;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Assets") TMap<EIronOathReactionDirection, TSoftObjectPtr<UAnimMontage>> HeavyHitMontages;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Assets") TMap<EIronOathReactionDirection, TSoftObjectPtr<UAnimMontage>> DeathMontages;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Assets") TSoftObjectPtr<UAnimMontage> GuardBreakMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Assets") TSoftObjectPtr<UAnimMontage> PoiseBreakMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Assets") TSoftObjectPtr<UAnimMontage> ParriedStaggerMontage;

    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Reaction") EIronOathReactionKind CurrentReaction = EIronOathReactionKind::None;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Reaction") EIronOathReactionDirection CurrentDirection = EIronOathReactionDirection::Front;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Reaction") int32 ReactionSerial = 0;
    UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_Ragdoll, Category="IronOath|Ragdoll") bool bInRagdoll = false;

    UPROPERTY(BlueprintAssignable, Category="IronOath|Reaction") FIronOathReactionStartedSignature OnReactionStarted;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Ragdoll") FIronOathRagdollStateSignature OnRagdollStateChanged;

    UFUNCTION(BlueprintCallable, Category="IronOath|Reaction")
    void HandleResolvedCombatHit(const FIronOathResolvedHit& Result, AActor* DamageCauser, const FHitResult& HitResult, FVector AttackDirectionWS, float ReactionStrength);

    UFUNCTION(BlueprintCallable, Category="IronOath|Reaction")
    void HandleParriedBy(AActor* Defender, FVector DefenderDirectionWS, float Strength = 1.f);

    UFUNCTION(BlueprintCallable, Category="IronOath|Reaction")
    void TriggerEnvironmentalDeath(FVector ImpulseWS, FVector HitLocationWS, FName HitBone = NAME_None);

    UFUNCTION(BlueprintCallable, Category="IronOath|Reaction") void LoadDefaultFemaleBV192Montages();
    UFUNCTION(BlueprintCallable, Category="IronOath|Ragdoll") bool CanRagdoll() const;
    UFUNCTION(BlueprintCallable, Category="IronOath|Ragdoll") void ForceDeathRagdoll(FVector ImpulseWS, FVector HitLocationWS, FName HitBone = NAME_None);
    UFUNCTION(BlueprintCallable, Category="IronOath|Ragdoll") void StopRagdollForTesting();
    UFUNCTION(BlueprintCallable, Category="IronOath|Reaction") void ResetReactionStateAfterRespawn();

protected:
    UFUNCTION(NetMulticast, Reliable) void MulticastPlayReaction(EIronOathReactionKind Reaction, EIronOathReactionDirection Direction, float Strength);
    UFUNCTION(NetMulticast, Reliable) void MulticastStartRagdoll(FVector_NetQuantize ImpulseWS, FVector_NetQuantize HitLocationWS, FName HitBone);
    UFUNCTION(NetMulticast, Reliable) void MulticastStopRagdoll();
    UFUNCTION(NetMulticast, Unreliable) void MulticastPartialPhysicsHit(FName HitBone, FVector_NetQuantize ImpulseWS, FVector_NetQuantize HitLocationWS);

private:
    FTimerHandle DeathRagdollTimer;
    FTimerHandle PartialPhysicsTimer;
    FVector PendingRagdollImpulse = FVector::ZeroVector;
    FVector PendingRagdollLocation = FVector::ZeroVector;
    FName PendingRagdollBone = NAME_None;
    bool bDeathReactionStarted = false;
    bool bLocalRagdollApplied = false;
    FName SavedMeshCollisionProfile = NAME_None;
    ECollisionEnabled::Type SavedCapsuleCollision = ECollisionEnabled::QueryAndPhysics;

    UFUNCTION() void OnRep_Ragdoll();
    void StartPendingDeathRagdoll();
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
