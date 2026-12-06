# Le temple de la phase 2 du Pisteur, modelé et rendu dans Blender (bpy), vu par la caméra exacte de la salle de la phase 1.
#   python3 modele.py apercu    -> rendu/apercu.png (petit, rapide : pour juger le cadrage)
#   python3 modele.py final     -> rendu/temple.exr (l'image, la profondeur, le numéro des objets ; generer.py en fait les fichiers du jeu)
# Tout vient de temple.py (la place et la hauteur de chaque objet). Rien n'est animé ici : le jeu anime les lueurs, les flammes,
# les portes, le rayon d'Elyra, l'aura de Grosbec (Grosbec lui-même est le modèle 3D du jeu).
import bpy, bmesh, math, sys, os, time
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from temple import *

ICI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(ICI, 'rendu'); os.makedirs(OUT, exist_ok=True)
MODE = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
B = lambda x, y, z=0.0: Vector((x, -y, z))      # (la salle -> Blender)

# ---------- les numéros d'objets (la passe « Object Index ») ----------
I_SOL, I_MUR, I_PORTE, I_FLAMME, I_CRISTAL, I_RABAN, I_ELYRA, I_OBJET, I_DEHORS = 1, 2, 3, 4, 5, 6, 7, 8, 9

# ---------- les matières ----------
def principled(nom, base=(0.8, 0.8, 0.8), metal=0.0, rugo=0.4, **k):
    m = bpy.data.materials.new(nom); m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*base, 1); p.inputs['Metallic'].default_value = metal; p.inputs['Roughness'].default_value = rugo
    for cle, v in k.items():
        n = {'transmission': 'Transmission Weight', 'ior': 'IOR', 'emission': 'Emission Color', 'force': 'Emission Strength', 'coat': 'Coat Weight', 'alpha': 'Alpha'}[cle]
        if n in p.inputs: p.inputs[n].default_value = (*v, 1) if isinstance(v, tuple) else v
    return m

def marbre(nom, base=(0.93, 0.915, 0.885), veine=(0.60, 0.60, 0.65), echelle=0.35, rugo=0.2, dalles=None):
    """un marbre blanc veiné ; dalles=(largeur, joint) : des dalles séparées par un joint d'or"""
    m = bpy.data.materials.new(nom); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    p = N.get('Principled BSDF'); p.inputs['Roughness'].default_value = rugo
    tc = N.new('ShaderNodeTexCoord')
    wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = echelle; wv.inputs['Distortion'].default_value = 9.0
    wv.inputs['Detail'].default_value = 6.0; wv.inputs['Detail Scale'].default_value = 1.6
    L.new(tc.outputs['Object'], wv.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.2; nz.inputs['Detail'].default_value = 4.0
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*veine, 1); e[1].position = 0.16; e[1].color = (*base, 1)
    L.new(wv.outputs['Fac'], cr.inputs['Fac'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.12
    L.new(cr.outputs['Color'], mx.inputs['A']); L.new(nz.outputs['Color'], mx.inputs['B'])
    if not dalles:
        L.new(mx.outputs['Result'], p.inputs['Base Color']); return m
    larg, joint = dalles
    br = N.new('ShaderNodeTexBrick'); br.offset = 0.0; br.squash = 1.0
    br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = larg; br.inputs['Row Height'].default_value = larg
    br.inputs['Mortar Size'].default_value = joint; br.inputs['Mortar Smooth'].default_value = 0.0
    br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (0.94, 0.94, 0.96, 1)
    L.new(tc.outputs['Object'], br.inputs['Vector'])
    m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs['Factor'].default_value = 1.0
    L.new(mx.outputs['Result'], m2.inputs['A']); L.new(br.outputs['Color'], m2.inputs['B'])
    L.new(m2.outputs['Result'], p.inputs['Base Color'])
    # le joint d'or : un deuxième BSDF, mélangé par le masque du joint
    out = N.get('Material Output')
    g = N.new('ShaderNodeBsdfPrincipled'); g.inputs['Base Color'].default_value = (1.0, 0.70, 0.28, 1); g.inputs['Metallic'].default_value = 1.0; g.inputs['Roughness'].default_value = 0.3
    ms = N.new('ShaderNodeMixShader'); L.new(br.outputs['Fac'], ms.inputs['Fac']); L.new(p.outputs['BSDF'], ms.inputs[1]); L.new(g.outputs['BSDF'], ms.inputs[2])
    L.new(ms.outputs['Shader'], out.inputs['Surface'])
    return m

def emission(nom, coul, force):
    m = bpy.data.materials.new(nom); m.use_nodes = True; N = m.node_tree.nodes
    for n in list(N): N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*coul, 1); e.inputs['Strength'].default_value = force
    o = N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs['Emission'], o.inputs['Surface']); return m

def degrade_ciel(nom):
    """le dehors, par la grande porte : la nuit, et la lueur rouge-orangé de la bataille en bas"""
    m = bpy.data.materials.new(nom); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].position = 0.0; e[0].color = (1.0, 0.36, 0.08, 1); e[1].position = 0.55; e[1].color = (0.03, 0.04, 0.12, 1)
    L.new(sp.outputs['Z'], cr.inputs['Fac'])
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 3.0; L.new(cr.outputs['Color'], em.inputs['Color'])
    o = N.new('ShaderNodeOutputMaterial'); L.new(em.outputs['Emission'], o.inputs['Surface']); return m

