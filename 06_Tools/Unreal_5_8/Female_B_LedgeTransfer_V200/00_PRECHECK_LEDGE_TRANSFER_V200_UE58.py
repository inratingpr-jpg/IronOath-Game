import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
def main():
 m=unreal.load_asset(MESH)
 if not m: raise RuntimeError('Female B missing: '+MESH)
 sk=m.get_editor_property('skeleton')
 if not sk: raise RuntimeError('Skeleton missing')
 unreal.log('[IronOath V200 PRECHECK] Female B loaded. Requires V199 ledge assets + UIronOathLedgeComponent V200.')
 unreal.log('[IronOath V200 PRECHECK] No skeleton changes. Input: TryCornerTurn / TryLedgeTransfer.')
main()
