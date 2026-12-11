# Vérifie les chemins de la maquette avec les règles de Romain (10 décembre) — la règle 7 : « après chaque construction, on vérifie ».
# Romain : « sur des montées quasiment à la verticale, tu peux pas mettre des escaliers » ; « on peut pas établir des règles ? »
# python3 mesure_chemins.py [pente maximale en degrés, 35 par défaut] [tout]
# Lit chemins.json (écrit par build.py : les arrêts et, pour chaque chemin, la ligne qu'on suit en marchant) et la maquette.
# Pour chaque chemin, on marche le long de cette ligne et on relève le sol (marches, paliers, places, terrain — pas les jardinières ni les arbres) :
#   règle 1 : la pente la plus forte (sur 3 m) ne dépasse pas 35°, et jamais plus de 40 cm d'un coup (pas de mur en travers ; deux marches font 36 cm au plus) ;
#   règle 3 : entre deux paliers (un endroit plat d'au moins 1 m), on ne monte pas plus de 3 m ;
#   règle 4 : entre deux arrêts, on monte OU on descend (pas de bosse ni de creux de plus de 0,6 m) ;
#   règle 6 : chaque arrêt est sur un endroit plat (moins de 10 cm d'écart dans un rond de 1 m).
import bpy, json, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); MAXI = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].replace('.', '').isdigit() else 35.0
bpy.ops.wm.open_mainfile(filepath=HERE + '/Brumeval ville d en bas maquette.blend')
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
C = json.load(open(HERE + '/chemins.json')); wx = lambda x: (x - 340) * 0.2; wy = lambda y: -(y - 350) * 0.2
MARCHE = {'allee, escalier (dalles)', 'place pavee', 'sol : jardins en terrasses', 'pente et mur : petits jardins creuses, en espalier', 'marbre blanc (colonnes, balustrades)', 'bois'}
QUI = None
def sol(x, y, encore=True):
    """le sol où l'on marche en (x, y) du plan : on traverse les arbres, les jardinières, les toits, les poutres"""
    z = 150.0
    for _ in range(20):
        ok, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, Vector((wx(x), wy(y), z)), Vector((0, 0, -1)))
        if not ok: return None
        ob = ob.original if hasattr(ob, 'original') else ob
        m = ob.data.materials[ob.data.polygons[idx].material_index].name if getattr(ob.data, 'polygons', None) and ob.data.materials else ''
        if m in MARCHE and nrm.z <= 0.7 and encore and ob.name.startswith('Allees'): return sol(x + 0.13, y + 0.09, False)      # pile sur le nez d'une marche : on se décale d'un rien
        if m in MARCHE and nrm.z > 0.7 and not ob.name.startswith(('Colonnes, balustrades', 'Bancs', 'Jardin ')) and (m != 'marbre blanc (colonnes, balustrades)' or ob.name.startswith("Temple d'Elyra : socle")):
            if QUI is not None: QUI.append(ob.name)
            return loc.z
        z = loc.z - 0.02
    return None
def sol3(x, y):
    """le sol, pris trois fois à 5 cm d'écart : un rayon qui tombe pile sur le nez d'une marche passe au travers"""
    v = [q for q in (sol(x, y), sol(x + 0.21, y + 0.13), sol(x - 0.17, y + 0.19)) if q is not None]
    return sorted(v)[len(v) // 2] if v else None
def obstacles(pts3):
    """règle 2 (Romain, 11 décembre, 0 h 45 : « le pilier, il est sur la route ») : rien en travers du chemin. De chaque point au suivant (25 cm), un rayon à 1,2 m
    au-dessus du sol : ce qu'il touche (pilier, mur, maison, colonne, socle) barre le passage. Les portes ne comptent pas (on les passe)."""
    out = []
    for (x0, y0, z0), (x1, y1, z1) in zip(pts3[:-1], pts3[1:]):
        o = Vector((wx(x0), wy(y0), z0 + 1.2)); d = Vector((wx(x1), wy(y1), z1 + 1.2)) - o; L = d.length
        if L < 1e-6: continue
        ok, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, o, d.normalized(), distance=L)
        if ok:
            ob = ob.original if hasattr(ob, 'original') else ob
            if 'porte' not in ob.name.lower(): out.append(ob.name)
    return sorted(set(out))
