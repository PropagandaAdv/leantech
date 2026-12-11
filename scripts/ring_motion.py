"""Traiettorie dei colli animati del layout RAT v3 (solo numpy, nessun Blender): modulo condiviso da film, anteprima e verifiche.
Regole del cliente: sul RAT il collo trasla in obliquo a 30 gradi (mai a 90), velocita' costante, nessuna sosta, nessuna compenetrazione.
[ASSUNZIONE] sul RAT il collo non ruota (traslazione obliqua pura, come con ruote inclinate); si allinea gradualmente al ramo a 30 gradi dopo il RAT."""
import math
import numpy as np

# --- geometria del layout (stessi valori di layout_build_ring.py) ---
Z_TOP = 0.75; W_MAIN = 1.174; W_BR = 0.90; E = W_MAIN / 2
RD, RW = 0.766, 1.134; GAP = RD / 2
JX = [38.9 + 4.575 * k for k in range(6)]
R_RING = 1.7; CY = -E - 0.1 - R_RING; CX_W, CX_E = 19.5, 33.5
C30, S30, T30 = math.cos(math.radians(30)), math.sin(math.radians(30)), math.tan(math.radians(30))
TL = abs((CY + R_RING * C30) + RW / 2) / S30                       # lunghezza della via inclinata tra bordo RAT e curva dell'anello
X_IN = CX_E + R_RING * S30 - TL * C30                              # centro RAT di ingresso anello (a valle)
X_OUT = CX_W - R_RING * S30 + TL * C30                             # centro RAT di uscita anello (a monte)
Y0 = RW / 2 - T30 * GAP        # quota di marcia sulla linea principale per cui la retta a 30 gradi dal bordo del RAT cade sull'asse del nastro inclinato
V = 0.70                       # velocita' costante (m/s) [ASSUNZIONE: valore plausibile, non fornito dal cliente]
R_BLEND = 0.8                  # raggio del raccordo breve 0 <-> 30 gradi
TB = R_BLEND * math.tan(math.radians(15))

def path(segs, p0=(0, 0), h0=0.0, step=0.01):
    """Come layout_build.path: ('l',L) | ('a',gradi(+sinistra),R). Ritorna Nx3 (x,y,heading rad)."""
    x, y, h = p0[0], p0[1], math.radians(h0); pts = [(x, y, h)]
    for s in segs:
        if s[0] == "l":
            n = max(1, int(s[1] / step))
            for i in range(1, n + 1): pts.append((x + math.cos(h) * s[1] * i / n, y + math.sin(h) * s[1] * i / n, h))
            x, y = pts[-1][0], pts[-1][1]
        else:
            ang = math.radians(s[1]); R = s[2]; sg = 1 if ang > 0 else -1; cx = x - math.sin(h) * R * sg; cy = y + math.cos(h) * R * sg
            n = max(2, int(abs(ang) * R / step))
            for i in range(1, n + 1):
                hh = h + ang * i / n; pts.append((cx + math.sin(hh) * R * sg, cy - math.cos(hh) * R * sg, hh))
            x, y, h = pts[-1]
    return np.array(pts)
def ring_path(): return path([("l", TL), ("a", -150, R_RING), ("l", 14.0), ("a", -150, R_RING), ("l", TL)], (X_IN, -RW / 2), -30)
def arclen(P): return np.r_[0, np.cumsum(np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1])))]
def smooth(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)

class Track:
    """Traiettoria continua (polilinea) percorsa a velocita' costante dal tempo t0; heading del collo = head_fn(track, s)."""
    def __init__(self, P, head_fn, t0, size, name, v=V):
        self.P = P; self.d = arclen(P); self.head_fn = head_fn; self.t0 = t0; self.v = v; self.size = size; self.name = name
    def s(self, t): return min(max((t - self.t0) * self.v, 0.0), self.d[-1])
    def pos(self, s): return float(np.interp(s, self.d, self.P[:, 0])), float(np.interp(s, self.d, self.P[:, 1]))
    def tangent(self, s):
        i = min(max(int(np.searchsorted(self.d, s)), 1), len(self.d) - 1); return math.atan2(self.P[i, 1] - self.P[i - 1, 1], self.P[i, 0] - self.P[i - 1, 0])
    def state(self, t): s = self.s(t); x, y = self.pos(s); return x, y, self.head_fn(self, s)

def divert_track(rx, sg, x_start, t0, size, name, tail):
    """Collo che viaggia dritto a quota sg*Y0, entra nel RAT (centro rx) dal bordo X=rx-GAP e prosegue a 30 gradi (verso sg) sull'asse del nastro inclinato.
    Traiettoria: dritto -> raccordo breve 0->30 centrato sul bordo d'ingresso -> retta a 30 gradi (asse del ramo). 'tail' = segmenti del ramo a partire dal bordo d'ingresso."""
    kx, ky = rx - GAP, sg * Y0
    a = path([("l", (kx - TB) - x_start)], (x_start, ky), 0.0)
    b = path([("a", 30 * sg, R_BLEND)], (kx - TB, ky), 0.0)
    c = path(tail, (kx, ky), 30 * sg); c = c[arclen(c) >= TB]
    P = np.vstack([a, b[1:], c[1:]]); d = arclen(P); s_exit = float(d[int(np.argmax(P[:, 0] >= rx + GAP))])
    def head(tr, s): return tr.tangent(s) * smooth((s - s_exit) / 0.8) if s > s_exit else 0.0      # nessuna rotazione sul RAT; poi allineamento graduale
    return Track(P, head, t0, size, name)
