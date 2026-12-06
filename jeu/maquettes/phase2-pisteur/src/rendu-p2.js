/* ======================= la phase 2 du Pisteur, en 3D : ce que le combat du Pisteur ne montre pas encore =======================
   - Grosbec de dos, dans la grande porte du temple (le modèle de l'armure de l'essai en vraie 3D, en pièces rigides), son aura de feu ;
   - le rayon d'or qui part d'Elyra et entre dans son dos (Bible § 18.24) ;
   - les orbes (tiers 2), le feu de la vague (tiers 1 et 2), l'éclat des lanternes.
   Le temple lui-même (le cristal de Raban, Elyra, la console, les colonnes) est l'image rendue par Blender (salle/modele.py).
   Les règles sont dans src/phase2.js (window.PH2, window.TP) ; ici, on ne fait que montrer. */
import * as THREE from 'three';
const M = window.__moteur, C3 = window.COMBAT;
const { scene, monde, salle, toile, charger, cam } = M;
const T = M.SJ.temple, J = () => window.JEU;
const G = (x, y, z) => new THREE.Vector3(x, -y, z || 0);
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, doux = t => t * t * (3 - 2 * t);
const GB = { x: T.grosbec.x, y: T.grosbec.y }, HAUT = 5.6, DOS = { x: GB.x, y: GB.y + 0.55, z: HAUT * 0.74 };   // (5,6 pas : imposant ; DOS : la prise du rayon, entre ses épaules)
const ELY = { x: T.elyra.x, y: T.elyra.y, z: 1.95 };

/* ---------- la lumière des personnages : un temple blanc, plus clair que l'arrière-salle de la phase 1 ---------- */
scene.traverse(o => {
  if (o.isHemisphereLight) { o.color.setHex(0xd8d2f0); o.groundColor.setHex(0x6a5848); o.intensity = 1.05; }
  else if (o.isDirectionalLight && o.intensity > 0) { o.color.setHex(0xfff0dc); o.intensity = 0.7; }
});
scene.environmentIntensity = 0.3;

