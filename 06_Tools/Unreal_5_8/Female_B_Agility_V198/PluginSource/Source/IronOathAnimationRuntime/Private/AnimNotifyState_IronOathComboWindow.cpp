#include "AnimNotifyState_IronOathComboWindow.h"
#include "IronOathFemaleBAnimInstance.h"
#include "Components/SkeletalMeshComponent.h"
void UAnimNotifyState_IronOathComboWindow::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration, const FAnimNotifyEventReference& EventReference)
{ Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference); if (MeshComp) if (auto* I=Cast<UIronOathFemaleBAnimInstance>(MeshComp->GetAnimInstance())) I->SetCombatComboWindow(true); }
void UAnimNotifyState_IronOathComboWindow::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference)
{ Super::NotifyEnd(MeshComp, Animation, EventReference); if (MeshComp) if (auto* I=Cast<UIronOathFemaleBAnimInstance>(MeshComp->GetAnimInstance())) I->SetCombatComboWindow(false); }
