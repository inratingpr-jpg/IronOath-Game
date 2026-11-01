import unreal
MESH='/Game/IronOath/Characters/Female/SKM_IronOath_Female_B'
def main():
    mesh=unreal.load_asset(MESH)
    if not mesh: raise RuntimeError('Female B skeletal mesh missing: '+MESH)
    sk=mesh.get_editor_property('skeleton')
    if not sk: raise RuntimeError('Female B skeleton missing')
    unreal.log('[IronOath V198 PRECHECK] Female B mesh/skeleton OK')
    unreal.log('[IronOath V198 PRECHECK] Required runtime component: UIronOathAgilityComponent')
    unreal.log('[IronOath V198 PRECHECK] SprintVault extends EIronOathTraversalType and uses TraversalEnd warp target.')
main()
