"""Clip RAT (1/2/3 elementi), v3 (correzione 02/12): NIENTE diagonali.
Movimento A: collo dritto lungo l'asse longitudinale del modulo (nessun comando). Movimento B: dritto fino al centro, poi traslazione laterale a 90 gradi verso un lato (senza curve, senza rotazione del collo).
Velocita costante con accelerazione/decelerazione morbide. Uso: rat_anim.py Z3elementi --move A|B [--secs 4] [--side 1|-1]"""
import sys, os, math, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault("PROFILE", "v2")
from scene import *
from render_all import fit_dist
ap = argparse.ArgumentParser(); ap.add_argument("code"); ap.add_argument("--fps", type=int, default=24); ap.add_argument("--secs", type=float, default=4.0); ap.add_argument("--res", default="1920x1080")
ap.add_argument("--move", default="A"); ap.add_argument("--side", type=int, default=1); ap.add_argument("--samples", type=int, default=8); ap.add_argument("--dir", default=""); ap.add_argument("--only", default=""); A = ap.parse_args()
code = A.code; D = A.dir or f"work/ratv3_{code}_{A.move}"; os.makedirs(D, exist_ok=True); K = int([c for c in code if c.isdigit()][0])
reset(); M = make_materials(); d = load(code); V, N, F, FP, prods = d["V"], d["N"], d["F"], d["FP"], d["prods"]
W = {"D00000134705", "A00000020992"}; R = {"A00000021041_PAR.", "A00000021462", "A00000021257"}; M_ = {"A00000021133", "A00000021132_SM Opposta"}
cnt = np.bincount(FP, minlength=len(prods)); fams = {}
for i in range(len(prods)):
    n = str(prods[i]); m = FP == i
    if not m.any(): continue
    vv = V[np.unique(F[m].ravel())] * 1000; zc = (vv.min(0)[2] + vv.max(0)[2]) / 2; md = (vv.max(0) - vv.min(0)).max()
    if n not in W | R | M_ and (cnt[i] > 40000 * K or (cnt[i] > 5000 * K and zc < 385)): continue      # componenti interni non visibili: esclusi (render piu' veloci, stesso aspetto esterno)
    fam = "PL_NERO" if n in W else "GOMMA" if n in R else "MOTORE" if n in M_ else "ALU6061" if n == "PX0000355444" else ("INOX_VITE" if md <= 90 else "INOX")
    fams.setdefault(fam, []).append(F[m])
for fam, Fl in fams.items():
    ob = mesh_obj(fam, V, N, np.concatenate(Fl)); ob.data.materials.append(M[fam])
lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2; Rr = float(np.linalg.norm(hi - lo)); studio(lo, hi, size_ref=max(Rr, 1.0)); cyc = make_cyc(max(Rr, 1.0), lo[2])
corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]); top = float(hi[2])
# collo: flusso lungo -Y del modulo (asse longitudinale), lato lungo del modulo = X
bx, by, bz = {1: (0.22, 0.16, 0.12), 2: (0.34, 0.26, 0.20), 3: (0.46, 0.34, 0.28)}[K]
me = bpy.data.meshes.new("collo"); me.from_pydata([(dx * bx / 2, dy * by / 2, z) for z in (0, bz) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])
me.update(); box = bpy.data.objects.new("collo", me); bpy.context.scene.collection.objects.link(box); box.rotation_euler = (0, 0, 0)    # orientamento FISSO (nessuna rotazione)
box.data.materials.append(plastic("CARTONE", (0.30, 0.19, 0.09), rough=0.8, micro=0.0, bevel=False))
m0 = 0.30 + by / 2; y_in = hi[1] + m0; y_out = lo[1] - m0; sd = 1 if A.side >= 0 else -1; x_out = (hi[0] + bx / 2 + 0.25) if sd > 0 else (lo[0] - bx / 2 - 0.25)
if A.move == "A": SEG = [((c[0], y_in), (c[0], y_out), 1.0)]                         # solo asse longitudinale
else: SEG = [((c[0], y_in), (c[0], c[1]), 0.42), ((c[0], c[1]), (x_out, c[1]), 0.58)]    # dritto fino al centro, poi 90 gradi laterale
def slab(x0, x1, y0, y1):    # tratti di nastro grigio in ingresso/uscita (stesso materiale della linea): il collo appoggia sempre su qualcosa
    m = bpy.data.meshes.new("slab"); m.from_pydata([(x, y, z) for z in (top - 0.05, top - 0.002) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [], [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]); m.update()
    o = bpy.data.objects.new("slab", m); bpy.context.scene.collection.objects.link(o); o.data.materials.append(M["PL_GRIGIO"])
slab(lo[0] + 0.06, hi[0] - 0.06, hi[1] + 0.005, y_in + by / 2 + 0.15)
if A.move == "A": slab(lo[0] + 0.06, hi[0] - 0.06, y_out - by / 2 - 0.15, lo[1] - 0.005)
else: (slab(hi[0] + 0.005, x_out + bx / 2 + 0.15, lo[1] + 0.06, hi[1] - 0.06) if sd > 0 else slab(x_out - bx / 2 - 0.15, lo[0] - 0.005, lo[1] + 0.06, hi[1] - 0.06))
def tz(u, ta=0.12):     # profilo velocita: rampa morbida - costante - rampa morbida (u in 0..1, restituisce avanzamento 0..1)
    v = 1.0 / (1.0 - ta); return 0.5 * v / ta * u * u if u < ta else (0.5 * v * ta + v * (u - ta) if u < 1 - ta else 1 - 0.5 * v / ta * (1 - u) ** 2)
def box_pos(u):
    t = 0.0
    for k, (p0, p1, fr) in enumerate(SEG):
        if u <= t + fr + 1e-9 or k == len(SEG) - 1:
            w = tz(min(max((u - t) / fr, 0.0), 1.0)); return (p0[0] + (p1[0] - p0[0]) * w, p0[1] + (p1[1] - p0[1]) * w)
        t += fr
depth = hi[1] - lo[1]; fps = A.fps; Nf = int(round(A.secs * fps))
ext = np.array([[x, y, z] for x in (lo[0] - 0.3, hi[0] + 0.3) for y in (y_out, y_in) for z in (lo[2], hi[2] + bz)]); corners = ext
ease = lambda u: u * u * (3 - 2 * u); res = tuple(int(x) for x in A.res.split("x")); idx = [int(x) for x in A.only.split(",")] if A.only else range(Nf)
dist = fit_dist(c, 8, 52, 50, corners, margin=0.88); tg = np.array([c[0] + (0.15 * sd if A.move == "B" else 0), c[1], top - 0.02])
print(f"{code} {A.move}: frame {Nf}, dist {dist:.2f} m, collo {bx}x{by}x{bz}", flush=True); t0 = time.time(); done = 0
for i in idx:
    out = os.path.join(D, f"frame_{i:04d}.jpg")
    if os.path.exists(out): continue
    u = i / max(1, Nf - 1); pc = box_pos(u); box.location = (pc[0], pc[1], top + 0.001)
    az = 4 + 8 * ease(u); ar, e = math.radians(az), math.radians(52)
    loc = (tg[0] + dist * math.cos(e) * math.sin(ar), tg[1] - dist * math.cos(e) * math.cos(ar), tg[2] + dist * math.sin(e))
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    cam_look(loc, tuple(tg), 50); place_cyc(cyc, az, tg, lo[2]); t1 = time.time(); render(out, res, A.samples, False, "JPEG", "8"); done += 1; print(f"frame {i}/{Nf-1} {time.time()-t1:.0f}s", flush=True)
print("FRAMES_DONE", done, f"{time.time()-t0:.0f}s", flush=True)
