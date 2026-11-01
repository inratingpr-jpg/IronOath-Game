import unreal
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SRC=ROOT/'01_Character/12_MaterialBinding_V173/Current_Source_Textures'
SEM=ROOT/'01_Character/14_SemanticMasks_V175'
EYES=ROOT/'01_Character/15_Eyes_V177'
BROWLASH=ROOT/'01_Character/16_Brows_Lashes_V178'
DEST='/Game/IronOath/Characters/FemaleB/Materials/V178';TEX=DEST+'/Textures'
TARGET='/Game/IronOath/Characters/FemaleB/SK_Female_B'
def log(x):unreal.log('[IronOath v178] '+str(x))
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
ma=imp(SEM/'T_Female_SemanticA_SkinHairLipsEyes_4096.png','mask');mb=imp(SEM/'T_Female_SemanticB_ClothFaceHeadCoverage_4096.png','mask')
iris=imp(EYES/'T_Female_Eye_IrisMask_V177_4096.png','mask');surf=imp(EYES/'T_Female_Eye_SurfaceMask_V177_4096.png','mask')
browmask=imp(BROWLASH/'T_Female_BrowMask_V178_4096.png','mask')
lashmask=imp(BROWLASH/'T_Female_LashMask_V178_4096.png','mask')
m=asset('M_IO_Female_BodyAtlas_V178',unreal.Material,unreal.MaterialFactoryNew());unreal.MaterialEditingLibrary.delete_all_material_expressions(m)
bc=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2400,-600,parameter_name='T_BaseColor',texture=base)
nm=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2400,350,parameter_name='T_Normal',texture=normal)
try:nm.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
except:pass
ormn=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2400,620,parameter_name='T_ORM',texture=orm)
sa=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2400,-140,parameter_name='T_SemanticA',texture=ma)
sb=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2400,80,parameter_name='T_SemanticB',texture=mb)
ei=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2400,-900,parameter_name='T_EyeIrisMask',texture=iris)
es=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2400,-1080,parameter_name='T_EyeSurfaceMask',texture=surf)
brm=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2400,-1260,parameter_name='T_BrowMask',texture=browmask)
lam=expr(m,unreal.MaterialExpressionTextureSampleParameter2D,-2400,-1440,parameter_name='T_LashMask',texture=lashmask)
# Existing semantic appearance.
skin=vec(m,'Skin_ToneTint',-2050,-650,(1,1,1,1));skmul=mul(m,bc,'RGB',skin,'',-1800,-600);out=lerp(m,bc,'RGB',skmul,'',sa,'R',-1550,-560)
hair=vec(m,'Hair_Color',-2050,-820,(1,1,1,1));hmul=mul(m,out,'',hair,'',-1300,-680);out=lerp(m,out,'',hmul,'',sa,'G',-1050,-590)
lip=vec(m,'Lip_Color',-1400,-930,(0.55,.12,.14,1));ls=scalar(m,'Lip_TintStrength',-1180,-930,.55);la=mul(m,sa,'B',ls,'',-940,-880);out=lerp(m,out,'',lip,'',la,'',-700,-600)
cloth=vec(m,'Clothing_Tint',-900,-980,(1,1,1,1));cm=mul(m,out,'',cloth,'',-600,-720);out=lerp(m,out,'',cm,'',sb,'R',-350,-610)
# V177: dedicated iris tint. Direct color is blended gently so original iris texture/luminance remains visible.
eye=vec(m,'Eye_IrisColor',-300,-1040,(0.18,.38,.28,1));estr=scalar(m,'Eye_TintStrength',-80,-1040,.48);ealpha=mul(m,ei,'R',estr,'',150,-970);out=lerp(m,out,'',eye,'',ealpha,'',420,-610)
# V178 dedicated brow/lash tint on conservative semantic masks. Opacity is visual strength on the unified atlas.
browc=vec(m,'Brow_Color',620,-1040,(.12,.07,.04,1));browo=scalar(m,'Brow_Opacity',830,-1040,.90);ba=mul(m,brm,'R',browo,'',1040,-1000);out=lerp(m,out,'',browc,'',ba,'',1260,-610)
lashc=vec(m,'Lash_Color',1440,-1040,(.025,.018,.015,1));lasho=scalar(m,'Lash_Opacity',1650,-1040,.94);la2=mul(m,lam,'R',lasho,'',1860,-1000);out=lerp(m,out,'',lashc,'',la2,'',2080,-610)
# Dirt/blood remain after appearance customization.
def overlay(baseNode,name,colorv,strength,x):
    c=vec(m,name+'_Color',x,-410,colorv);a=scalar(m,name,x,-250,0.0);k=expr(m,unreal.MaterialExpressionConstant,x+180,-250,r=strength);aa=mul(m,a,'',k,'',x+360,-250);return lerp(m,baseNode,'',c,'',aa,'',x+600,-410)
