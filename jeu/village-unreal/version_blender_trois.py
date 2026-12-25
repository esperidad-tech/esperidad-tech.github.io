"""Couper le gros fichier en trois (le chat refuse un fichier de plus de 400 Mo) : le village appelle tout seul les deux autres, s'ils sont dans le même dossier."""
import bpy, os, time
V = '/home/claude/visite/'; t = time.time(); E = V+'envoi/'; os.makedirs(E, exist_ok=True); F = E+'Brumeval village.blend'; I = E+'Brumeval interieurs.blend'; S = E+'Brumeval suite.blend'
bpy.ops.wm.open_mainfile(filepath=V+'Brumeval village.blend'); D = bpy.data; sc = bpy.context.scene; T = D.collections['05 Interieurs des maisons']; P = D.collections['03b Paves']
T2 = D.collections.new('05 Interieurs des maisons (suite)'); T2.use_fake_user = True; n = 0
for c in sorted(T.children, key=lambda c: c.name):
    if n > 3.1e6: break
    n += sum(len(o.data.polygons) for o in c.objects if o.type == 'MESH'); T.children.unlink(c); T2.children.link(c)
D.libraries.write(I, {T}, compress=True, path_remap='NONE'); D.libraries.write(S, {T2, P}, compress=True, path_remap='NONE')
for c in (T, P): sc.collection.children.unlink(c)
D.batch_remove([*T.all_objects, *T2.all_objects, *P.all_objects, T, T2, P, *T.children_recursive, *T2.children_recursive]); D.orphans_purge(do_recursive=True)
for f, q in ((I, ('05 Interieurs des maisons',)), (S, ('05 Interieurs des maisons (suite)', '03b Paves'))):
    if f == I: bpy.ops.wm.save_as_mainfile(filepath=F, compress=True)
    with D.libraries.load(f, link=True, relative=True) as (a, b): b.collections = [c for c in a.collections if c in q]
    for c in b.collections: sc.collection.children.link(c)
bpy.ops.wm.save_mainfile(compress=True)
for f in (F, I, S): print(os.path.basename(f), round(os.path.getsize(f)/2**20), 'Mio')
print([l.filepath for l in D.libraries], round(time.time()-t), 's')
