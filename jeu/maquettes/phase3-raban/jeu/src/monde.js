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
import { Boucliers } from './bouclier3d.js';
import { AuraRaban } from './raban-aura.js';
import { marquerParties, dorerCorps, eteindreRouge, coucheOr, Paillettes, majOr } from './raban-or.js';
import { Cristal } from './cristal3d.js';
import CT from '../v19/videos.json';   // (v19) toutes les vidéos du corbeau, là où il se pose (v19/preparer.py) ; avant : ../v9/videos.json   // (v10) les temps des vidéos du corbeau et du cristal (v9/preparer.py)

const P3R = (window.P3 ? window.P3.REG.cristal.paliers : [[3, 100], [5.5, 75], [8, 50], [10.5, 25]]).map(x => x[0].toFixed(2));   // (v19) les rayons des paliers de dégâts
const MARGE_Q = (window.P3 && window.P3.REG.cristal ? window.P3.REG.cristal.marge : 0.8).toFixed(2);
// (v12, R 8 déc. 9 h 43 : « je veux qu'elles soient rondes ») les quatre ronds des piqués (regles.js), dans le repère du sol du dessin (X = x − 12, Z = y − 24)
const RONDS_GL = (window.P3 ? window.P3.REG.cristal.ronds : [[9.1, 5.7, 5.4], [16.15, 5.8, 6.16], [15.95, 13.0, 5.12], [9.15, 13.3, 4.17]])
  .map((r, i) => `if (q < ${i}.5) return vec3(${(r[0] - 12).toFixed(3)}, ${(r[1] - 24).toFixed(3)}, ${r[2].toFixed(3)});`).join(' ');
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
// un point de la salle (en pas, z en mètres) → la peinture (en pixels peints ; v < 0 : le ciel ajouté)
function peint(x, y, z) {
  const X = x - OXP, Y = (z || 0) - HC, Z = y - OYP, c = Math.cos(PITCH), sn = Math.sin(PITCH);
  const yc = Y * c - Z * sn, zc = Y * sn + Z * c;
  return [CX + F * X / (-zc), CY - F * yc / (-zc)];
}
const CAM = { base: 1, marge: 17, Hw: 0, x0: 0, y0: 0, pret: false, ZMAX: 1.4 };
function rabanHaut(t) { return peint(RABAN.x, RABAN.y, RABAN.vol + 0.12 + 2.1 * t)[1]; }   // le haut de sa tête (os « head_end » : 1,98 m à la taille 1), quand il remonte en flottant
function placer(w, h, dpr, hautSur) {
  W = w; H = h; DPR = dpr; CAM.marge = (hautSur || 0) + 17;   // (7 déc.) sous la barre de vie de Raban (et sous la barre de l'appli, s'il y en a une)
  let s = Math.max(W / IW, H / (IH + HAUT));
  if (W / (s * IW) < 0.8) s = W / (0.8 * IW);          // jamais moins de 80 % de la largeur de la salle (tablette)
  CAM.base = s;
  R.setPixelRatio(dpr); R.setSize(W, H, false);
  fondU.uRes.value.set(W * dpr, H * dpr); fondU.uDpr.value = dpr; fondU.uEcran.value.set(W, H);
  // (R, 7 déc.) Raban en entier, le plus grand possible : quand on voit toute la salle (le bas de la peinture en bas de l'écran),
  // le haut de sa tête passe juste sous sa barre de vie
  const Hmax = H / s, y0 = Math.min(IH - Hmax, IH), haut = t => (rabanHaut(t) - y0) * s;
  let a = RABAN.min, b = RABAN.max; if (haut(b) >= CAM.marge) a = b; else for (let k = 0; k < 18; k++) { const m = (a + b) / 2; if (haut(m) >= CAM.marge) a = m; else b = m; }
  RABAN.taille = a;
  if (raban) raban.m.scale.setScalar(RABAN.taille);
  CAM.pret = false; cadrer(0, null);
}
// (R, 7 déc. 15 h 10, « comme sur l'autre jeu ») la caméra suit le héros et zoome un peu (jusqu'à 40 %) : Raban reste toujours en entier
// à l'image (sa tête sous sa barre de vie), le héros garde de la place sous lui (pour les pouces) ; plus il descend vers nous, plus on recule
function cadrer(dt, h) {
  const s0 = CAM.base, Hmax = H / s0, Hmin = Hmax / CAM.ZMAX, A = W / H;
  const t = RABAN.taille, vTop = rabanHaut(t);
  const r0 = peint(RABAN.x - 1.3 * t, RABAN.y, RABAN.vol + 1.3 * t)[0], r1 = peint(RABAN.x + 1.3 * t, RABAN.y, RABAN.vol + 1.3 * t)[0];
  let Hw = Hmax, u0 = r0, u1 = r1;
  if (h) {
    const ph = peint(h.x, h.y, 0), g = peint(h.x - 2.2, h.y, 0)[0], d = peint(h.x + 2.2, h.y, 0)[0];
    u0 = Math.min(u0, g); u1 = Math.max(u1, d);
    const Hv = (ph[1] - vTop + 40) / (0.8 - CAM.marge / H), Hl = (u1 - u0) / A;
    Hw = Math.max(Hmin, Math.min(Hmax, Math.max(Hv, Hl)));
  }
  const Ww = Hw * A;
  const x0 = Ww >= IW ? (IW - Ww) / 2 : Math.max(0, Math.min(IW - Ww, (u0 + u1) / 2 - Ww / 2));
  const y0 = Math.max(-HAUT, Math.min(IH - Hw, vTop - CAM.marge * Hw / H));
  const k = CAM.pret ? 1 - Math.exp(-dt * 2.6) : 1; CAM.pret = true;
  CAM.Hw += (Hw - CAM.Hw) * k; CAM.x0 += (x0 - CAM.x0) * k; CAM.y0 += (y0 - CAM.y0) * k;
  const s = H / CAM.Hw; PL = { s, ox: -CAM.x0 * s, oy: -CAM.y0 * s };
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
  uVidT: { value: new THREE.Vector2(2206, 946) }, uRef: { value: null }, uLueur: { value: new THREE.Vector4(0, 0, 1, 0) }, uEcran: { value: new THREE.Vector2(1, 1) }, uSur: { value: new THREE.Vector4(0, 0, 0, 0) }, uGris: { value: 0 }, uFlash: { value: 0 }, uRouge: { value: 0 },
  uCorb: { value: new THREE.Vector4(-1, -1, 0, 0) },   // (v9) le corbeau : les quarts visés (deux au plus), l'avertissement (chez le prisonnier), la frappe (partout)
  uQh: { value: 1 },   // (v21) la part de la vidéo du piqué qui est l'image (1 ; ou moins quand son détourage est rangé dessous)
  uQa: { value: null }, uQaR: { value: null }, uQb: { value: null }, uQbR: { value: null }, uQv: { value: new THREE.Vector4(0, 0, -1, -1) }   // (v10) les vidéos du piqué : A et B (dédoublé), leur force, leur quart
};
const fondMat = new THREE.ShaderMaterial({
  uniforms: fondU, depthTest: false, depthWrite: false, toneMapped: false,
  vertexShader: 'varying vec2 vE; void main(){ vE = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }',
  fragmentShader: `
    uniform sampler2D uFond, uVid, uRef, uQa, uQaR, uQb, uQbR; uniform vec4 uQv; uniform float uQh; uniform vec3 uPlace; uniform vec2 uRes, uVidT; uniform float uDpr, uT, uVeines, uFrappe, uVidOn, uGris, uFlash, uRouge;
    uniform vec4 uVidA, uSur, uLueur, uCorb; uniform vec2 uEcran; varying vec2 vE;
    const float IW = ${IW}.0, IH = ${IH}.0, HAUT = ${HAUT}.0, F = ${F}.0, CX = ${CX}.0, CY = ${CY}.0, HC = ${HC}, CP = ${Math.cos(PITCH).toFixed(6)}, SP = ${Math.sin(PITCH).toFixed(6)};
    float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float bruit(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
      return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
    float fbm(vec2 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 4; i++) { s += a * bruit(p); p *= 2.03; a *= 0.5; } return s; }
    vec3 lin(vec3 c){ return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }
    // (v9) la distance (en mètres) entre un point du sol et un quart de la salle (0 dedans) : coupée par la bande d'or (X = 0) et le bord du temple (Z = -13,7)
    // (v10) le masque d'une vidéo de piqué : son quart (et un peu autour) ; devant, ce qui monte (le corbeau, le dôme) se projette vers le fond :
    // on y est plus large ; le ciel (pas de sol) est gardé
    vec3 rond(float q){ ${RONDS_GL} return vec3(0.0, -99.0, 0.0); }
    // (v12) la vidéo du corbeau : tout ce qui change, dans son rond et un peu autour (le ciel : tout, c'est là que vole le corbeau)
    float masqueQ(vec2 G, float sol, float q){ if (sol < 0.5) return 1.0; vec3 c = rond(q); return 1.0 - smoothstep(c.z + 0.8, c.z + 3.6, length(G - c.xy)); }
    // (v12, R : « un joli cercle en pointillé, avec une transition jolie […] pas plus ») ce que voit le prisonnier : le rond visé, en pointillés ;
    // il se dessine en faisant le tour, se pose à sa taille, ses traits tournent de plus en plus vite jusqu'au piqué
    float anneau(vec2 G, float q, float k){
      vec3 c = rond(q); vec2 v = G - c.xy; float d = length(v); float tour = atan(v.y, v.x) / 6.28318 + 0.5;
      float r = c.z * (0.9 + 0.1 * smoothstep(0.0, 0.35, k));
      float n = floor(c.z * 6.28318 / 0.85);
      float trait = smoothstep(0.30, 0.22, abs(fract(tour * n - uT * (0.25 + 1.4 * k)) - 0.5));
      float dessine = step(tour, smoothstep(0.0, 0.3, k) * 1.001);
      float w = 0.07 + 0.05 * k, ligne = 1.0 - smoothstep(w * 0.5, w, abs(d - r));
      float lueur = exp(-pow((d - r) / (0.3 + 0.2 * k), 2.0));
      return (ligne * trait + lueur * 0.18) * dessine * smoothstep(0.0, 0.12, k); }
    // (v19) le même rond en pointillés, autour d'un point (c, en m) et d'un rayon (r0) ; f : sa force (les ronds de dehors, plus pâles et plus fins)
    float anneauC(vec2 G, vec2 c, float r0, float k, float f){
      vec2 v = G - c; float d = length(v); float tour = atan(v.y, v.x) / 6.28318 + 0.5;
      float r = r0 * (0.9 + 0.1 * smoothstep(0.0, 0.35, k));
      float n = floor(r0 * 6.28318 / 0.85);
      float trait = smoothstep(0.30, 0.22, abs(fract(tour * n - uT * (0.25 + 1.4 * k)) - 0.5));
      float dessine = step(tour, smoothstep(0.0, 0.3, k) * 1.001);
      float w = (0.07 + 0.05 * k) * (0.6 + 0.4 * f), ligne = 1.0 - smoothstep(w * 0.5, w, abs(d - r));
      float lueur = exp(-pow((d - r) / (0.3 + 0.2 * k), 2.0));
      return (ligne * trait + lueur * 0.18) * dessine * smoothstep(0.0, 0.12, k) * f; }
    vec3 videoQ(sampler2D V, sampler2D R, vec2 uv, float force, vec3 col, float m0){
      vec3 v = lin(texture2D(V, uv).rgb), r0 = texture2D(R, uv).rgb; float dd = max(abs(v.r - r0.r), max(abs(v.g - r0.g), abs(v.b - r0.b)));
      return mix(col, v, smoothstep(0.035, 0.11, dd) * m0 * force); }
    float horsQ(vec2 G, float q){ float dx = (q > 0.5 && q < 2.5) ? max(0.0, -G.x) : max(0.0, G.x); float dy = q < 1.5 ? max(0.0, G.y + 13.7) : max(0.0, -13.7 - G.y); return length(vec2(dx, dy)); }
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
      // les fissures peintes (rouge sombre) : elles s'allument et courent depuis le cristal pendant l'annonce
      float lum = dot(col, vec3(0.3, 0.55, 0.15));
      // (v5) seulement le vrai rouge, autour du cristal : l'ancien réglage prenait aussi l'orangé (l'arbre, la fontaine, les allées dorées,
      // les lanternes) et teintait toute la salle en rose pendant la préparation des gros sorts
      float fis = clamp((col.r - max(col.g * 2.2, col.b * 1.6)) * 7.0, 0.0, 1.0) * (1.0 - smoothstep(0.25, 0.6, lum)) * sol * smoothstep(11.0, 6.5, dRaban);
      if (uVeines > 0.0) {
        float front = uVeines * 30.0, onde = smoothstep(front, front - 4.0, dRaban);
        float pulse = 0.65 + 0.35 * sin(uT * 9.0 - dRaban * 0.9);
        float salle = sol * smoothstep(12.0, 8.5, abs(G.x)) * smoothstep(-29.0, -25.0, G.y) * smoothstep(-5.0, -8.5, G.y);
        col += vec3(1.0, 0.13, 0.08) * fis * salle * onde * pulse * 1.5 * uVeines;
        col += vec3(0.35, 0.02, 0.02) * salle * onde * 0.05 * uVeines;
      }
      // la lumière de la boule d'énergie, au sol, sous Raban (elle grandit pendant qu'il la forme)
      if (uLueur.w > 0.0) {
        float dl = length(G - uLueur.xy) / uLueur.z, l = exp(-dl * dl) * sol * uLueur.w;   // (rouge profond, et surtout dans les fissures : pas de voile)
        col += vec3(0.55, 0.04, 0.02) * l * 0.3 + vec3(1.0, 0.14, 0.07) * fis * l * 2.0;
      }
      // (R, 7 déc. 15 h 10) la grosse zone : la vidéo Higgsfield de toute la salle (une par endroit sûr : la vague, les geysers, le tourbillon),
      // calée au pixel sur la peinture. On ne montre de la vidéo QUE ce qui change (sa différence avec sa première image) : jamais de voile
      // sur le reste. L'endroit sûr n'est montré qu'au moment où l'énergie l'entoure : le marbre y reste intact, bordé d'énergie qui bouillonne.
      if (uVidOn > 0.0) {
        vec2 vp = vec2(uVidA.x * p.x + uVidA.y * p.y + uVidA.z, -uVidA.y * p.x + uVidA.x * p.y + uVidA.w);
        vec2 uvv = vec2(vp.x / uVidT.x, 1.0 - vp.y / uVidT.y);
        float dedans = step(0.0, uvv.x) * step(uvv.x, 1.0) * step(0.0, uvv.y) * step(uvv.y, 1.0)
                     * smoothstep(0.0, 0.1, vp.y / uVidT.y)   // (v5) le haut de la vidéo s'efface doucement dans le ciel : les tornades et les ailes du corbeau ne sont jamais coupées net
                     * smoothstep(0.0, 0.05, uvv.x) * smoothstep(1.0, 0.95, uvv.x) * smoothstep(0.0, 0.05, uvv.y);   // (v10, R : « sur grand écran, on voit les bordures ») les côtés et le bas aussi
        uvv = clamp(uvv, 0.0, 1.0);
        vec3 v = lin(texture2D(uVid, uvv).rgb), r0 = texture2D(uRef, uvv).rgb;   // (la vidéo : à décoder nous-mêmes ; la première image l'est déjà)
        float dd = max(abs(v.r - r0.r), max(abs(v.g - r0.g), abs(v.b - r0.b)));
        float m = smoothstep(0.035, 0.11, dd) * dedans * uVidOn;   // (v6 : la 4K agrandie scintille un peu ; on ne montre que les vrais changements)
        float hors = 1.0;
        if (uSur.w > 0.5 && sol > 0.5) {
          float ds = length(G - uSur.xy), seuil = uSur.z * (0.92 + 0.12 * bruit(G * 2.2 + vec2(uT * 1.3, -uT)));
          hors = smoothstep(seuil - 0.12, seuil + 0.12, ds);
          float bord = exp(-pow((ds - seuil - 0.15) / 0.14, 2.0)) * m;
          col += vec3(1.0, 0.25, 0.2) * bord * (0.6 + 0.9 * bruit(G * 5.0 + vec2(0.0, -uT * 4.0)));
        }
        col = mix(col, v, m * hors);   // (R, 7 déc. 19 h 08 : la vidéo telle quelle ; le rouge « repeint » de la v4 était moche — et lourd)
      }
      // (v10, R 8 déc. 1 h 07 : « digne d'Hollywood… générer des vidéos ») LE PIQUÉ : la vidéo de ce quart (Seedance, faite sur la peinture), calée au pixel
      // comme les grosses zones ; on n'en montre que ce qui change, et seulement sur son quart (et un peu autour)
      if (uQv.x > 0.0 || uQv.y > 0.0) {
        vec2 vq = vec2(uVidA.x * p.x + uVidA.y * p.y + uVidA.z, -uVidA.y * p.x + uVidA.x * p.y + uVidA.w);
        vec2 uq = vec2(vq.x / uVidT.x, 1.0 - vq.y / uVidT.y);
        float dq0 = step(0.0, uq.x) * step(uq.x, 1.0) * step(0.0, uq.y) * step(uq.y, 1.0) * smoothstep(0.0, 0.1, vq.y / uVidT.y)
                  * smoothstep(0.0, 0.05, uq.x) * smoothstep(1.0, 0.95, uq.x) * smoothstep(0.0, 0.05, uq.y); uq = clamp(uq, 0.0, 1.0);
        // (v20, R 8 déc. 13 h 57 : « ne fais pas d'effet sur les vidéos, mets-les telles quelles […] mets-les par-dessus l'image […] on voit qu'il y a des fois, il y a
        // la statue qui apparaît par-dessus le corbeau ») : la vidéo entière, opaque, par-dessus la peinture (plus de « ce qui change seulement ») ; seuls ses
        // bords se fondent dans la peinture (v10, R : « sur grand écran, on voit les bordures »)
        if (uQv.x > 0.0) col = mix(col, lin(texture2D(uQa, vec2(uq.x, 1.0 - (1.0 - uq.y) * uQh)).rgb), uQv.x * dq0);
      }
      // (v12, R 8 déc. 9 h 43) LE CORBEAU, chez le prisonnier seulement : le rond visé, en pointillés (rien d'autre : plus d'aplat, plus de veines) ;
      // la frappe, chez tout le monde, c'est la vidéo du corbeau qui se pose
      if (uCorb.z > 0.0 && sol > 0.5) {
        float k = uCorb.z, a = 0.0;
        // (v19) là où il va se poser (uCorb.xy, en m) : le rond où l'on tombe (3 m), bien net, puis ceux où ça fait moins mal (5,5, 8, 10,5 m), de plus en plus pâles
        // (v22) uCorb.w : 1,3 pour un piqué double (il frappe plus large ; sa zone mortelle, non)
        a = anneauC(G, uCorb.xy, ${P3R[0]}, k, 1.0);   // (la zone où l'on tombe ne grandit pas)
        a = max(a, anneauC(G, uCorb.xy, ${P3R[1]} * uCorb.w, k, 0.55)); a = max(a, anneauC(G, uCorb.xy, ${P3R[2]} * uCorb.w, k, 0.35)); a = max(a, anneauC(G, uCorb.xy, ${P3R[3]} * uCorb.w, k, 0.2));
        float puls = 0.75 + 0.25 * sin(uT * (4.0 + 10.0 * k));
        col = mix(col, vec3(1.0, 0.82, 0.78), clamp(a * 0.55, 0.0, 1.0)) + vec3(1.0, 0.12, 0.08) * a * (0.9 + 0.8 * k) * puls;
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
  lancerEssai();
  return pret.tout && pret.fond && pret.videos >= NB_VIDEOS && ESSAI.fait ? 1 : (t ? Math.min(0.99, r / t) : 0);
}
/* (8 déc., 21 h 08 — Romain, avec le Pisteur, dans l'enquête 10 : « impossible de charger la phase 3. Ça reste bloqué sur le chargement […]
   ça bloque à 90 % ou 92 ou 99 ») : les fichiers se lisent TROIS À LA FOIS (avant : la soixantaine d'un coup, tous les films entiers dans la
   mémoire au même moment — de quoi étouffer un téléphone) ; un fichier qui n'avance plus pendant 15 s est abandonné et relu (4 essais) ;
   un film ou une image est gardé tel quel dans un « blob » (avant : une copie de plus en mémoire). LECT : où en est la lecture (montré par
   l'enquête 10 quand le chargement ne bouge plus : Monde.chargement()). */
const LECT = { libres: 3, attente: [], encours: {}, relances: 0, erreur: null };
function placeLecture() { return new Promise(ok => { if (LECT.libres > 0) { LECT.libres--; ok(); } else LECT.attente.push(ok); }); }
function rendreLecture() { const s = LECT.attente.shift(); if (s) s(); else LECT.libres++; }
async function lire(fichier, type) {   // fetch, en comptant les octets ; type : rendre un blob de ce type (un film, une image)
  await placeLecture();
  try {
    for (let n = 1; ; n++) {
      try { return await lireUneFois(fichier, type); }
      catch (e) { PROG.recu[fichier] = 0; if (n >= 4) { LECT.erreur = String(e); throw e; } LECT.relances++; await new Promise(ok => setTimeout(ok, 600 * n)); }
    }
  } finally { delete LECT.encours[fichier]; rendreLecture(); }
}
function lireUneFois(fichier, type) {
  return new Promise((ok, ko) => {
    const ctl = typeof AbortController === 'function' ? new AbortController() : null;
    let vu = performance.now(), fini = false, garde = 0;
    const finir = (f, v) => { if (fini) return; fini = true; clearInterval(garde); f(v); };
    garde = setInterval(() => { if (performance.now() - vu > 15000) { try { if (ctl) ctl.abort(); } catch (e) {} finir(ko, new Error(fichier + ' : plus rien ne vient')); } }, 1000);
    LECT.encours[fichier] = true;
    (async () => {
      const r = await fetch(fichier, ctl ? { signal: ctl.signal } : undefined); if (!r.ok) throw new Error(fichier + ' : ' + r.status);
      vu = performance.now();
      if (!r.body || !r.body.getReader) {
        const b = type ? await r.blob() : await r.arrayBuffer(); PROG.recu[fichier] = type ? b.size : b.byteLength;
        return type && b.type !== type ? new Blob([b], { type }) : b;
      }
      const lec = r.body.getReader(), morceaux = []; let n = 0;
      for (;;) {
        const { done, value } = await lec.read();
        if (fini) { try { lec.cancel(); } catch (e) {} return null; }
        if (done) break; morceaux.push(value); n += value.length; PROG.recu[fichier] = n; vu = performance.now();
      }
      if (type) return new Blob(morceaux, { type });
      const u = new Uint8Array(n); let o = 0; for (const m of morceaux) { u.set(m, o); o += m.length; } return u.buffer;
    })().then(v => finir(ok, v), e => finir(ko, e));
  });
}
function chargement() {   // (pour l'enquête 10 : ce que la page attend encore)
  return { films: pret.videos, nbFilms: NB_VIDEOS, modeles: pret.tout, fond: pret.fond, essai: ESSAI.fait, encours: Object.keys(LECT.encours),
    attente: LECT.attente.length, relances: LECT.relances, erreur: LECT.erreur || pret.erreur };
}
function charger(nom) {
  if (cache[nom]) return cache[nom];
  cache[nom] = lire(nom + '.json').then(b => JSON.parse(new TextDecoder().decode(b))).then(j => new Promise((ok, ko) => {
    const t = atob(j.glb), u = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) u[i] = t.charCodeAt(i);
    gl.parse(u.buffer, '', ok, ko);
  }));
  return cache[nom];
}
const NOMS_Q = (window.P3 ? window.P3.REG.cristal.corbeaux : []).map(v => v.n);   // (v19) les vidéos du corbeau (regles.js : REG.cristal.corbeaux)
const NB_VIDEOS = 10 + NOMS_Q.length;   // (v10) + les quatre piqués du corbeau ; (v11) le cristal qui se forme, le cristal qui éclate (détourés)
function video(src, boucle, compter = true, quand = null) {
  const v = document.createElement('video'); v.muted = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('muted', ''); v.loop = !!boucle; v.preload = 'auto';
  lire(src, 'video/mp4').then(b => {   // la vidéo entière est dans la tablette (un « blob ») : rien à attendre du réseau pendant le combat
    let compte = false; const ok = () => { if (!compte) { compte = true; if (compter) pret.videos++; if (quand) quand(v); } };
    v.addEventListener('loadeddata', ok, { once: true }); setTimeout(ok, 3000);   // (l'iPhone ne prépare pas toujours une vidéo qu'on ne joue pas : elle est déjà là, ça suffit)
    v.src = URL.createObjectURL(b); v.load();
    if (boucle) v.play().catch(() => {});
    else amorcer(v);
  }).catch(e => { pret.erreur = String(e); });
  return v;
}
// on fait jouer chaque vidéo un instant, l'une après l'autre (l'iPhone prépare ainsi sa première image), jamais deux à la fois
let fileAmorce = Promise.resolve();
function amorcer(v) {
  fileAmorce = fileAmorce.then(() => new Promise(ok => {
    let fait = false; const fin = () => { if (fait) return; fait = true; try { v.pause(); v.currentTime = 0; } catch (e) {} ok(); };   // (une seule fois : jamais d'arrêt surprise en plein combat)
    v.play().then(() => setTimeout(fin, 60)).catch(fin); setTimeout(fin, 1500);
  }));
}
function image(src, quoi) {
  lire(src, 'image/jpeg').then(b => new THREE.TextureLoader().load(URL.createObjectURL(b), t => {
    t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; quoi(t); })).catch(e => { pret.erreur = String(e); });
}
// les vidéos Higgsfield (Seedance 2.5, 7 déc. 15 h 20) :
//  - la grosse zone : une vidéo de toute la salle par endroit sûr (0 la lanterne : la vague ; 1 la statue : les geysers ; 2 la fontaine : le
//    tourbillon), faites sur la peinture, calées au pixel ; l'énergie jaillit à 2 s, le sol est couvert à 3 s (c'est la frappe), elle repart à 7 s ;
//    (v5, R 7 déc. 19 h 08 : « 3 nouvelles vidéos bien rouges, encore plus folles ») 0 la lanterne : un immense corbeau rouge déploie ses ailes
//    puis la salle est inondée d'énergie ; 1 la statue : des piliers de lumière rouge, puis une mer de lave aux veines brillantes ; 2 la fontaine :
//    trois tornades rouges et une mer qui tourbillonne. Chacune a ses temps (mesurés : v5/zones.json). En 1920 px : la 4K de la v4 ralentissait tout.
//  - la boule d'énergie qui se forme (des filets qui tournent, se concentrent, un cœur blanc, la boule de plasma) : 5 s, tout dans le cadre ;
//  - l'explosion de la boule ; l'aura (colonne) derrière lui.
// (v7, R 7 déc. 22 h 14 : « l'ordinateur (Windows + Chrome)… dès qu'il fait un gros sort, tout rame… il n'arrive plus à rattraper ») : les grosses
// zones existent en trois finesses (0 : 2880 px, 1 : 1920, 2 : 1280 ; v6/preparer_zones.py, v7/preparer_niveaux.py). On charge d'abord la 1920 ;
// au chargement, un essai mesure ce que l'appareil tient (envoyer une image de la vidéo à la carte graphique, et la suivre en temps réel) :
// s'il est à l'aise, la 2880 se charge en arrière-plan (un iPhone : net) ; s'il peine, la 1280. Pendant le combat, si une zone fait ramer,
// les suivantes passent à la finesse en dessous. (?zones=0|1|2 dans l'adresse : imposer une finesse, pour les essais.)
const LIEUX = ['lanterne', 'statue', 'fontaine'], SUF_Z = ['', '-m', '-l'];
const ZN = [null, null, null];   // par finesse : { v: [3 vidéos], tex: [3], ref: [3], n: éléments prêts (6 = tout) }
const forceZ = (location.search.match(/zones=([012])/) || [])[1];
let nivZ = forceZ !== undefined ? +forceZ : 1, nivVoulu = nivZ;
const ESSAI = { fait: forceZ !== undefined, ms: null, suivi: null, choix: null };
function zonesNiv(n, compter) {
  if (ZN[n]) return ZN[n];
  const z = ZN[n] = { v: [], tex: [], ref: [null, null, null], n: 0 };
  LIEUX.forEach((l, i) => {
    z.v[i] = video('zone-' + l + SUF_Z[n] + '.mp4', false, compter, () => { z.n++; });
    z.tex[i] = texVideo(z.v[i]);
    image('zone-' + l + SUF_Z[n] + '-ref.jpg', t => { z.ref[i] = t; z.n++; });
  });
  return z;
}
// (v10) les quatre piqués (0 la lanterne, 1 la statue, 2 la fontaine, 3 l'arbre) : la vidéo et sa première image (pour ne montrer que ce qui change)
const QV = {}; NOMS_Q.forEach(n => { QV[n] = (n => { const o = { v: video('corbeau-' + n + '.mp4', false), ref: null }; o.tex = texVideo(o.v); image('corbeau-' + n + '-ref.jpg', t => { o.ref = t; }); return o; })(n); });
const VID = { cforme: video('cristal-forme.mp4', false), ccasse: video('cristal-casse.mp4', false), cecran: video('cristal-ecran.mp4', false), get zone() { return ZN[nivZ].v; }, boule: video('boule.mp4', false), explosion: video('explosion.mp4', false), bouclier: video('impact-bouclier.mp4', false),
  colonne: video('colonne.mp4', true) };
const TEXC = {};   // (v11) les images du cristal détouré (creerEffets)
const ZONES_T = [{ eruption: 2.17, frappe: 3.95, fin: 6.9, duree: 8.0 }, { eruption: 2.25, frappe: 3.95, fin: 7.0, duree: 8.0 }, { eruption: 2.04, frappe: 3.75, fin: 6.7, duree: 8.0 }];
let ZONE_T = ZONES_T[0];
function texVideo(v) { const t = new THREE.VideoTexture(v); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; return t; }
zonesNiv(nivZ, true);
// l'essai de l'appareil (une fois, au chargement, sur la vidéo de la lanterne en 1920 px, pendant 1,2 s) : combien de millisecondes pour envoyer
// une image de la vidéo à la carte graphique, et quelle part des images la vidéo arrive à montrer en temps réel
function essaiAppareil() { return new Promise(fin => {
  const v = ZN[1].v[0], g = R.getContext(), tx = g.createTexture(), px = new Uint8Array(4), ms = [];
  let vues = 0, t0 = 0, fini = false;
  const finir = () => {
    if (fini) return; fini = true; try { v.pause(); v.currentTime = 0; } catch (e) {}
    g.deleteTexture(tx); R.resetState();
    ms.sort((a, b) => a - b); const med = ms.length ? ms[ms.length >> 1] : 99, duree = (performance.now() - t0) / 1000, suivi = t0 ? Math.min(1, vues / Math.max(1, duree * 24)) : 0;
    ESSAI.ms = +med.toFixed(1); ESSAI.suivi = +suivi.toFixed(2);
    // 1920 px = 1,6 million de points ; la 2880 en a 2,25 fois plus, la 1280 2,25 fois moins
    ESSAI.choix = med <= 4 && suivi >= 0.85 ? 0 : (med > 9 || suivi < 0.6 ? 2 : 1);
    nivVoulu = ESSAI.choix; ESSAI.fait = true; fin();
    if (nivVoulu !== 1) setTimeout(() => zonesNiv(nivVoulu, false), 0);
  };
  const image1 = () => {
    if (fini) return;
    const a = performance.now();
    g.bindTexture(g.TEXTURE_2D, tx); g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, true);
    try { g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, v); } catch (e) {}
    g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px);   // attend que l'envoi soit fini
    g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, false);
    ms.push(performance.now() - a); vues++;
    if (performance.now() - t0 > 1200) finir(); else v.requestVideoFrameCallback(image1);
  };
  try {
    v.currentTime = 3.0;
    v.play().then(() => { t0 = performance.now(); if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(image1); else finir(); }).catch(finir);
  } catch (e) { finir(); }
  setTimeout(finir, 4000);
}); }
let essaiLance = false;
function lancerEssai() { if (!essaiLance && !ESSAI.fait && ZN[1].n >= 6 && pret.videos >= NB_VIDEOS) { essaiLance = true; fileAmorce = fileAmorce.then(() => essaiAppareil()); } }
image('fond.jpg', t => { fondU.uFond.value = t; pret.fond = true; });
// un effet filmé sur fond noir, posé dans la 3D : le noir retiré (ses noirs ne sont pas tout à fait noirs), un bord rond et très doux
// (rien n'est jamais coupé net) ; teinte : la fumée grise devient rouge sombre ; bords : [bas, haut, côtés] (la part de l'image qui s'efface)
function matEffet(tex, centre, force, rayon, teinte, energie, bords) {
  const B = bords || [0.08, 0.14, 0.08];
  return new THREE.ShaderMaterial({ transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true, toneMapped: false,
    uniforms: { uV: { value: tex }, uF: { value: force || 1 }, uC: { value: new THREE.Vector2(centre ? centre[0] : 0.5, centre ? centre[1] : 0.5) }, uR: { value: rayon || 0.5 }, uTe: { value: teinte ? 1 : 0 }, uEn: { value: energie ? 1 : 0 },
      uB: { value: new THREE.Vector3(B[0], B[1], B[2]) } },
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform sampler2D uV; uniform float uF, uR, uTe, uEn; uniform vec2 uC; uniform vec3 uB; varying vec2 vU; vec3 lin(vec3 c){ return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); } void main(){ vec3 c = texture2D(uV, vU).rgb; c = lin(max(c - 0.05, 0.0) * 1.08);' +
      ' if (uTe > 0.5) c = vec3(c.r, min(c.g, c.r * 0.45), min(c.b, c.r * 0.4));' +
      ' if (uEn > 0.5) { float m = smoothstep(0.02, 0.14, c.r - max(c.g, c.b)); c = (vec3(1.0, 0.08, 0.04) * c.r * 5.0 + vec3(1.0, 0.45, 0.3) * pow(c.r, 2.0) * 4.0) * m; }' +
      ' float r = 1.0 - smoothstep(uR * 0.45, uR, length(vU - uC)); r *= smoothstep(0.0, uB.x, vU.y) * smoothstep(1.0, 1.0 - uB.y, vU.y) * smoothstep(0.0, uB.z, vU.x) * smoothstep(1.0, 1.0 - uB.z, vU.x);' +
      ' gl_FragColor = vec4(c * r * uF, 1.0);\n#include <colorspace_fragment>\n }' });
}
// (v11, R 8 déc. 9 h 08 : « t'as enlevé le fond, tout est à moitié transparent, c'est moche… juste des détourages ») un objet DÉTOURÉ : opaque,
// ses vraies couleurs ; pile : une vidéo dont chaque image porte la couleur en haut et la transparence en bas (v9/detourer.py), sinon une image
// avec sa transparence ; vitre : seulement la partie autour du héros, à moitié (le cristal passe devant lui comme une vitre, on le voit dedans)
function matDetoure(tex, pile) {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: true, toneMapped: false,
    uniforms: { uV: { value: tex }, uPile: { value: pile ? 1 : 0 }, uF: { value: 1 }, uVitre: { value: 0 }, uCH: { value: new THREE.Vector2(0.5, 0.43) }, uRH: { value: new THREE.Vector2(0.2, 0.32) },
      uLum: { value: 0.9 }, uPouls: { value: 0 }, uBord: { value: 0 } },
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform sampler2D uV; uniform float uPile, uF, uVitre, uLum, uPouls, uBord; uniform vec2 uCH, uRH; varying vec2 vU;' +
      ' vec3 lin(vec3 c){ return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }' +
      ' void main(){ vec4 t; float a;' +
      ' if (uPile > 0.5) { t = texture2D(uV, vec2(vU.x, clamp(0.5 + 0.5 * vU.y, 0.502, 0.999))); a = texture2D(uV, vec2(vU.x, clamp(0.5 * vU.y, 0.001, 0.498))).r; a = smoothstep(0.06, 0.94, a); }' +
      ' else { t = texture2D(uV, vU); a = t.a; }' +
      ' if (uVitre > 0.5) a *= 0.55 * (1.0 - smoothstep(0.7, 1.0, length((vU - uCH) / uRH)));' +
      ' if (uBord > 0.0) a *= smoothstep(0.0, uBord, vU.x) * smoothstep(1.0, 1.0 - uBord, vU.x) * smoothstep(0.0, uBord, vU.y) * smoothstep(1.0, 0.98, vU.y);' +   // (les éclats qui sortent de l'image s'effacent : jamais coupés net)
      ' gl_FragColor = vec4(lin(t.rgb) * uLum * (1.0 + 0.5 * uPouls), a * uF);\n#include <colorspace_fragment>\n }' });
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
    this.ombre = ombre(0.9 * (taille || 1)); this.os = {}; this.m.traverse(o => { if (o.isBone) { this.os[o.name] = o; o.userData.q0 = o.quaternion.clone(); o.userData.p0 = o.position.clone(); } });   // (q0, p0 : la pose de repos, pour posesDe)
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

/* ---------- les bruits de pas ----------
   (Romain, 9 déc., 12 h 57 : « la phase 3 contre Raban, tu mets les bruits de pas […] le bruit des pas du héros, tu le mets au même niveau. Et
   après, il y a d'autres personnages. Là aussi, tu mets le bruit de pas, mais extrêmement faible. ») Comme dans la phase 2 (essai-3d, posesDe) :
   pas au hasard, calés sur le film de marche ou de course de chacun — on rejoue la jambe (bassin, cuisse, jambe, pied, pointe) image par
   image, le pied se pose quand sa pointe repasse sous 20 % de sa course. Calculé une fois par personnage et par film. Le son : ecrans.js
   (window.P3Pas). */
function posesDe(p, nom) {
  p.poses = p.poses || {}; if (p.poses[nom]) return p.poses[nom];
  const T = p.poses[nom] = [], a = p.act[nom]; if (!a) return T;
  const clip = a.getClip(), piste = n => { const tr = clip.tracks.find(x => x.name === n); return tr ? tr.createInterpolant() : null; };
  const D = clip.duration, N = 120, m = new THREE.Matrix4(), m2 = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), un = new THREE.Vector3(1, 1, 1);
  for (const cote of ['Left', 'Right']) {
    const os = ['Hips', cote + 'UpLeg', cote + 'Leg', cote + 'Foot', cote + 'ToeBase'].map(n => p.os[n]).filter((o, k) => o || k < 4);   // (sans os de pointe : le pied)
    if (os.some(o => !o)) continue;
    const rot = os.map(o => piste(o.name + '.quaternion')), pos = piste('Hips.position'), ys = [];
    for (let i = 0; i < N; i++) {
      const t = i / N * D; m.identity();
      os.forEach((o, k) => {
        if (rot[k]) { const r = rot[k].evaluate(t); q.set(r[0], r[1], r[2], r[3]); } else q.copy(o.userData.q0 || o.quaternion);   // (un os que le film ne bouge pas : sa pose de repos, pas celle du moment)
        if (k === 0 && pos) { const r = pos.evaluate(t); v.set(r[0], r[1], r[2]); } else v.copy(o.userData.p0 || o.position);
        m.multiply(m2.compose(v, q, un));
      });
      ys.push(m.elements[13]);
    }
    const bas = Math.min(...ys), haut = Math.max(...ys), seuil = bas + 0.2 * (haut - bas);
    for (let i = 0; i < N; i++) if (ys[(i + N - 1) % N] > seuil && ys[i] <= seuil) T.push(i / N * D);
  }
  T.sort((a, b) => a - b);
  for (let i = T.length - 1; i > 0; i--) if (T[i] - T[i - 1] < 0.25) T.splice(i, 1);
  return T;
}
const PAS = { moi: 0, autres: 0 };   // (pour les essais)
function ecouterPas(p, moi) {
  const a = p.cur, n = p.nom;
  if (!a || (n !== 'course' && n !== 'marche')) { p.pasA = null; return; }
  const T = posesDe(p, n), d = a.getClip().duration, t1 = ((a.time % d) + d) % d, t0 = p.pasA === a ? p.pasT : t1;
  if (t0 !== t1) for (const x of T) if (t0 < t1 ? x > t0 && x <= t1 : x > t0 || x <= t1) { PAS[moi ? 'moi' : 'autres']++; if (window.P3Pas) window.P3Pas(moi, n === 'course', p.role); break; }
  p.pasA = a; p.pasT = t1;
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
const RABAN = { x: 12, y: 8.0, vol: 0, taille: 1.5, max: 2.8, min: 1.0 };   // (R, 7 déc. 18 h 26) il ne flotte plus : debout, les pieds calés au sol (poserPieds) ; devant le cristal, le plus grand possible ; sa taille est réglée par placer()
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
    eteindreRouge(sh);   // (v6) le rouge s'efface sur le membre doré (la partie à viser)
  };
  const e = new THREE.SkinnedMesh(mesh.geometry, mat); e.bind(mesh.skeleton, mesh.bindMatrix); e.frustumCulled = false; e.renderOrder = 3;
  mesh.parent.add(e); return e;
}
async function chargerRaban() {
  const g = await charger('raban'), p = new Perso(g, RABAN.taille);
  await Promise.all(['sort', 'charge', 'touche', 'colere', 'eclair', 'boule', 'sol'].map(async n => { const a = await charger('raban-' + n).catch(() => null); if (a && clipDe(a)) p.ajouter(n, clipDe(a), hanchesY(a.scene)); }));
  const corps = []; p.m.traverse(o => { if (o.isSkinnedMesh && !o.userData.env) corps.push(o); });
  for (const o of corps) { marquerParties(o); o.material = o.material.clone(); o.material.emissive = new THREE.Color(0x0c0001); o.material.emissiveIntensity = 1; dorerCorps(o.material);
    enveloppes.push(enveloppe(o, 0.025, 0xff2a18, 0.3), enveloppe(o, 0.09, 0xff1208, 0.2)); coucheOr(o); }   // (v6) coucheOr : la partie à viser, dorée   // (R, 7 déc. 15 h 10) moins de rouge partout : son manteau de plumes noires se voit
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
  // la colonne d'énergie (vidéo Higgsfield sur fond noir, en boucle), derrière lui — (v10, R 8 déc. 1 h 12 : « sur grand écran… on voit les côtés
  // de la vidéo de l'aura… fais une petite transition ») son noir retiré (il n'était pas tout à fait noir : le rectangle se voyait) et ses quatre
  // bords en fondu
  const tc = texVideo(VID.colonne);
  colonne = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 4.6), matEffet(tc, [0.5, 0.5], 0.7, 3.0, false, false, [0.16, 0.2, 0.22]));
  colonne.renderOrder = 0; scene.add(colonne);
  mesurerPieds(p);
  p.jouer('attente'); raban = p; return p;
}
// (R, 7 déc. 18 h 26, « traque ses pieds pour le fixer au sol ») : au repos, on mesure la hauteur de ses orteils au-dessus de la semelle et le
// milieu de ses pieds ; à chaque image, après l'animation, on remonte ou descend tout Raban pour que son pied le plus bas touche le sol,
// et on le décale pour que le milieu de ses pieds reste à sa place : il ne flotte plus et ne glisse plus
function mesurerPieds(p) {
  p.racine.updateMatrixWorld(true);
  const bas = new THREE.Box3(); p.m.traverse(o => { if (o.isSkinnedMesh && !o.userData.env) { o.geometry.computeBoundingBox(); bas.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld)); } });
  const sc = p.m.scale.x, r = p.racine.position, fl = p.point('LeftFoot'), fr = p.point('RightFoot');
  const orteil = Math.min(p.point('LeftToeBase').y, p.point('RightToeBase').y);
  p.pied = { h: Math.max(0, orteil - bas.min.y) / sc, mx: ((fl.x + fr.x) / 2 - r.x) / sc, mz: ((fl.z + fr.z) / 2 - r.z) / sc };
}
function poserPieds(p) {
  if (!p.pied || !p.os.LeftToeBase || !p.os.RightToeBase) return;
  p.racine.updateMatrixWorld(true);
  const sc = p.m.scale.x, r = p.racine.position, fl = p.point('LeftFoot'), fr = p.point('RightFoot');
  const orteil = Math.min(p.point('LeftToeBase').y, p.point('RightToeBase').y);
  const ca = Math.cos(p.a), sa = Math.sin(p.a), vx = (p.pied.mx * ca + p.pied.mz * sa) * sc, vz = (-p.pied.mx * sa + p.pied.mz * ca) * sc;
  const dx = r.x + vx - (fl.x + fr.x) / 2, dz = r.z + vz - (fl.z + fr.z) / 2;   // (le milieu des pieds, ramené à sa place)
  r.x += dx; r.z += dz;
  r.y += p.pied.h * sc - orteil;
  p.racine.updateMatrixWorld(true);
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
const FX = {};
function plan(mat, ordre) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat); m.renderOrder = ordre || 6; m.visible = false; scene.add(m); return m; }
function creerEffets() {
  FX.boule = plan(matEffet(texVideo(VID.boule), [0.5, 0.5], 1.15, 0.5), 7);            // la boule qui se forme entre ses mains, puis qui file
  FX.explo = plan(matEffet(texVideo(VID.explosion), [0.5, 0.5], 1.2, 0.62), 7);        // son explosion sur le héros (sans bouclier) — (v7) refaite : une boule de feu rouge-orangé, ronde, au milieu d'un grand cadre noir
  FX.bouc = plan(matEffet(texVideo(VID.bouclier), [0.5, 0.42], 1.2, 0.75), 9);   // (la vidéo est déjà « énergie seule » : v4/energie_bouclier.py)   // (R, 7 déc. 18 h 26) l'énergie qui s'écrase et coule sur le bouclier (invisible dans la vidéo : c'est notre dôme bleu)
  FX.trait = plan(new THREE.MeshBasicMaterial({ map: rondTex, color: 0xff3020, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }), 6);
  FX.coeur = plan(new THREE.MeshBasicMaterial({ map: rondTex, color: 0xffd0c0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }), 8);
  FX.onde = plan(new THREE.MeshBasicMaterial({ map: (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); const g = x.createRadialGradient(64, 64, 40, 64, 64, 63);
    g.addColorStop(0, 'rgba(255,80,60,0)'); g.addColorStop(0.7, 'rgba(255,140,120,1)'); g.addColorStop(1, 'rgba(255,60,40,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })(),
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }), 6);
  FX.onde.rotation.x = -Math.PI / 2;
  // (v11) le cristal DÉTOURÉ (fond vert retiré : opaque, ses vraies couleurs) : il jaillit (vidéo), il tient (une image : la dernière de la vidéo),
  // il se fend puis vole en éclats (vidéo qui part de cette image) ; deux plaques : derrière le héros (pleine), devant lui (la vitre, à moitié)
  TEXC.forme = texVideo(VID.cforme); TEXC.casse = texVideo(VID.ccasse); TEXC.ecran = texVideo(VID.cecran);   // (v12) + les cristaux qui poussent sur les bords de l'écran du prisonnier
  TEXC.cadre = new THREE.TextureLoader().load('cristal-cadre.png'); TEXC.cadre.colorSpace = THREE.NoColorSpace; TEXC.cadre.generateMipmaps = false; TEXC.cadre.minFilter = THREE.LinearFilter;
  TEXC.tenu = new THREE.TextureLoader().load('cristal-tenu.png'); TEXC.tenu.colorSpace = THREE.NoColorSpace; TEXC.tenu.generateMipmaps = false; TEXC.tenu.minFilter = THREE.LinearFilter;
  FX.cDos = plan(matDetoure(TEXC.tenu, false), 5); FX.cFace = plan(matDetoure(TEXC.tenu, false), 9);
  { const I = CT.cristal.image, u = FX.cFace.material.uniforms;   // (la vitre : autour du héros, qui flotte au centre, de 0,2 à 1,5 m)
    u.uCH.value.set(0.5, 0.5 + (0.85 - I.y) / I.taille); u.uRH.value.set(0.42 / I.taille, 0.7 / I.taille); }
  FX.lum = new THREE.PointLight(0xff3020, 0, 9, 1.4); scene.add(FX.lum);
}
creerEffets();
const BOUC = Boucliers(scene, rondTex);
const AURA = AuraRaban(scene, rondTex);
const PAIL = Paillettes(scene, rondTex);   // (v6) les paillettes dorées d'Elyra autour de la partie à viser
const CRIS = Cristal(scene);   // (v9) le cristal de Raban
const CENTRES_Q = [[8.8, 5.2], [17.5, 5.0], [15.0, 13.2], [10.4, 12.8]];   // (v9) le milieu de chaque quart (lanterne, statue, fontaine, arbre)
const etatCristal = { pres: 1 };

/* ---------- ce que fait chacun, image par image ---------- */
const etat = { vuEvt: -1, rabanGeste: null, rabanGesteFin: 0, vidZone: null, prev: {}, mort: false, charge: 0, signaux: [] };
function angleVers(x0, y0, x1, y1) { return Math.atan2(x1 - x0, y1 - y0); }
function vitesseCourse(v) { return Math.max(0.8, Math.min(1.9, v / (3.6 * ECH))); }
// (v10, R : « on se doute pas qu'un personnage est dans le cristal ») le héros enfermé luit de sa couleur, de l'intérieur
const COUL_HEROS = { barde: 0xff8fb3, sage: 0x6cb6ff, alchimiste: 0xb48cff, pisteur: 0x5fcf86 };
function briller(p, k) {
  if ((p.brille || 0) === k) return; p.brille = k;
  p.m.traverse(o => { if (!o.isMesh || !o.material || !o.material.emissive) return;
    if (!o.userData.em0) o.userData.em0 = { c: o.material.emissive.clone(), i: o.material.emissiveIntensity };
    if (k > 0) { o.material.emissive.setHex(COUL_HEROS[p.role] || 0xffffff); o.material.emissiveIntensity = k; } else { o.material.emissive.copy(o.userData.em0.c); o.material.emissiveIntensity = o.userData.em0.i; } });
}
function piloterHeros(p, S, h, dt, moi) {
  const film = S.etat === 'film';
  p.montrer(true); briller(p, 0);
  // (R, 7 déc. 14 h 14) mort : il tombe et reste à terre (15 s), tout continue autour ; puis il se relève
  // (R, 8 déc. 19 h 52) la fin du premier combat : la tempête d'éclairs nous PROJETTE au sol — chacun glisse en arrière (1,4 m, loin de
  // Raban) en tombant ; à quatre aussi, les trois autres tombent (d'habitude, ils ne meurent pas)
  const c1 = S.combat === 1 && S.finC1 !== undefined && S.vus && S.vus.finC1;
  const projete = (x, y) => { if (!c1) return [x, y]; const k = lisse(0, 0.35, S.reel - S.finC1) * 1.4, a = Math.atan2(x - RABAN.x, y - RABAN.y); return [x + Math.sin(a) * k, y + Math.cos(a) * k]; };
  if (moi && h.mort > 0 && !film) {
    const q = projete(h.x, h.y); p.poser(q[0], q[1], 0);
    if (p.nom !== 'tombe') p.jouer('tombe', { une: true, fondu: 0.12, vitesse: c1 ? 1.5 : 1 });
    p.releve = true; return;
  }
  if (!moi && (S.seul || c1) && h.mort > 0 && !film) { const q = projete(h.x, h.y); p.poser(q[0], q[1], 0); if (p.nom !== 'tombe') p.jouer('tombe', { une: true, fondu: 0.12, vitesse: c1 ? 1.5 : 1 }); if (c1) p.releve = true; return; }
  // (v9) enfermé dans le cristal : il flotte un peu, figé, au ralenti, face à nous
  const crP = S.combat === 2 && window.P3 ? window.P3.cristalA(S.su, S.T) : null;
  if (crP && !film && crP.prisonnier === p.role && S.T < crP.casse) {
    const KC = window.P3.REG.cristal.centre; p.poser(KC.x, KC.y, 0.22 + 0.05 * Math.sin(horloge.t * 1.3)); p.jouer('attente', { vitesse: 0.22 }); p.tourner(0, dt, 3);
    briller(p, 0);   // (v11) plus de surbrillance (R : « t'as tout mis en surbrillance »)
    etat.prev[p.role] = { x: KC.x, y: KC.y }; p.releve = false; p.lache = null; return;
  }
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
// le gros sort que Raban prépare ou lance en ce moment (u : le temps depuis l'impact, négatif pendant la préparation)
function sortEnCours(S, T) {
  if (S.combat !== 2 || (S.etat !== 'combat' && S.etat !== 'fini')) return null;
  for (const z of S.su.zones) { if (z.tA > T + 30) break; if (T >= z.tA && T < z.tI + 1.6) return { q: 'zone', z, u: T - z.tI }; }
  for (const m of S.su.megas) { if (m.tP > T + 30) break; if (T >= m.tP && T < m.tI + 1.4) return { q: 'boule', m, u: T - m.tI }; }
  return null;
}
const ZPREP = 6.5, BPREP = 5.0;   // (R, 7 déc. 15 h 10) il se concentre 6,5 s avant la grosse zone, 5 s avant la boule
function lisse(a, b, x) { const k = Math.max(0, Math.min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k); }
const REG_FILM = () => (window.P3 ? window.P3.REG.film : 9);
function piloterRaban(S, dt) {
  const p = raban; if (!p) return;
  const t = horloge.t, T = S.T, fini = S.etat === 'fini';
  // (v9) pendant un cristal, Raban n'est plus là : il monte et se défait en corbeau (0,2 → 0,9 s), puis revient à la fin (la dernière seconde)
  const crR = S.combat === 2 && window.P3 ? window.P3.cristalA(S.su, T) : null;
  etatCristal.pres = !crR ? 1 : (T - crR.t0 < 0.9 ? 1 - lisse(0.2, 0.9, T - crR.t0) : (T > crR.fin - 1.1 ? lisse(crR.fin - 1.1, crR.fin - 0.15, T) : 0));
  p.montrer(etatCristal.pres > 0.02);
  p.poser(RABAN.x, RABAN.y, 0);
  p.tourner(Math.max(-0.5, Math.min(0.5, angleVers(RABAN.x, RABAN.y, S.h.x, S.h.y))), dt, 2);
  const sort = fini ? null : sortEnCours(S, T);
  let voulu = 'attente', o = { vitesse: 0.9 }, charge = 0, pose = null;
  if (sort && sort.q === 'zone') {
    // LA GROSSE ZONE : il se concentre longtemps (« Charged_Spell_Cast », tenu, qui tremble), les ailes grandes ouvertes, l'énergie monte
    // en tourbillon à ses pieds ; puis il lève le poing et frappe le sol (« Charged_Ground_Slam ») : l'énergie jaillit (2 s dans la vidéo) ;
    // la vague couvre la salle à l'impact (3 s)
    ZONE_T = ZONES_T[sort.z.lieu] || ZONES_T[0];
    const u = sort.u, uPoing = -(ZONE_T.frappe - ZONE_T.eruption), u0 = uPoing - GESTE.sol.pic;
    if (u < u0) {
      const k = (u + ZPREP) / (u0 + ZPREP);
      pose = { nom: 'charge', t: 1.35 * lisse(0, 0.3, k) + (k > 0.3 ? 0.18 * Math.sin((k - 0.3) * 14) * lisse(0.3, 0.5, k) : 0) + 0.25 * lisse(0.6, 1, k) };
      charge = 0.3 + 0.7 * lisse(0, 0.85, k);
    } else { voulu = 'sol'; o = { une: true, vitesse: 1, temps: Math.max(0, u - u0), fondu: 0.25 }; charge = u < uPoing ? 1 : Math.max(0, 1 - (u - uPoing) / 2); }
  } else if (sort && sort.q === 'boule') {
    // LA BOULE : il lève les mains et la forme 5 s (« mage_soell_cast_3 », tenu, les mains l'une vers l'autre) ; puis il la pousse d'un coup
    const u = sort.u;
    if (u < -0.3) { const k = (u + BPREP) / (BPREP - 0.3); pose = { nom: 'boule', t: 1.2 * Math.pow(lisse(0, 0.25, k), 0.8) + 0.04 * Math.sin(t * 9) * lisse(0.2, 0.5, k) }; charge = 0.25 + 0.75 * k; }
    else if (u < 0) pose = { nom: 'boule', t: 1.2 + 0.35 * (u + 0.3) / 0.3 }, charge = 1;
    else { voulu = 'boule'; o = { une: true, vitesse: 1, temps: 1.55 + u, fondu: 0.05 }; charge = Math.max(0, 1 - u); }
  } else if (crR) {   // (v9) il se concentre en disparaissant, et en revenant
    pose = { nom: 'charge', t: 1.35 * lisse(0, 0.6, T - crR.t0 < 2 ? T - crR.t0 : crR.fin - T) }; charge = 1;
  } else if (S.etat === 'combat' && S.combat === 1 && window.P3 && T >= window.P3.REG.combat1.tenir) {
    // (R, 8 déc. 19 h 52) « je vais vous montrer ma réelle puissance » : il se concentre (l'énergie monte) ; puis il tend la main et la
    // tempête d'éclairs part (« comme Palpatine »), la main tendue qui tremble, l'énergie au plus fort ; tout le monde tombe
    const C1 = window.P3.REG.combat1, u = T - C1.tenir;
    if (u < C1.puissance) { const k = u / C1.puissance; pose = { nom: 'charge', t: 1.35 * lisse(0, 0.5, k) + 0.12 * Math.sin(t * 11) * lisse(0.4, 1, k) }; charge = 0.4 + 0.6 * lisse(0, 1, k); }
    else { pose = { nom: 'eclair', t: GESTE.eclair.pic + 0.025 * Math.sin(t * 37) }; charge = u < C1.puissance + C1.tempete + 0.6 ? 1 : 0.5; }
  } else if (S.etat === 'combat' && S.attente <= 0) {   // entre deux gros sorts : l'éclair, sans arrêt (la main droite tendue au moment où il part)
    const avant = S.prochainEclair - T, tambour = false;
    if (tambour) { voulu = 'colere'; o = { vitesse: 1.25 }; }
    else if (avant <= GESTE.eclair.pic / GESTE.eclair.vit + 0.02 && etat.eclairPour !== S.prochainEclair) {
      etat.eclairPour = S.prochainEclair; p.jouer('eclair', { une: true, relancer: true, vitesse: GESTE.eclair.vit, fondu: 0.15, temps: Math.max(0, GESTE.eclair.pic - avant * GESTE.eclair.vit) });
      etat.eclairFin = t + 2.7 / GESTE.eclair.vit;
    }
    if (!tambour && t < (etat.eclairFin || 0)) voulu = 'eclair';
  }
  if (!sort && etat.rabanGeste && t < etat.rabanGesteFin) { voulu = etat.rabanGeste; o = { une: true, vitesse: 1.5 }; }
  if (fini) { voulu = 'touche'; o = { une: true, vitesse: 0.35 }; }
  if (pose) p.geste(pose.nom, pose.t);
  else if (voulu !== 'eclair') p.jouer(voulu, o);
  p.brasDroitLibre = !pose && voulu === 'attente';
  p.ecart = (p.ecart || 0) + (((!pose && (voulu === 'attente' || voulu === 'eclair')) ? 1 : 0) - (p.ecart || 0)) * Math.min(1, dt * 4);
  etat.charge += (charge - etat.charge) * Math.min(1, dt * 5);
  energie(fini, S, dt);
  effetsBoule(S, sort, dt);
  effetsZone(S, sort, dt);
}
function piloterRabanEnergie(dt) { energie(false, null, dt); }
function energie(fini, S, dt) {
  const p = raban, t = horloge.t, c = etat.charge;
  envU.uFort.value = (1 + 0.9 * c) * (fini && S ? Math.max(0, 1 - (S.reel - (S.finT || S.reel)) / 3) : 1) * (S ? etatCristal.pres : 1);
  lumRaban.position.set(RABAN.x - OXP, 0.6, RABAN.y - OYP + 1.9);
  lumRaban.intensity = (16 + 12 * c) * envU.uFort.value * (0.85 + 0.15 * Math.sin(t * 13) * Math.sin(t * 7.3));
  if (colonne) {
    const q = p.point('Spine01', 1.4); colonne.position.set(q.x, q.y + 0.3, q.z - 0.6); colonne.quaternion.copy(cam.quaternion);
    colonne.scale.setScalar(RABAN.taille / 1.3 * (1 + 0.3 * c)); colonne.material.uniforms.uF.value = 1.1 * (0.25 + 0.35 * c) * envU.uFort.value; colonne.visible = p.visible;
  }
  if (volutes) {
    volutes.visible = p.visible;
    const pos = volutes.geometry.attributes.position.array, tai = volutes.geometry.attributes.taille.array, alp = volutes.geometry.attributes.alpha.array;
    const os = volutes.userData.os; let k = 0, e = RABAN.taille / 1.3;
    os.forEach((nom, j) => {
      const q = p.point(nom); const rr = (nom === 'Spine01' ? 0.55 : nom === 'Head' ? 0.32 : 0.24) * e;
      for (let i = 0; i < 26; i++) {
        const u = i / 26, ph = t * (2.6 + j * 0.3) - u * 2.2 + j * 1.7, ax = j % 2 ? 1 : -1;   // (R, 7 déc. 18 h 26 : même vitesse ; elles grossissent)
        const r2 = rr * (1 + 0.35 * Math.sin(t * 3 + j + u * 6));
        pos[k * 3] = q.x + Math.cos(ph * ax) * r2; pos[k * 3 + 1] = q.y + Math.sin(ph * 1.7) * r2 * 0.6 + (u - 0.5) * 0.25 * e; pos[k * 3 + 2] = q.z + Math.sin(ph * ax) * r2;
        tai[k] = ((1 - u) * 0.16 + 0.03) * e * (1 + 1.2 * c); alp[k] = (1 - u) * 0.9 * Math.min(1.4, envU.uFort.value); k++;
      }
    });
    volutes.geometry.attributes.position.needsUpdate = true; volutes.geometry.attributes.taille.needsUpdate = true; volutes.geometry.attributes.alpha.needsUpdate = true;
    volutes.material.uniforms.uEch.value = cam.projectionMatrix.elements[5] * H / 2 * 0.02 * 50;
  }
  AURA.maj(p, RABAN.taille * (S ? Math.max(0.05, etatCristal.pres) : 1), c, cam, t, dt, p.visible);
}
function videoA(v, tv, base) {   // une vidéo jouée calée sur l'horloge du jeu : on la lance au bon moment, puis on la laisse filer ; base : sa vitesse (v20 : le corbeau qui arrive vite)
  base = base || 1;
  // (v7) plus jamais de saut en pleine lecture : sur un ordinateur qui peine, chaque saut redécode tout depuis l'image clé et le fait ramer
  // davantage (« il n'arrive plus à rattraper ») ; si elle traîne, elle accélère un peu (jusqu'à ×1,25), si elle est en avance, elle ralentit
  const t = performance.now();
  if (v.paused || v.ended) { if (!v.__lance || t - v.__lance > 400) { v.__lance = t; if (!v.__fixe) v.playbackRate = base; try { v.currentTime = Math.max(0, tv); } catch (e) {} v.play().catch(() => {}); } return; }
  if (v.__fixe) return;   // (les essais pas à pas tiennent la vidéo eux-mêmes)
  const retard = tv - v.currentTime; if (v.currentTime > 0.8) v.__retard = Math.max(v.__retard || 0, retard);   // (le démarrage ne compte pas)
  const r = base * (Math.abs(retard) < 0.08 ? 1 : Math.max(0.85, Math.min(1.25, 1 + retard * 0.6 / base))); if (Math.abs(v.playbackRate - r) > 0.02 * base) v.playbackRate = r;
}
function cibleMega(S, mg, sol) {
  const ro = mg.cible, p = persos[ro], h = ro === S.moi ? S.h : S.amis[ro];
  if (!h) return monde(RABAN.x, RABAN.y + 4, 0).clone();
  if (sol || !p) return monde(h.x, h.y, 0).clone();
  return p.point('Spine02', 0.5);
}
function boucliereLeve(S, ro, T) { const h = ro === S.moi ? S.h : S.amis[ro]; return !!h && (h.bouclierFin > T || (ro === S.moi && h.intouchable > 0)); }
const _dev = new THREE.Vector3();
function effetsBoule(S, sort, dt) {
  const t = horloge.t, T = S.T;
  ['boule', 'coeur', 'trait'].forEach(k => { FX[k].visible = false; });
  fondU.uLueur.value.w = 0;
  if (sort && sort.q === 'boule' && sort.u < 0) {
    const u = sort.u, k = Math.min(1, (u + BPREP) / BPREP);
    const mains = raban.point('RightHand').add(raban.point('LeftHand')).multiplyScalar(0.5);
    _dev.set(Math.sin(raban.a), 0, Math.cos(raban.a)).multiplyScalar(0.3 * RABAN.taille);
    let pos = mains.add(_dev), taille = RABAN.taille * (1.2 + 1.0 * k);   // (R) « une énorme boule d'énergie qui grandit »
    videoA(VID.boule, Math.min(4.95, u + BPREP));
    if (u > -0.3) {   // elle file, très vite, sur un seul héros
      const q = (u + 0.3) / 0.3, cible = cibleMega(S, sort.m);
      const dep = pos.clone(); pos = dep.clone().lerp(cible, q * q); taille *= 0.75;
      FX.trait.visible = true; const mil = dep.clone().lerp(pos, 0.5); FX.trait.position.copy(mil); FX.trait.quaternion.copy(cam.quaternion);
      const a = ecranDe(dep), b = ecranDe(pos), ang = Math.atan2(-(b[1] - a[1]), b[0] - a[0]); FX.trait.rotateZ(ang);
      FX.trait.scale.set(Math.max(0.3, dep.distanceTo(pos)), 0.3 * RABAN.taille, 1);
    }
    FX.boule.visible = true; FX.boule.position.copy(pos); FX.boule.quaternion.copy(cam.quaternion); FX.boule.scale.setScalar(taille);
    FX.coeur.visible = k > 0.55; FX.coeur.position.copy(pos); FX.coeur.quaternion.copy(cam.quaternion); FX.coeur.scale.setScalar(taille * (0.12 + 0.03 * Math.sin(t * 20)) * lisse(0.55, 0.8, k));
    FX.lum.visible = true; FX.lum.position.copy(pos); FX.lum.intensity = 4 + 16 * k;
    // la lumière monte au sol, sous lui
    fondU.uLueur.value.set(RABAN.x - OXP, RABAN.y - OYP, 1.8 * RABAN.taille, 0.1 + 0.9 * k * (0.9 + 0.1 * Math.sin(t * 11)));
  }
  // l'impact, posé là où était le héros à cet instant (il ne le suit pas) : avec le bouclier, il encaisse et éclate ; sans, l'explosion
  if (sort && sort.q === 'boule' && sort.u >= 0 && etat.impactId !== sort.m.id) {
    const mg = sort.m, avec = boucliereLeve(S, mg.cible, mg.tI);
    etat.impactId = mg.id; etat.impactT = t; etat.impactAvec = avec; etat.impactOu = cibleMega(S, mg, true);
    if (avec) BOUC.encaisse(mg.cible);
    const vi = avec ? VID.bouclier : VID.explosion; try { vi.currentTime = 0; vi.play().catch(() => {}); } catch (e) {}
    etat.signaux.push({ q: 'boule', moi: mg.cible === S.moi, avec });
  }
  const age = t - (etat.impactT || -99);
  FX.explo.visible = FX.onde.visible = FX.bouc.visible = false;
  if (etat.impactAvec && age < 1.6) {
    // le dôme de la vidéo (69 % de sa largeur, sa base aux 63 % de sa hauteur, 43 % de haut) posé sur notre dôme (0,5 m de rayon, 0,95 m de haut)
    const c = etat.impactOu, L = 1.0 / 0.69, Hh = 0.95 / 0.43;
    FX.bouc.visible = true; FX.bouc.position.set(c.x, (0.5 - 0.37) * Hh, c.z); FX.bouc.quaternion.copy(cam.quaternion); FX.bouc.scale.set(L, Hh, 1);
    FX.bouc.material.uniforms.uF.value = 1.4 * Math.min(1, (1.6 - age) / 0.35);   // (elle s'éteint quand le bouclier éclate)
    FX.lum.visible = true; FX.lum.position.set(c.x, 0.7, c.z); FX.lum.intensity = 10 * Math.max(0, 1 - age / 1.2);
  } else if (!etat.impactAvec && age < 2.1) {
    // sans bouclier : l'explosion, accélérée (R : « elle devrait aller plus vite ») — (v7, R 22 h 28 : « très très moche, il faut la refaire ») :
    // la nouvelle (v7/explosion.py) : 2,1 s, une boule de feu d'environ 3 m qui englobe le héros
    const c = etat.impactOu, gr = 5.0;
    FX.explo.visible = true; FX.explo.position.set(c.x, 0.7, c.z); FX.explo.quaternion.copy(cam.quaternion); FX.explo.scale.setScalar(gr);
    FX.explo.material.uniforms.uF.value = 1.3 * Math.min(1, (2.1 - age) / 0.5);
    const o = Math.min(1, age / 0.45); FX.onde.visible = age < 0.45; FX.onde.position.set(c.x, 0.03, c.z); FX.onde.scale.setScalar(0.3 + 4.5 * o); FX.onde.material.opacity = 1 - o;
    FX.lum.visible = true; FX.lum.position.set(c.x, 0.7, c.z); FX.lum.intensity = 22 * Math.max(0, 1 - age / 0.7);
  }
}
function effetsZone(S, sort, dt) {
  const t = horloge.t;
  let veines = 0;
  if (sort && sort.q === 'zone') {
    const u = sort.u, z = sort.z;
    // pendant qu'il se concentre : le tourbillon d'énergie à ses pieds (vidéo), les fissures du sol qui s'allument (partout pareil : rien ne
    // dit où aller — seul un villageois le sait)
    // (la vidéo du tourbillon de fumée, essayée : elle voilait l'image ; remplacée par l'énergie aspirée et la lumière qui monte au sol)
    if (u < 0.3) { const k = lisse(-ZPREP, -1.0, u) * (u > -1.0 ? Math.max(0, 1 - (u + 1.0) / 1.3) : 1);
      fondU.uLueur.value.set(RABAN.x - OXP, RABAN.y - OYP, 2.2 * RABAN.taille, 0.1 + 0.9 * k * (0.9 + 0.1 * Math.sin(t * 9))); }
    veines = u < 0 ? lisse(-ZPREP, -1.0, u) : 0;
    // la vague filmée (la vidéo de cet endroit sûr) : elle part 3 s avant l'impact (l'énergie jaillit quand son poing frappe le sol)
    ZONE_T = ZONES_T[z.lieu] || ZONES_T[0];
    const tv = u + ZONE_T.frappe;
    if (tv >= 0 && tv < ZONE_T.duree - 0.05) {
      if (etat.vidZone !== z.id) {
        if (ZN[nivVoulu] && ZN[nivVoulu].n >= 6) nivZ = nivVoulu;   // la finesse voulue est prête : on la prend
        etat.vidZone = z.id; etat.vidLieu = z.lieu; for (const zz of ZN) if (zz) zz.v.forEach(v => { if (!v.paused) v.pause(); });
        etat.vidEl = ZN[nivZ].v[z.lieu]; etat.vidEl.__retard = 0; fondU.uVid.value = ZN[nivZ].tex[z.lieu]; fondU.uRef.value = ZN[nivZ].ref[z.lieu];
        etat.zMes = { img: 0, t0: 0, fait: false };
      }
      videoA(etat.vidEl, tv);
      // (v7) a-t-elle fait ramer ? (moins de 30 images par seconde pendant la vidéo, ou la vidéo qui traîne de plus d'une demi-seconde) :
      // les zones suivantes passent à la finesse en dessous
      const zm = etat.zMes; if (!zm.fait && tv > 0.5) { if (!zm.t0) zm.t0 = performance.now(); zm.img++; }
      if (!zm.fait && tv > ZONE_T.frappe + 1.2) { zm.fait = true; const ips = zm.img / Math.max(0.1, (performance.now() - zm.t0) / 1000);
        etat.dernZone = { ips: Math.round(ips), retard: +(etat.vidEl.__retard || 0).toFixed(2), niv: nivZ };
        if ((ips < 30 || etat.vidEl.__retard > 0.5) && nivZ < 2 && forceZ === undefined) { nivVoulu = nivZ + 1; zonesNiv(nivVoulu, false); } }
      if (Math.abs(u + (ZONE_T.frappe - ZONE_T.eruption)) < 0.04 && etat.poingId !== z.id) { etat.poingId = z.id; etat.signaux.push({ q: 'poing' }); }
    }
  }
  const v = etat.vidEl || null, tvv = v ? v.currentTime : 0, on = v && !v.paused && !v.ended && fondU.uRef.value;
  fondU.uVidOn.value = on ? Math.max(0, Math.min(1, tvv / 0.3, (ZONE_T.duree - tvv) / 0.6)) : 0;
  fondU.uVeines.value += (veines - fondU.uVeines.value) * Math.min(1, dt * 4);
  if (on) { const l = window.P3.REG.lieux[etat.vidLieu]; fondU.uSur.value.set(l.x - OXP, l.y - OYP, (l.sur || 1.4) * 0.92, 1); }
  else fondU.uSur.value.w = 0;
  // la statue, la fontaine, la lanterne (devant les héros) prennent la couleur de la vague (sauf celle de l'endroit sûr) — (v5) seulement
  // quand l'énergie couvre vraiment le sol, et en rouge profond (avant : rosées dès le début de la vidéo, avant même que l'énergie arrive)
  const couvre = on ? lisse(ZONE_T.eruption, ZONE_T.frappe, tvv) * (1 - lisse(ZONE_T.fin - 0.8, ZONE_T.fin + 0.3, tvv)) : 0;
  for (const m of OCC) {
    const k = fondU.uVidOn.value * couvre * (on && ['lanterne', 'statue', 'fontaine'][etat.vidLieu] === m.userData.occ ? 0.2 : 1);
    m.material.color.setRGB(1, 1 - 0.5 * k, 1 - 0.55 * k);
  }
}

/* ---------- l'image ---------- */
function rendre(S, dt, sec) {
  cadrer(dt, S && S.etat !== 'film' && S.etat !== 'go' && !(window.P3 && window.P3.enPrison && window.P3.enPrison(S)) ? S.h : null);   // (v9) le prisonnier voit toute la salle
  decaler(sec ? sec[0] : 0, sec ? sec[1] : 0);
  horloge.t += dt; fondU.uT.value = horloge.t; envU.uT.value = horloge.t;
  fondU.uGris.value = 0;   // (R, 7 déc. 14 h 14) plus jamais de noir et blanc
  if (S) {
    if (pret.tout) {
      piloterHeros(persos[S.moi], S, S.h, dt, true);
      for (const ro in S.amis) if (persos[ro]) piloterHeros(persos[ro], S, S.amis[ro], dt, false);
      const vg = S.villageois, bu = S.bulle, appel = !!(bu && bu.type === 'villageois');
      if (monVillageois) piloterVillageois(monVillageois, S, dt, vg.x, vg.y, appel && S.h.mort <= 0);
      // (R, 8 déc. 22 h 35 : « tu m'enlèves les personnages là qui avancent et qui arrivent […] Les personnages, ils n'arrivent pas sur le
      // jeu […] ils arrivent dans la cinématique ») les autres villageois ne viennent plus dans la salle : ils accourent dans la cinématique
      // d'Odette (ecrans.js : cineOdette). (Avant : pendant le film, tout le village accourait ici.)
      for (const n in village) { const p = village[n]; if (p !== monVillageois) p.montrer(false); }
      piloterRaban(S, dt);
      majCristal(S, dt);
      // les boucliers de runes (le mien et ceux de mes amis) : posés sur eux à chaque image
      BOUC.cameraQ.copy(cam.quaternion);
      for (const ro of ['pisteur', 'alchimiste', 'barde', 'sage']) {
        const p = persos[ro]; if (!p) continue; const h = ro === S.moi ? S.h : S.amis[ro];
        // (R, 8 déc. 19 h 52 : « on verra les yeux du Pisteur se réouvrir […] on verra qu'il est protégé par la rune d'Odette ») pendant le film, la rune bleue sur chacun
        BOUC.maj(ro, p.racine.position, 0.5, 0.95, !!h && p.visible && ((S.combat === 2 && h.bouclierFin > S.T && h.mort <= 0) || (S.etat === 'film' && S.attente < REG_FILM() - 2.4)), dt, horloge.t);
      }
    }
    nouveautes(S);
  } else {   // le menu : la salle, Raban qui flotte, personne d'autre
    fondU.uVeines.value = 0; fondU.uFrappe.value = 0; fondU.uVidOn.value = 0;
    for (const r in persos) persos[r].montrer(false); for (const n in village) village[n].montrer(false);
    if (raban) { raban.montrer(true); raban.poser(RABAN.x, RABAN.y, 0); raban.jouer('attente'); raban.ecart = 1; raban.brasDroitLibre = true; piloterRabanEnergie(dt); }
    for (const k in FX) FX[k].visible = false;
    BOUC.cacher(); fondU.uLueur.value.w = 0; etat.charge = 0; POST.U.uK.value = 0; POST.U.uCOn.value = 0;
  }
  for (const r in persos) if (persos[r].visible) { persos[r].mix.update(dt); ecouterPas(persos[r], !!S && r === S.moi); } else persos[r].pasA = null;
  for (const n in village) if (village[n].visible) { village[n].mix.update(dt); ecouterPas(village[n], false); } else village[n].pasA = null;
  if (raban) { raban.racine.scale.setScalar(1); defaire(raban); raban.mix.update(dt); ecarter(raban, raban.ecart || 0); poserPieds(raban);
    const pr = S ? etatCristal.pres : 1; if (pr < 0.999) { raban.racine.position.y += (1 - pr) * 2.4; raban.racine.scale.setScalar(Math.max(0.001, pr)); raban.racine.updateMatrixWorld(true); }
    raban.ombre.material.opacity = 0.55 * pr; }
  // (R, 7 déc. 19 h 46) la partie à viser, pour la tablette qui a l'info : tout le membre doré, des paillettes dorées autour (Elyra)
  let partOr = -1;
  if (S && raban && raban.visible && S.etat === 'combat' && S.h && !(S.h.mort > 0) && window.P3 && window.P3.partMontree) { const x = window.P3.partMontree(S); if (x && x.val >= 0) partOr = x.val; }
  const eo = majOr(partOr, dt, horloge.t); PAIL.maj(raban, eo.nom, eo.k, RABAN.taille, cam, H, dt, horloge.t);
  if (window.__apresPilote) window.__apresPilote();   // (pour les essais)
  R.setRenderTarget(null); R.clear();
  R.render(fondScene, fondCam);
  R.clearDepth();
  R.render(scene, cam);
  passerCristal();   // (v12) chez le prisonnier : tout à travers le cristal
}
// (v12, R 8 déc. 9 h 43 : « je veux pas juste tes petits cristaux sur le bord de l'écran. Je veux vraiment que tout l'écran soit à l'intérieur
// d'un cristal […] un petit filtre rouge pas trop fort ») LE PRISONNIER VOIT TOUT À TRAVERS LE CRISTAL : l'image finie est recopiée, puis redessinée
// à travers des facettes (chacune décale un peu l'image, plus au bord qu'au milieu : on lit toujours la salle), leurs arêtes qui accrochent la
// lumière, un léger filtre rouge ; le cristal gagne depuis les bords (en même temps que la vidéo des cristaux qui poussent sur les bords de l'écran,
// détourée sur fond vert, puis son image fixe), et à l'éclat tout s'envole vers les bords
const POST = (() => {
  const U = { uS: { value: null }, uC: { value: null }, uCPile: { value: 1 }, uCOn: { value: 0 }, uK: { value: 0 }, uSort: { value: 0 }, uT: { value: 0 }, uAsp: { value: 1 } };
  const mat = new THREE.ShaderMaterial({ uniforms: U, depthTest: false, depthWrite: false, toneMapped: false,
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `uniform sampler2D uS, uC; uniform float uCPile, uCOn, uK, uSort, uT, uAsp; varying vec2 vU;
      vec2 h22(vec2 p){ p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3))); return fract(sin(p) * 43758.5453); }
      void main(){
        float N = 5.5; vec2 q = vec2(vU.x * uAsp, vU.y) * N, i = floor(q), f = fract(q); float d1 = 9.0, d2 = 9.0; vec2 id = vec2(0.0), oc = vec2(0.0);
        for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)), o = h22(i + g) * 0.85 + 0.075, r = g + o - f; float d = dot(r, r);
          if (d < d1) { d2 = d1; d1 = d; id = i + g; oc = o; } else if (d < d2) d2 = d; }
        float bord = sqrt(d2) - sqrt(d1); vec2 rnd = h22(id * 1.7 + 3.1);
        vec2 cf = (id + oc) / N; cf.x /= uAsp; vec2 c = cf - 0.5;
        float ef = 1.0 - max(abs(c.x), abs(c.y)) * 2.0;              // 0 au bord de l'écran, 1 au milieu (la facette entière gagne d'un coup)
        float kf = smoothstep(ef - 0.02, ef + 0.06, uK * 1.12 - 0.04) * (1.0 - uSort);
        vec2 dep = (rnd - 0.5) * (0.004 + 0.012 * (1.0 - ef)) * kf + normalize(c + 1e-4) * uSort * uSort * 0.25 * (0.6 + rnd.x);
        vec3 col = texture2D(uS, clamp(vU + dep, 0.001, 0.999)).rgb;
        col *= 1.0 + (rnd.y - 0.5) * 0.16 * kf;
        col = mix(col, vec3(1.0, 0.78, 0.82), smoothstep(0.03, 0.0, bord) * kf * 0.38);
        col *= 1.0 - smoothstep(0.1, 0.0, bord) * 0.12 * kf;
        col += vec3(1.0, 0.85, 0.9) * pow(max(0.0, sin(dot(id, vec2(1.3, 2.1)) + uT * 0.7)), 40.0) * kf * 0.12;
        float tout = uK * (1.0 - uSort);
        col = mix(col, col * vec3(1.0, 0.62, 0.64) + vec3(0.035, 0.0, 0.008), 0.42 * tout);   // (le filtre rouge, pas trop fort)
        vec2 vc = vU - 0.5; col *= 1.0 - 0.3 * tout * smoothstep(0.25, 0.75, length(vc * vec2(1.0, 1.3)));
        if (uCOn > 0.0) {   // les cristaux sur les bords (détourés) ; à l'éclat, ils partent vers les bords
          vec2 u = 0.5 + vc / (1.0 + uSort * 0.7); vec4 t; float a;
          if (uCPile > 0.5) { t = texture2D(uC, vec2(u.x, clamp(0.5 + 0.5 * u.y, 0.502, 0.999))); a = smoothstep(0.06, 0.94, texture2D(uC, vec2(u.x, clamp(0.5 * u.y, 0.001, 0.498))).r); }
          else { t = texture2D(uC, u); a = t.a; }
          col = mix(col, t.rgb, a * uCOn * (1.0 - uSort));
        }
        gl_FragColor = vec4(col, 1.0);
      }` });
  const sc = new THREE.Scene(); const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat); m.frustumCulled = false; sc.add(m);
  return { U, sc, tex: null, w: 0, h: 0, k: 0 };
})();
const TAILLE_T = new THREE.Vector2();
function passerCristal() {   // (après le rendu) : seulement chez le prisonnier, pendant son cristal
  if (POST.U.uK.value <= 0.001 && POST.U.uCOn.value <= 0.001) return;
  R.getDrawingBufferSize(TAILLE_T); const w = TAILLE_T.x | 0, h = TAILLE_T.y | 0;
  if (!POST.tex || POST.w !== w || POST.h !== h) { if (POST.tex) POST.tex.dispose(); POST.tex = new THREE.FramebufferTexture(w, h); POST.tex.minFilter = POST.tex.magFilter = THREE.LinearFilter; POST.w = w; POST.h = h; POST.U.uS.value = POST.tex; }
  R.copyFramebufferToTexture(POST.tex);
  POST.U.uAsp.value = w / h; POST.U.uT.value = horloge.t;
  R.render(POST.sc, fondCam);
}
// (v9) le cristal (sa pousse, ses fissures), et sur le sol : le quart que le corbeau vise (chez le prisonnier) et sa frappe (partout)
function majCristal(S, dt) {
  const P3 = window.P3, cr = S.combat === 2 && P3 ? P3.cristalA(S.su, S.T) : null, T = S.T;
  fondU.uCorb.value.set(0, 0, 0, 1);
  videosPique(S, cr); videosCristal(S, cr);
  if (!cr || T >= cr.casse) { CRIS.maj(false); }
  else {
    // (v11) du cristal 3D, il ne reste que sa lumière : le halo sous lui, la lumière sur le prisonnier (le cristal, c'est l'image détourée)
    const F = CT.cristal.forme, KC = P3.REG.cristal.centre;
    const k = lisse(0, F.ferme - F.debut, T - cr.t0), fente = Math.max(0, Math.min(1, (T - cr.tenu) / (cr.casse - cr.tenu)));
    CRIS.maj(true, monde(KC.x, KC.y, 0).clone(), k, fente, horloge.t, 1 - lisse(cr.casse - 0.12, cr.casse + 0.05, T), true);
  }
  // (v12) le prisonnier : le cristal gagne tout l'écran (0,3 → 1,8 s), les cristaux des bords poussent (vidéo, puis image), tout s'envole à l'éclat
  { const moiPris = cr && cr.prisonnier === S.moi && T >= cr.t0 && T < cr.casse + 0.6, U = POST.U, E = CT.ecran;
    U.uK.value = moiPris ? lisse(cr.t0 + 0.3, cr.t0 + 1.8, T) : 0; U.uSort.value = moiPris && T >= cr.casse ? Math.min(1, (T - cr.casse) / 0.5) : 0;
    const te = moiPris ? T - cr.t0 - 0.2 + E.debut : -1;
    if (moiPris && te >= 0 && te < E.duree - 0.06) { videoA(VID.cecran, te); U.uC.value = TEXC.ecran; U.uCPile.value = 1; U.uCOn.value = 1; }
    else { if (!VID.cecran.paused) VID.cecran.pause(); if (moiPris && te >= 0) { U.uC.value = TEXC.cadre; U.uCPile.value = 0; U.uCOn.value = 1; } else U.uCOn.value = 0; } }
  if (!cr) return;
  const prison = P3.enPrison(S);
  for (const p of cr.piques) {
    if (T < p.tA - 0.01 || T >= p.tI + 1.8) continue;
    const avert = prison && T < p.tI + 0.25 ? Math.max(0.001, lisse(p.tA, p.tI, T)) * (T > p.tI ? 1 - (T - p.tI) / 0.25 : 1) : 0;   // (v12) le rond en pointillés
    const frappe = T >= p.tI - 0.08 ? (T < p.tI ? 1 : Math.max(0, 1 - (T - p.tI) / 1.7)) : 0;
    fondU.uCorb.value.set(p.x - 12, p.y - 24, avert, window.P3.largeur(p));   // (v19) là où il va se poser (en m, repère du dessin) ; la frappe, c'est la vidéo
    if (frappe > 0) {   // la lumière de la frappe éclaire les héros qui sont autour
      FX.lum.visible = true; FX.lum.position.copy(monde(p.x, p.y, 1.0)); FX.lum.intensity = 26 * frappe * frappe;
    }
    break;
  }
}
// (v21, R 8 déc. 14 h 38 : « la cage de cristal […] passe devant le corbeau. Quand le corbeau il est devant la cage, elle est censée être derrière […] un petit
// rotoscopage avec les bords en fondu ») : pour les vidéos où il se pose devant le cristal (v19/devant.py), le détourage image par image du corbeau autour du
// cristal est rangé sous l'image ; ce calque redessine la vidéo par-dessus le cristal, à travers lui (rien ailleurs)
const DB = CT.devantBoite || [776, 1120, 48, 352, 824, 304];
const DEVANT = new THREE.Mesh(tri, new THREE.ShaderMaterial({
  uniforms: { uQa: { value: null }, uF: { value: 0 }, uVidA: fondU.uVidA, uVidT: fondU.uVidT, uPlace: fondU.uPlace, uEcran: fondU.uEcran },
  vertexShader: 'varying vec2 vE; void main(){ vE = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }',
  fragmentShader: `
    uniform sampler2D uQa; uniform float uF; uniform vec4 uVidA; uniform vec2 uVidT, uEcran; uniform vec3 uPlace; varying vec2 vE;
    vec3 lin(vec3 c){ return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }
    void main(){
      vec2 css = vec2(vE.x, 1.0 - vE.y) * uEcran, p = (css - uPlace.xy) / uPlace.z;
      vec2 vq = vec2(uVidA.x * p.x + uVidA.y * p.y + uVidA.z, -uVidA.y * p.x + uVidA.x * p.y + uVidA.w);
      vec2 n = vq / uVidT, px = n * vec2(1920.0, ${DB[4]}.0);
      if (px.x < ${DB[0]}.0 || px.x > ${DB[1]}.0 || px.y < ${DB[2]}.0 || px.y > ${DB[3]}.0) discard;
      float tot = ${DB[4] + DB[5]}.0;
      vec3 c = lin(texture2D(uQa, vec2(n.x, 1.0 - px.y / tot)).rgb);
      float a = texture2D(uQa, vec2(n.x, 1.0 - (${DB[4]}.0 + px.y - ${DB[2]}.0) / tot)).r * uF;
      if (a < 0.004) discard;
      gl_FragColor = vec4(c, a);
      #include <colorspace_fragment>
    }`,
  transparent: true, depthTest: false, depthWrite: false, toneMapped: false }));
DEVANT.frustumCulled = false; DEVANT.renderOrder = 10; DEVANT.visible = false; scene.add(DEVANT);
// (v10) les vidéos du piqué, calées sur l'horloge du jeu (l'impact de la vidéo tombe pile sur celui des règles)
// (v15, R 8 déc. 11 h 53 : « qu'on voie la vidéo en entier ») : toute la vidéo, de sa première image (le corbeau arrive du ciel, 2 à 2,7 s
// avant l'impact) à sa dernière (8 s) ; sa première image est la référence : elle entre sans coupure ; à la fin, un long fondu (1 s)
// (v16, R 8 déc. 12 h 52 : un piqué toutes les 6,8 s) une vidéo (8 s) déborde sur la suivante : la fin de l'une (calme, le corbeau est parti) s'efface
// en fondu (0,8 s) juste avant que la suivante commence ; jamais deux piqués à l'écran en même temps
// (v19, R 8 déc. 13 h 05 : « tu peux les mettre telles quelles. Tu les cales pile poil. Tu n'as pas besoin de faire d'effet dessus ») : UNE vidéo par
// piqué (p.v), toute la salle (plus de masque autour d'un rond : l'onde de choc va où elle va) ; on n'en montre que ce qui change, comme les gros sorts
// (v20, R 8 déc. 14 h 04 : « on voit à l'avance où les corbeaux vont atterrir, parce qu'on voit le corbeau arriver […] le mec qui est dans le cristal […] il
// sert à rien […] tu accélères la vidéo, juste le morceau où le corbeau apparaît et il se pose […] x2 ou x3 […] il faut pas qu'on ait le temps de réagir. Et il
// faut quand même que la vidéo soit jolie ») : de sa première image au choc, la vidéo passe en ~1 s (×2 à ×3,5 selon la vidéo) ; puis à sa vitesse
const FONDU_Q = 1.0, PASSE_Q = 0.8, ARRIVEE_Q = 1.0;
const viteQ = t => Math.max(2, Math.min(3.5, t.frappe / ARRIVEE_Q));
const debutPique = p => { const t = CT.piques[p.v]; return p.tI - t.frappe / viteQ(t); };
function tempsQ(t, g) { const k = viteQ(t), a = t.frappe / k; return g < a ? [g * k, k] : [t.frappe + g - a, 1]; }   // le temps de jeu depuis le début → [le temps de la vidéo, sa vitesse]
function videosPique(S, cr) {
  const T = S.T; let o = null;
  if (cr) for (let i = 0; i < cr.piques.length; i++) {
    const p = cr.piques[i], suivant = cr.piques[i + 1], finP = suivant ? debutPique(suivant) : Infinity;
    if (T >= finP) continue;
    const t = CT.piques[p.v], g = T - debutPique(p), [tv, vite] = g >= 0 ? tempsQ(t, g) : [-1, 1];
    if (tv >= 0 && tv < t.duree - 0.04) { o = { n: p.v, tv, vite, t, passe: (finP - T) / PASSE_Q }; break; }
  }
  for (const n in QV) if ((!o || o.n !== n) && !QV[n].v.paused) QV[n].v.pause();
  fondU.uQv.value.set(0, 0, -1, -1);
  // (v20) les découpes de la statue, de la fontaine, de la lanterne (posées devant les héros) se cachent pendant la vidéo : elles passaient devant le corbeau
  const montre = !!(o && QV[o.n] && QV[o.n].ref), empile = montre && !!(CT.devant && CT.devant[o.n]);
  if (montre) { const qv = QV[o.n]; videoA(qv.v, o.tv, o.vite); fondU.uQa.value = qv.tex; fondU.uQaR.value = qv.ref;
    fondU.uQv.value.x = Math.max(0, Math.min(1, o.tv / 0.12, (o.t.duree - 0.04 - o.tv) / FONDU_Q, o.passe)); }
  fondU.uQh.value = empile ? DB[4] / (DB[4] + DB[5]) : 1;
  DEVANT.visible = empile && fondU.uQv.value.x > 0; if (DEVANT.visible) { DEVANT.material.uniforms.uQa.value = QV[o.n].tex; DEVANT.material.uniforms.uF.value = fondU.uQv.value.x; }
  const cacheOcc = fondU.uQv.value.x > 0.5;
  for (const m of OCC) if (m.userData.occ !== undefined) m.visible = !cacheOcc;
}
// (v11) le cristal détouré : il jaillit (cristal-forme, sur l'horloge du jeu), il tient (cristal-tenu.png), il se fend 2 s puis vole en éclats
// (cristal-casse : l'éclat tombe pile au moment où le cristal casse dans les règles) ; plaque de derrière pleine, plaque de devant en vitre
// autour du héros ; à la fin, il bat (de plus en plus vite) : c'est l'horloge, avec ses fissures dans la vidéo
function videosCristal(S, cr) {
  FX.cDos.visible = FX.cFace.visible = false;
  const T = S.T, I = CT.cristal.image, F = CT.cristal.forme, C = CT.cristal.casse;
  const tf = cr ? T - cr.t0 + F.debut : -1, tc = cr ? T - cr.casse + C.eclat : -1;
  const enForme = cr && tf >= F.debut && tf < F.duree - 0.06 && tc < 0, enCasse = cr && tc >= 0 && tc < C.duree - 0.05;
  if (!enForme && !VID.cforme.paused) VID.cforme.pause();
  if (!enCasse && !VID.ccasse.paused) VID.ccasse.pause();
  if (!cr || T - cr.t0 < 0 || tc >= C.duree - 0.05) return;
  const KC = window.P3.REG.cristal.centre, P = monde(KC.x, KC.y, I.y), dir = P.clone().sub(cam.position), dist = dir.length(); dir.normalize();
  const poser = (fx, d) => { fx.visible = true; fx.position.copy(P).addScaledVector(dir, d); fx.quaternion.copy(cam.quaternion); fx.scale.setScalar(I.taille * (dist + d) / dist); };
  const fente = Math.max(0, Math.min(1, (T - cr.tenu) / (cr.casse - cr.tenu)));
  const pouls = fente > 0.75 ? Math.pow(Math.sin(horloge.t * (5 + 12 * (fente - 0.75) / 0.25)) * 0.5 + 0.5, 2) * (fente - 0.75) / 0.25 : 0;
  let tex = TEXC.tenu, pile = false;
  if (enForme) { videoA(VID.cforme, tf); tex = TEXC.forme; pile = true; }
  if (enCasse) { videoA(VID.ccasse, tc); tex = TEXC.casse; pile = true; }
  const eclate = enCasse && tc >= C.eclat - 0.04;   // (les éclats volent devant tout le monde : plus de vitre, la plaque de devant pleine)
  for (const [fx, d, vitre] of [[FX.cDos, 0.45, false], [FX.cFace, -0.45, true]]) {
    if (eclate && !vitre) continue;
    poser(fx, d); const u = fx.material.uniforms;
    u.uV.value = tex; u.uPile.value = pile ? 1 : 0; u.uVitre.value = vitre && !eclate ? 1 : 0; u.uPouls.value = enCasse ? 0 : pouls; u.uBord.value = enCasse ? 0.08 : 0;
    u.uF.value = enCasse ? Math.min(1, (C.duree - 0.05 - tc) / 0.4) : 1;
  }
}
function cristalEcran() { const KC = window.P3.REG.cristal.centre; return ecran(KC.x, KC.y, 0.85); }
function quartEcran(q, z) { const c = CENTRES_Q[q]; return ecran(c[0], c[1], z || 0); }
function nouveautes(S) {
  for (const e of S.evts) {
    if (e.t <= etat.vuEvt) continue; etat.vuEvt = e.t;
    if (e.type === 'touche' && !e.cristal) { etat.rabanGeste = 'touche'; etat.rabanGesteFin = horloge.t + 0.9; }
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

function signaux() { const l = etat.signaux; etat.signaux = []; return l; }
// (v7) pour le menu pause et l'adaptation de la qualité : une grosse zone est-elle en train de jouer ? quelle finesse, et que dit l'essai ?
function zoneJoue() { const v = etat.vidEl; return !!(v && !v.paused && !v.ended); }
function infoZones() { return { niv: nivZ, voulu: nivVoulu, essai: ESSAI, derniere: etat.dernZone || null, px: [2880, 1920, 1280][nivZ] }; }
window.Monde = { cristalEcran, quartEcran, CENTRES_Q, presenceRaban: () => etatCristal.pres, signaux, placer, rendre, peint, ecran, ppm, versSol, centrePartie, partieSous, rabanMain, persoPoint, demarrer, changerRole, pret, VID, progres, chargement, PL: () => PL, PARTS, VILLAGEOIS_DE, ECH, zoneJoue, infoZones,
  _: { posesDe, PAS, CRIS, BOUC, AURA, PAIL, VID, QV, ZN, CAM, persos, village, get raban() { return raban; }, cam, R, fondU, OCC, FX, etat, RABAN, scene } };
