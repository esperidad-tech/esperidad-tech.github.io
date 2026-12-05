// construire_glb.mjs <tripo.glb> <sortie.glb> <dossier> : le réparateur en pièces dures — la peau découpée (sommets dédoublés au bord des pièces :
// src.npy, I2.npy), chaque sommet sur UN os (J0.npy), le squelette et les mouvements (rig.json), textures en WebP 1024.
// (À lancer là où sont installés @gltf-transform et sharp : copier ce fichier dans le dossier de travail de l'essai, voir LISEZ-MOI.)
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { textureCompress, prune } from '@gltf-transform/functions';
import sharp from 'sharp'; import fs from 'fs';
const [ent, sor, dossier] = process.argv.slice(2);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const doc = await io.read(ent); const root = doc.getRoot(); const buf = root.listBuffers()[0];
const rig = JSON.parse(fs.readFileSync(dossier + '/rig.json', 'utf8'));
const lireNpy = f => { const b = fs.readFileSync(f); const hl = b.readUInt16LE(8); const h = b.slice(10, 10 + hl).toString(); const data = b.slice(10 + hl); const dt = /'descr': '([^']+)'/.exec(h)[1];
  const ab = data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength); return dt.includes('f4') ? new Float32Array(ab) : dt.includes('i4') ? new Int32Array(ab) : new Uint16Array(ab); };
const Pd = lireNpy(dossier + '/Pd.npy'), Nd = lireNpy(dossier + '/Nd.npy'), J0 = lireNpy(dossier + '/J0.npy'), src = lireNpy(dossier + '/src.npy'), I2 = lireNpy(dossier + '/I2.npy');
const noeudMesh = root.listNodes().find(n => n.getMesh()); const prim = noeudMesh.getMesh().listPrimitives()[0];
const uv0 = prim.getAttribute('TEXCOORD_0').getArray(), n = J0.length, uv = new Float32Array(n * 2);
for (let i = 0; i < n; i++) { uv[i * 2] = uv0[src[i] * 2]; uv[i * 2 + 1] = uv0[src[i] * 2 + 1]; }
const acc = (type, arr) => doc.createAccessor().setType(type).setArray(arr).setBuffer(buf);
prim.setAttribute('POSITION', acc('VEC3', Pd)); prim.setAttribute('NORMAL', acc('VEC3', Nd)); prim.setAttribute('TEXCOORD_0', acc('VEC2', uv)); prim.setIndices(acc('SCALAR', new Uint32Array(I2)));
const jo = new Uint16Array(n * 4), we = new Float32Array(n * 4);
for (let i = 0; i < n; i++) { jo[i * 4] = J0[i]; we[i * 4] = 1; }
prim.setAttribute('JOINTS_0', acc('VEC4', jo)); prim.setAttribute('WEIGHTS_0', acc('VEC4', we));
const os = {}; const scene = root.listScenes()[0]; const arm = doc.createNode('Armature'); scene.addChild(arm);
for (const o of rig.os) { const nd = doc.createNode(o.nom); const p = o.parent ? rig.os.find(q => q.nom === o.parent).pos : [0, 0, 0];
  nd.setTranslation([o.pos[0] - p[0], o.pos[1] - p[1], o.pos[2] - p[2]]); os[o.nom] = nd; (o.parent ? os[o.parent] : arm).addChild(nd); }
const skin = doc.createSkin('reparateur'); skin.setSkeleton(os[rig.os[0].nom]); const ibm = new Float32Array(16 * rig.os.length);
rig.os.forEach((o, i) => { skin.addJoint(os[o.nom]); ibm.set([1,0,0,0, 0,1,0,0, 0,0,1,0, -o.pos[0],-o.pos[1],-o.pos[2],1], i * 16); });
skin.setInverseBindMatrices(acc('MAT4', ibm)); noeudMesh.setSkin(skin); noeudMesh.setTranslation([0, 0, 0]); noeudMesh.setRotation([0, 0, 0, 1]); noeudMesh.setScale([1, 1, 1]); arm.addChild(noeudMesh);
for (const nomClip of Object.keys(rig.clips)) {
  const c = rig.clips[nomClip]; const an = doc.createAnimation(nomClip); const t = acc('SCALAR', new Float32Array(c.t));
  for (const [nm, qs] of Object.entries(c.rot)) {
    const s = doc.createAnimationSampler().setInput(t).setOutput(acc('VEC4', new Float32Array(qs.flat()))).setInterpolation('LINEAR');
    an.addSampler(s).addChannel(doc.createAnimationChannel().setTargetNode(os[nm]).setTargetPath('rotation').setSampler(s)); }
  const s2 = doc.createAnimationSampler().setInput(t).setOutput(acc('VEC3', new Float32Array(c.bassin.flat()))).setInterpolation('LINEAR');
  an.addSampler(s2).addChannel(doc.createAnimationChannel().setTargetNode(os[rig.os[0].nom]).setTargetPath('translation').setSampler(s2)); }
await doc.transform(prune(), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024], quality: 85 }));
await io.write(sor, doc); console.log('écrit', sor, fs.statSync(sor).size);
