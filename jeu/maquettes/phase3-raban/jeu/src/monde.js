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
const TAILLE_HEROS = 1.55 / 1.5;

const can = document.getElementById('c3');
const R = new THREE.WebGLRenderer({ canvas: can, antialias: true, powerPreference: 'high-performance' });
R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.05; R.autoClear = false;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(30, 1, 0.5, 200);
cam.position.set(0, HC, 0); cam.rotation.set(-PITCH, 0, 0); cam.updateMatrixWorld(true);
let W = 1, H = 1, DPR = 1, PL = { ox: 0, oy: 0, s: 1 };
const horloge = { t: 0 };

/* ---------- la projection : la caméra de la peinture, posée sur l'écran ---------- */
function placer(w, h, dpr) {
  W = w; H = h; DPR = dpr;
  let s = Math.max(W / IW, H / (IH + HAUT));
  if (W / (s * IW) < 0.8) s = W / (0.8 * IW);          // jamais moins de 80 % de la largeur de la salle (tablette)
  const ox = (W - IW * s) / 2;
  const oy = H - IH * s;                                 // le bas de la peinture en bas de l'écran ; au-dessus, le ciel (puis la nuit)
  PL = { ox, oy, s };
  R.setPixelRatio(dpr); R.setSize(W, H, false);
  fondU.uRes.value.set(W * dpr, H * dpr); fondU.uDpr.value = dpr; fondU.uEcran.value.set(W, H);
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
  uVeines: { value: 0 }, uFrappe: { value: 0 }, uVid: { value: null }, uVidOn: { value: 0 }, uVidA: { value: new THREE.Vector4(0.346352, 0.000919, -14.2039, -6.72286) },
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
      // l'éruption filmée (Seedance, calée sur la peinture) : on n'ajoute que ce qu'elle allume
      if (uVidOn > 0.0) {
        vec2 vp = vec2(uVidA.x * p.x + uVidA.y * p.y + uVidA.z, -uVidA.y * p.x + uVidA.x * p.y + uVidA.w);
        vec3 v = texture2D(uVid, vec2(vp.x / uVidT.x, 1.0 - vp.y / uVidT.y)).rgb;
        vec3 add = max(v - col - 0.09, 0.0); add *= vec3(1.0, 0.55, 0.55) * smoothstep(0.0, 0.15, add.r - add.b);
        float zoneV = mix(1.0, smoothstep(12.5, 9.0, abs(G.x)) * smoothstep(-30.0, -26.0, G.y), sol);
        col += add * 1.1 * uVidOn * mix(1.0, horsSur, sol) * zoneV;
      }
      // la frappe : tout le sol flambe d'énergie rouge, sauf l'endroit sûr (bordé d'or)
      if (uFrappe > 0.0) {
        float fl = fbm(vec2(G.x * 0.7, G.y * 0.7 - uT * 2.0));
        float feu = sol * horsSur * smoothstep(12.5, 8.5, abs(G.x)) * smoothstep(-29.0, -25.0, G.y) * smoothstep(-4.5, -8.0, G.y) * uFrappe;
        col = mix(col, col * vec3(1.15, 0.55, 0.5), feu * 0.55);
        col += vec3(0.8, 0.10, 0.04) * feu * (0.12 + 0.35 * fl);
        if (uSur.w > 0.5) { float ds = length(G - uSur.xy); float bord = exp(-pow((ds - uSur.z) / 0.18, 2.0)) * sol; col += vec3(1.0, 0.78, 0.32) * bord * uFrappe * 1.4; }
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
const lumRaban = new THREE.PointLight(0xff2418, 22, 16, 1.4); lumRaban.position.set(0, 0.6, -17.6);   // devant lui, en bas : il est éclairé par-dessous, ses pieds rougissent le sol autour scene.add(lumRaban);
const lumFontaine = new THREE.PointLight(0xb8d8ff, 10, 9, 1.5); lumFontaine.position.set(5.5, 1.6, -9.6); scene.add(lumFontaine);
const lumLanterne = new THREE.PointLight(0xffc070, 8, 8, 1.5); lumLanterne.position.set(-4.95, 2.1, -17.7); scene.add(lumLanterne);
const lumArbre = new THREE.PointLight(0xffb060, 7, 9, 1.5); lumArbre.position.set(-6.0, 2.4, -9.5); scene.add(lumArbre);

/* ---------- les chargements (la page Claude ne sert pas les .glb : ils sont en base64 dans des .json) ---------- */
const gl = new GLTFLoader();
gl.register(p => { p.textureLoader = new THREE.TextureLoader(p.options.manager); return { name: 'images_par_img' }; });
const cache = {};
function charger(nom) {
  if (cache[nom]) return cache[nom];
  cache[nom] = fetch(nom + '.json').then(r => { if (!r.ok) throw new Error(nom + ' : ' + r.status); return r.json(); }).then(j => new Promise((ok, ko) => {
    const t = atob(j.glb), u = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) u[i] = t.charCodeAt(i);
    gl.parse(u.buffer, '', ok, ko);
  }));
  return cache[nom];
}
function video(src, boucle) {
  const v = document.createElement('video'); v.muted = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.loop = !!boucle; v.preload = 'auto'; v.crossOrigin = 'anonymous';
  fetch(src).then(r => r.blob()).then(b => { v.src = URL.createObjectURL(b); v.load(); if (boucle) v.play().catch(() => {}); }).catch(() => {});
  return v;
}
const VID = { eruption: video('eruption.mp4', false), impact: video('impact.mp4', false), colonne: video('colonne.mp4', true) };
const VIDJ = [0, 1, 2].map(() => video('impact.mp4', false));   // trois copies, décalées, pour que les jaillissements ne soient pas tous au même instant
const JAIL = [];
function jaillissements() {
  const tex = VIDJ.map(v => { const t = new THREE.VideoTexture(v); t.colorSpace = THREE.SRGBColorSpace; return t; });
  for (let y = 2.5; y <= 16.2; y += 2.6) for (let x = 6.5; x <= 21.5; x += 2.9) {
    const xx = x + ((Math.round(y * 10) % 2) ? 1.3 : 0), i = JAIL.length;
    if (!window.P3 || !window.P3.dansSol(xx, y) || Math.hypot(xx - 12, y - 3.98) < 2.4) continue;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ transparent: true, blending: THREE.AdditiveBlending, depthWrite: false,
      uniforms: { uV: { value: tex[i % 3] }, uF: { value: 0.5 } },
      vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      // le noir de la vidéo retiré (ses noirs ne sont pas tout à fait noirs), un bord rond et doux : on ne voit jamais le carré
      fragmentShader: 'uniform sampler2D uV; uniform float uF; varying vec2 vU; void main(){ vec3 c = texture2D(uV, vU).rgb; c = max(c - 0.08, 0.0) * 1.15; vec2 d = (vU - vec2(0.5, 0.45)) * vec2(1.0, 1.25); float r = 1.0 - smoothstep(0.22, 0.5, length(d)); gl_FragColor = vec4(c * r * uF, 1.0);\n#include <colorspace_fragment>\n }' }));
    m.userData = { x: xx, y, k: i % 3 }; m.visible = false; m.renderOrder = 5; scene.add(m); JAIL.push(m);
  }
}
const texVid = new THREE.VideoTexture(VID.eruption); texVid.colorSpace = THREE.SRGBColorSpace; fondU.uVid.value = texVid;
new THREE.TextureLoader().load('fond.jpg', t => { t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; fondU.uFond.value = t; pret.fond = true; });
const pret = { fond: false };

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
  const noms = ['course', 'marche', 'saut', 'projete', 'attaque', 'soin'];
  await Promise.all(noms.map(async n => {
    const src = Array.isArray(d[n]) ? d[n][0] : d[n], a = await charger(src).catch(() => null); if (!a || !clipDe(a)) return;
    p.ajouter(n, clipDe(a), hanchesY(a.scene)); if (Array.isArray(d[n])) p.gestes[n] = d[n].slice(1);
  }));
  p.jouer('attente'); persos[role] = p; return p;
}
async function chargerVillageois(nom) {
  const g = await charger('v-' + nom), p = new Perso(g, 1); p.nomV = nom;
  await Promise.all(['marche', 'course', 'appel'].map(async n => { const a = await charger('v-' + nom + '-' + n).catch(() => null); if (a && clipDe(a)) p.ajouter(n, clipDe(a), hanchesY(a.scene)); }));
  p.jouer('attente', { temps: Math.random() * 1.5 }); village[nom] = p; return p;
}

