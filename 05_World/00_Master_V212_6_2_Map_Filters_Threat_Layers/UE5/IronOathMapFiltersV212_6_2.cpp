#include "IronOathMapFiltersV212_6_2.h"
bool UIronOathMapFiltersV212_6_2::ThreatIntersects(int32 CellMin,int32 CellMax,int32 SelectedMin,int32 SelectedMax){return CellMax>=SelectedMin && CellMin<=SelectedMax;}
bool UIronOathMapFiltersV212_6_2::CanRenderKnownMarker(bool bKnowledgeGatePassed,bool bFilterEnabled,bool bZoomGatePassed){return bKnowledgeGatePassed && bFilterEnabled && bZoomGatePassed;}