/* ---------- Grosbec ---------- */
const A = { m: null, mix: null, attente: null, gestes: {}, suiveurs: [], retour: -1, retourDe: null, U: null, etourdi: 0, choc: 0, chute: -1, lacet0: 0 };
const place = new THREE.Group(); place.position.copy(G(GB.x, GB.y, 0)); monde.add(place);
const piv = new THREE.Group(); piv.rotation.x = Math.PI / 2; place.add(piv);
const lacet = cl => { const k = cl.tracks.find(k => k.name === 'Hips.quaternion'); if (!k) return 0; let y = 0, w = 0; for (let i = 0; i < k.values.length; i += 4) { y += k.values[i + 1]; w += k.values[i + 3]; } return 2 * Math.atan2(y, w); };
charger('armure.json', g => {
  const m = g.scene; A.m = m; A.U = salle.eclairage();
  m.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = false; o.frustumCulled = false;
    if (o.material && o.material.isMeshStandardMaterial) { o.material.envMapIntensity = 0.5; o.material.color.multiplyScalar(0.85); o.material.emissiveIntensity = 1.4; salle.eclairer(o.material, A.U); } } });
  m.scale.setScalar(HAUT / 3.0); piv.add(m);
  m.traverse(o => { if (o.userData && o.userData.suit) { const c = m.getObjectByName(o.userData.suit); if (c) A.suiveurs.push([o, c, o.quaternion.clone(), o.userData.part]); } });
  if (g.animations.length) {
    A.mix = new THREE.AnimationMixer(m); const a = A.mix.clipAction(g.animations[0]); a.timeScale = 0.6; a.play(); A.attente = a;
    A.lacet0 = -lacet(g.animations[0]); m.rotation.y = A.lacet0 + Math.PI;   // (son attente le tourne un peu : on le remet droit… et DE DOS)
  }
  const aligner = c => {   // (chaque geste, tourné comme son attente)
    const d = lacet(g.animations[0]) - lacet(c), qd = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), d), qk = new THREE.Quaternion(), vk = new THREE.Vector3();
    for (const k of c.tracks) { if (k.name === 'Hips.quaternion') for (let i = 0; i < k.values.length; i += 4) qk.fromArray(k.values, i).premultiply(qd).toArray(k.values, i);
      if (k.name === 'Hips.position') for (let i = 0; i < k.values.length; i += 3) vk.fromArray(k.values, i).applyQuaternion(qd).toArray(k.values, i); } };
  for (const [nom, f, ts] of [['pied', 'armure-pied.json', 0.9], ['sort', 'armure-sort.json', 0.8], ['main', 'armure-main-d.json', 0.8], ['coup', 'armure-coup.json', 0.85]])
    charger(f, p => { if (p.animations[0] && A.mix) { const c = p.animations[0]; aligner(c); const a = A.mix.clipAction(c); a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = false; a.timeScale = ts; A.gestes[nom] = a; } }, e => console.error(e));
  charger('armure-parle.json', p => { if (p.animations[0] && A.mix) { const c = THREE.AnimationUtils.subclip(p.animations[0], 'parle', 0, 150, 30); c.tracks = c.tracks.filter(t => !t.name.startsWith('Hips.position')); aligner(c);
    const a = A.mix.clipAction(c); a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = false; a.timeScale = 0.6; A.gestes.parle = a; } }, e => console.error(e));
  M.pret('grosbec');
}, e => { console.error(e); M.pret('grosbec'); });
function geste(nom) {
  const a = A.gestes[nom]; if (!a || !A.attente || A.chute >= 0) return;
  if (A.retourDe && A.retourDe !== a) A.retourDe.fadeOut(0.3);
  a.reset().setEffectiveWeight(1).fadeIn(0.35).play(); A.attente.fadeOut(0.35); A.retourDe = a; A.retour = a.getClip().duration / a.timeScale - 0.45;
}

/* ---------- des sprites qui brillent ---------- */
const texRond = (c0, c1) => toile(128, 128, x => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, c0); g.addColorStop(0.35, c1); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
const lueur = (tex, s, add = true, profondeur = true) => { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, depthTest: profondeur, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, toneMapped: false })); sp.scale.set(s, s, 1); monde.add(sp); return sp; };
const T_FEU = texRond('rgba(255,236,190,1)', 'rgba(255,120,30,.55)'), T_OR = texRond('rgba(255,250,220,1)', 'rgba(255,196,80,.55)'), T_ROUGE = texRond('rgba(255,230,220,1)', 'rgba(255,60,40,.55)');
const T_FLAMME = toile(64, 128, x => { x.beginPath(); x.moveTo(32, 4); x.bezierCurveTo(46, 30, 60, 54, 56, 82); x.bezierCurveTo(52, 118, 12, 118, 8, 82); x.bezierCurveTo(4, 54, 18, 30, 32, 4);
  const g = x.createLinearGradient(0, 120, 0, 4); g.addColorStop(0, 'rgba(255,250,215,1)'); g.addColorStop(0.3, 'rgba(255,196,70,.95)'); g.addColorStop(0.65, 'rgba(255,96,24,.75)'); g.addColorStop(1, 'rgba(190,24,8,0)'); x.fillStyle = g; x.fill(); });

/* ---------- des flammes en nuage de points : un seul dessin pour toutes ---------- */
const T_FLC = toile(128, 128, x => { x.translate(32, 0); x.beginPath(); x.moveTo(32, 4); x.bezierCurveTo(46, 30, 60, 54, 56, 82); x.bezierCurveTo(52, 118, 12, 118, 8, 82); x.bezierCurveTo(4, 54, 18, 30, 32, 4);
  const g = x.createLinearGradient(0, 120, 0, 4); g.addColorStop(0, 'rgba(255,250,215,1)'); g.addColorStop(0.3, 'rgba(255,190,60,.97)'); g.addColorStop(0.65, 'rgba(255,90,20,.85)'); g.addColorStop(1, 'rgba(190,24,8,0)'); x.fillStyle = g; x.fill(); });
