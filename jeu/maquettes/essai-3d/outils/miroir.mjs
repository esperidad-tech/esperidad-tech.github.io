// miroir.mjs <mouvement.glb> <sortie.glb>
// Le même mouvement, vu dans un miroir : ce que faisait le bras droit, c'est le bras gauche qui le fait (5 déc. : Grosbec lève la main
// glacée — la gauche — et la main brûlante — la droite — avec UN seul mouvement de la bibliothèque, 8 crédits au lieu de 16).
// Comme recaler.mjs : chaque os tourne, dans le repère de l'armature, à partir de SA pose de repos ; ici l'os « Left… » prend le tour de
// l'os « Right… » retourné dans le miroir (x → −x), et inversement ; le bassin se déplace en miroir. Ça ne suppose pas que les repères des
// os de gauche et de droite soient faits pareil, seulement que la pose de repos soit symétrique.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { prune } from '@gltf-transform/functions';
const [src, sor] = process.argv.slice(2);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const S = await io.read(src);
const mul = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
const inv = q => [-q[0], -q[1], -q[2], q[3]];
const norm = q => { const l = Math.hypot(...q) || 1; return q.map(v => v / l); };
const slerp = (a, b, u) => { let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]; if (d < 0) { b = b.map(v => -v); d = -d; }
  if (d > 0.9995) return norm(a.map((v, i) => v + (b[i] - v) * u)); const th = Math.acos(d), s = Math.sin(th);
  return a.map((v, i) => (Math.sin((1 - u) * th) * v + Math.sin(u * th) * b[i]) / s); };
const reflet = q => [q[0], -q[1], -q[2], q[3]];   // (un tour vu dans le miroir x → −x)
const autre = n => n.startsWith('Left') ? 'Right' + n.slice(4) : n.startsWith('Right') ? 'Left' + n.slice(5) : n;
const nodes = S.getRoot().listNodes(), hips = nodes.find(n => n.getName() === 'Hips'), OS = new Map();
const visiter = (n, p) => { OS.set(n.getName(), { node: n, parent: p }); for (const c of n.listChildren()) visiter(c, n.getName()); }; visiter(hips, null);
const ordre = [...OS.keys()];
const Wr = new Map(); for (const [n, o] of OS) { const l = o.node.getRotation(); Wr.set(n, o.parent ? norm(mul(Wr.get(o.parent), l)) : l); }
const anim = S.getRoot().listAnimations()[0];
const pistes = {}; for (const ch of anim.listChannels()) { const n = ch.getTargetNode().getName(); (pistes[n] ||= {})[ch.getTargetPath()] = ch; }
const temps = Array.from(pistes.Hips.rotation.getSampler().getInput().getArray());
function lire(ch, t, k) { const s = ch.getSampler(), ti = s.getInput().getArray(), v = s.getOutput().getArray(); let i = 0; while (i < ti.length - 1 && ti[i + 1] < t) i++;
  const j = Math.min(i + 1, ti.length - 1), u = j === i ? 0 : Math.min(1, Math.max(0, (t - ti[i]) / (ti[j] - ti[i]))), a = Array.from(v.slice(i * k, i * k + k)), b = Array.from(v.slice(j * k, j * k + k));
  return k === 4 ? slerp(a, b, u) : a.map((x, q) => x + (b[q] - x) * u); }
const sortie = Object.fromEntries(ordre.map(n => [n, []])), bassin = [], T0 = hips.getTranslation();
for (const t of temps) {
  const W = new Map(), D = new Map(), W2 = new Map();
  for (const n of ordre) { const o = OS.get(n), q = pistes[n] && pistes[n].rotation ? lire(pistes[n].rotation, t, 4) : o.node.getRotation(); W.set(n, o.parent ? norm(mul(W.get(o.parent), q)) : q); D.set(n, mul(W.get(n), inv(Wr.get(n)))); }
  for (const n of ordre) { const m = OS.has(autre(n)) ? autre(n) : n, w = norm(mul(reflet(D.get(m)), Wr.get(n))); W2.set(n, w); const p = OS.get(n).parent; sortie[n].push(...norm(p ? mul(inv(W2.get(p)), w) : w)); }
  const T = pistes.Hips.translation ? lire(pistes.Hips.translation, t, 3) : T0; bassin.push(T0[0] - (T[0] - T0[0]), T[1], T[2]);
}
const faits = new Set();
for (const ch of anim.listChannels()) { const n = ch.getTargetNode().getName(), p = ch.getTargetPath(), s = ch.getSampler();
  if (p === 'rotation' && sortie[n]) { s.setInput(s.getInput().clone().setArray(new Float32Array(temps))); s.setOutput(s.getOutput().clone().setArray(new Float32Array(sortie[n]))); s.setInterpolation('LINEAR'); faits.add(n); }
  else if (p === 'translation' && n === 'Hips') { s.setInput(s.getInput().clone().setArray(new Float32Array(temps))); s.setOutput(s.getOutput().clone().setArray(new Float32Array(bassin))); s.setInterpolation('LINEAR'); }
  else { ch.dispose(); s.dispose(); } }
const sans = ordre.filter(n => !faits.has(n) && faits.has(autre(n)));
if (sans.length) console.log('*** os sans piste, dont le jumeau en a une (leur mouvement est perdu) :', sans.join(', '));
await S.transform(prune());
await io.write(sor, S);
console.log('miroir :', ordre.length, 'os ;', temps.length, 'images ;', temps[temps.length - 1].toFixed(2), 's');
