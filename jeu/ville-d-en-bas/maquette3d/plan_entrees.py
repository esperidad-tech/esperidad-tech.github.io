# Un dessin vu de dessus des entrées : les parcelles (maisons, jardins, en rouge celles qui sont retirées), les chemins (gris = plat, orange = marches,
# vert = pente douce, bleu = pont) et les chemins d'entrée (traits fins). python3 plan_entrees.py image.png  — lit entrees.json (écrit par build.py).
import json, math, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
import os; E = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/entrees.json'))
fig, ax = plt.subplots(figsize=(22, 22))
def pos(P, s):
    for (a, b), (c, d) in zip(P[:-1], P[1:]):
        L = math.hypot(c - a, d - b)
        if s <= L + 1e-6: return a + (c - a) * s / max(L, 1e-9), b + (d - b) * s / max(L, 1e-9)
        s -= L
    return P[-1]
col = dict(plat='#888', rampe='#2a2', volee='#d60', place='#bbb', pont='#06c', ext='#a0a')
for grp, lw in ((E['chemins'], 4), (E['ven'], 2.5)):
    for p in grp:
        if not p['pieces']: ax.plot([q[0] for q in p['P']], [q[1] for q in p['P']], color='#a0a', lw=lw)
        for pc in p['pieces']:
            n = max(2, int((pc[2] - pc[1]) / 2) + 1); pts = [pos(p['P'], pc[1] + (pc[2] - pc[1]) * k / (n - 1)) for k in range(n)]
            ax.plot([q[0] for q in pts], [q[1] for q in pts], color=col.get(pc[0], 'k'), lw=lw, solid_capstyle='butt')
for k, (x, y, a, kind) in enumerate(E['lots']):
    c, s = math.cos(a), math.sin(a); pts = [(x + u * c - w * s, y + u * s + w * c) for u, w in ((-14, -11), (14, -11), (14, 11), (-14, 11))]
    fc = {'maison': '#e8d9a0', 'retire': '#f44'}.get(kind, '#bfe3b0')
    ax.add_patch(Polygon(pts, fc=fc, ec='k', lw=0.6)); ax.text(x, y, str(k), fontsize=7, ha='center', va='center')
for b in E['bats']: ax.add_patch(Rectangle((b[1], b[2]), b[3] - b[1], b[4] - b[2], fc='#d2b48c', ec='k')); ax.text((b[1] + b[3]) / 2, (b[2] + b[4]) / 2, b[0], fontsize=8, ha='center')
ax.set_xlim(20, 660); ax.set_ylim(740, 20); ax.set_aspect('equal'); ax.grid(alpha=0.3)
if len(sys.argv) > 5: ax.set_xlim(float(sys.argv[2]), float(sys.argv[3])); ax.set_ylim(float(sys.argv[5]), float(sys.argv[4]))
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=70 if len(sys.argv) <= 5 else 60)
