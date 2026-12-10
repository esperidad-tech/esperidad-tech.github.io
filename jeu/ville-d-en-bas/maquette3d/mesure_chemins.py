# Vérifie les chemins de la maquette avec les règles de Romain (10 décembre) — la règle 7 : « après chaque construction, on vérifie ».
# Romain : « sur des montées quasiment à la verticale, tu peux pas mettre des escaliers » ; « on peut pas établir des règles ? »
# python3 mesure_chemins.py [pente maximale en degrés, 35 par défaut]
# Lit chemins.json (écrit par build.py : les arrêts et, pour chaque chemin, la ligne qu'on suit en marchant) et la maquette.
# Pour chaque chemin, on marche le long de cette ligne et on relève le sol (marches, paliers, places, terrain — pas les jardinières ni les arbres) :
#   règle 1 : la pente la plus forte (sur 2 m) ne dépasse pas 35° ;
#   règle 3 : entre deux paliers (un endroit plat d'au moins 1 m), on ne monte pas plus de 3 m ;
#   règle 4 : entre deux arrêts, on monte OU on descend (pas de bosse ni de creux de plus de 0,6 m) ;
#   règle 6 : chaque arrêt est sur un endroit plat (moins de 10 cm d'écart dans un rond de 1 m).
import bpy, json, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); MAXI = float(sys.argv[1]) if len(sys.argv) > 1 else 35.0
bpy.ops.wm.open_mainfile(filepath=HERE + '/Brumeval ville d en bas maquette.blend')
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
C = json.load(open(HERE + '/chemins.json')); wx = lambda x: (x - 340) * 0.2; wy = lambda y: -(y - 350) * 0.2
MARCHE = {'allee, escalier (dalles)', 'place pavee', 'sol : jardins en terrasses', 'pente et mur : petits jardins creuses, en espalier', 'marbre blanc (colonnes, balustrades)', 'bois'}
def sol(x, y):
    """le sol où l'on marche en (x, y) du plan : on traverse les arbres, les jardinières, les toits, les poutres"""
    z = 150.0
    for _ in range(20):
        ok, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, Vector((wx(x), wy(y), z)), Vector((0, 0, -1)))
        if not ok: return None
        ob = ob.original if hasattr(ob, 'original') else ob
        m = ob.data.materials[ob.data.polygons[idx].material_index].name if getattr(ob.data, 'polygons', None) and ob.data.materials else ''
        if m in MARCHE and nrm.z > 0.7 and not ob.name.startswith(('Colonnes, balustrades', 'Bancs')): return loc.z
        z = loc.z - 0.02
    return None
def mesure(P):
    pts = []
    for (a, b), (c, d) in zip(P[:-1], P[1:]):
        L = math.hypot(c - a, d - b); n = max(1, int(L / 1.25))                      # un point tous les 25 cm
        pts += [(a + (c - a) * k / n, b + (d - b) * k / n) for k in range(n)]
    pts.append(tuple(P[-1])); s = [0.0]
    for (a, b), (c, d) in zip(pts[:-1], pts[1:]): s.append(s[-1] + math.hypot(c - a, d - b) * 0.2)
    h = [(s[k], sol(*pts[k])) for k in range(len(pts))]; h = [(u, v) for u, v in h if v is not None]
    if len(h) < 6: return None
    pente = 0.0
    for i in range(len(h)):
        for j in range(i + 1, len(h)):
            d = h[j][0] - h[i][0]
            if 1.8 <= d <= 2.4: pente = max(pente, math.degrees(math.atan(abs(h[j][1] - h[i][1]) / d))); break
    zs = [v for _, v in h]; bosse = max(max(zs) - max(zs[0], zs[-1]), min(zs[0], zs[-1]) - min(zs))
    # les paliers : un endroit où le sol bouge de moins de 6 cm sur 1 m ; entre deux paliers, combien on monte
    plat = [abs(h[min(i + 4, len(h) - 1)][1] - h[i][1]) < 0.06 for i in range(len(h))]
    volee = 0.0; i = 0
    while i < len(h):
        if plat[i]: i += 1; continue
        j = i
        while j + 1 < len(h) and not plat[j + 1]: j += 1
        volee = max(volee, abs(h[min(j + 4, len(h) - 1)][1] - h[i][1])); i = j + 1
    return dict(pente=pente, bosse=bosse, volee=volee, montee=zs[-1] - zs[0], long=h[-1][0])
res = []
for e in C['edges']:
    r = mesure(e['P'])
    if r: res.append((e['a'], e['b'], e['trajet'], r))
print('chemins mesures :', len(res), 'sur', len(C['edges']))
print('regle 1 - trop raides (plus de %g degres) :' % MAXI, sum(1 for r in res if r[3]['pente'] > MAXI), '| presque a la verticale (plus de 60) :', sum(1 for r in res if r[3]['pente'] > 60))
print('regle 3 - plus de 3 m sans palier :', sum(1 for r in res if r[3]['volee'] > 3.0))
print('regle 4 - montent puis redescendent (plus de 0,6 m) :', sum(1 for r in res if r[3]['bosse'] > 0.6))
print()
print('LE TRAJET REFAIT (le grand escalier du temple) :')
ok_tout = True
for a, b, t, r in res:
    if not t: continue
    bon = r['pente'] <= MAXI and r['volee'] <= 3.0 and r['bosse'] <= 0.6; ok_tout &= bon
    print('  %-3s -> %-3s : %5.1f m de long, monte de %5.2f m, pente la plus forte %2.0f degres, %4.2f m au plus sans palier, bosse %.2f m   %s'
          % (a, b, r['long'], r['montee'], r['pente'], r['volee'], r['bosse'], 'BON' if bon else 'PAS BON'))
arrets = sorted({k for a, b, t, r in res if t for k in (a, b)})
for k in arrets:
    x, y, z = C['stops'][k]; zs = [sol(x + q * math.cos(a_), y + q * math.sin(a_)) for q in (2.5, 5.0) for a_ in [i * math.pi / 4 for i in range(8)]] + [sol(x, y)]
    zs = [v for v in zs if v is not None]; ecart = max(zs) - min(zs); ok_tout &= ecart < 0.1
    print('  arret %-3s : sol a %5.2f m, ecart dans un rond de 1 m : %.2f m   %s' % (k, sol(x, y) or -1, ecart, 'BON' if ecart < 0.1 else 'PAS BON'))
print('  =>', 'TOUT LE TRAJET RESPECTE LES REGLES 1, 3, 4 ET 6' if ok_tout else 'IL RESTE DES DEFAUTS SUR LE TRAJET')
v = mesure(C['voie'][-3:])
if v: print('  la fin de la voie sacree (ses 3 derniers points) : pente la plus forte %.0f degres, %4.2f m au plus sans palier' % (v['pente'], v['volee']))
print()
print('LE RESTE DE LA VILLE (pas encore refait) :')
for a, b, t, r in sorted(res, key=lambda q: -q[3]['pente']):
    if not t and (r['pente'] > MAXI or r['bosse'] > 0.6): print('  %s-%s : pente %.0f degres, bosse ou creux %.1f m' % (a, b, r['pente'], r['bosse']))
