/* ==========================================================
   Raban plus impressionnant (Romain, 7 déc. 15 h 10 : « le modèle de Raban n'est pas terrible […] pas très impressionnant […] des
   effets qui lui tournent autour […] un côté un petit peu corbeau […] le côté magique ») :
   - des AILES DE CORBEAU dans son dos : des plumes noires bordées d'énergie rouge, qui battent lentement ; grandes ouvertes quand il
     prépare un gros sort ;
   - des FILETS D'ÉNERGIE qui lui tournent autour (comme des rubans de liquide rouge) ; ils s'enroulent vers lui quand il se concentre ;
   - des PLUMES NOIRES qui se détachent et tombent en tournoyant ;
   - un CERCLE DE RUNES rouges au sol, sous lui, qui tourne (plus vite et plus fort quand il prépare).
   Tout est dessiné par le calcul (pas de vidéo : rien ne peut être « coupé »).
   ========================================================== */
import * as THREE from 'three';

function texPlume(energie) {   // une plume de corbeau, debout (la tige au milieu, les barbes de chaque côté)
  const c = document.createElement('canvas'); c.width = 64; c.height = 256; const x = c.getContext('2d');
  const forme = () => { x.beginPath(); x.moveTo(32, 250); x.bezierCurveTo(4, 200, 2, 70, 32, 6); x.bezierCurveTo(62, 70, 60, 200, 32, 250); x.closePath(); };
  if (energie) {   // la lueur d'énergie autour de la plume (ajoutée par-dessus)
    x.save(); forme(); x.clip(); x.filter = 'blur(3px)'; x.strokeStyle = 'rgba(255,40,25,0.9)'; x.lineWidth = 9; forme(); x.stroke(); x.restore();
    const b = x.createLinearGradient(0, 0, 0, 256); b.addColorStop(0, 'rgba(255,90,60,0.9)'); b.addColorStop(0.35, 'rgba(255,40,30,0.25)'); b.addColorStop(1, 'rgba(255,40,30,0)');
    x.save(); forme(); x.clip(); x.fillStyle = b; x.globalAlpha = 0.6; x.fillRect(0, 0, 64, 90); x.restore();
    { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
  }
  const g = x.createLinearGradient(0, 0, 64, 0); g.addColorStop(0, '#06030a'); g.addColorStop(0.5, '#1a1022'); g.addColorStop(1, '#06030a');
  forme(); x.fillStyle = g; x.fill();
  x.save(); forme(); x.clip();
  x.strokeStyle = 'rgba(120,70,140,0.35)'; x.lineWidth = 1;
  for (let y = 20; y < 250; y += 6) { x.beginPath(); x.moveTo(32, y); x.lineTo(2, y - 16); x.moveTo(32, y); x.lineTo(62, y - 16); x.stroke(); }
  const r = x.createLinearGradient(0, 0, 0, 256); r.addColorStop(0, 'rgba(255,40,30,0.55)'); r.addColorStop(0.3, 'rgba(255,40,30,0)'); x.fillStyle = r; x.fillRect(0, 0, 64, 256);
  x.restore();
  x.strokeStyle = 'rgba(160,120,170,0.8)'; x.lineWidth = 2; x.beginPath(); x.moveTo(32, 250); x.lineTo(32, 10); x.stroke();
  { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
}
function texCercle() {   // le cercle de runes, au sol
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.translate(256, 256);
  x.strokeStyle = 'rgba(255,70,50,1)'; x.shadowColor = 'rgba(255,40,30,1)'; x.shadowBlur = 10;
  x.lineWidth = 5; x.beginPath(); x.arc(0, 0, 240, 0, 7); x.stroke();
  x.lineWidth = 3; x.beginPath(); x.arc(0, 0, 205, 0, 7); x.stroke();
  x.lineWidth = 2; x.beginPath(); x.arc(0, 0, 120, 0, 7); x.stroke();
  // une étoile à sept branches
  x.lineWidth = 3; x.beginPath(); for (let i = 0; i <= 7; i++) { const a = i * 3 * Math.PI * 2 / 7 - Math.PI / 2; x.lineTo(Math.cos(a) * 200, Math.sin(a) * 200); } x.stroke();
  // les runes, entre les deux grands cercles
  x.font = 'bold 26px serif'; x.fillStyle = 'rgba(255,120,100,1)'; x.textAlign = 'center'; x.textBaseline = 'middle';
  const R = 'ᚱᚨᛒᚨᚾᛟᚹᛁᚾᛞᛋᛏᚲᚷᚺᛗᛚᛜᛝᛃ';
  for (let i = 0; i < 20; i++) { const a = i / 20 * Math.PI * 2; x.save(); x.rotate(a); x.fillText(R[i], 0, -222); x.restore(); }
  { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
}

export function AuraRaban(scene, rondTex) {
  const g = new THREE.Group(); scene.add(g);
  const tP = texPlume(false), tE = texPlume(true);
  const matP = new THREE.MeshBasicMaterial({ map: tP, transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });   // (7 déc. 18 h 26 : plus d'« alphaTest » ni d'écriture de profondeur, qui faisaient scintiller les plumes qui se croisent)
  const matPT = new THREE.MeshBasicMaterial({ map: tP, transparent: true, alphaTest: 0.25, side: THREE.DoubleSide, toneMapped: false });
  const matE = new THREE.MeshBasicMaterial({ map: tE, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, color: 0xffffff });
  const geoP = new THREE.PlaneGeometry(1, 1); geoP.translate(0, 0.5, 0);   // (la plume pousse depuis sa base)
  // ---- les ailes de corbeau, vues de face : du haut du dos, un bord qui part vers le bout de l'aile ; les grandes plumes (rémiges)
  //      pendent dessous, de plus en plus longues et couchées vers le bout ; une rangée de petites plumes (couvertures) par-dessus ----
  const ailes = [-1, 1].map(cote => {
    const pivot = new THREE.Group(); g.add(pivot);
    const plumes = [];
    for (let r = 0; r < 2; r++) {
      const n = r === 0 ? 11 : 8;
      for (let i = 0; i < n; i++) {
        const k = i / (n - 1);
        const L = r === 0 ? 0.55 + 0.75 * Math.pow(k, 1.2) : 0.32 + 0.12 * k;
        const m = new THREE.Mesh(geoP, matP), e = new THREE.Mesh(geoP, matE);
        m.renderOrder = 2 + r * 0.5 + i * 0.01; e.renderOrder = 4 + r * 0.5 + i * 0.01;   // (toujours le même ordre : les grandes, puis les petites, puis leur lueur)
        const s = new THREE.Group(); s.add(m); s.add(e);
        m.scale.set(L * 0.26, L, 1); e.scale.set(L * 0.26, L, 1);
        s.userData = { k, r, L, cote };
        pivot.add(s); plumes.push(s);
      }
    }
    return { pivot, plumes, cote };
  });
  // ---- les filets d'énergie qui tournent autour de lui ----
  const NF = 6, NP = 44;
  const filets = [];
  const matF = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, side: THREE.DoubleSide,
    uniforms: { uF: { value: 1 } },
    vertexShader: 'attribute float a; attribute float s; varying float vA; varying float vS; void main(){ vA = a; vS = s; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform float uF; varying float vA; varying float vS; void main(){ float bord = 1.0 - abs(vS); float c = pow(bord, 1.5) * vA; vec3 col = vec3(1.0, 0.12, 0.07) * c + vec3(1.0, 0.45, 0.35) * pow(bord, 6.0) * vA * vA * 0.5; gl_FragColor = vec4(col * uF, 1.0); }' });
  for (let f = 0; f < NF; f++) {
    const geo = new THREE.BufferGeometry(), pos = new Float32Array(NP * 2 * 3), a = new Float32Array(NP * 2), s = new Float32Array(NP * 2), idx = [];
    for (let i = 0; i < NP; i++) { a[i * 2] = a[i * 2 + 1] = Math.pow(1 - i / (NP - 1), 1.4); s[i * 2] = -1; s[i * 2 + 1] = 1; if (i < NP - 1) { const q = i * 2; idx.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } }
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('a', new THREE.BufferAttribute(a, 1)); geo.setAttribute('s', new THREE.BufferAttribute(s, 1)); geo.setIndex(idx);
    const m = new THREE.Mesh(geo, matF); m.frustumCulled = false; m.renderOrder = 6; scene.add(m);
    filets.push({ m, ph: f * 1.7 + Math.random(), w: 1.6 + (f % 3) * 0.45, h: (f % 2 ? 1 : -1), r: 0.75 + (f % 3) * 0.22 });
  }
  // ---- les plumes qui tombent ----
  const tombent = [];
  for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(geoP, matPT); m.renderOrder = 3; scene.add(m); tombent.push({ m, t: Math.random() * 4, vie: 3 + Math.random() * 2 }); }
  // ---- l'énergie aspirée : des étincelles qui montent du sol tout autour et filent vers sa poitrine, quand il prépare ----
  const NA = 90, posA = new Float32Array(NA * 3), aspi = [];
  const geoA = new THREE.BufferGeometry(); geoA.setAttribute('position', new THREE.BufferAttribute(posA, 3));
  const matA = new THREE.PointsMaterial({ map: rondTex, color: 0xff3a28, size: 0.12, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
  const pointsA = new THREE.Points(geoA, matA); pointsA.frustumCulled = false; pointsA.renderOrder = 6; scene.add(pointsA);
  for (let i = 0; i < NA; i++) aspi.push({ t: Math.random(), vie: 0.9 + Math.random() * 0.8, a: Math.random() * 6.28, r: 3 + Math.random() * 3.5 });
  // ---- le cercle de runes au sol ----
  const cercle = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: texCercle(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, color: 0xffffff }));
  cercle.rotation.x = -Math.PI / 2; cercle.renderOrder = 1; scene.add(cercle);

  const _c = new THREE.Vector3(), _q = new THREE.Quaternion(), _v = new THREE.Vector3(), _d = new THREE.Vector3(), _w = new THREE.Vector3();
  let angCercle = 0, ouv = 0, phBat = 0, phF = 0, grossit = 0;
  // p : le Perso de Raban ; taille : son échelle ; charge : 0 (calme) → 1 (il prépare un gros sort) ; cam : la caméra ; t, dt
  function maj(p, taille, charge, cam, t, dt, visible) {
    g.visible = visible; cercle.visible = visible; filets.forEach(f => { f.m.visible = visible; }); tombent.forEach(f => { f.m.visible = visible; });
    if (!visible) return;
    const dos = p.point('Spine02'), racine = p.racine.position, a = p.a;
    const avant = _d.set(Math.sin(a), 0, Math.cos(a)), cote = _w.set(Math.cos(a), 0, -Math.sin(a));
    // (R, 7 déc. 18 h 26) les ailes ont deux formes : au calme, à moitié fermées ; quand il prépare et lance un gros sort, il les ouvre grand
    // (en un peu moins d'une demi-seconde, en douceur) ; elles battent lentement, toujours à la même vitesse (avant, la vitesse changeait
    // avec la préparation : elles tremblaient dans tous les sens)
    const veut = charge > 0.15 ? 1 : 0; ouv += (veut - ouv) * Math.min(1, dt * 5);
    const o = ouv * ouv * (3 - 2 * ouv);
    phBat += dt * 1.25; const bat = Math.sin(phBat) * (0.035 + 0.025 * o);
    ailes.forEach(A => {
      A.pivot.position.copy(dos).addScaledVector(avant, -0.18 * taille); A.pivot.position.y += 0.12 * taille;
      A.pivot.rotation.set(0, a, 0); A.pivot.scale.setScalar(taille);
      A.plumes.forEach(s => {
        const { k, r } = s.userData, c = A.cote;
        // le bord de l'aile : à moitié fermée, il part vers le bas, près du corps ; grande ouverte, il part loin, en arc, levé
        const lx0 = 0.1 + 0.62 * k, ly0 = 0.22 - 0.42 * k;
        const lx1 = 0.12 + 1.35 * k, ly1 = 0.08 + 0.5 * Math.sin(k * Math.PI * 0.75) + 0.22 * k;
        const lx = lx0 + (lx1 - lx0) * o, ly = ly0 + (ly1 - ly0) * o + bat * k * 1.2;
        // les plumes pendent sous le bord : presque droites (fermée), en éventail couché vers l'extérieur (ouverte)
        const ang0 = 0.05 + 0.4 * k, ang1 = 0.18 + 1.2 * Math.pow(k, 1.3);
        s.position.set(c * lx, ly - (r ? 0.02 : 0), -0.05 * k + (r ? 0.03 : 0) - 0.06 * (1 - o) * k);
        s.rotation.set(0.12, 0, Math.PI + c * (ang0 + (ang1 - ang0) * o + bat * 0.5 * k));
      });
    });
    matE.opacity = 0.4 + 0.6 * o; matE.color.setRGB(1, 1, 1);
    // les filets : des rubans qui tournent autour de lui, de plus en plus près et vite quand il se concentre
    const centre = _c.copy(dos); const vue = cam.position;
    matF.uniforms.uF.value = 0.75 + 0.5 * charge; grossit += (charge - grossit) * Math.min(1, dt * 3); phF += dt;
    filets.forEach(f => {
      const pos = f.m.geometry.attributes.position.array, om = f.w, rr = f.r * taille * (1 + 0.12 * grossit), haut = 1.05 * taille;
      let px = 0, py = 0, pz = 0;
      for (let i = 0; i < NP; i++) {
        const tt = phF - i * 0.022, th = f.ph + om * tt * f.h;
        const x = centre.x + Math.cos(th) * rr * (1 + 0.15 * Math.sin(tt * 1.3 + f.ph));
        const y = centre.y + Math.sin(th * 0.5 + f.ph * 2.0 + tt * 0.7) * haut * 0.85 - 0.1 * taille;
        const z = centre.z + Math.sin(th) * rr * 0.8;
        // la largeur du ruban, de face à la caméra
        _v.set(x - (i ? px : x), y - (i ? py : y), z - (i ? pz : z)); if (i === 0) _v.set(-Math.sin(th), 0, Math.cos(th));
        const vx = vue.x - x, vy = vue.y - y, vz = vue.z - z;
        let nx = _v.y * vz - _v.z * vy, ny = _v.z * vx - _v.x * vz, nz = _v.x * vy - _v.y * vx; const nl = Math.hypot(nx, ny, nz) || 1;
        const w = 0.045 * taille * (1 - i / NP) * (1 + 1.6 * grossit); nx *= w / nl; ny *= w / nl; nz *= w / nl;
        pos[i * 6] = x - nx; pos[i * 6 + 1] = y - ny; pos[i * 6 + 2] = z - nz; pos[i * 6 + 3] = x + nx; pos[i * 6 + 4] = y + ny; pos[i * 6 + 5] = z + nz;
        px = x; py = y; pz = z;
      }
      f.m.geometry.attributes.position.needsUpdate = true;
    });
    // les plumes qui tombent
    tombent.forEach((f, i) => {
      f.t += dt;
      if (f.t > f.vie) { f.t = 0; f.vie = 2.5 + Math.random() * 2; f.x0 = (Math.random() - 0.5) * 2.6 * taille; f.y0 = (0.9 + Math.random() * 1.2) * taille; f.z0 = -0.3 * taille - Math.random() * 0.3; f.ph = Math.random() * 6; }
      const u = f.t / f.vie, x = racine.x + (f.x0 || 0) + Math.sin(f.t * 2.1 + (f.ph || 0)) * 0.25 * taille, y = racine.y + (f.y0 || 1) - u * 1.4 * taille, z = racine.z + (f.z0 || 0);
      f.m.position.set(x, Math.max(0.03, y), z); f.m.quaternion.copy(cam.quaternion); f.m.rotateZ(f.t * 2.4 + (f.ph || 0) + Math.sin(f.t * 3) * 0.6);
      const sc = 0.16 * taille * (u < 0.1 ? u / 0.1 : u > 0.8 ? (1 - u) / 0.2 : 1); f.m.scale.set(sc * 0.3, sc, 1);
    });
    // l'énergie aspirée (seulement quand il prépare)
    pointsA.visible = charge > 0.05;
    if (pointsA.visible) {
      aspi.forEach((q, i) => {
        q.t += dt / q.vie;
        if (q.t >= 1) { q.t = 0; q.a = Math.random() * 6.28; q.r = (3 + Math.random() * 3.5) * Math.max(1, taille / 1.6); }
        const u = q.t * q.t, rr = q.r * (1 - u), a2 = q.a + u * 2.2;
        posA[i * 3] = centre.x + Math.cos(a2) * rr; posA[i * 3 + 1] = 0.05 + (centre.y - 0.05) * Math.pow(q.t, 1.6) + Math.sin(q.t * 3.14) * 0.6 * taille; posA[i * 3 + 2] = centre.z + Math.sin(a2) * rr * 0.7;
      });
      geoA.attributes.position.needsUpdate = true; matA.opacity = Math.min(1, charge * 1.4); matA.size = 0.1 * taille * (0.7 + 0.6 * charge);
    }
    // le cercle de runes, au sol, sous lui
    angCercle += dt * 0.3;
    cercle.position.set(racine.x, 0.02, racine.z); cercle.rotation.z = angCercle; cercle.scale.setScalar(3.4 * taille * (1 + 0.12 * charge));
    cercle.material.opacity = 0.22 + 0.6 * charge;
    cercle.material.color.setRGB(1, 0.25 + 0.08 * Math.sin(t * 6), 0.2);
  }
  return { maj, cercle };
}
