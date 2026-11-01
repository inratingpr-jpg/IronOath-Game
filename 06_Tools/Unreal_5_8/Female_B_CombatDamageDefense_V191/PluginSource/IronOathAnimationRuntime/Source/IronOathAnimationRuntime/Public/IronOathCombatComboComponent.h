#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IronOathFemaleBAnimInstance.h"
#include "IronOathCombatComboComponent.generated.h"

class USkeletalMeshComponent;
class UAnimMontage;
class UIronOathWeaponTraceComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FIronOathCombatActionSignature, EIronOathCombatAction, Action, int32, ComboIndex);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_FourParams(FIronOathCombatHitConfirmedSignature, EIronOathCombatAction, Action, AActor*, HitActor, const FHitResult&, HitResult, float, RecommendedHitStopSeconds);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathCombatComboComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathCombatComboComponent();
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|CombatCombo") EIronOathHandGripMode CombatWeaponMode = EIronOathHandGripMode::Knife;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|CombatCombo") bool bAutoLoadV189Montages = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|CombatCombo") bool bAutoBindWeaponTrace = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|CombatCombo") float InputBufferSeconds = 0.70f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|CombatCombo") float MinAttackRequestInterval = 0.08f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|CombatCombo") float LightHitStopSeconds = 0.035f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|CombatCombo") float HeavyHitStopSeconds = 0.065f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|CombatCombo") TMap<EIronOathCombatAction, TObjectPtr<UAnimMontage>> ActionMontages;

    UPROPERTY(BlueprintReadOnly, Category="IronOath|CombatCombo") EIronOathCombatAction PendingAction = EIronOathCombatAction::None;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|CombatCombo") EIronOathCombatAction LastStartedAction = EIronOathCombatAction::None;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|CombatCombo") int32 LocalComboIndex = 0;
    UPROPERTY(BlueprintReadOnly, Category="IronOath|CombatCombo") bool bPendingAttack = false;

    UPROPERTY(BlueprintAssignable, Category="IronOath|CombatCombo") FIronOathCombatActionSignature OnActionStarted;
    UPROPERTY(BlueprintAssignable, Category="IronOath|CombatCombo") FIronOathCombatActionSignature OnActionEnded;
    UPROPERTY(BlueprintAssignable, Category="IronOath|CombatCombo") FIronOathCombatActionSignature OnComboQueued;
    UPROPERTY(BlueprintAssignable, Category="IronOath|CombatCombo") FIronOathCombatHitConfirmedSignature OnCombatHitConfirmed;

    UFUNCTION(BlueprintCallable, Category="IronOath|CombatCombo") void SetCombatWeaponMode(EIronOathHandGripMode NewMode);
    UFUNCTION(BlueprintCallable, Category="IronOath|CombatCombo") bool RequestLightAttack();
    UFUNCTION(BlueprintCallable, Category="IronOath|CombatCombo") bool RequestHeavyAttack();
    UFUNCTION(BlueprintCallable, Category="IronOath|CombatCombo") bool RequestToolAction(EIronOathCombatAction ToolAction);
    UFUNCTION(BlueprintCallable, Category="IronOath|CombatCombo") bool PlayCombatAction(EIronOathCombatAction Action, int32 ComboIndex=0, float Strength=1.f);
    UFUNCTION(BlueprintCallable, Category="IronOath|CombatCombo") void CancelCombat(bool bInterrupted=true);
    UFUNCTION(BlueprintCallable, Category="IronOath|CombatCombo") void SetCharacterMesh(USkeletalMeshComponent* NewMesh);
    UFUNCTION(BlueprintCallable, Category="IronOath|CombatCombo") void AutoLoadKnownV189Montages();
    UFUNCTION(BlueprintPure, Category="IronOath|CombatCombo") float GetRecommendedHitStopSeconds(EIronOathCombatAction Action) const;

    UFUNCTION() void HandleWeaponTraceHit(AActor* HitActor, const FHitResult& HitResult);

private:
    UPROPERTY(Transient) TObjectPtr<USkeletalMeshComponent> CharacterMesh = nullptr;
    UPROPERTY(Transient) TObjectPtr<UIronOathWeaponTraceComponent> BoundTraceComponent = nullptr;
    TWeakObjectPtr<UAnimMontage> ActiveMontage;
    float PendingTimeRemaining = 0.f;
    float RequestCooldownRemaining = 0.f;
    float PendingStrength = 1.f;

    UIronOathFemaleBAnimInstance* GetIronOathAnimInstance() const;
    UAnimMontage* GetMontageForAction(EIronOathCombatAction Action) const;
    EIronOathCombatAction FirstLightForMode() const;
    EIronOathCombatAction HeavyForMode() const;
    EIronOathCombatAction NextLightAction(EIronOathCombatAction Current) const;
    bool QueueOrStart(EIronOathCombatAction Desired, float Strength);
    void TryConsumePending();
    void BindTraceIfAvailable();
};
