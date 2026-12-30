# Kullanım: blender -b karakter.blend --python sahne.py -- SAHNE kareler(0,30 | hepsi) genislik ornek [adim kalan]
# Her sahne t'nin (saniye) fonksiyonu: aynı kare her zaman aynı.
import bpy, os, sys, math, random, numpy as np
from mathutils import Vector, Quaternion
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/"); DK = R + "/indir/doku/"
a = sys.argv[sys.argv.index("--") + 1:]; AD, KARE, W, ORN = a[0], a[1], int(a[2]), int(a[3]); ADIM, KALAN = (int(a[4]), int(a[5])) if len(a) > 5 else (1, 0)
FPS = 30; ZAMAN = dict(stad=(0, 4.84), saha=(4.84, 8.86), beden=(8.86, 15.5), giysi=(8.86, 10.0), sehir=(15.5, 20.7), dunya=(20.7, 30.0), son=(30.0, 32.4), sonic=(30.0, 32.4))
sc = bpy.context.scene; D = bpy.data
kis = lambda x, a=0, b=1: min(b, max(a, x))
def ara(t, a, b): x = kis((t - a) / (b - a)); return x * x * x * (x * (x * 6 - 15) + 10)
kar = lambda a, b, x: a + (b - a) * x
def v3(a, b, x): return Vector(a).lerp(Vector(b), x)
KISI = [o for o in D.objects if o.type == "MESH" and o.name not in ("Atardamar", "Toplardamar")]; DAMAR = [D.objects["Atardamar"], D.objects["Toplardamar"]]; rig = D.objects["Rig"]; H = D.objects["Human"]; cam = D.objects["Cam"]; sun = D.objects["Sun"]
wt = sc.world.node_tree; wt.nodes.clear(); WO = wt.nodes.new("ShaderNodeOutputWorld")
def dugum(m):
    m.use_nodes = True; n = m.node_tree; return n, next((x for x in n.nodes if x.type == "BSDF_PRINCIPLED"), None)
def mal(ad, renk=(.8, .8, .8), r=.5, yay=0):
    m = D.materials.new(ad); n, p = dugum(m); p.inputs["Base Color"].default_value = (*renk, 1); p.inputs["Roughness"].default_value = r
    if yay: p.inputs["Emission Color"].default_value = (*renk, 1); p.inputs["Emission Strength"].default_value = yay
    return m
def resim(y, veri=False):
    i = D.images.load(y, check_existing=True)
    if veri: i.colorspace_settings.name = "Non-Color"
    return i
