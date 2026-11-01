#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/EngineTypes.h"
#include "IronOathCombatDamageTypes.h"
#include "IronOathHealthDefenseComponent.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FIronOathVitalChangedSignature, float, CurrentValue, float, MaxValue);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FIronOathResolvedHitSignature, const FIronOathResolvedHit&, Result);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FIronOathSimpleActorSignature, AActor*, RelatedActor);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FIronOathSimpleSignature);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathHealthDefenseComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathHealthDefenseComponent();
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Vitals") bool bStartAtMaxVitals = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Replicated, Category="IronOath|Vitals", meta=(ClampMin="1.0")) float MaxHealth = 100.f;
    UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_Health, Category="IronOath|Vitals") float Health = 100.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Replicated, Category="IronOath|Vitals", meta=(ClampMin="0.0")) float MaxStamina = 100.f;
    UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_Stamina, Category="IronOath|Vitals") float Stamina = 100.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Replicated, Category="IronOath|Vitals", meta=(ClampMin="0.0")) float MaxPoise = 100.f;
    UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_Poise, Category="IronOath|Vitals") float Poise = 100.f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Replicated, Category="IronOath|Defense") bool bInvulnerable = false;
    UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_Dead, Category="IronOath|Defense") bool bDead = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Defense") bool bBlocking = false;
    UPROPERTY(BlueprintReadOnly, Replicated, Category="IronOath|Defense") bool bParryWindowOpen = false;
    UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_PoiseBroken, Category="IronOath|Defense") bool bPoiseBroken = false;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Defense", meta=(ClampMin="30.0", ClampMax="180.0")) float BlockArcDegrees = 120.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Defense", meta=(ClampMin="20.0", ClampMax="180.0")) float ParryArcDegrees = 100.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Defense", meta=(ClampMin="0.0", ClampMax="1.0")) float BlockHealthLeak = 0.10f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Defense", meta=(ClampMin="0.0")) float ParryStaminaCost = 6.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Defense", meta=(ClampMin="0.1")) float PoiseBreakDuration = 0.75f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Defense", meta=(ClampMin="0.0")) float StaminaRegenPerSecond = 12.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Defense", meta=(ClampMin="0.0")) float PoiseRegenPerSecond = 8.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Defense", meta=(ClampMin="0.0")) float RegenDelayAfterHit = 1.25f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Armor") TMap<EIronOathHitZone, FIronOathArmorZoneRating> ArmorByZone;

    UPROPERTY(BlueprintAssignable, Category="IronOath|Vitals") FIronOathVitalChangedSignature OnHealthChanged;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Vitals") FIronOathVitalChangedSignature OnStaminaChanged;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Vitals") FIronOathVitalChangedSignature OnPoiseChanged;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Combat") FIronOathResolvedHitSignature OnHitResolved;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Combat") FIronOathSimpleActorSignature OnParrySuccess;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Combat") FIronOathSimpleSignature OnGuardBroken;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Combat") FIronOathSimpleSignature OnPoiseBroken;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Combat") FIronOathSimpleActorSignature OnDeath;

    UFUNCTION(BlueprintCallable, Category="IronOath|Combat")
    FIronOathResolvedHit ApplyIronOathHit(const FIronOathDamageProfile& Profile, AActor* DamageCauser, const FHitResult& HitResult, FVector AttackDirectionWS);

    // V194: environmental/fall damage deliberately bypasses block, parry and worn armor.
    // bForceKill is used by the lethal-fall tier and still respects bInvulnerable.
    UFUNCTION(BlueprintCallable, Category="IronOath|Vitals")
    FIronOathResolvedHit ApplyEnvironmentalDamage(float Damage, EIronOathDamageKind DamageKind, AActor* DamageCauser = nullptr, FName HitBone = NAME_None, bool bForceKill = false);

    UFUNCTION(BlueprintCallable, Category="IronOath|Defense") void RequestSetBlocking(bool bNewBlocking);
    UFUNCTION(BlueprintCallable, Category="IronOath|Defense") void SetBlocking(bool bNewBlocking);
    UFUNCTION(Server, Reliable) void ServerSetBlocking(bool bNewBlocking);
    UFUNCTION(BlueprintCallable, Category="IronOath|Defense") void SetParryWindowOpen(bool bOpen);
    UFUNCTION(BlueprintCallable, Category="IronOath|Defense") void OpenParryWindowForSeconds(float DurationSeconds);
    UFUNCTION(BlueprintCallable, Category="IronOath|Vitals") void RestoreHealth(float Amount);
    UFUNCTION(BlueprintCallable, Category="IronOath|Vitals") void RestoreStamina(float Amount);
    // V201 historical survival: server-authoritative stamina spending for climbing/grip effort.
    UFUNCTION(BlueprintCallable, Category="IronOath|Vitals") bool ConsumeStamina(float Amount);
    UFUNCTION(BlueprintCallable, Category="IronOath|Vitals") void SetStaminaRegenSuppressed(bool bSuppressed);
    UPROPERTY(BlueprintReadOnly, Category="IronOath|Vitals") bool bStaminaRegenSuppressed = false;
    UFUNCTION(BlueprintCallable, Category="IronOath|Vitals") void RestorePoise(float Amount);
    UFUNCTION(BlueprintCallable, Category="IronOath|Vitals") void ResetVitals(bool bClearDeath=true);
    UFUNCTION(BlueprintCallable, Category="IronOath|Armor") void SetArmorForZone(EIronOathHitZone Zone, const FIronOathArmorZoneRating& Rating);
    UFUNCTION(BlueprintPure, Category="IronOath|Combat") EIronOathHitZone ResolveHitZoneFromBone(FName BoneName) const;
    UFUNCTION(BlueprintPure, Category="IronOath|Vitals") bool IsAlive() const { return !bDead && Health > 0.f; }

private:
    float RegenDelayRemaining = 0.f;
    float ParryWindowRemaining = 0.f;
    float PoiseBreakRemaining = 0.f;

    UFUNCTION() void OnRep_Health();
    UFUNCTION() void OnRep_Stamina();
    UFUNCTION() void OnRep_Poise();
    UFUNCTION() void OnRep_Dead();
    UFUNCTION() void OnRep_PoiseBroken();

    bool IsAttackInsideArc(const FVector& AttackDirectionWS, float ArcDegrees) const;
    float ResistanceFor(EIronOathDamageKind Kind, const FIronOathArmorZoneRating& Rating) const;
    float ApplyArmor(const FIronOathDamageProfile& Profile, EIronOathHitZone Zone, float InDamage, float& OutPrevented) const;
    void SetHealthInternal(float NewValue);
    void SetStaminaInternal(float NewValue);
    void SetPoiseInternal(float NewValue);
    void TriggerPoiseBreak();
};
