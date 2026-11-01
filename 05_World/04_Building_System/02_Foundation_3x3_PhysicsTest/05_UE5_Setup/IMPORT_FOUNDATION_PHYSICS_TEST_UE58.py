import os
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', '02_PhysicsProxy', 'SM_IO_Foundation_PhysicsTest_3x3.obj'))
DEST = '/Game/IronOath/Building/Test/Foundation3x3'

SOCKETS = {
    'Snap.NW': (-150.0, 150.0, 20.0),
    'Snap.N': (0.0, 150.0, 20.0),
    'Snap.NE': (150.0, 150.0, 20.0),
    'Snap.E': (150.0, 0.0, 20.0),
    'Snap.SE': (150.0, -150.0, 20.0),
    'Snap.S': (0.0, -150.0, 20.0),
    'Snap.SW': (-150.0, -150.0, 20.0),
    'Snap.W': (-150.0, 0.0, 20.0),
    'Snap.CenterTop': (0.0, 0.0, 20.0),
}

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
task = unreal.AssetImportTask()
task.set_editor_property('filename', OBJ)
task.set_editor_property('destination_path', DEST)
task.set_editor_property('automated', True)
task.set_editor_property('save', True)
task.set_editor_property('replace_existing', True)
asset_tools.import_asset_tasks([task])

paths = list(task.get_editor_property('imported_object_paths'))
if not paths:
    raise RuntimeError('Foundation import failed: no imported object path returned')
mesh = unreal.EditorAssetLibrary.load_asset(paths[0])
if not isinstance(mesh, unreal.StaticMesh):
    raise RuntimeError('Imported asset is not a StaticMesh: ' + str(paths[0]))

subsystem = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
try:
    subsystem.remove_collisions(mesh)
except Exception:
    try:
        unreal.EditorStaticMeshLibrary.remove_collisions(mesh)
    except Exception:
        pass

idx = subsystem.add_simple_collisions(mesh, unreal.ScriptingCollisionShapeType.BOX)
unreal.log('Foundation box collision index: {}'.format(idx))

# Remove same-named sockets if script is re-run.
try:
    existing = list(mesh.get_sockets_by_tag('IronOath.FoundationTest'))
    for s in existing:
        mesh.remove_socket(s)
except Exception:
    pass

for name, xyz in SOCKETS.items():
    s = unreal.StaticMeshSocket(outer=mesh)
    s.set_editor_property('socket_name', unreal.Name(name))
    s.set_editor_property('relative_location', unreal.Vector(*xyz))
    s.set_editor_property('tag', 'IronOath.FoundationTest')
    mesh.add_socket(s)

unreal.EditorAssetLibrary.save_loaded_asset(mesh)
unreal.log('IronOath foundation physics-test asset ready: {}'.format(paths[0]))
