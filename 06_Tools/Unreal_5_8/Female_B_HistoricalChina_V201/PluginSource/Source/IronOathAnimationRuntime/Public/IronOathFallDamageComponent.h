#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/EngineTypes.h"
#include "IronOathCombatDamageTypes.h"
#include "IronOathFallDamageComponent.generated.h"

class ACharacter;
class UAnimMontage;

UENUM(BlueprintType)
enum class EIronOathFallOutcome : uint8
{
    Safe,
    HardLanding,
    LandingRoll,
    Knockdown,
    Lethal
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_FourParams(FIronOathFallResolvedSignature, EIronOathFallOutcome, Outcome, float, ImpactSpeedCmS, float, FallDistanceCm, float, HealthDamage);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathFallDamageComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathFallDamageComponent();
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall") bool bAuthorityOnly = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall") bool bEnableFallDamage = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall") bool bAllowLandingRoll = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall") bool bAutoLoadFemaleBV194Montages = true;

    // cm/s downward impact speed thresholds. Existing V180 hard-land starts around 900 cm/s.
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Thresholds", meta=(ClampMin="0.0")) float HardLandingSpeed = 900.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Thresholds", meta=(ClampMin="0.0")) float DamageStartSpeed = 1050.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Thresholds", meta=(ClampMin="0.0")) float RollMinSpeed = 1100.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Thresholds", meta=(ClampMin="0.0")) float RollMaxSpeed = 1500.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Thresholds", meta=(ClampMin="0.0")) float RollMinHorizontalSpeed = 260.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Thresholds", meta=(ClampMin="0.0")) float KnockdownSpeed = 1450.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Thresholds", meta=(ClampMin="0.0")) float LethalFallSpeed = 1800.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Thresholds", meta=(ClampMin="0.0")) float LethalFallDistance = 1800.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Damage", meta=(ClampMin="0.0")) float MaxNonLethalFallDamage = 85.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Damage", meta=(ClampMin="0.1", ClampMax="4.0")) float DamageExponent = 1.35f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Damage", meta=(ClampMin="0.0", ClampMax="1.0")) float LandingRollDamageMultiplier = 0.55f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Damage", meta=(ClampMin="0.0")) float KnockdownMinTime = 1.05f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Assets") TSoftObjectPtr<UAnimMontage> HardLandingMontage;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Fall|Assets") TSoftObjectPtr<UAnimMontage> LandingRollMontage;

    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Fall") EIronOathFallOutcome LastFallOutcome = EIronOathFallOutcome::Safe;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Fall") float LastImpactSpeed = 0.f;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Fall") float LastFallDistance = 0.f;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Fall") float LastFallDamage = 0.f;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Fall") bool bLandingReactionActive = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Fall") bool bLandingRollActive = false;

    UPROPERTY(BlueprintAssignable, Category="IronOath|Fall") FIronOathFallResolvedSignature OnFallResolved;

    UFUNCTION(BlueprintCallable, Category="IronOath|Fall") void LoadDefaultFemaleBV194Montages();
    UFUNCTION(BlueprintPure, Category="IronOath|Fall") float ComputeFallDamage(float ImpactSpeedCmS) const;
    UFUNCTION(BlueprintPure, Category="IronOath|Fall") EIronOathFallOutcome ClassifyFall(float ImpactSpeedCmS, float FallDistanceCm, float HorizontalSpeedCmS, bool bCrouched) const;
    UFUNCTION(BlueprintCallable, Category="IronOath|Fall") void ResetFallState();

protected:
    UFUNCTION() void HandleCharacterLanded(const FHitResult& Hit);
    UFUNCTION(NetMulticast, Reliable) void MulticastPlayLandingReaction(EIronOathFallOutcome Outcome);

private:
    UPROPERTY(Transient) TObjectPtr<ACharacter> CharacterOwner = nullptr;
    bool bWasFalling = false;
    float HighestAirborneZ = 0.f;
    float PeakDownwardSpeed = 0.f;
    FTimerHandle LandingReactionTimer;

    void ResolveLandingServer(const FHitResult& Hit, float ImpactSpeedCmS, float FallDistanceCm, float HorizontalSpeedCmS, const FVector& LandingVelocity);
    void ClearLandingReactionServer();
    FVector MakeRagdollImpulse(const FVector& LandingVelocity, float ImpactSpeedCmS, bool bLethal) const;
};