/* ---------- Raban, forme d'énergie ---------- */
const RABAN = { x: 12, y: 3.98, vol: 0.5, taille: 1.6 };   // (C) 3,5 m : imposant, et il tient sous la barre de vie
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
  await Promise.all(['sort', 'charge', 'touche', 'colere'].map(async n => { const a = await charger('raban-' + n).catch(() => null); if (a && clipDe(a)) p.ajouter(n, clipDe(a), hanchesY(a.scene)); }));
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
  const tc = new THREE.VideoTexture(VID.colonne); tc.colorSpace = THREE.SRGBColorSpace;
  colonne = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 4.6), new THREE.MeshBasicMaterial({ map: tc, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, opacity: 0.7 }));
  colonne.renderOrder = 0; scene.add(colonne);
  p.jouer('attente'); raban = p; return p;
}

/* ---------- la mise en route ---------- */
let monRole = null, charge = null;
function demarrer(role) {
  monRole = role; if (!JAIL.length) jaillissements(); nomVillageois = VILLAGEOIS_DE[role];
  if (charge) return charge;
  charge = Promise.all([chargerRaban()].concat(Object.keys(HEROS).map(chargerHeros)).concat([chargerVillageois(nomVillageois)]))
    .then(() => { monVillageois = village[nomVillageois]; pret.tout = true; ['gaspard', 'melusine', 'odette', 'tim', 'victor'].forEach(n => { if (!village[n]) chargerVillageois(n).then(p => p.montrer(false)); }); })
    .catch(e => { pret.erreur = String(e); console.error(e); });
  return charge;
}
function changerRole(role) { monRole = role; const n = VILLAGEOIS_DE[role]; if (n !== nomVillageois) { nomVillageois = n; (village[n] ? Promise.resolve(village[n]) : chargerVillageois(n)).then(p => { monVillageois = p; }); } }

