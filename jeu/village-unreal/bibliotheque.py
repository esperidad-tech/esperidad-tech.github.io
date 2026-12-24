"""La nature vraie : des plantes, des arbres et des pierres SCANNÉS (Poly Haven, licence CC0 : libres, même pour un jeu vendu).
Fait « Nature.blend » : une collection par sorte (« N Herbe haute »…), plusieurs modèles différents dans chacune, origine au pied."""
import bpy, os, sys, re, math
from mathutils import Vector
N = '/home/claude/nature/'; OUT = '/home/claude/vrai/'; os.makedirs(OUT, exist_ok=True)
# sorte : [(fichier, motif des objets, finesse, taille, teinte (teinte, saturation, valeur) ou None)]
T_BLE = (.44, .95, 1.75); T_CHOU = (.53, .7, 1.15); T_ROUGE = (.93, .8, .75); T_OR = (.455, 1.25, 1.25); T_ROUX = (.43, 1.3, 1.05); T_VIF = (.525, 1.25, 1.3); T_FEUIL = (.51, 1.15, 1.15)
S = {
 'Sapin grand':[('fir_tree_01', r'01_[abc]_LOD2$', 1, None)], 'Sapin moyen':[('fir_sapling_medium', r'medium_[abc]_LOD1$', 1, None)],
 'Arbre':[('jacaranda_tree', r'^jacaranda_tree_LOD1$', 1, T_FEUIL), ('tree_small_02', r'^tree_small_02_LOD1$', 1, T_FEUIL), ('island_tree_02', r'^island_tree_02_LOD1$', 1, T_FEUIL)],
 'Arbre dore':[('island_tree_01', r'^island_tree_01_LOD1$', 1, T_OR), ('tree_small_02', r'^tree_small_02_LOD1$', 1, T_ROUX)],
 'Jeune sapin':[('fir_sapling_medium', r'medium_[abc]_LOD1$', .22, None)],
 'Herbe haute':[('grass_medium_01', r'_(tall_[abc]|mid_[abc])_LOD1$', 1, T_VIF), ('grass_medium_02', r'_[cde]$', 1, T_VIF)],
 'Herbe touffe':[('grass_medium_01', r'_large_[abc]_LOD1$', 1, T_VIF), ('grass_medium_02', r'_[bd]$', 1, T_VIF)],
 'Herbe rase':[('grass_medium_01', r'_small_[abc]_LOD1$', 1, T_VIF), ('grass_bermuda_01', r'_(medium_[a-f]|seedling_[a-d])$', 1, T_VIF)],
 'Herbe joint':[('grass_medium_01', r'_tiny_[a-f]_LOD0$', 1, T_VIF), ('grass_bermuda_01', r'_(small_[a-f]|medium_[acf])$', 1, T_VIF)],
 'Mousse':[('moss_01', r'^moss_01_[a-g]_LOD0$', 2.3, T_VIF)],
 'Sous-bois':[('grass_medium_02', r'_[abc]$', 1, None), ('fern_02', r'_[ad]$', .7, None), ('shrub_sorrel_01', r'_[abde]$', 2.4, None), ('weed_plant_02', r'_LOD1$|_[a-e]$', 1, None)],
 'Fougere':[('fern_02', r'_[abcd]$', 1, None)], 'Fleurs jaunes':[('dandelion_01', r'_[abc]_LOD1$', 1, None), ('celandine_01', r'^celandine_01_[abc]_LOD0$', 1, None), ('flower_stinkkruid', r'_[ab]_LOD1$', 1, None)],
 'Fleurs blanches':[('flower_empodium', r'_[abc]_LOD0$', 1, None), ('flower_heliophila', r'_(small|medium)_LOD1$', 1, None)], 'Fleurs rouges':[('flower_ursinia', r'_[abc]_LOD1$', 1, (.47, 1.35, .85))], 'Fleurs roses':[('shrub_sorrel_01', r'_[abde]$', 2.4, None), ('periwinkle_plant', r'_0[1-6]_LOD1$', 1, None)],
 'Lavande':[('periwinkle_plant', r'_0[123]_LOD1$', 1, (.44, 1.0, .9))],
 'Arbuste':[('searsia_lucida', r'_[bcd]_LOD1$', 1, T_VIF)], 'Arbuste dore':[('wild_rooibos_bush', r'_[bcde]_LOD1$', 1, (.47, 1.1, 1.5))], 'Buisson':[('searsia_burchellii', r'_(medium|small)_LOD1$', .6, T_VIF)],
 'Ortie':[('nettle_plant', r'_(tall|medium)_[ab]_LOD1$', 1, None)], 'Ronces':[('shrub_02', r'_LOD1$', .7, None), ('shrub_04', r'_LOD1$', 1.3, None)],
 'Rameau':[('island_tree_01', r'^island_tree_01_leaves_[abc]_LOD1$', 1, T_VIF)],
 'Branche morte':[('dry_branches_medium_01', r'_[abc]$', 1, None)], 'Ecorces':[('bark_debris_01', r'_[abcd]_LOD3$', 1, None)],
 'Souche':[('tree_stump_01', r'.', .75, None), ('tree_stump_02', r'.', .75, None)], 'Tronc couche':[('dead_tree_trunk', r'.', 1, None), ('dead_tree_trunk_02', r'.', .8, None)],
 'Rocher moussu':[('rock_moss_set_01', r'.', .6, None), ('rock_moss_set_02', r'.', .6, None)], 'Rocher':[('boulder_01', r'_LOD2$', .8, None), ('namaqualand_boulder_02', r'_LOD1$|_LOD2$', .5, None)],
 'Caillou':[('namaqualand_rocks_01', r'_[abcd]_LOD2$', 1, (.5, .7, .8)), ('rock_moss_set_02', r'.', .13, None)], 'Gravier':[('namaqualand_stones_01', r'_[abcde]_LOD2$', 1, (.5, .55, .7))],
 # le potager : les vraies plantes qui ressemblent le plus à chaque légume
 'P salade':[('dandelion_01', r'_[de]_LOD0$', 1.2, (.5, 1.3, 1.5))], 'P chou':[('weed_plant_02', r'.', 1, T_CHOU)], 'P chou rouge':[('weed_plant_02', r'.', 1, T_ROUGE)], 'P fanes':[('flower_stinkkruid', r'_[cd]_LOD1$', 1, (.5, 1.2, 1.3))],
 'P poireau':[('flower_empodium', r'_[de]_LOD0$', 1.7, None)], 'P trefle':[('shrub_sorrel_01', r'_[abde]$', 2.6, None)], 'P grandes feuilles':[('celandine_01', r'^celandine_01_[abcde]_LOD0$', 1.7, None)], 'P tige':[('nettle_plant', r'_tall_[ab]_LOD1$', 1, None), ('shrub_01', r'_[abcg]_LOD1$', .8, None)], 'P bette':[('weed_plant_02', r'.', 1, None)],
 'Ble':[('grass_medium_01', r'_tall_[abc]_LOD1$', 1, T_BLE), ('grass_medium_02', r'_[cde]$', 1, T_BLE)], 'Roseau':[('grass_medium_02', r'_[de]$', 1, None)],
}
def teinter(m, t):
    n = m.name+' '+'-'.join('%g' % x for x in t)
    if n in bpy.data.materials: return bpy.data.materials[n]
    c = m.copy(); c.name = n; c['teinte'] = list(t); nt = c.node_tree
    b = next((q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'), None); L = [l for l in nt.links if (b and l.to_socket == b.inputs['Base Color']) or (l.to_node.type == 'BSDF_TRANSLUCENT' and l.to_socket.name == 'Color')]
    for l in L: h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value, h.inputs['Saturation'].default_value, h.inputs['Value'].default_value = t; a, z = l.from_socket, l.to_socket; nt.links.remove(l); nt.links.new(a, h.inputs['Color']); nt.links.new(h.outputs[0], z)
    return c
CLAIR = {}
def eclaircir(q, f, g):
    """un arbre plus léger : une feuille sur deux s'en va, les autres grandissent un peu"""
    if f not in CLAIR:
        import numpy as np
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        m = q.data.copy(); n = len(m.vertices); nf = len(m.polygons); G = lambda a, w, t=int: (lambda z: (a.foreach_get(w, z), z)[1])(np.empty(len(a), t)); ls, lt, lv, mi = G(m.polygons, 'loop_start'), G(m.polygons, 'loop_total'), G(m.loops, 'vertex_index'), G(m.polygons, 'material_index')
        c = np.empty(n*3); m.vertices.foreach_get('co', c); c = c.reshape(-1, 3); k, lab = connected_components(coo_matrix((np.ones(len(lv)), (np.repeat(lv[ls], lt), lv)), shape=(n, n)), directed=False); mn = np.full((k, 3), 1e9); mx = -mn; np.minimum.at(mn, lab, c); np.maximum.at(mx, lab, c); jac = 'jacaranda' in f; mlab = np.zeros(k, int); mlab[lab[lv[ls]]] = mi; tronc = {i for i, mm in enumerate(m.materials) if mm and 'trunk' in mm.name}; petit = ((mx-mn).max(1) < (1.9 if jac else .3)) & ~np.isin(mlab, list(tronc)); ce = (mn+mx)/2; r = np.random.default_rng(1).random(k); part = .26 if jac else .42; ote = petit & (r > part); s = np.where(petit & ~ote, 1.5 if jac else 1.42, 1)[lab][:, None]; m.vertices.foreach_set('co', (ce[lab]+(c-ce[lab])*s).ravel())
        import bmesh
        b = bmesh.new(); b.from_mesh(m); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in np.nonzero(ote[lab[lv[ls]]])[0]], context='FACES'); b.to_mesh(m); b.free(); CLAIR[f] = m; print('   arbre allege', f, nf, '->', len(m.polygons), 'morceaux', k, petit.sum())
    q.data = CLAIR[f]