M = dict(
  sol=marbre('sol', base=(0.86, 0.85, 0.83), dalles=(2.4, 0.012), echelle=0.22, rugo=0.2),
  mur=marbre('mur', echelle=0.3, rugo=0.3),
  marbre=marbre('marbre', echelle=0.6, rugo=0.22),
  marbre_ombre=marbre('marbre_ombre', base=(0.80, 0.79, 0.78), echelle=0.6, rugo=0.3),
  or_=principled('or', (1.0, 0.70, 0.28), 1.0, 0.26),
  or_mat=principled('or_mat', (0.92, 0.66, 0.30), 1.0, 0.45),
  bois=principled('bois', (0.20, 0.10, 0.05), 0.0, 0.45),
  cristal=principled('cristal', (0.80, 0.74, 1.0), 0.0, 0.05, transmission=1.0, ior=1.38, emission=(0.45, 0.32, 1.0), force=0.25),
  cristal_coeur=emission('cristal_coeur', (0.55, 0.36, 1.0), 3.0),
  raban=principled('raban', (0.012, 0.010, 0.018), 0.0, 0.35),
  oeil=emission('oeil', (1.0, 0.08, 0.04), 30.0),
  elyra=principled('elyra', (1.0, 0.70, 0.30), 0.0, 0.2, transmission=0.15, ior=1.3, emission=(1.0, 0.55, 0.14), force=1.1),
  elyra_or=emission('elyra_or', (1.0, 0.72, 0.28), 4.0),
  flamme=emission('flamme', (1.0, 0.52, 0.12), 25.0),
  flamme_coeur=emission('flamme_coeur', (1.0, 0.86, 0.5), 40.0),
  lant_or=emission('lant_or', (1.0, 0.78, 0.30), 14.0),
  lant_rouge=emission('lant_rouge', (1.0, 0.14, 0.06), 14.0),
  console=principled('console', (0.55, 0.95, 1.0), 0.0, 0.08, transmission=0.7, emission=(0.35, 0.9, 1.0), force=2.2),
  socle_console=emission('socle_console', (0.35, 0.9, 1.0), 4.0),
  vitre=emission('vitre', (0.08, 0.13, 0.32), 0.7),
  gemme=emission('gemme', (0.75, 0.30, 0.25), 1.2),
  dehors_sol=principled('dehors_sol', (0.25, 0.20, 0.22), 0.0, 0.6),
  ciel=degrade_ciel('ciel'),
  feuille=principled('feuille', (0.12, 0.30, 0.10), 0.0, 0.5),
  fleur=principled('fleur', (0.98, 0.95, 0.92), 0.0, 0.5),
)

# ---------- les formes ----------
def lier(o, mat, idx):
    sc.collection.objects.link(o)
    if mat: o.data.materials.append(mat)
    o.pass_index = idx; return o
def boite(x0, x1, y0, y1, z0, z1, mat, idx=I_OBJET, nom='boite'):
    me = bpy.data.meshes.new(nom); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nom, me); o.location = B((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); o.scale = (x1 - x0, y1 - y0, z1 - z0)
    return lier(o, mat, idx)
def cyl(x, y, z0, z1, r0, r1=None, mat=None, idx=I_OBJET, n=32, nom='cyl', lisse=True):
    r1 = r0 if r1 is None else r1
    me = bpy.data.meshes.new(nom); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r0, radius2=r1, depth=z1 - z0)
    bm.to_mesh(me); bm.free()
    if lisse:
        for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    o = bpy.data.objects.new(nom, me); o.location = B(x, y, (z0 + z1) / 2)
    return lier(o, mat, idx)
def sphere(x, y, z, r, mat, idx=I_OBJET, ech=(1, 1, 1), nom='sph', n=24):
    me = bpy.data.meshes.new(nom); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2, radius=r); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(nom, me); o.location = B(x, y, z); o.scale = ech
    return lier(o, mat, idx)
def tige(a, b, r, mat, idx=I_OBJET, n=16, r2=None, nom='tige'):
    """un cylindre de a à b (points de la salle, z compris)"""
    A, Bv = B(*a), B(*b); d = Bv - A; L = d.length
    me = bpy.data.meshes.new(nom); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=L); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    o = bpy.data.objects.new(nom, me); o.location = (A + Bv) / 2
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return lier(o, mat, idx)
def anneau(x, y, z, R, r, mat, idx=I_OBJET, nom='anneau', ech=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=10, location=B(x, y, z))
    o = bpy.context.object; o.name = nom; o.scale = ech; o.data.materials.append(mat); o.pass_index = idx
    for p in o.data.polygons: p.use_smooth = True
    return o