function nuee(n, taille) {
  const geo = new THREE.BufferGeometry(), pos = new Float32Array(n * 3), col = new Float32Array(n * 4);
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.BufferAttribute(col, 4));
  const mat = new THREE.PointsMaterial({ map: T_FLC, size: taille, sizeAttenuation: true, vertexColors: true, transparent: true, depthWrite: false, toneMapped: false, alphaTest: 0.02 });
  const pts = new THREE.Points(geo, mat); pts.frustumCulled = false; pts.renderOrder = 4; monde.add(pts);
  return { pts, pos, col, n, maj() { mat.size = taille * cam.projectionMatrix.elements[5]; geo.attributes.position.needsUpdate = true; geo.attributes.color.needsUpdate = true; } };
}
const setP = (N, i, x, y, z, a, k) => { const v = G(x, y, z); N.pos[i * 3] = v.x; N.pos[i * 3 + 1] = v.y; N.pos[i * 3 + 2] = v.z; N.col[i * 4] = k; N.col[i * 4 + 1] = k; N.col[i * 4 + 2] = k; N.col[i * 4 + 3] = a; };
/* ---------- l'aura de feu : des flammes qui montent autour de ses pieds, une lueur dans son dos ---------- */
const NA = 96, AU = nuee(NA, 1.05), auraF = [];
for (let i = 0; i < NA; i++) auraF.push({ a: Math.PI * (i + 0.5) / NA + (Math.random() - 0.5) * 0.05, r: 0.6 + Math.random() * 0.75, ph: Math.random() * 7, v: 0.7 + Math.random() * 0.6 });
const auraHalo = lueur(T_FEU, 7.5); auraHalo.position.copy(G(GB.x, GB.y + 1.2, 2.6));
/* ---------- le rayon d'Elyra : une colonne de lumière d'or, qui coule d'elle vers le dos de l'armure ---------- */
const R = { k: 1 };
{
  const a = G(ELY.x, ELY.y, ELY.z), b = G(DOS.x, DOS.y, DOS.z), d = b.clone().sub(a), L = d.length();
  const mk = (r, alpha, vit) => {
    const geo = new THREE.CylinderGeometry(r, r * 0.85, L, 16, 1, true); geo.translate(0, L / 2, 0);
    const mat = new THREE.ShaderMaterial({ uniforms: { t: { value: 0 }, k: { value: 1 }, al: { value: alpha }, vit: { value: vit } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false,
      vertexShader: 'varying vec2 vU; varying vec3 vN; varying vec3 vV; void main(){ vU = uv; vN = normalize(normalMatrix * normal); vec4 p = modelViewMatrix * vec4(position, 1.0); vV = normalize(-p.xyz); gl_Position = projectionMatrix * p; }',
      fragmentShader: `uniform float t; uniform float k; uniform float al; uniform float vit; varying vec2 vU; varying vec3 vN; varying vec3 vV;
        void main(){ float bord = pow(abs(dot(vN, vV)), 1.6); float flux = 0.55 + 0.45 * sin(vU.y * 38.0 - t * vit) * sin(vU.y * 13.0 - t * vit * 0.6 + vU.x * 6.283);
          float bouts = smoothstep(0.0, 0.05, vU.y) * smoothstep(1.0, 0.94, vU.y);
          vec3 c = mix(vec3(1.0, 0.62, 0.18), vec3(1.0, 0.95, 0.75), bord);
          gl_FragColor = vec4(c * flux * bord * al * k * bouts, 1.0); }` });
    const mesh = new THREE.Mesh(geo, mat); mesh.position.copy(a); mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize()); mesh.frustumCulled = false; mesh.renderOrder = 6; monde.add(mesh); return mesh;
  };
  R.coeur = mk(0.09, 1.5, 9); R.gaine = mk(0.34, 0.55, 5);
  R.depart = lueur(T_OR, 1.6); R.depart.position.copy(a); R.arrivee = lueur(T_OR, 2.2); R.arrivee.position.copy(b);
}
/* ---------- l'orbe ---------- */
const OR = { m: new THREE.Mesh(new THREE.SphereGeometry(0.3, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffd060, toneMapped: false })), halo: lueur(T_OR, 1.8, false), coul: null };
OR.m.visible = false; OR.halo.visible = false; monde.add(OR.m);
const eclats = [];
function eclat(x, y, z, tex, s, vie) { const sp = lueur(tex, s); sp.position.copy(G(x, y, z)); eclats.push({ sp, vie, max: vie, s }); }
/* ---------- les flammes de la vague : sur toute la bande qui brûle, et serrées sur le front ---------- */
const NV = 300, VG = nuee(NV, 1.1), vgF = [];
for (let i = 0; i < NV; i++) vgF.push({ a: Math.random() * Math.PI, u: i < 110 ? 1 - Math.random() * 0.08 : Math.random(), ph: Math.random() * 7 });
/* ---------- ce que les règles demandent ---------- */
window.P3D = {
  pied: () => geste('pied'), sort: () => geste('sort'), lache: () => geste('main'), colere: () => geste('parle'),
  etourdi: () => { A.etourdi = 1; eclat(DOS.x, DOS.y, DOS.z, T_FEU, 6, 0.6); },
  touche: () => { A.choc = 1; },
  brise: () => { eclat(DOS.x, DOS.y, DOS.z, T_OR, 9, 0.9); eclat(DOS.x, DOS.y + 0.4, DOS.z - 1, T_FEU, 6, 0.7); },
  tiers: () => { A.etourdi = 0; A.chute = -1; },
  tombe: () => { A.chute = 0; A.etourdi = 0; },
  lanterne: c => { const L = c === 'or' ? T.lanternes.or_ : T.lanternes.rouge; eclat(L[0], L[1], 2.3, c === 'or' ? T_OR : T_ROUGE, 4, 0.8); },
  orbeBoum: B => { eclat(B.x - J().DX, B.y, Math.max(0.5, B.z), B.coul === 'or' ? T_OR : T_ROUGE, 5, 0.6); }
};

