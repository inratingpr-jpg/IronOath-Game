#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "IronOathMapPOIIconRuntimeV212_6_1.generated.h"

UENUM(BlueprintType) enum class EIOMapPOIState : uint8 { Hidden, DiscoveredMemory, ChartedPersonal, SheShared, DirectSharedCopy };
UENUM(BlueprintType) enum class EIOMapPOIKind : uint8 { ResourceMine, NaturalCave, Campfire, HomeHearth, SheHearth, CoordinateSnapshot, ManualPin, MountainPass };

USTRUCT(BlueprintType) struct FIOMapPOIRenderSpec { GENERATED_BODY()
 UPROPERTY(EditAnywhere,BlueprintReadWrite) bool bRender=false;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) FName BaseIcon;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) FName BadgeIcon;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) FLinearColor InkModifier=FLinearColor::White;
};

UCLASS() class UIronOathMapPOIIconRuntimeV212_6_1 : public UBlueprintFunctionLibrary { GENERATED_BODY() public:
 UFUNCTION(BlueprintPure) static FIOMapPOIRenderSpec ResolvePOIRender(EIOMapPOIKind Kind,EIOMapPOIState State,bool bResourceIdentified,FName ResourceType,bool bDangerKnown);
};