def prisme(x, y, z0, z1, r, pointe, mat, idx, n=6, incl=(0, 0), rot=0.0, nom='prisme'):
    """un cristal : un prisme à n côtés, pointu en haut"""
    me = bpy.data.meshes.new(nom); bm = bmesh.new(); vs = []
    for k in range(n):
        a = rot + k / n * math.tau; vs.append((r * math.cos(a), r * math.sin(a)))
    bas = [bm.verts.new((vx * 0.92, vy * 0.92, 0)) for vx, vy in vs]
    haut = [bm.verts.new((vx, vy, z1 - z0)) for vx, vy in vs]
    tip = bm.verts.new((0, 0, z1 - z0 + pointe))
    bm.faces.new(bas[::-1])
    for k in range(n):
        bm.faces.new((bas[k], bas[(k + 1) % n], haut[(k + 1) % n], haut[k])); bm.faces.new((haut[k], haut[(k + 1) % n], tip))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nom, me); o.location = B(x, y, z0); o.rotation_euler = (incl[0], incl[1], 0)
    return lier(o, mat, idx)
def lampe(x, y, z, coul, W_, r=0.15, nom='lampe'):
    l = bpy.data.lights.new(nom, 'POINT'); l.color = coul; l.energy = W_; l.shadow_soft_size = r
    o = bpy.data.objects.new(nom, l); o.location = B(x, y, z); sc.collection.objects.link(o); return o
def aire(x, y, z, coul, W_, sx, sy, rot, nom='aire'):
    l = bpy.data.lights.new(nom, 'AREA'); l.color = coul; l.energy = W_; l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy
    o = bpy.data.objects.new(nom, l); o.location = B(x, y, z); o.rotation_euler = rot; sc.collection.objects.link(o); return o

S = SALLE; X0, X1 = S['x0'], S['x1']; EP = MUR_EP; HM = 14.0

# ---------- le sol, et sa rosace d'or autour du cristal ----------
boite(X0 - 6, X1 + 6, -1.2, 27, -0.2, 0.0, M['sol'], I_SOL, 'sol')
C = CRISTAL
for R in (1.95, 3.35, 3.65):
    anneau(C['x'], C['y'], 0.0, R, 0.05, M['or_'], I_SOL, 'rosace', (1, 1, 0.15))
for k in range(16):
    a = k / 16 * math.tau; x0r, y0r = C['x'] + math.cos(a) * 1.95, C['y'] + math.sin(a) * 1.95
    tige((x0r, y0r, 0.004), (C['x'] + math.cos(a) * 3.3, C['y'] + math.sin(a) * 3.3, 0.004), 0.035, M['or_'], I_SOL, 6, nom='rayon')
# une bande d'or le long des murs (la bordure du dallage)
for (a, b, c, d) in [(X0 + 0.25, X1 - 0.25, 0.25, 0.33), (X0 + 0.25, X0 + 0.33, 0.25, 26), (X1 - 0.33, X1 - 0.25, 0.25, 26)]:
    boite(a, b, c, d, 0.0, 0.006, M['or_'], I_SOL, 'bordure')

# ---------- les murs ----------
GP = GROSBEC['porte']
ouvertures = [(GP[0], GP[1], 9.5)] + [(p['x'] - p['larg'] / 2, p['x'] + p['larg'] / 2, p['haut']) for p in PORTES]
ouvertures.sort()
xs = [X0 - EP]
for (a, b, h_) in ouvertures:
    boite(xs[-1], a, -EP, 0.0, 0.0, HM, M['mur'], I_MUR, 'fond'); boite(a, b, -EP, 0.0, h_, HM, M['mur'], I_MUR, 'linteau'); xs.append(b)
boite(xs[-1], X1 + EP, -EP, 0.0, 0.0, HM, M['mur'], I_MUR, 'fond')
boite(X0 - EP, X0, -EP, 27, 0.0, HM, M['mur'], I_MUR, 'mur_g'); boite(X1, X1 + EP, -EP, 27, 0.0, HM, M['mur'], I_MUR, 'mur_d')
# les plinthes et les bandes d'or (le fond, les côtés)
def bande(z0, z1, ep=0.07, mat=M['or_']):
    for (a, b, h_) in [(X0 - EP, ouvertures[0][0], 0)] + [(ouvertures[i][1], ouvertures[i + 1][0], 0) for i in range(len(ouvertures) - 1)] + [(ouvertures[-1][1], X1 + EP, 0)]:
        boite(a, b, 0.0, ep, z0, z1, mat, I_MUR, 'bande')
    boite(X0, X0 + ep, 0.0, 27, z0, z1, mat, I_MUR, 'bande'); boite(X1 - ep, X1, 0.0, 27, z0, z1, mat, I_MUR, 'bande')
bande(0.0, 0.32, 0.09, M['marbre_ombre']); bande(0.32, 0.38, 0.11); bande(1.25, 1.32, 0.06); bande(6.0, 6.25, 0.12)
# les pilastres du fond et des côtés, chapiteaux d'or
for x in [X0 + 1.4, 8.9, 10.9, GP[0] - 0.45, GP[1] + 0.45, 20.9, 22.9, X1 - 1.4]:
    boite(x - 0.42, x + 0.42, 0.0, 0.28, 0.0, HM, M['marbre'], I_MUR, 'pilastre'); boite(x - 0.52, x + 0.52, 0.0, 0.36, 0.0, 0.42, M['or_mat'], I_MUR, 'base')
    boite(x - 0.52, x + 0.52, 0.0, 0.36, 5.7, 6.05, M['or_'], I_MUR, 'chapiteau')
