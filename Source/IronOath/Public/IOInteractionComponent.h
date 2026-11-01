#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IOInteractionComponent.generated.h"

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATH_API UIOInteractionComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UIOInteractionComponent();

    UFUNCTION(BlueprintCallable) bool TryInteract();

protected:
    UPROPERTY(EditDefaultsOnly, Category="IronOath|Interaction")
    float InteractionDistance = 300.f;
};
