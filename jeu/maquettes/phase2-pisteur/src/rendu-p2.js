/* ======================= la phase 2 du Pisteur, en 3D : ce que le combat du Pisteur ne montre pas encore =======================
   - Grosbec de dos, dans la grande porte du temple (le modèle de l'armure de l'essai en vraie 3D, en pièces rigides), son aura de feu ;
   - le rayon d'or qui part d'Elyra et entre dans son dos (Bible § 18.24) ;
   - les orbes (tiers 2), le feu de la vague (tiers 1 et 2), l'éclat des lanternes.
   Le temple lui-même (le cristal de Raban, Elyra, la console, les colonnes) est l'image rendue par Blender (salle/modele.py).
   Les règles sont dans src/phase2.js (window.PH2, window.TP) ; ici, on ne fait que montrer. */
import * as THREE from 'three';
const M = window.__moteur, C3 = window.COMBAT;
const { scene, monde, salle, toile, charger, cam, fondMat, rendu, prendre, rendreL } = M;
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
  /* GROSBEC ABÎMÉ (Romain, 8 déc. : « il faut Grosbec abîmé en tiers 2 ») : les deux modèles abîmés de l'essai (armure2.json : un peu détruit ;
     armure3.json : très abîmé, sans casque, sans bras droit), montés sur le même squelette, comme chez ceux de devant (essai-3d, peaux) */
  { let P0 = null; m.traverse(o => { if (o.isSkinnedMesh && !P0) P0 = o; }); A.peaux = { 1: P0 };
    if (P0) for (const n of [2, 3]) charger('armure' + n + '.json', g2 => {
      let s2 = null; g2.scene.traverse(o => { if (o.isSkinnedMesh && !s2) s2 = o; }); if (!s2) return;
      const mt = s2.material; if (mt.isMeshStandardMaterial) { mt.envMapIntensity = 0.5; mt.color.multiplyScalar(0.8); mt.emissiveIntensity = n === 2 ? 2 : 1.4; salle.eclairer(mt, A.U); }
      const q = new THREE.SkinnedMesh(s2.geometry, mt); q.name = 'armure' + n; q.position.copy(P0.position); q.quaternion.copy(P0.quaternion); q.scale.copy(P0.scale);
      q.castShadow = false; q.receiveShadow = false; q.frustumCulled = false; q.visible = false; q.layers.mask = P0.layers.mask; P0.parent.add(q); q.bind(P0.skeleton, P0.bindMatrix);
      for (const x of [mt.map, mt.emissiveMap, mt.metalnessMap, mt.roughnessMap]) if (x) try { rendu.initTexture(x); } catch (_) {}
      A.peaux[n] = q;
    }, e => console.warn('armure' + n + '.json', e)); }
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
/* ---------- la nappe de feu (Romain, 6 déc., 17 h 56 : « beaucoup plus jolie, comme la phase 2 de l'autre côté ») : la vidéo Higgsfield du feu
   sur ce temple (salle/feu/preparer_feu.py), lue en même temps que les règles (window.PH2.vg) ; le fond la montre (src/fond-p2.py) ---------- */
const U2 = fondMat.uniforms;
const NAP = { el: document.createElement('video'), tex: null, abri: null, lum: null, k: 0, av: 0 };
window.__nap = NAP;
NAP.el.muted = true; NAP.el.playsInline = true; NAP.el.setAttribute('playsinline', ''); NAP.el.preload = 'auto'; NAP.el.crossOrigin = 'anonymous';
{ const srcV = NAP.el.canPlayType('video/mp4') ? 'temple/feu/feu.mp4' : 'temple/feu/feu.webm';
  /* chargée en entier en mémoire : on peut se placer à n'importe quel instant, même si le serveur ne sait pas envoyer un morceau du fichier */
  fetch(srcV).then(r => r.ok ? r.blob() : Promise.reject(r.status)).then(bl => { NAP.el.src = URL.createObjectURL(bl); NAP.el.load(); }).catch(() => { NAP.el.src = srcV; }); }
