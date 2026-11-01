#pragma once
#include "CoreMinimal.h"
#include "IronOathCartographyTypesV212_3.generated.h"

UENUM(BlueprintType)
enum class EIOMapKnowledge : uint8 { Unknown=0, Traversed=1, Surveyed=2, Charted=3, Shared=4 };

USTRUCT(BlueprintType)
struct FIOMapMarkerV212_3 {
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadWrite) FGuid MarkerId;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) FName MarkerType;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector2D WorldXY = FVector2D::ZeroVector;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Note;
};

USTRUCT(BlueprintType)
struct FIOCartographyStateV212_3 {
    GENERATED_BODY()
    UPROPERTY() TArray<uint8> TraversedBits;
    UPROPERTY() TArray<uint8> SurveyedBits;
    UPROPERTY() TArray<uint8> ChartedBits;
    UPROPERTY() TArray<uint8> SharedBits;
    UPROPERTY() TSet<FName> KnownPOIs;
    UPROPERTY() TArray<FIOMapMarkerV212_3> PersonalMarkers;
};

namespace IOMapV212_3 {
    constexpr double MinX=-8000.0, MaxX=8000.0, MinY=-4500.0, MaxY=4500.0;
    constexpr double CellMeters=125.0;
    constexpr int32 Cols=128, Rows=72, CellCount=9216;
    FORCEINLINE FVector2D WorldToUV(const FVector2D& P) { return {(P.X-MinX)/(MaxX-MinX),(MaxY-P.Y)/(MaxY-MinY)}; }
    FORCEINLINE FVector2D UVToWorld(const FVector2D& UV) { return {MinX+UV.X*(MaxX-MinX),MaxY-UV.Y*(MaxY-MinY)}; }
    FORCEINLINE FIntPoint CellOf(const FVector2D& P) {
        const int32 C=FMath::Clamp(FMath::FloorToInt((P.X-MinX)/CellMeters),0,Cols-1);
        const int32 R=FMath::Clamp(FMath::FloorToInt((MaxY-P.Y)/CellMeters),0,Rows-1);
        return {C,R};
    }
}
