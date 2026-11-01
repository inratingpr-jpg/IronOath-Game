#include "IOInventoryComponent.h"
#include "Net/UnrealNetwork.h"

UIOInventoryComponent::UIOInventoryComponent()
{
    SetIsReplicatedByDefault(true);
    PrimaryComponentTick.bCanEverTick = false;
}

void UIOInventoryComponent::BeginPlay()
{
    Super::BeginPlay();
    if (GetOwner() && GetOwner()->HasAuthority() && Slots.Num() != CanonSlotCount)
    {
        Slots.SetNum(CanonSlotCount);
    }
}

bool UIOInventoryComponent::TryAddItem(FName ItemId, int32 Quantity)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || ItemId.IsNone() || Quantity <= 0)
    {
        return false;
    }

    for (FIOItemStack& Slot : Slots)
    {
        if (Slot.ItemId == ItemId && Slot.Quantity > 0)
        {
            Slot.Quantity += Quantity;
            return true;
        }
    }

    for (FIOItemStack& Slot : Slots)
    {
        if (Slot.IsEmpty())
        {
            Slot.ItemId = ItemId;
            Slot.Quantity = Quantity;
            return true;
        }
    }
    return false;
}

bool UIOInventoryComponent::RemoveItem(FName ItemId, int32 Quantity)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || ItemId.IsNone() || Quantity <= 0)
    {
        return false;
    }

    int32 Available = 0;
    for (const FIOItemStack& Slot : Slots)
    {
        if (Slot.ItemId == ItemId) Available += Slot.Quantity;
    }
    if (Available < Quantity) return false;

    int32 Remaining = Quantity;
    for (FIOItemStack& Slot : Slots)
    {
        if (Slot.ItemId != ItemId || Remaining <= 0) continue;
        const int32 Taken = FMath::Min(Slot.Quantity, Remaining);
        Slot.Quantity -= Taken;
        Remaining -= Taken;
        if (Slot.Quantity <= 0) Slot = FIOItemStack{};
    }
    return true;
}

void UIOInventoryComponent::RestoreSlots(const TArray<FIOItemStack>& InSlots)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    Slots = InSlots;
    Slots.SetNum(CanonSlotCount);
}

void UIOInventoryComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UIOInventoryComponent, Slots);
}
