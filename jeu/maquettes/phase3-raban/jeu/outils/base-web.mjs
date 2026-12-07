// base-web.mjs <entrée.glb> <sortie.glb> : le modèle articulé tel quel (maillage, squelette, son mouvement), images en WebP 1024
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { textureCompress, prune } from '@gltf-transform/functions'; import sharp from 'sharp'; import fs from 'fs';
const [ent, sor] = process.argv.slice(2); const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const doc = await io.read(ent);
await doc.transform(prune(), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024], quality: 82 }));
await io.write(sor, doc); console.log(sor.split('/').pop(), Math.round(fs.statSync(sor).size / 1e3), 'Ko');