NAP.tex = new THREE.VideoTexture(NAP.el); NAP.tex.colorSpace = THREE.NoColorSpace; NAP.tex.minFilter = NAP.tex.magFilter = THREE.LinearFilter; NAP.tex.generateMipmaps = false;
new THREE.TextureLoader().load('temple/feu/feu-ref.jpg', tx => { tx.colorSpace = THREE.NoColorSpace; tx.minFilter = THREE.LinearFilter; tx.generateMipmaps = false; U2.p2ref.value = tx; });
U2.p2vid.value = NAP.tex;
for (const ev of ['seeked', 'loadeddata']) NAP.el.addEventListener(ev, () => { NAP.tex.needsUpdate = true; });   /* (arrêtée et placée à un instant : l'image change quand même) */
{ const amorcer = () => { try { const pr = NAP.el.play(); if (pr && pr.then) pr.then(() => { if (!window.PH2 || !window.PH2.vg) NAP.el.pause(); }).catch(() => {}); } catch (_) {} window.removeEventListener('pointerdown', amorcer, true); };
  window.addEventListener('pointerdown', amorcer, true); }   /* (iPhone : un film n'a pas d'image tant qu'il n'a pas joué une fois) */
function carteAbris() {   /* les abris, en pas de la salle (x de -2 à 34, y de 0 à 23, au dixième de pas) : le fond y garde le marbre */
  const j = J(); if (!j || !j.abrite) return null;
  const nx = 360, ny = 230, d = new Uint8Array(nx * ny * 4);
  const b = new Float32Array(nx * ny), c = new Float32Array(nx * ny), R = 6;   /* (un bord doux : la flamme du bord peut onduler) */
  for (let iy = 0; iy < ny; iy++) for (let ix = 0; ix < nx; ix++) b[iy * nx + ix] = j.abrite(-2 + (ix + 0.5) * 0.1 + j.DX, (iy + 0.5) * 0.1) ? 1 : 0;
  for (let iy = 0; iy < ny; iy++) for (let ix = 0; ix < nx; ix++) { let s_ = 0, n_ = 0; for (let k = -R; k <= R; k++) { const q = ix + k; if (q >= 0 && q < nx) { s_ += b[iy * nx + q]; n_++; } } c[iy * nx + ix] = s_ / n_; }   /* (des bords doux : une bande de 0,4 pas) */
  for (let iy = 0; iy < ny; iy++) for (let ix = 0; ix < nx; ix++) { let s_ = 0, n_ = 0; for (let k = -R; k <= R; k++) { const q = iy + k; if (q >= 0 && q < ny) { s_ += c[q * nx + ix]; n_++; } } const v = Math.round(255 * s_ / n_), k4 = (iy * nx + ix) * 4; d[k4] = d[k4 + 1] = d[k4 + 2] = v; d[k4 + 3] = 255; }
  const tx = new THREE.DataTexture(d, nx, ny); tx.minFilter = tx.magFilter = THREE.LinearFilter; tx.needsUpdate = true; return tx;
}
/* ---------- la danse : des étincelles quand les anneaux éclatent (un seul nuage de points, réutilisé) ---------- */
const T_ETI = toile(32, 32, x => { const g = x.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, 'rgba(255,255,240,1)'); g.addColorStop(0.3, 'rgba(255,220,140,.9)'); g.addColorStop(1, 'rgba(255,120,30,0)'); x.fillStyle = g; x.fillRect(0, 0, 32, 32); });
const ETI = (() => { const n = 420, geo = new THREE.BufferGeometry(), pos = new Float32Array(n * 3), col = new Float32Array(n * 4);
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.BufferAttribute(col, 4));
  const mat = new THREE.PointsMaterial({ map: T_ETI, size: 0.22, sizeAttenuation: true, vertexColors: true, transparent: true, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending });
  const pts = new THREE.Points(geo, mat); pts.frustumCulled = false; pts.renderOrder = 5; monde.add(pts);
  return { n, pos, col, geo, mat, p: Array.from({ length: n }, () => ({ vie: 0 })), i: 0 }; })();
