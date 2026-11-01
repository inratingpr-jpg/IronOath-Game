#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IronOathFemaleSemanticMaterialComponent.generated.h"
class USkeletalMeshComponent; class UMaterialInstanceDynamic;
UCLASS(ClassGroup=(IronOath),meta=(BlueprintSpawnableComponent))
class UIronOathFemaleSemanticMaterialComponent:public UActorComponent{GENERATED_BODY()
public:
 UPROPERTY(EditAnywhere,BlueprintReadWrite) USkeletalMeshComponent* BodyMesh=nullptr;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) int32 BodyAtlasSlot=0;
 UPROPERTY(BlueprintReadOnly) UMaterialInstanceDynamic* BodyMID=nullptr;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) bool bEyeMaskVerified=false;
 UFUNCTION(BlueprintCallable) void InitializeSemanticMaterial();
 UFUNCTION(BlueprintCallable) void SetSkinTint(FLinearColor V);
 UFUNCTION(BlueprintCallable) void SetHairColor(FLinearColor V);
 UFUNCTION(BlueprintCallable) void SetLipColor(FLinearColor V,float Strength=.55f);
 UFUNCTION(BlueprintCallable) void SetEyeColor(FLinearColor V);
 UFUNCTION(BlueprintCallable) void SetClothingTint(FLinearColor V);
 UFUNCTION(BlueprintCallable) void SetSkinRoughness(float V);
 UFUNCTION(BlueprintCallable) void SetHairRoughness(float V);
};