for y in [4.0, 9.0, 14.0, 19.0, 24.0]:
    for (a, b) in [(X0, X0 + 0.28), (X1 - 0.28, X1)]:
        boite(a, b, y - 0.42, y + 0.42, 0.0, HM, M['marbre'], I_MUR, 'pilastre')
# les grandes fenêtres des côtés (la nuit, bleue), cadres d'or
for y in [6.5, 11.5, 16.5, 21.5]:
    for (a, b, c) in [(X0 - 0.02, X0 + 0.02, X0 + 0.1), (X1 - 0.02, X1 + 0.02, X1 - 0.1)]:
        boite(a, b, y - 1.25, y + 1.25, 2.2, 11.0, M['vitre'], I_MUR, 'fenetre')
        for (yy0, yy1) in [(y - 1.4, y - 1.25), (y + 1.25, y + 1.4)]: boite(min(a, c), max(b, c), yy0, yy1, 2.1, 11.0, M['or_'], I_MUR, 'cadre')
        boite(min(a, c), max(b, c), y - 1.4, y + 1.4, 2.05, 2.2, M['or_'], I_MUR, 'cadre')
# les panneaux encadrés d'or, entre les pilastres du fond
for (a, b) in [(X0 + 2.0, 3.0), (6.6, 8.3), (11.5, GP[0] - 1.0), (GP[1] + 1.0, 20.3), (23.5, 25.2), (28.8, X1 - 2.0)]:
    if b - a < 0.8: continue
    boite(a, b, 0.0, 0.05, 1.8, 5.2, M['marbre_ombre'], I_MUR, 'panneau')
    for (z0, z1) in [(1.75, 1.82), (5.18, 5.25)]: boite(a - 0.05, b + 0.05, 0.0, 0.07, z0, z1, M['or_'], I_MUR, 'cadre')
    for xx in (a - 0.05, b - 0.02): boite(xx, xx + 0.07, 0.0, 0.07, 1.75, 5.25, M['or_'], I_MUR, 'cadre')
# les appliques dorées (une coupe et une flamme)
for (x, y, cote) in [(X0 + 1.4, 0.3, 'f'), (9.9, 0.3, 'f'), (21.9, 0.3, 'f'), (X1 - 1.4, 0.3, 'f'), (X0 + 0.3, 9.0, 'g'), (X0 + 0.3, 19.0, 'g'), (X1 - 0.3, 9.0, 'd'), (X1 - 0.3, 19.0, 'd')]:
    cyl(x, y, 3.1, 3.4, 0.08, 0.22, M['or_'], I_MUR, 16, 'applique'); sphere(x, y, 3.5, 0.08, M['flamme_coeur'], I_MUR, (1, 1, 1.6))
    lampe(x + (0.35 if cote == 'g' else -0.35 if cote == 'd' else 0), y + (0.4 if cote == 'f' else 0), 3.6, (1.0, 0.72, 0.42), 90, 0.2, 'applique')

# ---------- la grande porte (Grosbec s'y tient, de dos) : dehors, la nuit et la lueur de la bataille ----------
for x in (GP[0], GP[1]):
    boite(x - 0.35, x + 0.35, -EP - 0.1, 0.25, 0.0, 9.5, M['or_mat'], I_MUR, 'jambage')
boite(GP[0] - 0.4, GP[1] + 0.4, -EP - 0.2, 0.2, -0.02, 0.06, M['or_'], I_SOL, 'seuil')
boite(GP[0] - 10, GP[1] + 10, -40, -EP, -0.3, -0.25, M['dehors_sol'], I_DEHORS, 'dehors')
fond_ciel = boite(GP[0] - 25, GP[1] + 25, -26, -25.5, -1, 18, M['ciel'], I_DEHORS, 'ciel')
aire(15.9, -2.2, 3.2, (1.0, 0.42, 0.14), 2600, 6.0, 7.0, (math.radians(-90), 0, 0), 'bataille')   # (la lumière du dehors entre par la porte)

# ---------- les deux portes des gardes : un battant de bois sombre cerclé d'or, une gemme au-dessus ----------
for p in PORTES:
    a, b = p['x'] - p['larg'] / 2, p['x'] + p['larg'] / 2
    boite(a, b, -0.75, -0.6, 0.0, p['haut'], M['bois'], I_PORTE, 'battant')
    for xx in (a + 0.2, p['x'] - 0.04, b - 0.28): boite(xx, xx + 0.08, -0.62, -0.55, 0.1, p['haut'] - 0.1, M['or_mat'], I_PORTE, 'ferrure')
    for zz in (1.2, 3.4): boite(a + 0.1, b - 0.1, -0.62, -0.55, zz, zz + 0.1, M['or_mat'], I_PORTE, 'ferrure')
    for xx in (a - 0.32, b): boite(xx, xx + 0.32, -EP, 0.18, 0.0, p['haut'] + 0.3, M['or_mat'], I_MUR, 'chambranle')
    boite(a - 0.32, b + 0.32, -EP, 0.18, p['haut'], p['haut'] + 0.45, M['or_'], I_MUR, 'linteau_or')
    sphere(p['x'], 0.25, p['haut'] + 0.22, 0.2, M['gemme'], I_MUR, (1, 0.5, 1.3), 'gemme')   # (la gemme sur le linteau : là où le jeu allume l'œil rouge des renforts, 353 points au-dessus du bas de la porte)

