// monter.mjs <armure de base.glb> <dossier de la peau> <sortie.glb> : le fichier 3D de l'armure en pièces rigides.
// - de l'armure de base, on garde le squelette (mêmes os, mêmes noms, même pose de repos) et le mouvement d'attente : tous les mouvements
//   déjà faits (parole, coup de poing, sort, pied) restent valables tels quels ;
// - sa vieille peau souple est retirée ; à la place, la peau écrite par assembler.py : chaque sommet y suit UN SEUL os (poids 1), donc
//   chaque pièce bouge d'un bloc, sans jamais s'étirer ; pour le jeu, cela reste une seule peau (un seul dessin, rien à changer) ;
// - les « suiveurs » : des os en plus, qui ne suivent qu'en partie un autre os (l'épaulière et sa lanterne ne suivent qu'à moitié
//   l'épaule, pour ne pas venir cogner le casque quand il lève les bras). Le jeu les fait tourner (voir « suit » et « part »).
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { prune } from '@gltf-transform/functions';
import * as THREE from 'three';
import sharp from 'sharp';
import fs from 'fs'; import path from 'path';
const [fBase, dossier, fSortie] = process.argv.slice(2);
const peau = JSON.parse(fs.readFileSync(path.join(dossier, 'peau.json'), 'utf8')); const bin = fs.readFileSync(path.join(dossier, 'peau.bin'));
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const doc = await io.read(fBase); const root = doc.getRoot();
const monde = new Map();
const matN = n => { if (monde.has(n)) return monde.get(n); const m = new THREE.Matrix4().fromArray(n.getMatrix()); const p = n.getParentNode(); const M = p ? matN(p).clone().multiply(m) : m; monde.set(n, M); return M; };
const vieille = root.listSkins()[0]; const os = {}; for (const j of vieille.listJoints()) os[j.getName()] = j; const racine = vieille.getSkeleton();
for (const n of root.listNodes()) { if (n.getMesh()) { n.setMesh(null); n.setSkin(null); } }
for (const s of root.listSkins()) s.dispose(); for (const m of root.listMeshes()) m.dispose(); for (const m of root.listMaterials()) m.dispose(); for (const t of root.listTextures()) t.dispose();
const buf = root.listBuffers()[0];
for (const s of peau.suiveurs) {   // (au repos, exactement à la place de l'os suivi, sous le même parent)
  const c = os[s.suit], p = os[s.parent]; if (!c || !p || c.getParentNode() !== p) throw new Error('suiveur ' + s.nom + ' : le parent doit être celui de l\'os suivi');
  const n = doc.createNode(s.nom).setTranslation(c.getTranslation()).setRotation(c.getRotation()).setScale(c.getScale()).setExtras({ suit: s.suit, part: s.part }); p.addChild(n); os[s.nom] = n;
}
const skin = doc.createSkin('armure'); if (racine) skin.setSkeleton(racine);
const ibm = new Float32Array(16 * peau.os.length);
peau.os.forEach((n, i) => { if (!os[n]) throw new Error('os inconnu : ' + n); skin.addJoint(os[n]); monde.delete(os[n]); matN(os[n]).clone().invert().toArray(ibm, i * 16); });
skin.setInverseBindMatrices(doc.createAccessor().setType('MAT4').setArray(ibm).setBuffer(buf));
const mesh = doc.createMesh('armure'); const M = peau.matiere || {};
const image = async (f, taille, q) => new Uint8Array(await sharp(path.join(dossier, f)).resize(taille, taille, { kernel: 'lanczos3' }).webp({ quality: q, effort: 6 }).toBuffer());
for (const P of peau.primitives) {
  const mat = doc.createMaterial(P.nom).setDoubleSided(true).setRoughnessFactor(P.metal ? 1 : (M.rugueux ?? 0.5)).setMetallicFactor(P.metal ? 1 : (M.metal ?? 0.3));
  mat.setBaseColorTexture(doc.createTexture(P.nom + '-couleur').setImage(await image(P.couleur, P.lueurs ? peau.images.couleur : 1024, 88)).setMimeType('image/webp'));
  if (P.lueurs) mat.setEmissiveTexture(doc.createTexture(P.nom + '-lueurs').setImage(await image(P.lueurs, peau.images.lueurs, 84)).setMimeType('image/webp')).setEmissiveFactor([1, 1, 1]);
  if (P.metal) mat.setMetallicRoughnessTexture(doc.createTexture(P.nom + '-metal').setImage(await image(P.metal, peau.images.metal, 84)).setMimeType('image/webp'));
  const tranche = (T, dec, n) => new T(bin.buffer.slice(bin.byteOffset + dec, bin.byteOffset + dec + n * T.BYTES_PER_ELEMENT));
  const J1 = tranche(Uint16Array, P.os, P.sommets), J = new Uint8Array(P.sommets * 4), Wt = new Uint8Array(P.sommets * 4);   // (un seul os par sommet, poids entier : la pièce est rigide)
  for (let i = 0; i < P.sommets; i++) { J[i * 4] = J1[i]; Wt[i * 4] = 255; }
  mesh.addPrimitive(doc.createPrimitive().setMaterial(mat)
    .setAttribute('POSITION', doc.createAccessor().setType('VEC3').setArray(tranche(Float32Array, P.pos, P.sommets * 3)).setBuffer(buf))
    .setAttribute('NORMAL', doc.createAccessor().setType('VEC3').setArray(tranche(Float32Array, P.nor, P.sommets * 3)).setBuffer(buf))
    .setAttribute('TEXCOORD_0', doc.createAccessor().setType('VEC2').setArray(tranche(Float32Array, P.uv, P.sommets * 2)).setBuffer(buf))
    .setAttribute('JOINTS_0', doc.createAccessor().setType('VEC4').setArray(J).setBuffer(buf))
    .setAttribute('WEIGHTS_0', doc.createAccessor().setType('VEC4').setArray(Wt).setNormalized(true).setBuffer(buf))
    .setIndices(doc.createAccessor().setType('SCALAR').setArray(tranche(Uint32Array, P.ind, P.triangles * 3)).setBuffer(buf)));
}
const scene = root.listScenes()[0]; const noeud = doc.createNode('armure').setMesh(mesh).setSkin(skin); scene.addChild(noeud);
await doc.transform(prune({ keepLeaves: true, keepAttributes: true }));
await io.write(fSortie, doc);
console.log('écrit', fSortie, (fs.statSync(fSortie).size / 1024 | 0), 'ko ;', peau.primitives.reduce((s, p) => s + p.triangles, 0), 'triangles ;', peau.primitives.length, 'matière(s) ;', peau.os.length, 'os');
