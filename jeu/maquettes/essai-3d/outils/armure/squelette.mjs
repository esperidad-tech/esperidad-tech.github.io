// squelette.mjs <armure de base.glb> <squelette.json> : le squelette de l'armure dans sa pose de repos (nom de chaque os, son parent,
// sa place et son orientation dans le modèle), pour que l'outil d'assemblage sache où accrocher chaque pièce.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import * as THREE from 'three';
import fs from 'fs';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const doc = await io.read(process.argv[2]); const root = doc.getRoot();
const monde = new Map();
const mat = n => { if (monde.has(n)) return monde.get(n); const m = new THREE.Matrix4().fromArray(n.getMatrix()); const p = n.getParentNode(); const M = p ? mat(p).clone().multiply(m) : m; monde.set(n, M); return M; };
const os = root.listSkins()[0].listJoints().map(j => ({ nom: j.getName(), parent: j.getParentNode() ? j.getParentNode().getName() : null, t: j.getTranslation(), r: j.getRotation(), s: j.getScale(), monde: mat(j).toArray() }));
fs.writeFileSync(process.argv[3], JSON.stringify({ os }, null, 1)); console.log(os.length, 'os');