# ---------- les colonnes ----------
for o in OBJETS:
    k, f = o['k'], o['forme']
    if k == 'pilier':
        _, x, y, r = f
        boite(x - 0.8, x + 0.8, y - 0.8, y + 0.8, 0.0, 0.32, M['marbre'], I_OBJET, 'plinthe')
        cyl(x, y, 0.32, 0.55, 0.78, 0.66, M['or_'], I_OBJET, 48, 'base')
        cyl(x, y, 0.55, o['h'], r, r * 0.9, M['marbre'], I_OBJET, 32, 'fut')
        for z in (2.2, 5.0): cyl(x, y, z, z + 0.12, r + 0.04, mat=M['or_'], idx=I_OBJET, n=48, nom='anneau')
    elif k == 'statue':
        _, x0, x1, y0, y1 = f; x, y = (x0 + x1) / 2, (y0 + y1) / 2
        boite(x0, x1, y0, y1, 0.0, 1.15, M['marbre'], I_OBJET, 'socle'); boite(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, 1.1, 1.22, M['or_'], I_OBJET, 'socle_or')
        cyl(x, y, 1.22, 2.6, 0.62, 0.24, M['marbre'], I_OBJET, 32, 'robe')                   # (une gardienne de marbre, une orbe d'or levée)
        cyl(x, y, 2.6, 3.05, 0.24, 0.2, M['marbre'], I_OBJET, 24, 'buste'); sphere(x, y, 3.2, 0.17, M['marbre'], I_OBJET)
        tige((x + 0.2, y, 2.95), (x + 0.45, y + 0.05, 3.45), 0.06, M['marbre']); sphere(x + 0.5, y + 0.05, 3.62, 0.17, M['or_'], I_OBJET)
        tige((x - 0.2, y, 2.95), (x - 0.35, y + 0.1, 2.45), 0.06, M['marbre'])
    elif k == 'pan':
        _, x0, x1, y0, y1 = f
        boite(x0, x1, y0, y1, 0.0, o['h'] - 0.2, M['marbre'], I_OBJET, 'paravent')
        boite(x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06, o['h'] - 0.25, o['h'], M['or_'], I_OBJET, 'paravent_or')
        boite(x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06, 0.0, 0.25, M['or_mat'], I_OBJET, 'paravent_pied')
        for k2 in range(5):   # des motifs d'or (des losanges) sur la face qui nous regarde
            cx_ = x0 + (k2 + 0.5) * (x1 - x0) / 5
            for (dz, dx) in [(0.0, 0.18), (0.32, 0.0), (-0.32, 0.0)]:
                pass
            boite(cx_ - 0.05, cx_ + 0.05, y1, y1 + 0.03, 0.55, o['h'] - 0.55, M['or_'], I_OBJET, 'filet')
        boite(x0 + 0.15, x1 - 0.15, y1, y1 + 0.03, 1.4, 1.5, M['or_'], I_OBJET, 'filet')
    elif k == 'banc':
        _, x0, x1, y0, y1 = f
        boite(x0, x1, y0, y1, 0.38, o['h'], M['marbre'], I_OBJET, 'banc')
        for xx in (x0 + 0.25, x1 - 0.45): boite(xx, xx + 0.2, y0 + 0.08, y1 - 0.08, 0.0, 0.38, M['or_mat'], I_OBJET, 'pied')
    elif k == 'vasque':
        _, x, y, r = f
        cyl(x, y, 0.0, 0.22, r * 0.6, r * 0.5, M['or_mat'], I_OBJET, 32, 'pied'); cyl(x, y, 0.22, 0.75, r * 0.55, r, M['marbre'], I_OBJET, 32, 'vasque')
        cyl(x, y, 0.72, 0.8, r + 0.03, mat=M['or_'], idx=I_OBJET, n=40, nom='levre')
        for k2 in range(9):   # des fleurs blanches, des feuilles
            a = k2 / 9 * math.tau; rr = r * (0.25 + 0.5 * (k2 % 3) / 2)
            sphere(x + math.cos(a) * rr, y + math.sin(a) * rr, 0.86 + 0.05 * (k2 % 2), 0.16, M['feuille'] if k2 % 3 == 0 else M['fleur'], I_OBJET, (1, 1, 0.7))
    elif k == 'brasero':
        _, x, y, r = f
        cyl(x, y, 0.0, 0.15, 0.36, 0.3, M['or_mat'], I_OBJET, 24, 'pied'); cyl(x, y, 0.15, 1.15, 0.07, 0.06, M['or_'], I_OBJET, 16, 'tige')
        cyl(x, y, 1.15, 1.45, 0.16, r, M['or_'], I_OBJET, 32, 'coupe')
        cyl(x, y, 1.4, 1.75, r * 0.85, 0.02, M['flamme'], I_FLAMME, 20, 'flamme'); cyl(x, y, 1.4, 1.62, r * 0.5, 0.02, M['flamme_coeur'], I_FLAMME, 16, 'flamme_c')
        lampe(x, y, 2.0, (1.0, 0.55, 0.22), 420, 0.25, 'brasero')
    elif k == 'console':
        _, x0, x1, y0, y1 = f; y = (y0 + y1) / 2
        boite(x0, x1, y0, y1, 0.0, 0.95, M['marbre'], I_OBJET, 'console'); boite(x0 - 0.03, x1 + 0.05, y0 - 0.05, y1 + 0.05, 0.9, 1.0, M['or_'], I_OBJET, 'console_or')
        pl = boite(x1 - 0.85, x1 + 0.05, y0 + 0.1, y1 - 0.1, 1.0, 1.08, M['console'], I_OBJET, 'plaque'); pl.rotation_euler = (0, math.radians(-18), 0)
        boite(X0, X0 + 0.06, y - 1.2, y + 1.2, 1.6, 3.4, M['or_mat'], I_OBJET, 'tableau')   # (au mur : trois creux, où les symboles viennent s'allumer)
        boite(X0 + 0.05, X0 + 0.09, y - 1.08, y + 1.08, 1.72, 3.28, M['marbre_ombre'], I_OBJET, 'tableau_fond')
        for k2 in range(3): sphere(X0 + 0.1, y - 0.7 + k2 * 0.7, 2.5, 0.2, M['socle_console'], I_OBJET, (0.4, 1, 1), 'creux')
        lampe(x1 + 0.6, y, 1.6, (0.4, 0.9, 1.0), 120, 0.2, 'console')
    elif k == 'lanterne':
        _, x, y, r = f; rouge = 'rouge' in o['nom']
        cyl(x, y, 0.0, 0.25, r, r * 0.85, M['marbre'], I_OBJET, 32, 'socle'); cyl(x, y, 0.25, 1.75, 0.09, 0.07, M['or_'], I_OBJET, 16, 'mat')
        cyl(x, y, 1.75, 1.85, 0.3, mat=M['or_'], idx=I_OBJET, n=24, nom='porte_lanterne')
        cyl(x, y, 1.85, 2.55, 0.32, 0.36, M['lant_rouge'] if rouge else M['lant_or'], I_OBJET, 8, 'verre', lisse=False)
        for k2 in range(8):
            a = k2 / 8 * math.tau; tige((x + math.cos(a) * 0.35, y + math.sin(a) * 0.35, 1.85), (x + math.cos(a) * 0.38, y + math.sin(a) * 0.38, 2.55), 0.03, M['or_'], I_OBJET, 6)
        cyl(x, y, 2.55, 2.85, 0.44, 0.05, M['or_'], I_OBJET, 8, 'toit', lisse=False)
        lampe(x, y, 2.1, (1.0, 0.2, 0.1) if rouge else (1.0, 0.75, 0.35), 160, 0.2, 'lanterne')
    elif k == 'balustrade':
        _, x0, x1, y0, y1 = f
        boite(x0, x1, y0, y1, 0.0, 0.14, M['marbre'], I_OBJET, 'bal_pied'); boite(x0 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03, o['h'] - 0.12, o['h'], M['or_'], I_OBJET, 'bal_main')
        long_x = x1 - x0 > y1 - y0; L_ = (x1 - x0) if long_x else (y1 - y0); n = int(L_ / 0.34)
        for k2 in range(n):
            t = (k2 + 0.5) / n
            bx, by = (x0 + t * (x1 - x0), (y0 + y1) / 2) if long_x else ((x0 + x1) / 2, y0 + t * (y1 - y0))
            cyl(bx, by, 0.14, o['h'] - 0.12, 0.08, 0.06, M['marbre'], I_OBJET, 12, 'balustre')
