// IronOath V212.4 Cartography UI scaffold - UE 5.8
// Intentionally no generated .uasset claims.
#include "CoreMinimal.h"

namespace IOMapUIV212_4 {
static constexpr float OpenWidthCm = 57.6f;
static constexpr float OpenHeightCm = 32.4f;
static constexpr float FoldedWidthCm = 19.2f;
static constexpr float FoldedHeightCm = 16.2f;
static constexpr float MaxInspectMagnification = 2.25f;

enum class EPhysicalMapState : uint8 { Closed, Equip, Unfold, Hold, Inspect, Annotate, Fold, Unequip };

struct FMapOpenPolicy {
    bool bRequiresMapItem=true;
    bool bPauseWorld=false;
    bool bShowMiniMap=false;
    bool bShowExactPlayerArrow=false;
    bool bShowWorldRouteLine=false;
};

// Runtime should render three logical layers to the physical map material:
// 1) Base chart / persistent ink (shareable physical information)
// 2) Known POIs / personal persistent annotations
// 3) Owner-only memory overlay (TRAVERSED/SURVEYED; not literal ink)
}
