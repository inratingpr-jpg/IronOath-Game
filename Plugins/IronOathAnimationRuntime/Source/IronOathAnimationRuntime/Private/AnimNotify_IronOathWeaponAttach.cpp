#include "AnimNotify_IronOathWeaponAttach.h"
#include "IronOathWeaponEquipComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Actor.h"

void UAnimNotify_IronOathWeaponAttach::Notify(USkeletalMeshComponent* MeshComp,UAnimSequenceBase* Animation,const FAnimNotifyEventReference& EventReference)
{
    Super::Notify(MeshComp,Animation,EventReference);
    if(!MeshComp) return;
    AActor* Owner=MeshComp->GetOwner(); if(!Owner) return;
    UIronOathWeaponEquipComponent* Equip=Owner->FindComponentByClass<UIronOathWeaponEquipComponent>();
    if(!Equip) return;
    if(!EventName.IsNone()) Equip->DispatchWeaponNotify(EventName);
    if(EventName==TEXT("WeaponAttachHand")) Equip->AttachWeaponToHand();
    else if(EventName==TEXT("WeaponAttachStorage")) Equip->AttachWeaponToStorage();
    else if(bPerformAttachment)
    {
        if(Target==EIronOathWeaponAttachTarget::Hand) Equip->AttachWeaponToHand();
        else Equip->AttachWeaponToStorage();
    }
}

FString UAnimNotify_IronOathWeaponAttach::GetNotifyName_Implementation() const
{
    if(!EventName.IsNone()) return EventName.ToString();
    return Target==EIronOathWeaponAttachTarget::Hand?TEXT("IronOath Attach Weapon: Hand"):TEXT("IronOath Attach Weapon: Storage");
}