# l'abri du Pisteur : une petite rosace d'or au sol
for R in (0.6, 1.0): anneau(NICHE['depart'][0], NICHE['depart'][1], 0.0, R, 0.04, M['or_'], I_SOL, 'rosace_abri', (1, 1, 0.15))

# ---------- le cristal de Raban : son socle, ses éclats, Raban dedans ----------
cx_, cy_ = C['x'], C['y']
cyl(cx_, cy_, 0.0, 0.32, C['r'] + 0.05, C['r'], M['marbre'], I_CRISTAL, 8, 'socle', lisse=False)
cyl(cx_, cy_, 0.32, 0.42, C['r'] - 0.05, C['r'] - 0.15, M['or_'], I_CRISTAL, 8, 'socle_or', lisse=False)
cyl(cx_, cy_, 0.42, 0.62, C['r'] - 0.25, C['r'] - 0.35, M['marbre'], I_CRISTAL, 8, 'socle2', lisse=False)
prisme(cx_, cy_, 0.55, 3.6, 1.15, 1.0, M['cristal'], I_CRISTAL, 6, rot=0.3, nom='cristal')
prisme(cx_ - 0.95, cy_ - 0.35, 0.5, 2.2, 0.42, 0.6, M['cristal'], I_CRISTAL, 6, incl=(0.15, -0.35), rot=0.1, nom='eclat')
prisme(cx_ - 0.35, cy_ + 0.85, 0.5, 1.6, 0.34, 0.45, M['cristal'], I_CRISTAL, 5, incl=(0.4, -0.1), rot=0.5, nom='eclat')
prisme(cx_ + 0.75, cy_ - 0.75, 0.5, 2.6, 0.38, 0.55, M['cristal'], I_CRISTAL, 6, incl=(-0.25, 0.25), rot=0.2, nom='eclat')
cyl(cx_, cy_ - 0.35, 0.8, 3.4, 0.42, 0.3, M['cristal_coeur'], I_CRISTAL, 12, 'coeur')   # (la lumière violette dans le dos de Raban)
# Raban : une silhouette noire, recroquevillée, ses ailes de corbeau repliées ; deux yeux rouges
sphere(cx_, cy_ + 0.1, 1.85, 0.5, M['raban'], I_RABAN, (0.9, 0.7, 1.2), 'raban_corps')
sphere(cx_, cy_ + 0.25, 2.62, 0.26, M['raban'], I_RABAN, (1, 1, 1.05), 'raban_tete')
bec = cyl(cx_, cy_ + 0.55, 2.5, 2.54, 0.1, 0.01, M['raban'], I_RABAN, 12, 'raban_bec'); bec.rotation_euler = (math.radians(-100), 0, 0); bec.scale = (1, 1, 9)
for s_ in (-1, 1):
    a = sphere(cx_ + s_ * 0.42, cy_ + 0.05, 1.95, 0.5, M['raban'], I_RABAN, (0.35, 0.8, 1.45), 'raban_aile'); a.rotation_euler = (0, s_ * 0.25, 0)
    sphere(cx_ + s_ * 0.1, cy_ + 0.47, 2.67, 0.035, M['oeil'], I_RABAN, (1, 1, 0.7), 'oeil')
