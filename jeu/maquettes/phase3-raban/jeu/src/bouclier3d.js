/* ==========================================================
   Le bouclier de runes, en vraie 3D (Romain, 7 déc. 15 h 10 : « une jolie lueur bleue, un joli bouclier, un peu comme le bouclier du
   Sage dans l'enquête 3 […] avec des runes qui tournent […] tu fais un tracking pour que ça traque le personnage en 3D »).
   Repris du dôme du Sage (jeu/donjon/anim/heros/heros-anime.js, H._dome) : un dôme cyan, plus clair sur les bords, des hexagones qui
   montent doucement, les runes du Sage tout autour, un anneau en pointillés au sol, des runes qui s'envolent quand il se lève.
   Il suit le héros (il est posé sur lui à chaque image). Quand la boule de Raban le frappe : il encaisse (un éclat, une onde, il se
   fendille), puis il éclate en éclats bleus ; le héros, dedans, n'a rien.
   ========================================================== */
import * as THREE from 'three';

// les six runes du Sage (H.RUNES), en traits
const RUNES = ['M-6 8 L 0 -8 L 6 8 M-3 2 L 3 2', 'M-4 -8 L -4 8 M-4 -8 L 5 -3 L -4 2', 'M0 -8 L 0 8 M-6 -4 L 6 4 M6 -4 L -6 4',
  'M-6 -6 L 6 6 M-6 6 L 6 -6 M0 -8 L 0 8', 'M-5 -8 L -5 8 M-5 0 L 5 -8 M-5 0 L 5 8', 'M0 -8 L 6 0 L 0 8 L -6 0 Z'];
