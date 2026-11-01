// Integration scaffold for UE5.8; not a compiled .uasset or project module.
// Server-side responsibilities: reveal cell on movement, validate POI discovery radius,
// validate map-sharing, and persist markers/knowledge. Client renders vector geography clipped
// by knowledge state. Do NOT expose actor world position as a map arrow by default.
#include "IronOathCartographyTypesV212_3.h"

static int32 IOCellIndex(const FVector2D& WorldXY)
{
    const FIntPoint C=IOMapV212_3::CellOf(WorldXY);
    return C.Y * IOMapV212_3::Cols + C.X;
}
