#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IronOathMiningTypes.h"
#include "IronOathMineWorkfaceComponent.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FIronOathOreGranted, EIronOathOreType, OreType, int32, RawChunkCount);

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATHMININGRUNTIME_API UIronOathMineWorkfaceComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UIronOathMineWorkfaceComponent();
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Replicated) EIronOathOreType OreType = EIronOathOreType::Copper;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Replicated) EIronOathWorkfaceState State = EIronOathWorkfaceState::Available;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Replicated) float RemainingWorkUnits = 100.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 RequiredToolTier = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 YieldMin = 1;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 YieldMax = 1;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float RecoveryMinMinutes = 30.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float RecoveryMaxMinutes = 45.f;
    UPROPERTY(BlueprintAssignable) FIronOathOreGranted OnOreGranted;

    UFUNCTION(BlueprintCallable, Category="IronOath|Mining")
    bool ServerApplyMiningHit(int32 ToolTier, float ToolEfficiency, AActor* Miner);

    UFUNCTION(BlueprintCallable, Category="IronOath|Mining")
    void ServerExposeNewFace();

private:
    void Deplete(AActor* Miner);
};