# des touffes toutes faites : plusieurs brins, plusieurs herbes, dans un rond (moins de pièces à poser, et un vrai tapis)
TOUFFES = {'Pre haut':(6, .33, [('Herbe haute', 9, 1.25, 2.1), ('Herbe touffe', 2, 1.0, 1.6)]), 'Pre moyen':(5, .32, [('Herbe haute', 5, .8, 1.4), ('Herbe touffe', 5, .9, 1.5), ('Herbe rase', 5, 1.0, 1.7)]), 'Pre ras':(5, .33, [('Herbe rase', 16, .9, 1.5), ('Herbe touffe', 3, .5, .8)]),
 'Pre jaune':(3, .3, [('Fleurs jaunes', 3, .9, 1.4), ('Herbe haute', 4, .9, 1.4), ('Herbe rase', 6, 1, 1.5)]), 'Pre blanc':(3, .3, [('Fleurs blanches', 3, .9, 1.3), ('Herbe haute', 4, .9, 1.4), ('Herbe rase', 6, 1, 1.5)]), 'Pre rouge':(3, .3, [('Fleurs rouges', 3, .9, 1.4), ('Herbe haute', 4, .9, 1.4), ('Herbe rase', 6, 1, 1.5)]), 'Pre mauve':(3, .3, [('Lavande', 2, .8, 1.2), ('Fleurs roses', 3, .9, 1.3), ('Herbe haute', 4, .9, 1.4), ('Herbe rase', 5, 1, 1.5)]),
 'Tapis de foret':(6, .34, [('Sous-bois', 8, 1.0, 2.0), ('Herbe touffe', 2, .7, 1.2), ('Mousse', 6, 1.2, 2.4)]), 'Gerbe':(4, .24, [('Ble', 11, 2.4, 3.4)])}
