// alleger-tripo.mjs <entrée.glb> <sortie.glb> [triangles] : un modèle de Tripo (1,4 million de triangles) ramené à ~40 000, textures en WebP 1024
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, simplify, textureCompress, prune } from '@gltf-transform/functions'; import { MeshoptSimplifier } from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'fs';
const [ent, sor, nb] = process.argv.slice(2); const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const doc = await io.read(ent);
let t = 0; for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) t += p.getIndices().getCount() / 3;
await MeshoptSimplifier.ready;
await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: (+nb || 40000) / t, error: 0.01 }), prune(), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024], quality: 85 }));
let t2 = 0; for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) t2 += p.getIndices().getCount() / 3;
await io.write(sor, doc); console.log(sor.split('/').pop(), t, '→', t2, 'triangles ;', Math.round(fs.statSync(sor).size / 1e3), 'Ko');
