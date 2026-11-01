#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IronOathFemaleEyeRuntimeComponent.generated.h"
class USkeletalMeshComponent; class UMaterialInstanceDynamic;
UCLASS(ClassGroup=(IronOath),meta=(BlueprintSpawnableComponent))
class UIronOathFemaleEyeRuntimeComponent:public UActorComponent{GENERATED_BODY()
public:
 UPROPERTY(EditAnywhere,BlueprintReadWrite) USkeletalMeshComponent* BodyMesh=nullptr;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) int32 BodyAtlasSlot=0;
 UPROPERTY(BlueprintReadOnly) UMaterialInstanceDynamic* BodyMID=nullptr;
 UFUNCTION(BlueprintCallable) void InitializeEyes();
 UFUNCTION(BlueprintCallable) void SetIrisColor(FLinearColor V,float Strength=.48f);
 UFUNCTION(BlueprintCallable) void SetEyeWetness(float V);
 UFUNCTION(BlueprintCallable) void SetEyeRoughness(float V);
 UFUNCTION(BlueprintCallable) void SetCorneaSpecular(float V);
};