function tracer(x, d, cx, cy, k) {   // un chemin « M L Z » du Sage, posé en (cx, cy), agrandi k fois
  const m = d.match(/[MLZ]|-?[\d.]+/g); let i = 0, px = 0, py = 0;
  x.beginPath();
  while (i < m.length) {
    const c = m[i++];
    if (c === 'Z') { x.closePath(); continue; }
    px = cx + parseFloat(m[i++]) * k; py = cy + parseFloat(m[i++]) * k;
    if (c === 'M') x.moveTo(px, py); else x.lineTo(px, py);
  }
}
function texRunes() {   // la bande des runes : 12 runes sur toute la largeur (elle fait le tour du dôme)
  const c = document.createElement('canvas'); c.width = 1024; c.height = 96; const x = c.getContext('2d');
  x.lineCap = 'round'; x.lineJoin = 'round';
  for (let i = 0; i < 12; i++) {
    const cx = (i + 0.5) * 1024 / 12, cy = 48;
    x.strokeStyle = 'rgba(80,200,255,0.35)'; x.lineWidth = 14; tracer(x, RUNES[i % 6], cx, cy, 3.6); x.stroke();
    x.strokeStyle = 'rgba(150,235,255,0.7)'; x.lineWidth = 7; tracer(x, RUNES[i % 6], cx, cy, 3.6); x.stroke();
    x.strokeStyle = 'rgba(235,253,255,1)'; x.lineWidth = 3; tracer(x, RUNES[i % 6], cx, cy, 3.6); x.stroke();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t;
}
function texRune(i) {   // une rune seule (celles qui s'envolent)
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
  x.lineCap = 'round'; x.lineJoin = 'round';
  x.strokeStyle = 'rgba(80,200,255,0.4)'; x.lineWidth = 9; tracer(x, RUNES[i], 32, 32, 2.6); x.stroke();
  x.strokeStyle = 'rgba(235,253,255,1)'; x.lineWidth = 3; tracer(x, RUNES[i], 32, 32, 2.6); x.stroke();
  { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
}

const VERT = `varying vec3 vN; varying vec3 vV; varying vec2 vUv; varying vec3 vP;
  void main(){ vUv = uv; vP = position; vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = -mv.xyz; gl_Position = projectionMatrix * mv; }`;
const FRAG_DOME = `uniform float uT, uVis, uFlash, uCasse, uOnde; varying vec3 vN; varying vec3 vV; varying vec2 vUv; varying vec3 vP;
  float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  // la distance au bord d'une case hexagonale
  float hexBord(vec2 p){ p.x *= 1.1547; p.y += mod(floor(p.x), 2.0) * 0.5; p = abs(fract(p) - 0.5); return abs(max(p.x * 1.5 + p.y, p.y * 2.0) - 1.0); }
  // les fêlures : les bords d'un pavage de Voronoï, qui s'allument depuis le point d'impact
  float voro(vec2 p){ vec2 i = floor(p), f = fract(p); float d1 = 8.0, d2 = 8.0;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)); vec2 o = vec2(h21(i + g), h21(i + g + 7.3)); float d = length(g + o - f);
      if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; }
    return d2 - d1; }
  void main(){
    vec3 n = normalize(vN), v = normalize(vV);
    float fr = pow(1.0 - abs(dot(n, v)), 2.2);
    float dos = gl_FrontFacing ? 1.0 : 0.45;   // l'arrière du dôme, plus doux
    vec3 cy = vec3(0.25, 0.8, 1.0), cl = vec3(0.75, 0.97, 1.0);
    vec2 q = vec2(vUv.x * 30.0, vUv.y * 9.0 - uT * 0.55);
    float hx = 1.0 - smoothstep(0.0, 0.12, hexBord(q));
    vec3 col = cy * (0.05 + 1.1 * fr) + cl * hx * (0.12 + 0.5 * fr);
    col += cl * pow(fr, 6.0) * 0.8;
    col += cy * (1.0 - smoothstep(0.0, 0.1, vUv.y)) * 0.9;                     // le pied du dôme brille
    col *= 0.85 + 0.15 * sin(uT * 4.0 + vUv.y * 6.0);
    // l'onde (quand il encaisse) : un anneau de lumière qui court sur le dôme
    float ond = exp(-pow((1.0 - vUv.y) * 1.4 - uOnde, 2.0) / 0.01) * step(0.001, uOnde) * (1.0 - uOnde);
    col += cl * ond * 1.6;
    // les fêlures
    if (uCasse > 0.0) { float e = 1.0 - smoothstep(0.0, 0.05, voro(vec2(vUv.x * 14.0, vUv.y * 6.0))); col += vec3(0.85, 0.98, 1.0) * e * smoothstep(0.0, 1.0, uCasse * 1.6 - (1.0 - vUv.y) * 0.6) * 1.4; }
    col += cl * uFlash * (0.35 + fr);
    gl_FragColor = vec4(col * uVis * dos, 1.0);
  }`;

export function Boucliers(scene, rondTex) {
  const tRunes = texRunes(), tRune = [0, 1, 2, 3, 4, 5].map(texRune);
  const liste = {};
  function creer() {
    const g = new THREE.Group(); g.visible = false; scene.add(g);
    const U = { uT: { value: 0 }, uVis: { value: 0 }, uFlash: { value: 0 }, uCasse: { value: 0 }, uOnde: { value: 0 } };
    const mat = new THREE.ShaderMaterial({ uniforms: U, vertexShader: VERT, fragmentShader: FRAG_DOME, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false });
    const dome = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 14, 0, Math.PI * 2, 0, Math.PI / 2), mat); dome.renderOrder = 8; g.add(dome);
    // la bande des runes, autour du bas du dôme ; elle tourne
    const tb = tRunes.clone(); tb.needsUpdate = true; tb.repeat.set(1, 1);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 0.22, 48, 1, true), new THREE.MeshBasicMaterial({ map: tb, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, color: 0xffffff }));
    band.renderOrder = 9; g.add(band);
    // l'anneau au sol, en pointillés, qui tourne dans l'autre sens
    const ringU = { uT: U.uT, uVis: U.uVis };
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.92, 1.12, 64), new THREE.ShaderMaterial({ uniforms: ringU, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false,
      vertexShader: 'varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'uniform float uT, uVis; varying vec2 vP; void main(){ float a = atan(vP.y, vP.x), r = length(vP); float d = step(0.45, fract(a * 6.3662 - uT * 0.5)); float b = 1.0 - abs(r - 1.02) / 0.1; vec3 c = vec3(0.3, 0.85, 1.0) * (0.25 + 0.75 * d) * b + vec3(0.8, 0.97, 1.0) * pow(max(b, 0.0), 6.0) * 0.6; gl_FragColor = vec4(c * uVis, 1.0); }' }));
    ring.rotation.x = -Math.PI / 2; ring.position.y = 0.015; ring.renderOrder = 7; g.add(ring);
    // les runes qui s'envolent quand il se lève
    const volent = tRune.concat(tRune.slice(0, 3)).map((t, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: t, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); m.renderOrder = 9; m.visible = false; m.userData.a = i / 9 * Math.PI * 2; scene.add(m); return m; });
    // les éclats quand il casse
    const N = 70, pos = new Float32Array(N * 3), vit = [], gp = new THREE.BufferGeometry(); gp.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const eclats = new THREE.Points(gp, new THREE.PointsMaterial({ map: rondTex, color: 0x9fefff, size: 0.09, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
    eclats.frustumCulled = false; eclats.visible = false; eclats.renderOrder = 9; scene.add(eclats);
    for (let i = 0; i < N; i++) vit.push(new THREE.Vector3());
    return { g, U, dome, band, tb, ring, volent, eclats, vit, etat: 'non', t: 0, vis: 0 };
  }
  // r : le rayon (m), ht : la hauteur (m) ; leve : le bouclier est levé ; pos : ses pieds (Vector3)
  function maj(cle, pos, r, ht, leve, dt, t) {
    const b = liste[cle] || (liste[cle] = creer());
    b.U.uT.value = t;
    if (!leve) b.bloque = false;   // (un bouclier cassé ne revient pas tant que celui-là n'est pas fini)
    if (leve && !b.bloque && b.etat !== 'leve' && b.etat !== 'casse') { b.etat = 'leve'; b.t = 0; b.volT = 0; }
    if (!leve && b.etat === 'leve') { b.etat = 'part'; b.t = 0; }
    b.t += dt;
    // il apparaît (il gonfle un peu trop, puis se pose), il vit, il s'efface ; il casse
    let sc = 1, vis = 0;
    if (b.etat === 'leve') { const k = Math.min(1, b.t / 0.5); sc = k < 0.6 ? 0.2 + 0.88 * (k / 0.6) : k < 0.8 ? 1.08 - 0.11 * ((k - 0.6) / 0.2) : 0.97 + 0.03 * ((k - 0.8) / 0.2); vis = Math.min(1, b.t / 0.25); }
    else if (b.etat === 'part') { vis = Math.max(0, 1 - b.t / 0.35); sc = 1 + 0.1 * b.t; if (vis <= 0) b.etat = 'non'; }
    else if (b.etat === 'casse') {
      const k = b.t;
      // (R, 7 déc. 18 h 26) il tient bon pendant que l'énergie s'écrase et coule dessus (il s'illumine, se fendille peu à peu), puis il éclate
      vis = k < 1.45 ? 1 : Math.max(0, 1 - (k - 1.45) / 0.15); b.U.uCasse.value = Math.min(1, k / 1.4); b.U.uOnde.value = Math.min(1, k / 0.6);
      if (k < 1.4) b.U.uFlash.value = Math.max(b.U.uFlash.value, 0.08 + 0.08 * Math.sin(k * 30));
      if (k >= 1.45 && !b.eclate) { b.eclate = true; lancerEclats(b, pos, r, ht); }
      if (k > 2.4) { b.etat = 'non'; b.eclate = false; b.bloque = true; b.U.uCasse.value = 0; b.U.uOnde.value = 0; }
    }
    b.U.uFlash.value = Math.max(0, b.U.uFlash.value - dt * 2.5);
    b.vis = vis; b.U.uVis.value = vis;
    b.g.visible = vis > 0.001; b.g.position.copy(pos);
    b.dome.scale.set(r * sc, ht * sc, r * sc); b.band.scale.set(r * 1.01 * sc, 1, r * 1.01 * sc); b.band.position.y = 0.16 * ht * sc;
    b.ring.scale.setScalar(r * 1.15 * sc);
    b.tb.offset.x = (b.tb.offset.x + dt * 0.06) % 1; b.band.material.opacity = vis;
    // les runes qui s'envolent (1 s)
    if (b.etat === 'leve' && b.volT < 1.2) {
      b.volT += dt;
      b.volent.forEach((m, i) => { const u = (b.volT - i * 0.04) / 1.0; m.visible = u > 0 && u < 1; if (!m.visible) return;
        const a = m.userData.a + u * 1.2; m.position.set(pos.x + Math.cos(a) * r * 0.8, pos.y + 0.1 + u * ht * 1.6, pos.z + Math.sin(a) * r * 0.8);
        m.scale.setScalar(0.22 * r * (0.6 + 0.6 * u)); m.material.opacity = u < 0.25 ? u / 0.25 : 1 - (u - 0.25) / 0.75; m.quaternion.copy(cameraQ); });
    } else b.volent.forEach(m => { m.visible = false; });
    // les éclats
    if (b.eclatT !== undefined && b.eclatT < 1.3) {
      b.eclatT += dt; const p = b.eclats.geometry.attributes.position.array;
      for (let i = 0; i < b.vit.length; i++) { const v = b.vit[i]; v.y -= 4.5 * dt; p[i * 3] += v.x * dt; p[i * 3 + 1] = Math.max(0.02, p[i * 3 + 1] + v.y * dt); p[i * 3 + 2] += v.z * dt; }
      b.eclats.geometry.attributes.position.needsUpdate = true; b.eclats.material.opacity = Math.max(0, 1 - b.eclatT / 1.3); b.eclats.visible = true;
    } else b.eclats.visible = false;
  }
  function lancerEclats(b, pos, r, ht) {
    const p = b.eclats.geometry.attributes.position.array;
    for (let i = 0; i < b.vit.length; i++) {
      const a = Math.random() * Math.PI * 2, e = Math.random() * Math.PI / 2, x = Math.cos(a) * Math.cos(e), y = Math.sin(e), z = Math.sin(a) * Math.cos(e);
      p[i * 3] = pos.x + x * r; p[i * 3 + 1] = pos.y + y * ht; p[i * 3 + 2] = pos.z + z * r;
      b.vit[i].set(x, y * 0.8 + 0.6, z).multiplyScalar(1.2 + Math.random() * 1.8);
    }
    b.eclats.geometry.attributes.position.needsUpdate = true; b.eclatT = 0;
  }
  const cameraQ = new THREE.Quaternion();
  return {
    maj, cameraQ,
    encaisse(cle) { const b = liste[cle]; if (!b) return; b.U.uFlash.value = 0.5; b.etat = 'casse'; b.t = 0; b.eclate = false; },   // la boule le frappe : il tient, se fendille, éclate
    flash(cle) { const b = liste[cle]; if (b) b.U.uFlash.value = 0.8; },
    cacher() { for (const k in liste) { liste[k].g.visible = false; liste[k].eclats.visible = false; liste[k].volent.forEach(m => { m.visible = false; }); } }
  };
}
