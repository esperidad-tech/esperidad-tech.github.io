/* ==========================================================
   Phase 3 contre Raban — LE MONDE EN 3D (7 décembre)
   La peinture de la salle explosée (Higgsfield, 6348 × 2688) sert de fond ; une caméra calée sur son sol peint
   (outils/camera.py : focale 4800 px, plongée 26°, hauteur 6,8 m) pose dessus les vrais modèles 3D :
   les quatre héros (ceux de l'essai en vraie 3D), le villageois de la tablette (Tripo + Higgsfield), Raban (Tripo + Higgsfield)
   dans sa forme d'énergie (une enveloppe rouge, des volutes autour des membres, la colonne d'énergie filmée par Higgsfield).
   Les objets peints qui passent devant les personnages (la statue d'Elyra, la fontaine, la lanterne) sont des découpes
   posées à leur profondeur. La grosse zone : les fissures du sol qui s'allument, puis la vidéo d'éruption (Seedance,
   calée au pixel sur la peinture) et le sol qui flambe, sauf à l'endroit sûr.
   Le reste (les éclairs, les attaques, les bulles, le haut de l'écran) est dessiné par-dessus, dans dessin3d.js.
   Pas (règles) → monde : X = x − 12, Z = y − 24, en mètres.
   ========================================================== */
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

const IW = 6348, IH = 2688, HAUT = 883, F = 4800,   // HAUT : le ciel ajouté au-dessus de la peinture (Nano Banana, pour que Raban tienne dans l'écran)
      CX = IW / 2, CY = IH / 2, PITCH = 26 * Math.PI / 180, HC = 6.8;
const OXP = 12, OYP = 24;
const TAU = Math.PI * 2;
const PARTS = ['tete', 'torse', 'brasG', 'brasD', 'jambeG', 'jambeD'];
// les parties vues de l'écran : Raban nous fait face, son bras droit est à gauche de l'écran
const OS_PART = { tete: ['Head'], torse: ['Spine02', 'Spine01'], brasG: ['RightForeArm', 'RightArm'], brasD: ['LeftForeArm', 'LeftArm'], jambeG: ['RightLeg', 'RightUpLeg'], jambeD: ['LeftLeg', 'LeftUpLeg'] };
const VILLAGEOIS_DE = { alchimiste: 'gaspard', barde: 'melusine', pisteur: 'tim', sage: 'odette' };   // (C) un villageois par tablette
const ECH = 0.55;   // (R, 7 déc. 14 h 14) « les personnages beaucoup trop gros par rapport à la salle : il faut les réduire presque de moitié »
const TAILLE_HEROS = 1.55 / 1.5 * ECH;

const can = document.getElementById('c3');
const R = new THREE.WebGLRenderer({ canvas: can, antialias: true, powerPreference: 'high-performance' });
R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.05; R.autoClear = false;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(30, 1, 0.5, 200);
cam.position.set(0, HC, 0); cam.rotation.set(-PITCH, 0, 0); cam.updateMatrixWorld(true);
let W = 1, H = 1, DPR = 1, PL = { ox: 0, oy: 0, s: 1 };
const horloge = { t: 0 };

/* ---------- la projection : la caméra de la peinture, posée sur l'écran ---------- */
function placer(w, h, dpr, hautSur) {
  W = w; H = h; DPR = dpr; const marge = (hautSur || 0) + 17;   // (7 déc.) sous la barre de vie de Raban (et sous la barre de l'appli, s'il y en a une)
  let s = Math.max(W / IW, H / (IH + HAUT));
  if (W / (s * IW) < 0.8) s = W / (0.8 * IW);          // jamais moins de 80 % de la largeur de la salle (tablette)
  const ox = (W - IW * s) / 2;
  const oy = H - IH * s;                                 // le bas de la peinture en bas de l'écran ; au-dessus, le ciel (puis la nuit)
  PL = { ox, oy, s };
  R.setPixelRatio(dpr); R.setSize(W, H, false);
  fondU.uRes.value.set(W * dpr, H * dpr); fondU.uDpr.value = dpr; fondU.uEcran.value.set(W, H);
  // (R, 7 déc. 14 h 14) Raban en entier à l'écran, le plus grand possible : sa tête (et ses pics) sous la barre de vie ;
  // s'il ne tient pas assez grand, on descend un peu la salle (on rogne au plus 170 px peints du bas, le jardin du premier plan)
  const haut = t => { decaler(0, 0); return ecran(RABAN.x, RABAN.y, RABAN.vol + 0.12 + 2.1 * t)[1]; };   // le haut de sa tête (os « head_end » : 1,98 m à la taille 1), quand il remonte en flottant
  for (let rog = 0; rog <= 170; rog += 17) {
    PL.oy = H - (IH - rog) * s;
    if (haut(RABAN.min) < marge && rog < 170) continue;
    let a = RABAN.min, b = RABAN.max; if (haut(b) >= marge) a = b; else for (let k = 0; k < 18; k++) { const m = (a + b) / 2; if (haut(m) >= marge) a = m; else b = m; }
    RABAN.taille = a; break;
  }
  if (raban) raban.m.scale.setScalar(RABAN.taille);
  decaler(0, 0);
}
function decaler(dx, dy) {   // la secousse de l'écran : la peinture et la 3D bougent ensemble
  const { ox, oy, s } = PL, f = F * s, cx = ox + dx + CX * s, cy = oy + dy + CY * s, n = 0.5, fa = 200;
  cam.projectionMatrix.set(2 * f / W, 0, 1 - 2 * cx / W, 0, 0, 2 * f / H, 2 * cy / H - 1, 0, 0, 0, -(fa + n) / (fa - n), -2 * fa * n / (fa - n), 0, 0, -1, 0);
  cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  fondU.uPlace.value.set(ox + dx, oy + dy, s);
}
const _v = new THREE.Vector3();
function monde(x, y, z) { return _v.set(x - OXP, z || 0, y - OYP); }
function ecranDe(v) { const p = v.clone().project(cam); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H, p.z]; }
function ecran(x, y, z) { return ecranDe(monde(x, y, z).clone()); }
function ppm(x, y) { const a = ecran(x, y, 0), b = ecran(x, y, 1); return Math.abs(a[1] - b[1]); }   // pixels par mètre (debout) à cet endroit
function versSol(sx, sy) {   // un point de l'écran → le sol (en pas)
  const u = (sx - PL.ox) / PL.s, v = (sy - PL.oy) / PL.s;
  const dx = (u - CX) / F, dy = -(v - CY) / F, dz = -1, c = Math.cos(PITCH), s = Math.sin(PITCH);
  const wy = c * dy + s * dz, wz = -s * dy + c * dz; if (wy >= -1e-4) return null;
  const t = -HC / wy; return [dx * t + OXP, wz * t + OYP];
}

