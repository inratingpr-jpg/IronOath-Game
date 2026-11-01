#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "IOInteractable.h"
#include "IOMineFaceActor.generated.h"

class UStaticMeshComponent;
class AIOMineSiteActor;

UENUM(BlueprintType)
enum class EIOOreType : uint8
{
    Copper,
    Tin,
    Iron,
    Silver,
    Gold
};

UCLASS()
class IRONOATH_API AIOMineFaceActor : public AActor, public IIOInteractable
{
    GENERATED_BODY()

public:
    AIOMineFaceActor();

    virtual void Interact_Implementation(AActor* Interactor) override;

    UFUNCTION(BlueprintCallable, Category="IronOath|Mining")
    bool HarvestOneUnit(AActor* Harvester);

    void ActivateFace();
    void ExhaustFace();

    UFUNCTION(BlueprintPure) bool IsActiveFace() const { return bActiveFace; }
    UFUNCTION(BlueprintPure) EIOOreType GetOreType() const { return OreType; }

    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

protected:
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Mesh;

    UPROPERTY(EditAnywhere, Category="IronOath|Mining") EIOOreType OreType = EIOOreType::Copper;
    UPROPERTY(EditAnywhere, Category="IronOath|Mining") int32 InitialYieldUnits = 5;

    UPROPERTY(Replicated, VisibleAnywhere, Category="IronOath|Mining") int32 RemainingYieldUnits = 0;
    UPROPERTY(Replicated, VisibleAnywhere, Category="IronOath|Mining") bool bActiveFace = false;

    UPROPERTY() TObjectPtr<AIOMineSiteActor> MineSite;

    friend class AIOMineSiteActor;
};
