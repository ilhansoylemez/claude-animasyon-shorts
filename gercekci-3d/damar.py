# Karakterin içine kodla iki damar ağacı (atardamar, toplardamar) örer. insan.blend -> karakter.blend
import bpy, os, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
bpy.ops.wm.open_mainfile(filepath=R + "/insan.blend")
rig = bpy.data.objects["Rig"]; b = bpy.data.objects["Human"]
for m in b.modifiers:
    if m.type == "ARMATURE": pass
dg = bpy.context.evaluated_depsgraph_get()

# duruş: ayakları yaklaştır (kollar insan.py'de indi)
def don(ad, ac, ek='Y'):
    p = rig.pose.bones[ad]; m = p.matrix.copy(); h = m.to_translation()
    p.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(ac), 4, ek) @ Matrix.Translation(-h) @ m; bpy.context.view_layer.update()
for l, s in (("l", 1), ("r", -1)): don("thigh_" + l, s * 5); don("foot_" + l, -s * 5); don("clavicle_" + l, s * 5); don("upperarm_" + l, -s * 6)

# gövde: yalnız gerçek beden (yardımcı kutular hariç)
g = b.vertex_groups.get("body"); gi = g.index
sakla = {m.name: m.show_viewport for m in b.modifiers}
for m in b.modifiers:
    if m.type == "MASK": m.show_viewport = False
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); e = b.evaluated_get(dg); me = e.to_mesh()
V = np.array([(e.matrix_world @ v.co)[:] for v in me.vertices]); beden = np.array([any(x.group == gi for x in v.groups) for v in b.data.vertices])
yuz = [tuple(p.vertices) for p in me.polygons if all(beden[i] for i in p.vertices)]
bvh = BVHTree.FromPolygons([Vector(v) for v in V], yuz); print("BEDEN", beden.sum(), len(yuz), V[beden].min(0), V[beden].max(0))
def derin(p):
    """yüzeyin içinde kaç metre (dışarıdaysa eksi)"""
    c, n, i, d = bvh.find_nearest(Vector(p)); return d if (Vector(p) - c).dot(n) < 0 else -d
kem = {x.name: (np.array((rig.matrix_world @ x.head)[:]), np.array((rig.matrix_world @ x.tail)[:])) for x in rig.pose.bones}
ust = V[beden].max(0); alt = V[beden].min(0); rs = np.random.default_rng(7)

