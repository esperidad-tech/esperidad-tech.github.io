// textures.mjs <dossier de sortie> <pièce.glb>… : sort l'image de couleur de chaque pièce (pour la regarder et régler la carte des lueurs)
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import fs from 'fs'; import path from 'path';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const [out, ...fs_] = process.argv.slice(2);
for (const f of fs_) { const d = await io.read(f); const t = d.getRoot().listMaterials()[0].getBaseColorTexture(); fs.writeFileSync(path.join(out, path.basename(f, '.glb') + '.jpg'), Buffer.from(t.getImage())); }