/* ---------- ce que fait chacun, image par image ---------- */
const etat = { vuEvt: -1, tirAmi: {}, rabanGeste: null, rabanGesteFin: 0, frappeT: -99, zoneSur: null, vidDebut: -99, megaT: -99, prev: {} };
const VID_PIC = 58 / 24;   // l'instant où l'éruption filmée est la plus forte (image 58 sur 121)
function angleVers(x0, y0, x1, y1) { return Math.atan2(x1 - x0, y1 - y0); }
function piloterHeros(p, S, h, dt, moi) {
  const vivant = moi ? (h.mort <= 0 || h.mort > 10 - 0.9) : !(S.seul && h.mort > 0);
  const film = S.etat === 'film';
  p.montrer((vivant || film) && !(etat.mortVue && !film));
  if (!p.visible) return;
  let z = 0;
  if (moi && h.saut) z = Math.sin(Math.min(1, h.saut.t / 0.32) * Math.PI) * 0.55;
  p.poser(h.x, h.y, z);
  const pr = etat.prev[p.role] || { x: h.x, y: h.y }, vx = (h.x - pr.x) / Math.max(dt, 1e-3), vy = (h.y - pr.y) / Math.max(dt, 1e-3), v = Math.hypot(vx, vy);
  etat.prev[p.role] = { x: h.x, y: h.y };
  const versRaban = angleVers(h.x, h.y, RABAN.x, RABAN.y);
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
  if (v > 0.6) { p.jouer(v > 2.2 ? 'course' : 'marche', { vitesse: v > 2.2 ? Math.max(0.8, v / 4.0) : v / 1.3 }); p.tourner(Math.atan2(vx, vy), dt, 12); }
  else { p.jouer('attente'); p.tourner(film ? versRaban : versRaban, dt, 4); }
}
function piloterVillageois(p, S, dt, x, y, appel) {
  p.montrer(!etat.mortVue || S.etat === 'film'); if (!p.visible) return;
  p.poser(x, y, 0);
  const pr = etat.prev['v' + p.nomV] || { x, y }, vx = (x - pr.x) / Math.max(dt, 1e-3), vy = (y - pr.y) / Math.max(dt, 1e-3), v = Math.hypot(vx, vy);
  etat.prev['v' + p.nomV] = { x, y };
  if (v > 0.5) { p.jouer(v > 2.4 ? 'course' : 'marche', { vitesse: v > 2.4 ? Math.max(0.8, v / 4.2) : v / 1.3 }); p.tourner(Math.atan2(vx, vy), dt, 12); }
  else if (appel) { p.jouer('appel'); p.tourner(angleVers(x, y, 12, 16.5), dt, 6); }
  else { p.jouer('attente'); p.tourner(angleVers(x, y, RABAN.x, RABAN.y), dt, 4); }
}
function prochain(liste, T, champ) { for (const z of liste) if (z[champ] >= T) return z; return null; }
function piloterRaban(S, dt) {
  const p = raban; if (!p) return;
  const t = horloge.t, mort = etat.mortVue && S.etat !== 'film';
  p.montrer(!mort);
  const fini = S.etat === 'fini';
  p.poser(RABAN.x, RABAN.y, RABAN.vol + Math.sin(t * 1.3) * 0.12);
  // il suit mon héros du regard (un peu)
  const cible = Math.max(-0.6, Math.min(0.6, angleVers(RABAN.x, RABAN.y, S.h.x, S.h.y)));
  p.tourner(cible, dt, 2);
  // ses gestes : la grosse zone (il charge, puis il frappe le sol), le tambour, les coups reçus, les éclairs
  const T = S.T, su = S.su, enC2 = S.combat === 2 && S.etat === 'combat';
  const z = enC2 ? prochain(su.zones, T, 'tI') : null, mg = enC2 ? prochain(su.megas, T, 'tI') : null;
  let voulu = S.etat === 'combat' && S.attente <= 0 ? 'sort' : 'attente', o = { vitesse: 0.85 };
  if (z && z.tI - T < 2.7) { voulu = 'charge'; o = { une: true, vitesse: 1 }; }
  else if (z && T - (z.tI - 99) < 0) { /* rien */ }
  if (enC2) { const zp = su.zones.filter(q => q.tI <= T && T - q.tI < 1.4)[0]; if (zp) { voulu = 'colere'; o = { une: true, vitesse: 1 }; } }
  if (mg && mg.tI - T < 2.2 && voulu === 'sort') { voulu = 'charge'; o = { une: true, vitesse: 1.2 }; }
  if (S.combat === 1 && S.vus && S.vus.tambour && S.etat === 'combat') { voulu = 'colere'; o = { vitesse: 1.25 }; }
  if (etat.rabanGeste && horloge.t < etat.rabanGesteFin) { voulu = etat.rabanGeste; o = { une: true, vitesse: 1.5 }; }
  if (fini) { voulu = 'touche'; o = { une: true, vitesse: 0.35 }; }
  p.jouer(voulu, o);
  energie(voulu, fini, S, dt);
}
function piloterRabanEnergie(dt) { energie('attente', false, null, dt); }
function energie(voulu, fini, S, dt) {
  const p = raban, t = horloge.t;
  // l'énergie : plus forte quand il charge, quand il frappe, quand il tambourine
  const fort = (voulu === 'charge' || voulu === 'colere') ? 1.6 : 1.0;
  envU.uFort.value += (fort * (fini && S ? Math.max(0, 1 - (S.reel - (S.finT || S.reel)) / 3) : 1) - envU.uFort.value) * Math.min(1, dt * 4);
  lumRaban.intensity = 22 * envU.uFort.value * (0.85 + 0.15 * Math.sin(t * 13) * Math.sin(t * 7.3));
  if (colonne) {
    const c = p.point('Spine01', 1.4); colonne.position.set(c.x, c.y + 0.3, c.z - 0.6); colonne.quaternion.copy(cam.quaternion);
    colonne.material.opacity = 0.42 * envU.uFort.value; colonne.visible = p.visible;
  }
  if (volutes) {
    volutes.visible = p.visible;
    const pos = volutes.geometry.attributes.position.array, tai = volutes.geometry.attributes.taille.array, alp = volutes.geometry.attributes.alpha.array;
    const os = volutes.userData.os; let k = 0;
    os.forEach((nom, j) => {
      const c = p.point(nom); const rr = nom === 'Spine01' ? 0.55 : nom === 'Head' ? 0.32 : 0.24;
      for (let i = 0; i < 26; i++) {
        const u = i / 26, ph = t * (2.6 + j * 0.3) - u * 2.2 + j * 1.7, ax = j % 2 ? 1 : -1;
        const r2 = rr * (1 + 0.35 * Math.sin(t * 3 + j + u * 6));
        pos[k * 3] = c.x + Math.cos(ph * ax) * r2; pos[k * 3 + 1] = c.y + Math.sin(ph * 1.7) * r2 * 0.6 + (u - 0.5) * 0.25; pos[k * 3 + 2] = c.z + Math.sin(ph * ax) * r2;
        tai[k] = (1 - u) * 0.16 + 0.03; alp[k] = (1 - u) * 0.9 * Math.min(1.4, envU.uFort.value); k++;
      }
    });
    volutes.geometry.attributes.position.needsUpdate = true; volutes.geometry.attributes.taille.needsUpdate = true; volutes.geometry.attributes.alpha.needsUpdate = true;
    volutes.material.uniforms.uEch.value = cam.projectionMatrix.elements[5] * H / 2 * 0.02 * 50;
  }
}