def agac(ad, kok, govde, n, kay, tohum):
    rs = np.random.default_rng(tohum); P = [np.array(kok)]; ata = [-1]
    def yol(bas, noktalar):
        i = bas
        for q in noktalar:
            q = np.array(q); a = P[i]; k = max(1, int(np.linalg.norm(q - a) / .02))
            for s in range(1, k + 1):
                r = a + (q - a) * s / k + rs.normal(0, .0013, 3); P.append(r); ata.append(i); i = len(P) - 1
        return i
    for bas, nok in govde: yol(int(np.argmin([np.linalg.norm(p - np.array(bas)) for p in P])), nok)
    # hedef noktalar: bedenin içi, yüzeye yakın daha sık
    H = []
    while len(H) < n:
        q = alt + rs.random(3) * (ust - alt); d = derin(q)
        if d > .004 and (d < .03 or rs.random() < .5): H.append(q)
    # ince uzuvlara fazladan
    for l in "lr":
        for k in ("lowerarm_", "hand_", "calf_", "foot_", "index_01_", "index_02_", "middle_01_", "middle_02_", "ring_01_", "pinky_01_", "thumb_02_", "ring_02_"):
            a, c = kem[k + l]; m = 60 if k in ("lowerarm_", "calf_") else 22 if k in ("hand_", "foot_") else 6
            for _ in range(m):
                q = a + (c - a) * rs.random() + rs.normal(0, .02, 3)
                if derin(q) > .002: H.append(q)
    H = np.array(H); yolu = np.zeros(len(P))
    P = np.array(P); ata = list(ata); N = len(P); kap = np.zeros((N + len(H), 3)); kap[:N] = P; Y = np.zeros(N + len(H)); Y[:N] = yolu
    D = np.linalg.norm(H[:, None] - P[None], axis=2) + .12 * yolu[None]; en = D.argmin(1); md = D.min(1); ac = np.ones(len(H), bool)
    while ac.any():
        j = int(np.where(ac, md, 9).argmin()); i = int(en[j]); a = kap[i]; ac[j] = False
        if min(derin(a + (H[j] - a) * q) for q in (.25, .5, .75, 1)) < .001 or np.linalg.norm(a - H[j]) > .16: continue
        kap[N] = H[j]; Y[N] = Y[i] + np.linalg.norm(H[j] - a); ata.append(i)
        d = np.linalg.norm(H - H[j], axis=1) + .12 * Y[N]; iy = d < md; en[iy] = N; md[iy] = d[iy]; N += 1
    P = kap[:N]; r = np.zeros(N); coc = [[] for _ in range(N)]
    for i in range(1, N): coc[ata[i]].append(i)
    for i in range(N - 1, -1, -1):     # Murray kuralı: r^3 toplanır
        r[i] = .00062 if not coc[i] else sum(r[c] ** 2.7 for c in coc[i]) ** (1 / 2.7)
    r = np.minimum(r, .0085)
    # zincirler: her düğümde en kalın dal sürer
    cu = bpy.data.curves.new(ad, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 2; cu.resolution_u = 3; cu.use_fill_caps = True
    yigin = [(0, -1)]; say = 0
    while yigin:
        i, once = yigin.pop(); z = [once] if once >= 0 else [];
        while True:
            z.append(i); c = sorted(coc[i], key=lambda k: -r[k])
            if not c: break
            yigin += [(k, i) for k in c[1:]]; i = c[0]
        if len(z) < 2: continue
        q = P[z].copy(); q[1:-1] = q[1:-1] * .5 + (q[:-2] + q[2:]) * .25
        s = cu.splines.new("NURBS"); s.points.add(len(z) - 1); s.order_u = min(4, len(z)); s.use_endpoint_u = True; say += 1
        for t, k in enumerate(z): s.points[t].co = (*q[t], 1); s.points[t].radius = r[k] if not (t == 0 and once >= 0) else min(r[k], r[z[1]] * 1.3)
    o = bpy.data.objects.new(ad, cu); bpy.context.scene.collection.objects.link(o); print(ad, "dugum", N, "dal", say, "m", round(sum(np.linalg.norm(P[i] - P[ata[i]]) for i in range(1, N)), 1)); return o

def hat(x, y):   # x: yana kayma, y: derinlik kayması (toplardamar ayrı dursun)
    k = kem; o = lambda p, a=0, c=0, d=0: np.array(p) + np.array((a + x, c + y, d))
    kalp = o(k["spine_03"][0], .02, -.03, .06); G = []
    boyun = o(k["neck_01"][0], 0, -.015); kasik = o(k["pelvis"][0], 0, -.02, .10)
    G.append((kalp, [o(kalp, -x, -y + .02, .07) - 0, boyun]))
    G.append((kalp, [o(k["spine_02"][0], 0, -.03), kasik]))
    for l, s in (("l", 1), ("r", -1)):
        G.append((boyun, [o(boyun, s * .03 - x, -y, .06), o(k["head"][0], s * .035, -.02, .05), o(k["head"][0], s * .055, -.03, .13)]))
        G.append((boyun, [o(k["clavicle_" + l][1], 0, -.01, -.01), o(k["lowerarm_" + l][0]), o(k["hand_" + l][0]), o(k["middle_01_" + l][0]), o(k["middle_02_" + l][0])]))
        G.append((kasik, [o(k["thigh_" + l][0], 0, -.02), o(k["calf_" + l][0], 0, .012), o(k["foot_" + l][0], 0, .0, .03), o(k["ball_" + l][0], 0, 0, .012)]))
    return kalp, G
ks, G = hat(0, 0); A = agac("Atardamar", ks, G, 3400, 0, 1)
ks, G = hat(.011, .008); T = agac("Toplardamar", ks, G, 2800, 0, 2)

# ağ + kemik ağırlığı: damarlar bedenle birlikte kıpırdasın
e.to_mesh_clear()
for m in b.modifiers: m.show_viewport = sakla[m.name]
bpy.context.view_layer.update()
from mathutils.kdtree import KDTree
kd = KDTree(int(beden.sum())); [kd.insert(Vector(V[i]), int(i)) for i in np.where(beden)[0]]; kd.balance()
adlar = {g.index: g.name for g in b.vertex_groups if g.name in rig.pose.bones}
dg = bpy.context.evaluated_depsgraph_get()
for o in (A, T):
    m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); ad = o.name; bpy.data.objects.remove(o); y = bpy.data.objects.new(ad, m); bpy.context.scene.collection.objects.link(y)
    [y.vertex_groups.new(name=n) for n in adlar.values()]
    ters = {n: rig.pose.bones[n].matrix @ rig.data.bones[n].matrix_local.inverted() for n in adlar.values()}; mw = rig.matrix_world
    for v in m.vertices:
        w = {}
        for _, i, d in kd.find_n(v.co, 3):
            for q in b.data.vertices[i].groups:
                if q.group in adlar: w[adlar[q.group]] = w.get(adlar[q.group], 0) + q.weight / (d + .01)
        w = dict(sorted(w.items(), key=lambda t: -t[1])[:4]); top = sum(w.values()); M = Matrix(((0,) * 4,) * 4)
        for n, q in w.items(): y.vertex_groups[n].add([v.index], q / top, "REPLACE"); M += ters[n] * (q / top)
        M = mw @ M @ mw.inverted(); v.co = M.inverted() @ v.co
    md = y.modifiers.new("Armature", "ARMATURE"); md.object = rig; [setattr(p, "use_smooth", True) for p in m.polygons]; print(ad, "nokta", len(m.vertices))
bpy.ops.wm.save_as_mainfile(filepath=R + "/karakter.blend")

# önizleme
sc = bpy.context.scene
for ad, r in (("Atardamar", (.55, .012, .012, 1)), ("Toplardamar", (.09, .03, .16, 1))):
    m = bpy.data.materials.new(ad); m.use_nodes = True; p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = r; p.inputs["Roughness"].default_value = .3; bpy.data.objects[ad].data.materials.clear(); bpy.data.objects[ad].data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=R + "/karakter.blend")
for o in bpy.data.objects:
    if o.type == "MESH" and o.name not in ("Atardamar", "Toplardamar"): o.hide_render = True
sc.render.resolution_x = 540; sc.render.resolution_y = 960; c = bpy.data.objects["Cam"]
for ad, loc, ln in (("d_tam", (0, -6.5, .92), 95), ("d_kol", (.4, -1.6, 1.0), 60)):
    c.location = loc; c.rotation_euler = (math.pi / 2, 0, 0); c.data.lens = ln; sc.render.filepath = R + f"/onizle/{ad}.png"; bpy.ops.render.render(write_still=True)
