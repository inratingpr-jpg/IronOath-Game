#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/EngineTypes.h"
#include "IronOathCombatDamageTypes.h"
#include "IronOathFemaleBAnimInstance.h"
#include "IronOathCombatDamageComponent.generated.h"

class UIronOathCombatComboComponent;
class UIronOathHealthDefenseComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_FourParams(FIronOathDamageResolvedSignature, EIronOathCombatAction, Action, AActor*, TargetActor, const FHitResult&, HitResult, const FIronOathResolvedHit&, Result);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHANIMATIONRUNTIME_API UIronOathCombatDamageComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathCombatDamageComponent();
    virtual void BeginPlay() override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Damage") bool bAuthorityOnly = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Damage") bool bAutoBindComboComponent = true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Damage") TMap<EIronOathCombatAction, FIronOathDamageProfile> DamageProfiles;
    UPROPERTY(BlueprintAssignable, Category="IronOath|Damage") FIronOathDamageResolvedSignature OnDamageResolved;

    UFUNCTION(BlueprintCallable, Category="IronOath|Damage") void LoadDefaultV191DamageProfiles();
    UFUNCTION(BlueprintCallable, Category="IronOath|Damage") bool ResolveCombatHit(EIronOathCombatAction Action, AActor* TargetActor, const FHitResult& HitResult);
    UFUNCTION(BlueprintPure, Category="IronOath|Damage") bool GetDamageProfile(EIronOathCombatAction Action, FIronOathDamageProfile& OutProfile) const;
    UFUNCTION() void HandleCombatHitConfirmed(EIronOathCombatAction Action, AActor* HitActor, const FHitResult& HitResult, float RecommendedHitStopSeconds);

private:
    UPROPERTY(Transient) TObjectPtr<UIronOathCombatComboComponent> BoundCombo = nullptr;
    void BindComboIfAvailable();
    static FIronOathDamageProfile MakeProfile(EIronOathDamageKind Kind, float Damage, float Poise, float Guard, float Penetration, float Reaction=1.f);
};
