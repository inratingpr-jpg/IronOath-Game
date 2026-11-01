import unreal, os

# Run from Unreal Editor Python. Set SOURCE_ROOT to the extracted weapon folder on disk.
SOURCE_ROOT = r"C:\\IronOath\\04_Equipment_Environment\\07_Weapons\\Chinese_Jian_01"
FBX = os.path.join(SOURCE_ROOT, 'Source', 'SM_IO_Chinese_Jian_01.fbx')
DEST = '/Game/IronOath/Equipment/Weapons/Chinese/Jian_01'

ui = unreal.FbxImportUI()
ui.import_mesh = True
ui.import_as_skeletal = False
ui.import_materials = True
ui.import_textures = True
ui.static_mesh_import_data.combine_meshes = False
ui.static_mesh_import_data.generate_lightmap_u_vs = False

task = unreal.AssetImportTask()
task.filename = FBX
task.destination_path = DEST
task.automated = True
task.save = True
task.replace_existing = False
task.options = ui
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

unreal.log('IronOath Jian source import finished. Verify six material slots, scale ~98.6 cm, collision, LODs, and Trace_Base/Trace_Tip sockets.')
