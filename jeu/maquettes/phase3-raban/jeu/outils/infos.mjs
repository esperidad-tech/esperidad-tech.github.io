import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import fs from 'fs';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
for (const f of process.argv.slice(2)) {
  let buf = fs.readFileSync(f); if (f.endsWith('.json')) buf = Buffer.from(JSON.parse(buf).glb, 'base64');
  const doc = await io.readBinary(new Uint8Array(buf)); const r = doc.getRoot();
  const anims = r.listAnimations().map(a => a.getName() + ' ' + a.listSamplers()[0]?.getInput().getMax([])[0]?.toFixed(2));
  const nodes = r.listNodes().map(n => n.getName()); const hips = r.listNodes().find(n => /hips/i.test(n.getName()));
  let tri = 0; for (const m of r.listMeshes()) for (const p of m.listPrimitives()) tri += (p.getIndices()?.getCount() || 0) / 3;
  console.log(f.split('/').pop(), '| anims:', anims.join(', '), '| noeuds', nodes.length, '| tri', tri, '| hanches', hips && hips.getTranslation().map(v => +v.toFixed(2)), '| racine', nodes.slice(0, 3).join(','));
}
