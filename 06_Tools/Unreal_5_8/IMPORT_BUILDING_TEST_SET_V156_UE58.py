import os
import unreal

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
BUILDING = os.path.join(ROOT, '05_World', '04_Building_System')
DEST = '/Game/IronOath/Building/Test'
THUMB_DEST = '/Game/IronOath/UI/Building/Thumbnails'

ASSETS = [
    ('Foundation3x3', os.path.join(BUILDING, '02_Foundation_3x3_PhysicsTest', '02_PhysicsProxy', 'SM_IO_Foundation_PhysicsTest_3x3.obj'), 'BOX'),
    ('Wall3m', os.path.join(BUILDING, '03_Wall_3m_PhysicsTest', '02_PhysicsProxy', 'SM_IO_Wall_PhysicsTest_3m.obj'), 'BOX'),
    ('Ceiling3x3', os.path.join(BUILDING, '04_Ceiling_3x3_PhysicsTest', '02_PhysicsProxy', 'SM_IO_Ceiling_PhysicsTest_3x3.obj'), 'BOX'),
    ('Roof3x3', os.path.join(BUILDING, '05_Roof_3x3_PhysicsTest', '02_PhysicsProxy', 'SM_IO_Roof_PhysicsTest_3x3.obj'), 'CONVEX'),
]

def import_file(src, dest):
    task = unreal.AssetImportTask()
    task.set_editor_property('filename', src)
    task.set_editor_property('destination_path', dest)
    task.set_editor_property('automated', True)
    task.set_editor_property('save', True)
    task.set_editor_property('replace_existing', True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    paths = list(task.get_editor_property('imported_object_paths'))
    if not paths:
        raise RuntimeError('Import failed: ' + src)
    return unreal.EditorAssetLibrary.load_asset(paths[0])

sm_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for label, src, collision in ASSETS:
    mesh = import_file(src, DEST + '/' + label)
    if not isinstance(mesh, unreal.StaticMesh):
        raise RuntimeError(label + ' is not StaticMesh')
    try:
        sm_sub.remove_collisions(mesh)
    except Exception:
        pass
    shape = unreal.ScriptingCollisionShapeType.BOX if collision == 'BOX' else unreal.ScriptingCollisionShapeType.NDOP10_X
    sm_sub.add_simple_collisions(mesh, shape)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    unreal.log('v156 building proxy ready: ' + label)

thumb_dir = os.path.join(BUILDING, '00_Core', 'Thumbnails')
for name in os.listdir(thumb_dir):
    if name.lower().endswith('.png'):
        import_file(os.path.join(thumb_dir, name), THUMB_DEST)

unreal.log('IronOath v156: 4 building test proxies + menu thumbnails imported.')
