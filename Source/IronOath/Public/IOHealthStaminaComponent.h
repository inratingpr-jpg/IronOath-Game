#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IOHealthStaminaComponent.generated.h"

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATH_API UIOHealthStaminaComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UIOHealthStaminaComponent();

    UFUNCTION(BlueprintCallable) void ApplyHealthDamage(float Amount);
    UFUNCTION(BlueprintCallable) bool ConsumeStamina(float Amount);
    UFUNCTION(BlueprintCallable) void RestoreHealth(float Amount);

    UFUNCTION(BlueprintPure) float GetHealth() const { return Health; }
    UFUNCTION(BlueprintPure) float GetStamina() const { return Stamina; }
    UFUNCTION(BlueprintPure) bool IsAlive() const { return Health > 0.f; }

    void RestoreState(float InHealth, float InStamina);

    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

protected:
    UPROPERTY(EditDefaultsOnly, Category="IronOath|Vitals") float MaxHealth = 100.f;
    UPROPERTY(EditDefaultsOnly, Category="IronOath|Vitals") float MaxStamina = 100.f;
    UPROPERTY(EditDefaultsOnly, Category="IronOath|Vitals") float StaminaRegenPerSecond = 12.f;
    UPROPERTY(EditDefaultsOnly, Category="IronOath|Vitals") float StaminaRegenDelay = 1.2f;

    UPROPERTY(Replicated, VisibleAnywhere) float Health = 100.f;
    UPROPERTY(Replicated, VisibleAnywhere) float Stamina = 100.f;

    double LastStaminaUseTime = -1000.0;
};
