import unreal
import os

project_dir = unreal.SystemLibrary.get_project_directory()
src = os.path.normpath(os.path.join(project_dir, "SourceAssets", "Character", "Female_B",
                                     "IronOath_Female_B_v212_1P_FULL_CHARACTER_PRODUCTION_READY.fbx"))
dest = "/Game/IronOath/Characters/FemaleB"

task = unreal.AssetImportTask()
task.filename = src
task.destination_path = dest
task.automated = False
task.save = True
task.replace_existing = False

ui = unreal.FbxImportUI()
ui.set_editor_property("import_mesh", True)
ui.set_editor_property("import_as_skeletal", True)
ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
ui.set_editor_property("import_materials", False)
ui.set_editor_property("import_textures", False)
ui.skeletal_mesh_import_data.set_editor_property("import_morph_targets", True)
ui.skeletal_mesh_import_data.set_editor_property("convert_scene", True)
ui.skeletal_mesh_import_data.set_editor_property("use_t0_as_ref_pose", False)
task.options = ui

unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
unreal.log("IronOath Female B import task completed. Verify skeleton, morphs, materials and 61-bone hierarchy in Editor.")
