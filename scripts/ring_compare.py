"""Confronto V2 (film approvato) vs V3: frame affiancati + mappa delle differenze. Uso: ring_compare.py <v2.mp4> <frames_v3_dir> <out_dir>"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw
v2, d3, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); tmp = os.path.join(out, "_v2frames"); os.makedirs(tmp, exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", v2, "-start_number", "0", os.path.join(tmp, "f_%04d.png")], check=True)
rep = []
for i, lab in ((0, "inizio, vista intera"), (60, "transizione verso la zona RAT"), (110, "zona RAT (ingresso anello a sinistra)"), (160, "primo collo sul RAT"), (185, "collo deviato a 30 gradi"), (235, "fine, primo piano RAT")):
    a = Image.open(os.path.join(tmp, f"f_{i:04d}.png")).convert("RGB"); b = Image.open(os.path.join(d3, f"frame_{i:04d}.jpg")).convert("RGB")
    diff = np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max(2); m = diff > 40
    ys, xs = np.nonzero(m); H, W = diff.shape
    rep.append((i, lab, 100.0 * m.mean(), (xs.min(), ys.min(), xs.max(), ys.max()) if m.any() else None))
    heat = np.asarray(b).copy(); heat[m] = (0.4 * heat[m] + 0.6 * np.array([230, 40, 40])).astype(np.uint8)
    S = Image.new("RGB", (W * 3 // 2, H // 2 * 2 + 40), "white"); dr = ImageDraw.Draw(S)
    for k, (im, t) in enumerate(((a, "V2"), (b, "V3"), (Image.fromarray(heat), "differenze (rosso)"))):
        S.paste(im.resize((W // 2, H // 2)), ((k % 3) * (W // 2), 20 if False else 20)); dr.text(((k % 3) * (W // 2) + 8, 4), f"{t} - frame {i} ({lab})", fill="black")
    S = S.crop((0, 0, 3 * (W // 2), H // 2 + 20)); S.save(os.path.join(out, f"confronto_frame{i:04d}_v2_vs_v3.jpg"), quality=90)
for r in rep: print(f"frame {r[0]:3d} {r[1]}: pixel diversi {r[2]:.2f}%  bbox {r[3]}")
open(os.path.join(out, "differenze.txt"), "w").write("\n".join(f"frame {r[0]} ({r[1]}): {r[2]:.2f}% pixel con differenza >40/255, bbox {r[3]}" for r in rep))
