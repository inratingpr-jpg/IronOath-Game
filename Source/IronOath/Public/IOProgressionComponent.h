#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IOProgressionComponent.generated.h"

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATH_API UIOProgressionComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UIOProgressionComponent();

    UFUNCTION(BlueprintCallable) void AddXP(int32 Amount);
    UFUNCTION(BlueprintPure) int32 GetLevel() const { return Level; }
    UFUNCTION(BlueprintPure) int32 GetXP() const { return XP; }
    UFUNCTION(BlueprintPure) int32 GetXPForNextLevel() const;

    void RestoreState(int32 InLevel, int32 InXP);

    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

private:
    static constexpr int32 MaxLevel = 70;

    UPROPERTY(Replicated, VisibleAnywhere) int32 Level = 1;
    UPROPERTY(Replicated, VisibleAnywhere) int32 XP = 0;
};
