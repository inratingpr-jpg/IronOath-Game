#include "AnimNotifyState_IronOathHitWindow.h"
#include "IronOathFemaleBAnimInstance.h"
#include "Components/SkeletalMeshComponent.h"
void UAnimNotifyState_IronOathHitWindow::NotifyBegin(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, float TotalDuration, const FAnimNotifyEventReference& EventReference)
{ Super::NotifyBegin(MeshComp, Animation, TotalDuration, EventReference); if (MeshComp) if (auto* I=Cast<UIronOathFemaleBAnimInstance>(MeshComp->GetAnimInstance())) I->SetCombatHitWindow(true); }
void UAnimNotifyState_IronOathHitWindow::NotifyEnd(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference)
{ Super::NotifyEnd(MeshComp, Animation, EventReference); if (MeshComp) if (auto* I=Cast<UIronOathFemaleBAnimInstance>(MeshComp->GetAnimInstance())) I->SetCombatHitWindow(false); }
