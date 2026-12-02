// images_glb.mjs <fichier.glb> <dossier> : sort toutes les images d'un fichier 3D (couleur, relief, métal, lueurs), pour les regarder
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import fs from 'fs'; import path from 'path';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const d = await io.read(process.argv[2]); const m = d.getRoot().listMaterials()[0];
const T = { couleur: m.getBaseColorTexture(), relief: m.getNormalTexture(), metal: m.getMetallicRoughnessTexture(), lueurs: m.getEmissiveTexture() };
for (const [n, t] of Object.entries(T)) if (t) fs.writeFileSync(path.join(process.argv[3], n + '.' + t.getMimeType().split('/')[1]), Buffer.from(t.getImage()));