/* ---------- le fond : la peinture, les fissures qui s'allument, l'éruption, le sol qui flambe, le noir et blanc ---------- */
const fondU = {
  uFond: { value: null }, uPlace: { value: new THREE.Vector3() }, uRes: { value: new THREE.Vector2(1, 1) }, uDpr: { value: 1 }, uT: { value: 0 },
  uVeines: { value: 0 }, uFrappe: { value: 0 }, uVid: { value: null }, uVidOn: { value: 0 }, uVidA: { value: new THREE.Vector4(0.3456743, 0.0019105, -12.8444619, -1.2971751) },
  uVidT: { value: new THREE.Vector2(2206, 946) }, uEcran: { value: new THREE.Vector2(1, 1) }, uSur: { value: new THREE.Vector4(0, 0, 0, 0) }, uGris: { value: 0 }, uFlash: { value: 0 }, uRouge: { value: 0 }
};
const fondMat = new THREE.ShaderMaterial({
  uniforms: fondU, depthTest: false, depthWrite: false, toneMapped: false,
  vertexShader: 'varying vec2 vE; void main(){ vE = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }',
  fragmentShader: `
    uniform sampler2D uFond, uVid; uniform vec3 uPlace; uniform vec2 uRes, uVidT; uniform float uDpr, uT, uVeines, uFrappe, uVidOn, uGris, uFlash, uRouge;
    uniform vec4 uVidA, uSur; uniform vec2 uEcran; varying vec2 vE;
    const float IW = ${IW}.0, IH = ${IH}.0, HAUT = ${HAUT}.0, F = ${F}.0, CX = ${CX}.0, CY = ${CY}.0, HC = ${HC}, CP = ${Math.cos(PITCH).toFixed(6)}, SP = ${Math.sin(PITCH).toFixed(6)};
    float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float bruit(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
      return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
    float fbm(vec2 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 4; i++) { s += a * bruit(p); p *= 2.03; a *= 0.5; } return s; }
    void main(){
      vec2 css = vec2(vE.x, 1.0 - vE.y) * uEcran;
      vec2 p = (css - uPlace.xy) / uPlace.z;
      if (p.x < 0.0 || p.y < -HAUT || p.x > IW || p.y > IH) {   // hors de la peinture : la nuit
        float k = clamp(css.y / max(1.0, uPlace.y), 0.0, 1.0); gl_FragColor = vec4(mix(vec3(0.02, 0.02, 0.05), vec3(0.06, 0.05, 0.1), k), 1.0);
        #include <colorspace_fragment>
        return; }
      vec3 col = texture2D(uFond, vec2(p.x / IW, 1.0 - (p.y + HAUT) / (IH + HAUT))).rgb;
      // le sol sous ce point
      vec3 d = vec3((p.x - CX) / F, -(p.y - CY) / F, -1.0);
      float wy = CP * d.y + SP * d.z, wz = -SP * d.y + CP * d.z;
      float sol = step(wy, -0.02); float t = -HC / min(wy, -0.02); vec2 G = vec2(d.x * t, wz * t);   // X, Z en mètres
      float dRaban = length(G - vec2(0.0, -20.02));
      float horsSur = 1.0;
      if (uSur.w > 0.5) { float ds = length(G - uSur.xy); horsSur = smoothstep(uSur.z - 0.25, uSur.z + 0.35, ds); }
      // les fissures peintes (rouge sombre) : elles s'allument et courent depuis le cristal pendant l'annonce
      float lum = dot(col, vec3(0.3, 0.55, 0.15));
      float fis = clamp((col.r - max(col.g * 1.15, col.b * 0.95)) * 5.0, 0.0, 1.0) * (1.0 - smoothstep(0.25, 0.6, lum)) * sol;
      if (uVeines > 0.0) {
        float front = uVeines * 30.0, onde = smoothstep(front, front - 4.0, dRaban);
        float pulse = 0.65 + 0.35 * sin(uT * 9.0 - dRaban * 0.9);
        float salle = sol * smoothstep(12.0, 8.5, abs(G.x)) * smoothstep(-29.0, -25.0, G.y) * smoothstep(-5.0, -8.5, G.y);
        col += vec3(1.0, 0.13, 0.08) * fis * salle * onde * pulse * 1.5 * uVeines;
        col += vec3(0.35, 0.02, 0.02) * salle * onde * 0.05 * uVeines;
      }
      // (R, 7 déc. 14 h 14) la grosse zone : la vidéo Higgsfield de toute la salle (des vagues d'énergie qui sortent du sol de partout),
      // calée au pixel sur la peinture ; elle la remplace partout, sauf sur l'endroit sûr, qui reste calme et bordé d'or
      if (uVidOn > 0.0) {
        vec2 vp = vec2(uVidA.x * p.x + uVidA.y * p.y + uVidA.z, -uVidA.y * p.x + uVidA.x * p.y + uVidA.w);
        vec2 uvv = vec2(vp.x / uVidT.x, 1.0 - vp.y / uVidT.y);
        float dedans = step(0.0, uvv.x) * step(uvv.x, 1.0) * step(0.0, uvv.y) * step(uvv.y, 1.0);
        vec3 v = texture2D(uVid, clamp(uvv, 0.0, 1.0)).rgb;
        col = mix(col, v, uVidOn * dedans * mix(1.0, horsSur, sol));
      }
      if (uSur.w > 0.5) {   // l'endroit sûr : un anneau d'or au sol, et une lueur douce dedans
        float ds = length(G - uSur.xy), k = max(uFrappe, uVidOn);
        float bord = exp(-pow((ds - uSur.z) / 0.16, 2.0)) * sol;
        col += vec3(1.0, 0.78, 0.32) * bord * k * (1.2 + 0.4 * sin(uT * 8.0));
        col += vec3(1.0, 0.85, 0.5) * (1.0 - smoothstep(0.0, uSur.z, ds)) * sol * k * 0.12;
      }
      col += vec3(0.9, 0.08, 0.06) * uRouge * (0.25 + 0.75 * fis);
      col = mix(col, vec3(dot(col, vec3(0.299, 0.587, 0.114))) * 0.8, uGris);
      col += vec3(1.0, 0.12, 0.1) * uFlash;
      gl_FragColor = vec4(col, 1.0);
      #include <colorspace_fragment>
    }`
});
const fondScene = new THREE.Scene(), fondCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
fondScene.add(new THREE.Mesh(tri, fondMat));

/* ---------- les lumières ---------- */
scene.add(new THREE.HemisphereLight(0x9c8fd0, 0x3a2430, 1.5));
const lune = new THREE.DirectionalLight(0xb9c4ff, 1.3); lune.position.set(-6, 14, -2); scene.add(lune);
const face = new THREE.DirectionalLight(0xffe2d0, 0.55); face.position.set(1, 5, 10); scene.add(face);
const lumRaban = new THREE.PointLight(0xff2418, 22, 16, 1.4); lumRaban.position.set(0, 0.6, -17.6); scene.add(lumRaban);   // devant lui, en bas : il est éclairé par-dessous, ses pieds rougissent le sol autour
const lumFontaine = new THREE.PointLight(0xb8d8ff, 10, 9, 1.5); lumFontaine.position.set(5.5, 1.6, -9.6); scene.add(lumFontaine);
const lumLanterne = new THREE.PointLight(0xffc070, 8, 8, 1.5); lumLanterne.position.set(-4.95, 2.1, -17.7); scene.add(lumLanterne);
const lumArbre = new THREE.PointLight(0xffb060, 7, 9, 1.5); lumArbre.position.set(-6.0, 2.4, -9.5); scene.add(lumArbre);

