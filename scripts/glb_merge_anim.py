"""Unisce tutte le animazioni di un GLB in una sola (nome dato), cosi' model-viewer le riproduce insieme. Uso: glb_merge_anim.py in.glb [out.glb] [nome]"""
import sys, json, struct
src = sys.argv[1]; dst = sys.argv[2] if len(sys.argv) > 2 else src; name = sys.argv[3] if len(sys.argv) > 3 else "ciclo"
b = open(src, "rb").read(); jl = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + jl]); rest = b[20 + jl:]
ch, sm = [], []
for a in j.get("animations", []):
    off = len(sm); sm += a["samplers"]
    for c in a["channels"]: ch.append(dict(sampler=c["sampler"] + off, target=c["target"]))
j["animations"] = [dict(name=name, channels=ch, samplers=sm)]
js = json.dumps(j, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
out = b"glTF" + struct.pack("<II", 2, 12 + 8 + len(js) + len(rest)) + struct.pack("<I", len(js)) + b"JSON" + js + rest
open(dst, "wb").write(out); print("animazione unica:", name, "canali", len(ch), "campionatori", len(sm), "->", dst)