lampe(cx_, cy_ - 0.7, 2.4, (0.6, 0.4, 1.0), 800, 0.6, 'cristal')
lampe(cx_, cy_ + 2.4, 4.4, (0.7, 0.6, 1.0), 260, 1.0, 'cristal_devant')

# ---------- Elyra : un être de cristal doré, tournée vers le cristal, les mains posées sur lui ----------
ex, ey = ELYRA['x'], ELYRA['y']; zb = 0.3; K = 1.18   # (elle flotte un peu ; 1,18 fois une taille de femme : elle est une gardienne, plus grande que nature)
def ZE(z): return zb + z * K
cyl(ex, ey, ZE(0.0), ZE(1.0), 0.66 * K, 0.16 * K, M['elyra'], I_ELYRA, 48, 'robe')
cyl(ex + 0.05, ey, ZE(0.0), ZE(0.6), 0.74 * K, 0.4 * K, M['elyra_or'], I_ELYRA, 48, 'traine').scale = (1.0, 1.0, 1.0)
cyl(ex, ey, ZE(1.0), ZE(1.46), 0.16 * K, 0.23 * K, M['elyra'], I_ELYRA, 24, 'buste')
cyl(ex, ey, ZE(1.46), ZE(1.6), 0.06 * K, mat=M['elyra'], idx=I_ELYRA, n=12, nom='cou')
sphere(ex, ey, ZE(1.74), 0.14 * K, M['elyra'], I_ELYRA, (0.95, 1, 1.12), 'tete')
tige((ex + 0.08, ey, ZE(1.8)), (ex + 0.42, ey + 0.05, ZE(0.75)), 0.15 * K, M['elyra_or'], I_ELYRA, 16, r2=0.05, nom='cheveux')
anneau(ex, ey, ZE(1.86), 0.14 * K, 0.025, M['elyra_or'], I_ELYRA, 'diademe')
for s_ in (-1, 1):   # les bras tendus vers le cristal (vers la gauche), les mains sur ses faces
    ep = (ex - 0.02, ey + s_ * 0.22 * K, ZE(1.42)); co = (ex - 0.5, ey + s_ * 0.34, ZE(1.36)); ma = (ex - 0.98, ey + s_ * 0.26, ZE(1.55))
    tige(ep, co, 0.065 * K, M['elyra'], I_ELYRA, 10); tige(co, ma, 0.055 * K, M['elyra'], I_ELYRA, 10); sphere(*ma, 0.075 * K, M['elyra_or'], I_ELYRA)
    tige(ma, (CRISTAL['x'] + 0.6, CRISTAL['y'] + s_ * 0.2, ZE(1.6)), 0.03, M['elyra_or'], I_ELYRA, 8, nom='fil_de_lumiere')   # (la lumière qu'elle verse dans le cristal)
