#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "IOInventoryComponent.h"
#include "IOGameSave.generated.h"

UCLASS()
class IRONOATH_API UIOGameSave : public USaveGame
{
    GENERATED_BODY()

public:
    UPROPERTY() FVector PlayerLocation = FVector::ZeroVector;
    UPROPERTY() FRotator PlayerRotation = FRotator::ZeroRotator;
    UPROPERTY() float Health = 100.f;
    UPROPERTY() float Stamina = 100.f;
    UPROPERTY() int32 Level = 1;
    UPROPERTY() int32 XP = 0;
    UPROPERTY() TArray<FIOItemStack> InventorySlots;
};
