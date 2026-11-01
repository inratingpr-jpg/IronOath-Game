#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IOInventoryComponent.generated.h"

USTRUCT(BlueprintType)
struct FIOItemStack
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite) FName ItemId = NAME_None;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Quantity = 0;

    bool IsEmpty() const { return ItemId.IsNone() || Quantity <= 0; }
};

UCLASS(ClassGroup=(IronOath), meta=(BlueprintSpawnableComponent))
class IRONOATH_API UIOInventoryComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UIOInventoryComponent();

    static constexpr int32 CanonSlotCount = 40;

    UFUNCTION(BlueprintCallable, Category="IronOath|Inventory")
    bool TryAddItem(FName ItemId, int32 Quantity);

    UFUNCTION(BlueprintCallable, Category="IronOath|Inventory")
    bool RemoveItem(FName ItemId, int32 Quantity);

    const TArray<FIOItemStack>& GetSlots() const { return Slots; }

    UFUNCTION(BlueprintPure, Category="IronOath|Inventory")
    TArray<FIOItemStack> GetSlotsCopy() const { return Slots; }

    void RestoreSlots(const TArray<FIOItemStack>& InSlots);

    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

protected:
    virtual void BeginPlay() override;

    UPROPERTY(Replicated, VisibleAnywhere, Category="IronOath|Inventory")
    TArray<FIOItemStack> Slots;
};
