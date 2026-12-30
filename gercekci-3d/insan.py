import bpy, sys, os, math
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\","/")
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
D=R+"/br/extensions/.user/user_default/mpfb/data/"
SUIT=sys.argv[-2]; HAIR=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable("bl_ext.user_default.mpfb")
b=H.create_human(macro_detail_dict={'gender':1.0,'age':.52,'muscle':.62,'weight':.48,'proportions':.75,'height':.55,'cupsize':.5,'firmness':.5,'race':{'asian':.05,'caucasian':.95,'african':0.}})
b.name="Human"
H.set_character_skin(D+"skins/young_caucasian_male/young_caucasian_male.mhmat",b,skin_type="ENHANCED_SSS")
H.add_builtin_rig(b,"game_engine")
def ek(p,t): 
    o=H.add_mhclo_asset(D+p,b,asset_type=t,subdiv_levels=1,material_type="MAKESKIN"); print("EK",p,o.name if o else o); return o
ek("eyes/high-poly/high-poly.mhclo","Eyes"); ek("eyebrows/eyebrow001/eyebrow001.mhclo","Eyebrows"); ek("eyelashes/eyelashes01/eyelashes01.mhclo","Eyelashes"); ek("teeth/teeth_base/teeth_base.mhclo","Teeth")
ek(f"hair/{HAIR}/{HAIR}.mhclo","Hair"); s=ek(f"clothes/{SUIT}/{SUIT}.mhclo","Clothes"); s.name="Suit"; ek("clothes/shoes01/shoes01.mhclo","Clothes").name="Shoes"
rig=[o for o in bpy.data.objects if o.type=="ARMATURE"][0]; rig.name="Rig"
print("BONES",[x.name for x in rig.data.bones]); print("OBJ",[(o.name,o.type,len(o.data.vertices) if o.type=="MESH" else 0,[m.type for m in o.modifiers]) for o in bpy.data.objects]); print("BOY",b.dimensions[:])
# kolları indir (dünya ekseninde)
from mathutils import Matrix
bpy.context.view_layer.update()
def don(ad,ac,ek='Y'):
    p=rig.pose.bones[ad]; m=p.matrix.copy(); h=m.to_translation(); p.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(ac),4,ek)@Matrix.Translation(-h)@m; bpy.context.view_layer.update()
for l,s_ in (("l",1),("r",-1)): don("upperarm_"+l,s_*34); don("lowerarm_"+l,s_*4); don("lowerarm_"+l,-10,'X')
sc=bpy.context.scene; sc.render.engine="CYCLES"; sc.cycles.device="GPU"
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type="OPTIX"; p.get_devices()
for d in p.devices: d.use=d.type=="OPTIX"
sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.view_settings.view_transform="AgX"
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; n=w.node_tree; bg=[x for x in n.nodes if x.type=="BACKGROUND"][0]; bg.inputs[0].default_value=(.25,.5,.8,1); bg.inputs[1].default_value=.9
sun=bpy.data.objects.new("Sun",bpy.data.lights.new("Sun","SUN")); sc.collection.objects.link(sun); sun.data.energy=3; sun.data.angle=.1; sun.rotation_euler=(.8,.1,.6)
c=bpy.data.objects.new("Cam",bpy.data.cameras.new("Cam")); sc.collection.objects.link(c); sc.camera=c; c.data.lens=70
bpy.ops.wm.save_as_mainfile(filepath=R+"/insan.blend")
sc.render.resolution_x=540; sc.render.resolution_y=960
for ad,loc,ln in (("tam",(0,-6.5,1),60),("yuz",(.25,-2,1.68),75)):
    c.location=loc; c.rotation_euler=(math.pi/2,0,math.atan2(loc[0],-loc[1])); c.data.lens=ln; sc.render.filepath=R+f"/onizle/{ad}.png"; bpy.ops.render.render(write_still=True)
