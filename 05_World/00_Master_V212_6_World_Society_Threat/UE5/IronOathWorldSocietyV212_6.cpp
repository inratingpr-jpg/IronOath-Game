#include "IronOathWorldSocietyV212_6.h"
FIOMapGridRefV212_6 IronOathV212_6::WorldXYToGrid(float Xcm,float Ycm){
 const float Xm=Xcm/100.f, Ym=Ycm/100.f;
 int32 Col=FMath::Clamp(FMath::FloorToInt((Xm+8000.f)/125.f),0,127);
 int32 Row=FMath::Clamp(FMath::FloorToInt((4500.f-Ym)/125.f),0,71);
 FIOMapGridRefV212_6 R; R.SectorX=Col/4+1; R.SectorY=Row/4+1; R.CellX=Col%4+1; R.CellY=Row%4+1; return R;
}
FString IronOathV212_6::FormatGridRef(const FIOMapGridRefV212_6& R){
 return FString::Printf(TEXT("S%02d-%02d/C%d-%d"),R.SectorX,R.SectorY,R.CellX,R.CellY);
}
