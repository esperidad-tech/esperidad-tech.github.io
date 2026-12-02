// instants.mjs <base.glb> <anim.glb> <os>… : la durée du mouvement et, pour chaque os demandé, l'instant où il tourne le plus
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import * as THREE from 'three';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const base = await io.read(process.argv[2]); const repos = {};
for (const n of base.getRoot().listNodes()) repos[n.getName()] = new THREE.Quaternion().fromArray(n.getRotation());
const d = await io.read(process.argv[3]); const a = d.getRoot().listAnimations()[0]; let fin = 0;
for (const c of a.listChannels()) { const s = c.getSampler(), ti = s.getInput(), o = s.getOutput(); fin = Math.max(fin, ti.getScalar(ti.getCount() - 1));
  if (c.getTargetPath() !== 'rotation' || !process.argv.slice(4).includes(c.getTargetNode().getName())) continue; const q = new THREE.Quaternion(); let m = 0, tm = 0;
  for (let i = 0; i < o.getCount(); i++) { q.fromArray(o.getElement(i, [])); const g = q.angleTo(repos[c.getTargetNode().getName()]) * 180 / Math.PI; if (g > m) { m = g; tm = ti.getScalar(i); } }
  console.log(c.getTargetNode().getName().padEnd(16), m.toFixed(0) + '°', 'à', tm.toFixed(2), 's'); }
console.log('durée', fin.toFixed(2), 's');