/* ---------- la grosse zone : l'annonce (les fissures), l'éruption filmée, le sol qui flambe ---------- */
function piloterZones(S) {
  const T = S.T, enC2 = S.combat === 2 && S.etat === 'combat';
  let veines = 0, frappe = 0, sur = null;
  if (enC2) {
    for (const z of S.su.zones) {
      const avant = z.tI - T;
      if (avant > 0 && avant <= 6) veines = Math.max(veines, Math.min(1, (6 - avant) / 3.5));
      if (avant <= 0 && avant > -1.6) { frappe = Math.max(frappe, 1 + avant / 1.6); sur = z.lieu; }
      if (avant <= VID_PIC && avant > -1.5 && etat.vidZone !== z.id) {   // l'éruption filmée : on la lance pour que son pic tombe sur la frappe
        etat.vidZone = z.id; try { VID.eruption.currentTime = Math.max(0, VID_PIC - avant); VID.eruption.play().catch(() => {}); } catch (e) {}
        etat.vidDebut = horloge.t;
      }
    }
  }
  // les jaillissements : leur pic (vers 1,2 s dans la vidéo) tombe sur la frappe
  if (enC2) for (const z of S.su.zones) {
    const avant = z.tI - T;
    if (avant <= 1.15 && avant > -1.2 && etat.jailZone !== z.id) {
      etat.jailZone = z.id; etat.jailFin = horloge.t + 3.2 - Math.max(0, 1.15 - avant); const l = window.P3.REG.lieux[z.lieu];
      VIDJ.forEach((v, k) => { try { v.currentTime = 0.05 + k * 0.12 + (1.15 - avant); v.play().catch(() => {}); } catch (e) {} });
      JAIL.forEach(m => { const d = Math.hypot(m.userData.x - l.x, m.userData.y - l.y); m.userData.on = d > (l.sur || 1.4) + 1.1; });
    }
  }
  const jailOn = horloge.t < (etat.jailFin || 0);
  JAIL.forEach(m => {
    m.visible = jailOn && m.userData.on;
    if (!m.visible) return;
    const tai = 3.3 * (0.85 + 0.3 * ((m.userData.x * 7 + m.userData.y * 3) % 1));
    const v = monde(m.userData.x, m.userData.y, 0.05 * tai + 0.1); m.position.copy(v); m.scale.set(tai, tai, 1); m.quaternion.copy(cam.quaternion);
  });
  const vidK = VID.eruption.paused ? 0 : Math.min(1, (horloge.t - etat.vidDebut) / 0.3);
  fondU.uVidOn.value = vidK;
  fondU.uVeines.value += (veines - fondU.uVeines.value) * 0.15;
  fondU.uFrappe.value = frappe;
  if (sur !== null && S.su) { const l = window.P3.REG.lieux[sur]; fondU.uSur.value.set(l.x - OXP, l.y - OYP, l.sur || 1.4, 1); }
  else if (frappe <= 0 && vidK <= 0) fondU.uSur.value.w = 0;
}

