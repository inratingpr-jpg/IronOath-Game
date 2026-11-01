#include "IronOathFemaleBrowLashRuntimeComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
void UIronOathFemaleBrowLashRuntimeComponent::InitializeBrowLashes(){if(!BodyMesh)return;BodyMID=BodyMesh->CreateAndSetMaterialInstanceDynamic(BodyAtlasSlot);}
void UIronOathFemaleBrowLashRuntimeComponent::SetBrowAppearance(FLinearColor C,float O,float R){if(!BodyMID)InitializeBrowLashes();if(!BodyMID)return;BodyMID->SetVectorParameterValue(TEXT("Brow_Color"),C);BodyMID->SetScalarParameterValue(TEXT("Brow_Opacity"),FMath::Clamp(O,0.f,1.f));BodyMID->SetScalarParameterValue(TEXT("Brow_Roughness"),FMath::Clamp(R,.05f,.95f));}
void UIronOathFemaleBrowLashRuntimeComponent::SetLashAppearance(FLinearColor C,float O,float R){if(!BodyMID)InitializeBrowLashes();if(!BodyMID)return;BodyMID->SetVectorParameterValue(TEXT("Lash_Color"),C);BodyMID->SetScalarParameterValue(TEXT("Lash_Opacity"),FMath::Clamp(O,0.f,1.f));BodyMID->SetScalarParameterValue(TEXT("Lash_Roughness"),FMath::Clamp(R,.05f,.95f));}
