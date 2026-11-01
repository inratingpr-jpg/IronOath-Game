#pragma once
#include "CoreMinimal.h"
namespace IronOathGeoV212 {
static constexpr double XMin=-800000.0, XMax=800000.0, YMin=-450000.0, YMax=450000.0; // UE cm
FORCEINLINE FVector2D WorldCmToMapUV(const FVector& P){ return FVector2D((P.X-XMin)/(XMax-XMin),(YMax-P.Y)/(YMax-YMin)); }
FORCEINLINE FVector2D MapUVToWorldCm(const FVector2D& UV){ return FVector2D(XMin+UV.X*(XMax-XMin),YMax-UV.Y*(YMax-YMin)); }
FORCEINLINE FIntPoint WorldCmToSector(const FVector& P){ int32 C=FMath::Clamp(FMath::FloorToInt((P.X-XMin)/50000.0),0,31); int32 R=FMath::Clamp(FMath::FloorToInt((YMax-P.Y)/50000.0),0,17); return FIntPoint(C,R); }
}
