import unreal
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
SRC=ROOT/'01_Character/12_MaterialBinding_V173/Current_Source_Textures'
DEST='/Game/IronOath/Characters/FemaleB/Materials/V174'
TEX=DEST+'/Textures'
TARGET_SKELETAL_MESH='/Game/IronOath/Characters/FemaleB/SK_Female_B'

def log(s): unreal.log('[IronOath v174] '+str(s))
def ensure_dir(p):
    if not unreal.EditorAssetLibrary.does_directory_exist(p): unreal.EditorAssetLibrary.make_directory(p)

def import_tex(path,dest,kind):
    task=unreal.AssetImportTask(); task.filename=str(path); task.destination_path=dest
    task.automated=True; task.save=True; task.replace_existing=True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    if not task.imported_object_paths: raise RuntimeError('Texture import failed: '+str(path))
    tex=unreal.load_asset(task.imported_object_paths[0])
    if kind=='base':
        try: tex.set_editor_property('srgb',True)
        except: pass
    elif kind=='normal':
        try: tex.set_editor_property('srgb',False)
        except: pass
        try: tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
        except: pass
    elif kind=='mask':
        try: tex.set_editor_property('srgb',False)
        except: pass
        try: tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS)
        except: pass
    unreal.EditorAssetLibrary.save_loaded_asset(tex)
    return tex

def create_material(name):
    path=DEST+'/'+name; old=unreal.load_asset(path)
    if old: return old
    return unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,DEST,unreal.Material,unreal.MaterialFactoryNew())

def create_instance(name,parent):
    path=DEST+'/'+name; mi=unreal.load_asset(path)
    if not mi: mi=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,DEST,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent',parent); unreal.EditorAssetLibrary.save_loaded_asset(mi); return mi

def expr(mat,cls,x,y,**props):
    e=unreal.MaterialEditingLibrary.create_material_expression(mat,cls,x,y)
    for k,v in props.items():
        try: e.set_editor_property(k,v)
        except Exception as ex: log('property warning %s.%s: %s'%(cls.__name__,k,ex))
    return e

def scalar(mat,name,x,y,default=0.0):
    return expr(mat,unreal.MaterialExpressionScalarParameter,x,y,parameter_name=name,default_value=default)

def color(mat,name,x,y,c):
    return expr(mat,unreal.MaterialExpressionVectorParameter,x,y,parameter_name=name,default_value=unreal.LinearColor(*c))

def multiply(mat,a,aout,b,bout,x,y):
    n=expr(mat,unreal.MaterialExpressionMultiply,x,y)
    unreal.MaterialEditingLibrary.connect_material_expressions(a,aout,n,'A')
    unreal.MaterialEditingLibrary.connect_material_expressions(b,bout,n,'B')
    return n

def overlay(mat,base_node,base_out,amount,name,col,x,y,strength):
    tint=color(mat,name+'_Color',x,y,col)
    p=scalar(mat,name,x,y+130,0.0)
    k=expr(mat,unreal.MaterialExpressionConstant,x+210,y+130,r=strength)
    alpha=multiply(mat,p,'',k,'',x+410,y+110)
    lerp=expr(mat,unreal.MaterialExpressionLinearInterpolate,x+620,y)
    unreal.MaterialEditingLibrary.connect_material_expressions(base_node,base_out,lerp,'A')
    unreal.MaterialEditingLibrary.connect_material_expressions(tint,'',lerp,'B')
    unreal.MaterialEditingLibrary.connect_material_expressions(alpha,'',lerp,'Alpha')
    return lerp

def build_atlas(base,normal,orm):
    m=create_material('M_IO_Female_BodyAtlas_V174')
    unreal.MaterialEditingLibrary.delete_all_material_expressions(m)
    try: m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    except: pass
    bc=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-1800,-550,parameter_name='T_BaseColor',texture=base)
    nm=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-1800,40,parameter_name='T_Normal',texture=normal)
    try: nm.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    except: pass
    ormnode=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-1800,360,parameter_name='T_ORM',texture=orm)
    # Real global surface overlays. These are safe on the current mixed atlas and are visibly connected.
    out=overlay(m,bc,'RGB',None,'Dirt_Dust',(0.30,0.22,0.13,1),-1420,-650,0.28)
    out=overlay(m,out,'',None,'Dirt_Mud',(0.10,0.055,0.025,1),-720,-650,0.62)
    out=overlay(m,out,'',None,'Dirt_Soot',(0.035,0.035,0.035,1),-20,-650,0.55)
    out=overlay(m,out,'',None,'Blood_Dried',(0.075,0.012,0.008,1),680,-650,0.55)
    out=overlay(m,out,'',None,'Blood_Fresh',(0.20,0.008,0.006,1),1380,-650,0.72)
    out=overlay(m,out,'',None,'Blood_Smear',(0.16,0.012,0.008,1),2080,-650,0.36)
    unreal.MaterialEditingLibrary.connect_material_property(out,'',unreal.MaterialProperty.MP_BASE_COLOR)
    unreal.MaterialEditingLibrary.connect_material_property(nm,'RGB',unreal.MaterialProperty.MP_NORMAL)
    unreal.MaterialEditingLibrary.connect_material_property(ormnode,'B',unreal.MaterialProperty.MP_METALLIC)
    unreal.MaterialEditingLibrary.connect_material_property(ormnode,'R',unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    # Roughness: preserve real ORM, then wetness/sweat can only reduce roughness.
    wet=scalar(m,'Skin_Wetness',-1150,390,0.0); sweat=scalar(m,'Skin_Sweat',-1150,540,0.0)
    wetmax=expr(m,unreal.MaterialExpressionMax,-900,460)
    unreal.MaterialEditingLibrary.connect_material_expressions(wet,'',wetmax,'A'); unreal.MaterialEditingLibrary.connect_material_expressions(sweat,'',wetmax,'B')
    wetrough=expr(m,unreal.MaterialExpressionConstant,-880,650,r=0.09)
    rlerp=expr(m,unreal.MaterialExpressionLinearInterpolate,-620,390)
    unreal.MaterialEditingLibrary.connect_material_expressions(ormnode,'G',rlerp,'A')
    unreal.MaterialEditingLibrary.connect_material_expressions(wetrough,'',rlerp,'B')
    unreal.MaterialEditingLibrary.connect_material_expressions(wetmax,'',rlerp,'Alpha')
    unreal.MaterialEditingLibrary.connect_material_property(rlerp,'',unreal.MaterialProperty.MP_ROUGHNESS)
    # Metadata parameters deliberately exist only as unconnected staging signals; never recolor the mixed atlas.
    scalar(m,'SemanticSkinMaskReady',-900,900,0.0)
    unreal.MaterialEditingLibrary.recompile_material(m); unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m

def build_skin_stage():
    m=create_material('M_IO_Female_Skin_V174'); unreal.MaterialEditingLibrary.delete_all_material_expressions(m)
    tint=color(m,'Skin_ToneTint',-650,-200,(1,1,1,1)); unreal.MaterialEditingLibrary.connect_material_property(tint,'',unreal.MaterialProperty.MP_BASE_COLOR)
    rough=scalar(m,'Skin_Roughness',-650,30,.48); unreal.MaterialEditingLibrary.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS)
    scalar(m,'Skin_Subsurface',-650,220,.55)
    unreal.MaterialEditingLibrary.recompile_material(m); unreal.EditorAssetLibrary.save_loaded_asset(m); return m