/* ---------- les chargements (la page Claude ne sert pas les .glb : ils sont en base64 dans des .json) ---------- */
const gl = new GLTFLoader();
gl.register(p => { p.textureLoader = new THREE.TextureLoader(p.options.manager); return { name: 'images_par_img' }; });
const cache = {};
const pret = { tout: false, fond: false, videos: 0, erreur: null };
// (7 déc. 14 h 14) tout est chargé AVANT le combat, avec le compte (le bouton ▶ affiche « ⏳ 63 % ») : rien ne se charge en plein combat
const PROG = { recu: {}, total: window.TAILLES || {} };
function progres() {
  let t = 0, r = 0; for (const f in PROG.total) { t += PROG.total[f]; r += Math.min(PROG.recu[f] || 0, PROG.total[f]); }
  return pret.tout && pret.fond && pret.videos >= NB_VIDEOS ? 1 : (t ? Math.min(0.99, r / t) : 0);
}
async function lire(fichier) {   // fetch, en comptant les octets
  const r = await fetch(fichier); if (!r.ok) throw new Error(fichier + ' : ' + r.status);
  if (!r.body || !r.body.getReader) { const b = await r.arrayBuffer(); PROG.recu[fichier] = b.byteLength; return b; }
  const lec = r.body.getReader(), morceaux = []; let n = 0;
  for (;;) { const { done, value } = await lec.read(); if (done) break; morceaux.push(value); n += value.length; PROG.recu[fichier] = n; }
  const u = new Uint8Array(n); let o = 0; for (const m of morceaux) { u.set(m, o); o += m.length; } return u.buffer;
}
function charger(nom) {
  if (cache[nom]) return cache[nom];
  cache[nom] = lire(nom + '.json').then(b => JSON.parse(new TextDecoder().decode(b))).then(j => new Promise((ok, ko) => {
    const t = atob(j.glb), u = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) u[i] = t.charCodeAt(i);
    gl.parse(u.buffer, '', ok, ko);
  }));
  return cache[nom];
}
const NB_VIDEOS = 4;
function video(src, boucle) {
  const v = document.createElement('video'); v.muted = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('muted', ''); v.loop = !!boucle; v.preload = 'auto';
  lire(src).then(b => {   // la vidéo entière est dans la tablette (un « blob ») : rien à attendre du réseau pendant le combat
    let compte = false; const ok = () => { if (!compte) { compte = true; pret.videos++; } };
    v.addEventListener('loadeddata', ok, { once: true }); setTimeout(ok, 3000);   // (l'iPhone ne prépare pas toujours une vidéo qu'on ne joue pas : elle est déjà là, ça suffit)
    v.src = URL.createObjectURL(new Blob([b], { type: 'video/mp4' })); v.load();
    v.play().then(() => { if (!boucle) { v.pause(); v.currentTime = 0; } }).catch(() => {});
  }).catch(e => { pret.erreur = String(e); });
  return v;
}
// les vidéos Higgsfield : la grosse zone (toute la salle, Seedance, calée au pixel), la boule d'énergie (qui se forme), son impact (un dôme), l'aura de Raban
const VID = { vagues: video('vagues.mp4', false), boule: video('boule.mp4', true), dome: video('dome.mp4', false), colonne: video('colonne.mp4', true) };
const VID_PIC = 88 / 24;   // l'instant où la vague d'énergie filmée est au plus fort (image 88 sur 145)
function texVideo(v) { const t = new THREE.VideoTexture(v); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; return t; }
fondU.uVid.value = texVideo(VID.vagues);
lire('fond.jpg').then(b => new THREE.TextureLoader().load(URL.createObjectURL(new Blob([b], { type: 'image/jpeg' })), t => {
  t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; fondU.uFond.value = t; pret.fond = true; })).catch(e => { pret.erreur = String(e); });
// un effet filmé sur fond noir, posé dans la 3D : le noir retiré (ses noirs ne sont pas tout à fait noirs), un bord rond et doux
function matEffet(tex, centre, force) {
  return new THREE.ShaderMaterial({ transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true,
    uniforms: { uV: { value: tex }, uF: { value: force || 1 }, uC: { value: new THREE.Vector2(centre ? centre[0] : 0.5, centre ? centre[1] : 0.5) }, uR: { value: 0.5 } },
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform sampler2D uV; uniform float uF, uR; uniform vec2 uC; varying vec2 vU; void main(){ vec3 c = texture2D(uV, vU).rgb; c = max(c - 0.06, 0.0) * 1.1; float r = 1.0 - smoothstep(uR * 0.55, uR, length(vU - uC)); gl_FragColor = vec4(c * r * uF, 1.0);\n#include <colorspace_fragment>\n }' });
}
/* ---------- les objets qui passent devant : posés à la profondeur de leur pied ---------- */
function profondeur(u, v) {   // la profondeur (le long de l'axe de la caméra) du point du sol vu en (u, v)
  const dx = (u - CX) / F, dy = -(v - CY) / F, c = Math.cos(PITCH), s = Math.sin(PITCH);
  const wy = c * dy - s, t = -HC / wy; return t;   // le rayon caméra (dx, dy, -1) a une profondeur 1 par unité de t
}
fetch('occ.json').then(r => r.json()).then(occ => {
  for (const nom in occ) {
    const o = occ[nom], D = profondeur(o.pose[0], o.pose[1]) - 0.15;
    const coin = (u, v) => new THREE.Vector3((u - CX) / F * D, -(v - CY) / F * D, -D).applyMatrix4(cam.matrixWorld);
    const g = new THREE.BufferGeometry(), a = coin(o.x0, o.y0), b = coin(o.x1, o.y0), c = coin(o.x0, o.y1), d = coin(o.x1, o.y1);
    g.setAttribute('position', new THREE.Float32BufferAttribute([a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z, d.x, d.y, d.z], 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 1, 1, 1, 0, 0, 1, 0], 2)); g.setIndex([0, 2, 1, 1, 2, 3]);
    new THREE.TextureLoader().load(nom + '.png', t => {
      t.colorSpace = THREE.SRGBColorSpace;
      const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: 0.5, toneMapped: false, depthWrite: true }));
      m.renderOrder = 1; m.userData.occ = nom; scene.add(m); OCC.push(m);
    });
  }
});
const OCC = [];

