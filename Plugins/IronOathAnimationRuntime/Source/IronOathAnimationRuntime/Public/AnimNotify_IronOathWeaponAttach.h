#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimNotifies/AnimNotify.h"
#include "AnimNotify_IronOathWeaponAttach.generated.h"

UENUM(BlueprintType)
enum class EIronOathWeaponAttachTarget : uint8 { Hand, Storage };

UCLASS(meta=(DisplayName="IronOath Weapon Attach"))
class IRONOATHANIMATIONRUNTIME_API UAnimNotify_IronOathWeaponAttach : public UAnimNotify
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip") EIronOathWeaponAttachTarget Target = EIronOathWeaponAttachTarget::Hand;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|WeaponEquip", meta=(Tooltip="Optional semantic event name. Existing Hand/Storage target behavior remains supported.")) FName EventName = NAME_None;
    virtual void Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference) override;
    virtual FString GetNotifyName_Implementation() const override;
};