def dokulu(ad, yol, olcek, nor=None, r=.8, carp=(1, 1, 1), kutu=0):
    m = D.materials.new(ad); n, p = dugum(m); N = n.nodes; L = n.links; c = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (olcek,) * 3; L.new(c.outputs["UV" if not kutu else "Object"], mp.inputs[0])
    t = N.new("ShaderNodeTexImage"); t.image = resim(yol); L.new(mp.outputs[0], t.inputs[0]); x = N.new("ShaderNodeVectorMath"); x.operation = "MULTIPLY"; x.inputs[1].default_value = carp; L.new(t.outputs[0], x.inputs[0]); L.new(x.outputs[0], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = r
    if nor: q = N.new("ShaderNodeTexImage"); q.image = resim(nor, True); L.new(mp.outputs[0], q.inputs[0]); u = N.new("ShaderNodeNormalMap"); L.new(q.outputs[0], u.inputs[1]); L.new(u.outputs[0], p.inputs["Normal"])
    return m
def ag(ad, v, f, m=None, uv=None):
    me = D.meshes.new(ad); me.from_pydata(v, [], f)
    if uv: l = me.uv_layers.new(); [setattr(l.data[i], "uv", u) for i, u in enumerate(uv)]
    o = D.objects.new(ad, me); sc.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
def duz(ad, x0, y0, x1, y1, z, m): return ag(ad, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)])
kan = mal("Kan", (.62, .012, .015), .22); dugum(kan)[1].inputs["Coat Weight"].default_value = .6
def hat(ad, nok, r, m=kan):     # büyüyen tüp: ayarla(o, 0..1)
    c = D.curves.new(ad, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 5; c.use_fill_caps = True; c.resolution_u = 1; s = c.splines.new("POLY"); s.points.add(len(nok) - 1)
    for i, p in enumerate(nok): s.points[i].co = (*p, 1)
    c.bevel_factor_mapping_start = c.bevel_factor_mapping_end = "SPLINE"; c.materials.append(m); o = D.objects.new(ad, c); sc.collection.objects.link(o); return o
def ay(o, x, b=0): o.data.bevel_factor_end = kis(x, .0005, 1); o.data.bevel_factor_start = b; o.hide_render = x <= 0
def kamera(p, b, lens=40, odak=None, f=2.8, yat=0):
    p, b = Vector(p), Vector(b); cam.location = p; q = (b - p).to_track_quat("-Z", "Y"); cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = q @ Quaternion((0, 0, 1), yat); cam.data.lens = lens
    cam.data.dof.use_dof = odak is not None
    if odak: cam.data.dof.focus_distance = odak; cam.data.dof.aperture_fstop = f
def goster(kisi=False, damar=False):
    for o in KISI: o.hide_render = not kisi
    for o in DAMAR: o.hide_render = not damar
def hdri(y, guc, don=0, renk=None):
    N = wt.nodes; e = N.new("ShaderNodeTexEnvironment"); e.image = resim(y); m = N.new("ShaderNodeMapping"); c = N.new("ShaderNodeTexCoord"); b = N.new("ShaderNodeBackground"); m.inputs["Rotation"].default_value = (0, 0, don); b.inputs[1].default_value = guc
    wt.links.new(c.outputs["Generated"], m.inputs[0]); wt.links.new(m.outputs[0], e.inputs[0]); wt.links.new(e.outputs[0], b.inputs[0]); wt.links.new(b.outputs[0], WO.inputs[0]); return b
def gradyan(ic, dis, isik):     # stüdyo fonu: kamera degradeyi görür, sahne düz ışık alır
    N = wt.nodes; L = wt.links; c = N.new("ShaderNodeTexCoord"); s = N.new("ShaderNodeVectorMath"); s.operation = "DISTANCE"; s.inputs[1].default_value = (.5, .52, 0); L.new(c.outputs["Window"], s.inputs[0])
    r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (*ic, 1); r.color_ramp.elements[1].color = (*dis, 1); r.color_ramp.elements[1].position = .75; L.new(s.outputs["Value"], r.inputs[0]); b1 = N.new("ShaderNodeBackground"); L.new(r.outputs[0], b1.inputs[0]); b2 = N.new("ShaderNodeBackground"); b2.inputs[0].default_value = (.75, .87, 1, 1); b2.inputs[1].default_value = isik
    p = N.new("ShaderNodeLightPath"); x = N.new("ShaderNodeMixShader"); L.new(p.outputs["Is Camera Ray"], x.inputs[0]); L.new(b2.outputs[0], x.inputs[1]); L.new(b1.outputs[0], x.inputs[2]); L.new(x.outputs[0], WO.inputs[0])
def gunes(guc, yon, renk=(1, .95, .88), aci=.02): sun.data.energy = guc; sun.data.color = renk; sun.data.angle = aci; sun.rotation_mode = "QUATERNION"; sun.rotation_quaternion = (-Vector(yon)).to_track_quat("-Z", "Y")
TEMEL = {b.name: b.matrix_basis.copy() for b in rig.pose.bones}
from mathutils import Matrix
def nefes(t, bas=0):
    for n, m in TEMEL.items(): rig.pose.bones[n].matrix_basis = m
    d = lambda n, e, ac: setattr(rig.pose.bones[n], "matrix_basis", TEMEL[n] @ Matrix.Rotation(math.radians(ac), 4, e))
    n = math.sin(t * 1.9); d("spine_03", "X", n * .7); d("spine_01", "Z", math.sin(t * .8) * .6); d("neck_01", "Y", bas * .4 + math.sin(t * .9) * 1.5); d("head", "Y", bas * .6 + math.sin(t * .7 + 1) * 1.8)
    for l, s in (("l", 1), ("r", -1)): d("upperarm_" + l, "X", n * .8 + s * .6 * math.sin(t * 1.1)); d("lowerarm_" + l, "X", math.sin(t * 1.3 + s) * 1.2)

def hayalet():
    m = D.materials.new("Cam"); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); N = n.nodes; L = n.links; o = N.new("ShaderNodeOutputMaterial"); f = N.new("ShaderNodeLayerWeight"); f.inputs[0].default_value = .5; p = N.new("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 3.2; k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; k.inputs[1].default_value = .85; k.inputs[2].default_value = .035
    L.new(f.outputs["Facing"], p.inputs[0]); L.new(p.outputs[0], k.inputs[0]); g = N.new("ShaderNodeNewGeometry"); u = N.new("ShaderNodeMath"); u.operation = "MULTIPLY"; q = N.new("ShaderNodeMath"); q.operation = "SUBTRACT"; q.inputs[0].default_value = 1; L.new(g.outputs["Backfacing"], q.inputs[1]); L.new(k.outputs[0], u.inputs[0]); L.new(q.outputs[0], u.inputs[1])
    t = N.new("ShaderNodeBsdfTransparent"); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (.78, .92, 1, 1); e.inputs[1].default_value = 1.15; x = N.new("ShaderNodeMixShader"); L.new(u.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0])
    H.data.materials.clear(); H.data.materials.append(m)
    for p in H.data.polygons: p.material_index = 0
    for i, md in enumerate([q for q in H.modifiers if q.type == "MASK"]):
        if i: md.show_render = md.show_viewport = False
    for o in KISI: o.hide_render = o is not H
    H.visible_shadow = False