for n,c,k,x in [('Dirt_Dust',(0.30,.22,.13,1),.28,900),('Dirt_Mud',(.10,.055,.025,1),.62,1600),('Dirt_Soot',(.035,.035,.035,1),.55,2300),('Blood_Dried',(.075,.012,.008,1),.55,3000),('Blood_Fresh',(.20,.008,.006,1),.72,3700),('Blood_Smear',(.16,.012,.008,1),.36,4400)]:out=overlay(out,n,c,k,x)
unreal.MaterialEditingLibrary.connect_material_property(out,'',unreal.MaterialProperty.MP_BASE_COLOR)
unreal.MaterialEditingLibrary.connect_material_property(nm,'RGB',unreal.MaterialProperty.MP_NORMAL)
unreal.MaterialEditingLibrary.connect_material_property(ormn,'B',unreal.MaterialProperty.MP_METALLIC);unreal.MaterialEditingLibrary.connect_material_property(ormn,'R',unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
# Roughness: body semantic regions, then dedicated eye surface, then global wetness.
skr=scalar(m,'Skin_Roughness',-1300,400,.48);rr=lerp(m,ormn,'G',skr,'',sa,'R',-1050,430)
hr=scalar(m,'Hair_Roughness',-1300,580,.36);rr=lerp(m,rr,'',hr,'',sa,'G',-800,480)
br=scalar(m,'Brow_Roughness',-720,620,.42);rr=lerp(m,rr,'',br,'',brm,'R',-560,500)
lr=scalar(m,'Lash_Roughness',-520,700,.30);rr=lerp(m,rr,'',lr,'',lam,'R',-390,540)
er=scalar(m,'Eye_Roughness',-520,430,.12);rr=lerp(m,rr,'',er,'',es,'R',-280,470)
ew=scalar(m,'Eye_Wetness',-520,620,.72);wetR=expr(m,unreal.MaterialExpressionConstant,-250,680,r=.045);ewa=mul(m,es,'R',ew,'',-30,620);rr=lerp(m,rr,'',wetR,'',ewa,'',220,500)
wet=scalar(m,'Skin_Wetness',520,500,0.0);sweat=scalar(m,'Skin_Sweat',520,650,0.0);mx=expr(m,unreal.MaterialExpressionMax,760,580);unreal.MaterialEditingLibrary.connect_material_expressions(wet,'',mx,'A');unreal.MaterialEditingLibrary.connect_material_expressions(sweat,'',mx,'B');wr=expr(m,unreal.MaterialExpressionConstant,960,670,r=.09);rr=lerp(m,rr,'',wr,'',mx,'',1180,520)
unreal.MaterialEditingLibrary.connect_material_property(rr,'',unreal.MaterialProperty.MP_ROUGHNESS)
# Specular approximation for current unified atlas. No fake separate transparent cornea is claimed.
baseSpec=expr(m,unreal.MaterialExpressionConstant,-250,840,r=.5);eyeSpec=scalar(m,'Eye_CorneaSpecular',-20,840,.82);spec=lerp(m,baseSpec,'',eyeSpec,'',es,'R',240,840);unreal.MaterialEditingLibrary.connect_material_property(spec,'',unreal.MaterialProperty.MP_SPECULAR)
for n,d,x in [('SemanticSkinMaskReady',1.,900),('SemanticHairMaskReady',1.,1080),('SemanticLipMaskReady',1.,1260),('SemanticClothingMaskReady',1.,1440),('SemanticEyeMaskReady',1.,1620),('SemanticEyeEnable',1.,1800),('SemanticBrowMaskReady',1.,1980),('SemanticLashMaskReady',1.,2160)]:scalar(m,n,x,880,d)
unreal.MaterialEditingLibrary.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m)
mi=asset('MI_IO_Female_BodyAtlas_V178',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew());mi.set_editor_property('parent',m);unreal.EditorAssetLibrary.save_loaded_asset(mi)
mesh=unreal.load_asset(TARGET)
if mesh and len(mesh.get_editor_property('materials'))>=1:mesh.set_material(0,mi);unreal.EditorAssetLibrary.save_loaded_asset(mesh);log('BOUND v178 eye+brow+lash semantic atlas to slot0')
else:log('SK_Female_B not found: assets created; binding deferred')
log('DONE')
