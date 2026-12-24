"""LA roue du village (Romain, 24 décembre : « un seul bois et entouré de métal ») : une jante d'un seul bois, cintrée, un cercle de fer posé à chaud, des rayons tournés, un moyeu cerclé."""
import math
from objets import nu, C, B, ME
tau = math.tau
def roue(I, r=.5, c='miel', n=10, e=.06, fer=True, cassee=(), y=0, c2=None):
    """dans le plan x-z, centre en 0, l'essieu suivant y"""
    m = max(28, round(r*70)); ep, la = max(.02, e*.62), max(.022, e*.72); P_ = lambda q: [(math.cos(i/m*tau)*q, y, math.sin(i/m*tau)*q) for i in range(m)]
    S = [(ep*a, la*b) for a, b in ((-1, -.62), (-.8, -.92), (-.35, -1), (.75, -1), (1, -.85), (1, .85), (.75, 1), (-.35, 1), (-.8, .92), (-1, .62))]; I.tube(P_(r), 1, B, nu(I, c, .95, 1.05), sect=S, ferme=True, plat=(0, 1, 0))
    if fer: t = .006+.012*r; I.tube(P_(r+ep+t*.7), 1, ME, C['fer'], sect=[(t*a, (la+.004)*b) for a, b in ((-1, -1), (.7, -1), (1, -.8), (1, .8), (.7, 1), (-1, 1))], ferme=True, plat=(0, 1, 0)); [I.rond((math.cos(a)*(r+ep*.2), y+s*la*.96, math.sin(a)*(r+ep*.2)), (math.cos(a)*(r+ep*.2), y+s*la*1.1, math.sin(a)*(r+ep*.2)), .008+.008*r, .005+.006*r, 7, ME, ton=C['fer']) for a in [(i+.5)/6*tau for i in range(6)] for s in (-1, 1)]
    h = e*1.9; k = r*.17; q_ = [(k*.62, -h), (k*.8, -h*.92), (k*.86, -h*.6), (k*1.08, -h*.3), (k*1.12, 0), (k*1.08, h*.3), (k*.86, h*.6), (k*.8, h*.92), (k*.62, h)]          # le moyeu, tourné comme un tonnelet
    for (a, y0), (b, y1) in zip(q_, q_[1:]): I.rond((0, y+y0, 0), (0, y+y1, 0), a, b, 16, B, ton=nu(I, c2 or c, .84, .9))
    [I.rond((0, y+s*h*.52, 0), (0, y+s*h*.78, 0), k*.93, k*.9, 16, ME, ton=C['fer']) for s in (-1, 1)]; [I.rond((0, y+s*h*.98, 0), (0, y+s*h*1.12, 0), k*.42, k*.3, 10, ME, ton=C['fer']) for s in (-1, 1)]
    for i in range(n):
        a = (i+.5)/n*tau; q = .45 if i in cassee else 1; u_ = lambda t: (math.cos(a)*r*t, y, math.sin(a)*r*t); I.tube([u_(.14), u_(.14+.2*q), u_(.14+.46*q), u_(.14+.72*q), u_(.14+.84*q)], [e*.36, e*.42, e*.3, e*.34, e*.4 if q == 1 else .004], B, nu(I, c2 if c2 and i % 2 else c, .92, 1.08), 8, 2)
