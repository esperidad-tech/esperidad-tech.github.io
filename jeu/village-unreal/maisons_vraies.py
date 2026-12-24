"""Les 37 maisons entières et meublées, passées à la vraie nature : les plantes faites à la main sont remplacées par des vraies,
les lampes, les bougies et les feux sont éteints (la lumière n'entre que par les fenêtres). python3 maisons_vraies.py [Nom ...]
Sortie : vrai/maisons/<Nom>.blend  et  vrai/semis_maisons/<Nom>.npz"""
import sys, os, glob, subprocess, json
V = '/home/claude/village3d/sortie/maisons/'; OUT = '/home/claude/vrai/'; os.makedirs(OUT+'maisons', exist_ok=True); os.makedirs(OUT+'semis_maisons', exist_ok=True)
if len(sys.argv) != 2:
    for f in sys.argv[1:] or sorted(os.path.basename(f)[:-6] for f in glob.glob(V+'*.blend')): r = subprocess.run([sys.executable, __file__, f], capture_output=True, text=True); print(((r.stdout.strip().splitlines() or ['?'])[-1]) if r.returncode == 0 else f+' : '+r.stderr[-600:], flush=True)
    sys.exit()
import bpy, re, math, numpy as np; from mathutils import Vector, Matrix
from vert import composantes, enleve, remplace
nom = sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=V+nom+'.blend'); D = bpy.data; R = np.random.default_rng(sum(map(ord, nom))); U = R.uniform
import dims; LIB = dims.lib(); S = {}
def met(k, x, y, z, haut=None, large=None, ech=None, rz=None, pente=.06, rx=None, ry=None):
    k = dims.COMME.get(k, k); L = LIB[k]; i = int(R.integers(len(L))); n, h, w = L[i]; e = ech if ech else haut/max(h, .01) if haut else large/max(w, .01)
    S.setdefault(k, []).append((x, y, z, R.normal(0, pente) if rx is None else rx, R.normal(0, pente) if ry is None else ry, U(0, 6.2832) if rz is None else rz, e, i))
for o in list(D.objects):
    if o.type == 'LIGHT': D.objects.remove(o)
for c in list(D.collections):
    if c.name.startswith('06 Lum'): D.collections.remove(c)
# --- les flammes : éteintes (on enlève les faces) ; les braises d'un foyer restent, noires
fl_ = 0
LI_ = next(b for b in json.load(open('/home/claude/village3d/sortie/lieux.json')) if b['nom'].replace('’', ' ').replace("'", ' ') == nom.replace("'", ' ')); W_ = (Matrix.Translation((LI_['x'], LI_['y'], LI_['h'])) @ Matrix.Rotation(math.radians(LI_['a']), 4, 'Z')).inverted()
for o in [o for o in D.objects if o.type == 'MESH']:
    m = o.data; ids = {i for i, s in enumerate(m.materials) if s and s.name in ('Feu', 'Rayon')}; mur = o.users_collection[0].name[:2] in ('01', '02')
    if ids:
        f = []
        for p in m.polygons:
            if p.material_index in ids:
                c = W_ @ (o.matrix_world @ p.center)
                if mur and (abs(c.x) > LI_['w']/2-.05 or abs(c.y) > LI_['d']/2-.05): continue          # le verre d'une lanterne accrochée dehors : il reste
                f.append(p.index)
        if f: enleve(m, f); fl_ += len(f)
# --- les plantes
SANS = re.compile(r'bonbon|etal de Basile|guichet|bocaux|cadeau|maquette|voliere|abecedaire|balancoire|perruche|perroquet|chenille|mobile|marionnet|quille|toupie|chou |legume|cagette|panier|corbeille|pomme|poire|fruit|raisin|bocal|bouteille|fiole|tissu|tapis|coussin|robe|manteau|laine|livre|boite|cadre|tableau|jouet|poupee|dragon|peluche|oiseau|plume|chat|pierre|cristal|peinture|carte|drap|rideau|lit|chapeau|costume|echarpe|bobine|fil|soupe|bol|assiette|rideau|tenture|couverture|vitrail|savon|cire|bougie|lanterne|globe|grenouille|crapaud|lezard|serpent|tortue|poisson', re.I)
par = {}
for o in D.objects:
    if o.type == 'MESH': par.setdefault(o.data, []).append(o)
faits = []
PLANTE = re.compile(r'bouquet|fleur|plante|herb|houblon|lierre|rameau|guirlandes?$|couronne|semis|jardin|gerbe|sechoir|sapinet|crochet|gradin|claie|feuilles|effeuill|epis', re.I)
for m, objs in par.items():
    n = objs[0].name.split(' - ', 1)[-1]; noms = [s.name if s else '' for s in m.materials]; ids = [i for i, q in enumerate(noms) if q in ('Mat', 'Feuillage', 'Email')]
    dehors = n in ('murs', 'toit') or ' - ' not in objs[0].name
    if not ids or 'Col' not in m.attributes or (SANS.search(n) and not dehors): continue
    G, ce, ta, fl = composantes(m, ids)
    if len(G) < (5 if dehors else 4) or not (dehors or PLANTE.search(n) or len(G) >= 40): continue
    pend = bool(re.search(r'pend|sech|gerbe|houblon|ail|guirl|suspendu|poutre', n)); toit = 'toit' in n; frais = bool(re.search(r'bouquet|fleur|rambarde|gradin|pot|semis|plante|jardin', n))
    k = remplace(met, U, objs, m, G, ce, ta, fl, ['Lavande', 'P fanes', 'Rameau'] if pend else ['Mousse', 'Herbe rase'] if toit else ['Fleurs roses', 'Rameau', 'P trefle', 'Fougere'] if frais else ['Rameau', 'Rameau', 'P trefle'], .15 if pend else .13, (.16, .28) if pend else (.16, .3), pend); faits.append('%s %d>%d' % (n, len(G), k))
for o in list(D.objects):
    if o.type == 'MESH' and not len(o.data.polygons): D.objects.remove(o)
for n in ('Pierre peinte', 'Paille'):          # dedans, pas de mousse sur le sol ni sur les meubles
    if n in D.materials:
        c_ = D.materials[n].copy(); c_.name = n+' dedans'
        for k in D.collections:
            if k.name[:2] in ('04', '05'):
                for o in k.objects:
                    for i, s in enumerate(o.data.materials):
                        if s and s.name == n: o.data.materials[i] = c_
for k in D.collections:          # les fenêtres en parchemin huilé laissent passer une lumière douce
    if k.name.startswith('01') and 'Papier' in D.materials:
        for o in k.objects:
            for i, s in enumerate(o.data.materials):
                if s and s.name == 'Papier': c_ = D.materials.get('Papier huile') or D.materials['Papier'].copy(); c_.name = 'Papier huile'; o.data.materials[i] = c_
import matieres; matieres.maisons(); matieres.lumieres()
print('AUTRES', [f for f in faits if not PLANTE.search(f)]) if os.environ.get('VOIR') else None
np.savez_compressed(OUT+'semis_maisons/'+nom+'.npz', **{k.replace(' ', '_'):np.array(v, np.float32) for k, v in S.items()})
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=OUT+'maisons/'+nom+'.blend', compress=True)
print('%-24s %4d objets %7d triangles, flammes %d, vraies plantes %d : %s' % (nom, len(D.objects), sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in D.objects if o.type == 'MESH'), fl_, sum(map(len, S.values())), ' ; '.join(faits)[:300]))
