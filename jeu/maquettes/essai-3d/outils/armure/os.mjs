// os.mjs <armure.glb> : le squelette en pose de repos (positions monde des os), et pour chaque os la boîte des sommets qui le suivent surtout
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import * as THREE from 'three';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(process.argv[2]); const root = doc.getRoot();
const skin = root.listSkins()[0]; const joints = skin.listJoints();
const monde = new Map();
function mat(n) { if (monde.has(n)) return monde.get(n); const m = new THREE.Matrix4().fromArray(n.getMatrix()); const p = n.getParentNode ? n.getParentNode() : null; const M = p ? mat(p).clone().multiply(m) : m; monde.set(n, M); return M; }
let tris = 0; const boites = joints.map(() => new THREE.Box3());
for (const node of root.listNodes()) { const mesh = node.getMesh(); if (!mesh) continue; const Mn = mat(node);
  for (const prim of mesh.listPrimitives()) { const pos = prim.getAttribute('POSITION'), J = prim.getAttribute('JOINTS_0'), Wt = prim.getAttribute('WEIGHTS_0'); tris += (prim.getIndices() ? prim.getIndices().getCount() : pos.getCount()) / 3;
    const v = new THREE.Vector3(); for (let i = 0; i < pos.getCount(); i++) { v.fromArray(pos.getElement(i, [])); if (!node.getSkin()) v.applyMatrix4(Mn); const j = J.getElement(i, []), w = Wt.getElement(i, []); let k = 0; for (let a = 1; a < 4; a++) if (w[a] > w[k]) k = a; boites[j[k]].expandByPoint(v); } } }
console.log('triangles', tris, '; os', joints.length, '; textures', root.listTextures().map(t => t.getMimeType() + ' ' + (t.getImage().length / 1024 | 0) + ' ko ' + (t.getSize() || []).join('x')).join(' | '));
const f = v => v.toArray().map(x => x.toFixed(3).padStart(7)).join(' ');
joints.forEach((j, i) => { const p = new THREE.Vector3().setFromMatrixPosition(mat(j)); const b = boites[i]; console.log(j.getName().padEnd(16), 'os', f(p), b.isEmpty() ? '  (aucun sommet)' : '  boîte min ' + f(b.min) + '  max ' + f(b.max)); });
