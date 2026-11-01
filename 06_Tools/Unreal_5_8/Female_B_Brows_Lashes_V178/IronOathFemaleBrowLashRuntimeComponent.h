#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IronOathFemaleBrowLashRuntimeComponent.generated.h"
class USkeletalMeshComponent; class UMaterialInstanceDynamic;
UCLASS(ClassGroup=(IronOath),meta=(BlueprintSpawnableComponent))
class UIronOathFemaleBrowLashRuntimeComponent:public UActorComponent{GENERATED_BODY()
public:
 UPROPERTY(EditAnywhere,BlueprintReadWrite) USkeletalMeshComponent* BodyMesh=nullptr;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) int32 BodyAtlasSlot=0;
 UPROPERTY(BlueprintReadOnly) UMaterialInstanceDynamic* BodyMID=nullptr;
 UFUNCTION(BlueprintCallable) void InitializeBrowLashes();
 UFUNCTION(BlueprintCallable) void SetBrowAppearance(FLinearColor Color,float Opacity,float Roughness=.42f);
 UFUNCTION(BlueprintCallable) void SetLashAppearance(FLinearColor Color,float Opacity,float Roughness=.30f);
};