/* ---------- à chaque image, après les golems ---------- */
const _v = new THREE.Vector3();
const avant = C3.apres;
C3.apres = (dt, t) => {
  avant(dt, t);
  const j = J(), PH = window.PH2; if (!j || !PH) return;
  /* Grosbec : son attente, ses gestes ; étourdi, il vacille ; touché, il tressaille ; à la fin, il tombe en avant, dans la place */
  if (A.m) {
    if (A.retour >= 0 && (A.retour -= dt) <= 0) { A.retour = -1; A.attente.reset().fadeIn(0.6).play(); if (A.retourDe) A.retourDe.fadeOut(0.6); A.retourDe = null; }
    if (A.mix) A.mix.update(dt * (A.chute >= 0 ? 0.3 : 1));
    for (const [o, c, q0, k] of A.suiveurs) o.quaternion.copy(q0).slerp(c.quaternion, k);
    const et = PH.etat === 'frappe' ? 1 : 0; A.etourdi += (et - A.etourdi) * Math.min(1, dt * 3);
    A.choc = Math.max(0, A.choc - dt * 5);
    let rx = 0, ry = 0, z = 0;
    if (A.etourdi > 0.01) { rx += A.etourdi * 0.07 * Math.sin(t * 2.1); ry += A.etourdi * 0.06 * Math.sin(t * 1.3 + 1); z -= A.etourdi * 0.25; }
    rx += A.choc * 0.05 * Math.sin(t * 40);
    if (A.chute >= 0) { A.chute += dt; const u = doux(clamp(A.chute / 1.6, 0, 1)); rx -= u * 1.2; z -= u * 1.4; }
    place.rotation.set(rx, ry, 0); place.position.z = z;
    salle.majEclairage(A.U, GB.x, GB.y + 1.5, 3.0);
  }
  /* l'aura */
  const k = PH.auraK || 0;
  for (let i = 0; i < NA; i++) {
    const f = auraF[i], u = (t * f.v + f.ph) % 1, x = GB.x + Math.cos(f.a) * (1.1 + f.r * 1.2), y = GB.y + 0.3 + Math.sin(f.a) * f.r * 1.4;
    setP(AU, i, x, y, 0.45 + u * 1.1, k * Math.sin(u * Math.PI) * 0.9, 1);
  }
  AU.pts.visible = k > 0.02; if (AU.pts.visible) AU.maj();
  auraHalo.material.opacity = k * (0.5 + 0.12 * Math.sin(t * 5));
  /* le rayon d'Elyra */
  const rv = PH.fini ? 0 : 1; R.k += (rv - R.k) * Math.min(1, dt * 1.5);
  for (const m of [R.coeur, R.gaine]) { m.material.uniforms.t.value = t; m.material.uniforms.k.value = R.k * (0.85 + 0.15 * Math.sin(t * 3)); m.visible = R.k > 0.01; }
  R.depart.material.opacity = R.k * 0.8; R.arrivee.material.opacity = R.k * (0.7 + 0.3 * Math.sin(t * 6));
  /* l'orbe */
  const B = PH.orbe;
  if (B) {
    const c = B.coul === 'or' ? 0xffd060 : 0xff4a30; if (OR.coul !== c) { OR.coul = c; OR.m.material.color.setHex(c); OR.halo.material.map = B.coul === 'or' ? T_OR : T_ROUGE; OR.halo.material.needsUpdate = true; }
    const vie = clamp(B.t / 10, 0, 1), bat = 1 + 0.18 * Math.sin(t * (6 + vie * 18));
    OR.m.position.copy(G(B.x - j.DX, B.y, (B.porte ? 2.3 : Math.max(0.35, B.z)) + 0.05 * Math.sin(t * 3))); OR.m.scale.setScalar(bat * (1 + vie * 0.3));
    OR.halo.position.copy(OR.m.position); OR.halo.scale.setScalar((1.6 + vie * 1.4) * bat); OR.halo.material.opacity = 0.8;
    OR.m.visible = OR.halo.visible = true;
  } else OR.m.visible = OR.halo.visible = false;
  /* la vague de flammes : des flammes sur la bande qui brûle, coupées derrière ce qui est haut */
  const W = PH.vg, PV = window.P2P_V;
  if (W && PV) {
    const r1 = W.t * PV.v, r0 = Math.max(0.4, r1 - PV.v * PV.brule), TP = window.TP;
    for (let i = 0; i < NV; i++) {
      const f = vgF[i], r = r0 + (r1 - r0) * f.u, x = TP.ax + Math.cos(f.a) * r, y = TP.ay + Math.sin(f.a) * r;
      const ok = r1 > 0.5 && r > 0.4 && !j.horsSalle(x, y, 0.15) && !j.abrite(x, y);
      const vie = f.u > 0.9 ? 1 : 0.35 + 0.65 * f.u, fl = 0.75 + 0.25 * Math.sin(t * 15 + f.ph * 9);
      setP(VG, i, x - j.DX, y, 0.45 * fl + (f.u > 0.9 ? 0.15 : 0), ok ? 0.9 * vie * fl : 0, 1);
    }
    VG.pts.visible = true; VG.maj();
  } else VG.pts.visible = false;
  /* les éclats */
  for (let i = eclats.length - 1; i >= 0; i--) { const e = eclats[i]; e.vie -= dt; const u = 1 - e.vie / e.max; e.sp.scale.setScalar(e.s * (0.6 + u)); e.sp.material.opacity = Math.max(0, 1 - u); if (e.vie <= 0) { monde.remove(e.sp); e.sp.material.dispose(); eclats.splice(i, 1); } }
};
