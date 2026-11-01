#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "IOJianWeaponActor.generated.h"

class UStaticMeshComponent;

UCLASS()
class IRONOATH_API AIOJianWeaponActor : public AActor
{
    GENERATED_BODY()

public:
    AIOJianWeaponActor();

    virtual void Tick(float DeltaSeconds) override;

    UFUNCTION(BlueprintCallable, Category="IronOath|Combat") void BeginLightAttack();
    UFUNCTION(BlueprintCallable, Category="IronOath|Combat") void BeginHeavyAttack();
    UFUNCTION(BlueprintCallable, Category="IronOath|Combat") void BeginLungeAttack();
    UFUNCTION(BlueprintCallable, Category="IronOath|Combat") void BeginParry();

    UFUNCTION(BlueprintPure, Category="IronOath|Combat") bool IsParryWindowOpen() const { return bParryWindowOpen; }

    UFUNCTION(BlueprintCallable, Category="IronOath|Combat") void BeginDamageWindow(float InDamage);
    UFUNCTION(BlueprintCallable, Category="IronOath|Combat") void EndDamageWindow();

    UStaticMeshComponent* GetWeaponMesh() const { return WeaponMesh; }

protected:
    virtual void BeginPlay() override;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UStaticMeshComponent> WeaponMesh;

    UPROPERTY(EditDefaultsOnly, Category="IronOath|Combat") float LightDamage = 30.f;
    UPROPERTY(EditDefaultsOnly, Category="IronOath|Combat") float HeavyDamage = 55.f;
    UPROPERTY(EditDefaultsOnly, Category="IronOath|Combat") float LungeDamage = 48.f;
    UPROPERTY(EditDefaultsOnly, Category="IronOath|Combat") float DamageWindowSeconds = 0.14f;
    UPROPERTY(EditDefaultsOnly, Category="IronOath|Combat") float ParryWindowSeconds = 0.28f;

private:
    void TraceDamage();
    FVector GetTraceBase() const;
    FVector GetTraceTip() const;

    bool bDamageWindowOpen = false;
    bool bParryWindowOpen = false;
    float CurrentDamage = 0.f;
    FTimerHandle DamageWindowTimer;
    FTimerHandle ParryTimer;
    TSet<TWeakObjectPtr<AActor>> HitActorsThisWindow;
    FVector PreviousBase = FVector::ZeroVector;
    FVector PreviousTip = FVector::ZeroVector;
};
