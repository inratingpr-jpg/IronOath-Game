import unreal
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SRC=ROOT/'01_Character/12_MaterialBinding_V173/Current_Source_Textures'
MASKS=ROOT/'01_Character/14_SemanticMasks_V175'
DEST='/Game/IronOath/Characters/FemaleB/Materials/V175';TEX=DEST+'/Textures'
TARGET='/Game/IronOath/Characters/FemaleB/SK_Female_B'
def log(x): unreal.log('[IronOath v175] '+str(x))
def mkdir(p):
    if not unreal.EditorAssetLibrary.does_directory_exist(p):unreal.EditorAssetLibrary.make_directory(p)
def imp(path,kind):
    t=unreal.AssetImportTask();t.filename=str(path);t.destination_path=TEX;t.automated=True;t.save=True;t.replace_existing=True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    if not t.imported_object_paths:raise RuntimeError('Import failed '+str(path))
    o=unreal.load_asset(t.imported_object_paths[0])
    try:o.set_editor_property('srgb',kind=='base')
    except:pass
    if kind=='normal':
        try:o.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
        except:pass
    if kind=='mask':
        try:o.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS)
        except:pass
    unreal.EditorAssetLibrary.save_loaded_asset(o);return o
def expr(m,c,x,y,**kw):
    e=unreal.MaterialEditingLibrary.create_material_expression(m,c,x,y)
    for k,v in kw.items():
        try:e.set_editor_property(k,v)
        except Exception as ex:log('prop '+k+' '+str(ex))
    return e
def scalar(m,n,x,y,d=0.):return expr(m,unreal.MaterialExpressionScalarParameter,x,y,parameter_name=n,default_value=d)
def vec(m,n,x,y,c):return expr(m,unreal.MaterialExpressionVectorParameter,x,y,parameter_name=n,default_value=unreal.LinearColor(*c))
def mul(m,a,ao,b,bo,x,y):
    n=expr(m,unreal.MaterialExpressionMultiply,x,y);unreal.MaterialEditingLibrary.connect_material_expressions(a,ao,n,'A');unreal.MaterialEditingLibrary.connect_material_expressions(b,bo,n,'B');return n
def lerp(m,a,ao,b,bo,alpha,alphao,x,y):
    n=expr(m,unreal.MaterialExpressionLinearInterpolate,x,y);unreal.MaterialEditingLibrary.connect_material_expressions(a,ao,n,'A');unreal.MaterialEditingLibrary.connect_material_expressions(b,bo,n,'B');unreal.MaterialEditingLibrary.connect_material_expressions(alpha,alphao,n,'Alpha');return n
def asset(name,cls,factory):
    p=DEST+'/'+name;o=unreal.load_asset(p)
    return o or unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,DEST,cls,factory)
mkdir(DEST);mkdir(TEX)
base=imp(SRC/'T_Female_Current_BaseColor_4096.jpg','base');normal=imp(SRC/'T_Female_Current_Normal_1024.png','normal');orm=imp(SRC/'T_Female_Current_ORM_4096.png','mask')
ma=imp(MASKS/'T_Female_SemanticA_SkinHairLipsEyes_4096.png','mask');mb=imp(MASKS/'T_Female_SemanticB_ClothFaceHeadCoverage_4096.png','mask')
m=asset('M_IO_Female_BodyAtlas_V175',unreal.Material,unreal.MaterialFactoryNew());unreal.MaterialEditingLibrary.delete_all_material_expressions(m)
bc=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2200,-600,parameter_name='T_BaseColor',texture=base)
nm=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2200,300,parameter_name='T_Normal',texture=normal)
try:nm.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
except:pass
ormn=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2200,570,parameter_name='T_ORM',texture=orm)
sa=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2200,-120,parameter_name='T_SemanticA',texture=ma)
sb=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2200,90,parameter_name='T_SemanticB',texture=mb)
# Skin tint is multiplicative and masked by SemanticA.R.
skin=vec(m,'Skin_ToneTint',-1850,-780,(1,1,1,1));skmul=mul(m,bc,'RGB',skin,'',-1600,-650);out=lerp(m,bc,'RGB',skmul,'',sa,'R',-1320,-600)
# Hair multiplicative tint via SemanticA.G.
hair=vec(m,'Hair_Color',-1850,-960,(1,1,1,1));hmul=mul(m,out,'',hair,'',-1050,-690);out=lerp(m,out,'',hmul,'',sa,'G',-780,-610)
# Lips direct tint with adjustable strength and SemanticA.B.
lip=vec(m,'Lip_Color',-1050,-980,(0.55,0.12,0.14,1));ls=scalar(m,'Lip_TintStrength',-830,-980,.55);la=mul(m,sa,'B',ls,'',-580,-900);out=lerp(m,out,'',lip,'',la,'',-330,-620)
# Clothing tint via SemanticB.R.
cloth=vec(m,'Clothing_Tint',-380,-980,(1,1,1,1));cm=mul(m,out,'',cloth,'',-80,-730);out=lerp(m,out,'',cm,'',sb,'R',180,-610)
# Eye mask exists but intentionally gated OFF by default until visual confirmation.
eye=vec(m,'Eye_IrisColor',50,-980,(0.12,0.25,0.18,1));ee=scalar(m,'SemanticEyeEnable',300,-980,0.0);ea=mul(m,sa,'A',ee,'',520,-900);out=lerp(m,out,'',eye,'',ea,'',770,-610)
# Dirt/blood global state remains after appearance customization.
def overlay(baseNode,name,colorv,strength,x):
    c=vec(m,name+'_Color',x,-400,colorv);a=scalar(m,name,x,-250,0.0);k=expr(m,unreal.MaterialExpressionConstant,x+180,-250,r=strength);aa=mul(m,a,'',k,'',x+360,-250);return lerp(m,baseNode,'',c,'',aa,'',x+600,-400)