/* ---------- les ombres au sol : une tache douce sous chacun ---------- */
const ombreTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 2, 32, 32, 31);
  g.addColorStop(0, 'rgba(0,0,0,0.62)'); g.addColorStop(0.6, 'rgba(0,0,0,0.3)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
function ombre(l) { const m = new THREE.Mesh(new THREE.PlaneGeometry(l, l * 0.8), new THREE.MeshBasicMaterial({ map: ombreTex, transparent: true, depthWrite: false, toneMapped: false })); m.rotation.x = -Math.PI / 2; m.position.y = 0.012; m.renderOrder = 2; scene.add(m); return m; }
const rondTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.25, 'rgba(255,255,255,0.7)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();

/* ---------- un personnage animé ---------- */
function hanchesY(racine) { let y = null; racine.traverse(o => { if (y === null && o.name === 'Hips') y = o.position.y; }); return y; }
class Perso {
  constructor(gltf, taille) {
    this.racine = new THREE.Group(); this.m = gltf.scene; this.m.scale.setScalar(taille || 1); this.racine.add(this.m); scene.add(this.racine);
    this.m.traverse(o => { if (o.isMesh) { o.frustumCulled = false; if (o.material) { o.material.metalness = 0; o.material.envMapIntensity = 0.4; } } });
    this.mix = new THREE.AnimationMixer(this.m); this.act = {}; this.cur = null; this.hy = hanchesY(this.m) || 1;
    if (gltf.animations[0]) this.ajouter('attente', gltf.animations[0], this.hy);
    this.ombre = ombre(0.9 * (taille || 1)); this.os = {}; this.m.traverse(o => { if (o.isBone) this.os[o.name] = o; });
    this.a = 0; this.visible = true;
  }
  ajouter(nom, clip, srcHy) {
    const k = this.hy / (srcHy || this.hy), c = clip.clone();
    if (Math.abs(k - 1) > 0.01) c.tracks.forEach(t => { if (/Hips\.position$/.test(t.name)) for (let i = 0; i < t.values.length; i++) t.values[i] *= k; });
    const a = this.mix.clipAction(c); this.act[nom] = a; return a;
  }
  jouer(nom, o) {
    o = o || {}; const a = this.act[nom] || this.act.attente; if (!a) return;
    if (this.cur === a && !o.relancer) { if (o.vitesse) a.timeScale = o.vitesse; return; }
    a.reset(); a.setLoop(o.une ? THREE.LoopOnce : THREE.LoopRepeat, Infinity); a.clampWhenFinished = !!o.une; a.timeScale = o.vitesse || 1; a.enabled = true; a.setEffectiveWeight(1);
    if (o.temps !== undefined) a.time = o.temps;
    a.play(); if (this.cur && this.cur !== a) this.cur.crossFadeTo(a, o.fondu === undefined ? 0.18 : o.fondu, false); this.cur = a; this.nom = nom;
  }
  geste(nom, temps) { const a = this.act[nom]; if (!a) return; if (this.cur !== a) { this.jouer(nom, { fondu: 0.15 }); } a.timeScale = 0; a.time = Math.max(0, Math.min(a.getClip().duration - 0.001, temps)); }
  poser(x, y, z) { const v = monde(x, y, z); this.racine.position.copy(v); this.ombre.position.set(v.x, 0.012, v.z); }
  tourner(cible, dt, vit) { let d = cible - this.a; while (d > Math.PI) d -= TAU; while (d < -Math.PI) d += TAU; this.a += d * Math.min(1, dt * (vit || 10)); this.racine.rotation.y = this.a; }
  montrer(v) { this.racine.visible = v; this.ombre.visible = v; this.visible = v; }
  point(nomOs, haut) { const b = this.os[nomOs]; if (!b) { const p = this.racine.position; return new THREE.Vector3(p.x, p.y + (haut || 1.1), p.z); } return b.getWorldPosition(new THREE.Vector3()); }
}

/* ---------- les héros : leurs modèles et leurs gestes (repris de l'essai en vraie 3D) ---------- */
const COMMUNS = { tombe: 'h-tombe', releve: 'h-releve' };
const HEROS = {
  barde:      { m: 'h-barde',      course: 'h-anim-charge', marche: 'h-anim-marche', saut: 'h-anim-saut', projete: 'h-anim-projete', attaque: ['h-s-glace', 0.3, 1.37, 2.1], soin: ['h-s-soin', 0.3, 1.6, 2.3] },
  pisteur:    { m: 'h-pisteur',    course: 'h-p-course',    marche: 'h-p-marche',    saut: 'h-p-saut',    projete: 'h-anim-projete', attaque: ['h-a-feu', 2.0, 5.3, 6.2], soin: ['h-a-soin', 1.4, 3.4, 4.6] },
  sage:       { m: 'h-sage',       course: 'h-s-course',    marche: 'h-s-marche',    saut: 'h-s-saut',    projete: 'h-s-projete', attaque: ['h-s-feu', 0.0, 2.45, 2.7], soin: ['h-s-soin', 0.3, 1.6, 2.3] },
  alchimiste: { m: 'h-alchimiste', course: 'h-a-course',    marche: 'h-a-marche',    saut: 'h-a-saut',    projete: 'h-a-projete', attaque: ['h-a-glace', 1.5, 3.5, 4.1], soin: ['h-a-soin', 1.4, 3.4, 4.6] }
};
const persos = {};          // role → Perso
let village = {}, raban = null, monVillageois = null, nomVillageois = null;
function clipDe(g) { return g.animations[0]; }
async function chargerHeros(role) {
  const d = HEROS[role], g = await charger(d.m), p = new Perso(g, TAILLE_HEROS); p.role = role; p.gestes = {};
  const noms = ['course', 'marche', 'saut', 'projete', 'attaque', 'soin', 'tombe', 'releve'];
  await Promise.all(noms.map(async n => {
    const dn = d[n] || COMMUNS[n], src = Array.isArray(dn) ? dn[0] : dn, a = await charger(src).catch(() => null); if (!a || !clipDe(a)) return;
    p.ajouter(n, clipDe(a), hanchesY(a.scene)); if (Array.isArray(d[n])) p.gestes[n] = d[n].slice(1);
  }));
  p.jouer('attente'); persos[role] = p; return p;
}
async function chargerVillageois(nom) {
  const g = await charger('v-' + nom), p = new Perso(g, ECH); p.nomV = nom;
  await Promise.all(['marche', 'course', 'appel'].map(async n => { const a = await charger('v-' + nom + '-' + n).catch(() => null); if (a && clipDe(a)) p.ajouter(n, clipDe(a), hanchesY(a.scene)); }));
  p.jouer('attente', { temps: Math.random() * 1.5 }); village[nom] = p; return p;
}

/* ---------- Raban, forme d'énergie ---------- */
const RABAN = { x: 12, y: 7.5, vol: 0.6, taille: 1.5, max: 2.4, min: 1.0 };   // (R, 7 déc. 14 h 14) il vole, devant le cristal, le plus grand possible ; sa taille est réglée par placer()   // (R, 7 déc.) en entier à l'écran, assez grand pour toucher ses parties ; la taille est réglée par placer()
let enveloppes = [], volutes = null, colonne = null;
const envU = { uT: { value: 0 }, uFort: { value: 1 } };
function enveloppe(mesh, gonfle, coul, force) {
  const mat = new THREE.MeshBasicMaterial({ color: coul, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, side: THREE.FrontSide });
  mat.onBeforeCompile = sh => {
    sh.uniforms.uT = envU.uT; sh.uniforms.uFort = envU.uFort; sh.uniforms.uGonfle = { value: gonfle }; sh.uniforms.uForce = { value: force };
    sh.vertexShader = 'uniform float uGonfle; uniform float uT; varying vec3 vNrm; varying vec3 vVue; varying float vOnde;\n' + sh.vertexShader
      .replace('#include <skinning_vertex>', '#include <skinning_vertex>\n float ond = sin(uT * 6.0 + position.y * 9.0) * 0.5 + 0.5; transformed += normalize(objectNormal) * uGonfle * (0.8 + 0.4 * ond); vOnde = ond;')
      .replace('#include <project_vertex>', '#include <project_vertex>\n vNrm = normalize(transformedNormal); vVue = normalize(-mvPosition.xyz);');
    sh.fragmentShader = 'uniform float uT; uniform float uFort; uniform float uForce; varying vec3 vNrm; varying vec3 vVue; varying float vOnde;\n' + sh.fragmentShader
      .replace('vec4 diffuseColor = vec4( diffuse, opacity );', 'float fr = pow(1.0 - abs(dot(normalize(vNrm), normalize(vVue))), 2.2); vec4 diffuseColor = vec4(diffuse * (0.02 + 1.7 * pow(fr, 1.6)) * (0.7 + 0.3 * vOnde) * uForce * uFort, 1.0);');
  };
  const e = new THREE.SkinnedMesh(mesh.geometry, mat); e.bind(mesh.skeleton, mesh.bindMatrix); e.frustumCulled = false; e.renderOrder = 3;
  mesh.parent.add(e); return e;
}
async function chargerRaban() {
  const g = await charger('raban'), p = new Perso(g, RABAN.taille);
  await Promise.all(['sort', 'charge', 'touche', 'colere', 'eclair', 'boule', 'sol'].map(async n => { const a = await charger('raban-' + n).catch(() => null); if (a && clipDe(a)) p.ajouter(n, clipDe(a), hanchesY(a.scene)); }));
  p.m.traverse(o => { if (o.isSkinnedMesh && !o.userData.env) { o.material = o.material.clone(); o.material.emissive = new THREE.Color(0x160002); o.material.emissiveIntensity = 1;
    enveloppes.push(enveloppe(o, 0.03, 0xff2a18, 0.55), enveloppe(o, 0.10, 0xff1208, 0.32)); } });
  enveloppes.forEach(e => e.userData.env = true);
  p.ombre.scale.setScalar(2.2); p.ombre.material.opacity = 0.55;
  // les volutes : des filets d'énergie qui tournent autour de ses membres
  const N = 7 * 26, pos = new Float32Array(N * 3), tai = new Float32Array(N), alp = new Float32Array(N);
  const gv = new THREE.BufferGeometry(); gv.setAttribute('position', new THREE.BufferAttribute(pos, 3)); gv.setAttribute('taille', new THREE.BufferAttribute(tai, 1)); gv.setAttribute('alpha', new THREE.BufferAttribute(alp, 1));
  const mv = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uTex: { value: rondTex }, uEch: { value: 300 } },
    vertexShader: 'attribute float taille; attribute float alpha; varying float vA; uniform float uEch; void main(){ vA = alpha; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = taille * uEch / -mv.z; }',
    fragmentShader: 'uniform sampler2D uTex; varying float vA; void main(){ float a = texture2D(uTex, gl_PointCoord).a * vA; gl_FragColor = vec4(vec3(1.0, 0.22, 0.12) * a + vec3(1.0, 0.8, 0.7) * pow(a, 3.0), a); }' });
  volutes = new THREE.Points(gv, mv); volutes.frustumCulled = false; volutes.renderOrder = 4; scene.add(volutes);
  volutes.userData.os = ['LeftHand', 'RightHand', 'LeftFoot', 'RightFoot', 'Head', 'Spine01', 'LeftForeArm'];
  // la colonne d'énergie (vidéo Higgsfield sur fond noir, en boucle), derrière lui
  const tc = texVideo(VID.colonne);
  colonne = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 4.6), new THREE.MeshBasicMaterial({ map: tc, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, opacity: 0.7 }));
  colonne.renderOrder = 0; scene.add(colonne);
  p.jouer('attente'); raban = p; return p;
}