for o in DAMAR: p = dugum(o.data.materials[0])[1]; p.inputs["Roughness"].default_value = .5; p.inputs["Specular IOR Level"].default_value = .25

def stad():
    don = math.radians(105); hdri(DK + "stadyum.hdr", 1.0, don); goster(True, True); gunes(2.2, (-.5, -.55, .8), aci=.03)
    m = D.materials.new("Cim"); n, p = dugum(m); N = n.nodes; L = n.links; g = N.new("ShaderNodeNewGeometry"); s = N.new("ShaderNodeVectorMath"); s.operation = "SUBTRACT"; s.inputs[1].default_value = (0, -4.2, 1.65); L.new(g.outputs["Position"], s.inputs[0]); mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, don); L.new(s.outputs[0], mp.inputs[0]); e = N.new("ShaderNodeTexEnvironment"); e.image = resim(DK + "stadyum.hdr"); L.new(mp.outputs[0], e.inputs[0])
    # yakındaki çimene gerçek ayrıntı
    c = N.new("ShaderNodeMapping"); c.inputs["Scale"].default_value = (.7,) * 3; L.new(g.outputs["Position"], c.inputs[0]); t = N.new("ShaderNodeTexImage"); t.image = resim(DK + "leafy_grass_Diffuse.jpg"); L.new(c.outputs[0], t.inputs[0]); b = N.new("ShaderNodeRGBToBW"); L.new(t.outputs[0], b.inputs[0]); k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; k.inputs[1].default_value = 3.6; k.inputs[2].default_value = .45; L.new(b.outputs[0], k.inputs[0]); x = N.new("ShaderNodeVectorMath"); x.operation = "SCALE"; L.new(e.outputs[0], x.inputs[0]); L.new(k.outputs[0], x.inputs["Scale"]); L.new(x.outputs[0], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .9; p.inputs["Specular IOR Level"].default_value = .15
    duz("Zemin", -45, -30, 45, 60, 0, m)
    for o in DAMAR: k = o.modifiers.new("Kay", "DISPLACE"); k.direction = "X"; k.mid_level = 0; k.space = "GLOBAL"; k = o.modifiers.new("Kalin", "DISPLACE"); k.direction = "NORMAL"; k.mid_level = 0; k.strength = .0022
    cz = hat("Cizgi", [(1.5 + i * .045 + .3 * math.sin(i * .06) * (i / 80), -.9 + i * .5, .03) for i in range(130)], .028)
    def f(t):
        nefes(t, 14 * ara(t, 1.1, 1.8)); x = ara(t, 1.1, 2.1)
        for o in DAMAR: o.hide_render = x <= 0
        kay = Vector((.95 * x, 0, 0))
        for o in DAMAR: o.modifiers["Kay"].strength = kay.x
        ay(cz, ara(t, 2.2, 4.7) * 1.0 if t > 2.2 else 0); z = ara(t, 2.5, 4.8); y = ara(t, 0, 2)
        kamera(v3(v3((.12, -3.6, 1.45), (.45, -4.6, 1.3), y), (1.5, -4.2, 2.5), z), v3(v3((0, 0, 1.25), (.45, 0, .98), y), (.75, 3.5, .75), z), kar(kar(46, 38, y), 32, z), 4.4, 3.2)
    return f
def saha():
    hdri(DK + "gok.hdr", .7); gunes(3.4, (-.5, -.35, .75), aci=.01); goster()
    duz("Saha", -85, -60, 85, 60, 0, dokulu("Saha", DK + "saha.jpg", 1, r=.95)); duz("Dis", -900, -900, 900, 900, -.05, dokulu("Dis", DK + "aerial_grass_rock_Diffuse.jpg", 45, r=1, carp=(.75, 1.0, .5)))
    tr = mal("Beton", (.55, .54, .53), .8); renk = [mal(f"K{i}", c, .5) for i, c in enumerate(((.75, .12, .08), (.85, .62, .08), (.08, .22, .6), (.8, .8, .78)))]; rs = random.Random(4)
    for s in (-1, 1):       # tribün basamakları ve koltuklar
        for k in range(9):
            y = s * (50 + k * 1.5); o = ag("Trb", [(-62, min(y, y + s * 1.5), 0), (62, min(y, y + s * 1.5), 0), (62, max(y, y + s * 1.5), 0), (-62, max(y, y + s * 1.5), 0)] + [(q, w, .9 + k * .75) for q, w in ((-62, min(y, y + s * 1.5)), (62, min(y, y + s * 1.5)), (62, max(y, y + s * 1.5)), (-62, max(y, y + s * 1.5)))], [(4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)], tr)
            V, F, M = [], [], []
            for i in range(150):
                x = -61 + i * .82;
                if i % 25 < 2: continue
                b = len(V); h = 1.0 + k * .75; V += [(x, y + s * .4, h), (x + .6, y + s * .4, h), (x + .6, y + s * .9, h + .1), (x, y + s * .9, h + .1), (x, y + s * .95, h + .55), (x + .6, y + s * .95, h + .55)]; F += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 5, b + 4)]; M += [(i // 25) % 4] * 2
            o = ag("Klt", V, F); [o.data.materials.append(q) for q in renk]; [setattr(p, "material_index", q) for p, q in zip(o.data.polygons, M)]
    cz = hat("Cizgi", [(-60 + i, .8 * math.sin(i * .09), .12) for i in range(500)], .3)
    def f(t):
        u = kar(8, 113, ara(t, 4.6, 7.0)) + 330 * max(0, t - 6.9) ** 2 / 3.6; ay(cz, u / 499); x = ara(t, 4.84, 7.0); y = ara(t, 6.7, 8.8); uc = -60 + u
        kamera(v3((uc - 16, -13, 9), (kar(10, 45, y), kar(-30, -62, y), kar(48, 120, y)), max(ara(t, 5.2, 7.0), y)), v3((uc + 2, 0, 0), (kar(8, 48, y), 4, 0), max(ara(t, 5.2, 7.0), y)), kar(30, 27, x), None, yat=kar(-.05, .0, x))
    return f
def beden(giy=False):
    gradyan((.22, .55, .80), (.02, .13, .30), .55); gunes(2.4, (-.6, -.7, .6), aci=.2)
    if giy: goster(True, False)
    else: goster(False, True); hayalet()
    k = D.objects.new("Kenar", D.lights.new("Kenar", "AREA")); sc.collection.objects.link(k); k.data.energy = 90; k.data.size = 1.5; k.location = (1.6, 1.6, 2); k.rotation_euler = (Vector((0, 0, 1.1)) - k.location).to_track_quat("-Z", "Y").to_euler()
    for o in DAMAR: q = dugum(o.data.materials[0])[1]; q.inputs["Emission Color"].default_value = q.inputs["Base Color"].default_value; q.inputs["Emission Strength"].default_value = .35
    el = rig.matrix_world @ rig.pose.bones["hand_l"].head; dr = rig.matrix_world @ rig.pose.bones["lowerarm_l"].head
    def f(t):
        nefes(t); y = ara(t, 9.6, 11.9); z = ara(t, 12.0, 13.4); q = ara(t, 13.6, 15.4); ac = .5 * math.sin((t - 8.86) * .35); c = lambda r, h, w=0: (math.sin(ac + w) * r, -math.cos(ac + w) * r, h)
        kol = (el + dr) / 2
        p = v3(v3(c(4.9, 1.05), c(2.1, 1.32), y), (kol.x + .35, kol.y - .75, kol.z + .1), z); b = v3(v3((0, 0, .92), (0, 0, 1.27), y), (kol.x - .02, kol.y, kol.z - .02), z); p = p.lerp(Vector(c(1.7, 1.3, -.9)), q); b = b.lerp(Vector((0, -.02, 1.22)), q)
        kamera(p, b, 50, (p - b).length, 4 if z < .3 else 5.6)
    return f
def sehir():
    hdri(DK + "gok.hdr", .8, 2.2); gunes(3.6, (-.65, -.45, .5), (1, .9, .76), .01); goster(); rs = random.Random(12)
    N = wt.nodes; cep = [dokulu(f"C{i}", DK + f"cephe{i}.jpg", 1, r=.45) for i in range(4)]; dam = mal("Dam", (.32, .31, .31), .9); V, F, U, M = [], [], [], []
    def kutu(x, y, g, d, h, m, z=0):
        b = len(V); V.extend([(x + a * g / 2, y + c * d / 2, z + e * h) for e in (0, 1) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for i, L in enumerate((g, d, g, d)): j = (i + 1) % 4; F.append((b + i, b + j, b + 4 + j, b + 4 + i)); o = rs.random(); U.extend([(o, 0), (o + L / 26, 0), (o + L / 26, h / 26), (o, h / 26)]); M.append(m)
        F.append((b + 4, b + 5, b + 6, b + 7)); U.extend([(0, 0)] * 4); M.append(4)
    for i in range(-15, 16):
        for j in range(0, 30):
            y = -160 + j * 46; x = i * 44 + (22 if i >= 0 else 22); mer = math.exp(-((x / 260) ** 2 + ((y - 330) / 420) ** 2))
            for a in (-1, 1):
                for c in (-1, 1):
                    if rs.random() < .06 + .5 * (y > 950) or abs(x + a * 8.5) < 15: continue
                    h = rs.uniform(8, 20) + mer * rs.uniform(10, 85) * (rs.random() ** 1.3); g, d = rs.uniform(12, 16.5), rs.uniform(13, 17.5); m = rs.randrange(4); kutu(x + a * 8.7, y + c * 9.3, g, d, h, m)
                    if h > 34: kutu(x + a * 8.7, y + c * 9.3, g * .6, d * .6, h * .14, m, h)
                    kutu(x + a * 8.7 + rs.uniform(-3, 3), y + c * 9.3 + rs.uniform(-3, 3), 3, 2.4, 2, 4, h)
    o = ag("Binalar", V, F, uv=U); [o.data.materials.append(q) for q in cep + [dam]]; [setattr(p, "material_index", q) for p, q in zip(o.data.polygons, M)]
    # araba ve ağaç
    V2, F2, M2 = [], [], []
    for k in range(900):
        s = rs.choice((-1, 1));
        if rs.random() < .35: x, y, g, d = s * rs.choice((4.2, 7.2)), rs.uniform(-160, 1100), 1.9, 4.4
        else: x, y, g, d = 44 * rs.randrange(-14, 15) + 0 + s * 3, rs.uniform(-160, 1100), 1.9, 4.4
        b = len(V2); V2 += [(x + a * g / 2 * e, y + c * d / 2 * w, z) for z, e, w in ((.3, 1, 1), (.95, 1, 1), (1.5, .8, .5)) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F2 += [(b + q + i, b + q + (i + 1) % 4, b + q + 4 + (i + 1) % 4, b + q + 4 + i) for q in (0, 4) for i in range(4)] + [(b + 8, b + 9, b + 10, b + 11)]; m = rs.randrange(5); M2 += [m] * 4 + [5] * 4 + [m]
    o = ag("Araba", V2, F2); [o.data.materials.append(mal(f"Ar{i}", c, .25)) for i, c in enumerate(((.8, .8, .8), (.03, .03, .04), (.5, .03, .03), (.06, .13, .35), (.35, .36, .38), (.02, .03, .04)))]; [setattr(p, "material_index", q) for p, q in zip(o.data.polygons, M2)]
    duz("Yol", -760, -260, 760, 1215, 0, dokulu("Yol", DK + "asphalt_02_Diffuse.jpg", 70, r=.9, carp=(.8, .8, .82)))
    sb = mal("Serit", (.8, .8, .76), .7); [duz("S", x - .12, y, x + .12, y + 3, .03, sb) for y in range(-160, 1200, 9) for x in (-5.7, 5.7)]
    duz("Kara", -9000, -3000, 9000, 3300, -.4, dokulu("Kara", DK + "aerial_grass_rock_Diffuse.jpg", 34, r=1, carp=(.8, .92, .55)))
    # tarlalar, ağaçlar, köyler
    tar = [mal(f"T{i}", c, 1) for i, c in enumerate(((.075, .12, .025), (.19, .15, .045), (.04, .085, .018), (.12, .07, .035), (.10, .135, .03)))]; V3, F3, M3 = [], [], []
    for i in range(-14, 14):
        for j in range(13):
            x0, y0 = i * 120 + 12 * math.sin(j * 1.3), 1235 + j * 105; b = len(V3); V3 += [(x0, y0, -.2), (x0 + 114, y0 + 6 * math.sin(i), -.2), (x0 + 116 + 12 * math.sin(j * 1.3 + 1.3) - 12 * math.sin(j * 1.3), y0 + 99, -.2), (x0 + 2, y0 + 99, -.2)]; F3.append((b, b + 1, b + 2, b + 3)); M3.append(rs.randrange(5))
    o = ag("Tarla", V3, F3); [o.data.materials.append(q) for q in tar]; [setattr(p, "material_index", q) for p, q in zip(o.data.polygons, M3)]
    V4, F4, M4 = [], [], []
    def agacik(x, y, h):
        b = len(V4); g = h * .33
        for z, k in ((.1, .5), (.4, 1), (.75, .75), (1, .15)): V4.extend([(x + math.cos(q * 1.047) * g * k, y + math.sin(q * 1.047) * g * k, z * h) for q in range(6)])
        for k in range(3): F4.extend([(b + k * 6 + q, b + k * 6 + (q + 1) % 6, b + k * 6 + 6 + (q + 1) % 6, b + k * 6 + 6 + q) for q in range(6)]); M4.extend([rs.randrange(2)] * 6)
        F4.append(tuple(b + 18 + q for q in range(6))); M4.append(0)
    for _ in range(5200):
        i, j = rs.randrange(-14, 14), rs.randrange(13); x = i * 120 + 12 * math.sin(j * 1.3) - 3 + rs.uniform(-3, 3) if rs.random() < .5 else rs.uniform(-1600, 1600); y = 1235 + j * 105 + (rs.uniform(0, 100) if x == x else 0) if rs.random() < .6 else 1232 + j * 105
        if abs(x) > 7: agacik(x, y, rs.uniform(5, 11))
    for _ in range(420):
        k = rs.randrange(7); x = (-420, 300, -160, 520, 170, -700, 760)[k] + rs.gauss(0, 48); y = (1380, 1520, 1800, 1950, 2230, 1650, 2300)[k] + rs.gauss(0, 48)
        if abs(x) < 14: continue
        g, e, h = rs.uniform(7, 11), rs.uniform(8, 13), rs.uniform(4, 6.5); b = len(V4); V4 += [(x + p * g / 2, y + q * e / 2, z) for z in (-.2, h) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x, y - e / 2, h + 3), (x, y + e / 2, h + 3)]
        F4 += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7), (b + 4, b + 5, b + 8), (b + 6, b + 7, b + 9), (b + 5, b + 6, b + 9, b + 8), (b + 7, b + 4, b + 8, b + 9)]; M4 += [2] * 6 + [3] * 2
    o = ag("Kir", V4, F4); [o.data.materials.append(mal(f"Kr{i}", c, .9)) for i, c in enumerate(((.05, .12, .03), (.08, .16, .04), (.75, .70, .60), (.48, .15, .08)))]; [setattr(p, "material_index", q) for p, q in zip(o.data.polygons, M4)]
    dn = D.materials.new("Deniz"); n, p = dugum(dn); p.inputs["Base Color"].default_value = (.008, .06, .11, 1); p.inputs["Roughness"].default_value = .12; nz = n.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .05; nz.inputs["Detail"].default_value = 9; g = n.nodes.new("ShaderNodeNewGeometry"); bp = n.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = 4; n.links.new(g.outputs["Position"], nz.inputs["Vector"]); n.links.new(nz.outputs[0], bp.inputs["Height"]); n.links.new(bp.outputs[0], p.inputs["Normal"])
    K = [(-9000, 40000, -.3), (9000, 40000, -.3)]; ky = [(9000 - i * 300, 2650 + 180 * math.sin(i * .7) + 120 * math.sin(i * 1.9 + 1), -.3) for i in range(61)]; ag("Deniz", K + ky, [tuple(range(len(K) + len(ky)))[::-1]], dn); kum = mal("Kum", (.62, .52, .36), 1); ag("Kum", [(x, y - 45, -.35) for x, y, z in ky] + [(x, y + 5, -.35) for x, y, z in ky], [(i, i + 1, i + 62, i + 61) for i in range(60)], kum)
    bl = []
    for i in range(4):
        m = D.materials.new(f"Bl{i}"); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o_ = n.nodes.new("ShaderNodeOutputMaterial"); t = n.nodes.new("ShaderNodeTexImage"); t.image = resim(DK + f"bulut{i}.png"); e = n.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value = 1.25; tr = n.nodes.new("ShaderNodeBsdfTransparent"); x = n.nodes.new("ShaderNodeMixShader"); n.links.new(t.outputs[0], e.inputs[0]); n.links.new(t.outputs[1], x.inputs[0]); n.links.new(tr.outputs[0], x.inputs[1]); n.links.new(e.outputs[0], x.inputs[2]); n.links.new(x.outputs[0], o_.inputs[0]); bl.append(m)
    B = []
    for i in range(130):
        y = rs.uniform(1300, 9500); x = rs.uniform(-1, 1) * (300 + y * .35); s = rs.uniform(170, 420); z = rs.uniform(330, 470)
        if abs(x) < 110 and y < 3600: x += math.copysign(170, x)
        o = ag("Bulut", [(-s, 0, -s * .5), (s, 0, -s * .5), (s, 0, s * .5), (-s, 0, s * .5)], [(0, 1, 2, 3)], bl[i % 4], [(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = (x, y, z); o.visible_shadow = False; B.append(o)
    cz = hat("Cizgi", [(1.2 * math.sin(i * .02), -170 + i * 10, kar(1.2, 1.2, 0) + 235 * ara(i, 90, 330)) for i in range(1300)], 1.05)
    def yol(u): i = u / 10; return Vector((1.2 * math.sin(i * .02), -170 + u, 1.2 + 235 * ara(i, 90, 330)))
    def f(t):
        s = t - 15.5; u = 130 + 215 * s + 230 * max(0, s - 1.4) ** 2 + 120 * max(0, s - 2.6) ** 3; ay(cz, u / 12990); uc = yol(u); x = ara(t, 15.4, 18.0); y = ara(t, 17.6, 20.0); cz.data.bevel_depth = kar(1.05, 3.2, ara(t, 16.5, 19)); g = kar(52, 210, max(x * .5, y))
        P = uc + Vector((kar(13, 34, y), -g, kar(kar(20, 95, x), 128, y))); kamera(P, uc + Vector((0, kar(35, 260, y), kar(4, -10, y))), kar(24, 26, x), None, yat=.05 * math.sin(s * 1.4))
        for o in B: o.rotation_euler = (0, 0, math.atan2(P.x - o.location.x, o.location.y - P.y) if False else 0)
    cam.data.clip_end = 60000; return f
def dunya():
    N = wt.nodes; b = hdri(R + "/indir/dunya/8k_stars_milky_way.jpg", .55); goster(); gunes(4.2, (-.75, -.6, .32), (1, .98, .95), .005)
    def kure(ad, r, m): bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=r); o = bpy.context.object; o.name = ad; o.data.materials.append(m); [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
    G = R + "/indir/dunya/"; m = D.materials.new("Yer"); n, p = dugum(m); t = n.nodes.new("ShaderNodeTexImage"); t.image = resim(G + "8k_earth_daymap.jpg"); n.links.new(t.outputs[0], p.inputs["Base Color"]); s = n.nodes.new("ShaderNodeSeparateColor"); n.links.new(t.outputs[0], s.inputs[0]); r = n.nodes.new("ShaderNodeMath"); r.operation = "SUBTRACT"; n.links.new(s.outputs[2], r.inputs[0]); n.links.new(s.outputs[0], r.inputs[1]); q = n.nodes.new("ShaderNodeMapRange"); q.inputs[1].default_value = .0; q.inputs[2].default_value = .12; q.inputs[3].default_value = .85; q.inputs[4].default_value = .32; n.links.new(r.outputs[0], q.inputs[0]); n.links.new(q.outputs[0], p.inputs["Roughness"])
    nt = n.nodes.new("ShaderNodeTexImage"); nt.image = resim(G + "8k_earth_nightmap.jpg"); n.links.new(nt.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = .25; yer = kure("Yer", 1, m)
    m = D.materials.new("Bulut"); n, p = dugum(m); t = n.nodes.new("ShaderNodeTexImage"); t.image = resim(G + "8k_earth_clouds.jpg"); p.inputs["Base Color"].default_value = (.95, .96, 1, 1); p.inputs["Roughness"].default_value = 1; bw = n.nodes.new("ShaderNodeRGBToBW"); n.links.new(t.outputs[0], bw.inputs[0]); k = n.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = .85; n.links.new(bw.outputs[0], k.inputs[0]); n.links.new(k.outputs[0], p.inputs["Alpha"]); bul = kure("Blt", 1.006, m)
    m = D.materials.new("Atm"); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o_ = n.nodes.new("ShaderNodeOutputMaterial"); g = n.nodes.new("ShaderNodeNewGeometry"); d = n.nodes.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; n.links.new(g.outputs["Normal"], d.inputs[0]); n.links.new(g.outputs["Incoming"], d.inputs[1]); ab = n.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; n.links.new(d.outputs["Value"], ab.inputs[0]); pw = n.nodes.new("ShaderNodeValToRGB"); n.links.new(ab.outputs[0], pw.inputs[0]); cr = pw.color_ramp; cr.elements[0].color = (0, 0, 0, 1); cr.elements[1].position = 1; cr.elements[1].color = (.012, .012, .012, 1)
    for q, w in ((.12, .02), (.35, .95), (.42, .42), (.62, .09)): cr.elements.new(q).color = (w, w, w, 1)
    ls = n.nodes.new("ShaderNodeVectorMath"); ls.operation = "DOT_PRODUCT"; ls.inputs[1].default_value = Vector((-.75, -.6, .32)).normalized(); n.links.new(g.outputs["Position"], ls.inputs[0]); lr = n.nodes.new("ShaderNodeMapRange"); lr.inputs[1].default_value = -.25; lr.inputs[2].default_value = .5; n.links.new(ls.outputs["Value"], lr.inputs[0]); mu = n.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; n.links.new(pw.outputs[0], mu.inputs[0]); n.links.new(lr.outputs[0], mu.inputs[1]); em = n.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (.18, .48, 1, 1); n.links.new(mu.outputs[0], em.inputs[1]); tr = n.nodes.new("ShaderNodeBsdfTransparent"); ad = n.nodes.new("ShaderNodeAddShader"); n.links.new(tr.outputs[0], ad.inputs[0]); n.links.new(em.outputs[0], ad.inputs[1]); n.links.new(ad.outputs[0], o_.inputs[0]); at = kure("Atm", 1.075, m); at.visible_shadow = False
    km = mal("KanP", (.85, .02, .02), .3, 1.1); bs = -math.pi / 2 - .75
    def nok(i, n, tur, e0, e1): w = i / n; f_ = bs + w * tur * 2 * math.pi; e = kar(e0, e1, w); return (math.cos(f_) * math.cos(e) * 1.022, math.sin(f_) * math.cos(e) * 1.022, math.sin(e) * 1.022)
    A = hat("Tur", [nok(i, 900, 2.5, -.42, .5) for i in range(901)], .0105, km); Y = hat("Yarim", [nok(i, 300, .474, -.02, .16) for i in range(301)], .0135, km); kok = D.objects.new("Kok", None); sc.collection.objects.link(kok)
    for o in (A, Y): o.parent = kok
    def f(t):
        x = ara(t, 20.7, 22.6); g = kis((t - 20.8) / 3.7); g = g * g * (3 - 2 * g); ay(A, g if t < 25.1 else 1, 0 if t < 25.1 else 0); ge = ara(t, 25.1, 26.3)
        if t >= 25.1: ay(A, 1 - ge)
        if ge >= 1: A.hide_render = True
        ay(Y, ara(t, 26.2, 28.6)); yer.rotation_euler = (0, 0, 4.0 + (t - 20.7) * .035); bul.rotation_euler = (0, 0, 4.0 + (t - 20.7) * .045)
        w = .55 * math.sin((t - 20.7) * .28) if t < 26 else kar(.55 * math.sin(5.3 * .28), .06, ara(t, 25.6, 28)); d_ = kar(kar(2.5, 5.5, x), 5.0, ara(t, 26, 29.5)); kamera((math.sin(w) * d_, -math.cos(w) * d_, kar(.35, 1.25, x) - .5 * ara(t, 26, 28)), (0, 0, kar(.25, -.05, x)), 38)
    cam.data.clip_start = .01; return f
def son(giy=True):
    f0 = beden(giy)
    def f(t): nefes(t, 0); x = ara(t, 29.6, 32.6); p = v3((.35, -2.9, 1.42), (.1, -2.0, 1.45), x); kamera(p, (0, 0, kar(1.25, 1.36, x)), 50, 2.3, 4)
    return f
KUR = dict(stad=stad, saha=saha, beden=beden, giysi=lambda: beden(True), sehir=sehir, dunya=dunya, son=son, sonic=lambda: son(False)); f = KUR[AD]()
sc.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]
c = sc.cycles; c.device = "GPU"; c.samples = ORN; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPTIX"; c.max_bounces = 6; c.transparent_max_bounces = 24; c.caustics_reflective = c.caustics_refractive = False; c.seed = 5
sc.render.use_persistent_data = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = dict(stad=-.35, saha=-.1, sehir=.1, dunya=.5).get(AD, .25)
sc.render.resolution_x = W; sc.render.resolution_y = W * 16 // 9; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 95; sc.render.use_motion_blur = AD in ("saha", "sehir")
os.makedirs(R + f"/kare{W}", exist_ok=True); s, e = ZAMAN[AD]; T = range(round(s * FPS), round(e * FPS)) if KARE == "hepsi" else [int(x) for x in KARE.split(",")]
import time
sc.render.use_motion_blur = False
for i in T:
    if KARE == "hepsi" and i % ADIM != KALAN: continue
    y = R + f"/kare{W}/{AD}_{i:04d}.jpg"
    if KARE == "hepsi" and os.path.exists(y): continue
    z = time.time(); sc.frame_set(i); f(i / FPS); bpy.context.view_layer.update(); sc.render.filepath = y; bpy.ops.render.render(write_still=True); print("KARE", AD, i, round(time.time() - z, 2), flush=True)
