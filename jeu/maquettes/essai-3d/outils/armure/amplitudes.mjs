// amplitudes.mjs <base.glb> <anim.glb>… : pour chaque mouvement, de combien chaque os tourne au plus par rapport à la pose de repos (degrés)
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import * as THREE from 'three';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const base = await io.read(process.argv[2]); const repos = {};
for (const n of base.getRoot().listNodes()) repos[n.getName()] = new THREE.Quaternion().fromArray(n.getRotation());
const noms = Object.keys(repos).filter(n => base.getRoot().listSkins()[0].listJoints().some(j => j.getName() === n));
const lignes = {}; const fichiers = process.argv.slice(3);
for (const f of fichiers) { const d = await io.read(f); const a = d.getRoot().listAnimations()[0]; const mx = {};
  for (const c of a.listChannels()) { if (c.getTargetPath() !== 'rotation') continue; const n = c.getTargetNode().getName(), s = c.getSampler(), o = s.getOutput(); const q = new THREE.Quaternion(); let m = 0;
    for (let i = 0; i < o.getCount(); i++) { q.fromArray(o.getElement(i, [])); m = Math.max(m, q.angleTo(repos[n] || new THREE.Quaternion()) * 180 / Math.PI); } mx[n] = m; }
  for (const n of noms) (lignes[n] ||= []).push((mx[n] ?? 0).toFixed(0).padStart(5)); }
console.log(''.padEnd(16), fichiers.map(f => f.split('/').pop().replace('armure-', '').replace('.glb', '').slice(0, 5).padStart(5)).join(' '));
for (const n of noms) console.log(n.padEnd(16), lignes[n].join(' '));