/* ---------- la mise en route ---------- */
let monRole = null, charge = null;
function demarrer(role) {
  monRole = role; nomVillageois = VILLAGEOIS_DE[role];
  if (charge) return charge;
  charge = Promise.all([chargerRaban()].concat(Object.keys(HEROS).map(chargerHeros)).concat(['gaspard', 'melusine', 'odette', 'tim', 'victor'].map(chargerVillageois)))
    .then(() => {
      monVillageois = village[nomVillageois];
      for (const n in village) village[n].montrer(false);
      try { R.compile(scene, cam); } catch (e) {}   // les ombres de calcul (shaders) préparées avant le combat : pas d'à-coup au premier sort
      pret.tout = true;
    })
    .catch(e => { pret.erreur = String(e); console.error(e); });
  return charge;
}
function changerRole(role) { monRole = role; const n = VILLAGEOIS_DE[role]; nomVillageois = n; if (village[n]) monVillageois = village[n]; }

/* ---------- les effets de Raban dans la 3D ---------- */
// la boule d'énergie : elle se forme entre ses mains (vidéo Higgsfield), part comme une flèche sur un seul héros, et éclate en dôme (vidéo)
const FX = {};
function creerEffets() {
  FX.boule = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), matEffet(texVideo(VID.boule), [0.5, 0.5], 1.2)); FX.boule.renderOrder = 6; scene.add(FX.boule);
  FX.dome = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), matEffet(texVideo(VID.dome), [0.5, 0.55], 1.0)); FX.dome.renderOrder = 6; scene.add(FX.dome);
  FX.dome.material.uniforms.uR.value = 0.62;
  FX.trait = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: rondTex, color: 0xff3020, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
  FX.trait.renderOrder = 6; scene.add(FX.trait);
  FX.coeur = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: rondTex, color: 0xffd0c0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
  FX.coeur.renderOrder = 7; scene.add(FX.coeur);
  FX.lum = new THREE.PointLight(0xff3020, 0, 9, 1.4); scene.add(FX.lum);
  for (const k in FX) FX[k].visible = false;
}
creerEffets();

