#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "IOInteractable.generated.h"

UINTERFACE(Blueprintable)
class IRONOATH_API UIOInteractable : public UInterface
{
    GENERATED_BODY()
};

class IRONOATH_API IIOInteractable
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category="IronOath|Interaction")
    void Interact(AActor* Interactor);
};
