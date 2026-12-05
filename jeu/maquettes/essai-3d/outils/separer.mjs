// separer.mjs <entrée.glb> <sortie A.glb> <sortie B.glb> [axe=z] : un modèle fait de deux objets côte à côte (le cuirassé debout et sa boule) coupé en deux fichiers
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { prune } from '@gltf-transform/functions';
const [ent, sA, sB, axe] = process.argv.slice(2); const ax = { x: 0, y: 1, z: 2 }[axe || 'z']; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
async function garder(cote, sortie) {
  const doc = await io.read(ent); const prim = doc.getRoot().listMeshes()[0].listPrimitives()[0]; const P = prim.getAttribute('POSITION').getArray(), I = prim.getIndices().getArray(), n = P.length / 3;
  // les sommets au même endroit ne font qu'un (les coutures de la texture) ; puis les morceaux qui se tiennent
  const cle = new Map(), id = new Int32Array(n); for (let i = 0; i < n; i++) { const k = Math.round(P[3 * i] * 2e4) + ',' + Math.round(P[3 * i + 1] * 2e4) + ',' + Math.round(P[3 * i + 2] * 2e4); if (!cle.has(k)) cle.set(k, cle.size); id[i] = cle.get(k); }
  const par = new Int32Array(cle.size).map((_, i) => i), tr = i => { while (par[i] !== i) { par[i] = par[par[i]]; i = par[i]; } return i; };
  for (let t = 0; t < I.length; t += 3) { const a = tr(id[I[t]]), b = tr(id[I[t + 1]]), c = tr(id[I[t + 2]]); par[b] = a; par[tr(c)] = a; }
  // le plus grand trou le long de l'axe, vers le milieu
  const vals = Array.from({ length: n }, (_, i) => P[3 * i + ax]).sort((a, b) => a - b); let best = 0, coupe = 0; const lo = vals[0], hi = vals[n - 1];
  for (let i = 1; i < n; i++) { const m = (vals[i] + vals[i - 1]) / 2; if (m > lo + (hi - lo) * 0.2 && m < hi - (hi - lo) * 0.2 && vals[i] - vals[i - 1] > best) { best = vals[i] - vals[i - 1]; coupe = m; } }
  const som = new Map(); for (let i = 0; i < n; i++) { const r = tr(id[i]); const s = som.get(r) || [0, 0]; s[0] += P[3 * i + ax]; s[1]++; som.set(r, s); }
  const out = []; for (let t = 0; t < I.length; t += 3) { const s = som.get(tr(id[I[t]])); if ((s[0] / s[1] < coupe) === (cote < 0)) out.push(I[t], I[t + 1], I[t + 2]); }
  prim.getIndices().setArray(new Uint32Array(out)); await doc.transform(prune({ keepAttributes: false }));
  // (les sommets qui ne servent plus : on recompacte)
  const used = new Set(out), remap = new Map(); let k = 0; for (const i of [...used].sort((a, b) => a - b)) remap.set(i, k++);
  for (const sem of prim.listSemantics()) { const a = prim.getAttribute(sem), es = a.getElementSize(), src = a.getArray(), dst = new src.constructor(k * es); for (const [i, j] of remap) for (let e = 0; e < es; e++) dst[j * es + e] = src[i * es + e]; a.setArray(dst); }
  prim.getIndices().setArray(new Uint32Array(out.map(i => remap.get(i))));
  await io.write(sortie, doc); console.log(sortie.split('/').pop(), 'coupe à', coupe.toFixed(3), '(trou', best.toFixed(3) + ') ;', out.length / 3, 'triangles');
}
await garder(-1, sA); await garder(1, sB);