/* ---------- ce que fait chacun, image par image ---------- */
const etat = { vuEvt: -1, rabanGeste: null, rabanGesteFin: 0, vidZone: null, vidDebut: -99, prev: {}, domeT: -99, domeOu: null, mort: false };
function angleVers(x0, y0, x1, y1) { return Math.atan2(x1 - x0, y1 - y0); }
function vitesseCourse(v) { return Math.max(0.8, Math.min(1.9, v / (3.6 * ECH))); }
function piloterHeros(p, S, h, dt, moi) {
  const film = S.etat === 'film';
  p.montrer(true);
  // (R, 7 déc. 14 h 14) mort : il tombe et reste à terre (15 s), tout continue autour ; puis il se relève
  if (moi && h.mort > 0 && !film) {
    p.poser(h.x, h.y, 0);
    if (p.nom !== 'tombe') p.jouer('tombe', { une: true, fondu: 0.12 });
    p.releve = true; return;
  }
  if (!moi && S.seul && h.mort > 0 && !film) { p.poser(h.x, h.y, 0); if (p.nom !== 'tombe') p.jouer('tombe', { une: true, fondu: 0.12 }); return; }
  let z = 0;
  if (moi && h.saut) z = Math.sin(Math.min(1, h.saut.t / 0.32) * Math.PI) * 0.4;
  p.poser(h.x, h.y, z);
  const pr = etat.prev[p.role] || { x: h.x, y: h.y }, vx = (h.x - pr.x) / Math.max(dt, 1e-3), vy = (h.y - pr.y) / Math.max(dt, 1e-3), v = Math.hypot(vx, vy);
  etat.prev[p.role] = { x: h.x, y: h.y };
  const versRaban = angleVers(h.x, h.y, RABAN.x, RABAN.y);
  if (p.releve && v < 0.3 && !h.lance) {   // il se relève (on peut couper en bougeant)
    if (p.nom !== 'releve') { p.jouer('releve', { une: true, fondu: 0.1, vitesse: 1.5 }); p.releveFin = horloge.t + 3.1 / 1.5; }
    if (horloge.t < p.releveFin) { p.tourner(versRaban, dt, 4); return; }
  }
  p.releve = false;
  if (moi && h.saut) { p.jouer('saut', { une: true, vitesse: 0.9 / 0.32 * 0.45 }); p.tourner(Math.atan2(h.saut.dx, h.saut.dy), dt, 20); return; }
  if (moi && h.lance) {
    const g = p.gestes[h.lance.quoi === 'soin' ? 'soin' : 'attaque'], k = h.lance.t / h.lance.dur;
    if (g) p.geste(h.lance.quoi === 'soin' ? 'soin' : 'attaque', g[0] + (g[1] - g[0]) * k);
    p.tourner(versRaban, dt, 8); p.lache = { nom: h.lance.quoi === 'soin' ? 'soin' : 'attaque', t: 0 }; return;
  }
  if (moi && p.lache) {   // la fin du geste, une fois le sort parti
    const g = p.gestes[p.lache.nom]; p.lache.t += dt;
    if (g && g[1] + p.lache.t < g[2] && v < 0.5) { p.geste(p.lache.nom, g[1] + p.lache.t); p.tourner(versRaban, dt, 8); return; }
    p.lache = null;
  }
  if (!moi && !film && S.etat === 'combat' && S.attente <= 0 && v < 0.4) {   // les amis : un geste d'attaque de temps en temps (pour l'image ; calé sur dessin3d.attaquesAmis)
    const i = ['pisteur', 'alchimiste', 'barde', 'sage'].filter(r => r !== S.moi).indexOf(p.role);
    const per = 3.6 + i * 0.55, ph = (S.reel + i * 1.3) % per, g = p.gestes.attaque;
    if (g && (ph > per - 1.1 || ph < 0.35)) {
      const kk = ph > per - 1.1 ? (ph - (per - 1.1)) / 1.1 : 1 + ph / 0.35;
      p.geste('attaque', kk <= 1 ? g[0] + (g[1] - g[0]) * kk : g[1] + (g[2] - g[1]) * (kk - 1)); p.tourner(versRaban, dt, 8); return;
    }
  }
  if (v > 0.5) { p.jouer(v > 1.6 ? 'course' : 'marche', { vitesse: v > 1.6 ? vitesseCourse(v) : Math.max(0.6, v / (1.3 * ECH)) }); p.tourner(Math.atan2(vx, vy), dt, 12); }
  else { p.jouer('attente'); p.tourner(versRaban, dt, 4); }
}
function piloterVillageois(p, S, dt, x, y, appel) {
  p.montrer(true);
  p.poser(x, y, 0);
  const pr = etat.prev['v' + p.nomV] || { x, y }, vx = (x - pr.x) / Math.max(dt, 1e-3), vy = (y - pr.y) / Math.max(dt, 1e-3), v = Math.hypot(vx, vy);
  etat.prev['v' + p.nomV] = { x, y };
  if (v > 0.4) { p.jouer(v > 1.7 ? 'course' : 'marche', { vitesse: v > 1.7 ? vitesseCourse(v) : Math.max(0.6, v / (1.3 * ECH)) }); p.tourner(Math.atan2(vx, vy), dt, 12); }
  else if (appel) { p.jouer('appel'); p.tourner(angleVers(x, y, 12, 16.5), dt, 6); }
  else { p.jouer('attente'); p.tourner(angleVers(x, y, RABAN.x, RABAN.y), dt, 4); }
}
function prochain(liste, T, champ) { for (const z of liste) if (z[champ] >= T - 1.5) return z; return null; }

