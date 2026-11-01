#include "IronOathFemaleSemanticMaterialComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
void UIronOathFemaleSemanticMaterialComponent::InitializeSemanticMaterial(){if(!BodyMesh)BodyMesh=GetOwner()?GetOwner()->FindComponentByClass<USkeletalMeshComponent>():nullptr;if(BodyMesh&&BodyAtlasSlot>=0&&BodyAtlasSlot<BodyMesh->GetNumMaterials())BodyMID=BodyMesh->CreateDynamicMaterialInstance(BodyAtlasSlot);if(BodyMID){BodyMID->SetScalarParameterValue("SemanticSkinMaskReady",1.f);BodyMID->SetScalarParameterValue("SemanticHairMaskReady",1.f);BodyMID->SetScalarParameterValue("SemanticLipMaskReady",1.f);BodyMID->SetScalarParameterValue("SemanticClothingMaskReady",1.f);BodyMID->SetScalarParameterValue("SemanticEyeMaskReady",bEyeMaskVerified?1.f:0.f);BodyMID->SetScalarParameterValue("SemanticEyeEnable",bEyeMaskVerified?1.f:0.f);}}
void UIronOathFemaleSemanticMaterialComponent::SetSkinTint(FLinearColor V){if(BodyMID)BodyMID->SetVectorParameterValue("Skin_ToneTint",V);}
void UIronOathFemaleSemanticMaterialComponent::SetHairColor(FLinearColor V){if(BodyMID)BodyMID->SetVectorParameterValue("Hair_Color",V);}
void UIronOathFemaleSemanticMaterialComponent::SetLipColor(FLinearColor V,float S){if(BodyMID){BodyMID->SetVectorParameterValue("Lip_Color",V);BodyMID->SetScalarParameterValue("Lip_TintStrength",FMath::Clamp(S,0.f,1.f));}}
void UIronOathFemaleSemanticMaterialComponent::SetEyeColor(FLinearColor V){if(BodyMID&&bEyeMaskVerified)BodyMID->SetVectorParameterValue("Eye_IrisColor",V);}
void UIronOathFemaleSemanticMaterialComponent::SetClothingTint(FLinearColor V){if(BodyMID)BodyMID->SetVectorParameterValue("Clothing_Tint",V);}
void UIronOathFemaleSemanticMaterialComponent::SetSkinRoughness(float V){if(BodyMID)BodyMID->SetScalarParameterValue("Skin_Roughness",FMath::Clamp(V,0.f,1.f));}
void UIronOathFemaleSemanticMaterialComponent::SetHairRoughness(float V){if(BodyMID)BodyMID->SetScalarParameterValue("Hair_Roughness",FMath::Clamp(V,0.f,1.f));}
