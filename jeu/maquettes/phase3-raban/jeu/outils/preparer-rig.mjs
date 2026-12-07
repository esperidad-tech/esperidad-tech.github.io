// preparer-rig.mjs <entrée.glb> <sortie.glb> [triangles] [degrés] : un modèle Tripo allégé (~30 000 triangles, image 1024 en JPEG,
// lisible partout) puis tourné autour de la verticale (Tripo le rend tourné vers +x : -90 le met face à +z), prêt pour le rigging.
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, simplify, textureCompress, prune } from '@gltf-transform/functions'; import { MeshoptSimplifier } from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'fs';
const [ent, sor, nb, deg] = process.argv.slice(2); const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const doc = await io.read(ent);
let t = 0; for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) t += p.getIndices().getCount() / 3;
await MeshoptSimplifier.ready;
await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: (+nb || 30000) / t, error: 0.01 }), prune(), textureCompress({ encoder: sharp, targetFormat: 'jpeg', resize: [1024, 1024], quality: 90 }));
const a = (+(deg ?? -90)) * Math.PI / 180, q = [0, Math.sin(a / 2), 0, Math.cos(a / 2)];
const scene = doc.getRoot().getDefaultScene() || doc.getRoot().listScenes()[0];
const racine = doc.createNode('racine').setRotation(q);
for (const n of scene.listChildren()) { scene.removeChild(n); racine.addChild(n); } scene.addChild(racine);
for (const e of doc.getRoot().listExtensionsUsed()) if (/texture_(webp|avif)|draco|meshopt/i.test(e.extensionName)) e.dispose();
await io.write(sor, doc); console.log(sor.split('/').pop(), t, '→ ~', +nb || 30000, 'triangles ;', Math.round(fs.statSync(sor).size / 1e3), 'Ko');
