"""Film layout RAT collegato v3: scena V2 + zona di ricircolo completata + colli con moto a 30 gradi (ring_motion.py).
Camera, durata (10 s), fps (24), risoluzione e campioni identici alla V2: hold 0.5 -> L1->L2 3.5 -> L2->P2 3.0 -> hold 3.0.
Uso: layout_film_ring.py [--fps 24] [--res 1920x1080] [--samples 8] [--dir work/film_ring] [--only 0,100]
Anteprima del solo punto RAT: --preview top|34 [--t0 5.6 --t1 9.6]  (camera fissa su RAT 0, bassa risoluzione, registra le posizioni dei colli dalla scena)"""
import sys, os, math, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser(); ap.add_argument("--fps", type=int, default=24); ap.add_argument("--res", default="1920x1080"); ap.add_argument("--samples", type=int, default=8)
ap.add_argument("--dir", default="work/film_ring"); ap.add_argument("--only", default=""); ap.add_argument("--preview", default=""); ap.add_argument("--t0", type=float, default=5.6); ap.add_argument("--t1", type=float, default=9.6); A = ap.parse_args()
src = open(os.path.join(HERE, "layout_build_ring.py")).read().split("res = tuple(")[0]
sys.argv = ["layout_build_ring.py", "--views", "L1", "--out", "work/anim_tmp"]; exec(compile(src, os.path.join(HERE, "layout_build_ring.py"), "exec"))
fps = A.fps; os.makedirs(A.dir, exist_ok=True)
P0, P1 = VIEWS["L1"], VIEWS["L2"]; P2 = dict(az=-12, el=50, lens=50, tgt=np.array([JX[0] + 0.25, 0.55, Z_TOP]), dist=6.4)
T = [("hold", 0.5), ("move", 3.5, P0, P1), ("move", 3.0, P1, P2), ("hold", 3.0)]
total = sum(t[1] for t in T); N = int(round(total * fps))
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
def set_boxes(t):
    for tr in TRACKS:
        x, y, h = tr.state(t); ob = ANIM[tr.name]; ob.location = (x, y, 0.0); ob.rotation_euler = (0, 0, h)
res = tuple(int(x) for x in A.res.split("x"))
def shoot(out, v, samples, fmt="JPEG"):
    ar, e = math.radians(v["az"]), math.radians(v["el"]); tg = v["tgt"]
    loc = (tg[0] + v["dist"] * math.cos(e) * math.sin(ar), tg[1] - v["dist"] * math.cos(e) * math.cos(ar), tg[2] + v["dist"] * math.sin(e))
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    cam_look(loc, tuple(tg), v["lens"]); place_cyc(cyc, v["az"], tg, 0.0); render(out, res, samples, False, fmt, "8")
if A.preview:
    PV = {"top": dict(az=0, el=86, lens=50, tgt=np.array([JX[0] + 0.5, 0.45, Z_TOP]), dist=5.4), "34": dict(az=-22, el=42, lens=50, tgt=np.array([JX[0] + 0.5, 0.45, Z_TOP]), dist=6.0)}[A.preview]
    n0, n1 = int(round(A.t0 * fps)), int(round(A.t1 * fps)); log = open(os.path.join(A.dir, "posizioni_scena.csv"), "w"); log.write("frame,t,collo,x,y,heading_deg\n")
    for i in range(n0, n1 + 1):
        t = i / fps; set_boxes(t); bpy.context.view_layer.update()
        for tr in TRACKS:
            ob = ANIM[tr.name]; w = ob.matrix_world; log.write(f"{i},{t:.4f},{tr.name},{w.translation.x:.5f},{w.translation.y:.5f},{math.degrees(ob.rotation_euler[2]):.3f}\n")
        out = os.path.join(A.dir, f"frame_{i - n0:04d}.jpg")
        if not os.path.exists(out): shoot(out, PV, A.samples)
    log.close(); print("PREVIEW_DONE", n1 - n0 + 1, flush=True); sys.exit(0)
print(f"frame totali {N} ({total:.1f}s a {fps} fps)", flush=True); idx = [int(x) for x in A.only.split(",")] if A.only else range(N); t0 = time.time(); done = 0
for i in idx:
    out = os.path.join(A.dir, f"frame_{i:04d}.jpg")
    if os.path.exists(out): continue
    t = i / fps; set_boxes(t); t1 = time.time(); shoot(out, pose(t), A.samples); done += 1; print(f"frame {i}/{N-1} {time.time()-t1:.0f}s", flush=True)
print("FRAMES_DONE", done, f"{time.time()-t0:.0f}s", flush=True)