def touffes(sc):
    import random
    r = random.Random(8); from mathutils import Matrix as M
    for n, (nv, ra, L) in TOUFFES.items():
        co = bpy.data.collections.new('N '+n); sc.collection.children.link(co)
        for v in range(nv):
            P = []
            for k, c, a, b in L:
                src = sorted(bpy.data.collections['N '+k].objects, key=lambda o: o.name)
                for _ in range(c):
                    o = r.choice(src); an, q = r.uniform(0, 6.283), ra*math.sqrt(r.random()); e = r.uniform(a, b); d = o.copy(); d.data = o.data.copy()
                    for i, sl in enumerate(o.material_slots): d.material_slots[i].link = 'DATA'; d.data.materials[i] = sl.material
                    d.data.transform(M.Translation((math.cos(an)*q, math.sin(an)*q, -.01)) @ M.Rotation(r.uniform(0, 6.283), 4, 'Z') @ M.Rotation(r.gauss(0, .12), 4, 'X') @ M.Scale(e, 4)); d.matrix_world = M.Identity(4); sc.collection.objects.link(d); P.append(d)
            with bpy.context.temp_override(active_object=P[0], selected_editable_objects=P, selected_objects=P, object=P[0]): bpy.ops.object.join()
            o = P[0]; sc.collection.objects.unlink(o); co.objects.link(o); o.name = 'N %s %02d' % (n, v+1); o['source'] = 'touffe/'+n
        print('%-20s %2d touffes' % (n, nv), [round(x, 2) for x in co.objects[0].dimensions], sum(len(o.data.polygons) for o in co.objects)//nv)
def faire():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; cache = {}; tot = 0
    for sorte, L in S.items():
        co = bpy.data.collections.new('N '+sorte); sc.collection.children.link(co); k = 0
        for f, motif, taille, teinte in L:
            if f not in cache:
                p = N+'blend/%s/%s.blend' % (f, f); avant = set(bpy.data.objects)
                with bpy.data.libraries.load(p) as (a, b): b.objects = [o for o in a.objects if 'geo' not in o and 'sphere' not in o and 'needles' not in o]
                cache[f] = [o for o in b.objects if o and o.type == 'MESH']
            for o in sorted(cache[f], key=lambda o: o.name):
                n = re.sub(r'\.\d+$', '', o.name)
                if not re.search(motif, n) or 'geonodes' in n: continue
                if motif == r'.' and re.search(r'LOD[02-9]$', n) and any(re.search(r'LOD1$', q.name) for q in cache[f]): continue
                k += 1; q = bpy.data.objects.new('N %s %02d' % (sorte, k), o.data.copy() if taille != 1 else o.data); q['source'] = f+'/'+n
                if len(q.data.polygons) > 120000 and sorte.startswith('Arbre'): eclaircir(q, f, k)
                if taille != 1: q.data.transform(__import__('mathutils').Matrix.Scale(taille, 4))
                if teinte:
                    for sl in q.material_slots:
                        if sl.material: mm = sl.material; sl.link = 'OBJECT'; sl.material = teinter(mm, teinte)
                co.objects.link(q); tot += len(q.data.polygons)
        print('%-20s %2d modeles' % (sorte, k), max([round(o.dimensions.z, 2) for o in co.objects] or [0]), sum(len(o.data.polygons) for o in co.objects))
        if not k: print('   !! VIDE')
    bpy.context.view_layer.update(); touffes(sc)
    for i in bpy.data.images:
        i.filepath = bpy.path.abspath(i.filepath, library=i.library) if i.library else i.filepath
    vide = [i.name for i in bpy.data.images if i.source == 'FILE' and not i.has_data and not (i.reload() or i.has_data)]; print('images manquantes', vide[:8], len(bpy.data.images))
    bpy.ops.file.pack_all(); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=OUT+'Nature.blend', compress=True); print('polygones', tot, os.path.getsize(OUT+'Nature.blend')/1e6, 'Mo')
if __name__ == '__main__': faire()
