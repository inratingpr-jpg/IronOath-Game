#pragma once
#include "CoreMinimal.h"

struct FIOMapGridRefV212_6 { int32 SectorX=1, SectorY=1, CellX=1, CellY=1; };

namespace IronOathV212_6 {
static constexpr int32 MaxCommunityPlayers=10;
static constexpr int32 MaxResidentNPCs=20;
static constexpr int32 MaxFieldNPCs=6;
static constexpr int32 MaxFollowerPerPlayer=1;
static constexpr float SectorSizeCm=50000.f;
static constexpr float CellSizeCm=12500.f;
FIOMapGridRefV212_6 WorldXYToGrid(float Xcm,float Ycm);
FString FormatGridRef(const FIOMapGridRefV212_6& Ref);
}
