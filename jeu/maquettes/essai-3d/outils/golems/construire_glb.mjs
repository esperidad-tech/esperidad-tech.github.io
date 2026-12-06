// construire_glb.mjs <modèle allégé.glb> <sortie.glb> <dossier de travail> : la peau en pièces dures (sommets dédoublés aux coutures),
// le squelette, tous les films de rig.json ; les deux faces dessinées (on voit l'intérieur d'une pièce par sa coupe, pas le vide)
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { prune } from '@gltf-transform/functions'; import fs from 'fs';
const [ent, sor, dossier, faces] = process.argv.slice(2);   // (faces = « deux » : les deux faces dessinées — pour un golem dont une pièce s'ouvre en grand, comme le bras du colosse)
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const doc = await io.read(ent); const root = doc.getRoot(); const buf = root.listBuffers()[0];
const rig = JSON.parse(fs.readFileSync(dossier + '/rig.json', 'utf8'));
const npy = f => { const b = fs.readFileSync(f); const hl = b.readUInt16LE(8); const h = b.slice(10, 10 + hl).toString(); const d = b.slice(10 + hl); const dt = /'descr': '([^']+)'/.exec(h)[1];
  const ab = d.buffer.slice(d.byteOffset, d.byteOffset + d.byteLength); return dt.includes('f4') ? new Float32Array(ab) : dt.includes('u4') ? new Uint32Array(ab) : new Uint16Array(ab); };
const Pd = npy(dossier + '/Pd.npy'), Nd = npy(dossier + '/Nd.npy'), J0 = npy(dossier + '/J0.npy'), src = npy(dossier + '/src.npy'), I2 = npy(dossier + '/I2.npy'), n = J0.length;
const noeud = root.listNodes().find(x => x.getMesh()); const prim = noeud.getMesh().listPrimitives()[0];
for (const sem of prim.listSemantics()) {
  const a = prim.getAttribute(sem); if (sem === 'TANGENT') { prim.setAttribute(sem, null); continue; }
  const es = a.getElementSize(), s0 = a.getArray(), d = new s0.constructor(n * es); for (let i = 0; i < n; i++) for (let e = 0; e < es; e++) d[i * es + e] = s0[src[i] * es + e];
  a.setArray(sem === 'POSITION' ? Pd : sem === 'NORMAL' ? Nd : d);
}
prim.getIndices().setArray(I2);
const jo = new Uint16Array(n * 4), we = new Float32Array(n * 4); for (let i = 0; i < n; i++) { jo[i * 4] = J0[i]; we[i * 4] = 1; }
prim.setAttribute('JOINTS_0', doc.createAccessor().setType('VEC4').setArray(jo).setBuffer(buf)); prim.setAttribute('WEIGHTS_0', doc.createAccessor().setType('VEC4').setArray(we).setBuffer(buf));
if (prim.getMaterial()) prim.getMaterial().setDoubleSided(faces === 'deux');   // (une seule face, comme tous les autres : deux faces = un dessin à part, en deux passes quand il est transparent)
const os = {}, scene = root.listScenes()[0], arm = doc.createNode('Armature'); scene.addChild(arm);
for (const o of rig.os) { const nd = doc.createNode(o.nom), p = o.parent ? rig.os.find(q => q.nom === o.parent).pos : [0, 0, 0]; nd.setTranslation([o.pos[0] - p[0], o.pos[1] - p[1], o.pos[2] - p[2]]); os[o.nom] = nd; (o.parent ? os[o.parent] : arm).addChild(nd); }
const skin = doc.createSkin('golem'); skin.setSkeleton(os[rig.os[0].nom]); const ibm = new Float32Array(16 * rig.os.length);
rig.os.forEach((o, i) => { skin.addJoint(os[o.nom]); ibm.set([1,0,0,0, 0,1,0,0, 0,0,1,0, -o.pos[0], -o.pos[1], -o.pos[2], 1], i * 16); });
skin.setInverseBindMatrices(doc.createAccessor().setType('MAT4').setArray(ibm).setBuffer(buf)); noeud.setSkin(skin); noeud.setTranslation([0, 0, 0]); noeud.setRotation([0, 0, 0, 1]); noeud.setScale([1, 1, 1]); arm.addChild(noeud);
for (const nomClip of Object.keys(rig.clips)) {
  const c = rig.clips[nomClip], an = doc.createAnimation(nomClip), t = doc.createAccessor().setType('SCALAR').setArray(new Float32Array(c.t)).setBuffer(buf);
  for (const [nm, qs] of Object.entries(c.rot)) {
    let bouge = false; for (let i = 0; i < qs.length; i++) if (Math.abs(qs[i][3]) < 0.99999) { bouge = true; break; }
    if (!bouge && nm !== rig.os[0].nom) continue;
    const s = doc.createAnimationSampler().setInput(t).setOutput(doc.createAccessor().setType('VEC4').setArray(new Float32Array(qs.flat())).setBuffer(buf)).setInterpolation('LINEAR');
    an.addSampler(s).addChannel(doc.createAnimationChannel().setTargetNode(os[nm]).setTargetPath('rotation').setSampler(s));
  }
  const s2 = doc.createAnimationSampler().setInput(t).setOutput(doc.createAccessor().setType('VEC3').setArray(new Float32Array(c.bassin.flat())).setBuffer(buf)).setInterpolation('LINEAR');
  an.addSampler(s2).addChannel(doc.createAnimationChannel().setTargetNode(os[rig.os[0].nom]).setTargetPath('translation').setSampler(s2));
}
await doc.transform(prune()); await io.write(sor, doc); console.log('écrit', sor, fs.statSync(sor).size);