/* ---------- l'image ---------- */
let dernier = performance.now();
function rendre(S, dt, sec) {
  decaler(sec ? sec[0] : 0, sec ? sec[1] : 0);
  horloge.t += dt; fondU.uT.value = horloge.t; envU.uT.value = horloge.t;
  if (S) {
    const vivant = S.h.mort <= 0 || S.h.mort > 10 - 0.9;   // (C) on voit d'abord ce qui nous a tués, puis le noir et blanc
    etat.mortVue = !vivant;
    fondU.uGris.value += ((vivant || S.etat === 'film' || S.etat === 'fini' ? 0 : 1) - fondU.uGris.value) * Math.min(1, dt * 5);
    if (pret.tout) {
      piloterHeros(persos[S.moi], S, S.h, dt, true);
      for (const ro in S.amis) if (persos[ro]) piloterHeros(persos[ro], S, S.amis[ro], dt, false);
      const vg = S.villageois, bu = S.bulle, appel = !!(bu && bu.type === 'villageois');
      if (monVillageois) piloterVillageois(monVillageois, S, dt, vg.x, vg.y, appel && vivant);
      // le film d'Odette : tout le village accourt
      for (const n in village) {
        const p = village[n]; if (p === monVillageois) continue;
        if (S.etat === 'film') {
          const i = ['odette', 'gaspard', 'melusine', 'tim', 'victor'].indexOf(n), k = Math.min(1, (8 - S.attente) / 3.2);
          const x0 = 9 + i * 1.6, y0 = 17.4, x1 = S.h.x - 3 + i * 1.5, y1 = S.h.y + 1.6 + (i % 2) * 0.7;
          p.montrer(true); piloterVillageois(p, S, dt, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, k >= 1);
        } else p.montrer(false);
      }
      piloterRaban(S, dt);
    }
    piloterZones(S);
    nouveautes(S);
  } else {   // le menu : la salle, Raban qui flotte, personne d'autre
    fondU.uGris.value = 0; fondU.uVeines.value = 0; fondU.uFrappe.value = 0; fondU.uVidOn.value = 0;
    for (const r in persos) persos[r].montrer(false); for (const n in village) village[n].montrer(false);
    if (raban) { raban.montrer(true); raban.poser(RABAN.x, RABAN.y, RABAN.vol + Math.sin(horloge.t * 1.3) * 0.12); raban.jouer('attente'); piloterRabanEnergie(dt); }
  }
  const gris = fondU.uGris.value > 0.5; OCC.forEach(m => { m.visible = !gris; });
  for (const r in persos) persos[r].mix.update(dt);
  for (const n in village) if (village[n].visible) village[n].mix.update(dt);
  if (raban) raban.mix.update(dt);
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
    if (e.type === 'mort' || e.type === 'retour') fondU.uFlash.value = 0.35;
  }
  fondU.uFlash.value *= 0.9;
}

