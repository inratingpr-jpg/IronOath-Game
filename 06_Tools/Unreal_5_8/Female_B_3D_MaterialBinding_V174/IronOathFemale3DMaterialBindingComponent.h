#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "IronOathFemale3DMaterialBindingComponent.generated.h"
class USkeletalMeshComponent; class UMeshComponent; class UMaterialInstanceDynamic;
UCLASS(ClassGroup=(IronOath),meta=(BlueprintSpawnableComponent))
class UIronOathFemale3DMaterialBindingComponent:public UActorComponent{GENERATED_BODY()
public:
 UPROPERTY(EditAnywhere,BlueprintReadWrite) USkeletalMeshComponent* BodyMesh=nullptr;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) UMeshComponent* EyeMesh=nullptr;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) UMeshComponent* BrowsLashesMesh=nullptr;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) UMeshComponent* HairMesh=nullptr;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) int32 BodyAtlasSlot=0;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) bool bSemanticSkinReady=false;
 UPROPERTY(BlueprintReadOnly) UMaterialInstanceDynamic* BodyMID=nullptr;
 UPROPERTY(BlueprintReadOnly) TArray<UMaterialInstanceDynamic*> EyeMIDs,BrowsLashesMIDs,HairMIDs;
 UPROPERTY(BlueprintReadOnly) FLinearColor PendingSkinTint=FLinearColor::White;
 UFUNCTION(BlueprintCallable) void InitializeBinding();
 UFUNCTION(BlueprintCallable) void SetSkinTint(FLinearColor V);
 UFUNCTION(BlueprintCallable) void SetBodyScalar(FName Name,float V);
 UFUNCTION(BlueprintCallable) void SetEyeColor(FLinearColor V);
 UFUNCTION(BlueprintCallable) void SetHairColor(FLinearColor V);
 UFUNCTION(BlueprintCallable) void ApplySurfaceState(float Wetness,float Sweat,float DirtDust,float DirtMud,float DirtSoot,float BloodFresh,float BloodDried,float BloodSmear);
};
