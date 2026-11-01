#include "AnimNotify_IronOathCombatImpact.h"
#include "IronOathFemaleBAnimInstance.h"
#include "Components/SkeletalMeshComponent.h"
void UAnimNotify_IronOathCombatImpact::Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference)
{
    Super::Notify(MeshComp, Animation, EventReference);
    if (!MeshComp) return;
    if (UIronOathFemaleBAnimInstance* Inst = Cast<UIronOathFemaleBAnimInstance>(MeshComp->GetAnimInstance())) Inst->NotifyCombatImpact(ImpactStrength);
}