for n,c,k,x in [('Dirt_Dust',(0.30,.22,.13,1),.28,1100),('Dirt_Mud',(.10,.055,.025,1),.62,1800),('Dirt_Soot',(.035,.035,.035,1),.55,2500),('Blood_Dried',(.075,.012,.008,1),.55,3200),('Blood_Fresh',(.20,.008,.006,1),.72,3900),('Blood_Smear',(.16,.012,.008,1),.36,4600)]:out=overlay(out,n,c,k,x)
unreal.MaterialEditingLibrary.connect_material_property(out,'',unreal.MaterialProperty.MP_BASE_COLOR)
unreal.MaterialEditingLibrary.connect_material_property(nm,'RGB',unreal.MaterialProperty.MP_NORMAL)
unreal.MaterialEditingLibrary.connect_material_property(ormn,'B',unreal.MaterialProperty.MP_METALLIC);unreal.MaterialEditingLibrary.connect_material_property(ormn,'R',unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
# Per-region roughness: real ORM -> skin roughness via R mask -> hair roughness via G mask -> wetness.
skr=scalar(m,'Skin_Roughness',-1200,450,.48);rr=lerp(m,ormn,'G',skr,'',sa,'R',-900,460)
hr=scalar(m,'Hair_Roughness',-1200,640,.36);rr=lerp(m,rr,'',hr,'',sa,'G',-600,500)
wet=scalar(m,'Skin_Wetness',-350,550,0.0);sweat=scalar(m,'Skin_Sweat',-350,700,0.0);mx=expr(m,unreal.MaterialExpressionMax,-100,620);unreal.MaterialEditingLibrary.connect_material_expressions(wet,'',mx,'A');unreal.MaterialEditingLibrary.connect_material_expressions(sweat,'',mx,'B')
wr=expr(m,unreal.MaterialExpressionConstant,100,730,r=.09);rr=lerp(m,rr,'',wr,'',mx,'',330,520);unreal.MaterialEditingLibrary.connect_material_property(rr,'',unreal.MaterialProperty.MP_ROUGHNESS)
for n,d,x in [('SemanticSkinMaskReady',1.,900),('SemanticHairMaskReady',1.,1080),('SemanticLipMaskReady',1.,1260),('SemanticClothingMaskReady',1.,1440),('SemanticEyeMaskReady',0.,1620)]:scalar(m,n,x,700,d)
unreal.MaterialEditingLibrary.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m)
mi=asset('MI_IO_Female_BodyAtlas_V175',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew());mi.set_editor_property('parent',m);unreal.EditorAssetLibrary.save_loaded_asset(mi)
mesh=unreal.load_asset(TARGET)
if mesh and len(mesh.get_editor_property('materials'))>=1:mesh.set_material(0,mi);unreal.EditorAssetLibrary.save_loaded_asset(mesh);log('BOUND v175 semantic atlas to slot0')
else:log('SK_Female_B not found: assets created, binding deferred')
log('DONE')
