#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimNotifies/AnimNotify.h"
#include "AnimNotify_IronOathCombatImpact.generated.h"

UCLASS(meta=(DisplayName="IronOath Combat Impact"))
class IRONOATHANIMATIONRUNTIME_API UAnimNotify_IronOathCombatImpact : public UAnimNotify
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="IronOath|Combat") float ImpactStrength = 1.f;
    virtual void Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference) override;
    virtual FString GetNotifyName_Implementation() const override { return TEXT("IronOath Combat Impact"); }
};