def mesure(P, mini=6):
    pts = []
    for (a, b), (c, d) in zip(P[:-1], P[1:]):
        L = math.hypot(c - a, d - b); n = max(1, int(L / 1.25))                      # un point tous les 25 cm
        pts += [(a + (c - a) * k / n, b + (d - b) * k / n) for k in range(n)]
    pts.append(tuple(P[-1])); s = [0.0]
    for (a, b), (c, d) in zip(pts[:-1], pts[1:]): s.append(s[-1] + math.hypot(c - a, d - b) * 0.2)
    h3 = [(s[k], pts[k][0], pts[k][1], sol3(*pts[k])) for k in range(len(pts))]; h3 = [q for q in h3 if q[3] is not None]; h = [(q[0], q[3]) for q in h3]
    if len(h) < mini: return None
    obst = obstacles([q[1:] for q in h3])
    pente = 0.0; saut = max(abs(h[i + 1][1] - h[i][1]) for i in range(len(h) - 1) if h[i + 1][0] - h[i][0] < 0.4)
    ou = max((abs(h[i + 1][1] - h[i][1]), h[i][0], h[i][1], h[i + 1][1]) for i in range(len(h) - 1) if h[i + 1][0] - h[i][0] < 0.4)
    for i in range(len(h)):
        for j in range(i + 1, len(h)):
            d = h[j][0] - h[i][0]
            if 2.7 <= d <= 3.3: pente = max(pente, math.degrees(math.atan(abs(h[j][1] - h[i][1]) / d))); break
    zs = [v for _, v in h]; bosse = max(max(zs) - max(zs[0], zs[-1]), min(zs[0], zs[-1]) - min(zs))
    # les paliers : un endroit où le sol bouge de moins de 6 cm sur 1 m ; entre deux paliers, combien on monte
    plat = [abs(h[min(i + 4, len(h) - 1)][1] - h[i][1]) < 0.06 for i in range(len(h))]
    volee = 0.0; i = 0
    while i < len(h):
        if plat[i]: i += 1; continue
        j = i
        while j + 1 < len(h) and not plat[j + 1]: j += 1
        volee = max(volee, abs(h[min(j + 4, len(h) - 1)][1] - h[i][1])); i = j + 1
    return dict(pente=pente, saut=saut, ou=ou, bosse=bosse, volee=volee, montee=zs[-1] - zs[0], long=h[-1][0], obst=obst)
if 'profil' in sys.argv:                      # python3 mesure_chemins.py profil a b : le sol relevé le long d'un chemin, et ce qu'on touche
    a_, b_ = sys.argv[sys.argv.index('profil') + 1:][:2]; e = next(e for e in C['edges'] if {e['a'], e['b']} == {a_, b_}); P = e['P']; s_ = 0.0
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / 2.5))
        for k in range(n + 1):
            QUI = []; z = sol(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n); print('%6.1f m  (%5.1f ; %5.1f)  sol %s  %s' % ((s_ + L * k / n) * 0.2, x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, '%.2f' % z if z is not None else '-', QUI[:1]))
        s_ += L
    QUI = None; sys.exit()
res = []
for e in C['edges']:
    r = mesure(e['P'])
    if r: res.append((e['a'], e['b'], r))
    else: print('  PAS MESURE :', e['a'], e['b'])