/* ---------- les parties de Raban, à l'écran ---------- */
function centrePartie(i) {
  const nom = PARTS[i]; if (!raban) return ecran(RABAN.x, RABAN.y, 2);
  const os = OS_PART[nom]; let v;
  if (os.length > 1 && raban.os[os[0]] && raban.os[os[1]]) v = raban.point(os[0]).add(raban.point(os[1])).multiplyScalar(0.5);
  else v = raban.point(os[0]);
  if (nom === 'tete') v.y += 0.08;
  return ecranDe(v);
}
function partieSous(sx, sy) {
  if (!raban || !raban.visible) return -1;
  let best = -1, bd = 1e9; const r = Math.max(34, ppm(RABAN.x, RABAN.y) * 0.55);
  for (let i = 0; i < 6; i++) { const c = centrePartie(i), d = Math.hypot(c[0] - sx, c[1] - sy); if (d < bd) { bd = d; best = i; } }
  return bd < r ? best : -1;
}
function rabanMain(cote) { if (!raban) return ecran(RABAN.x, RABAN.y, 2); return ecranDe(raban.point(cote < 0 ? 'RightHand' : 'LeftHand')); }
function persoPoint(role, nomOs, haut) { const p = role === 'villageois' ? monVillageois : persos[role]; if (!p) return null; return ecranDe(p.point(nomOs || 'Spine02', haut)); }

window.Monde = { placer, rendre, ecran, ppm, versSol, centrePartie, partieSous, rabanMain, persoPoint, demarrer, changerRole, pret, VID, PL: () => PL, PARTS, VILLAGEOIS_DE,
  _: { persos, village, get raban() { return raban; }, cam, R, fondU, OCC, JAIL, VIDJ, etat } };