anneau(ex, ey, 0.05, 0.7, 0.05, M['elyra_or'], I_ELYRA, 'halo_sol', (1, 1, 0.3))
lampe(ex + 1.2, ey + 1.6, 2.2, (1.0, 0.74, 0.35), 220, 0.3, 'elyra')
lampe(ex - 0.6, ey, 1.6, (1.0, 0.85, 0.5), 140, 0.2, 'mains')

# ---------- la lumière générale : la lune par une ouverture du toit, très douce ; un ciel de nuit ----------
aire(15.9, 11.0, 24.0, (0.78, 0.84, 1.0), 2600, 30.0, 22.0, (0, 0, 0), 'lune')
aire(15.9, 40.0, 14.0, (0.75, 0.80, 1.0), 900, 30.0, 10.0, (math.radians(70), 0, 0), 'face')   # (de notre côté : les faces tournées vers nous ne sont pas noires)
w = bpy.data.worlds.new('nuit'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (0.02, 0.025, 0.05, 1); bg.inputs['Strength'].default_value = 1.0

# ---------- la caméra : celle de la peinture de la phase 1 ----------
cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36.0; cam.lens = F / W * 36.0
cam.shift_x = (W / 2 - CX) / W; cam.shift_y = -(H / 2 - CY) / W
co.location = B(XOFF, DMAX, CH); co.rotation_euler = (math.pi / 2, 0, 0); cam.clip_start = 1.0; cam.clip_end = 300.0

# ---------- le rendu ----------
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 8; sc.cycles.transparent_max_bounces = 8
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.blur_glossy = 1.0
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = float(os.environ.get('EXPO', '0.0'))
ech = {'apercu': 0.25, 'final': 1.0, 'moitie': 0.5, 'essai': 0.25, 'masques': 1.0}[MODE]
sc.render.resolution_x = round(W * ech); sc.render.resolution_y = round(H * ech); sc.render.resolution_percentage = 100
sc.cycles.samples = {'apercu': 24, 'final': 40, 'moitie': 48, 'essai': 8, 'masques': 1}[MODE]
sc.render.threads_mode = 'AUTO'
vl = sc.view_layers[0]; vl.use_pass_z = True; vl.use_pass_object_index = True
if MODE == 'apercu':
    sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(OUT, 'apercu.png')
else:
    sc.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; sc.render.image_settings.exr_codec = 'ZIP'
    sc.render.filepath = os.path.join(OUT, 'temple-%s.exr' % MODE)
if MODE == 'masques':
    # (6 déc., 17 h : la salle peinte par Higgsfield remplace l'image ; ici, seulement la profondeur et UN numéro par objet de temple.OBJETS
    #  (100 + son rang), puis la même salle sans ces objets (« la coquille ») : generer_peinture.py recale chaque objet sur la peinture)
    sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.render.filter_size = 0.01
    rang = {o['nom']: i for i, o in enumerate(OBJETS)}
    def dedans(f, x, y, m):
        if f[0] == 'rond': return math.hypot(x - f[1], y - f[2]) < f[3] + m
        return f[1] - m < x < f[2] + m and f[3] - m < y < f[4] + m
    for ob in sc.objects:
        if ob.type != 'MESH': continue
        if ob.pass_index in (I_CRISTAL, I_RABAN): ob.pass_index = 100 + rang['cristal']; continue
        if ob.pass_index == I_ELYRA: ob.pass_index = 100 + rang['elyra']; continue
        if ob.pass_index not in (I_OBJET, I_FLAMME): continue
        c = sum((ob.matrix_world @ Vector(v) for v in ob.bound_box), Vector()) / 8; x, y = c.x, -c.y
        best = None
        for i, o in enumerate(OBJETS):
            if o['k'] in ('cristal', 'elyra'): continue
            if dedans(o['forme'], x, y, 0.45):
                f = o['forme']; d = math.hypot(x - f[1], y - f[2]) if f[0] == 'rond' else math.hypot(x - (f[1] + f[2]) / 2, y - (f[3] + f[4]) / 2)
                if best is None or d < best[0]: best = (d, i)
        if best: ob.pass_index = 100 + best[1]
    sc.render.filepath = os.path.join(OUT, 'temple-masques.exr')
    t0 = time.time(); bpy.ops.render.render(write_still=True); print('rendu masques', round(time.time() - t0, 1), 's')
    for ob in sc.objects:
        if ob.type == 'MESH' and ob.pass_index >= 100: ob.hide_render = True
    sc.render.filepath = os.path.join(OUT, 'temple-coquille.exr')
    t0 = time.time(); bpy.ops.render.render(write_still=True); print('rendu coquille', round(time.time() - t0, 1), 's')
    sys.exit(0)
t0 = time.time(); bpy.ops.render.render(write_still=True); print('rendu', MODE, round(time.time() - t0, 1), 's')
if MODE not in ('apercu', 'masques'):   # (l'image telle qu'on la voit — avec la transformation des couleurs — en plus des passes brutes de l'EXR)
    im = bpy.data.images['Render Result']; st = sc.render.image_settings
    st.media_type = 'IMAGE'; st.file_format = 'PNG'; st.color_depth = '8'; st.color_mode = 'RGB'
    im.save_render(os.path.join(OUT, 'temple-%s.png' % MODE), scene=sc); print('image enregistrée')