/* ---------- Raban : chaque attaque a son geste, on la sent venir ---------- */
// l'éclair (son attaque de base) : à chaque éclair, il tend la main droite (« mage_soell_cast_7 », la main en avant à 1,1 s) ;
// la grosse zone : il charge (« Charged_Spell_Cast »), puis frappe le sol (« Charged_Ground_Slam », le poing au sol à 1,9 s) au moment où tout éclate ;
// la boule d'énergie : il la forme entre ses mains et la pousse (« mage_soell_cast_3 », les mains en avant à 1,45 s), elle file sur un seul héros.
const GESTE = { eclair: { pic: 1.1, vit: 1.35 }, sol: { pic: 1.9 }, boule: { pic: 1.45 } };
const _qp = new THREE.Quaternion(), _qw = new THREE.Quaternion(), _ax = new THREE.Vector3();
function tournerMonde(b, axe, ang) { if (!b) return; b.parent.getWorldQuaternion(_qp); _qw.setFromAxisAngle(axe, ang); const inv = _qp.clone().invert(); b.quaternion.premultiply(inv.multiply(_qw).multiply(_qp)); }
const ECARTES = ['LeftArm', 'RightArm', 'LeftUpLeg', 'RightUpLeg'];
function defaire(p) { for (const n of ECARTES) { const b = p.os[n]; if (b && b.userData.q0) b.quaternion.copy(b.userData.q0); } }
function ecarter(p, k) {
  for (const n of ECARTES) { const b = p.os[n]; if (b) (b.userData.q0 || (b.userData.q0 = new THREE.Quaternion())).copy(b.quaternion); }   // (R, 7 déc.) bras et jambes écartés : on peut toucher chaque partie
  if (k <= 0.01) return;
  p.m.updateMatrixWorld(true);
  _ax.set(Math.sin(p.a), 0, Math.cos(p.a));
  tournerMonde(p.os.LeftArm, _ax, 0.55 * k); tournerMonde(p.os.RightArm, _ax, -0.55 * k * (p.brasDroitLibre ? 1 : 0.4));
  tournerMonde(p.os.LeftUpLeg, _ax, 0.16 * k); tournerMonde(p.os.RightUpLeg, _ax, -0.16 * k);
  p.m.updateMatrixWorld(true);
}
function piloterRaban(S, dt) {
  const p = raban; if (!p) return;
  const t = horloge.t, T = S.T, su = S.su, enC2 = S.combat === 2 && S.etat === 'combat', fini = S.etat === 'fini';
  p.montrer(true);
  p.poser(RABAN.x, RABAN.y, RABAN.vol + Math.sin(t * 1.3) * 0.12);
  p.tourner(Math.max(-0.5, Math.min(0.5, angleVers(RABAN.x, RABAN.y, S.h.x, S.h.y))), dt, 2);
  let voulu = 'attente', o = { vitesse: 0.9 }, ec = 1;
  const z = enC2 ? prochain(su.zones, T, 'tI') : null, mg = enC2 ? prochain(su.megas, T, 'tI') : null;
  const prep = window.P3 && window.P3.enPreparation(S, T);
  if (S.etat === 'combat' && S.attente <= 0 && !prep) {   // l'éclair : le geste démarre pour que la main soit tendue au moment où il part
    const avant = S.prochainEclair - T, tambour = S.combat === 1 && S.vus && S.vus.tambour;
    if (tambour) { voulu = 'colere'; o = { vitesse: 1.25 }; }
    else if (avant <= GESTE.eclair.pic / GESTE.eclair.vit + 0.02 && etat.eclairPour !== S.prochainEclair) {
      etat.eclairPour = S.prochainEclair; p.jouer('eclair', { une: true, relancer: true, vitesse: GESTE.eclair.vit, fondu: 0.15, temps: Math.max(0, GESTE.eclair.pic - avant * GESTE.eclair.vit) });
      etat.eclairFin = t + 2.7 / GESTE.eclair.vit;
    }
    if (!tambour && t < (etat.eclairFin || 0)) voulu = 'eclair';
  }
  if (z && T > z.tI - 2.6 && T < z.tI + 1.0) {   // la grosse zone : il se concentre (0,7 s), lève le poing, frappe le sol à l'impact
    if (T < z.tI - GESTE.sol.pic) { voulu = 'charge'; o = { une: true, vitesse: 2.0 }; }
    else { voulu = 'sol'; o = { une: true, vitesse: 1, temps: Math.max(0, GESTE.sol.pic - (z.tI - T)) }; }
  }
  if (mg && T > mg.tI - 2.6 && T < mg.tI + 0.8) {   // la boule d'énergie (la méga attaque) : la poussée tombe 0,25 s avant l'impact
    const vit = GESTE.boule.pic / 2.35; voulu = 'boule'; o = { une: true, vitesse: vit, temps: Math.max(0, (T - (mg.tI - 2.6)) * vit) };
  }
  if (etat.rabanGeste && t < etat.rabanGesteFin && voulu !== 'sol' && voulu !== 'boule') { voulu = etat.rabanGeste; o = { une: true, vitesse: 1.5 }; }
  if (fini) { voulu = 'touche'; o = { une: true, vitesse: 0.35 }; }
  if (voulu !== 'eclair') p.jouer(voulu, o);
  p.brasDroitLibre = voulu === 'attente';
  p.ecart = (p.ecart || 0) + (((voulu === 'attente' || voulu === 'eclair') ? 1 : 0) - (p.ecart || 0)) * Math.min(1, dt * 4);
  energie(voulu, fini, S, dt);
  boule(S, mg, dt);
}
function piloterRabanEnergie(dt) { energie('attente', false, null, dt); }
function energie(voulu, fini, S, dt) {
  const p = raban, t = horloge.t;
  const fort = (voulu === 'charge' || voulu === 'sol' || voulu === 'boule' || voulu === 'colere') ? 1.7 : 1.0;
  envU.uFort.value += (fort * (fini && S ? Math.max(0, 1 - (S.reel - (S.finT || S.reel)) / 3) : 1) - envU.uFort.value) * Math.min(1, dt * 4);
  lumRaban.position.set(RABAN.x - OXP, 0.6, RABAN.y - OYP + 1.9);
  lumRaban.intensity = 22 * envU.uFort.value * (0.85 + 0.15 * Math.sin(t * 13) * Math.sin(t * 7.3));
  if (colonne) {
    const c = p.point('Spine01', 1.4); colonne.position.set(c.x, c.y + 0.3, c.z - 0.6); colonne.quaternion.copy(cam.quaternion);
    colonne.scale.setScalar(RABAN.taille / 1.3); colonne.material.opacity = 0.42 * envU.uFort.value; colonne.visible = p.visible;
  }
  if (volutes) {
    volutes.visible = p.visible;
    const pos = volutes.geometry.attributes.position.array, tai = volutes.geometry.attributes.taille.array, alp = volutes.geometry.attributes.alpha.array;
    const os = volutes.userData.os; let k = 0, e = RABAN.taille / 1.3;
    os.forEach((nom, j) => {
      const c = p.point(nom); const rr = (nom === 'Spine01' ? 0.55 : nom === 'Head' ? 0.32 : 0.24) * e;
      for (let i = 0; i < 26; i++) {
        const u = i / 26, ph = t * (2.6 + j * 0.3) - u * 2.2 + j * 1.7, ax = j % 2 ? 1 : -1;
        const r2 = rr * (1 + 0.35 * Math.sin(t * 3 + j + u * 6));
        pos[k * 3] = c.x + Math.cos(ph * ax) * r2; pos[k * 3 + 1] = c.y + Math.sin(ph * 1.7) * r2 * 0.6 + (u - 0.5) * 0.25 * e; pos[k * 3 + 2] = c.z + Math.sin(ph * ax) * r2;
        tai[k] = ((1 - u) * 0.16 + 0.03) * e; alp[k] = (1 - u) * 0.9 * Math.min(1.4, envU.uFort.value); k++;
      }
    });
    volutes.geometry.attributes.position.needsUpdate = true; volutes.geometry.attributes.taille.needsUpdate = true; volutes.geometry.attributes.alpha.needsUpdate = true;
    volutes.material.uniforms.uEch.value = cam.projectionMatrix.elements[5] * H / 2 * 0.02 * 50;
  }
}
function boule(S, mg, dt) {
  for (const k in FX) FX[k].visible = false;
  const T = S.T, t = horloge.t;
  if (mg && T > mg.tI - 2.6 && T < mg.tI) {
    const k = (T - (mg.tI - 2.6)) / 2.35, mains = raban.point('RightHand').add(raban.point('LeftHand')).multiplyScalar(0.5);
    const devant = new THREE.Vector3(Math.sin(raban.a), 0, Math.cos(raban.a)).multiplyScalar(0.35 * RABAN.taille);
    let pos = mains.add(devant), taille = (0.3 + 0.95 * Math.min(1, k)) * RABAN.taille;   // (7 déc.) une boule entre ses mains, pas un mur
    if (k >= 1) {   // elle file : 0,25 s, très vite, sur un seul héros
      const u = Math.min(1, (T - (mg.tI - 0.25)) / 0.25), cible = cibleMega(S, mg);
      const dep = pos.clone(); pos = dep.clone().lerp(cible, u * u); taille *= 0.7;
      FX.trait.visible = true; const mil = dep.clone().lerp(pos, 0.5); FX.trait.position.copy(mil); FX.trait.quaternion.copy(cam.quaternion);
      const a = ecranDe(dep), b = ecranDe(pos), ang = Math.atan2(-(b[1] - a[1]), b[0] - a[0]); FX.trait.rotateZ(ang);
      FX.trait.scale.set(Math.max(0.3, dep.distanceTo(pos)), 0.35 * RABAN.taille / 1.3, 1);
    }
    FX.boule.visible = FX.coeur.visible = true; FX.boule.position.copy(pos); FX.boule.quaternion.copy(cam.quaternion); FX.boule.scale.setScalar(taille);
    FX.coeur.position.copy(pos); FX.coeur.quaternion.copy(cam.quaternion); FX.coeur.scale.setScalar(taille * (0.32 + 0.06 * Math.sin(t * 20)));
    FX.lum.visible = true; FX.lum.position.copy(pos); FX.lum.intensity = 6 + 10 * Math.min(1, k);
    if (VID.boule.paused) VID.boule.play().catch(() => {});
  }
  // l'impact : un dôme d'énergie (vidéo) sur le héros visé
  if (mg && T >= mg.tI && etat.domeId !== mg.id) { etat.domeId = mg.id; etat.domeT = t; etat.domeOu = mg; try { VID.dome.currentTime = 0.15; VID.dome.play().catch(() => {}); } catch (e) {} }
  if (etat.domeOu && t - etat.domeT < 3.4) {
    const c = cibleMega(S, etat.domeOu, true), tai = 4.2 * ECH * 1.6;
    FX.dome.visible = true; FX.dome.position.set(c.x, tai * 0.12, c.z); FX.dome.quaternion.copy(cam.quaternion); FX.dome.scale.setScalar(tai);
    FX.lum.visible = true; FX.lum.position.set(c.x, 0.8, c.z); FX.lum.intensity = 14 * Math.max(0, 1 - (t - etat.domeT) / 1.5);
  }
}
function cibleMega(S, mg, sol) {
  const ro = mg.cible === S.moi ? S.moi : mg.cible, p = persos[ro];
  const h = ro === S.moi ? S.h : S.amis[ro];
  if (sol || !p) return monde(h.x, h.y, 0).clone();
  return p.point('Spine02', 0.5);
}

