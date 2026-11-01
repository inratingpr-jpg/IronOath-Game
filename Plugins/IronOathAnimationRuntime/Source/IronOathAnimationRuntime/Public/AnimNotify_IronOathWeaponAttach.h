#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimNotifies/AnimNotify.h"
#include "AnimNotify_IronOathWeaponAttach.generated.h"

UENUM(BlueprintType)
enum class EIronOathWeaponAttachTarget : uint8 { Hand, Storage };

UCLASS(meta=(DisplayName="IronOath Weapon Attach / Event"))
class IRONOATHANIMATIONRUNTIME_API UAnimNotify_IronOathWeaponAttach : public UAnimNotify
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") EIronOathWeaponAttachTarget Target = EIronOathWeaponAttachTarget::Hand;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip", meta=(Tooltip="Semantic contract event. Supported attach event names are WeaponAttachHand and WeaponAttachStorage.")) FName EventName = NAME_None;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip", meta=(Tooltip="Disable for grip or alignment events that must not attach the weapon.")) bool bPerformAttachment = true;
    virtual void Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference) override;
    virtual FString GetNotifyName_Implementation() const override;
};
