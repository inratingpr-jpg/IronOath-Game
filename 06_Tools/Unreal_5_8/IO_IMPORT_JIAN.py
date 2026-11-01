import unreal
import os

project_dir = unreal.SystemLibrary.get_project_directory()
src = os.path.normpath(os.path.join(project_dir, "SourceAssets", "Weapons", "Chinese_Jian_01",
                                     "SM_IO_Chinese_Jian_01.fbx"))
dest = "/Game/IronOath/Weapons/Jian01"

task = unreal.AssetImportTask()
task.filename = src
task.destination_path = dest
task.automated = False
task.save = True
task.replace_existing = False

ui = unreal.FbxImportUI()
ui.set_editor_property("import_mesh", True)
ui.set_editor_property("import_as_skeletal", False)
ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
ui.set_editor_property("import_materials", False)
ui.set_editor_property("import_textures", False)
ui.static_mesh_import_data.set_editor_property("combine_meshes", True)
ui.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs", True)
task.options = ui

unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
unreal.log("IronOath Jian import task completed. Add sockets Trace_Base/Trace_Tip to the imported mesh if not preserved.")