function etincelle(x, y, z, vx, vy, vz, vie, c, g = 7) { const e = ETI.p[ETI.i = (ETI.i + 1) % ETI.n]; Object.assign(e, { x, y, z, vx, vy, vz, vie, max: vie, c, g }); }
const C_OR = [1, 0.8, 0.35], C_FEU = [1, 0.35, 0.08], C_BLEU = [0.45, 0.9, 1];
/* ---------- la console (Romain, 6 déc., 17 h 56 : « qu'elle soit mieux indiquée… on peut l'esquiver sans la voir et ne pas savoir quoi faire
   du code ») : quand le code est crié, une colonne de lumière bleue monte de la console, ses trois symboles s'envolent du haut de l'écran
   jusqu'à elle et flottent au-dessus ; hors de l'écran, une flèche au bord la montre ---------- */
const CO = T.console, COX = (CO.x0 + CO.x1) / 2 + 0.15, COY = (CO.y0 + CO.y1) / 2;
const T_COL = toile(64, 256, x => { const im = x.createImageData(64, 256);   /* (un rai de lumière : un cœur blanc-bleu, des bords bleus, il s'efface en montant) */
  for (let yy = 0; yy < 256; yy++) for (let xx = 0; xx < 64; xx++) { const u = Math.abs(xx - 31.5) / 32, v = 1 - yy / 255, k = (yy * 64 + xx) * 4;
    const coeur = Math.exp(-u * u / 0.012), halo = Math.exp(-u * u / 0.12), haut = Math.pow(1 - v, 1.6) * (0.35 + 0.65 * Math.min(1, v * 8));
    im.data[k] = 255 * Math.min(1, 0.35 * halo + 0.85 * coeur); im.data[k + 1] = 255 * Math.min(1, 0.8 * halo + 0.9 * coeur); im.data[k + 2] = 255 * Math.min(1, halo + coeur); im.data[k + 3] = 255 * Math.min(1, (0.55 * halo + coeur) * haut); }
  x.putImageData(im, 0, 0); });