bon = lambda r: r['pente'] <= MAXI and r['saut'] <= 0.40 and r['volee'] <= 3.0 and r['bosse'] <= 0.6 and not r['obst']
print('chemins mesures :', len(res), 'sur', len(C['edges']), '; arrets :', len(C['stops']))
print('regle 1 - trop raides (plus de %g degres sur 3 m) :' % MAXI, sum(1 for r in res if r[2]['pente'] > MAXI), '| un mur en travers (plus de 40 cm d un coup) :', sum(1 for r in res if r[2]['saut'] > 0.40))
print('regle 2 - quelque chose en travers du chemin (pilier, mur, maison, colonne) :', sum(1 for r in res if r[2]['obst']), [(a, b, r['obst']) for a, b, r in res if r['obst']])
print('regle 3 - plus de 3 m sans palier :', sum(1 for r in res if r[2]['volee'] > 3.0))
print('regle 4 - montent puis redescendent (plus de 0,6 m) :', sum(1 for r in res if r[2]['bosse'] > 0.6))
pas_plats = []
for k, (x, y, z) in sorted(C['stops'].items()):
    zs = [sol3(x + q * math.cos(a_), y + q * math.sin(a_)) for q in (2.5, 5.0) for a_ in [i * math.pi / 4 for i in range(8)]] + [sol3(x, y)]
    zs = [v for v in zs if v is not None]
    if not zs or max(zs) - min(zs) >= 0.1 or abs((sol(x, y) or -99) - z) > 0.15: pas_plats.append((k, round(z, 2), round(sol(x, y) or -99, 2), round(max(zs) - min(zs), 2) if zs else None))
print('regle 6 - arrets pas sur du plat (arret, hauteur voulue, sol mesure, ecart dans un rond de 1 m) :', pas_plats)
# règles 8 et 9 : chaque bâtiment a une porte, et un petit chemin (une venelle) de la porte à un chemin de la ville ; chaque venelle suit les mêmes règles,
# part d'un palier plat devant la porte (à la hauteur de la porte) et arrive de plain-pied sur le chemin
ven = []
for v in C.get('venelles', []):
    r = mesure(v['P'], 3)
    if r is None: print('  VENELLE PAS MESUREE :', v['nom']); continue
    (x0, y0), (x1, y1) = v['P'][0], v['P'][1]; L = math.hypot(x1 - x0, y1 - y0) or 1.0
    seuil = [sol3(x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L) for t in (0.0, 1.5, 3.0) if t < L]; seuil = [q for q in seuil if q is not None]
    r['seuil'] = max(abs(q - v['z0']) for q in seuil) if seuil else 9.0; r['bout'] = abs((sol3(*v['P'][-1]) or -99) - v['z1']); ven.append((v['nom'], '', r))
bonv = lambda r: bon(r) and r['seuil'] <= 0.12 and r['bout'] <= 0.25
print('regles 8 et 9 - chemins d entree (de la porte d un batiment a un chemin) :', len(ven), '; qui ne respectent pas les regles :', sum(1 for r in ven if not bonv(r[2])), '; dont quelque chose en travers :', [(a, r['obst']) for a, b, r in ven if r['obst']])
for a, b, r in ven:
    if not bonv(r) or 'tout' in sys.argv: print('  %-28s : %5.1f m, monte de %6.2f m, pente %2.0f, marche %3.0f cm, sans palier %4.2f, bosse %.2f, palier de la porte %.2f, arrivee %.2f  %s' % (a, r['long'], r['montee'], r['pente'], r['saut'] * 100, r['volee'], r['bosse'], r['seuil'], r['bout'], '' if bonv(r) else 'PAS BON'))
print()
mauvais = [r for r in res if not bon(r[2])]
print('CHEMINS QUI NE RESPECTENT PAS LES REGLES :', len(mauvais))
for a, b, r in sorted(mauvais, key=lambda q: -q[2]['pente']):
    print('  %-3s -> %-3s : %5.1f m de long, monte de %6.2f m, pente la plus forte %2.0f degres, marche la plus haute %3.0f cm, %4.2f m au plus sans palier, bosse %.2f m' % (a, b, r['long'], r['montee'], r['pente'], r['saut'] * 100, r['volee'], r['bosse']) + ('   EN TRAVERS : %s' % r['obst'] if r['obst'] else '') + ('   (a %.1f m du depart : %.2f -> %.2f)' % r['ou'][1:] if r['saut'] > 0.40 else ''))
if 'tout' in sys.argv:
    print('TOUS LES CHEMINS :')
    for a, b, r in res: print('  %-3s -> %-3s : %5.1f m, monte de %6.2f m, pente %2.0f, marche %3.0f cm, sans palier %4.2f, bosse %.2f  %s' % (a, b, r['long'], r['montee'], r['pente'], r['saut'] * 100, r['volee'], r['bosse'], '' if bon(r) else 'PAS BON'))
