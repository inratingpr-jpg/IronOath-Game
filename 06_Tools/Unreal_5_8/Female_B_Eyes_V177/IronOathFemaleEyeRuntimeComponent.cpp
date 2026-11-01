#include "IronOathFemaleEyeRuntimeComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
void UIronOathFemaleEyeRuntimeComponent::InitializeEyes(){if(!BodyMesh)BodyMesh=GetOwner()?GetOwner()->FindComponentByClass<USkeletalMeshComponent>():nullptr;if(BodyMesh&&BodyAtlasSlot>=0&&BodyAtlasSlot<BodyMesh->GetNumMaterials())BodyMID=BodyMesh->CreateDynamicMaterialInstance(BodyAtlasSlot);if(BodyMID){BodyMID->SetScalarParameterValue("SemanticEyeMaskReady",1.f);BodyMID->SetScalarParameterValue("SemanticEyeEnable",1.f);}}
void UIronOathFemaleEyeRuntimeComponent::SetIrisColor(FLinearColor V,float S){if(BodyMID){BodyMID->SetVectorParameterValue("Eye_IrisColor",V);BodyMID->SetScalarParameterValue("Eye_TintStrength",FMath::Clamp(S,0.f,1.f));}}
void UIronOathFemaleEyeRuntimeComponent::SetEyeWetness(float V){if(BodyMID)BodyMID->SetScalarParameterValue("Eye_Wetness",FMath::Clamp(V,0.f,1.f));}
void UIronOathFemaleEyeRuntimeComponent::SetEyeRoughness(float V){if(BodyMID)BodyMID->SetScalarParameterValue("Eye_Roughness",FMath::Clamp(V,.02f,1.f));}
void UIronOathFemaleEyeRuntimeComponent::SetCorneaSpecular(float V){if(BodyMID)BodyMID->SetScalarParameterValue("Eye_CorneaSpecular",FMath::Clamp(V,0.f,1.f));}
