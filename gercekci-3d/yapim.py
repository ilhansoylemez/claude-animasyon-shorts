# yapım görseli: gri model, tel kafes, damar, giyinik
import bpy, os, math
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\","/"); sc=bpy.context.scene; D=bpy.data
sc.render.resolution_x=540; sc.render.resolution_y=1200; sc.cycles.samples=48; c=D.objects["Cam"]; c.data.lens=78
p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",d.type=="OPTIX") for d in p.devices]; sc.cycles.device="GPU"
K=[o for o in D.objects if o.type=="MESH"]; DM=("Atardamar","Toplardamar"); H=D.objects["Human"]; bg=next(x for x in sc.world.node_tree.nodes if x.type=="BACKGROUND"); bg.inputs[0].default_value=(.05,.07,.1,1); bg.inputs[1].default_value=1
def cek(ad,ac=0):
    r=6.2; c.location=(math.sin(ac)*r,-math.cos(ac)*r,.92); c.rotation_euler=(math.pi/2,0,ac); sc.render.filepath=R+f"/onizle/y_{ad}.png"; bpy.ops.render.render(write_still=True)
for o in K: o.hide_render=False
for a in DM: D.objects[a].hide_render=True
cek("4giyinik",.35)
for o in K: o.hide_render=o.name not in DM
cek("3damar",.35)
g=D.materials.new("Gri"); g.use_nodes=True; q=next(x for x in g.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value=(.42,.43,.46,1); q.inputs["Roughness"].default_value=.6
for o in K: o.hide_render=o is not H
H.data.materials.clear(); H.data.materials.append(g)
for f in H.data.polygons: f.material_index=0
for i,m in enumerate([m for m in H.modifiers if m.type=="MASK"]): m.show_render=i==0
cek("1gri",.35)
w=H.modifiers.new("Tel","WIREFRAME"); w.thickness=.0016; q.inputs["Emission Color"].default_value=(.3,.75,1,1); q.inputs["Emission Strength"].default_value=.8
cek("2tel",.35)
