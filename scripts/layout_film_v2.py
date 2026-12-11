"""v3 (02/12): collo dritto -> RAT -> traslazione 90 gradi -> nastro 30 gradi. Animazione continua del layout: L1 (intero) -> L2 (zona RAT) -> L5-like (triplo banco), con collo che attraversa il RAT a 30 gradi.
Riusa la scena di layout_build.py. Uso: layout_anim.py [--fps 25] [--res 1920x1080] [--samples 12] [--dir work/anim_main] [--only 0,100]"""
import sys, os, math, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser(); ap.add_argument("--fps", type=int, default=24); ap.add_argument("--res", default="1920x1080"); ap.add_argument("--samples", type=int, default=8)
ap.add_argument("--dir", default="work/film_v3"); ap.add_argument("--only", default=""); A = ap.parse_args()
src = open(os.path.join(HERE, "layout_build.py")).read().split("res = tuple(")[0]
os.environ["EXCL"] = "1"; sys.argv = ["layout_build.py", "--views", "L1", "--out", "work/anim_tmp"]; exec(compile(src, os.path.join(HERE, "layout_build.py"), "exec"))
fps = A.fps; os.makedirs(A.dir, exist_ok=True)
P0, P1 = VIEWS["L1"], VIEWS["L2"]; P2 = dict(az=-12, el=50, lens=50, tgt=np.array([JX[0] + 0.25, 0.55, Z_TOP]), dist=6.4)
T = [("hold", 0.5), ("move", 3.5, P0, P1), ("move", 3.0, P1, P2), ("hold", 3.0)]
total = sum(t[1] for t in T); N = int(round(total * fps)); T_BOX = (3.2, 9.4)
ease = lambda u: u * u * u * (u * (6 * u - 15) + 10)
def pose(t):
    tt = 0.0; last = P0
    for seg in T:
        if t <= tt + seg[1] + 1e-9:
            if seg[0] == "hold": return last
            u = ease(min(max((t - tt) / seg[1], 0), 1)); a, b = seg[2], seg[3]
            return dict(az=a["az"] + (b["az"] - a["az"]) * u, el=a["el"] + (b["el"] - a["el"]) * u, lens=a["lens"] + (b["lens"] - a["lens"]) * u,
                        tgt=np.array(a["tgt"], float) + (np.array(b["tgt"], float) - np.array(a["tgt"], float)) * u, dist=math.exp(math.log(a["dist"]) + (math.log(b["dist"]) - math.log(a["dist"])) * u))
        tt += seg[1]; last = seg[3] if seg[0] == "move" else last
    return last
box = bpy.data.objects["collo_deviato"]; yb = RW / 2; x0 = JX[0]; u30 = np.array([math.cos(math.radians(30)), math.sin(math.radians(30))])
# percorso: A dritto sulla linea -> B traslazione a 90 gradi sul RAT -> sul nastro a 30 gradi (il collo si allinea al nastro solo una volta sul nastro)
PTS = [(np.array([x0 - 2.0, 0.0]), np.array([x0, 0.0])), (np.array([x0, 0.0]), np.array([x0, yb + 0.15])), (np.array([x0, yb + 0.15]), np.array([x0, yb + 0.15]) + u30 * 1.0)]
LEN = [float(np.linalg.norm(b - a_)) for a_, b in PTS]; TOT = sum(LEN)
def tz(u, ta=0.10):
    v = 1.0 / (1.0 - ta); return 0.5 * v / ta * u * u if u < ta else (0.5 * v * ta + v * (u - ta) if u < 1 - ta else 1 - 0.5 * v / ta * (1 - u) ** 2)
def box_state(t):
    u = tz(min(max((t - T_BOX[0]) / (T_BOX[1] - T_BOX[0]), 0.0), 1.0)); d = u * TOT; k = 0
    while k < 2 and d > LEN[k]: d -= LEN[k]; k += 1
    a_, b = PTS[k]; pos = a_ + (b - a_) * (d / LEN[k] if LEN[k] > 0 else 0); hd = 0.0
    if k == 2: hd = math.radians(30) * min(1.0, d / 0.6)
    return pos, hd
base_c = np.array([x0, 0.0])
print(f"frame totali {N} ({total:.1f}s a {fps} fps)", flush=True); res = tuple(int(x) for x in A.res.split("x")); idx = [int(x) for x in A.only.split(",")] if A.only else range(N); t0 = time.time(); done = 0
for i in idx:
    out = os.path.join(A.dir, f"frame_{i:04d}.jpg")
    if os.path.exists(out): continue
    t = i / fps; v = pose(t); pc, hd = box_state(t)
    box.location = (pc[0] - x0 * math.cos(hd), pc[1] - x0 * math.sin(hd), 0.0); box.rotation_euler = (0, 0, hd)   # rotazione attorno al centro del collo
    ar, e = math.radians(v["az"]), math.radians(v["el"]); tg = v["tgt"]
    loc = (tg[0] + v["dist"] * math.cos(e) * math.sin(ar), tg[1] - v["dist"] * math.cos(e) * math.cos(ar), tg[2] + v["dist"] * math.sin(e))
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    cam_look(loc, tuple(tg), v["lens"]); place_cyc(cyc, v["az"], tg, 0.0); t1 = time.time()
    render(out, res, A.samples, False, "JPEG", "8"); done += 1; print(f"frame {i}/{N-1} {time.time()-t1:.0f}s", flush=True)
print("FRAMES_DONE", done, f"{time.time()-t0:.0f}s", flush=True)