def merge_track(rx, ring_P, s_start, t0, size, name, x_tail=14.0):
    """Collo che percorre la via inclinata dell'anello (da s_start), attraversa il RAT di uscita (centro rx) a 30 gradi e si immette sulla linea principale (quota -Y0)."""
    d = arclen(ring_P); a = ring_P[int(np.searchsorted(d, s_start)):]; kx = rx + GAP
    ext = path([("l", GAP / C30 - TB)], (a[-1, 0], a[-1, 1]), 30)
    bl = path([("a", -30, R_BLEND)], (ext[-1, 0], ext[-1, 1]), 30)
    rest = path([("l", x_tail)], (bl[-1, 0], bl[-1, 1]), 0.0)
    P = np.vstack([a, ext[1:], bl[1:], rest[1:]]); dd = arclen(P); s_rat = float(arclen(a)[-1])
    def head(tr, s): return tr.tangent(s) * (1.0 - smooth((s - (s_rat - 0.8)) / 0.8))               # si raddrizza prima del RAT, poi trasla senza ruotare
    return Track(P, head, t0, size, name)
def straight_track(x_start, y, t0, size, name, length=14.0): return Track(path([("l", length)], (x_start, y), 0.0), lambda tr, s: 0.0, t0, size, name)

def make_tracks():
    """Colli animati: 3 su RAT0 (deviato, dritto, deviato), 1 che entra nell'anello (RAT in ingresso), 1 che esce dall'anello e rientra nella linea principale (RAT in uscita)."""
    up = [("l", 3.2 + GAP / C30), ("a", 60, 1.6), ("l", 1.9), ("l", 5.0)]     # asse del ramo superiore a 30 gradi (stessa geometria del layout)
    T = [divert_track(JX[0], +1, JX[0] - 2.5, 3.6, (0.40, 0.30, 0.22), "collo_deviato", up),
         straight_track(JX[0] - 3.4, -0.10, 3.6, (0.46, 0.32, 0.18), "collo_dritto"),
         divert_track(JX[0], +1, JX[0] - 4.2, 3.6, (0.38, 0.28, 0.25), "collo_deviato2", up)]
    ring_tail = [("l", TL + GAP / C30), ("a", -150, R_RING), ("l", 14.0)]
    T.append(divert_track(X_IN, -1, X_IN - GAP - V * 2.2, 0.0, (0.42, 0.30, 0.20), "collo_ingresso_anello", ring_tail))
    ring = ring_path(); T.append(merge_track(X_OUT, ring, arclen(ring)[-1] - 1.05, 0.0, (0.40, 0.28, 0.24), "collo_uscita_anello"))
    return T

def obb(x, y, h, sx, sy):
    c, s = math.cos(h), math.sin(h); return np.array([(x + c * dx * sx / 2 - s * dy * sy / 2, y + s * dx * sx / 2 + c * dy * sy / 2) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def overlap(A, B, margin=0.0):
    for P in (A, B):
        for i in range(4):
            e = P[(i + 1) % 4] - P[i]; n = np.array([-e[1], e[0]]); n /= np.linalg.norm(n)
            a, b = A @ n, B @ n
            if a.max() + margin < b.min() or b.max() + margin < a.min(): return False
    return True
def on_rat_angle(tr, rx):
    """Angolo (gradi) della traiettoria del centro del collo mentre attraversa il RAT (da bordo ingresso a bordo uscita), misurato sul percorso reale."""
    P = tr.P; i1 = int(np.argmax(P[:, 0] >= rx + GAP)); m = np.zeros(len(P), bool); m[:i1 + 1] = P[:i1 + 1, 0] >= rx - GAP + TB + 0.05      # solo il primo passaggio sul RAT
    if m.sum() < 5: return None
    q = P[m]; return abs(math.degrees(math.atan2(q[-1, 1] - q[0, 1], q[-1, 0] - q[0, 0])))

if __name__ == "__main__":
    print(f"TL={TL:.4f} X_IN={X_IN:.4f} X_OUT={X_OUT:.4f} Y0={Y0:.4f}")
    T = make_tracks(); fps = 24; bad = 0
    for tr in T: print(f"{tr.name}: percorso {tr.d[-1]:.1f} m, parte a t={tr.t0}s, a t=10s s={tr.s(10):.2f} m")
    for k in range(0, 241):
        t = k / fps; S = [(tr.name, obb(*tr.state(t), tr.size[0], tr.size[1])) for tr in T]
        for i in range(len(S)):
            for j in range(i + 1, len(S)):
                if overlap(S[i][1], S[j][1], 0.03): print("COLLISIONE", round(t, 2), S[i][0], S[j][0]); bad += 1
    print("collisioni:", bad)
    for tr, rx in ((T[0], JX[0]), (T[2], JX[0]), (T[3], X_IN)): print(tr.name, "angolo sul RAT = %.2f gradi" % on_rat_angle(tr, rx))
    for tr in T:   # velocita' costante: ds/dt
        ss = np.array([tr.s(k / fps) for k in range(241)]); dv = np.diff(ss) * fps; mv = dv[dv > 0]; print(tr.name, "velocita' min/max %.3f/%.3f m/s" % (mv.min(), mv.max()) if len(mv) else "ferma")
