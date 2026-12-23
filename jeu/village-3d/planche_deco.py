"""Regarder les objets de décoration, seuls. python3 planche_deco.py sol|mur|arbre"""
import sys, math; sys.path.insert(0, '/home/claude/village3d')
import bpy; from mathutils import Matrix, Vector
from formes import Forme; import objets as O, deco as D
T, R = Matrix.Translation, Matrix.Rotation
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; co = bpy.data.collections.new('x'); sc.collection.children.link(co); quel = sys.argv[1]; F = Forme('essai'); F.peint = True
def pose(f, x, y, z=0, a=0, *p, **k):
    with F.dans(T((x, y, z)) @ R(math.radians(a), 4, 'Z')): return f(F, *p, **k)
if quel == 'sol':
    pose(D.tapis_rond, -2.3, 1.2, 0, 0, .8); pose(D.tapis_tisse, -.8, 1.2, 0, 0, .9, 1.6); pose(D.tapis_tisse, .3, 1.2, 0, 0, .9, 1.6, 'fleurs', ('sauge', 'rouge_', 'creme', 'jaune')); pose(D.tapis_tisse, 1.4, 1.2, 0, 0, .9, 1.6, 'rayures'); pose(D.peau, 2.8, 1.1, 0, 20, 1.5, 1.0, 'brun'); pose(D.peau, 1.9, -.9, 0, 80, 1.6, 1.1, 'creme', 'creme', 'brun'); pose(D.peau, .1, -.9, 0, 100, 1.2, .8, 'creme', 'racine')
    pose(D.balais, -2.6, -.6); pose(D.lessive, -1.9, -.8); pose(D.caisse_bocaux, -1.3, -.4); [pose(D.bocal_vide, -1.5+.17*i, -.9, 0, 0, .06, .17+.03*i, i == 1, (None, None, 'rouge_', 'lavande')[i]) for i in range(4)]; cam = ((0, -4.4, 3.2), (0, .3, .2), 26)
if quel == 'mur':
    with F.dans(T((0, 1.88, 0))), F.obj('#enduit'): F.bloc((-1.6, 0, 1.4), (3.2, .024, 2.8), 'Enduit', .001, ton=O.C['#b5654a']); F.bloc((1.6, 0, 1.4), (3.2, .024, 2.8), 'Enduit', .001, ton=O.C['#c3c9a2'])
    p = D.Pinceau(F); M = lambda x, z: T((x, 1.868, z)); p(M(-3.1, 2.5), D.rinceau(F, 3.0)); p(M(.1, 2.5), D.rinceau(F, 3.0, .18, ('lavande', 'souci', 'camo'))); p(M(-2.5, .5), D.grand_bouquet(1.7, 1.1)); p(M(.7, .5), D.grand_bouquet(1.6, 1.1, ('rouge_', 'creme'), ('lavande', 'souci', 'embleu', 'camo', 'rouge_')))
    for i, d in enumerate((D.lavande(), D.brin(.4, fl=D.fleur(.05)), D.soleil(), D.lune(), D.papillon(), D.oiseau(), D.epi(), D.houblon(.07), D.chope(.2), D.chaudron(.35), D.flamme(), D.marteaux(), D.fer_cheval(), D.coeur(.06), D.tulipe(.1), D.etoile(.08))): p(M(-1.5+(i % 8)*.22 if i < 8 else 1.35+(i % 8)*.24, 1.8 if i % 2 else 1.1), d)
    for i, (f, *k) in enumerate(((D.echeveaux,), (D.mur_menage,), (D.miroir,))): pose(f, -.75+i*0+(0, 1.2, 2.6)[i]-.0, 1.85, (.75, .75, 1.6)[i], 0, *k)
    D.fanions(F, (-3, 1.5, 2.75), (0, 1.5, 2.75)); D.guirlande(F, (0, 1.5, 2.75), (3, 1.5, 2.75)); [pose(D.pigment, -2.8+.2*i, 0, 0, 0, c) for i, c in enumerate(('rouge_', 'souci', 'jaune', 'emvert', 'embleu', 'lavande'))]; pose(D.pinceaux, -1.4, 0); pose(D.mobile, .6, .4, 1.2); pose(D.mobile, 1.6, .4, 1.2, 0, .5, 'astres'); cam = ((0, -3.6, 1.5), (0, 1.5, 1.35), 26)
if quel == 'arbre': pose(D.arbre_de_fer, 0, 1.88, .2, 0, 5.4, 2.6); cam = ((0, -3.2, 1.3), (0, 1.8, 1.4), 26)
if quel == 'margot':
    import visages, trophees as Tr; pose(visages.grand_tableau, -1.25, 1.88, 1.35); pose(Tr.tete_ours, 1.35, 1.88, 1.75); pose(Tr.brochet, 2.7, 1.88, 2.2); pose(Tr.bois_de_cerf, 2.7, 1.88, 1.2); pose(Tr.enseigne_chaudron, 1.35, 1.6, .6); cam = ((0, -2.9, 1.5), (0, 1.8, 1.35), 24)
if quel == 'maire':
    import mobilier_maire as Ma; [pose(Ma.banniere, -3.4+.75*i, 1.88, 2.75, 0, i) for i in range(8)]; pose(Ma.portrait, 2.85, 1.88, 1.9, 0, .7, .9); [pose(Ma.portrait, -3.3+.72*i, 1.88, .72, 0, .42, .54, i) for i in range(6)]; pose(Ma.maquette, 2.1, .3); pose(Ma.bureau_maire, -.6, .3); pose(Ma.trone, -2.6, .3); pose(Ma.lanterne_or, 1.2, 1.4) if False else pose(Ma.lanterne_or, -1.6, -.9); [pose(Ma.cage, -3.3+.5*i, -.8, 0, 0, .5, .16, i) for i in range(3)]; cam = ((0, -4.4, 2.5), (0, .8, 1.05), 26)
if quel == 'ours': import trophees as Tr; pose(Tr.grand_ours, 0, .2, .004, 90); cam = ((0, -3.4, 2.6), (0, .3, 0), 26)
print(len(F.f)); F.objet(co); S = Forme('sol'); S.peint = True; S.main = False; S.bloc((0, 0, -.06), (12, 12, .1), 'Enduit', .001, ton=O.C['#a08d76']); S.bloc((0, 1.95, 2), (12, .1, 5), 'Enduit', .001, ton=O.C['platre']); S.objet(co)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.location = cam[0]; c.rotation_euler = (Vector(cam[1])-Vector(cam[0])).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = cam[2]; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.7, .7, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); sc.collection.objects.link(l); l.location = (-2, -3, 3.6); l.rotation_euler = (Vector((0, .6, .6))-l.location).to_track_quat('-Z', 'Y').to_euler(); l.data.energy = 210; l.data.color = (1, .82, .6); l.data.size = 1.5
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = '/home/claude/village3d/sortie/essais/deco %s.jpg' % quel; bpy.ops.render.render(write_still=True)
