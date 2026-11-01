#pragma once
#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "IronOathMapFiltersV212_6_2.generated.h"

USTRUCT(BlueprintType)
struct FIOMapFilterStateV212_6_2 {
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TMap<FName,bool> Enabled;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 ThreatMin = 1;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 ThreatMax = 70;
};

UCLASS(BlueprintType)
class UIronOathMapFiltersV212_6_2 : public UObject {
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintPure) static bool ThreatIntersects(int32 CellMin,int32 CellMax,int32 SelectedMin,int32 SelectedMax);
    UFUNCTION(BlueprintPure) static bool CanRenderKnownMarker(bool bKnowledgeGatePassed,bool bFilterEnabled,bool bZoomGatePassed);
};