const COL = new THREE.Sprite(new THREE.SpriteMaterial({ map: T_COL, transparent: true, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending }));
COL.center.set(0.5, 0); COL.position.copy(G(COX, COY, 0.2)); COL.renderOrder = 6; COL.visible = false; monde.add(COL); window.__col = COL;
const GUI = { el: document.getElementById('p2guide'), sym: null, k: 0 };
const _p = new THREE.Vector3();
function ecranDe(x, y, z) { _p.copy(G(x, y, z)).applyMatrix4(monde.matrixWorld).project(cam); const r = rendu.domElement.getBoundingClientRect(); return { x: r.left + (_p.x + 1) / 2 * r.width, y: r.top + (1 - _p.y) / 2 * r.height, w: r.width, h: r.height, l: r.left, t: r.top, z: _p.z }; }
function envoler(sym, cible) {   /* les trois symboles quittent ceux de devant (en haut) et filent vers la console */
  const tetes = document.querySelectorAll('#p2devant .hero b');
  sym.forEach((s_, i) => { const src = tetes[i]; if (!src) return; const r = src.getBoundingClientRect(), e = document.createElement('div'); e.className = 'p2vol'; e.textContent = s_;
    e.style.left = (r.left + r.width / 2) + 'px'; e.style.top = (r.top + r.height / 2) + 'px'; document.body.appendChild(e);
    requestAnimationFrame(() => requestAnimationFrame(() => { e.style.transitionDelay = (0.25 + i * 0.12) + 's'; e.style.left = (cible.x + (i - 1) * 34) + 'px'; e.style.top = (cible.y - 30) + 'px'; e.style.transform = 'translate(-50%,-50%) scale(0.8)'; }));
    setTimeout(() => e.remove(), 1700 + i * 120); });
}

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
  if (A.m && A.peaux) {   /* le modèle du tiers (au GO, pendant qu'il se relève, il change) */
    const voulu = Math.min(3, PH.etat === 'transfo' ? PH.tiers + 1 : PH.tiers), P_ = A.peaux;
    if (voulu !== A.forme && (P_[voulu] || voulu === 1)) {
      const monte = A.forme && voulu > A.forme; A.forme = voulu; for (const n in P_) if (P_[n]) P_[n].visible = +n === voulu;
      if (monte) { A.choc = 1; eclat(DOS.x, DOS.y, DOS.z, T_FEU, 10, 1.0); eclat(DOS.x, DOS.y + 0.3, DOS.z - 1.2, T_OR, 8, 0.9);
        for (let i = 0; i < 60; i++) { const a = Math.random() * 6.283, v = 2 + Math.random() * 4; etincelle(DOS.x + (Math.random() - 0.5), DOS.y, DOS.z - Math.random() * 1.5, Math.cos(a) * v, Math.random() * 1.5, Math.sin(a) * v * 0.6 + 1.5, 0.6 + Math.random() * 0.6, i % 3 ? C_FEU : C_OR); } }
    }
    if (A.forme >= 2 && A.chute < 0 && (A.etiT = (A.etiT || 0) - dt) <= 0) {   /* (abîmé : des étincelles qui fuient de ses fissures, de plus en plus souvent) */
      A.etiT = (A.forme >= 3 ? 0.4 : 0.75) * (0.6 + Math.random() * 0.8);
      const L = A.osEti || (A.osEti = ['Spine02', 'Spine', 'LeftShoulder', 'RightShoulder', 'Hips', 'LeftLeg', 'RightLeg', 'LeftForeArm'].map(n => A.m.getObjectByName(n)).filter(Boolean));
      if (L.length) { L[(Math.random() * L.length) | 0].getWorldPosition(_v); monde.worldToLocal(_v); const x = _v.x, y = -_v.y, z = _v.z;
        for (let i = 0; i < 9; i++) { const a = Math.random() * 6.283, v = 1 + Math.random() * 2.6; etincelle(x, y, z, Math.cos(a) * v, Math.sin(a) * v * 0.6, 0.5 + Math.random() * 2.2, 0.35 + Math.random() * 0.4, i % 3 ? C_FEU : C_OR); } }
    }
  }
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
  /* la nappe de feu : la vidéo suit l'horloge des règles ; avant, les abris s'éclairent ; le feu éclaire le Pisteur quand il n'est pas à l'abri */
  const W = PH.vg, PV = window.P2P_V;
  if ((PH.avert || W) && !NAP.abri) { NAP.abri = carteAbris(); if (NAP.abri) U2.p2abri.value = NAP.abri; }
  NAP.av += ((PH.avert || (W && W.t < 0.6) ? 1 : 0) - NAP.av) * Math.min(1, dt * 5);
  if (W && PV) {
    /* (8 déc.) la vidéo de la rivière de lave, telle quelle ; quand la salle est pleine, elle défile deux fois moins vite pendant que le rideau
       l'efface du haut vers le bas (salle/feu/feu.json : T0, S1, K, rideau) */
    const F = window.P2P_FEUJ, sf = W.t, du = NAP.el.duration || 8.04;
    const tw = !F ? sf + 1 : sf <= F.S1 ? F.T0 + sf : F.T0 + F.S1 + (sf - F.S1) * F.K, rate = F && sf > F.S1 ? F.K : 1;
    if (NAP.el.playbackRate !== rate) { try { NAP.el.playbackRate = rate; } catch (_) {} }
    if (NAP.el.paused && !window.__p2seek) { try { NAP.el.currentTime = Math.min(tw, du - 0.05); NAP.el.play().catch(() => {}); } catch (_) {} }
    if (window.__p2seek || Math.abs(NAP.el.currentTime - tw) > 0.25) { try { NAP.el.currentTime = Math.min(tw, du - 0.05); } catch (_) {} }
    NAP.k = Math.min(1, sf / 0.25) * (F ? clamp((F.duree - sf) / 0.3, 0, 1) : clamp((du - tw) / 0.3, 0, 1));
    const L = F ? F.lumiere[clamp(Math.round(sf / F.dl), 0, F.lumiere.length - 1)] : 0.5;
    U2.p2v.value.set(NAP.k, NAP.av, 1, L);
    const Rd = F && F.rideau;
    U2.p2rid.value.set(Rd && sf >= Rd.sw ? Rd.y0 + clamp((sf - Rd.sw) / Rd.dw, 0, 1) * (Rd.y1 - Rd.y0) : -1e4, sf, Rd ? Rd.plume : 26, Rd ? 1 : 0);
    /* des braises qui montent de la nappe (autour du Pisteur, là où le feu est passé, pas dans les abris) */
    if (j.feuEn) { const P_ = j.P; let nb = Math.min(5, Math.floor(dt * 30 * NAP.k + Math.random()));   /* (peu : c'est la vidéo qui fait le feu) */
      while (nb-- > 0) { const x = P_.x + (Math.random() - 0.5) * 22, y = P_.y + (Math.random() - 0.62) * 15;
        if (!j.feuEn(x, y, sf) || j.abrite(x, y)) continue;
        etincelle(x - j.DX, y, 0.05, (Math.random() - 0.5) * 0.5, (Math.random() - 0.5) * 0.3, 0.6 + Math.random() * 1.3, 0.7 + Math.random() * 0.9, Math.random() < 0.6 ? C_FEU : C_OR, -0.5); } }
    if (!NAP.lum && prendre) NAP.lum = prendre(0xff7a2a, 0, 7);
    if (NAP.lum) { const P_ = j.P, abri = j.abrite(P_.x, P_.y); NAP.lum.position.copy(G(P_.x - j.DX, P_.y + 0.6, 1.6)); NAP.lum.intensity = 34 * L * NAP.k * (abri ? 0.35 : 1) * (0.85 + 0.15 * Math.sin(t * 17)); }
  } else {
    U2.p2v.value.set(0, NAP.av, 0, 0); U2.p2rid.value.w = 0;
    if (!NAP.el.paused) { NAP.el.pause(); try { NAP.el.playbackRate = 1; NAP.el.currentTime = window.P2P_FEUJ ? window.P2P_FEUJ.T0 : 1; } catch (_) {} }
    if (NAP.lum) { NAP.lum.intensity = 0; if (rendreL) rendreL(NAP.lum); NAP.lum = null; }
  }
  /* la danse des anneaux : l'énergie dans le sol (le fond), des étincelles quand ils éclatent */
  const Z = PH.danse, PD = window.P2P && window.P2P.danse, TPj = window.TP;
  if (Z && PD && TPj) {
    const T_ = PD.dure / PD.motif.length, sur = PD.motif[Z.k], al = Z.explose ? Math.max(0, 1 - (Z.st - T_ * PD.alerte) * 3) : clamp(Z.st / (T_ * PD.alerte), 0, 1);
    const fl = Z.explose ? Math.exp(-(Z.st - T_ * PD.alerte) * 4) : 0;
    U2.p2an.value.set(TPj.ax - j.DX, TPj.ay, TPj.aura, PD.w); U2.p2anB.value.set(sur, al, fl, PD.n);
    if (Z.explose && !Z.eti) { Z.eti = true;
      for (let n = 0; n < 140; n++) { const k_ = Math.floor(Math.random() * PD.n); if (k_ === sur) continue; const r = TPj.aura + (k_ + Math.random()) * PD.w, a = Math.random() * Math.PI;
        const x = TPj.ax - j.DX + Math.cos(a) * r, y = TPj.ay + Math.sin(a) * r; if (x < -1.4 || x > 33.2 || y > 22.2) continue;
        etincelle(x, y, 0.1, (Math.random() - 0.5) * 1.6, (Math.random() - 0.5) * 1.6, 2.5 + Math.random() * 3.5, 0.6 + Math.random() * 0.7, Math.random() < 0.5 ? C_OR : C_FEU); } }
    if (!Z.explose) { Z.eti = false; if (Math.random() < dt * 40 * al) { const k_ = Math.floor(Math.random() * PD.n); if (k_ !== sur) { const r = TPj.aura + (k_ + Math.random()) * PD.w, a = Math.random() * Math.PI;
      etincelle(TPj.ax - j.DX + Math.cos(a) * r, TPj.ay + Math.sin(a) * r, 0.05, 0, 0, 0.8 + Math.random(), 0.5 + Math.random() * 0.4, Math.random() < 0.5 ? C_OR : C_FEU); } } }
  } else if (U2.p2anB.value.y + U2.p2anB.value.z > 0) { U2.p2anB.value.y = Math.max(0, U2.p2anB.value.y - dt * 3); U2.p2anB.value.z = Math.max(0, U2.p2anB.value.z - dt * 4); }
  { let vu = false;
    for (let i = 0; i < ETI.n; i++) { const e = ETI.p[i], o = i * 3, c = i * 4;
      if (e.vie > 0) { e.vie -= dt; e.vz -= e.g * dt; e.x += e.vx * dt; e.y += e.vy * dt; e.z = Math.max(0.02, e.z + e.vz * dt); const v = G(e.x, e.y, e.z), a = Math.max(0, e.vie / e.max);
        ETI.pos[o] = v.x; ETI.pos[o + 1] = v.y; ETI.pos[o + 2] = v.z; ETI.col[c] = e.c[0]; ETI.col[c + 1] = e.c[1]; ETI.col[c + 2] = e.c[2]; ETI.col[c + 3] = a; vu = true; }
      else ETI.col[c + 3] = 0; }
    ETI.geo.attributes.position.needsUpdate = ETI.geo.attributes.color.needsUpdate = true; ETI.mat.size = 0.22 * cam.projectionMatrix.elements[5] / 4.4; }
  /* la console : la colonne de lumière, les symboles au-dessus, la flèche au bord de l'écran */
  { const attend = PH.etat === 'chasse' && (!!PH.sym || !!PH.aQuatre) && !PH.ouvert && !(PH.mortT > 0) && !PH.fini;   /* (à quatre : toujours ; on ne sait pas quand ils crient) */
    GUI.k += ((attend ? 1 : 0) - GUI.k) * Math.min(1, dt * 4);
    COL.visible = GUI.k > 0.02; COL.scale.set(1.9 + 0.2 * Math.sin(t * 4), 9, 1); COL.material.opacity = GUI.k * (0.85 + 0.15 * Math.sin(t * 5));
    if (attend && Math.random() < dt * 14) etincelle(COX + (Math.random() - 0.5) * 0.6, COY + (Math.random() - 0.5) * 0.4, 0.3, 0, 0, 1.5 + Math.random() * 1.5, 1.2 + Math.random() * 0.6, C_BLEU, -0.4);   /* (des étincelles bleues qui montent dans le rai) */
    if (GUI.el) {
      const e = ecranDe(COX, COY, CO.h + 2.2), m = 44, dedans = e.z < 1 && e.x > e.l + m && e.x < e.l + e.w - m && e.y > e.t + m + 40 && e.y < e.t + e.h - m;
      if (PH.sym && PH.sym !== GUI.sym) { GUI.sym = PH.sym; GUI.el.querySelector('.bulle').innerHTML = PH.sym.map(s_ => '<b>' + s_ + '</b>').join(''); envoler(PH.sym, dedans ? e : { x: clamp(e.x, e.l + 60, e.l + e.w - 60), y: clamp(e.y, e.t + 90, e.t + e.h - 60) }); }
      if (!PH.sym && GUI.sym !== 'tetes') { GUI.sym = 'tetes'; GUI.el.querySelector('.bulle').innerHTML = ['🎸', '🦉', '⚗️'].map(s_ => '<b>' + s_ + '</b>').join(''); }   /* (à quatre : leurs trois têtes — « ici, le code de tes amis ») */
      GUI.el.classList.toggle('on', GUI.k > 0.05); GUI.el.style.opacity = GUI.k;
      if (GUI.k > 0.05) {
        const x = dedans ? e.x : clamp(e.x, e.l + 95, e.l + e.w - 95), y = dedans ? e.y : clamp(e.y, e.t + 150, e.t + e.h - 120);
        GUI.el.style.left = x + 'px'; GUI.el.style.top = y + 'px'; GUI.el.classList.toggle('bord', !dedans);
        const fl_ = GUI.el.querySelector('.fleche'); fl_.style.transform = dedans ? '' : 'rotate(' + (Math.atan2(e.y - y, e.x - x) * 180 / Math.PI - 90) + 'deg)';
      }
    }
  }
  /* les éclats */
  for (let i = eclats.length - 1; i >= 0; i--) { const e = eclats[i]; e.vie -= dt; const u = 1 - e.vie / e.max; e.sp.scale.setScalar(e.s * (0.6 + u)); e.sp.material.opacity = Math.max(0, 1 - u); if (e.vie <= 0) { monde.remove(e.sp); e.sp.material.dispose(); eclats.splice(i, 1); } }
};
