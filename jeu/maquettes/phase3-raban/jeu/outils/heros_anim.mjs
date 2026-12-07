// heros_anim.mjs <entrée.glb> <sortie.glb> <droit|fixe|garder> : un mouvement de la bibliothèque Higgsfield, pour un héros de l'essai
// (fait pour le Sage et l'Alchimiste, 6 décembre ; même travail que outils.mjs anim + surplace_glb.py, en un seul outil, sans dépendre de /tmp) :
//  - ne garde que le squelette et le mouvement (pas de maillage, pas d'image) ;
//  - remet le mouvement sur place (c'est le jeu qui fait avancer le héros) :
//    « droit » : on retire l'avancée régulière du bassin (la marche, la course), recentré sur sa place de repos ;
//    « fixe »  : le bassin gelé en largeur et en profondeur, à sa place de repos (les sorts, le saut) ; sa hauteur reste ;
//    « garder » : rien (le jeu s'en charge, comme pour « projeté »).
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { prune } from '@gltf-transform/functions';
const [ent, sor, mode] = process.argv.slice(2);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(ent); const root = doc.getRoot();
for (const n of root.listNodes()) { n.setMesh(null); n.setSkin(null); }
for (const m of root.listMeshes()) m.dispose(); for (const s of root.listSkins()) s.dispose();
for (const t of root.listTextures()) t.dispose(); for (const m of root.listMaterials()) m.dispose();
let dit = '';
for (const a of root.listAnimations()) for (const c of a.listChannels()) {
  const n = c.getTargetNode(); if (!n || n.getName() !== 'Hips' || c.getTargetPath() !== 'translation' || mode === 'garder') continue;
  const s = c.getSampler(), t = s.getInput().getArray(), v = s.getOutput().getArray().slice(), rep = n.getTranslation(), N = t.length;
  if (mode === 'droit') {
    const av = (v[(N - 1) * 3 + 2] - v[2]) / (t[N - 1] - t[0]); let moy = 0;
    for (let i = 0; i < N; i++) { v[i * 3 + 2] -= av * (t[i] - t[0]); moy += v[i * 3 + 2] / N; }
    for (let i = 0; i < N; i++) v[i * 3 + 2] += rep[2] - moy;
    dit = `avancée retirée : ${av.toFixed(1)} unités/s`;
  } else { for (let i = 0; i < N; i++) { v[i * 3] = rep[0]; v[i * 3 + 2] = rep[2]; } dit = 'bassin gelé à sa place de repos'; }
  s.getOutput().setArray(v);
}
await doc.transform(prune());
await io.write(sor, doc);
console.log(sor, root.listAnimations().map(a => a.getName() + ' ' + a.listChannels().length + ' pistes, ' + a.listSamplers()[0].getInput().getMax([])[0].toFixed(2) + ' s').join(', '), dit);