def build_eyes_stage():
    m=create_material('M_IO_Female_Eyes_V174'); unreal.MaterialEditingLibrary.delete_all_material_expressions(m)
    c=color(m,'Eye_IrisColor',-500,-100,(0.12,0.25,0.18,1)); unreal.MaterialEditingLibrary.connect_material_property(c,'',unreal.MaterialProperty.MP_BASE_COLOR)
    r=scalar(m,'Eye_CorneaRoughness',-500,100,.08); unreal.MaterialEditingLibrary.connect_material_property(r,'',unreal.MaterialProperty.MP_ROUGHNESS)
    scalar(m,'Eye_Wetness',-500,260,.65)
    unreal.MaterialEditingLibrary.recompile_material(m); unreal.EditorAssetLibrary.save_loaded_asset(m); return m

def build_brows_stage():
    m=create_material('M_IO_Female_BrowsLashes_V174'); unreal.MaterialEditingLibrary.delete_all_material_expressions(m)
    c=color(m,'Brow_Color',-500,-120,(0.08,0.05,0.035,1)); unreal.MaterialEditingLibrary.connect_material_property(c,'',unreal.MaterialProperty.MP_BASE_COLOR)
    scalar(m,'Brow_Opacity',-500,80,1.0); scalar(m,'Lash_Opacity',-500,220,1.0)
    unreal.MaterialEditingLibrary.recompile_material(m); unreal.EditorAssetLibrary.save_loaded_asset(m); return m

def build_hair_stage():
    m=create_material('M_IO_Female_Hair_V174'); unreal.MaterialEditingLibrary.delete_all_material_expressions(m)
    c=color(m,'Hair_Color',-500,-180,(0.10,0.06,0.035,1)); unreal.MaterialEditingLibrary.connect_material_property(c,'',unreal.MaterialProperty.MP_BASE_COLOR)
    r=scalar(m,'Hair_Roughness',-500,20,.36); unreal.MaterialEditingLibrary.connect_material_property(r,'',unreal.MaterialProperty.MP_ROUGHNESS)
    scalar(m,'Hair_Wetness',-500,180,0.0); scalar(m,'Hair_Clump',-500,320,0.0)
    unreal.MaterialEditingLibrary.recompile_material(m); unreal.EditorAssetLibrary.save_loaded_asset(m); return m

ensure_dir(DEST); ensure_dir(TEX)
base=import_tex(SRC/'T_Female_Current_BaseColor_4096.jpg',TEX,'base')
normal=import_tex(SRC/'T_Female_Current_Normal_1024.png',TEX,'normal')
orm=import_tex(SRC/'T_Female_Current_ORM_4096.png',TEX,'mask')
atlas=build_atlas(base,normal,orm); atlas_mi=create_instance('MI_IO_Female_BodyAtlas_V174',atlas)
for master,inst,builder in [
    ('Skin','MI_IO_Female_Skin_V174',build_skin_stage),('Eyes','MI_IO_Female_Eyes_V174',build_eyes_stage),
    ('BrowsLashes','MI_IO_Female_BrowsLashes_V174',build_brows_stage),('Hair','MI_IO_Female_Hair_V174',build_hair_stage)]:
    create_instance(inst,builder())
mesh=unreal.load_asset(TARGET_SKELETAL_MESH)
if mesh:
    num=len(mesh.get_editor_property('materials')); log('Target material slot count=%d'%num)
    if num>=1:
        mesh.set_material(0,atlas_mi); unreal.EditorAssetLibrary.save_loaded_asset(mesh)
        log('BOUND slot0 -> MI_IO_Female_BodyAtlas_V174')
    if num==1: log('Semantic appearance remains staged; no global fake tint/SSS is applied.')
else: log('SK_Female_B not found; assets created and binding deferred.')
log('DONE')