/* ---------- la grosse zone : les fissures (annonce), puis la vague d'énergie filmée sur toute la salle, sauf à l'endroit sûr ---------- */
function piloterZones(S) {
  const T = S.T, enC2 = S.combat === 2 && S.etat === 'combat';
  let veines = 0, frappe = 0, sur = null;
  if (enC2) {
    for (const z of S.su.zones) {
      const avant = z.tI - T;
      if (avant > 0 && avant <= 6) veines = Math.max(veines, Math.min(1, (6 - avant) / 3.5) * (avant > VID_PIC ? 1 : avant / VID_PIC));
      if (avant <= 0 && avant > -2.2) { frappe = Math.max(frappe, 1 + avant / 2.2); }
      if (avant <= VID_PIC + 0.3 && avant > -2.2) sur = z.lieu;
      if (avant <= VID_PIC && avant > -1.5 && etat.vidZone !== z.id) {   // la vague filmée : son pic tombe sur la frappe
        etat.vidZone = z.id; try { VID.vagues.currentTime = Math.max(0, VID_PIC - avant); VID.vagues.play().catch(() => {}); } catch (e) {}
        etat.vidDebut = horloge.t;
      }
    }
  }
  const tv = VID.vagues.currentTime, on = !VID.vagues.paused && !VID.vagues.ended;
  // on entre et on sort de la vidéo en fondu (ses premières et dernières images sont la peinture)
  fondU.uVidOn.value = on ? Math.max(0, Math.min(1, tv / 0.5, (6.0 - tv) / 1.1)) : 0;
  fondU.uVeines.value += (veines - fondU.uVeines.value) * 0.15;
  for (const m of OCC) {   // la statue, la fontaine, la lanterne (devant les héros) prennent la couleur de la vague
    const k = fondU.uVidOn.value * (m.userData.occ === 'lanterne' && sur === 0 ? 0 : 1);
    m.material.color.setRGB(1 + 0.15 * k, 1 - 0.28 * k, 1 - 0.2 * k);
  }
  fondU.uFrappe.value = frappe;
  if (sur !== null) { const l = window.P3.REG.lieux[sur]; fondU.uSur.value.set(l.x - OXP, l.y - OYP, l.sur || 1.4, 1); }
  else if (fondU.uVidOn.value <= 0) fondU.uSur.value.w = 0;
}

/* ---------- l'image ---------- */
function rendre(S, dt, sec) {
  decaler(sec ? sec[0] : 0, sec ? sec[1] : 0);
  horloge.t += dt; fondU.uT.value = horloge.t; envU.uT.value = horloge.t;
  fondU.uGris.value = 0;   // (R, 7 déc. 14 h 14) plus jamais de noir et blanc
  if (S) {
    if (pret.tout) {
      piloterHeros(persos[S.moi], S, S.h, dt, true);
      for (const ro in S.amis) if (persos[ro]) piloterHeros(persos[ro], S, S.amis[ro], dt, false);
      const vg = S.villageois, bu = S.bulle, appel = !!(bu && bu.type === 'villageois');
      if (monVillageois) piloterVillageois(monVillageois, S, dt, vg.x, vg.y, appel && S.h.mort <= 0);
      // le film d'Odette : tout le village accourt
      for (const n in village) {
        const p = village[n]; if (p === monVillageois) continue;
        if (S.etat === 'film') {
          const i = ['odette', 'gaspard', 'melusine', 'tim', 'victor'].indexOf(n), k = Math.min(1, (8 - S.attente) / 3.2);
          const x0 = 9.5 + i * 1.1, y0 = 17.2, x1 = S.h.x - 2 + i * 0.9, y1 = S.h.y + 1.1 + (i % 2) * 0.5;
          piloterVillageois(p, S, dt, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, k >= 1);
        } else p.montrer(false);
      }
      piloterRaban(S, dt);
    }
    piloterZones(S);
    nouveautes(S);
  } else {   // le menu : la salle, Raban qui flotte, personne d'autre
    fondU.uVeines.value = 0; fondU.uFrappe.value = 0; fondU.uVidOn.value = 0;
    for (const r in persos) persos[r].montrer(false); for (const n in village) village[n].montrer(false);
    if (raban) { raban.montrer(true); raban.poser(RABAN.x, RABAN.y, RABAN.vol + Math.sin(horloge.t * 1.3) * 0.12); raban.jouer('attente'); raban.ecart = 1; raban.brasDroitLibre = true; piloterRabanEnergie(dt); }
    for (const k in FX) FX[k].visible = false;
  }
  for (const r in persos) if (persos[r].visible) persos[r].mix.update(dt);
  for (const n in village) if (village[n].visible) village[n].mix.update(dt);
  if (raban) { defaire(raban); raban.mix.update(dt); ecarter(raban, raban.ecart || 0); }
  R.setRenderTarget(null); R.clear();
  R.render(fondScene, fondCam);
  R.clearDepth();
  R.render(scene, cam);
}
function nouveautes(S) {
  for (const e of S.evts) {
    if (e.t <= etat.vuEvt) continue; etat.vuEvt = e.t;
    if (e.type === 'touche') { etat.rabanGeste = 'touche'; etat.rabanGesteFin = horloge.t + 0.9; }
    if (e.type === 'victoire') S.finT = S.reel;
    if (e.type === 'retour') fondU.uFlash.value = 0.25;
  }
  fondU.uFlash.value *= 0.9;
}

/* ---------- les parties de Raban, à l'écran ---------- */
function centrePartie(i) {
  const nom = PARTS[i]; if (!raban) return ecran(RABAN.x, RABAN.y, 2);
  const os = OS_PART[nom]; let v;
  if (os.length > 1 && raban.os[os[0]] && raban.os[os[1]]) v = raban.point(os[0]).add(raban.point(os[1])).multiplyScalar(0.5);
  else v = raban.point(os[0]);
  if (nom === 'tete') v.y += 0.1 * RABAN.taille;
  return ecranDe(v);
}
// (R, 7 déc.) toucher Raban n'importe où : on prend la partie la plus proche du doigt (dans sa silhouette, un peu élargie)
function partieSous(sx, sy) {
  if (!raban || !raban.visible) return -1;
  const c = [0, 1, 2, 3, 4, 5].map(centrePartie), xs = c.map(q => q[0]), ys = c.map(q => q[1]);
  const m = Math.max(28, (Math.max(...ys) - Math.min(...ys)) * 0.25);
  if (sx < Math.min(...xs) - m || sx > Math.max(...xs) + m || sy < Math.min(...ys) - m * 1.3 || sy > Math.max(...ys) + m) return -1;
  let best = -1, bd = 1e9; for (let i = 0; i < 6; i++) { const d = Math.hypot(c[i][0] - sx, c[i][1] - sy); if (d < bd) { bd = d; best = i; } }
  return best;
}
function rabanMain(cote) { if (!raban) return ecran(RABAN.x, RABAN.y, 2); return ecranDe(raban.point(cote < 0 ? 'RightHand' : 'LeftHand')); }
function persoPoint(role, nomOs, haut) { const p = role === 'villageois' ? monVillageois : persos[role]; if (!p) return null; return ecranDe(p.point(nomOs || 'Spine02', haut)); }

window.Monde = { placer, rendre, ecran, ppm, versSol, centrePartie, partieSous, rabanMain, persoPoint, demarrer, changerRole, pret, VID, progres, PL: () => PL, PARTS, VILLAGEOIS_DE, ECH,
  _: { persos, village, get raban() { return raban; }, cam, R, fondU, OCC, FX, etat, RABAN } };
