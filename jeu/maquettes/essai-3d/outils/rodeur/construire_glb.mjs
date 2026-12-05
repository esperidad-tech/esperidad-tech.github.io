// le rôdeur Tripo en pièces dures : la peau (chaque sommet suit UN os), le squelette, ses cinq mouvements ; textures allégées
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { textureCompress, prune } from '@gltf-transform/functions';
import sharp from 'sharp'; import fs from 'fs';
const [ent, sor, dossier] = process.argv.slice(2);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const doc = await io.read(ent); const root = doc.getRoot(); const buf = root.listBuffers()[0];
const rig = JSON.parse(fs.readFileSync(dossier + '/rig.json', 'utf8'));
const lireNpy = f => { const b = fs.readFileSync(f); const hl = b.readUInt16LE(8); const h = b.slice(10, 10 + hl).toString(); const data = b.slice(10 + hl); const dt = /'descr': '([^']+)'/.exec(h)[1];
  const ab = data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength); return dt.includes('f4') ? new Float32Array(ab) : new Uint16Array(ab); };
const Pd = lireNpy(dossier + '/Pd.npy'), Nd = lireNpy(dossier + '/Nd.npy'), J0 = lireNpy(dossier + '/J0.npy');
const noeudMesh = root.listNodes().find(n => n.getMesh()); const prim = noeudMesh.getMesh().listPrimitives()[0];
prim.getAttribute('POSITION').setArray(Pd); prim.getAttribute('NORMAL').setArray(Nd);
const n = J0.length, jo = new Uint16Array(n * 4), we = new Float32Array(n * 4);
for (let i = 0; i < n; i++) { jo[i * 4] = J0[i]; we[i * 4] = 1; }
prim.setAttribute('JOINTS_0', doc.createAccessor().setType('VEC4').setArray(jo).setBuffer(buf));
prim.setAttribute('WEIGHTS_0', doc.createAccessor().setType('VEC4').setArray(we).setBuffer(buf));
// le squelette
const os = {}; const scene = root.listScenes()[0];
const arm = doc.createNode('Armature'); scene.addChild(arm);
for (const o of rig.os) {
  const nd = doc.createNode(o.nom); const p = o.parent ? rig.os.find(q => q.nom === o.parent).pos : [0, 0, 0];
  nd.setTranslation([o.pos[0] - p[0], o.pos[1] - p[1], o.pos[2] - p[2]]); os[o.nom] = nd; (o.parent ? os[o.parent] : arm).addChild(nd);
}
const skin = doc.createSkin('rodeur'); skin.setSkeleton(os[rig.os[0].nom]);
const ibm = new Float32Array(16 * rig.os.length);
rig.os.forEach((o, i) => { skin.addJoint(os[o.nom]); const m = [1,0,0,0, 0,1,0,0, 0,0,1,0, -o.pos[0],-o.pos[1],-o.pos[2],1]; ibm.set(m, i * 16); });
skin.setInverseBindMatrices(doc.createAccessor().setType('MAT4').setArray(ibm).setBuffer(buf));
noeudMesh.setSkin(skin); noeudMesh.setTranslation([0, 0, 0]); arm.addChild(noeudMesh);   // (la peau sous l'armature : three.js la lie aux os)
// les mouvements (le premier : le repos, comme les modèles de Meshy)
for (const nomClip of Object.keys(rig.clips)) {   // (le premier : le repos)
  const c = rig.clips[nomClip]; const an = doc.createAnimation(nomClip);
  const t = doc.createAccessor().setType('SCALAR').setArray(new Float32Array(c.t)).setBuffer(buf);
  for (const [nm, qs] of Object.entries(c.rot)) {
    const v = new Float32Array(qs.flat()); let bouge = false; for (let i = 0; i < qs.length; i++) if (Math.abs(qs[i][3]) < 0.99999) { bouge = true; break; }
    if (!bouge && nm !== rig.os[0].nom) continue;
    const s = doc.createAnimationSampler().setInput(t).setOutput(doc.createAccessor().setType('VEC4').setArray(v).setBuffer(buf)).setInterpolation('LINEAR');
    an.addSampler(s).addChannel(doc.createAnimationChannel().setTargetNode(os[nm]).setTargetPath('rotation').setSampler(s));
  }
  const tr = new Float32Array(c.bassin.flat());
  const s2 = doc.createAnimationSampler().setInput(t).setOutput(doc.createAccessor().setType('VEC3').setArray(tr).setBuffer(buf)).setInterpolation('LINEAR');
  an.addSampler(s2).addChannel(doc.createAnimationChannel().setTargetNode(os[rig.os[0].nom]).setTargetPath('translation').setSampler(s2));
}
await doc.transform(prune(), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024], quality: 85 }));
await io.write(sor, doc); console.log('écrit', sor, fs.statSync(sor).size);
