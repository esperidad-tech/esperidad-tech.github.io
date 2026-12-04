// amplifier.mjs <entrée.glb> <sortie.glb> <a> : des coups plus amples (Romain, 4 décembre : « des mouvements un peu plus amples
// des bras… on dirait qu'il a des tout petits bras, juste devant lui »). Les temps ne bougent pas (le combo reste le même).
// Chaque os du bras qui frappe, des épaules et du buste tourne plus loin : sa rotation, prise depuis la pose du début du morceau
// joué (a, en secondes), est multipliée (l'angle × k, autour du même axe). Au temps a, rien ne change : le coup part de la même pose.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
const [ent, sor, A, Kbras] = process.argv.slice(2); const a = +A, kb = +(Kbras || 1.6);
// (le bras droit, qui tient la dague, le plus ; l'avant-bras et la main un peu : un coude trop poussé se tordrait à l'envers)
const K = { RightShoulder: 1 + (kb - 1) * 0.8, RightArm: kb, RightForeArm: 1 + (kb - 1) * 0.4, RightHand: 1 + (kb - 1) * 0.3,
  Spine: 1 + (kb - 1) * 0.5, Spine01: 1 + (kb - 1) * 0.5, Spine02: 1 + (kb - 1) * 0.5,
  LeftShoulder: 1 + (kb - 1) * 0.4, LeftArm: 1 + (kb - 1) * 0.5 };
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(ent);
const mul = (p, q) => [p[3] * q[0] + p[0] * q[3] + p[1] * q[2] - p[2] * q[1], p[3] * q[1] - p[0] * q[2] + p[1] * q[3] + p[2] * q[0],
  p[3] * q[2] + p[0] * q[1] - p[1] * q[0] + p[2] * q[3], p[3] * q[3] - p[0] * q[0] - p[1] * q[1] - p[2] * q[2]];
const conj = q => [-q[0], -q[1], -q[2], q[3]];
const norm = q => { const n = Math.hypot(...q); return q.map(v => v / n); };
function puissance(d, k) {   // (la rotation d, son angle multiplié par k)
  if (d[3] < 0) d = d.map(v => -v);
  const s = Math.hypot(d[0], d[1], d[2]); if (s < 1e-9) return [0, 0, 0, 1];
  const ang = 2 * Math.atan2(s, d[3]) * k, h = Math.sin(ang / 2) / s; return [d[0] * h, d[1] * h, d[2] * h, Math.cos(ang / 2)];
}
let n = 0;
for (const anim of doc.getRoot().listAnimations()) for (const c of anim.listChannels()) {
  const nom = c.getTargetNode().getName(), k = K[nom]; if (!k || c.getTargetPath() !== 'rotation') continue;
  const s = c.getSampler(), t = s.getInput().getArray(), out = s.getOutput(), v = out.getArray().slice();
  let i0 = 0; for (let i = 0; i < t.length; i++) if (Math.abs(t[i] - a) < Math.abs(t[i0] - a)) i0 = i;
  const qr = norm([v[i0 * 4], v[i0 * 4 + 1], v[i0 * 4 + 2], v[i0 * 4 + 3]]), qri = conj(qr);
  for (let i = 0; i < t.length; i++) {
    const q = norm([v[i * 4], v[i * 4 + 1], v[i * 4 + 2], v[i * 4 + 3]]);
    const r = norm(mul(qr, puissance(mul(qri, q), k)));
    v.set(r, i * 4);
  }
  out.setArray(v); n++;
}
await io.write(sor, doc); console.log('amplifié :', n, 'os, a =', a, 'k bras =', kb);
