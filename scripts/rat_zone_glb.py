"""GLB ANIMATO zona RAT: RAT triplo banco (117 ruote separate che girano) + nastri + 3 colli che attraversano il RAT e vengono deviati a 30 gradi.
Loop 12 s a 24 fps. Uso: rat_zone_glb.py [out.glb]"""
import sys, os, math, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PROFILE", "v2")
from scene import *
OUT = sys.argv[1] if len(sys.argv) > 1 else "render_v2_2026-11-24/B_layout_RAT/glb/RAT_zona_animata.glb"
FPS = 24; LOOP = 12.0; NF = int(FPS * LOOP); Z_TOP = 0.75; K = 3
reset(); M = make_materials(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF
d = load("Zw3elementi"); V, N, F, FP, prods = d["V"], d["N"], d["F"], d["FP"], d["prods"]; P = [str(x) for x in prods]
WH = {"D00000134705", "A00000020992"}; cnt = np.bincount(FP, minlength=len(P)); lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2
sh = np.array([-c[0], -c[1], Z_TOP - hi[2]]); R90 = lambda a: np.stack([-a[:, 1], a[:, 0], a[:, 2]], 1)      # ruota di 90 gradi attorno a Z: modulo con il lato lungo ATTRAVERSO la linea
def world(a): return R90(a + sh)
def obj_from(name, Vw, Nw, Fm, mat, origin=None):
    vi, inv = np.unique(Fm.ravel(), return_inverse=True); co = Vw[vi].astype(np.float32); nr = Nw[vi].astype(np.float32); fl = inv.reshape(-1, 3).astype(np.int32)
    o = np.zeros(3, np.float32) if origin is None else np.array(origin, np.float32); co = co - o
    me = bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set("co", co.ravel()); me.loops.add(len(fl) * 3); me.loops.foreach_set("vertex_index", fl.ravel())
    me.polygons.add(len(fl)); me.polygons.foreach_set("loop_start", np.arange(len(fl), dtype=np.int32) * 3); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(fl), bool))
    try: me.normals_split_custom_set_from_vertices(nr)
    except Exception: pass
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.location = tuple(o); me.materials.append(mat); return ob
Vw = world(V); Nw = R90(N)
INTERP = lambda k: setattr(bpy.context.preferences.edit, "keyframe_new_interpolation_type", k)
# ---- ruote: 117 componenti connesse ----
m = np.isin(FP, [P.index(n) for n in WH]); Fw = F[m]; cen = Vw[Fw].mean(1); cs = 0.008; ij = np.floor(cen[:, :2] / cs).astype(int); cells = {}
for k, ab in enumerate(map(tuple, ij)): cells.setdefault(ab, []).append(k)
keys = list(cells); idx = {k: i for i, k in enumerate(keys)}; par = list(range(len(keys)))
def f(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for (a, b) in keys:
    for da, db in ((1, 0), (0, 1), (1, 1), (1, -1)):
        n = (a + da, b + db)
        if n in idx: par[f(idx[(a, b)])] = f(idx[n])
comp = {}
for k in keys: comp.setdefault(f(idx[k]), []).append(k)
wheels = []
for ci, cl in enumerate(comp.values()):
    ids = np.concatenate([cells[k] for k in cl]); Fm = Fw[ids]; vv = Vw[np.unique(Fm.ravel())]; wc = (vv.min(0) + vv.max(0)) / 2
    ob = obj_from(f"ruota_{ci:03d}", Vw, Nw, Fm, M["PL_NERO"], origin=wc); wheels.append(ob)
print("ruote:", len(wheels), flush=True)
for ob in wheels:
    bpy.context.view_layer.objects.active = ob; md = ob.modifiers.new("dec", "DECIMATE"); md.ratio = 0.10; bpy.ops.object.modifier_apply(modifier="dec")
    INTERP("LINEAR"); ob.rotation_euler = (0, 0, 0); ob.keyframe_insert("rotation_euler", index=0, frame=1)
    ob.rotation_euler = (math.radians(360 * 6), 0, 0); ob.keyframe_insert("rotation_euler", index=0, frame=NF + 1)
# ---- parti fisse del RAT: piano superiore forato + involucro ----
fixed = []
for i, n in enumerate(P):
    if n in WH or (n in ("A00000021133", "A00000021132_SM Opposta", "A00000021041_PAR.", "A00000021462", "A00000021257")): continue
    mm = FP == i
    if not mm.any(): continue
    vv = V[np.unique(F[mm].ravel())]; zc = (vv.min(0)[2] + vv.max(0)[2]) / 2 * 1000
    if zc >= 395 and cnt[i] <= 15000 * K: fixed.append(F[mm])
Ff = np.concatenate(fixed); plate = obj_from("RAT_piano", Vw, Nw, Ff, M["INOX"]); print("piano: facce", len(Ff), flush=True)
class Mesh2:
    def __init__(s): s.V = []; s.F = []
def box_obj(name, cx, cy, z0, z1, sx, sy, mat, rot=0.0):
    ob = bpy.data.objects.new(name, bpy.data.meshes.new(name)); vv = [(dx * sx / 2, dy * sy / 2, z) for z in (z0, z1) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    ob.data.from_pydata(vv, [], [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]); ob.data.update()
    ob.location = (cx, cy, 0); ob.rotation_euler = (0, 0, rot); sc.collection.objects.link(ob); ob.data.materials.append(mat); return ob
box_obj("RAT_involucro", 0, 0, Z_TOP - 0.40, Z_TOP - 0.036, 0.766, 1.134, M["INOX"])
# ---- nastri: monte, valle e due uscite a 30 gradi con fiancate e gambe ----
def belt(name, p0, h_deg, L, W):
    h = math.radians(h_deg); cx = p0[0] + math.cos(h) * L / 2; cy = p0[1] + math.sin(h) * L / 2; nx, ny = -math.sin(h), math.cos(h)
    box_obj(name + "_piano", cx, cy, Z_TOP - 0.03, Z_TOP, L, W - 0.04, M["RETE_STD"], h); box_obj(name + "_corpo", cx, cy, Z_TOP - 0.20, Z_TOP - 0.03, L, W - 0.04, M["INOX"], h)
    for s in (-1, 1): box_obj(f"{name}_fianc{s}", cx + nx * s * (W / 2 + 0.015), cy + ny * s * (W / 2 + 0.015), Z_TOP - 0.20, Z_TOP + 0.08, L, 0.05, M["ALU6061"], h)
    for t in np.arange(0.4, L, 1.6):
        for s in (-1, 1): box_obj(f"{name}_gamba", p0[0] + math.cos(h) * t + nx * s * (W / 2 + 0.03), p0[1] + math.sin(h) * t + ny * s * (W / 2 + 0.03), 0.0, Z_TOP - 0.20, 0.05, 0.05, M["INOX"])
belt("monte", (-4.2, 0.0), 0.0, 3.82, 1.10)
belt("valle", (1.4, 0.0), 0.0, 3.4, 1.10)
belt("uscita_su", (0.383, 0.62), 30.0, 4.6, 0.90); belt("uscita_giu", (0.383, -0.62), -30.0, 4.6, 0.90)
# ---- colli animati: seguono la linea, poi deviano a 30 gradi sul RAT ----
CARD = plastic("CARTONE", (0.30, 0.19, 0.09), rough=0.8, micro=0.0, bevel=False); CARD2 = plastic("CARTONE2", (0.36, 0.24, 0.12), rough=0.8, micro=0.0, bevel=False)
VEL = 1.8
def parcel(name, size, t0, sg, mat):
    sx, sy, sz = size; ob = box_obj(name, 0, 0, 0.0, sz, sx, sy, mat); h = math.radians(30 * sg); x_in = -0.45
    pts = [(-4.0, 0.0, 0.0), (x_in, 0.0, 0.0), (x_in + 0.5 * math.cos(h), 0.5 * math.sin(h), h), (x_in + 4.6 * math.cos(h), 4.6 * math.sin(h), h)]
    T = [t0]; 
    for a, b in zip(pts[:-1], pts[1:]): T.append(T[-1] + math.hypot(b[0] - a[0], b[1] - a[1]) / VEL)
    fr = lambda t: 1 + t * FPS
    INTERP("CONSTANT"); ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=1)
    ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=max(1, fr(T[0]) - 1)); ob.scale = (1, 1, 1); ob.keyframe_insert("scale", frame=fr(T[0])); ob.keyframe_insert("scale", frame=fr(T[-1])); ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=fr(T[-1]) + 1)
    INTERP("LINEAR")
    for (x, y, hh), t in zip(pts, T): ob.location = (x, y, Z_TOP); ob.rotation_euler = (0, 0, hh); ob.keyframe_insert("location", frame=fr(t)); ob.keyframe_insert("rotation_euler", frame=fr(t))
    print(name, "dal frame", round(fr(T[0])), "al", round(fr(T[-1])), flush=True)
parcel("collo_A", (0.46, 0.34, 0.28), 0.3, 1, CARD); parcel("collo_B", (0.34, 0.26, 0.20), 4.0, -1, CARD2); parcel("collo_C", (0.30, 0.22, 0.12), 7.2, 1, CARD)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_apply=True, export_yup=True, export_animations=True, export_animation_mode="SCENE", export_frame_range=False, export_force_sampling=True,
                          export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=12)
print("GLB", OUT, round(os.path.getsize(OUT) / 1e6, 2), "MB")
