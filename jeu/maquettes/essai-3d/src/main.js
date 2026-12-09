/* L'essai « en vraie 3D » (Brumeval, phase 2, 27 novembre) : juger l'image, pas le jeu.
   - La salle de l'armure rendue une fois par Blender, en très grand (deux fois plus fin que le jeu), avec sa profondeur.
   - Le Barde en vrai volume (modèle 3D fait par Higgsfield / Meshy, avec un squelette et des mouvements tout faits),
     éclairé en direct par les mêmes lumières que la salle (brasiers, lanternes, la lueur de l'armure, la fente du plafond).
   - Il passe derrière ce qui est devant lui (les lanternes) grâce à la profondeur de l'image.
   - Un sort : la note de feu (une vraie lumière qui l'éclaire au passage) ; la note glacée. */
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { clone as cloneSquelette } from 'three/examples/jsm/utils/SkeletonUtils.js';
import './partition.js';   // (8 déc. : la partition commune des quatre phases 2 — window.PARTITION ; elle sert aussi à la page du Pisteur)   // (les réparateurs : plusieurs fois le même modèle articulé)
import NJ from '../site/nuit/nuit.json';
import { son, sonBoucle, sonArret, sonInit, sonPrepare, sonRegler, sonMesure, NOMS_SONS, NOMS_VRAIS, SONS, sonNappe, sonNappeNiveau, sonNappeFin, sonVoix, sonReaction, sonArmureTombe, sonsPrets, sonVol, sonVolFin, sonVolNiveau } from './sons.js';   // (les sons du combat contre l'armure : 6 décembre)
import SJ from '../site/pisteur/salle.json';   // (la salle du Pisteur peinte par Romain, de nuit : la caméra, les cases, les lumières, les portes ; outils/salle-pisteur/generer.py)   // (les 20 cristaux peints par Romain : leur pied, leur taille, leurs découpes ; outils/salle-nuit/cristaux_peints.py…)   // (la place de nuit : la caméra de la peinture, les cases du sol, les repères ; outils/salle-nuit/generer.py)

const COMBAT = !!window.COMBAT;   // (2 décembre : le combat du Pisteur en 3D, jeu/maquettes/combat-pisteur-3d ; ce sont les règles du jeu qui mènent le héros, voir window.COMBAT.piloter)
const PIST = COMBAT || window.QUI === 'pisteur';   // (le héros choisi sur le premier écran : le Barde ou le Pisteur)
const NUIT = !PIST;   // le Barde joue sur la place de nuit peinte par Romain (27 novembre)
const PEINT = true;   // les deux héros jouent sur une peinture de Romain : le Barde sur la place de nuit, le Pisteur dans sa salle de la phase 1 (28 novembre)
const PJ = NUIT ? NJ : SJ;
/* le plan vert de Romain (pisteur/sol.png, à la taille de la peinture) : rouge = il marche ; vert = il saute par-dessus ;
   bleu = la hauteur de ce qu'il saute (en vingtièmes de pas). On lit le pixel sous ses pieds : AU PIXEL PRÈS. */
let SOLM = null;
function solPix(x, y, z) {
  const D = SJ.dmax - y; if (!SOLM || D <= 0.5) return -1;
  const u = Math.floor(((x - SJ.xoff) * SJ.f / D + SJ.cx) * SOLM.w / SJ.image[0]), v = Math.floor((SJ.cy + (SJ.camH - (z || 0)) * SJ.f / D) * SOLM.h / SJ.image[1]);
  return u >= 0 && v >= 0 && u < SOLM.w && v < SOLM.h ? (v * SOLM.w + u) * 3 : -1;
}
const solMarche = (x, y) => { const k = solPix(x, y, solZ(x, y)); return k >= 0 && SOLM.d[k] > 127; };
const solSaute = (x, y) => { const k = solPix(x, y, solZ(x, y)); return k >= 0 && SOLM.d[k + 1] > 127; };
const solHaut = (x, y) => { const k = solPix(x, y, 0); return k >= 0 && SOLM.d[k + 1] > 127 ? SOLM.d[k + 2] / 20 : 0; };   // (la caméra de la peinture, ses cases)
const T = 40, K = NUIT ? 0.4 : PIST ? 0.57 : 0.62, OX = 70, OY = 250, SW = 860, SH = 556;   // (K : l'écrasement du sol vu par la caméra ; sert au pouce)
const THETA = Math.asin(0.62), ZS = PEINT ? 1 : 1 / Math.cos(THETA);
const L = { L: 18, P: 10.5, coin: 3.4 };
const ARM = NUIT ? { x: 10.62, y: -9.45, z: 2.0, r: 1.6, zc: 4.3, dy: 0 } : { x: 9, y: 1.25, r: 1.6, zc: 2.3, dy: 0.6 };   // (la nuit : l'armure de Grosbec en haut des marches, sur le palier juste devant le seuil de la porte du temple, le dos à la porte : le Pisteur arrive derrière elle ; Romain, 28 nov., 5 h ; un peu avancée à 5 h 30 : sur le seuil même, ses pieds étaient dans la lumière de la porte et elle flottait ; à 5 h 47, 33 cm à gauche : ses pieds sont centrés sur la porte, colonne 2169 de la peinture)
const LANT = { or: [1.2, 5.6], rouge: [16.8, 5.6] };
const BRAS = [[5.15, 0.75, 2.6], [12.85, 0.75, 2.6], [0.42, 3.85, 2.3], [17.58, 3.85, 2.3]];
const FANTOME = document.createElement('div'), $ = id => document.getElementById(id) || (COMBAT ? FANTOME : null);   // (le combat n'a pas les boutons de l'essai)
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;

/* ---------- l'écran ---------- */
const can = $(COMBAT ? 'jeu3d' : 'jeu');   // (le combat dessine par-dessus, sur son canevas « jeu »)
const rendu = new THREE.WebGLRenderer({ canvas: can, antialias: true, powerPreference: 'high-performance', stencil: true });   // (stencil : le héros marque ses pixels, pour que l'explosion du coup de poing passe DEVANT lui — 7 déc.)
rendu.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
rendu.outputColorSpace = THREE.SRGBColorSpace;
rendu.toneMapping = THREE.ACESFilmicToneMapping; rendu.toneMappingExposure = 1.0;
rendu.shadowMap.enabled = true; rendu.shadowMap.type = THREE.PCFSoftShadowMap;
rendu.autoClear = true; rendu.setClearColor(0x030406, 1);
let Ws = 860, Hs = 410, camX = 0, camY = 0;
function taille() {
  const vw = innerWidth, vh = innerHeight;
  Hs = Math.max(410, 800 * vh / vw) / (window.__zoom || 1); Ws = Hs * vw / vh;
  rendu.setSize(vw, vh, false);
}
addEventListener('resize', taille); taille();

/* ---------- la caméra : exactement celle de Blender (decor3d/base.py) ; la nuit : celle de la peinture de Romain ---------- */
const scene = new THREE.Scene();
const cam = PEINT ? new THREE.PerspectiveCamera(40, 1, 0.5, 400) : new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 400);
const PHI = PEINT ? PJ.phi : THETA;
const d = new THREE.Vector3(0, Math.cos(PHI), -Math.sin(PHI)), up = new THREE.Vector3(0, Math.sin(PHI), Math.cos(PHI));
const vise = new THREE.Vector3((SW / 2 - OX) / T, -(SH / 2 - OY) / (T * K), 0);
if (PEINT) { cam.position.set(PJ.xoff, -PJ.dmax, PJ.camH); cam.up.copy(up); cam.lookAt(cam.position.clone().add(d)); }
else { cam.position.copy(vise).addScaledVector(d, -120); cam.up.copy(up); cam.lookAt(vise); }
function cadrer() {
  cam.left = (camX - SW / 2) / T; cam.right = (camX + Ws - SW / 2) / T;
  cam.top = (SH / 2 - camY) / T; cam.bottom = (SH / 2 - camY - Hs) / T;
  cam.updateProjectionMatrix();
}
/* la nuit : on montre un morceau de la peinture (fen : x0, y0, x1, y1 en pixels de l'image), la caméra 3D voit exactement ce morceau */
const IMW = PEINT ? PJ.image[0] : 1, IMH = PEINT ? PJ.image[1] : 1;
const fen = { x0: 0, y0: 0, x1: IMW, y1: IMH, bouge: 0 };
function cadrerNuit() {
  const n = cam.near, f = PJ.f;
  cam.projectionMatrix.makePerspective((fen.x0 - PJ.cx) / f * n, (fen.x1 - PJ.cx) / f * n, (PJ.cy - fen.y0) / f * n, (PJ.cy - fen.y1) / f * n, n, cam.far);
  cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
}
/* un point de la peinture (pixels) -> le sol du jeu, à la hauteur z (le calcul de outils/salle-nuit/camera.py) */
function solImg(u, v, z) {
  const s = Math.sin(PHI), c = Math.cos(PHI), Zr = (z || 0) - PJ.camH, k = PJ.cy - v;
  const D = Zr * (PJ.f * c + k * s) / (k * c - PJ.f * s), zc = D * c - Zr * s;
  return { x: (u - PJ.cx) * zc / PJ.f + PJ.xoff, y: PJ.dmax - D };
}
function imgDe(x, y, z) {   // un point du jeu -> la peinture (pixels)
  const s = Math.sin(PHI), c = Math.cos(PHI), X = x - PJ.xoff, D = PJ.dmax - y, Zr = (z || 0) - PJ.camH, zc = D * c - Zr * s, yu = D * s + Zr * c;
  return { u: PJ.cx + PJ.f * X / zc, v: PJ.cy - PJ.f * yu / zc };
}
/* le monde du jeu : x à droite, y vers nous, z en haut ; étiré en hauteur comme la salle de Blender */
const monde = new THREE.Group(); monde.scale.set(1, 1, ZS); scene.add(monde);
const G = (x, y, z) => new THREE.Vector3(x, -y, z || 0);
const px = x => OX + x * T, py = (y, z) => OY + y * T * K - (z || 0) * T;

/* ---------- le fond : l'image et sa profondeur (une seule fois, en très grand) ---------- */
const chargeur = new THREE.TextureLoader();
const tex = (f, nom, srgb) => chargeur.load(f, t => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 4; t.needsUpdate = true; pret(nom); });
let fondMat, fondNuit = null, crevTex = null, crevA = null;
if (!PEINT) {
  const fond = chargeur.load('fond.jpg', t => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true; pret('fond'); });
  const prof = chargeur.load('prof.png', t => { t.colorSpace = THREE.NoColorSpace; t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; pret('prof'); });
  fondMat = new THREE.ShaderMaterial({
    uniforms: { fond: { value: fond }, prof: { value: prof }, fen: { value: new THREE.Vector4(0, 0, 1, 1) } },
    vertexShader: 'varying vec2 vU; void main(){ vU = position.xy*0.5+0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `uniform sampler2D fond; uniform sampler2D prof; uniform vec4 fen; varying vec2 vU;
      void main(){
        vec2 uv = vec2(mix(fen.x, fen.z, vU.x), 1.0 - mix(fen.w, fen.y, vU.y));
        vec4 c = texture2D(fond, uv);
        vec4 p = texture2D(prof, uv);
        float z = 90.0 + (p.r * 255.0 * 256.0 + p.g * 255.0) / 65535.0 * 60.0 + 0.12;
        gl_FragDepth = (z - 1.0) / 399.0;
        gl_FragColor = c;
        #include <colorspace_fragment>
      }`,
    depthTest: true, depthFunc: THREE.AlwaysDepth, depthWrite: true, toneMapped: false   // (sans test, WebGL n'écrit pas la profondeur)
  });
} else if (PIST) {
  /* la salle du Pisteur : la peinture de Romain, de nuit (les cristaux l'éclairent). Elle écrit aussi la profondeur des objets
     (prof.png : piliers, pans de mur, murets, tonneaux, caisses…) : le Pisteur passe vraiment derrière eux.
     Les deux portes : elles s'allument en rouge (2 s, les renforts arrivent), puis s'ouvrent sur le noir du couloir. */
  fondNuit = tex('pisteur/fond.jpg', 'fond', true);
  const prof = chargeur.load('pisteur/prof.png', t => { t.colorSpace = THREE.NoColorSpace; t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; pret('prof'); });
  const portes = tex('pisteur/portes.png', 'portes', false);
  const anim = tex('pisteur/anim.png', 'anim', false);
  { const im = new Image(); im.onload = () => { const c = document.createElement('canvas'); c.width = im.width; c.height = im.height;
      const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, im.width, im.height).data;
      const a = new Uint8Array(im.width * im.height * 3); for (let i = 0, j = 0; i < d.length; i += 4, j += 3) { a[j] = d[i]; a[j + 1] = d[i + 1]; a[j + 2] = d[i + 2]; }
      SOLM = { w: im.width, h: im.height, d: a }; if (COMBAT) window.SOL3 = { marche: solMarche, saute: solSaute, haut: solHaut }; pret('sol'); };   // (le combat : le Pisteur marche au pixel près sur le plan vert)
    im.src = 'pisteur/sol.png'; }
  const P0 = SJ.portes[0], P1 = SJ.portes[1];
  const CRv = [], CRc = [], FLv = [];
  for (let i = 0; i < 6; i++) { const C = SJ.cristaux[i]; CRv.push(new THREE.Vector4(C.u, C.v, C.r, i * 1.7)); CRc.push(new THREE.Color(C.coul)); }
  for (let i = 0; i < 4; i++) { const L = SJ.flammes[i]; FLv.push(new THREE.Vector4(L.u, L.v, L.r, i * 2.3)); }

  fondMat = new THREE.ShaderMaterial({
    uniforms: { fond: { value: fondNuit }, prof: { value: prof }, portes: { value: portes }, fen: { value: new THREE.Vector4(0, 0, IMW, IMH) }, img: { value: new THREE.Vector2(IMW, IMH) },
      prect: { value: new THREE.Vector4(SJ.portesRect[0], SJ.portesRect[1], SJ.portesRect[2] - SJ.portesRect[0], SJ.portesRect[3] - SJ.portesRect[1]) },
      pc: { value: new THREE.Vector4(P0.u, P0.v, P1.u, P1.v) }, etat: { value: new THREE.Vector4(0, 0, 0, 0) }, temps: { value: 0 },
      dp: { value: new THREE.Vector4(SJ.prof.d0, SJ.prof.d1, cam.near, cam.far) }, sc: { value: new THREE.Vector4(SJ.camH, SJ.f, SJ.cy, 0.0) },
      anim: { value: anim }, cr: { value: CRv }, crc: { value: CRc }, fl: { value: FLv } },
    vertexShader: 'varying vec2 vU; void main(){ vU = position.xy*0.5+0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `uniform sampler2D fond; uniform sampler2D prof; uniform sampler2D portes; uniform vec4 fen; uniform vec2 img; uniform vec4 prect; uniform vec4 pc; uniform vec4 etat; uniform float temps; uniform vec4 dp; uniform vec4 sc; uniform sampler2D anim; uniform vec4 cr[6]; uniform vec3 crc[6]; uniform vec4 fl[4]; varying vec2 vU;
      void main(){
        vec2 p = vec2(mix(fen.x, fen.z, vU.x), mix(fen.w, fen.y, vU.y));   // (en pixels de la peinture, y vers le bas)
        vec2 uv = clamp(p / img, vec2(0.0005), vec2(0.9995));
        vec3 c = texture2D(fond, vec2(uv.x, 1.0 - uv.y)).rgb;
        vec4 an = texture2D(anim, vec2(uv.x, 1.0 - uv.y));
        // les cristaux des colonnes et des fontaines : une lueur de leur couleur qui respire doucement
        for (int i = 0; i < 6; i++) {
          vec2 d = (p - cr[i].xy) / cr[i].z; float g = exp(-dot(d, d) * 1.2);
          c += crc[i] * g * (0.07 + 0.07 * sin(temps * 1.5 + cr[i].w));
        }
        // les braseros : une lueur orange, douce, qui respire lentement comme celle des cristaux
        // (5 décembre, Romain : celle qui vacillait vite, « des lueurs bizarres… pas très joli » ; « plus simple »)
        for (int i = 0; i < 4; i++) {
          vec2 d = (p - fl[i].xy) / (fl[i].z * vec2(2.6, 3.0)); float g = exp(-dot(d, d));
          c += vec3(1.0, 0.5, 0.16) * g * (0.08 + 0.025 * sin(temps * 1.3 + fl[i].w));
        }
        // l'eau des fontaines, calme : de petits reflets qui glissent, une lueur bleutée qui respire
        if (an.g > 0.01) {
          float o = sin(p.x * 0.09 + temps * 1.1 + sin(p.y * 0.23 - temps * 0.7) * 2.2) * sin(p.y * 0.19 - temps * 0.9 + p.x * 0.04);
          c += an.g * (vec3(0.6, 0.92, 1.0) * smoothstep(0.72, 1.0, o) * 0.12 + vec3(0.12, 0.42, 0.62) * (0.05 + 0.04 * sin(temps * 0.8)));
        }
        for (int i = 0; i < 2; i++) {
          vec2 cp = i == 0 ? pc.xy : pc.zw; float ouv = i == 0 ? etat.x : etat.y, al = i == 0 ? etat.z : etat.w;
          if (al > 0.0) {   // l'alerte : la porte et son cristal s'allument en rouge
            vec2 d = (p - (cp - vec2(0.0, 163.0))) / vec2(180.0, 248.0); float g = exp(-dot(d, d) * 1.6);
            vec2 dc = (p - (cp - vec2(0.0, 353.0))) / 29.0; float k = exp(-dot(dc, dc));
            float bat = 0.75 + 0.25 * sin(temps * 9.0);
            c += vec3(0.95, 0.10, 0.05) * al * bat * (0.45 * g * (1.0 - 0.8 * ouv) + 1.4 * k);
          }
          vec2 q = (p - prect.xy) / prect.zw;
          if (ouv > 0.0 && q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0 && abs(p.x - cp.x) < 137.0) {   // ouverte : le noir du couloir, une lueur rouge au fond
            float m = texture2D(portes, vec2(q.x, 1.0 - q.y)).r;
            vec2 fr = (p - vec2(cp.x, cp.y - 128.0)) / vec2(47.0, 77.0); float fondR = exp(-dot(fr, fr));   // (tout au fond du couloir)
            float sol = smoothstep(cp.y - 51.0, cp.y, p.y);                                                     // (le seuil, un peu éclairé)
            vec3 couloir = vec3(0.006, 0.005, 0.014) + vec3(0.30, 0.025, 0.012) * fondR * (0.35 + 0.65 * al) + c * 0.18 * sol;
            c = mix(c, couloir, m * ouv);
          }
        }
        float hors = smoothstep(img.y - 80.0, img.y + 4.0, p.y) + smoothstep(-6.0, -150.0, p.x) + smoothstep(img.x + 6.0, img.x + 150.0, p.x) + smoothstep(6.0, -150.0, p.y);   // (au bord de la peinture : la nuit)
        c *= 1.0 - clamp(hors, 0.0, 1.0);
        vec4 pr = texture2D(prof, vec2(uv.x, 1.0 - uv.y));
        float v = floor(pr.r * 255.0 + 0.5) * 256.0 + floor(pr.g * 255.0 + 0.5);
        // la profondeur : celle de l'objet peint (un peu reculée : son ombre peut s'y poser), celle du sol vu (calculée), sinon le loin (les murs)
        float D = -1.0;
        if (v > 0.5) D = dp.x + (v - 1.0) / 65534.0 * (dp.y - dp.x) + sc.w;
        else if (pr.b > 0.5 && p.y > sc.z + 1.0) D = sc.x * sc.y / (p.y - sc.z) + 0.25;
        gl_FragDepth = D < 0.0 ? 1.0 : dp.w * (D - dp.z) / (D * (dp.w - dp.z));
        gl_FragColor = vec4(c, 1.0);
        #include <colorspace_fragment>
      }`,
    depthTest: true, depthFunc: THREE.AlwaysDepth, depthWrite: true, toneMapped: false   // (sans test, WebGL n'écrit pas la profondeur)
  });
} else {
  /* la nuit : la peinture de Romain (les lanternes allumées, le Barde peint effacé), et ses crevasses qui s'ouvrent une fois pour toutes */
  fondNuit = tex('nuit/fond.jpg', 'fond', true); crevTex = tex('nuit/crev.jpg', 'crev', true); crevA = tex('nuit/crev-a.png', 'crevA', false);
  const feuTex = tex('nuit/feu.jpg', 'feu', true);
  var coupTex = tex('nuit/coup-d.jpg', 'coupImgD', false), coupTexG = tex('nuit/coup-g.jpg', 'coupImgG', false), coupTexC = tex('nuit/coup-c.jpg', 'coupImgC', false);   // (brutes, comme les vidéos : on les compare à leur première image)
  // (la première image de chaque vidéo, recalée et corrigée comme elle : le jeu ne montre de la vidéo que ce qui en diffère ; ailleurs, la peinture)
  var jourTex = tex('nuit/jour.jpg', 'jour', true);   // (la place de jour peinte par Romain, calée au pixel sur la nuit : là où tombe la lumière de son gant, ses vraies couleurs éclairées)
  var refD = tex('nuit/coup-d-ref.jpg', 'refD', false), refG = tex('nuit/coup-g-ref.jpg', 'refG', false), refCe = tex('nuit/coup-c-ref.jpg', 'refCe', false), refV = tex('nuit/vague-ref.jpg', 'refV', false);   // (l'image de l'explosion de la vidéo du coup : si sa vidéo ne défile pas)   // (la dernière image de sa vidéo, la place en lave : si la vidéo ne défile pas)
  const arrTex = tex('nuit/arrivee.png', 'arrivee', false); arrTex.minFilter = arrTex.magFilter = THREE.LinearFilter; arrTex.generateMipmaps = false;   // (quand le feu de la vidéo arrive à chaque endroit)
  var glaceTex = tex('nuit/glace.jpg', 'glace', true);   // (le deuxième tiers : la place glacée — Higgsfield, calée au pixel sur la peinture ; outils/salle-nuit/glace/glace.py)
  fondMat = new THREE.ShaderMaterial({
    uniforms: { fond: { value: fondNuit }, crev: { value: crevTex }, crevA: { value: crevA }, fen: { value: new THREE.Vector4(0, 0, IMW, IMH) },
      img: { value: new THREE.Vector2(IMW, IMH) }, rc: { value: new THREE.Vector4(...NJ.crev) }, ouvre: { value: 0 }, lueur: { value: 0 },
      feu: { value: feuTex }, arr: { value: arrTex }, vid: { value: feuTex }, camA: { value: new THREE.Vector4(NJ.f, NJ.cx, NJ.cy, NJ.phi) }, camB: { value: new THREE.Vector3(NJ.camH, NJ.xoff, NJ.dmax) },
      vague: { value: 0 }, tw: { value: 0 }, secours: { value: 0 }, src: { value: new THREE.Vector2(ARM.x, ARM.y) }, temps: { value: 0 }, cri: { value: [0, 1, 2, 3, 4, 5].map(() => new THREE.Vector4()) }, cra: { value: [0, 1, 2, 3, 4, 5].map(() => new THREE.Vector4()) }, crb: { value: [0, 1, 2, 3, 4, 5].map(() => new THREE.Vector4(1, 0, 0, 0)) }, cratere: { value: null }, cratT: { value: new THREE.Color(0xa8a3b4) }, cratN: { value: 0 },
      glace: { value: glaceTex }, zn: { value: new THREE.Vector4(0, 0, 0, 1) }, zp: { value: new THREE.Vector4(0, 0, 0, 0) },
      dgA: { value: [0, 0, 0, 0, 0] }, dgP: { value: new THREE.Vector4(0, 0, 0.55, 0) }, dgO: { value: new THREE.Vector2(ARM.x, 0.25) }, ry: { value: new THREE.Vector4(0, 0, 0, 0) }, ryU: { value: 1 }, an: { value: new THREE.Vector4(9.65, 4.1, 0, 0) }, anF: { value: 0 },
      vidC: { value: feuTex }, coup: { value: 0 }, coupSec: { value: 0 }, coupImg: { value: coupTex }, refC: { value: refD }, refV: { value: refV }, coupO: { value: new THREE.Vector2(2190, 640) }, coupR: { value: 0 }, jour: { value: jourTex }, jourO: { value: new THREE.Vector2(2190, 500) }, jourR: { value: 600 }, jourA: { value: 0 }, jourT: { value: new THREE.Color(1, 0.85, 0.6) } },
    vertexShader: 'varying vec2 vU; void main(){ vU = position.xy*0.5+0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `uniform sampler2D fond; uniform sampler2D crev; uniform sampler2D crevA; uniform vec4 fen; uniform vec2 img; uniform vec4 rc; uniform float ouvre; uniform float lueur; varying vec2 vU;
      uniform sampler2D feu; uniform sampler2D arr; uniform sampler2D vid; uniform vec4 camA; uniform vec3 camB; uniform float vague; uniform float tw; uniform float secours; uniform vec2 src; uniform float temps; uniform vec4 cri[6]; uniform vec4 cra[6]; uniform vec4 crb[6]; uniform sampler2D cratere; uniform vec3 cratT; uniform float cratN;
      uniform sampler2D glace; uniform vec4 zn; uniform vec4 zp;
      uniform float dgA[5]; uniform vec4 dgP; uniform vec2 dgO; uniform vec4 ry; uniform float ryU; uniform vec4 an; uniform float anF;
      uniform sampler2D vidC; uniform float coup; uniform float coupSec; uniform sampler2D coupImg; uniform sampler2D refC; uniform sampler2D refV; uniform vec2 coupO; uniform float coupR; uniform sampler2D jour; uniform vec2 jourO; uniform float jourR; uniform float jourA; uniform vec3 jourT;
      float change(vec3 a, vec3 b) { vec3 d = abs(a - b); return smoothstep(0.035, 0.11, max(d.r, max(d.g, d.b))); }   // (là où la vidéo diffère de sa première image)
      float bruit(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(bruit(i), bruit(i + vec2(1.0, 0.0)), f.x), mix(bruit(i + vec2(0.0, 1.0)), bruit(i + vec2(1.0, 1.0)), f.x), f.y); }
      vec3 lin(vec3 c){ return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }
      // (le bord du givre et de la pierre brûlante : de grandes ondes, les MÊMES que dans le jeu — bordZone, plus bas —, pour que « dans la zone » soit
      //  vrai là où on la voit ; le bruit fin, lui, ne sert qu'à l'œil)
      float bordZ(vec2 g){ return 0.55 * sin(g.x * 0.83 + 1.3) * sin(g.y * 0.71 + 0.6) + 0.35 * sin(g.x * 1.9 - g.y * 1.37 + 2.1) + 0.2 * sin(g.x * 3.1 + g.y * 2.6 - 0.8); }
      void main(){
        vec2 p = vec2(mix(fen.x, fen.z, vU.x), mix(fen.w, fen.y, vU.y));   // (en pixels de la peinture, y vers le bas)
        vec2 uv = clamp(p / img, vec2(0.0005), vec2(0.9995));
        vec3 c = texture2D(fond, vec2(uv.x, 1.0 - uv.y)).rgb;
        vec2 q = (p - rc.xy) / rc.zw; float trou = 0.0;
        if (ouvre > 0.0 && q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0) {
          float a = texture2D(crevA, vec2(q.x, 1.0 - q.y)).r;
          float front = ouvre * 1.35 - 0.12 * bruit(floor(p / 24.0));   // (elles partent du haut des marches et filent vers nous)
          a *= smoothstep(q.y, q.y + 0.12, front);
          vec3 k = texture2D(crev, vec2(q.x, 1.0 - q.y)).rgb;
          k += k * lueur * smoothstep(0.35, 0.9, max(k.b, k.r) - k.g) * 1.2;   // (le violet et le bleu-vert du fond qui pulsent)
          c = mix(c, k, a); trou = a;
        }
        // le point du sol du jeu sous ce point de l'écran (pour les cratères et l'abri)
        float s_ = sin(camA.w), co_ = cos(camA.w), Zr_ = -camB.x, kk_ = camA.z - p.y, den_ = kk_ * co_ - camA.x * s_, D_ = Zr_ * (camA.x * co_ + kk_ * s_) / den_;
        bool solOk = den_ < 0.0 && D_ > 0.0; vec2 g = vec2(0.0);
        if (solOk) { float zc_ = D_ * co_ - Zr_ * s_; g = vec2((p.x - camA.y) * zc_ / camA.x + camB.y, camB.z - D_); }
        // LE DEUXIÈME TIERS : la main glacée (le givre) et la main brûlante (la pierre bouillante). La zone part des pieds du héros et grandit
        // jusqu'à remplir la place. Dedans : la place glacée (Higgsfield, calée au pixel) ou sa place en feu. Son bord est vivant (Romain,
        // 5 déc. : « des bordures un peu animées, un truc joli ») : le givre avance en doigts de cristal, avec un liseré qui scintille et une
        // brume froide devant lui ; la pierre rougit devant le bord, qui est une petite flamme.
        if (zp.x > 0.001 && solOk) {
          float pl = smoothstep(-1.5, -1.0, g.x) * (1.0 - smoothstep(21.4, 21.9, g.x)) * smoothstep(0.0, 0.5, g.y) * (1.0 - smoothstep(19.4, 19.9, g.y));   // (le sol de la place, pas les murets)
          float dist = length(g - zn.xy), ampl = min(1.0, zn.z * 0.45), froid = step(zn.w, 1.5);
          float d = dist - zn.z - bordZ(g) * 0.9 * ampl;   // (< 0 : dans la zone)
          if (pl > 0.001 && d < 1.8) {   // (loin devant le bord : rien à calculer — des images plus légères)
            if (d > -1.4) {   // (près du bord : les doigts de cristal du givre, la flamme qui ondule)
              float fin = vn(g * 4.7 - 3.3) - 0.5;
              if (froid > 0.5) { float veine = 1.0 - abs(2.0 * vn(g * 1.5 + 7.3) - 1.0); d -= (veine * veine * veine * 0.55 + fin * 0.18) * ampl; }
              else d -= ((vn(g * 2.6 + vec2(temps * 0.35, -temps * 0.25)) - 0.5) * 0.45 + fin * 0.2) * ampl;
            }
            // (elle fond ou s'éteint par plaques, du bord vers le milieu)
            float reste = 1.0, ff = -1.0, tenu = 1.0;
            if (zp.y > 0.001) { reste = 0.55 * vn(g * 2.2 + 11.0) + 0.45 * clamp(1.0 - dist / max(zn.z, 0.01), 0.0, 1.0); ff = zp.y * 1.16 - 0.08; tenu = smoothstep(ff - 0.07, ff + 0.07, reste); }
            float k = (1.0 - smoothstep(-0.05, 0.03, d)) * tenu * zp.x * pl;
            float lisere = exp(-abs(d + 0.02) * 9.0) * tenu * zp.x * pl, devant = (1.0 - smoothstep(0.0, 1.0, d)) * step(0.0, d) * tenu * zp.x * pl;
            float fonte = exp(-abs(reste - ff) * 26.0) * step(0.02, zp.y) * (1.0 - smoothstep(-0.05, 0.03, d)) * zp.x * pl;   // (le bord de ce qui fond)
            if (froid > 0.5) {
              vec3 gl = texture2D(glace, vec2(uv.x, 1.0 - uv.y)).rgb; float frais = exp(min(d, 0.0) * 1.3);   // (tout près du bord : du givre frais, plus blanc)
              gl = mix(gl, gl * 0.6 + vec3(0.30, 0.40, 0.48), frais * 0.5);
              c = mix(c, gl, k);
              if (k > 0.01) { float scint = smoothstep(0.86, 0.98, vn(g * 17.0 + vec2(temps * 0.9, -temps * 0.6))) * smoothstep(0.5, 0.9, vn(g * 31.0 - temps * 1.3)); c += vec3(0.75, 0.93, 1.0) * scint * k * (0.2 + 0.8 * frais) * 0.7; }   // (des paillettes)
              if (lisere > 0.01) c += vec3(0.5, 0.82, 1.0) * lisere * (0.36 + 0.34 * vn(g * 9.0 + temps * 1.7));
              c = mix(c, c * vec3(0.7, 0.9, 1.15) + vec3(0.004, 0.012, 0.022), devant * 0.75);   // (le froid qui arrive)
              c += vec3(0.6, 0.85, 1.0) * (zp.z * k * 0.5 + fonte * 0.16);
            } else {
              vec3 lv = texture2D(feu, vec2(uv.x, 1.0 - uv.y)).rgb; float chaud = exp(min(d, 0.0) * 1.1);
              lv *= 1.0 + 0.14 * sin(temps * 7.0 + p.x * 0.013 + p.y * 0.021) * smoothstep(0.05, 0.4, max(lv.r, lv.g));
              lv = mix(lv, max(lv, c * vec3(2.6, 0.9, 0.35) + vec3(0.07, 0.012, 0.0)), 0.6);   // (de la pierre qui rougeoie, pas un lac de lave : les dalles restent là)
              c = mix(c, lv * (0.9 + 0.35 * chaud), k);
              float fl = 0.72 + 0.28 * sin(temps * 13.0 + p.x * 0.031) * sin(temps * 7.3 - p.y * 0.027);
              c += vec3(1.0, 0.45, 0.1) * lisere * fl * 0.85;   // (la flamme du bord)
              c += (c * vec3(1.8, 0.4, 0.06) + vec3(0.035, 0.006, 0.0)) * devant * 0.8;   // (la pierre rougit devant le bord)
              c += vec3(1.0, 0.55, 0.22) * (zp.z * k * 0.6 + fonte * 0.18);
            }
          }
        }
        // LE TROISIÈME TIERS (§ 18.14, point 7) : il n'y a plus d'armure, plus que de l'énergie — rouge (Raban) et dorée (Elyra), mêlées — qui
        // court dans le sol : les cinq doigts, la trace du rayon d'une lanterne, les anneaux de la danse. (Dessiné ici, pas généré : 6 déc.)
        if (solOk && (dgP.x + dgP.y + ry.z + an.w + anF) > 0.001) {
          float pl3 = smoothstep(-1.5, -1.0, g.x) * (1.0 - smoothstep(21.4, 21.9, g.x)) * smoothstep(0.0, 0.5, g.y) * (1.0 - smoothstep(19.4, 19.9, g.y)) * (1.0 - trou);   // (pas au-dessus du vide des crevasses)
          if (pl3 > 0.001) {
            float vv = vn(g * 2.6 + vec2(temps * 0.5, -temps * 1.1)), fin3 = vn(g * 7.0 - temps * 0.8);
            vec3 en = mix(vec3(1.0, 0.2, 0.05), vec3(1.0, 0.78, 0.28), vv);
            if (dgP.x + dgP.y > 0.001) {   // les doigts : cinq lignes en éventail, depuis le pied des marches ; elles s'allument, puis éclatent
              vec2 r = g - dgO; float m = 0.0, coeur = 0.0;
              // (6 déc., 14 h 07, « un peu plus joli ») : les lignes PARTENT de sa main — un front de lumière file du pied des marches jusqu'au fond en une demi-seconde — ;
              //  des perles de lumière les parcourent pendant qu'elles chauffent ; à l'éclat, une onde blanche les remonte d'un coup
              float front = dgP.x * 88.0, perles = 0.0, onde = 0.0, tete = 0.0;
              for (int i = 0; i < 5; i++) { vec2 dir = vec2(cos(dgA[i]), sin(dgA[i])); float lon = dot(r, dir); if (lon > 0.0) { float e = abs(r.x * dir.y - r.y * dir.x), nez = smoothstep(0.0, 0.8, lon) * (1.0 - smoothstep(front - 1.6, front, lon));
                float bord = dgP.z * (0.85 + 0.3 * (vn(vec2(lon * 1.9 + float(i) * 9.1, temps * 1.7)) - 0.5));
                float mi = (1.0 - smoothstep(bord * 0.5, bord, e)) * nez, ci = exp(-e * e / 0.02) * nez;
                m = max(m, mi); coeur = max(coeur, ci);
                perles = max(perles, ci * pow(0.5 + 0.5 * sin(lon * 1.5 - temps * 10.0 + float(i) * 1.7), 8.0));
                tete = max(tete, mi * exp(-pow((lon - front + 1.2) * 0.9, 2.0)) * step(front, 24.0));
                onde = max(onde, mi * exp(-pow((lon - (1.0 - dgP.y) * 30.0) * 0.45, 2.0))); } }
              float monte = smoothstep(0.0, 1.0, dgP.x);
              c = mix(c, c * 0.5, m * monte * 0.6 * pl3);   // (le sol s'assombrit sous l'énergie : elle ressort mieux)
              c += (en * m * monte * (0.2 + 0.55 * vv * fin3 + 0.55 * monte * monte) + vec3(1.0, 0.9, 0.6) * coeur * dgP.x * 0.7 + vec3(1.0, 0.92, 0.7) * m * dgP.y * 2.2
                + vec3(1.0, 0.95, 0.75) * (perles * 1.5 * step(dgP.y, 0.001) + tete * 1.8 + onde * dgP.y * 2.4)) * pl3;
            }
            if (ry.z > 0.001) {   // le rayon d'une lanterne : sa trace au sol, de la lanterne vers Grosbec — c'est là qu'on se met pour le couper
              vec2 ab = src - ry.xy; float u = clamp(dot(g - ry.xy, ab) / dot(ab, ab), 0.0, 1.0), e = length(g - (ry.xy + ab * u));
              vec3 col = mix(vec3(1.0, 0.76, 0.28), vec3(1.0, 0.16, 0.08), ry.w);
              // (6 déc. : une large bande éclairée, de la largeur exacte où l'on coupe le laser — 0,8 pas de chaque côté —, avec des chevrons qui filent vers Grosbec :
              //  on voit toute la ligne où l'on peut se mettre, pas seulement la lanterne)
              float lonR = u * length(ab), bande = 1.0 - smoothstep(0.6, 0.85, e), chev = pow(0.5 + 0.5 * sin(lonR * 2.1 - temps * 7.5 + e * 2.6), 4.0);
              c = mix(c, c * 0.7, bande * ry.z * step(u, ryU) * pl3 * 0.5);
              c += col * (exp(-e * e / 0.03) * 0.8 + bande * (0.1 + 0.34 * chev) + exp(-e * e / 0.9) * 0.1) * ry.z * step(u, ryU) * pl3;   // (coupé : la trace s'arrête au héros)
            }
            if (an.w + anF > 0.001) {   // la danse des anneaux : la place en arcs autour de lui ; tous brûlent d'énergie, sauf un
              float q = (length(g - src) - an.x) / an.y, k = clamp(floor(q), 0.0, 4.0), f = q - k; if (k > 3.5) f = min(f, 0.5); if (q < 0.0) f = 0.5;
              float danger = step(0.5, abs(k - an.z)), dedans = smoothstep(0.0, 0.07, f) * (1.0 - smoothstep(0.93, 1.0, f));
              float v1 = 1.0 - abs(2.0 * vn(g * 1.25 + vec2(3.7, temps * 0.22)) - 1.0), v2 = 1.0 - abs(2.0 * vn(g * 3.3 - vec2(temps * 0.18, 1.9)) - 1.0);
              float veines = v1 * v1 * v1 * v1 * v1 * 1.5 + v2 * v2 * v2 * v2 * v2 * v2 * 0.8;   // (des veines fines : l'énergie court entre les dalles, le sol reste visible)
              c = mix(c, c * vec3(0.8, 0.62, 0.58), danger * dedans * an.w * 0.55 * pl3);
              c += en * danger * dedans * (an.w * (0.035 + veines * (0.35 + 0.9 * an.w)) + anF * (0.9 + 1.6 * veines)) * pl3;
              c += vec3(1.0, 0.86, 0.5) * (1.0 - danger) * (exp(-f * f / 0.004) + exp(-(1.0 - f) * (1.0 - f) / 0.004)) * 0.55 * max(an.w, anF) * pl3;   // (l'anneau sûr : un liseré doré, calme)
            }
          }
        }
        // les cratères des cristaux, dans le sol même (Romain : posés en image, ils ne prenaient pas la lueur rouge de la vague) : la peinture
        // avec le cratère ; et de combien il l'assombrit (rCr), pour assombrir de même le sol rougi par le feu
        float rCr = 1.0;
        if (solOk && cratN > 0.5) {
          vec3 c0 = c;
          for (int i = 0; i < 6; i++) { vec4 C = cra[i]; if (C.w > 0.001) { vec2 d = g - C.xy; if (abs(d.x) < C.z && abs(d.y) < C.z) {
            vec2 r = vec2(d.x * crb[i].x + d.y * crb[i].y, -d.x * crb[i].y + d.y * crb[i].x) / (2.0 * C.z) + 0.5;
            vec4 t = texture2D(cratere, vec2(r.x, 1.0 - r.y)); c = mix(c, t.rgb * cratT, t.a * C.w); } } }
          rCr = clamp(dot(c, vec3(0.2126, 0.7152, 0.0722)) / max(dot(c0, vec3(0.2126, 0.7152, 0.0722)), 0.0025), 0.12, 1.0);
        }
        if (vague > 0.0) {   // la vague de feu : la vidéo de Romain (recalée au pixel sur sa peinture, lignes 250 à 1870) ; derrière chaque cristal, l'abri
          vec3 f = c; float m = vague;
          if (secours < 0.5) {
            if (p.y > 250.0 && p.y < 1870.0) {
              vec2 uvV = vec2(uv.x, 1.0 - (p.y - 250.0) / 1620.0); vec3 brute = texture2D(vid, uvV).rgb;
              f = lin(brute); m *= change(brute, texture2D(refV, uvV).rgb);   // (seulement ce que la vague change : ailleurs, la peinture)
              if (tw > 5.0) f *= 1.0 + 0.12 * sin(temps * 7.0 + p.x * 0.013 + p.y * 0.021) * smoothstep(0.05, 0.4, max(f.r, f.g));   // (la dernière image : la lave vit encore)
            } else m = 0.0;
          } else {   // (la vidéo ne défile pas : la place en feu peinte par Romain, là où le feu de la vidéo serait déjà arrivé)
            float a = texture2D(arr, vec2(uv.x, 1.0 - uv.y)).r * 255.0;
            float brule = a < 254.0 ? smoothstep(a / 24.0, a / 24.0 + 0.4, tw) : 0.0;
            vec3 lv = texture2D(feu, vec2(uv.x, 1.0 - uv.y)).rgb;
            lv *= 1.0 + 0.12 * sin(temps * 7.0 + p.x * 0.013 + p.y * 0.021) * smoothstep(0.05, 0.4, max(lv.r, lv.g));
            f = lv; m *= brule;
          }
          // l'abri (Romain, 28 nov., après-midi) : une goutte couchée derrière chaque cristal, vu de Grosbec — large contre le cristal, elle
          // s'affine en s'éloignant ; son bord est une flamme vivante (il bouge, il luit) ; il n'apparaît que là où le feu est déjà passé
          float abri = 0.0, bord = 0.0;
          if (solOk && m > 0.002) {
            float vit = 0.5 * vn(g * 2.3 + vec2(temps * 0.9, -temps * 1.7)) + 0.35 * vn(g * 5.1 - vec2(temps * 2.2, temps * 0.6)) + 0.15 * vn(g * 11.0 + temps * 3.1);
            for (int i = 0; i < 6; i++) { vec4 C = cri[i]; if (C.w > 0.001) {
              vec2 u = normalize(C.xy - src), v = g - C.xy;
              float al = dot(v, u) - 0.45, pe = abs(v.x * u.y - v.y * u.x), Rh = C.z, Lt = 4.4;   // (la tête de la goutte un peu derrière le cristal : le feu touche son dos)
              float d = al < 0.0 ? length(vec2(al, pe)) - Rh : max(pe - Rh * pow(max(0.0, 1.0 - al / Lt), 0.85), al - Lt);
              d += (vit - 0.5) * 0.34;
              abri = max(abri, (1.0 - smoothstep(-0.05, 0.05, d)) * C.w);
              bord = max(bord, exp(-abs(d + 0.03) * 10.0) * C.w);
            } }
          }
          // le cratère : avant le bord des flammes, il assombrit le sol rougi comme il assombrissait la nuit ; quand le bord des flammes passe
          // (la rotoscopie de la vague : arr, en images de sa vidéo), il est mangé en suivant ce bord
          float fv = 1.0; if (cratN > 0.5) fv = smoothstep(-1.5, 0.5, texture2D(arr, vec2(uv.x, 1.0 - uv.y)).r * 255.0 - tw * 24.0);
          c = mix(c, f * mix(1.0, rCr, fv), m * (1.0 - abri));
          c += c * vec3(0.7, 0.28, 0.08) * m * abri * 0.7;   // (le sol de l'abri, éclairé par le feu tout autour)
          float fl = 0.72 + 0.28 * sin(temps * 13.0 + p.x * 0.031) * sin(temps * 7.3 - p.y * 0.027);
          c += vec3(1.0, 0.42, 0.1) * bord * m * fl * 1.1;   // (la flamme du bord)
        }
        if (coup > 0.0) {   // le coup de poing de Grosbec : la vidéo de Romain (la zone dorée, puis la lumière qui jaillit du sol), recalée, la place entière
          // (calée au pixel ; seulement là où elle change, et à partir de son poing : l'effet gagne la place en 0,7 s)
          vec2 uvC = vec2(uv.x, 1.0 - uv.y); vec3 brute = coupSec > 0.5 ? texture2D(coupImg, uvC).rgb : texture2D(vidC, uvC).rgb;
          float gagne = 1.0 - smoothstep(coupR - 320.0, coupR, length(p - coupO));
          c = mix(c, lin(brute), coup * change(brute, texture2D(refC, uvC).rgb) * gagne);
        }
        if (jourA > 0.001) {   // la lumière de son gant : la place de jour de Romain apparaît là où elle tombe, teintée de la couleur de la zone
          float dj = length(p - jourO) / jourR, fj = jourA * (1.0 - smoothstep(0.0, 1.0, dj)) * (1.0 - smoothstep(0.0, 1.0, dj));
          vec3 cj = texture2D(jour, vec2(uv.x, 1.0 - uv.y)).rgb * mix(vec3(1.0), jourT, 0.55);
          c = mix(c, max(c, cj), fj);
        }
        float hors = smoothstep(img.y - 110.0, img.y + 4.0, p.y) + smoothstep(-6.0, -150.0, p.x) + smoothstep(img.x + 6.0, img.x + 150.0, p.x);   // (au bord de la peinture : la nuit)
        c *= 1.0 - clamp(hors, 0.0, 1.0);
        gl_FragColor = vec4(c, 1.0);
        #include <colorspace_fragment>
      }`,
    depthTest: false, depthWrite: false, toneMapped: false
  });
}
const fondQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), fondMat); fondQuad.frustumCulled = false; fondQuad.renderOrder = -10;
scene.add(fondQuad);
/* l'explosion du coup de poing DEVANT le héros (Romain, 7 déc., 13 h 56 : « quand il y a l'explosion centrale, j'ai remarqué que le personnage,
   il est par-dessus l'explosion. Est-ce que tu peux faire en sorte que le personnage il soit derrière l'explosion ? ») : la vidéo de l'explosion
   fait partie de la place, peinte avant lui ; on la redessine par-dessus, seulement sur ses pixels à lui (il les marque dans le stencil),
   presque opaque là où elle jaillit le plus fort. Le quad n'est allumé que pendant le coup. */
const coupDevant = NUIT && fondMat.uniforms.coup ? (() => {
  const U = fondMat.uniforms, M = new THREE.ShaderMaterial({
    uniforms: { fen: U.fen, img: U.img, vidC: U.vidC, coup: U.coup, coupSec: U.coupSec, coupImg: U.coupImg, refC: U.refC, coupO: U.coupO, coupR: U.coupR, coupX: { value: 0 } },
    vertexShader: 'varying vec2 vU; void main(){ vU = position.xy*0.5+0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `uniform vec4 fen; uniform vec2 img; uniform sampler2D vidC; uniform float coup; uniform float coupSec; uniform sampler2D coupImg; uniform sampler2D refC; uniform vec2 coupO; uniform float coupR; uniform float coupX; varying vec2 vU;
      float change(vec3 a, vec3 b) { vec3 d = abs(a - b); return smoothstep(0.035, 0.11, max(d.r, max(d.g, d.b))); }
      vec3 lin(vec3 c){ return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }
      float gainEn(vec2 q){ vec3 b = coupSec > 0.5 ? texture2D(coupImg, q).rgb : texture2D(vidC, q).rgb; return dot(lin(b) - lin(texture2D(refC, q).rgb), vec3(0.2126, 0.7152, 0.0722)); }
      void main(){
        vec2 p = vec2(mix(fen.x, fen.z, vU.x), mix(fen.w, fen.y, vU.y)); vec2 uv = clamp(p / img, vec2(0.0005), vec2(0.9995)); vec2 uvC = vec2(uv.x, 1.0 - uv.y);
        vec3 brute = coupSec > 0.5 ? texture2D(coupImg, uvC).rgb : texture2D(vidC, uvC).rgb, l = lin(brute);
        float gagne = 1.0 - smoothstep(coupR - 320.0, coupR, length(p - coupO));
        vec3 lr = lin(texture2D(refC, uvC).rgb); float gain = dot(l - lr, vec3(0.2126, 0.7152, 0.0722));
        /* (7 déc., 22 h 25, Romain : « les fissures au sol, il faut que le personnage marche dessus et qu'on ne les voie pas par-dessus le
           personnage. Par contre, les explosions, on peut les voir par-dessus le personnage. Donc il faut faire un découpage. »)
           Le découpage : (1) avant l'explosion (coupX = 0), il n'y a que des fissures : rien ne passe devant lui ; (2) pendant l'explosion,
           ne passe devant lui que ce qui est LARGE : la colonne de lumière. Une fissure est un trait fin : autour d'elle, à 34 pixels de la
           vidéo, le sol n'est pas éclairé ; on garde le plus petit du point et de la moyenne de six points autour. (Ce calcul ne se fait que
           sur les pixels du héros : le pochoir.) */
        vec2 rr = vec2(34.0 / 2192.0, 34.0 / 936.0); float m = 0.0;
        for (int k = 0; k < 6; k++) { float an = float(k) * 1.0472 + 0.3; m += gainEn(uvC + rr * vec2(cos(an), sin(an))); }
        float large = min(gain, m / 6.0);
        float a = coup * gagne * 0.72 * coupX * smoothstep(0.06, 0.35, large);   // (seulement ce qui ÉCLAIRE : le feu, la lumière. 7 déc., 18 h 52, Romain : « quand il fait ses coups au sol, le personnage devient transparent » — avant, tout ce qui changeait passait devant lui, y compris les fissures et le sol de la vidéo : on voyait la place à travers lui)
        gl_FragColor = vec4(l, a);
        #include <colorspace_fragment>
      }`,
    transparent: true, depthTest: false, depthWrite: false, toneMapped: false,
    stencilWrite: true, stencilRef: 1, stencilFunc: THREE.EqualStencilFunc, stencilFail: THREE.KeepStencilOp, stencilZFail: THREE.KeepStencilOp, stencilZPass: THREE.KeepStencilOp });
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), M); q.frustumCulled = false; q.renderOrder = 5; q.visible = false; scene.add(q); return q;
})() : null;
function marquerHeros(m) {   // (ses pixels à lui : le stencil vaut 1 là où il est dessiné)
  m.traverse(o => { if (o.isMesh) for (const mt of [].concat(o.material)) { mt.stencilWrite = true; mt.stencilRef = 1; mt.stencilFunc = THREE.AlwaysStencilFunc; mt.stencilZPass = THREE.ReplaceStencilOp; } });
}
/* salle du Pisteur : les flammes des braseros, redessinées PAR-DESSUS le Pisteur en transparence (quand il passe derrière
   un feu, on voit sa tête à travers les flammes ; la pierre, elle, le cache).
   (5 décembre, Romain : « plus simple, qui prenne moins de ressources ») quatre petits carrés autour des quatre flammes, au lieu d'un
   deuxième passage sur tout l'écran (environ cent fois moins de points à calculer) ; les flammes ne vacillent plus : celles de la peinture. */
if (PIST && PEINT) {
  const pos = [], idx = [];
  fondMat.uniforms.fl.value.forEach((L, i) => { const r = L.z * 1.6; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) pos.push(L.x + a * r, L.y + b * r, 0); idx.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3); });
  const flGeo = new THREE.BufferGeometry(); flGeo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); flGeo.setIndex(idx);
  const flMat = new THREE.ShaderMaterial({
    uniforms: { fond: fondMat.uniforms.fond, anim: fondMat.uniforms.anim, fen: fondMat.uniforms.fen, img: fondMat.uniforms.img },
    vertexShader: 'uniform vec4 fen; varying vec2 vP; void main(){ vP = position.xy; gl_Position = vec4((position.x - fen.x) / (fen.z - fen.x) * 2.0 - 1.0, 1.0 - (position.y - fen.y) / (fen.w - fen.y) * 2.0, 0.0, 1.0); }',
    fragmentShader: `uniform sampler2D fond; uniform sampler2D anim; uniform vec2 img; varying vec2 vP;
      void main(){
        vec2 uv = clamp(vP / img, vec2(0.0005), vec2(0.9995));
        float a = texture2D(anim, vec2(uv.x, 1.0 - uv.y)).r; if (a < 0.02) discard;
        gl_FragColor = vec4(texture2D(fond, vec2(uv.x, 1.0 - uv.y)).rgb * 0.99 + vec3(0.03, 0.01, 0.0), a * 0.78);
        #include <colorspace_fragment>
      }`,
    transparent: true, depthTest: false, depthWrite: false, toneMapped: false, side: THREE.DoubleSide
  });
  const flQuad = new THREE.Mesh(flGeo, flMat); flQuad.frustumCulled = false; flQuad.renderOrder = 1000; scene.add(flQuad);
}

/* ---------- les lumières : les mêmes que dans Blender (decor3d/salle.py, REG) ; la nuit : celles de la peinture ---------- */
const lumieres = [];
function lampe(coul, x, y, z, I, dist) { const l = new THREE.PointLight(coul, I, dist, 1.6); l.position.copy(G(x, y, z)); monde.add(l); lumieres.push(l); return l; }
let brasiers = [], lueurArmure = null;
const solOmbre = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.ShadowMaterial({ opacity: 0.5 }));   // l'ombre du héros sur le sol : un sol invisible qui ne montre que les ombres
solOmbre.receiveShadow = true; monde.add(solOmbre);
const nuit = { lanternes: [], cristaux: [], fissures: [], porte: null };
const salle = { lum: [], ombres: [], portes: [], recepteurs: [], proj: [] };   // (la salle du Pisteur : ses lumières, celles qui font des ombres, les portes)
/* ---------- la salle du Pisteur : une lumière LÉGÈRE (5 décembre au soir, Romain, sur son iPhone 16 Pro : « l'écran devient tout flou,
   et malgré l'écran flou on est à moins de 20 images par seconde ; il faut que ça reste net et toujours à plus de 30 images ») ----------
   Avant : 24 lumières ponctuelles et 6 projecteurs de three.js. Chaque point de chaque personnage calculait les 30 ; et chacun des 6
   projecteurs redessinait, à chaque image, TOUS les personnages pour son ombre (golems compris, même loin de lui) : sept fois la salle.
   Maintenant, les lampes de la salle sont de simples nombres (LAMPES) : three.js ne les connaît pas. À chaque image, pour chaque
   personnage, on garde les 4 lampes qui l'éclairent le plus LÀ OÙ IL EST : elles sont calculées dans sa matière exactement comme les
   lumières de three.js (même formule, mêmes reflets) ; toutes les autres sont fondues en une lumière douce qui dépend de la direction
   (la somme de leurs couleurs : 0,25 + 0,5 × le cosinus). Et il reste 2 projecteurs, ÉTEINTS, qui ne servent qu'à l'ombre du Pisteur
   (salle.proj) : ils se posent sur les deux lampes à ombre les plus proches de lui et ne sont recalculés que là où l'ombre se voit.
   Pour un personnage : U = salle.eclairage() ; salle.eclairer(matière, U) une fois ; salle.majEclairage(U, x, y, z) à chaque image. */
const LAMPES = [], NLAMPE = 4;
function lampeS(coul, I, dist, decay, pos, cone) {   // (une lampe : les mêmes champs qu'une lumière de three.js — color, intensity, distance, position — pour le reste du code)
  const l = { color: new THREE.Color(coul), intensity: I, distance: dist, decay, position: pos ? pos.clone() : new THREE.Vector3(), cone: cone || null, pw: new THREE.Vector3(), pv: new THREE.Vector3(), axe: new THREE.Vector3(), c0: 1, c1: 1 };
  LAMPES.push(l); return l;
}
const _lampV = new THREE.Vector3(), _lampC = [];
function majLampes() {   // (une fois par image : où sont les lampes — dans le monde, puis vues de la caméra ; le cône des lampes à ombre suit le Pisteur)
  monde.updateMatrixWorld(); cam.updateMatrixWorld(); const V = cam.matrixWorldInverse;
  for (const l of LAMPES) {
    l.pw.copy(l.position).applyMatrix4(monde.matrixWorld); l.pv.copy(l.pw).applyMatrix4(V);
    if (l.cone) { l.axe.copy(l.cone.cible).applyMatrix4(monde.matrixWorld).sub(l.pw).normalize(); l.c0 = Math.cos(l.cone.angle); l.c1 = Math.cos(l.cone.angle * (1 - l.cone.pen)); }
  }
}
salle.eclairage = () => ({ uLp: { value: [0, 0, 0, 0].map(() => new THREE.Vector3()) }, uLc: { value: [0, 0, 0, 0].map(() => new THREE.Vector3()) }, uLd: { value: [0, 0, 0, 0].map(() => new THREE.Vector2(1, 1)) }, uS0: { value: new THREE.Vector3() }, uS1: { value: new THREE.Matrix3() } });
salle.majEclairage = (U, x, y, z) => {   // (x, y, z : un point du jeu, vers la poitrine du personnage)
  _lampV.set(x, -y, z || 0).applyMatrix4(monde.matrixWorld); const px = _lampV.x, py = _lampV.y, pz = _lampV.z;
  let n = 0;
  for (const l of LAMPES) {
    if (!(l.intensity > 0)) continue;
    let dx = l.pw.x - px, dy = l.pw.y - py, dz = l.pw.z - pz; const d = Math.hypot(dx, dy, dz) || 1e-4; dx /= d; dy /= d; dz /= d;
    if (l.distance > 0 && d >= l.distance) continue;
    let w = l.intensity;
    if (l.cone) { const ca = -(dx * l.axe.x + dy * l.axe.y + dz * l.axe.z); if (ca <= l.c0) continue; const u = Math.min(1, (ca - l.c0) / Math.max(1e-5, l.c1 - l.c0)); w *= u * u * (3 - 2 * u); }
    let att = 1 / Math.max(Math.pow(d, l.decay), 0.01); if (l.distance > 0) { const q = d / l.distance, s = Math.max(0, 1 - q * q * q * q); att *= s * s; }
    const e = _lampC[n] || (_lampC[n] = {}); n++;
    e.l = l; e.w = w; e.att = att; e.dx = dx; e.dy = dy; e.dz = dz; e.m = Math.max(l.color.r, l.color.g, l.color.b) * w * att;
  }
  /* les 4 plus fortes : exactes */
  for (let i = 0; i < NLAMPE; i++) {
    let k = -1, m = 0; for (let j = i; j < n; j++) if (_lampC[j].m > m) { m = _lampC[j].m; k = j; }
    if (k < 0) { U.uLc.value[i].set(0, 0, 0); continue; }
    const e = _lampC[k]; _lampC[k] = _lampC[i]; _lampC[i] = e;
    U.uLp.value[i].copy(e.l.pv); U.uLc.value[i].set(e.l.color.r * e.w, e.l.color.g * e.w, e.l.color.b * e.w); U.uLd.value[i].set(e.l.distance, e.l.decay);
  }
  /* les autres : fondues (leur somme, selon la direction) */
  let r0 = 0, g0 = 0, b0 = 0, rx = 0, ry = 0, rz = 0, gx = 0, gy = 0, gz = 0, bx = 0, by = 0, bz = 0;
  for (let j = NLAMPE; j < n; j++) {
    const e = _lampC[j], k = e.w * e.att, r = e.l.color.r * k, g = e.l.color.g * k, b = e.l.color.b * k;
    r0 += r; g0 += g; b0 += b; rx += r * e.dx; ry += r * e.dy; rz += r * e.dz; gx += g * e.dx; gy += g * e.dy; gz += g * e.dz; bx += b * e.dx; by += b * e.dy; bz += b * e.dz;
  }
  U.uS0.value.set(0.25 * r0, 0.25 * g0, 0.25 * b0); U.uS1.value.set(0.5 * rx, 0.5 * ry, 0.5 * rz, 0.5 * gx, 0.5 * gy, 0.5 * gz, 0.5 * bx, 0.5 * by, 0.5 * bz);
};
salle.eclairer = (m, U) => {   // (une matière « standard » : on y ajoute les lampes de la salle ; à faire APRÈS les autres retouches de la matière)
  if (!m || !m.isMeshStandardMaterial || m.userData.lampes) return m;
  const avant = m.onBeforeCompile, cle = m.customProgramCacheKey();
  m.userData.lampes = U;
  m.onBeforeCompile = (sh, r) => {
    if (avant) avant.call(m, sh, r); Object.assign(sh.uniforms, U);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uLp[ 4 ]; uniform vec3 uLc[ 4 ]; uniform vec2 uLd[ 4 ]; uniform vec3 uS0; uniform mat3 uS1;')
      .replace('#include <lights_fragment_begin>', `#include <lights_fragment_begin>
  {
    IncidentLight lampeL;
    for ( int i = 0; i < 4; i ++ ) {
      vec3 lampeV = uLp[ i ] - geometryPosition; float lampeD = length( lampeV );
      lampeL.direction = lampeV / max( lampeD, 0.0001 );
      lampeL.color = uLc[ i ] * getDistanceAttenuation( lampeD, uLd[ i ].x, uLd[ i ].y );
      lampeL.visible = ( lampeL.color != vec3( 0.0 ) );
      RE_Direct( lampeL, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
    }
    irradiance += max( vec3( 0.0 ), uS0 + uS1 * inverseTransformDirection( geometryNormal, viewMatrix ) );
  }`);
  };
  m.customProgramCacheKey = () => cle + '|lampes';
  m.needsUpdate = true; return m;
};
if (!PEINT) {
  scene.add(new THREE.HemisphereLight(0x9aaee0, 0x5a3e2c, 1.1));
  { const pm = new THREE.PMREMGenerator(rendu); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.35; }
  brasiers = BRAS.map(b => lampe(0xff8a3a, b[0], b[1] + 0.3, b[2] + 0.5, 40, 10));
  lampe(0xffc060, LANT.or[0] + 0.5, LANT.or[1] + 0.35, 2.0, 30, 8);
  lampe(0xff3a24, LANT.rouge[0] - 0.5, LANT.rouge[1] + 0.35, 2.0, 30, 8);
  lueurArmure = lampe(0xffa860, ARM.x, ARM.y + 1.2, 2.8, 45, 11);
  const fente = new THREE.SpotLight(0x8fb0ff, 60, 30, 0.42, 0.6, 1.2);
  fente.position.copy(G(7.0, 3.0, 16)); fente.target.position.copy(G(8.4, 6.6, 0)); monde.add(fente, fente.target);
  fente.castShadow = true; fente.shadow.mapSize.set(1024, 1024); fente.shadow.camera.near = 5; fente.shadow.camera.far = 30; fente.shadow.bias = -0.0005;
  const face = new THREE.DirectionalLight(0xd8dcff, 1.3); face.position.copy(G(9, 26, 9)); face.target.position.copy(G(9, 4, 1)); monde.add(face, face.target);
  solOmbre.geometry = new THREE.PlaneGeometry(30, 20); solOmbre.position.copy(G(9, 5, 0.002));
} else if (PIST) {
  /* la salle du Pisteur, de nuit : presque pas de lumière générale (un bleu-violet sombre) ; la lumière vient des cristaux.
     Chaque cristal des piliers : une lumière qui tombe d'en haut, de sa couleur (elle fait l'ombre du Pisteur sur le dalles quand il
     est près), et une plus douce à mi-hauteur. Les fontaines de cristal, les torches (orange, avec ombre), les appliques, les cristaux des murs. */
  scene.add(new THREE.HemisphereLight(0x5a66c0, 0x1c1430, 0.7));
  { const pm = new THREE.PMREMGenerator(rendu); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.14; }
  const face = new THREE.DirectionalLight(0x8c90ff, 0.35); face.position.copy(G(12.7, 40, 30)); face.target.position.copy(G(12.7, 8, 0)); monde.add(face, face.target);   // (un peu de lumière froide de face : on voit sa forme)
  for (const L of SJ.lumieres) {   // (des lampes « légères » : voir LAMPES, plus haut)
    let l, pt = null; const cone = () => ({ angle: 0.6, pen: 0.6, cible: G(L.x, L.y, 0.6) });
    if (L.type === 'cristal') {
      l = lampeS(L.coul, 110, 17, 1.4, G(L.x, L.y + 0.1, L.z), cone());
      pt = lampeS(L.coul, 26, 8, 1.6, G(L.x, L.y + 0.7, 2.6));
    } else if (L.ombre) {   // les grandes torches du mur du bas : une lumière orange, qui fait aussi une ombre
      l = lampeS(L.coul, 60, 12, 1.5, G(L.x, L.y - 0.3, L.z + 0.4), cone());
    } else {
      const I = L.nom.startsWith('fontaine') ? 16 : L.nom.startsWith('mur') ? 18 : L.type === 'feu' ? 12 : 9;
      l = lampeS(L.coul, I, L.dist, 1.6, G(L.x, L.y, L.z));
    }
    if (l.cone) salle.ombres.push({ l, x: L.x, y: L.y, z: L.z, I: 0 });
    salle.lum.push({ l, pt, L, I: l.intensity, Ip: pt ? pt.intensity : 0 });
  }
  for (let i = 0; i < 2; i++) {   // les 2 projecteurs d'ombre : éteints (intensité 0), ils ne font que l'ombre du Pisteur ; avancerSalle les pose sur les 2 lampes à ombre les plus proches de lui
    const l = new THREE.SpotLight(0xffffff, 0, 17, 0.6, 0.6, 1.4); monde.add(l, l.target);
    l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.camera.near = 0.3; l.shadow.camera.far = 30; l.shadow.bias = -0.0006; l.shadow.normalBias = 0.02; l.shadow.radius = 3;
    l.shadow.autoUpdate = false; l.shadow.intensity = 0; salle.proj.push({ l, O: null });
  }
  for (const P of SJ.portes) {   // la lueur rouge des portes quand les renforts arrivent (éteinte au départ)
    const l = lampeS(0xff2a12, 0, 9, 1.4, G(P.x, P.y + 0.9, 1.6));
    salle.portes.push({ P, l, t: -1 });
  }
  solOmbre.visible = false;
  /* ce qui reçoit l'ombre du Pisteur : la salle en formes simples, posées exactement sur la peinture (rien ne s'en voit, que
     l'ombre) : le sol (son tour exact), les murs (des pans droits le long du tour du sol), chaque objet (sa forme au sol,
     montée à sa hauteur), le mur du bas. Elles n'écrivent pas la profondeur : elles ne cachent jamais le Pisteur. */
  const ombreMat = new THREE.ShadowMaterial({ opacity: 0.5, side: THREE.DoubleSide, depthWrite: false }); ombreMat.forceSinglePass = true;   // (une seule passe : sinon three.js dessine chaque forme deux fois et refait le compte de sa matière à chaque fois)
  /* (et la carte graphique ne cherche l'ombre que là où elle peut tomber : à moins de 6,5 pas du Pisteur, et seulement pour un projecteur dont
     l'ombre se voit. Avant : 6 projecteurs × 16 lectures pour chaque point du sol, des murs et des objets, sur tout l'écran.) */
  salle.uHeros = { value: new THREE.Vector3() };
  ombreMat.onBeforeCompile = sh => {
    sh.uniforms.uHeros = salle.uHeros;
    sh.vertexShader = sh.vertexShader.replace('void main() {', 'varying vec3 vMonde;\nvoid main() {').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n  vMonde = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;');
    const vieux = 'shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;';
    const neuf = 'if ( receiveShadow && spotLight.shadowIntensity > 0.0 && presHeros > 0.0 ) shadow *= mix( 1.0, getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ), presHeros );';
    const morceau = THREE.ShaderChunk.shadowmask_pars_fragment; if (!morceau.includes(vieux) || !morceau.includes('float shadow = 1.0;')) return;
    sh.fragmentShader = sh.fragmentShader.replace('#include <shadowmask_pars_fragment>', 'uniform vec3 uHeros; varying vec3 vMonde;\n' + morceau.replace('float shadow = 1.0;', 'float shadow = 1.0; float presHeros = 1.0 - smoothstep( 5.5, 6.5, distance( vMonde.xy, uHeros.xy ) );').replace(vieux, neuf));
  };
  const forme = pts => { const f = new THREE.Shape(); pts.forEach(([x, y], i) => i ? f.lineTo(x, -y) : f.moveTo(x, -y)); return f; };
  /* (5 décembre : toutes ces formes n'en font plus qu'UNE — 1 dessin au lieu de 78 fois 2 — et elle n'est montrée que là où une ombre se voit) */
  const morceaux = [];
  const recoit = (geo, z) => { const g = geo.index ? geo.toNonIndexed() : geo; if (z) g.translate(0, 0, z); if (!g.attributes.normal) g.computeVertexNormals(); morceaux.push(g); return g; };
  const SA = SJ.salle, CN = SA.coins;
  recoit(new THREE.ShapeGeometry(forme(SJ.solTour || [[SA.x0, SA.y0], [SA.x1, SA.y0], [SA.x1, CN.y1], [CN.d, CN.y1], [CN.d, SA.y1], [CN.g, SA.y1], [CN.g, CN.y1], [SA.x0, CN.y1]])), 0.002);
  const mursPos = [], pan = (a, b, hh) => mursPos.push(a[0], -a[1], 0, b[0], -b[1], 0, b[0], -b[1], hh, a[0], -a[1], 0, b[0], -b[1], hh, a[0], -a[1], hh);
  pan([SA.x0, SA.y0], [SA.x1, SA.y0], 3.5); pan([SA.x0, SA.y0], [SA.x0, CN.y1], 3); pan([SA.x1, SA.y0], [SA.x1, CN.y1], 3);   // (le fond et les deux côtés)
  const mg = new THREE.BufferGeometry(); mg.setAttribute('position', new THREE.Float32BufferAttribute(mursPos, 3)); mg.computeVertexNormals(); recoit(mg);
  const boite = ([x0, x1, y0, y1], hh, z0 = 0) => { const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, hh); g.translate((x0 + x1) / 2, -(y0 + y1) / 2, z0 + hh / 2); recoit(g); };
  for (const O of SJ.formes) {
    for (const b of O.boites) boite(b, O.h);
    if (O.poly) { const g = new THREE.ExtrudeGeometry(forme(O.poly), { depth: O.h, bevelEnabled: false }); recoit(g); }
    if (O.rond) { const [x, y, r] = O.rond, g = new THREE.CylinderGeometry(r, r, O.h, 20); g.rotateX(Math.PI / 2); g.translate(x, -y, O.h / 2); recoit(g); }
  }
  for (const n in SJ.contreMur) boite(SJ.contreMur[n], 1.6);
  for (const [x0, x1] of SJ.murBas.x) boite([x0, x1, SJ.murBas.y0, SJ.murBas.y1], 1.0);
  { let n = 0; for (const g of morceaux) n += g.attributes.position.count;
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3); let k = 0;
    for (const g of morceaux) { pos.set(g.attributes.position.array, k); nor.set(g.attributes.normal.array, k); k += g.attributes.position.count * 3; g.dispose(); }
    const tout = new THREE.BufferGeometry(); tout.setAttribute('position', new THREE.BufferAttribute(pos, 3)); tout.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    const m = new THREE.Mesh(tout, ombreMat); m.receiveShadow = true; m.frustumCulled = false; m.visible = false; monde.add(m); salle.recepteurs.push(m); }
} else {
  /* la nuit : un ciel bleu sombre ; la lumière blanche de la porte du temple, dans le dos (elle dessine le bord du héros) ;
     les deux lanternes (chaudes, elles font les vraies ombres) ; les cristaux violets et bleu-vert des massifs */
  scene.add(new THREE.HemisphereLight(0x6c7cc0, 0x2a2436, 0.75));
  { const pm = new THREE.PMREMGenerator(rendu); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.22; }
  const porte = new THREE.DirectionalLight(0xdfe8ff, 0.8); porte.position.copy(G(NJ.porte.x, NJ.porte.y, 5)); porte.target.position.copy(G(NJ.porte.x, 12, 0)); monde.add(porte, porte.target); nuit.porte = porte;
  for (const P of NJ.piliers) {
    const x = P.x + NJ.xoff, y = NJ.dmax - P.d;
    const l = new THREE.SpotLight(0xffb468, 70, 13, 1.42, 0.8, 1.5); l.position.copy(G(x, y + 0.05, P.lanterne)); l.target.position.copy(G(x, y + 0.05, 0)); monde.add(l, l.target);
    l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.camera.near = 0.5; l.shadow.camera.far = 30; l.shadow.bias = -0.0008; l.shadow.radius = 3;
    l.shadow.camera.layers.set(1);   // (son ombre ne dessine que le héros : l'armure est trop loin de sa lumière — des images plus légères)
    const pt = new THREE.PointLight(0xffb060, 18, 7, 1.6); pt.position.copy(G(x, y + 0.4, P.lanterne)); monde.add(pt);   // (pour éclairer aussi le dessus de la tête)
    nuit.lanternes.push({ l, pt, x, y, z: P.lanterne });
  }
  for (const [u, v, z, coul, I] of [[1000, 1045, 0.9, 0xa070ff, 14], [1400, 955, 0.8, 0xa070ff, 10], [3640, 1005, 0.9, 0x40e8d0, 14], [2960, 960, 0.8, 0x7a90ff, 8], [420, 1560, 0.7, 0x40e8d0, 16], [3950, 1450, 0.7, 0x40e8d0, 16], [260, 1740, 0.6, 0xa070ff, 14]]) {
    const p = solImg(u, v, z); nuit.cristaux.push(lampe(coul, p.x, p.y, z + 0.6, I, 7));
  }
  solOmbre.position.copy(G(NJ.xoff + 1, 10, 0.002));
  /* (Romain, 28 nov. : l'ombre des lanternes « est coupée à un moment donné ») : l'ombre file vers nous et tombait hors de la peinture,
     coupée net à son bord ; et loin d'une lanterne, la tête du héros sortait de son cône. Le cône est plus large, l'ombre s'efface en
     douceur vers le bord du cône et avant le bas de la place. */
  solOmbre.material.onBeforeCompile = sh => {
    const vieux = 'shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;';
    const neuf = '{ vec2 qo = vSpotLightCoord[ i ].xy / vSpotLightCoord[ i ].w - 0.5; float fo = 1.0 - smoothstep( 0.16, 0.42, length( qo ) ); shadow *= receiveShadow ? mix( 1.0, getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ), fo ) : 1.0; }';
    sh.fragmentShader = sh.fragmentShader.replace('#include <shadowmask_pars_fragment>', THREE.ShaderChunk.shadowmask_pars_fragment.replace(vieux, neuf));
    // (et surtout : la peinture s'arrête au bord de la place, au bas de l'écran ; l'ombre y était tranchée net : elle s'efface avant)
    sh.vertexShader = sh.vertexShader.replace('void main() {', 'varying float vYJeu;\nvoid main() {').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n  vYJeu = -( modelMatrix * vec4( transformed, 1.0 ) ).y;');
    sh.fragmentShader = sh.fragmentShader.replace('void main() {', 'varying float vYJeu;\nvoid main() {').replace('gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );', 'gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) * ( 1.0 - smoothstep( 18.2, 19.6, vYJeu ) ) );');
  };
}

/* ---------- des petites images qui brillent (peintes une fois) ---------- */
function toile(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
const texLueur = coul => toile(64, 64, x => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.2, coul); g.addColorStop(0.5, coul.replace(/[\d.]+\)$/, '0.35)')); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });
const texFlamme = toile(32, 48, x => { x.beginPath(); x.moveTo(16, 2); x.bezierCurveTo(22, 14, 30, 24, 28, 34); x.bezierCurveTo(26, 44, 6, 44, 4, 34); x.bezierCurveTo(2, 24, 10, 14, 16, 2); const g = x.createLinearGradient(0, 44, 0, 2); g.addColorStop(0, 'rgba(255,250,210,1)'); g.addColorStop(0.3, 'rgba(255,190,60,.95)'); g.addColorStop(0.65, 'rgba(255,90,20,.7)'); g.addColorStop(1, 'rgba(180,20,10,0)'); x.fillStyle = g; x.fill(); });
const texNote = (coul, dbl) => toile(64, 72, x => { x.translate(32, 40); x.lineCap = 'round'; x.lineJoin = 'round';
  const tige = () => { x.beginPath(); if (dbl) { x.moveTo(-6, 15); x.lineTo(-6, -26); x.lineTo(18, -34); x.lineTo(18, 7); x.moveTo(-6, -16); x.lineTo(18, -24); } else { x.moveTo(7, 13); x.lineTo(7, -29); x.quadraticCurveTo(21, -19, 19, -3); } };
  const tete = () => { x.beginPath(); if (dbl) { x.ellipse(-13, 16, 9, 7, -0.4, 0, 7); x.moveTo(20, 8); x.ellipse(11, 8, 9, 7, -0.4, 0, 7); } else x.ellipse(-2, 16, 10, 8, -0.4, 0, 7); };
  x.strokeStyle = coul; x.lineWidth = 6; tige(); x.stroke(); x.fillStyle = coul; tete(); x.fill(); x.strokeStyle = 'rgba(255,255,255,.9)'; x.lineWidth = 2; tige(); x.stroke(); });
const texNoteBrillante = (coeur, lueur, bord) => toile(128, 128, x => { x.translate(60, 64); x.lineCap = 'round'; x.lineJoin = 'round';
  const forme = () => { x.beginPath(); x.ellipse(-14, 30, 19, 14, -0.45, 0, 7); x.fill(); x.beginPath(); x.moveTo(1, 26); x.lineTo(1, -46); x.stroke();
    x.beginPath(); x.moveTo(1, -46); x.bezierCurveTo(22, -36, 34, -22, 30, -2); x.bezierCurveTo(28, -14, 18, -22, 3, -26); x.fill(); };
  x.shadowColor = lueur; x.shadowBlur = 20; x.fillStyle = lueur; x.strokeStyle = lueur; x.lineWidth = 11; forme();
  x.shadowBlur = 0; x.fillStyle = bord; x.strokeStyle = bord; x.lineWidth = 9; forme();   // (un bord foncé : on reconnaît la forme de la note)
  x.fillStyle = coeur; x.strokeStyle = coeur; x.lineWidth = 4.5; x.save(); x.scale(0.86, 0.86); forme(); x.restore(); });
const texPortee = coul => { const t = toile(64, 128, x => { x.shadowColor = coul; x.shadowBlur = 10; x.strokeStyle = coul; x.lineWidth = 7;
    for (let k = 0; k < 5; k++) { const y = 14 + k * 25; x.beginPath(); x.moveTo(-10, y); x.lineTo(74, y); x.stroke(); }
    x.shadowBlur = 0; x.strokeStyle = 'rgba(255,255,255,.95)'; x.lineWidth = 2.5; for (let k = 0; k < 5; k++) { const y = 14 + k * 25; x.beginPath(); x.moveTo(-10, y); x.lineTo(74, y); x.stroke(); } });
  t.wrapS = THREE.RepeatWrapping; return t; };
const texFlocon = toile(48, 48, x => { x.translate(24, 24); x.strokeStyle = 'rgba(235,250,255,1)'; x.shadowColor = 'rgba(140,220,255,1)'; x.shadowBlur = 6; x.lineWidth = 2.5; x.lineCap = 'round';
  for (let k = 0; k < 6; k++) { x.save(); x.rotate(k * Math.PI / 3); x.beginPath(); x.moveTo(0, 0); x.lineTo(0, -18); x.moveTo(0, -10); x.lineTo(-5, -15); x.moveTo(0, -10); x.lineTo(5, -15); x.stroke(); x.restore(); } });
/* la goutte d'acide (une larme jaune-vert qui brille) */
const texGoutte = toile(32, 48, x => { x.beginPath(); x.moveTo(16, 3); x.bezierCurveTo(20, 14, 27, 22, 27, 31); x.arc(16, 31, 11, 0, Math.PI); x.bezierCurveTo(5, 22, 12, 14, 16, 3);
  x.shadowColor = 'rgba(190,255,40,1)'; x.shadowBlur = 8; const g = x.createLinearGradient(0, 4, 0, 44); g.addColorStop(0, 'rgba(240,255,170,1)'); g.addColorStop(1, 'rgba(150,215,10,1)'); x.fillStyle = g; x.fill();
  x.shadowBlur = 0; x.fillStyle = 'rgba(255,255,255,.85)'; x.beginPath(); x.ellipse(12, 30, 2.5, 4, 0.3, 0, 7); x.fill(); });
/* chaque sort a sa couleur : la glace (bleu), le feu (orange), l'acide (jaune-vert qui pique), le soin (vert doux) */
const NOTE_SORT = { glace: texNoteBrillante('#eefbff', 'rgba(120,210,255,1)', 'rgba(25,90,170,1)'), feu: texNoteBrillante('#fff3d6', 'rgba(255,140,40,1)', 'rgba(150,50,10,1)'),
  acide: texNoteBrillante('#f6ffc4', 'rgba(195,255,20,1)', 'rgba(70,105,0,1)'), soin: texNoteBrillante('#effff2', 'rgba(120,235,160,1)', 'rgba(35,130,75,1)') };
const PORTEE = { glace: texPortee('rgba(150,225,255,1)'), feu: texPortee('rgba(255,170,70,1)'), acide: texPortee('rgba(200,255,50,1)') };
const PETITES = { glace: [texNote('#e6f8ff', false), texNote('#e6f8ff', true)], feu: [texNote('#ffd9a0', false), texNote('#ffd9a0', true)], acide: [texNote('#eaff8a', false), texNote('#eaff8a', true)], soin: [texNote('#d2ffdc', false), texNote('#d2ffdc', true)], or: [texNote('#ffe7a6', false), texNote('#ffe7a6', true)] };
const T_LUEUR = { or: texLueur('rgba(255,200,90,.95)'), feu: texLueur('rgba(255,120,40,.95)'), glace: texLueur('rgba(140,220,255,.95)'), rouge: texLueur('rgba(255,70,40,.95)'), poussiere: texLueur('rgba(225,205,175,.55)'),
  acide: texLueur('rgba(190,255,40,.95)'), fumee: texLueur('rgba(215,240,150,.5)'), soin: texLueur('rgba(130,240,165,.95)'),
  violet: texLueur('rgba(175,110,255,.95)'), fumeeOmbre: texLueur('rgba(70,30,120,.55)') };
// (les dégâts : ceux du § 18.14 — le sort rapide 10 points, le gros sort de feu 50 ; Romain, 5 déc., 16 h : « le gros sort de feu, ça fait pas les bons
//  dégâts » : l'essai enlevait 12 pour tous. L'acide : un sort rapide, 10, en attendant qu'il décide.)
const SORTS = {
  glace: { degats: 10, lum: 0x7fd8ff, I: 22, dist: 5, v: 12, taille: 1.2, sol: 1.8, petite: '#d8f6ff', charge: 0x8fe0ff, boum: 0x9fe8ff, main: 0xa8e8ff },
  feu: { degats: 50, lum: 0xff7a2a, I: 40, dist: 7, v: 9, taille: 1.45, sol: 2.6, petite: '#ffc070', charge: 0xff8a3a, boum: 0xff8a3a, main: 0xffa050 },   // (la note de feu plus grosse : c'est le gros sort)
  acide: { degats: 10, lum: 0xb8ff30, I: 26, dist: 5.5, v: 11, taille: 1.2, sol: 2.0, petite: '#e2ff7a', charge: 0xc4ff40, boum: 0xc8ff40, main: 0xd0ff60 },
  soin: { petite: '#c8ffd6', charge: 0x8dffb0, main: 0xa0ffc0 },
};
function sprite(tex, s, add) { const m = new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, toneMapped: false }); const sp = new THREE.Sprite(m); sp.scale.set(s, s, 1); return sp; }
/* ---------- LE SAGE ET L'ALCHIMISTE (Romain, 6 déc., 18 h 36 : « fais-moi aussi les 2 autres personnages : le Sage et l'Alchimiste, le modèle 3D, pareil »)
   Sur la place de nuit, comme le Barde (mêmes règles, mêmes boutons, mêmes temps et dégâts), sans luth. Leurs sorts, comme décidé le 26 novembre (§ 18.14) :
   le Sage, un éclat de glace (« un petit trait bleu tracé d'un coup de bâton, qui part comme un éclat de glace ») et la roue de feu (« une grande rune de feu
   […] qui se dessine petit à petit pendant les 3 s, puis part en tournant comme une roue de feu ») ; l'Alchimiste, une petite fiole de glace et la fiole de feu
   (« une sorte de cocktail Molotov, une fiole avec une flamme au-dessus »). Leurs gestes : un mouvement de la bibliothèque Higgsfield par sort (GESTE) ;
   le geste est calé pour que la main lâche le sort au moment où il part. Modèles : Higgsfield (Nano Banana 2.1 puis Meshy), voir le README. */
const MAGE = !PIST && (window.QUI === 'sage' || window.QUI === 'alchimiste') ? window.QUI : null;
const texEclat = toile(128, 64, x => { x.translate(64, 32); const f = () => { x.beginPath(); x.moveTo(-58, 0); x.lineTo(-8, -11); x.lineTo(58, 0); x.lineTo(-8, 11); x.closePath(); };
  x.shadowColor = 'rgba(120,210,255,1)'; x.shadowBlur = 14; x.fillStyle = 'rgba(110,200,255,1)'; f(); x.fill(); x.shadowBlur = 0;
  const g = x.createLinearGradient(-58, 0, 58, 0); g.addColorStop(0, 'rgba(40,120,220,.5)'); g.addColorStop(0.6, '#d8f6ff'); g.addColorStop(1, '#ffffff'); x.fillStyle = g; x.save(); x.scale(0.85, 0.7); f(); x.fill(); x.restore();
  x.strokeStyle = 'rgba(255,255,255,.9)'; x.lineWidth = 1.5; x.beginPath(); x.moveTo(-40, 0); x.lineTo(52, 0); x.stroke(); });   // (pointe vers la droite : on la tourne dans le sens où elle file)
const texRune = (coul, clair) => toile(256, 256, x => { x.translate(128, 128); x.lineCap = 'round'; x.lineJoin = 'round';
  const trace = (l) => { x.lineWidth = l; x.beginPath(); x.arc(0, 0, 104, 0, 7); x.stroke(); x.lineWidth = l * 0.6; x.beginPath(); x.arc(0, 0, 84, 0, 7); x.stroke();
    x.lineWidth = l; x.beginPath(); for (let k = 0; k < 3; k++) { const a = -Math.PI / 2 + k * 2 * Math.PI / 3; x[k ? 'lineTo' : 'moveTo'](Math.cos(a) * 80, Math.sin(a) * 80); } x.closePath(); x.stroke();
    x.beginPath(); x.moveTo(0, -46); x.lineTo(0, 40); x.moveTo(-30, 8); x.lineTo(30, 8); x.stroke(); x.beginPath(); x.arc(0, -10, 12, 0, 7); x.stroke();
    for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4 + 0.2; x.beginPath(); x.moveTo(Math.cos(a) * 88, Math.sin(a) * 88); x.lineTo(Math.cos(a) * 100, Math.sin(a) * 100); x.stroke(); } };
  x.shadowColor = coul; x.shadowBlur = 22; x.strokeStyle = coul; trace(12); x.shadowBlur = 0; x.strokeStyle = clair; trace(4); });
const texFiole = (liquide, lueur) => toile(96, 128, x => { x.translate(48, 70);
  x.shadowColor = lueur; x.shadowBlur = 16; x.fillStyle = liquide; x.beginPath(); x.arc(0, 14, 30, 0, 7); x.fill(); x.shadowBlur = 0;
  x.fillStyle = 'rgba(235,245,255,.35)'; x.beginPath(); x.arc(0, 14, 30, Math.PI * 1.08, Math.PI * 1.92); x.fill();   // (le haut de la boule : du verre vide)
  x.fillStyle = 'rgba(225,240,255,.55)'; x.fillRect(-8, -36, 16, 26); x.fillStyle = '#9a6a3a'; x.fillRect(-11, -48, 22, 13);   // (le col, le bouchon)
  x.strokeStyle = 'rgba(255,255,255,.95)'; x.lineWidth = 3; x.beginPath(); x.arc(0, 14, 30, -1.32, Math.PI + 1.32); x.moveTo(-8, -12); x.lineTo(-8, -36); x.moveTo(8, -12); x.lineTo(8, -36); x.stroke();
  x.fillStyle = 'rgba(255,255,255,.9)'; x.beginPath(); x.ellipse(-12, 4, 5, 9, 0.5, 0, 7); x.fill(); });
const texTrainee = coul => { const t = toile(64, 64, x => { const g = x.createLinearGradient(0, 0, 0, 64); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.3, coul); g.addColorStop(0.5, 'rgba(255,255,255,1)'); g.addColorStop(0.7, coul); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); }); t.wrapS = THREE.RepeatWrapping; return t; };
const MAGES = MAGE ? {
  sage: { glace: { tex: texEclat, taille: 1.1, file: true, large: 0.22, ondule: 0 }, feu: { tex: texRune('rgba(255,120,30,1)', '#fff0c8'), taille: 1.5, tourne: 9, large: 0.55, ondule: 0.3 } },
  alchimiste: { glace: { tex: texFiole('rgba(90,190,255,.95)', 'rgba(120,210,255,1)'), taille: 0.75, tourne: -7, large: 0.25, ondule: 0.4 }, feu: { tex: texFiole('rgba(255,110,30,.95)', 'rgba(255,140,40,1)'), taille: 0.95, tourne: -5, flamme: true, large: 0.4, ondule: 0.6 } },
}[MAGE] : null;
/* LE SAUT ET LE SOIN DE CHAQUE HÉROS (7 déc., 22 h 20, Romain : « J'aimerais bien aussi que les animations correspondent aux héros. Par
   exemple, quand on saute, on a les notes du barde sur tous les deux autres joueurs. Du coup, il faut que les notes, ça soit que pour le
   barde, et pour les autres, tu fais une autre animation. Quand on saute et quand on fait des soins. »)
   Le Barde garde ses notes. Le Sage (son sort de feu dessine une rune) : une rune de lumière au sol et des étincelles qui montent en
   tournant. L'Alchimiste (ses sorts sont des fioles) : des bulles de potion qui montent en ondulant et éclatent. */
const texBulle = (coul, lueur) => toile(64, 64, x => { x.translate(32, 32); x.shadowColor = lueur; x.shadowBlur = 10; x.fillStyle = coul; x.beginPath(); x.arc(0, 0, 21, 0, 7); x.fill(); x.shadowBlur = 0;
  x.strokeStyle = 'rgba(255,255,255,.9)'; x.lineWidth = 2.5; x.beginPath(); x.arc(0, 0, 21, 0, 7); x.stroke(); x.fillStyle = 'rgba(255,255,255,.95)'; x.beginPath(); x.ellipse(-8, -9, 4.5, 7, 0.6, 0, 7); x.fill(); });
const texScintille = coul => toile(64, 64, x => { x.translate(32, 32); x.shadowColor = coul; x.shadowBlur = 12; x.fillStyle = '#ffffff';
  x.beginPath(); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4 - Math.PI / 2, r = k % 2 ? 6 : 27; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.closePath(); x.fill(); x.fill(); });
const FX_HEROS = MAGE === 'sage' ? { runeSoin: texRune('rgba(110,235,160,1)', '#eaffef'), runeSaut: texRune('rgba(150,205,255,1)', '#f2f9ff'), etSoin: texScintille('rgba(120,255,170,1)'), etSaut: texScintille('rgba(150,210,255,1)') }
  : MAGE === 'alchimiste' ? { bulleSoin: texBulle('rgba(90,220,140,.55)', 'rgba(120,255,170,1)'), bulleSaut: [texBulle('rgba(90,190,255,.5)', 'rgba(120,210,255,1)'), texBulle('rgba(255,140,60,.5)', 'rgba(255,150,60,1)')] } : null;
const TRAINEE_M = MAGE ? { glace: texTrainee('rgba(130,215,255,1)'), feu: texTrainee('rgba(255,140,50,1)') } : null;
/* le geste : où on prend le film, quand la main lâche le sort (la main la plus en avant, ou au plus vite pour un lancer), jusqu'où on le joue (en secondes dans le film) */
const GESTES_MAGE = { sage: { glace: [0.3, 1.37, 2.1], feu: [0, 2.45, 2.7], soin: [0.3, 1.6, 2.3] }, alchimiste: { glace: [1.5, 3.5, 4.1], feu: [2.0, 5.3, 6.2], soin: [1.4, 3.4, 4.6] } };   // [début, la main lâche le sort, fin] (6 déc. : outils/gestes_mages.py ; boire, pour le soin de l'Alchimiste)
/* les flammes des brasiers, la lumière des lanternes */
const flammes = [];
if (!PEINT) for (const b of BRAS) {
  const gr = new THREE.Group(); gr.position.copy(G(b[0], b[1], b[2] + 0.02)); monde.add(gr);
  const halo = sprite(T_LUEUR.feu, 1.6, true); halo.position.z = 0.25; halo.material.opacity = 0.55; halo.material.depthTest = false; gr.add(halo);
  for (let i = 0; i < 3; i++) { const f = sprite(texFlamme, 0.45, true); f.center.set(0.5, 0.05); f.material.depthTest = false; gr.add(f); flammes.push({ f, i, b }); }
}
if (!PEINT) for (const n of ['or', 'rouge']) { const s = sprite(T_LUEUR[n], 1.4, true); s.position.copy(G(LANT[n][0], LANT[n][1], 1.95)); s.material.opacity = 0.7; s.material.depthTest = false; monde.add(s); }

/* la nuit : les deux lanternes de la place sont aussi de vrais obstacles en volume : le héros passe derrière.
   Une plaque debout à leur place (invisible) ; elle montre exactement les pixels de la peinture là où la lanterne est dessinée
   (son contour découpé : pilier-g.png, pilier-d.png), et cache ce qui est derrière. */
const piliers = [];
if (NUIT) for (const P of NJ.piliers) {
  const x = P.x + NJ.xoff, y = NJ.dmax - P.d, larg = (P.droite - P.gauche) + 1.4, haut = P.haut + 0.6;
  const masque = tex('nuit/pilier-' + P.nom + '.png', 'pilier-' + P.nom, false);
  const m = new THREE.ShaderMaterial({
    uniforms: { fond: { value: fondNuit }, masque: { value: masque }, fen: fondMat.uniforms.fen, img: fondMat.uniforms.img, ecran: { value: new THREE.Vector2(1, 1) }, rect: { value: new THREE.Vector4(...P.rect) }, rougeur: { value: 0 } },
    vertexShader: 'void main(){ gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D fond; uniform sampler2D masque; uniform vec4 fen; uniform vec2 img; uniform vec2 ecran; uniform vec4 rect; uniform float rougeur;
      void main(){
        vec2 e = gl_FragCoord.xy / ecran, p = vec2(mix(fen.x, fen.z, e.x), mix(fen.w, fen.y, e.y)), q = (p - rect.xy) / rect.zw;
        if (q.x < 0.0 || q.x > 1.0 || q.y < 0.0 || q.y > 1.0) discard;
        float a = texture2D(masque, vec2(q.x, 1.0 - q.y)).r;
        if (a < 0.08) discard;
        vec3 c = texture2D(fond, vec2(p.x / img.x, 1.0 - p.y / img.y)).rgb;
        // (le deuxième tiers : la lanterne de droite est la lanterne ROUGE des orbes — son verre, ce qui est clair et chaud dans le haut de la peinture, vire au rouge)
        if (rougeur > 0.001) { float verre = smoothstep(0.10, 0.45, c.r) * smoothstep(0.02, 0.2, c.r - c.b) * (1.0 - smoothstep(0.32, 0.42, q.y)); c = mix(c, vec3(c.r * 1.15 + 0.05, c.g * 0.2, c.b * 0.14), rougeur * verre); }
        gl_FragColor = vec4(c, smoothstep(0.08, 0.6, a));
        #include <colorspace_fragment>
      }`,
    transparent: true, depthWrite: true, toneMapped: false, side: THREE.DoubleSide
  });
  const q = new THREE.Mesh(new THREE.PlaneGeometry(larg, haut), m); q.frustumCulled = false;
  q.position.copy(G(x, y, haut / 2)); q.up.set(0, 0, 1); q.lookAt(new THREE.Vector3(cam.position.x, cam.position.y, haut / 2)); monde.add(q);   // (debout, tournée vers nous)
  const halo = sprite(T_LUEUR.or, 2.2, true); halo.position.copy(G(x, y + 0.1, P.lanterne)); halo.material.opacity = 0.18; halo.material.depthTest = false; monde.add(halo);   // (la flamme qui vit un peu)
  piliers.push({ q, m, x, y, r: 0.85, halo });
}

/* ---------- le Barde ---------- */
const incline = new THREE.Group(); monde.add(incline);   // (pour pencher tout le corps : le dérapage)
const barde = new THREE.Group(); incline.add(barde);
const corps = new THREE.Group(); corps.rotation.x = Math.PI / 2; barde.add(corps);   // (les modèles glTF ont la hauteur en y)
const ombrePied = sprite(toile(64, 64, x => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(0,0,0,.55)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); }), 1, false);
const ombreMesh = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.8), new THREE.MeshBasicMaterial({ map: ombrePied.material.map, transparent: true, depthWrite: false, toneMapped: false }));
ombreMesh.position.z = 0.004; barde.add(ombreMesh);
const h = { x: PEINT ? PJ.depart.x : 9, y: PEINT ? PJ.depart.y : 7.6, a: -Math.PI / 2, sort: null, sortT: 0, sortD: 0, luth: 'dos', tl: 0, garde: 0 };
let melangeur = null, actions = {}, enCours = null;
/* La page Claude interdit de « télécharger » une adresse data: : le modèle est donc rangé en base64 dans un
   .json de la page (lu avec fetch, permis), décodé ici, puis lu d'un bloc ; les images passent par <img> (permis). */
const gl = new GLTFLoader();
gl.register(p => { p.textureLoader = new THREE.TextureLoader(p.options.manager); return { name: 'images_par_img' }; });
function charger(fichier, ok, ko) {
  fetch(fichier).then(r => { if (!r.ok) throw new Error(fichier + ' : ' + r.status); return r.json(); }).then(j => {
    const t = atob(j.glb), u = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) u[i] = t.charCodeAt(i);
    gl.parse(u.buffer, '', ok, ko);
  }).catch(ko);
}
const ANIMS = window.ANIMS || {};
charger(PIST ? 'pisteur.json' : MAGE ? MAGE + '.json' : 'barde.json', g => {
  const m = g.scene; m.traverse(o => { if (o.isMesh) { o.castShadow = true; o.layers.enable(1); o.receiveShadow = false; o.frustumCulled = false; if (o.material) { o.material.metalness = 0; o.material.envMapIntensity = 0.5; } } });
  m.scale.setScalar(1.55 / 1.5);   // (le modèle fait 1,5 m ; un héros fait environ 1,55 pas)
  corps.add(m); melangeur = new THREE.AnimationMixer(m);
  if (PIST) preparerPisteur(m); else if (MAGE) preparerMage(m); else preparerLuth(m);
  if (NUIT) marquerHeros(m);
  if (g.animations.length) actions.garde = melangeur.clipAction(g.animations[0]);
  let reste = Object.keys(ANIMS).length; if (!reste) pret('barde');
  for (const [nom, fichier] of Object.entries(ANIMS)) charger(fichier, a => { if (a.animations[0]) { const act = melangeur.clipAction(a.animations[0]); if (actions[nom] && actions[nom] !== act) actions[nom].stop(); actions[nom] = act; /* (sinon l'ancien mouvement continue en douce, à plein poids : il « flottait ») */ if (nom === 'feu' || nom === 'glace' || nom === 'soin') { act.setLoop(THREE.LoopOnce); act.clampWhenFinished = true; } } if (--reste === 0) pret('barde'); }, () => { if (--reste === 0) pret('barde'); });
  if (actions.garde) actions.garde.play();
}, e => { $('charge').textContent = '⚠'; console.error(e); });
/* ---------- marcher, courir, le demi-tour ----------
   Le pouce un peu poussé : il marche (de son rythme à 1,6 fois plus vite) ; le pouce au bord : il court (la charge, à son vrai rythme).
   Jamais de jambes au ralenti (c'est ce qui donnait l'impression de flotter). En pleine course, si le pouce part d'un coup à
   l'opposé : il repart tout de suite dans l'autre sens, le corps dérape un quart de seconde (fait par programme, sans film).
   Les vitesses sont mesurées sur les pieds des mouvements (outils/pas.py), en pas du jeu (le Barde fait 1,55 pas). */
const ALLURE = PIST ? {
  marche: { vitesse: 0.60, max: 1.0 },       // Casual_Walk (le même que le Barde)
  course: { vitesse: 4.4 },                   // RunFast : ses pieds reculent de 4,2 m/s (outils/coups.py) : 4,4 pas/s
  furtif: { vitesse: 1.26, min: 1.0, max: 1.8 },   // Cautious_Crouch_Walk_Forward : 1,22 m/s, accroupi, dans l'ombre
} : {
  marche: { vitesse: 0.60, max: 1.0 },       // Casual_Walk : 0,58 m/s
  course: { vitesse: 4.0 },                   // Standard_Forward_Charge : 3,95 m/s (on court à 4 pas/s, au rythme du film)
};
const LOCO = PIST ? ['garde', 'marche', 'course', 'furtif', 'guet'] : ['garde', 'marche', 'course'];
const POSES = new Map();
/* (Romain, 9 déc., 11 h 45 : « il faudrait faire des petits bruits de pas quand il court, tout ça. Faut que ça soit léger et discret » ; puis :
   les pas calés sur les animations de marche et de course, pas au hasard ; chaque héros a sa vitesse de course, donc ses pas à lui.)
   posesDe(film) : les moments du film où un pied se pose — on rejoue la jambe (bassin, cuisse, jambe, pied, pointe) image par image, on suit la
   hauteur de la pointe du pied : elle se pose quand elle repasse sous 20 % de sa course. Calculé une fois par film. */
function posesDe(clip) {
  if (POSES.has(clip)) return POSES.get(clip);
  const T = []; POSES.set(clip, T); if (!MOD) return T;
  const piste = nom => { const tr = clip.tracks.find(x => x.name === nom); return tr ? tr.createInterpolant() : null; }, D = clip.duration, N = 120, m = new THREE.Matrix4(), m2 = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), un = new THREE.Vector3(1, 1, 1);
  for (const cote of ['Left', 'Right']) {
    const os = ['Hips', cote + 'UpLeg', cote + 'Leg', cote + 'Foot', cote + 'ToeBase'].map(n => MOD.getObjectByName(n));
    if (os.some(o => !o)) continue;
    const rot = os.map(o => piste(o.name + '.quaternion')), pos = piste('Hips.position'), ys = [];
    for (let i = 0; i < N; i++) {
      const t = i / N * D;
      m.identity(); os.forEach((o, k) => {
        if (rot[k]) { const v = rot[k].evaluate(t); q.set(v[0], v[1], v[2], v[3]); } else q.copy(o.quaternion);
        if (k === 0 && pos) { const v = pos.evaluate(t); p.set(v[0], v[1], v[2]); } else p.copy(o.position);
        m.multiply(m2.compose(p, q, un));
      }); ys.push(m.elements[13]);
    }
    const bas = Math.min(...ys), haut = Math.max(...ys), seuil = bas + 0.2 * (haut - bas);
    for (let i = 0; i < N; i++) if (ys[(i + N - 1) % N] > seuil && ys[i] <= seuil) T.push(i / N * D);
  }
  T.sort((a, b) => a - b);
  for (let i = T.length - 1; i > 0; i--) if (T[i] - T[i - 1] < 0.25) T.splice(i, 1);
  return T;
}
const loco = { garde: 1, marche: 0, course: 0, furtif: 0, guet: 0, v: 0, allure: 'garde', tm: 1.619, tc: 0, tf: 0 };
/* déplacer le héros et choisir son allure ; mx, my : le pouce (ou le clavier) */
function avancerHeros(dt, mx, my) {
  const m = Math.min(1, Math.hypot(mx, my)), dirA = Math.atan2(my, mx);
  let veut = 'garde';
  if (!h.sort && m > 0.15) veut = (m >= 0.85 || (loco.allure === 'course' && m >= 0.75)) ? 'course' : 'marche';
  if (PIST && h.ombre) {   // dans l'ombre : accroupi, à pas de loup (jamais de course)
    const vf = m > 0.15 ? ALLURE.furtif.min + (ALLURE.furtif.max - ALLURE.furtif.min) * clamp((m - 0.15) / 0.7, 0, 1) : 0;
    loco.v += clamp(vf - loco.v, -10 * dt, 8 * dt); if (m > 0.15) h.a = dirA;
    loco.allure = m > 0.15 || loco.v > 0.1 ? 'furtif' : 'guet';
    if (loco.v > 0.001) { const nx = h.x + Math.cos(h.a) * loco.v * dt, ny = h.y + Math.sin(h.a) * loco.v * dt; if (libre(nx, h.y)) h.x = nx; if (libre(h.x, ny)) h.y = ny; }
    return;
  }
  if (PIST && (loco.allure === 'furtif' || loco.allure === 'guet')) loco.allure = loco.v > 0.05 ? 'marche' : 'garde';
  // le demi-tour : seulement en pleine course, quand le pouce part à l'opposé
  if (!h.derap && veut === 'course' && loco.allure === 'course' && loco.v > 3.2) {
    const ecart = Math.abs(Math.atan2(Math.sin(dirA - h.a), Math.cos(dirA - h.a)));
    if (ecart > 140 * Math.PI / 180) {   // il repart tout de suite dans l'autre sens ; le corps dérape un quart de seconde (pour faire joli)
      const rz1 = Math.PI / 2 - dirA; let da = rz1 - barde.rotation.z; da = Math.atan2(Math.sin(da), Math.cos(da));
      h.derap = { t: 0, rz0: barde.rotation.z, da, a1: dirA, aOld: h.a }; loco.v *= 0.65; poussiere(h.x, h.y, h.a);
    }
  }
  // (le deuxième tiers : dans le givre, il est ralenti de 60 % — h.ral = 0,4 ; ses jambes ralentissent avec lui, ses pieds ne glissent pas)
  const vc = (veut === 'garde' ? 0 : veut === 'marche' ? ALLURE.marche.vitesse + (ALLURE.marche.max - ALLURE.marche.vitesse) * clamp((m - 0.15) / 0.7, 0, 1) : ALLURE.course.vitesse) * (h.ral || 1);
  loco.v += clamp(vc - loco.v, -14 * dt, 10 * dt);
  if (veut !== 'garde') h.a = dirA;
  loco.allure = veut === 'course' ? 'course' : veut === 'marche' ? (loco.allure === 'course' && loco.v > 1.6 ? 'course' : 'marche') : (loco.v > 1.6 && loco.allure === 'course' ? 'course' : loco.v > 0.05 ? (loco.allure === 'garde' ? 'marche' : loco.allure) : 'garde');
  if (loco.v > 0.001 && !window.__surplace) { const nx = h.x + Math.cos(h.a) * loco.v * dt, ny = h.y + Math.sin(h.a) * loco.v * dt; if (libre(nx, h.y)) h.x = nx; if (libre(h.x, ny)) h.y = ny; }
}
function locomotion(dt) {
  const k = Math.min(1, dt * 10); let somme = 0;
  for (const n of LOCO) { loco[n] += ((loco.allure === n ? 1 : 0) - loco[n]) * k; somme += loco[n]; }
  for (const n of LOCO) loco[n] /= somme || 1;
  const lent = (h.ral || 1) < 1;
  loco.tm += dt * clamp(loco.v / ALLURE.marche.vitesse, lent ? 0.3 : 0.8, 1.7);
  loco.tc += dt * Math.max(lent ? 0.3 : 0.85, loco.v / ALLURE.course.vitesse);
  if (ALLURE.furtif) loco.tf += dt * clamp(loco.v / ALLURE.furtif.vitesse, 0.8, 1.7);
  const ws = poidsSaut(), wc = PIST ? poidsCoup() : 0, wp = poidsProj(), wg = MAGE ? poidsGeste(dt) : 0, wx = Math.max(ws, wc, wp, wg);
  if (actions.projete) { const a = actions.projete; if (!a.__lance) { a.play(); a.__lance = true;   // (projeté : le film suit son temps ; on garde sa hauteur, pas son glissement de côté)
      const k = a.getClip().tracks.find(k => k.name === 'Hips.position'); if (k && !k.__fixe) { k.__fixe = true; for (let i = 3; i < k.values.length; i += 3) { k.values[i] = k.values[0]; k.values[i + 2] = k.values[2]; } } }
    a.timeScale = 0; a.setEffectiveWeight(wp); a.time = h.proj ? Math.min(PROJ.debut + h.proj.t * PROJ.vitesse, a.getClip().duration - 1e-3) : 0; }
  if (actions.saut) { const a = actions.saut; if (!a.__lance) { a.play(); a.__lance = true; } a.timeScale = 0; a.setEffectiveWeight(ws); a.time = h.saut ? Math.min(SAUT.depart + h.saut.t * SAUT.vitesse, a.getClip().duration - 1e-3) : 0; }
  if (PIST) animerCoups(wc);
  for (const n of LOCO) {
    const a = actions[n]; if (!a) continue;
    if (!a.__lance) { a.play(); a.__lance = true; }
    a.setEffectiveWeight(loco[n] * (1 - wx));
    if (n === 'garde' || n === 'guet') continue;
    a.timeScale = 0; const d = a.getClip().duration;
    if (n === 'marche') a.time = loco.tm % d;
    else if (n === 'course') a.time = loco.tc % d;
    else if (n === 'furtif') a.time = loco.tf % d;
  }
  if (NUIT && !PIST) {   // (les pas du héros : un vrai pas chaque fois que le film de marche ou de course pose un pied)
    const n = loco.allure === 'course' ? 'course' : loco.allure === 'marche' ? 'marche' : null, a = n && actions[n];
    if (a && loco[n] > 0.5 && loco.v > 0.3 && !h.saut && !h.proj && !(h.terre > 0)) {
      const d = a.getClip().duration, T = posesDe(a.getClip()), t1 = (n === 'course' ? loco.tc : loco.tm) % d, t0 = loco.pasQ === n ? loco.pasT : t1;
      if (t0 !== t1) { for (const p of T) if (t0 < t1 ? p > t0 && p <= t1 : p > t0 || p <= t1) { son('pas', { g: n === 'course' ? 1 : 0.7 }); break; } }
      loco.pasQ = n; loco.pasT = t1;
    } else loco.pasQ = null;
  }
}
/* le geste du Sage ou de l'Alchimiste pendant un sort : le film avance avec la charge, pour que la main lâche le sort au moment où il part ; puis la fin du
   geste à son rythme, et il s'efface. Coupé (il bouge, il saute) : il s'efface tout de suite. */
function poidsGeste(dt) {
  for (const q of ['glace', 'feu', 'soin']) { const a = actions[q]; if (a && (!h.mg || h.mg.q !== q)) a.setEffectiveWeight(0); }
  const M = h.mg; if (!M) return 0; const a = actions[M.q], Gq = GESTES_MAGE[MAGE][M.q]; if (!a || !Gq) { h.mg = null; return 0; }
  if (!a.__lance) { a.play(); a.__lance = true; } a.timeScale = 0;
  if (h.sort === M.q) { M.w = Math.min(1, M.w + dt * 6); a.time = Gq[0] + (Gq[1] - Gq[0]) * clamp(h.sortT / h.sortD, 0, 1); }
  else { M.apres += dt; a.time = Math.min(Gq[2], Gq[1] + M.apres); if (M.coupe || a.time >= Gq[2] - 1e-3) M.w -= dt * (M.coupe ? 6 : 3); }
  if (M.w <= 0) { a.setEffectiveWeight(0); h.mg = null; return 0; }
  const w = clamp(M.w, 0, 1) * (h.saut || h.proj ? 0 : 1); a.setEffectiveWeight(w); return w;
}
function jouer(nom, fondu) {
  const a = actions[nom] || actions.garde; if (!a || a === enCours) return;
  a.reset().setEffectiveWeight(1).play(); if (enCours) a.crossFadeFrom(enCours, fondu || 0.25, true); enCours = a;
}

/* ---------- le luth : sur le dos quand il court ; pendant un sort, il l'attrape par-dessus l'épaule, le ramène devant, gratte, et la note part du luth ----------
   Tout se calcule dans le repère du modèle (glTF : y en haut, le Barde regarde vers +z, sa gauche vers +x). */
const LU = { centre: new THREE.Vector3(0.035, 0.846, -0.146), axe: new THREE.Vector3(-0.526, 0.85, 0.036).normalize(), face: new THREE.Vector3(-0.066, 0.001, -0.998).normalize() };
const DUREE = { glace: 1.5, feu: 3.0, soin: 2.0, acide: 1.5 };   // (comme dans le jeu : javelot de glace 1,5 s, boule de feu 3 s, soin 2 s ; l'acide : 1,5 s en attendant que Romain décide)
let MOD = null, LUTH = null, OS = {}, spineRepos = new THREE.Matrix4(), JEU = new THREE.Matrix4();
const _m = new THREE.Matrix4(), _mi = new THREE.Matrix4(), _v = new THREE.Vector3(), _q = new THREE.Quaternion(), _s = new THREE.Vector3();
function preparerLuth(m) {
  MOD = m; m.updateMatrixWorld(true);
  for (const n of ['Spine', 'RightArm', 'RightForeArm', 'RightHand', 'LeftArm', 'LeftForeArm', 'LeftHand']) OS[n] = m.getObjectByName(n);
  LUTH = m.getObjectByName('luth'); if (!LUTH) return;
  LUTH.matrixAutoUpdate = false;
  spineRepos.copy(matM(OS.Spine)).invert();   // (au repos, le luth est déjà à sa place sur le dos)
  // la pose pour jouer : la caisse devant le ventre (un peu à droite), le manche vers sa gauche et vers le haut, les cordes vers l'avant
  const u = new THREE.Vector3(0.8, 0.5, 0.25).normalize(), n0 = new THREE.Vector3(0, 0.3, 1);
  const n = n0.sub(u.clone().multiplyScalar(n0.dot(u))).normalize(), w = new THREE.Vector3().crossVectors(u, n);
  const w0 = new THREE.Vector3().crossVectors(LU.axe, LU.face).normalize(), f0 = new THREE.Vector3().crossVectors(w0, LU.axe).normalize();
  const A = new THREE.Matrix4().makeBasis(LU.axe, f0, w0), B = new THREE.Matrix4().makeBasis(u, n, w);
  const Rm = B.multiply(A.transpose());
  const Pc = new THREE.Vector3(-0.06, 0.86, 0.24);
  JEU.copy(new THREE.Matrix4().makeTranslation(Pc.x, Pc.y, Pc.z)).multiply(Rm).multiply(new THREE.Matrix4().makeTranslation(-LU.centre.x, -LU.centre.y, -LU.centre.z));
}
function matM(o) { return _m.copy(_mi.copy(MOD.matrixWorld).invert()).multiply(o.matrixWorld).clone(); }   // (la place d'un objet dans le repère du modèle)
function posM(o, v) { return (v || new THREE.Vector3()).setFromMatrixPosition(o.matrixWorld).applyMatrix4(_mi.copy(MOD.matrixWorld).invert()); }
function quatM(o) { const q = new THREE.Quaternion(); matM(o).decompose(_v, q, _s); return q; }
function poserQuatM(os, qm) { os.quaternion.copy(quatM(os.parent).invert().multiply(qm)); os.updateMatrixWorld(true); }
/* le bras guidé par la main (deux os : bras et avant-bras), le coude tiré vers « pole » */
function guider(haut, bas, main, cible, pole, poids) {
  if (poids <= 0.001) return;
  const S = posM(haut), E = posM(bas), W = posM(main);
  const T = W.clone().lerp(cible, poids);
  const a = E.distanceTo(S), b = W.distanceTo(E); let d = T.distanceTo(S); d = clamp(d, Math.abs(a - b) + 1e-4, a + b - 1e-4);
  const dir = T.clone().sub(S).normalize(); const ca = clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1), sa = Math.sqrt(1 - ca * ca);
  const p = pole.clone().sub(dir.clone().multiplyScalar(pole.dot(dir))); if (p.lengthSq() < 1e-8) p.set(0, -1, 0); p.normalize();
  const E2 = S.clone().addScaledVector(dir, a * ca).addScaledVector(p, a * sa);
  poserQuatM(haut, new THREE.Quaternion().setFromUnitVectors(E.clone().sub(S).normalize(), E2.clone().sub(S).normalize()).multiply(quatM(haut)));
  const E3 = posM(bas), W3 = posM(main), T2 = S.clone().addScaledVector(dir, d);
  poserQuatM(bas, new THREE.Quaternion().setFromUnitVectors(W3.clone().sub(E3).normalize(), T2.clone().sub(E3).normalize()).multiply(quatM(bas)));
}
/* le « repos » de Higgsfield fait tourner tout le corps (jusqu'à 80°) : on garde le bassin face à où le jeu le tourne */
const _tw = new THREE.Quaternion();
function redresser() {
  const hips = MOD && MOD.getObjectByName('Hips'); if (!hips || !actions.garde) return;
  const w = actions.garde.getEffectiveWeight(); if (w <= 0) return;
  const q = hips.quaternion; _tw.set(0, q.y, 0, q.w).normalize();
  const sans = _tw.clone().invert().premultiply(q.clone());   // q × (torsion)⁻¹ : sans la rotation autour de la verticale
  sans.copy(q.clone().multiply(_tw.clone().invert()));
  hips.quaternion.slerp(sans, w);
}
const doux = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
/* l'état du luth : quatre réglages qui glissent (main droite, luth, main gauche, main droite sur les cordes) */
function reglagesLuth() {
  const t = h.tl;
  if (h.luth === 'dos') return { wR: 0, k: 0, wL: 0, sR: 0 };
  if (h.luth === 'main') return { wR: 1, k: 1, wL: 1, sR: 1 };
  if (h.luth === 'sort') return { wR: doux(t / 0.25), k: doux((t - 0.25) / 0.4), wL: doux((t - 0.5) / 0.2), sR: doux((t - 0.55) / 0.25) };
  /* 'range' */ return { wR: 1 - doux((t - 0.55) / 0.2), k: 1 - doux((t - 0.15) / 0.4), wL: 1 - doux(t / 0.2), sR: 1 - doux(t / 0.2) };
}
const ARC = new THREE.Vector3(-0.34, 1.12, 0.02);   // (en passant par-dessus son épaule droite)
const LUmat = new THREE.Matrix4(), _p0 = new THREE.Vector3(), _p1 = new THREE.Vector3(), _q0 = new THREE.Quaternion(), _q1 = new THREE.Quaternion();
let grattage = 0;
function animerLuth(dt, t) {
  if (!LUTH || !MOD) return;
  MOD.updateMatrixWorld(true);
  const r = reglagesLuth(), sp = matM(OS.Spine);
  const Mdos = sp.clone().multiply(spineRepos), Mjeu = sp.clone().multiply(spineRepos).multiply(JEU);
  Mdos.decompose(_p0, _q0, _s); Mjeu.decompose(_p1, _q1, _s);
  // le centre de la caisse suit une courbe par-dessus l'épaule, le luth tourne en même temps
  const c0 = LU.centre.clone().applyMatrix4(Mdos), c1 = LU.centre.clone().applyMatrix4(Mjeu), k = r.k;
  const cc = c0.clone().multiplyScalar((1 - k) * (1 - k)).addScaledVector(ARC.clone().applyMatrix4(sp.clone().multiply(spineRepos)), 2 * k * (1 - k)).addScaledVector(c1, k * k);
  const q = _q0.clone().slerp(_q1, k);
  LUmat.makeRotationFromQuaternion(q).scale(_s); const decal = LU.centre.clone().applyMatrix4(LUmat);
  LUmat.setPosition(cc.clone().sub(decal));
  LUTH.matrix.copy(LUmat); LUTH.matrixWorldNeedsUpdate = true; LUTH.updateMatrixWorld(true);
  if (r.wR <= 0.001 && r.wL <= 0.001) return;
  // les points de prise, sur le luth tel qu'il est maintenant
  const surLuth = (le, cote, haut) => LU.centre.clone().addScaledVector(LU.axe, le).addScaledVector(LU.face, haut).addScaledVector(new THREE.Vector3().crossVectors(LU.axe, LU.face).normalize(), cote).applyMatrix4(LUmat);
  const prise = surLuth(0.36, 0, 0.0);                              // le manche, côté tête
  grattage += dt * (h.sort && h.luth === 'main' || (h.luth === 'sort' && h.sort) ? 1 : -1) * 4; grattage = clamp(grattage, 0, 1);
  // il gratte, puis juste avant que la note parte : « ta ta tan », très vite et plus fort (façon flamenco)
  const reste = h.sort ? h.sortD - h.sortT : 9, rasg = h.sort ? doux((0.42 - reste) / 0.12) : 0;
  h.phaseG = (h.phaseG || 0) + dt * (4.5 + 8 * rasg);
  const g = Math.sin(h.phaseG * 2 * Math.PI), amp = grattage * (1 + 0.7 * rasg);
  const cordes = surLuth(0.05 + 0.015 * g * amp, 0.05 * g * amp, 0.05 + 0.014 * Math.abs(g) * amp);   // la main droite va et vient sur les cordes
  // le repère du luth tel qu'il est maintenant : le long du manche (u), la face des cordes (f), « vers le haut » autour du manche (hautU)
  const u = LU.axe.clone().transformDirection(LUmat), f = LU.face.clone().transformDirection(LUmat);
  const hautU = new THREE.Vector3(0, 1, 0).sub(u.clone().multiplyScalar(u.y)).normalize();
  // main gauche : derrière le manche, la paume contre lui, les doigts qui passent par-dessus (la paume sur le manche, pas le poignet)
  const manche = surLuth(0.31 + 0.012 * Math.sin(t * 9) * grattage, 0, 0.0);
  const Fg = hautU.clone().multiplyScalar(0.8).addScaledVector(f, 0.45).normalize();
  const Pg = f.clone().sub(Fg.clone().multiplyScalar(f.dot(Fg))).normalize();
  const poignetG = manche.clone().addScaledVector(Pg, -0.032).addScaledVector(Fg, -MAIN.paume);
  // main droite : devant les cordes, la paume vers elles, les doigts vers le bas
  const Fd = hautU.clone().multiplyScalar(-0.85).addScaledVector(u, -0.35).normalize();
  const Pd = f.clone().negate().sub(Fd.clone().multiplyScalar(-f.dot(Fd))).normalize();
  const poignetD = cordes.clone().addScaledVector(Pd, -0.03).addScaledVector(Fd, -MAIN.paume);
  let cibleR = prise.clone().lerp(poignetD, r.sR), FdF = Fd, PdF = Pd;
  if (h.geste !== undefined && h.geste < GESTE.duree) {   // la note part : la main droite quitte les cordes et se tend vers la cible
    const g = h.geste < GESTE.monte ? doux(h.geste / GESTE.monte) : 1 - doux((h.geste - GESTE.tient) / (GESTE.duree - GESTE.tient));
    const soin = h.dernier === 'soin', S = posM(OS.RightArm), tendu = S.clone().add(soin ? new THREE.Vector3(-0.12, 0.44, 0.08) : new THREE.Vector3(-0.2, 0.17, 0.24));   // le bras part grand : sur le côté, vers le haut et vers la cible (le soin : la main vers le ciel)
    cibleR = cibleR.lerp(tendu, g);
    FdF = Fd.clone().lerp(soin ? new THREE.Vector3(-0.15, 1, 0.12).normalize() : new THREE.Vector3(-0.35, 0.75, 0.55).normalize(), g).normalize();
    PdF = Pd.clone().lerp(new THREE.Vector3(-0.15, -0.25, 1).normalize(), g); PdF.sub(FdF.clone().multiplyScalar(PdF.dot(FdF))).normalize();
    if (h.geste > 0.05 && !h.eclair) { h.eclair = true; eclairMain(); }
  }
  const poleR = new THREE.Vector3(-0.6, 0.5, 0.2).lerp(new THREE.Vector3(-0.7, -0.6, -0.3), clamp(r.k * 1.2, 0, 1));
  guider(OS.RightArm, OS.RightForeArm, OS.RightHand, cibleR, poleR, r.wR);
  orienter(OS.RightHand, FdF, PdF, MAIN.paumeD, r.wR * r.sR);
  guider(OS.LeftArm, OS.LeftForeArm, OS.LeftHand, poignetG, new THREE.Vector3(0.7, -0.6, -0.2), r.wL);
  orienter(OS.LeftHand, Fg, Pg, MAIN.paumeG, r.wL);
}
/* tourner la main : ses doigts (l'axe y de l'os) vers F, sa paume vers P (repère du modèle) */
const GESTE = { monte: 0.07, tient: 0.2, duree: 0.38 };   // (« et hop » : très vite)
/* l'éclair sur la main quand elle claque vers la cible */
const eclairs = [];
function eclairMain() {
  const q = h.dernier || 'glace', v = new THREE.Vector3(); OS.RightHand.getWorldPosition(v);
  const jeu = { x: v.x, y: -v.y, z: v.z / ZS };
  const sp = sprite(T_LUEUR[q], 0.3, true); sp.position.copy(G(jeu.x, jeu.y, jeu.z)); monde.add(sp);
  const l = prendre(SORTS[q].main, 22, 4); if (l) l.position.copy(G(jeu.x, jeu.y, jeu.z));
  eclairs.push({ sp, l, t: 0 });
}
function avancerEclairs(dt) {
  for (let i = eclairs.length - 1; i >= 0; i--) {
    const e = eclairs[i]; e.t += dt; const u = e.t / 0.28;
    if (u >= 1) { monde.remove(e.sp); e.sp.material.dispose(); rendreL(e.l); eclairs.splice(i, 1); continue; }
    const k = 0.3 + 1.1 * Math.sin(Math.min(1, u * 2.2) * Math.PI / 2); e.sp.scale.set(k, k, 1); e.sp.material.opacity = 1 - u * u; if (e.l) e.l.intensity = 22 * (1 - u);
  }
}
const MAIN = { paume: 0.075, paumeG: new THREE.Vector3(1, 0, 0), paumeD: new THREE.Vector3(-1, 0, 0) };   // (au repos les paumes regardent les cuisses : +x de l'os à gauche, -x à droite)
function orienter(os, F, P, paumeLocale, poids) {
  if (poids <= 0.001) return;
  const fl = new THREE.Vector3(0, 1, 0), pl = paumeLocale, tl = new THREE.Vector3().crossVectors(fl, pl);
  const T = new THREE.Vector3().crossVectors(F, P);
  const Mc = new THREE.Matrix4().makeBasis(F, P, T), Ml = new THREE.Matrix4().makeBasis(fl, pl, tl);
  const q = new THREE.Quaternion().setFromRotationMatrix(Mc.multiply(Ml.transpose()));
  poserQuatM(os, quatM(os).slerp(q, poids));
}
/* le Sage et l'Alchimiste : leur modèle (pas de luth) ; le bâton du Sage (Meshy ne garde pas ce qu'on tient : il est fait ici, dans sa main droite) */
const MG = { halo: null, rune: null, baton: null };
function preparerMage(m) {
  MOD = m; m.updateMatrixWorld(true);
  for (const n of ['Spine', 'RightArm', 'RightForeArm', 'RightHand', 'LeftArm', 'LeftForeArm', 'LeftHand', 'Head']) OS[n] = m.getObjectByName(n);
  if (MAGE === 'sage' && OS.RightHand) {   // (en centimètres, comme la dague du Pisteur : le long de l'axe de la main, la pierre en haut)
    const g = new THREE.Group(), bois = new THREE.MeshStandardMaterial({ color: 0x6b4526, roughness: 0.85 }), or = new THREE.MeshStandardMaterial({ color: 0xd4a84a, metalness: 0.7, roughness: 0.35 }),
      pierre = new THREE.MeshStandardMaterial({ color: 0xbfeaff, emissive: 0x58c8ff, emissiveIntensity: 1.6, roughness: 0.2 });
    const tige = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.3, 130, 8), bois); tige.rotation.x = Math.PI / 2; tige.position.z = 15;
    const bague = new THREE.Mesh(new THREE.CylinderGeometry(1.8, 1.8, 4, 10), or); bague.rotation.x = Math.PI / 2; bague.position.z = 80;
    const cristal = new THREE.Mesh(new THREE.OctahedronGeometry(4.2, 0), pierre); cristal.scale.set(1, 1, 1.7); cristal.position.z = 89;
    g.add(tige, bague, cristal); g.position.set(-1.5, 8, 0); g.traverse(o => { if (o.isMesh) o.castShadow = false; }); OS.RightHand.add(g); MG.baton = g; MG.pierre = cristal;
  }
  MG.halo = sprite(T_LUEUR.glace, 0.5, true); MG.halo.material.opacity = 0; MG.halo.renderOrder = 4; monde.add(MG.halo);
  if (MAGE === 'sage') {   // la rune de feu qui se dessine pendant les 3 s (elle sert de barre de chargement), face à la caméra, devant lui
    MG.rune = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ uniforms: { map: { value: MAGES.feu.tex }, k: { value: 0 }, op: { value: 1 } }, transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending,
      vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'uniform sampler2D map; uniform float k; uniform float op; varying vec2 vUv; void main() { vec2 d = vUv - 0.5; float a = fract(atan(d.x, d.y) / 6.2832 + 1.0); vec4 c = texture2D(map, vUv); float bord = smoothstep(k, k - 0.04, a); gl_FragColor = vec4(c.rgb * c.a * bord * op * (1.0 + 2.5 * smoothstep(k - 0.06, k, a) * step(a, k)), 1.0); }' }));
    MG.rune.material.uniforms.op.value = 0; MG.rune.renderOrder = 6;   // (toujours dessinée, éteinte quand elle ne sert pas : son programme de dessin est prêt dès le début, pas d'à-coup au premier sort de feu) MG.rune.frustumCulled = false; scene.add(MG.rune);
  }
}
const _mv = new THREE.Vector3();
function mainPosJeu() { if (MG.pierre) MG.pierre.getWorldPosition(_mv); else OS.RightHand.getWorldPosition(_mv); return { x: _mv.x, y: -_mv.y, z: _mv.z / ZS }; }   // (la pierre du bâton, ou la main : là où naît le sort)
function chargeMage(dt, q, k) {   // pendant qu'on lance : la lueur dans la main (ou la pierre) qui grossit ; pour le feu du Sage, la rune qui se dessine
  const d = mainPosJeu(), coul = q === 'feu' ? 'feu' : q === 'soin' ? 'soin' : 'glace';
  if (MG.halo.material.map !== T_LUEUR[coul]) MG.halo.material.map = T_LUEUR[coul];
  MG.halo.position.copy(G(d.x, d.y, d.z)); const t = 0.35 + 0.65 * k; MG.halo.scale.set(t, t, 1); MG.halo.material.opacity = 0.9 * Math.min(1, k * 3);
  if (MG.rune) { const on = q === 'feu'; MG.rune.material.uniforms.op.value = on ? 1 : 0;
    if (on) { MG.rune.position.copy(G(h.x + Math.cos(h.a) * 0.75, h.y + Math.sin(h.a) * 0.75, 1.35)); MG.rune.quaternion.copy(cam.quaternion); MG.rune.scale.setScalar(1.15); MG.rune.material.uniforms.k.value = k; } }
  return d;
}
function finChargeMage() { if (MG.halo) MG.halo.material.opacity = 0; if (MG.rune) MG.rune.material.uniforms.op.value = 0; }
function bouchePosJeu(devant) {   // le trou de la caisse (ou un peu devant), en coordonnées du jeu (x, y, z)
  const v = LU.centre.clone().addScaledVector(LU.face, 0.03 + (devant || 0)).applyMatrix4(LUTH.matrixWorld);
  return { x: v.x, y: -v.y, z: v.z / ZS };
}

/* ---------- le sort : une note qui vole vers l'armure, une vraie lumière qui éclaire au passage ---------- */
const tirs = [], eclats = [], notes = [];
let lumCharge = null;
function annulerSort() {
  if (sortSuivant) { sortSuivant = null; marquerSuivant(); }   // (le sort coupé emporte celui qui attendait)
  if (h.sort) { LANCE.issue = 'coupe'; if (NUIT) son('coupe'); }
  h.sort = null; h.sortT = 0; rendreL(lumCharge); lumCharge = null; h.garde = 0; h.geste = undefined;
  if (MAGE) { if (h.mg) h.mg.coupe = true; finChargeMage(); }
  if (h.luth === 'main') { h.luth = 'range'; h.tl = 0; }
  else if (h.luth === 'sort') { const k = reglagesLuth().k; h.luth = 'range'; h.tl = clamp(0.15 + 0.4 * (1 - k), 0, 0.55); }
}
/* LE SORT EN ATTENTE (9 déc., 10 h 46, Romain : « quand on appuie plein de fois sur un sort, […] comme dans World of Warcraft, ça le lance
   automatiquement le prochain. […] si par exemple on appuie sur flamme puis soin, bah, ça va lancer la flamme et après ça va lancer le soin.
   Mais on peut pas enregistrer plus de un sort ») : toucher un sort pendant qu'un autre se lance le met en attente — UN SEUL, le dernier
   touché ; il part tout seul dès que le premier est parti. Son bouton le montre (cerclé de jaune). Si le sort en cours est coupé (on
   bouge, on saute, un gros coup), celui qui attendait est oublié aussi. */
let sortSuivant = null;
function marquerSuivant() { for (const q in LANCE.bouton) { const b = $(LANCE.bouton[q]); if (b) b.classList.toggle('suivant', q === sortSuivant); } }
function lancer(q) {
  if (PIST || h.saut || h.proj || h.terre > 0 || h.etourdi > 0 || (P2.actif && (P2.code.ouvert || P2.fini || P2.pause))) return;
  if (h.sort) { sortSuivant = q; marquerSuivant(); return; }   // (un sort se lance déjà : celui-ci attend son tour)
  if (sortSuivant) { sortSuivant = null; marquerSuivant(); }
  h.sort = q; h.sortT = 0; h.sortD = DUREE[q];
  if (MAGE) h.mg = { q, w: h.mg && h.mg.q === q ? h.mg.w : 0, apres: 0, coupe: false };   // (son geste commence)
  if (NUIT) son('charge', { q, d: DUREE[q] });
  if (h.luth === 'dos') { h.luth = 'sort'; h.tl = 0; }
  else if (h.luth === 'range') { const k = reglagesLuth().k; h.luth = 'sort'; h.tl = 0.25 + 0.4 * k; }
}
/* des lumières toujours là (éteintes) : en ajouter une en plein jeu ferait recalculer tous les dessins (un à-coup) */
const reserve = [];
for (let i = 0; i < 4; i++) { const l = PIST ? lampeS(0xffffff, 0, 7, 1.6) : new THREE.PointLight(0xffffff, 0, 7, 1.6); l.libre = true; if (!PIST) monde.add(l); reserve.push(l); }   // (dans la salle du Pisteur : des lampes « légères », voir LAMPES)   // (4 et pas 5 : chaque lumière, même éteinte, coûte à chaque point du héros et de l'armure)
function prendre(coul, I, dist) { const l = reserve.find(r => r.libre); if (!l) return null; l.libre = false; l.color.setHex(coul); l.intensity = I; l.distance = dist; return l; }
function rendreL(l) { if (l) { l.intensity = 0; l.libre = true; } }
function partir(q, d) {
  const S = SORTS[q], feu = q === 'feu', gr = new THREE.Group(), main = d ? G(d.x, d.y, d.z) : G(h.x + Math.cos(h.a) * 0.4, h.y + Math.sin(h.a) * 0.4, 1.1);
  gr.position.copy(main); monde.add(gr);
  const halo = sprite(T_LUEUR[q], 1.1, true); halo.material.opacity = 0.45; halo.renderOrder = 3; gr.add(halo);
  /* la note : sa tête ronde posée pile sur la ligne du milieu de la portée (le centre du dessin, c'est la tête) ; toujours dessinée par-dessus les lignes */
  const Mg = MAGES && MAGES[q], n = sprite(Mg ? Mg.tex : NOTE_SORT[q], (Mg ? Mg.taille : S.taille) * (NUIT && OR.bonus > 0 ? 1.4 : 1), false); if (!Mg) n.center.set(46 / 128, 1 - 94 / 128); n.renderOrder = 4; gr.add(n);
  if (Mg && Mg.flamme) { for (let i = 0; i < 2; i++) { const f = sprite(texFlamme, 0.32 - i * 0.08, true); f.center.set(0.5, 0.05); f.position.z = 0.28; f.renderOrder = 5; gr.add(f); } }   // (le Molotov : une flamme au-dessus de la fiole)   // (l'orbe : les sorts frappent deux fois plus fort, la note est plus grosse)
  if (NUIT && OR.bonus > 0) { halo.material.color.setHex(ORBE.coul[OR.bonusQ]); halo.scale.set(2.2, 2.2, 1); halo.material.opacity = 0.75; }
  // la traînée : cinq lignes de partition qui ondulent derrière la note, toujours tournées vers la caméra
  const N = 30, geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 2 * 3), 3));
  geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(N * 2 * 3), 3));
  const uv = new Float32Array(N * 2 * 2); for (let i = 0; i < N; i++) { uv[i * 4] = i / (N - 1) * 3; uv[i * 4 + 1] = 0; uv[i * 4 + 2] = i / (N - 1) * 3; uv[i * 4 + 3] = 1; }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  const idx = []; for (let i = 0; i < N - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } geo.setIndex(idx);
  const ruban = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: Mg ? TRAINEE_M[q] : PORTEE[q], vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false }));
  ruban.frustumCulled = false; ruban.visible = false; ruban.renderOrder = 2; scene.add(ruban);
  const l = prendre(S.lum, S.I, S.dist); if (l) l.position.copy(main);
  const sol = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: T_LUEUR[q], transparent: true, opacity: 0.45, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })); monde.add(sol);   // (à plat sur le sol)
  tirs.push({ gr, n, l, sol, feu, q, ruban, hist: [], N, mage: Mg || null, large: Mg ? Mg.large : 0.5, ondule: Mg ? Mg.ondule : 1, x: main.x, y: -main.y, z: d ? d.z : 1.1, t: 0, petite: 0, goutte: 0.05 , cible: NUIT && REP.cible && REP.cible.etat !== 'mort' ? REP.cible : null });
  return tirs[tirs.length - 1];   // (9 déc. : le sort qui vient de partir — celui qui le lance y accroche le son de son vol, coupé à l'arrivée)
}
function avancerTirs(dt) {
  for (let i = tirs.length - 1; i >= 0; i--) {
    const s = tirs[i], S = SORTS[s.q]; s.t += dt; if (s.cible && s.cible.etat === 'mort') s.cible = null;   // (son réparateur est déjà cassé : la note continue vers l'armure)
    const C = s.cible, dx = (C ? C.x : ARM.x) - s.x, dy = (C ? C.y : ARM.y + ARM.dy) - s.y, dd = Math.hypot(dx, dy), v = S.v * (NUIT ? 1.6 : 1), surPlace = NUIT && s.y > 1.5, zc = C ? C.z + 1.0 : surPlace ? 1.5 : ARM.zc;   // (la nuit, l'armure est plus loin : les notes vont plus vite ; elles traversent la place à hauteur d'homme — un cristal les arrête — et ne montent qu'au pied des marches)
    if (dd < 0.5) { if (C) { son('impact', { q: s.q, sur: 'armure' }); casserReparateur(C); sonReaction('enerve', { fort: true }); } else if (NUIT) toucheArmure(s); rendreL(s.l); boum(s); monde.remove(s.gr); monde.remove(s.sol); scene.remove(s.ruban); s.ruban.geometry.dispose(); s.ruban.material.dispose(); sonVolFin(s.vol); tirs.splice(i, 1); continue; }
    const xa = s.x, ya = s.y, za = s.z; s.x += dx / dd * v * dt; s.y += dy / dd * v * dt; s.z += (zc - s.z) * Math.min(1, dt * (C ? 4 : NUIT && !surPlace ? 3.5 : 2));
    // LES CRISTAUX ARRÊTENT LES SORTS (Romain, 5 déc., 16 h ; comme les colonnes du § 18.14) : la note éclate contre le cristal, y laisse un moment sa
    // lueur de feu ou de givre, et ne touche ni l'armure ni le réparateur caché derrière — il faut se décaler ou s'avancer pour tirer.
    const mur = NUIT ? cristalSurLeChemin(xa, ya, s.x, s.y) : null;
    if (mur) { s.x = mur.x; s.y = mur.y; s.z = Math.min(s.z, CR.haut * 0.8);
      const tache = sprite(T_LUEUR[s.q], 1, true); tache.position.copy(G(s.x, s.y, s.z)); tache.renderOrder = 5; monde.add(tache); eclats.push({ sp: tache, vx: 0, vy: 0, vz: 0, vie: 1.6, t: 0, s0: s.feu ? 1.9 : 1.3 });
      REP.arretes = (REP.arretes || 0) + 1; son('impact', { q: s.q, sur: 'cristal' }); sonReaction('moque', { chance: 0.5, pause: 6 }); rendreL(s.l); boum(s); monde.remove(s.gr); monde.remove(s.sol); scene.remove(s.ruban); s.ruban.geometry.dispose(); s.ruban.material.dispose(); sonVolFin(s.vol); tirs.splice(i, 1); continue; }
    if (s.vol) sonVolNiveau(s.vol, Math.max(0.2, 1 - Math.hypot(s.x - h.x, s.y - h.y) / 28));   // (9 déc., 10 h 43, Romain : « plus il s'éloigne, plus le son est baissé » : le son de son vol baisse avec la distance au héros — entier dans sa main, à moitié à 14 m, au cinquième à 22 m et au-delà)
    s.gr.position.copy(G(s.x, s.y, s.z)); if (s.l) s.l.position.copy(s.gr.position); s.n.material.rotation = s.mage ? (s.mage.file ? angleEcran(xa, ya, za, s.gr.position) : s.t * s.mage.tourne) : Math.sin(s.t * 8) * 0.2;
    ruban(s);
    s.petite -= dt; if (!s.mage && s.petite <= 0 && s.hist.length > 6) { s.petite = 0.06; notePortee(s); }
    if (s.q === 'acide') { s.goutte -= dt; if (s.goutte <= 0) { s.goutte = 0.05 + Math.random() * 0.05; goutte(s.x + (Math.random() - 0.5) * 0.2, s.y + (Math.random() - 0.5) * 0.15, s.z - 0.15); } }
    s.sol.position.copy(G(s.x, s.y, 0.02)); s.sol.scale.set(S.sol, S.sol, 1);
    if (Math.random() < dt * 40) etincelle(s.x, s.y, s.z, s.q);
  }
}
const _ea = new THREE.Vector3(), _eb = new THREE.Vector3();
function angleEcran(xa, ya, za, p) { _ea.copy(G(xa, ya, za)).project(cam); _eb.copy(p).project(cam); return Math.atan2(_eb.y - _ea.y, (_eb.x - _ea.x) * cam.aspect); }   // (l'éclat de glace pointe là où il file, à l'écran)
/* la traînée de portée : les dernières positions de la note, un ruban de 5 lignes, penché vers la caméra ; elle part pile de la tête de la note */
const _dirCam = new THREE.Vector3();
function ruban(s) {
  const p = new THREE.Vector3(); s.gr.getWorldPosition(p);
  if (s.hist.length < 2 || s.hist[1].distanceTo(p) > 0.04) { s.hist.unshift(p); if (s.hist.length > s.N) s.hist.pop(); } else s.hist[0].copy(p);   // (le premier point suit toujours la note)
  const H = s.hist, n = H.length; if (n < 3) return;
  cam.getWorldDirection(_dirCam);
  const pos = s.ruban.geometry.attributes.position, col = s.ruban.geometry.attributes.color, w = s.large || 0.5;
  for (let i = 0; i < s.N; i++) {
    const k = Math.min(i, n - 1), a = H[Math.max(0, k - 1)], b = H[Math.min(n - 1, k + 1)];
    const d = a.clone().sub(b); if (d.lengthSq() < 1e-8) d.set(1, 0, 0); d.normalize();
    const o = new THREE.Vector3().crossVectors(d, _dirCam).normalize();
    const vague = 0.09 * (s.ondule ?? 1) * Math.sin(s.t * 10 - i * 0.45) * Math.min(1, i / 5);   // (pas de vague contre la note : elle reste dans l'axe)
    const c = H[k].clone().addScaledVector(o, vague);
    const e = (i >= n - 1 ? 0 : 1) * Math.pow(1 - i / (s.N - 1), 1.2) * Math.min(1, 0.35 + i / 3);
    pos.setXYZ(i * 2, c.x + o.x * w / 2, c.y + o.y * w / 2, c.z + o.z * w / 2);
    pos.setXYZ(i * 2 + 1, c.x - o.x * w / 2, c.y - o.y * w / 2, c.z - o.z * w / 2);
    col.setXYZ(i * 2, e, e, e); col.setXYZ(i * 2 + 1, e, e, e);
  }
  pos.needsUpdate = true; col.needsUpdate = true; s.ruban.visible = true;
}
/* des petites notes posées sur la portée, qui restent derrière et s'éteignent (et des flocons pour la glace) */
function notePortee(s) {
  const H = s.hist, k = 2 + Math.floor(Math.random() * Math.min(8, H.length - 3)); const a = H[k - 1], b = H[k + 1];
  const d = a.clone().sub(b).normalize(); cam.getWorldDirection(_dirCam); const o = new THREE.Vector3().crossVectors(d, _dirCam).normalize();
  const ligne = (Math.floor(Math.random() * 5) - 2) * 0.1, w = H[k].clone().addScaledVector(o, ligne);
  const jeu = { x: w.x, y: -w.y, z: w.z / ZS };
  const sp = sprite(PETITES[s.q][Math.random() < 0.5 ? 0 : 1], 0.2 + Math.random() * 0.06, true); sp.position.copy(G(jeu.x, jeu.y, jeu.z)); monde.add(sp);
  notes.push({ sp, x: jeu.x, y: jeu.y, z: jeu.z, vx: 0, vy: 0, vz: 0.15, t: 0, vie: 0.6 });
  if (s.q === 'glace' && Math.random() < 0.6) {
    const f = sprite(texFlocon, 0.13 + Math.random() * 0.08, true); const j2 = { x: jeu.x + (Math.random() - 0.5) * 0.4, y: jeu.y + (Math.random() - 0.5) * 0.3, z: jeu.z + (Math.random() - 0.5) * 0.3 };
    f.position.copy(G(j2.x, j2.y, j2.z)); monde.add(f); notes.push({ sp: f, ...j2, vx: 0, vy: 0, vz: -0.2, t: 0, vie: 0.7, tourne: (Math.random() - 0.5) * 4 });
  }
}
function etincelle(x, y, z, q, v) {
  const feu = q === 'feu', s0 = feu ? 0.3 : q === 'acide' ? 0.16 : 0.18;
  const sp = sprite(feu ? texFlamme : T_LUEUR[q], s0, true); sp.position.copy(G(x, y, z)); monde.add(sp);
  const a = Math.random() * 6.28, s = (v || 0.6) * Math.random();
  eclats.push({ sp, vx: Math.cos(a) * s, vy: Math.sin(a) * s, vz: feu ? 1 + Math.random() : Math.random() * 0.5 - 0.2, vie: 0.5 + Math.random() * 0.4, t: 0, s0 });
}
function boum(s) {
  const S = SORTS[s.q], l = prendre(S.boum, s.feu ? 60 : 30, 8); if (l) { l.position.copy(G(s.x, s.y, s.z)); eclats.push({ lum: l, t: 0, vie: 0.45, I: l.intensity }); }
  for (let i = 0; i < (s.feu ? 26 : 16); i++) etincelle(s.x, s.y, s.z, s.q, 3);
  if (s.q === 'acide') for (let i = 0; i < 14; i++) { const a = Math.random() * 6.28, r = 1 + Math.random() * 2; goutte(s.x, s.y, s.z, Math.cos(a) * r, Math.sin(a) * r, 1 + Math.random() * 2); }   // (l'acide éclabousse)
}
/* l'acide : des gouttes qui tombent de la note, et qui gresillent en touchant le sol (une petite fumée, une flaque qui s'éteint) */
const gouttes = [];
function goutte(x, y, z, vx, vy, vz) {
  const sp = sprite(texGoutte, 0.13 + Math.random() * 0.05, false); sp.renderOrder = 3; sp.position.copy(G(x, y, z)); monde.add(sp);
  gouttes.push({ sp, x, y, z, vx: vx || 0, vy: vy || 0, vz: vz || -0.5, t: 0 });
}
function avancerGouttes(dt) {
  for (let i = gouttes.length - 1; i >= 0; i--) {
    const g = gouttes[i]; g.t += dt;
    if (g.sp) {
      g.vz -= 9 * dt; g.x += g.vx * dt; g.y += g.vy * dt; g.z += g.vz * dt; g.sp.position.copy(G(g.x, g.y, g.z));
      if (g.z <= 0.03) { monde.remove(g.sp); g.sp.material.dispose(); g.sp = null; g.t = 0; gresille(g); }
      continue;
    }
    const u = g.t / g.vie; if (u >= 1) { if (g.flaque) { monde.remove(g.flaque); g.flaque.material.dispose(); } gouttes.splice(i, 1); continue; }
    if (g.flaque) { g.flaque.material.opacity = 0.75 * (1 - u); const k = g.r0 * (1 + 0.3 * u); g.flaque.scale.set(k, k * 0.8, 1); }
  }
}
function gresille(g) {
  const f = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: T_LUEUR.acide, transparent: true, opacity: 0.75, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }));
  f.position.copy(G(g.x, g.y, 0.015)); monde.add(f); g.flaque = f; g.r0 = 0.22 + Math.random() * 0.12; g.vie = 0.9; gouttes.push(g);
  for (let k = 0; k < 2; k++) {   // la fumée qui monte en tournant, et de toutes petites bulles qui sautent
    const sp = sprite(T_LUEUR.fumee, 0.18, false); sp.position.copy(G(g.x, g.y, 0.08)); monde.add(sp);
    eclats.push({ sp, vx: (Math.random() - 0.5) * 0.3, vy: (Math.random() - 0.5) * 0.2, vz: 0.6 + Math.random() * 0.5, vie: 0.55 + Math.random() * 0.3, t: 0, s0: 0.22, grossit: 1 });
  }
  for (let k = 0; k < 3; k++) { const sp = sprite(T_LUEUR.acide, 0.06, true); sp.position.copy(G(g.x, g.y, 0.05)); monde.add(sp); const a = Math.random() * 6.28; eclats.push({ sp, vx: Math.cos(a) * 0.7, vy: Math.sin(a) * 0.5, vz: 0.8 + Math.random(), vie: 0.25 + Math.random() * 0.15, t: 0, s0: 0.07 }); }
}
function petiteNote(q) {
  if (!LUTH) return; const d = bouchePosJeu();
  const sp = sprite(texNote(SORTS[q].petite, Math.random() < 0.5), 0.2, false); sp.position.copy(G(d.x, d.y, d.z)); monde.add(sp);
  notes.push({ sp, x: d.x, y: d.y, z: d.z, vx: (Math.random() - 0.5) * 0.5, vy: (Math.random() - 0.5) * 0.3, t: 0 });
}
const marquesSol = [];   // (la rune du Sage quand il retombe)
function avancerNotes(dt) {
  for (let i = marquesSol.length - 1; i >= 0; i--) { const M = marquesSol[i]; M.t += dt; const u = M.t / M.vie;
    if (u >= 1) { monde.remove(M.m); M.m.geometry.dispose(); M.m.material.dispose(); marquesSol.splice(i, 1); continue; }
    const k = 0.5 + 1.1 * doux(Math.min(1, u * 2.2)); M.m.scale.set(k, k * 0.85, 1); M.m.rotation.z = u * 1.2; M.m.material.opacity = 0.9 * Math.min(1, u * 8) * (1 - doux((u - 0.4) / 0.6)); }
  for (let i = notes.length - 1; i >= 0; i--) {
    const n = notes[i], vie = n.vie || 0.9; n.t += dt;
    if (n.t > vie) { monde.remove(n.sp); n.sp.material.dispose(); if (n.halo) { monde.remove(n.halo); n.halo.material.dispose(); } notes.splice(i, 1); continue; }
    if (n.g) n.vz -= n.g * dt;
    if (n.suit) { n.ox += n.vx * dt; n.oy += n.vy * dt; n.z += n.vz * dt; n.x = h.x + n.ox; n.y = h.y + n.oy; }
    else { n.x += n.vx * dt; n.y += n.vy * dt; n.z += (n.vz !== undefined ? n.vz : 0.9) * dt; }
    n.sp.position.copy(G(n.x, n.y, n.z));
    if (n.bulle) {   // la bulle : elle ondule en montant, grossit un peu, puis éclate (elle gonfle d'un coup et disparaît)
      const u = n.t / vie, pop = doux((u - 0.82) / 0.18), k = n.s0 * (1 + 0.25 * u + 0.6 * pop);
      if (n.suit) { n.x += Math.sin(n.t * 7 + n.ph) * 0.18; n.sp.position.copy(G(n.x, n.y, n.z)); }
      n.sp.scale.set(k * (1 + 0.06 * Math.sin(n.t * 11 + n.ph)), k * (1 - 0.06 * Math.sin(n.t * 11 + n.ph)), 1); n.sp.material.opacity = Math.min(1, u * 6) * (1 - pop); continue;
    }
    if (n.halo) {   // elles s'allument, scintillent, puis s'éteignent
      const u = n.t / vie, a = Math.sin(Math.PI * u), k = n.s0 * (0.85 + 0.2 * Math.sin(n.t * 13 + n.ph));
      n.sp.material.opacity = Math.min(1, a * 1.6); n.sp.scale.set(k, k, 1); n.halo.position.copy(n.sp.position); n.halo.material.opacity = 0.9 * a * (0.7 + 0.3 * Math.sin(n.t * 17 + n.ph)); n.halo.scale.set(k * 2.1, k * 2.1, 1);
      n.sp.material.rotation = Math.sin(n.t * 4 + n.ph) * 0.25; continue;
    }
    n.sp.material.opacity = 1 - n.t / vie;
    n.sp.material.rotation = n.fixe ? 0 : n.tourne ? n.sp.material.rotation + n.tourne * dt : Math.sin(n.t * 9) * 0.3;
  }
}
/* ---------- le soin : il gratte 2 s, puis des notes vert doux s'allument tout autour de lui et montent en brillant ---------- */
const soins = [];
function soigner() {
  if (NUIT) soignerHeros(50);   // (§ 18.14 : le soin rend 50 points)
  const l = prendre(0x8dffb0, 0, 4.5);
  const anneau = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: T_LUEUR.soin, transparent: true, opacity: 0.7, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })); monde.add(anneau);
  const aura = sprite(T_LUEUR.soin, 2.4, true); aura.material.opacity = 0; monde.add(aura);   // (une lueur verte tout autour de lui)
  const marque = MAGE === 'sage' ? runeSol(FX_HEROS.runeSoin, 0.7) : null;   // (le Sage : sa rune de soin s'allume sous ses pieds et tourne)
  soins.push({ l, anneau, aura, marque, t: 0, nb: 0 });
}
function runeSol(tex, op) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: op, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })); m.position.copy(G(h.x, h.y, 0.03)); monde.add(m); return m; }
function particuleSoin() {   // (une par héros : la note du Barde, l'étincelle du Sage, la bulle de l'Alchimiste)
  if (MAGE === 'sage') {   // des étincelles vertes qui montent en tournant autour de lui
    const a = Math.random() * 6.28, r = 0.45 + Math.random() * 0.4, s0 = 0.16 + Math.random() * 0.1, sp = sprite(FX_HEROS.etSoin, s0, true), halo = sprite(T_LUEUR.soin, s0 * 1.6, true);
    sp.renderOrder = 4; halo.renderOrder = 3; monde.add(halo, sp);
    notes.push({ sp, halo, s0, suit: true, ox: Math.cos(a) * r, oy: Math.sin(a) * r * 0.8, z: 0.05 + Math.random() * 0.5, vx: -Math.sin(a) * 0.9, vy: Math.cos(a) * 0.7, vz: 0.9 + Math.random() * 0.5, t: 0, vie: 1.1 + Math.random() * 0.4, ph: Math.random() * 6 });
    return;
  }
  if (MAGE === 'alchimiste') {   // des bulles de potion verte qui montent en ondulant, puis éclatent
    const a = Math.random() * 6.28, r = 0.3 + Math.random() * 0.55, s0 = 0.14 + Math.random() * 0.14, sp = sprite(FX_HEROS.bulleSoin, s0, false); sp.renderOrder = 4; monde.add(sp);
    notes.push({ sp, s0, bulle: true, suit: true, ox: Math.cos(a) * r, oy: Math.sin(a) * r * 0.8, z: 0.1 + Math.random() * 0.9, vx: 0, vy: 0, vz: 0.5 + Math.random() * 0.4, t: 0, vie: 0.9 + Math.random() * 0.6, ph: Math.random() * 6 });
    return;
  }
  noteSoin();
}
function noteSoin() {
  const a = Math.random() * 6.28, r = 0.4 + Math.random() * 0.6, ox = Math.cos(a) * r, oy = Math.sin(a) * r * 0.8, z = 0.1 + Math.random() * 1.7;
  const s0 = 0.3 + Math.random() * 0.16, sp = sprite(NOTE_SORT.soin, s0, false), halo = sprite(T_LUEUR.soin, s0 * 1.6, true);
  sp.renderOrder = 4; halo.renderOrder = 3; monde.add(halo, sp);
  notes.push({ sp, halo, s0, suit: true, ox, oy, z, vx: -Math.sin(a) * 0.25, vy: Math.cos(a) * 0.2, vz: 0.35 + Math.random() * 0.2, t: 0, vie: 1.1 + Math.random() * 0.4, ph: Math.random() * 6 });
}
function avancerSoins(dt) {
  for (let i = soins.length - 1; i >= 0; i--) {
    const s = soins[i]; s.t += dt;
    while (s.nb < 24 && s.t > s.nb * 0.04) { s.nb++; particuleSoin(); }
    const u = Math.min(1, s.t / 0.9);
    s.anneau.position.copy(G(h.x, h.y, 0.02)); const k = 0.8 + 2.2 * Math.sqrt(u); s.anneau.scale.set(k, k * 0.85, 1); s.anneau.material.opacity = 0.7 * (1 - u);
    if (s.l) { s.l.position.copy(G(h.x, h.y, 1.1)); s.l.intensity = 20 * Math.sin(Math.PI * Math.min(1, s.t / 1.5)); }
    s.aura.position.copy(G(h.x, h.y, 0.9)); s.aura.material.opacity = 0.55 * Math.sin(Math.PI * Math.min(1, s.t / 1.5));
    if (s.marque) { s.marque.position.copy(G(h.x, h.y, 0.03)); const km = 1.2 + 0.9 * doux(Math.min(1, s.t / 0.5)); s.marque.scale.set(km, km * 0.85, 1); s.marque.rotation.z = -s.t * 1.4; s.marque.material.opacity = 0.85 * Math.min(1, s.t / 0.2) * (1 - doux((s.t - 1.0) / 0.5)); }
    if (s.t > 1.5) { rendreL(s.l); monde.remove(s.anneau, s.aura); s.anneau.material.dispose(); s.aura.material.dispose(); if (s.marque) { monde.remove(s.marque); s.marque.geometry.dispose(); s.marque.material.dispose(); } soins.splice(i, 1); }
  }
}
/* ================= LE PISTEUR =================
   Ses gestes viennent du combat du Pisteur (phase 1, Bible § 17) : la dague en trois temps (le coup suivant ne vient que si
   le précédent a touché ; le troisième est plus fort), le coup qui assomme, le saut (par-dessus les murets), l'ombre façon
   Valeera (accroupi, sombre et violet ; dans l'ombre, la dague devient l'embuscade, et frapper fait sortir de l'ombre).
   Un mannequin d'entraînement et deux murets pour essayer. Les moments des films (début, coup, fin) sont mesurés sur les
   mouvements Higgsfield (outils/coups.py). */
const PISTEUR_SAUT = { dist: 3, recharge: 3, vitesse: 1.2, depart: 0.05, air: [0.08, 0.65], sortie: 0.66, fin: 0.8, elan: 2.5, murets: true };   // (Unarmed_Vault : il décolle à 0,08 s du film, retombe à 0,65 ; les pieds montent à 0,86 : il passe un muret)
const COUPS = {   // anim : le mouvement ; a, b : le morceau joué ; impact : le moment du coup (temps du film) ; v : sa vitesse
  d1: { anim: 'd1', a: 0.15, b: 1.05, impact: 0.57, v: 1.5, portee: 1.35 },                          // Right_Hand_Sword_Slash : un revers (la main la plus rapide à 0,57 s)
  d2: { anim: 'd2', a: 0.30, b: 1.25, impact: 0.82, v: 1.5, portee: 1.45 },                          // Thrust_Slash, le début : un grand pas et un coup d'estoc
  d3: { anim: 'd3', a: 0.35, b: 1.55, impact: 1.07, v: 1.4, portee: 1.5, fort: true },               // Charged_Upward_Slash : l'élan, puis un grand coup de bas en haut
  embuscade: { anim: 'd3', a: 0.45, b: 1.55, impact: 1.07, v: 1.7, portee: 1.6, fort: true, ombre: true },
  assomme: { anim: 'assomme', a: 0.10, b: 1.25, impact: 0.58, v: 1.4, portee: 1.5, assomme: true }, // Spartan_Kick : un coup de pied haut (le pied monte à 1,07 m)
};
const OMBRE_RECHARGE = 3;   // (Romain : 3 s avant de pouvoir redisparaître)
const MURETS = PIST && !PEINT ? [{ x: 5.4, y: 7.0, lx: 2.6, ly: 0.45 }, { x: 13.0, y: 6.4, lx: 0.45, ly: 2.6 }] : [];   // (dans la salle peinte, les murets sont dans la peinture : leurs cases)
/* l'escalier du mur du bas : le Pisteur descend jusqu'en bas du mur, une marche après l'autre */
function solZ(x, y) {
  if (!(PIST && PEINT)) return 0;
  const E = SJ.salle.escalier; if (x < E.x0 || x > E.x1 || y <= E.haut) return 0;
  const u = clamp((y - E.haut) / (E.bas - E.haut), 0, 1) * E.marches, k = Math.floor(u), f = u - k;
  return E.fond * (k + doux(clamp((f - 0.75) / 0.25, 0, 1))) / E.marches;   // (plat sur chaque marche, puis il descend la suivante)
}
const MANNEQUIN = COMBAT ? { x: -99, y: -99, r: 0 } : PIST && PEINT ? { x: SJ.mannequin.x, y: SJ.mannequin.y, r: 0.35 } : { x: 9, y: 4.9, r: 0.35 };   // (sur le médaillon, au milieu de la salle)
let dagueMain = null, traineeLame = null;
const matsOmbre = [];
function preparerPisteur(m) {
  MOD = m; m.updateMatrixWorld(true);
  for (const n of ['Spine', 'RightArm', 'RightForeArm', 'RightHand', 'LeftArm', 'LeftForeArm', 'LeftHand', 'Head']) OS[n] = m.getObjectByName(n);
  // la dague tirée, dans SA main droite (en centimètres : les os du modèle sont en centimètres)
  const g = new THREE.Group(), acier = new THREE.MeshStandardMaterial({ color: 0xdfe6ee, metalness: 0.85, roughness: 0.25, emissive: 0x223344, emissiveIntensity: 0.3 }), cuir = new THREE.MeshStandardMaterial({ color: 0x4a2c18, roughness: 0.8 }), laiton = new THREE.MeshStandardMaterial({ color: 0xc9a040, metalness: 0.7, roughness: 0.35 });
  const lame = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 2.1, 26, 4, 1), acier); lame.scale.set(1, 1, 0.28); lame.rotation.x = Math.PI / 2; lame.position.z = 17;   // (une lame plate qui s'affine vers la pointe)
  const garde = new THREE.Mesh(new THREE.BoxGeometry(7, 1.4, 1.4), laiton); garde.position.z = 3.8; garde.rotation.z = Math.PI / 2;
  const poignee = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 0.85, 8, 8), cuir); poignee.rotation.x = Math.PI / 2;
  const pommeau = new THREE.Mesh(new THREE.SphereGeometry(1.1, 10, 8), laiton); pommeau.position.z = -4.3;
  g.add(lame, garde, poignee, pommeau); g.position.set(-1.5, 8, 0); g.visible = false;
  g.traverse(o => { if (o.isMesh) o.castShadow = false; });   // (5 décembre au soir : la dague ne fait plus d'ombre — une lame si fine ne se voyait pas, et son ombre faisait préparer un dessin de plus au premier coup)
  if (OS.RightHand) OS.RightHand.add(g);
  dagueMain = g; g.userData.pointe = new THREE.Vector3(0, 0, 30); g.userData.base = new THREE.Vector3(0, 0, 5);
  // l'ombre : chaque matière a sa jumelle sombre et violette, à moitié transparente
  m.traverse(o => { if (o.isMesh && o.material) { const a = o.material, b = a.clone(); b.color = (b.color || new THREE.Color(1, 1, 1)).clone().multiplyScalar(0.28); b.emissive = new THREE.Color(0x5a2aa8); b.emissiveIntensity = 0.55; b.transparent = true; b.opacity = 0.62; b.forceSinglePass = true; matsOmbre.push({ o, a, b }); } });   // (forceSinglePass, 6 décembre : à moitié transparente et à deux faces, three.js la dessinait DEUX fois — l'envers puis l'endroit —, avec deux matières ; une seule passe : le Pisteur n'est plus dessiné qu'une fois dans l'ombre)
  if (PEINT) { salle.U = salle.eclairage(); for (const e of matsOmbre) { salle.eclairer(e.a, salle.U); salle.eclairer(e.b, salle.U); } for (const mm of [acier, cuir, laiton]) salle.eclairer(mm, salle.U); }   // (les lampes de la salle, légères : voir LAMPES)
}
/* les murets (de vrais volumes 3D : la lumière des brasiers les éclaire, ils cachent le héros) */
function texPierre() {
  return toile(256, 128, x => {
    x.fillStyle = '#7d7468'; x.fillRect(0, 0, 256, 128);
    for (let r = 0; r < 4; r++) for (let c = -1; c < 5; c++) {
      const w = 64, ox = (r % 2) * 32 + c * w, y = r * 32, v = 95 + Math.random() * 40;
      const g = x.createLinearGradient(0, y, 0, y + 32); g.addColorStop(0, `rgb(${v + 22},${v + 18},${v + 10})`); g.addColorStop(1, `rgb(${v - 4},${v - 7},${v - 12})`);
      x.fillStyle = g; x.fillRect(ox + 2, y + 2, w - 4, 28);
      for (let k = 0; k < 18; k++) { x.fillStyle = `rgba(0,0,0,${Math.random() * 0.12})`; x.fillRect(ox + 2 + Math.random() * (w - 6), y + 3 + Math.random() * 24, 3, 2); }
    }
  });
}
if (PIST) {
  const tex = texPierre(); tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  for (const M of MURETS) {
    const hM = 0.62, mat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.92 }), dessus = new THREE.MeshStandardMaterial({ map: tex, color: 0xcfc3ae, roughness: 0.9 });
    const geo = new THREE.BoxGeometry(M.lx, M.ly, hM), mesh = new THREE.Mesh(geo, [mat, mat, mat, mat, dessus, mat]);
    mesh.position.copy(G(M.x, M.y, hM / 2)); mesh.castShadow = true; mesh.receiveShadow = true; monde.add(mesh);
    const uv = geo.attributes.uv, dims = [[M.ly, hM], [M.ly, hM], [M.lx, hM], [M.lx, hM], [M.lx, M.ly], [M.lx, M.ly]];   // (chaque face : sa largeur, sa hauteur ; des pierres de 1,3 × 0,65 pas)
    for (let i = 0; i < uv.count; i++) { const f = dims[Math.floor(i / 4)]; uv.setXY(i, uv.getX(i) * f[0] / 1.3, uv.getY(i) * f[1] / 0.65); }
  }
}
function dansMuret(x, y, r) { r = r || 0.35; if (PIST && PEINT) return SOLM ? solSaute(x, y) : caseDe(GR.muret, x, y) === 1; for (const M of MURETS) if (Math.abs(x - M.x) < M.lx / 2 + r && Math.abs(y - M.y) < M.ly / 2 + r) return true; return false; }
/* le mannequin d'entraînement : un poteau, un corps de paille, une tête de toile, une barre pour les bras */
let mannequin = null;
const mq = { ax: 0, ay: 0, vx: 0, vy: 0, sonne: 0, etoiles: [], eclair: 0 };
if (PIST && !COMBAT) {
  const gr = new THREE.Group(), pivot = new THREE.Group(), bois = new THREE.MeshStandardMaterial({ color: 0x6b4a2b, roughness: 0.85 }), paille = new THREE.MeshStandardMaterial({ color: 0xc9a55a, roughness: 0.95, emissive: 0xffffff, emissiveIntensity: 0 }), toileM = new THREE.MeshStandardMaterial({ color: 0xb89a6a, roughness: 0.95, emissive: 0xffffff, emissiveIntensity: 0 }), corde = new THREE.MeshStandardMaterial({ color: 0x5a3a1c, roughness: 0.9 });
  const cyl = (r1, r2, h, mat, z) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, 14), mat); m.rotation.x = Math.PI / 2; m.position.z = z; m.castShadow = true; return m; };
  gr.add(cyl(0.32, 0.36, 0.08, bois, 0.04));
  pivot.add(cyl(0.05, 0.06, 0.7, bois, 0.4), cyl(0.2, 0.24, 0.66, paille, 0.98), cyl(0.205, 0.205, 0.04, corde, 0.8), cyl(0.205, 0.205, 0.04, corde, 1.16));
  const bras = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.9, 8), bois); bras.rotation.z = Math.PI / 2; bras.position.z = 1.18; bras.castShadow = true; pivot.add(bras);
  const tete = new THREE.Mesh(new THREE.SphereGeometry(0.15, 14, 10), toileM); tete.position.z = 1.45; tete.castShadow = true; pivot.add(tete);
  gr.add(pivot); gr.position.copy(G(MANNEQUIN.x, MANNEQUIN.y, 0)); monde.add(gr);
  mannequin = { gr, pivot, mats: [paille, toileM] };
  if (PEINT) { mannequin.U = salle.eclairage(); gr.traverse(o => { if (o.isMesh) salle.eclairer(o.material, mannequin.U); }); }   // (les lampes de la salle, légères : voir LAMPES)
}
function libreSaut(x, y) { if (PIST && PEINT && SOLM) return (solMarche(x, y) || solSaute(x, y)) && Math.hypot(x - MANNEQUIN.x, y - MANNEQUIN.y) >= MANNEQUIN.r + 0.3;
  return PEINT ? caseDe(GR.libre, x, y) === 1 && !(PIST && Math.hypot(x - MANNEQUIN.x, y - MANNEQUIN.y) < MANNEQUIN.r + 0.3) : libreSans(x, y); }   // (en l'air : on passe par-dessus les murets et les crevasses)
/* frapper : la dague (trois temps), l'embuscade dans l'ombre, le coup qui assomme */
h.rang = 1; h.coup = null; h.tampon = null; h.ombre = false; h.ombreR = 0;
function versMannequin() { const dx = MANNEQUIN.x - h.x, dy = MANNEQUIN.y - h.y; return { d: Math.hypot(dx, dy), a: Math.atan2(dy, dx) }; }
function frapper(quoi) {
  if (!PIST || h.saut) return;
  if (h.coup) { if (h.coup.tc > (h.coup.C.a + h.coup.C.impact) / 2) h.tampon = quoi; return; }   // (un seul appui d'avance, comme Valeera)
  let nom = quoi === 'assomme' ? 'assomme' : h.ombre ? 'embuscade' : 'd' + h.rang;
  const C = COUPS[nom]; if (!actions[C.anim]) return;
  const vm = versMannequin(); if (vm.d < 2.4) h.a = vm.a;   // (tout près du mannequin : il se tourne vers lui)
  h.coup = { nom, C, t: 0, tc: C.a, touche: false, fait: false, elan: vm.d < 2.4 ? Math.max(0, Math.min(0.7, vm.d - 0.95)) : 0, avance: 0 };
  if (dagueMain) dagueMain.visible = nom !== 'assomme';
  if (C.ombre || (h.ombre && nom === 'assomme')) sortirOmbre();   // (frapper fait sortir de l'ombre)
  traineeDebut(nom === 'embuscade' ? 0xb27bff : 0xdff3ff);
}
function annulerCoup() { h.coup = null; h.tampon = null; traineeFin(); }
function poidsCoup() {
  const c = h.coup; if (!c) return 0; const C = c.C;
  return Math.min(doux((c.tc - C.a) / (0.06 * C.v)), 1 - doux((c.tc - (C.b - 0.16 * C.v)) / (0.16 * C.v)));
}
function animerCoups(w) {
  for (const n of ['d1', 'd2', 'd3', 'emb', 'assomme']) {   // (emb : l'embuscade à part, combat 3D)
    const a = actions[n]; if (!a) continue; if (!a.__lance) { a.play(); a.__lance = true; } a.timeScale = 0;
    const actif = h.coup && h.coup.C.anim === n; a.setEffectiveWeight(actif ? w : 0); if (actif) a.time = Math.min(h.coup.tc, a.getClip().duration - 1e-3);
  }
}
function avancerCoup(dt) {
  const c = h.coup; if (!c) return; const C = c.C;
  c.t += dt;
  /* (C.t1 : l'élan joué en C.t1 secondes jusqu'au coup, puis la suite à la vitesse v — le combat 3D : le coup du jeu part 0,08 s
     après l'appui ; sans ça, on coupait l'élan et le geste paraissait petit) */
  c.tc = C.t1 ? (c.t < C.t1 ? C.a + (C.impact - C.a) * c.t / C.t1 : C.impact + (c.t - C.t1) * C.v) : C.a + c.t * C.v;
  if (c.elan > c.avance && c.tc < C.impact) { const pas = Math.min(c.elan - c.avance, dt * 4.5), nx = h.x + Math.cos(h.a) * pas, ny = h.y + Math.sin(h.a) * pas; if (libre(nx, ny)) { h.x = nx; h.y = ny; } c.avance += pas; }   // (le bras entraîne le corps : un pas vers lui)
  if (!c.fait && c.tc >= C.impact) {
    c.fait = true; const vm = versMannequin(), ecart = Math.abs(Math.atan2(Math.sin(vm.a - h.a), Math.cos(vm.a - h.a)));
    c.touche = vm.d <= C.portee && ecart < 1.2;
    if (c.touche) toucherMannequin(C, vm.a);
    if (c.nom.startsWith('d')) h.rang = c.touche ? (h.rang % 3) + 1 : 1;   // (le coup suivant ne vient que si celui-ci a touché)
    if (c.nom === 'embuscade') h.rang = 1;
    majRang();
  }
  if (c.tc >= C.b) { h.coup = null; traineeFin(); h.cacheDague = 0.5; const t = h.tampon; h.tampon = null; if (t) frapper(t); }
}
function majRang() { const r = $('pRang'); if (r) r.textContent = h.ombre ? '' : String(h.rang); const ic = $('pDagueIc'); if (ic) ic.textContent = h.ombre ? '💀' : h.rang === 3 ? '⚔️' : '🗡️'; }
/* le mannequin touché : il bascule, la paille s'éclaire, des éclats ; assommé : des étoiles qui tournent au-dessus de sa tête */
const texEtoile = toile(48, 48, x => { x.translate(24, 24); x.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 8 : 20, a = i * Math.PI / 5 - Math.PI / 2; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.closePath(); x.shadowColor = 'rgba(255,220,80,1)'; x.shadowBlur = 8; x.fillStyle = '#ffe27a'; x.fill(); x.lineWidth = 2; x.strokeStyle = '#a06a10'; x.stroke(); });
function toucherMannequin(C, a) {
  const f = C.fort ? 1.9 : C.assomme ? 1.4 : 1; mq.vx += Math.cos(a) * 2.4 * f; mq.vy += Math.sin(a) * 2.4 * f; mq.eclair = 1;
  const z = 1.05, cx = MANNEQUIN.x - Math.cos(a) * 0.18, cy = MANNEQUIN.y - Math.sin(a) * 0.18;
  for (let i = 0; i < (C.fort ? 22 : 12); i++) { const sp = sprite(C.ombre ? T_LUEUR.violet : T_LUEUR.or, 0.12, true); sp.position.copy(G(cx, cy, z)); monde.add(sp); const b = a + Math.PI + (Math.random() - 0.5) * 2.2, v = 1.5 + Math.random() * 2.5 * f; eclats.push({ sp, vx: Math.cos(b) * v, vy: Math.sin(b) * v, vz: Math.random() * 2 - 0.3, vie: 0.3 + Math.random() * 0.25, t: 0, s0: 0.12 }); }
  const l = prendre(C.ombre ? 0xb070ff : 0xffe0a0, C.fort ? 30 : 16, 4); if (l) { l.position.copy(G(cx, cy, z)); eclats.push({ lum: l, t: 0, vie: 0.25, I: l.intensity }); }
  if (C.assomme) { mq.sonne = 2; if (!mq.etoiles.length) for (let i = 0; i < 3; i++) { const sp = sprite(texEtoile, 0.2, false); sp.renderOrder = 5; monde.add(sp); mq.etoiles.push(sp); } }
  if (C.ombre) for (let i = 0; i < 10; i++) { const sp = sprite(T_LUEUR.violet, 0.4, true); sp.position.copy(G(cx, cy, 0.9 + Math.random() * 0.5)); monde.add(sp); eclats.push({ sp, vx: (Math.random() - 0.5) * 1.5, vy: (Math.random() - 0.5) * 1.5, vz: 0.6 + Math.random(), vie: 0.6, t: 0, s0: 0.4, grossit: 1 }); }
}
function avancerMannequin(dt, t) {
  if (!mannequin) return;
  // un ressort amorti : il bascule sous le coup puis revient
  mq.vx += (-mq.ax * 60 - mq.vx * 7) * dt; mq.vy += (-mq.ay * 60 - mq.vy * 7) * dt; mq.ax += mq.vx * dt; mq.ay += mq.vy * dt;
  const ang = Math.hypot(mq.ax, mq.ay), axe = new THREE.Vector3(-mq.ay, -mq.ax, 0);   // (le monde a y inversé)
  if (ang > 1e-5) mannequin.pivot.quaternion.setFromAxisAngle(axe.normalize(), Math.min(0.6, ang)); else mannequin.pivot.quaternion.identity();
  mq.eclair = Math.max(0, mq.eclair - dt * 5); for (const m of mannequin.mats) m.emissiveIntensity = 0.45 * mq.eclair;
  if (mq.sonne > 0) {
    mq.sonne -= dt; const tete = new THREE.Vector3(0, 0, 1.45).applyQuaternion(mannequin.pivot.quaternion);
    mq.etoiles.forEach((sp, i) => { const a = t * 4 + i * 2.09; sp.position.copy(G(MANNEQUIN.x + tete.x + Math.cos(a) * 0.26, MANNEQUIN.y - tete.y + Math.sin(a) * 0.14, (tete.z + 0.28) )); sp.material.opacity = Math.min(1, mq.sonne * 2); sp.material.rotation = a; });
    if (mq.sonne <= 0) { mq.etoiles.forEach(sp => { monde.remove(sp); sp.material.dispose(); }); mq.etoiles = []; }
  }
}
/* la traînée de la lame : un ruban entre la base et la pointe de la dague, image après image */
const _pb = new THREE.Vector3(), _pp = new THREE.Vector3();
const traineesLibres = [];   // (6 décembre : les rubans resservent d'un coup à l'autre — avant, une forme et une matière neuves à chaque coup du Pisteur)
function traineeDebut(coul) {
  traineeFin(); const N = 16; let m = traineesLibres.pop();
  if (!m) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 2 * 3), 3)); geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(N * 2 * 3), 3));
    const idx = []; for (let i = 0; i < N - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } geo.setIndex(idx);
    m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: coul, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, forceSinglePass: true, toneMapped: false }));   // (forceSinglePass : une lumière qui s'ajoute donne la même image en une passe qu'en deux)
    m.frustumCulled = false; m.renderOrder = 4; scene.add(m);
  }
  m.material.color.setHex(coul); m.geometry.attributes.position.array.fill(0); m.geometry.attributes.color.array.fill(0); m.geometry.attributes.position.needsUpdate = m.geometry.attributes.color.needsUpdate = true; m.visible = true;
  traineeLame = { m, N, hist: [] };
}
const traineesFinies = [];
function traineeFin() { if (traineeLame) { const T = traineeLame; T.fin = true; T.vie = 0.18; traineesFinies.push(T); traineeLame = null; } }   // (elle s'efface en 0,18 s)
function avancerTrainee(dt) {
  for (let i = traineesFinies.length - 1; i >= 0; i--) { const T = traineesFinies[i]; T.vie -= dt; if (T.vie <= 0) { T.m.visible = false; traineesLibres.push(T.m); traineesFinies.splice(i, 1); } else dessinerTrainee(T); }
  const T = traineeLame; if (!T) return;
  if (dagueMain && dagueMain.visible && h.coup && h.coup.nom !== 'assomme') {
    dagueMain.updateMatrixWorld(true); _pb.copy(dagueMain.userData.base).applyMatrix4(dagueMain.matrixWorld); _pp.copy(dagueMain.userData.pointe).applyMatrix4(dagueMain.matrixWorld);
    T.hist.unshift([_pb.clone(), _pp.clone()]); if (T.hist.length > T.N) T.hist.pop();
  }
  dessinerTrainee(T);
}
function dessinerTrainee(T) {
  const H = T.hist, pos = T.m.geometry.attributes.position, col = T.m.geometry.attributes.color, kf = T.fin ? Math.max(0, T.vie / 0.18) : 1;
  for (let i = 0; i < T.N; i++) {
    const e = H[Math.min(i, H.length - 1)]; if (!e) continue; const v = (1 - i / (T.N - 1)) * kf * (i < H.length ? 1 : 0);
    pos.setXYZ(i * 2, e[0].x, e[0].y, e[0].z); pos.setXYZ(i * 2 + 1, e[1].x, e[1].y, e[1].z); col.setXYZ(i * 2, v * 0.3, v * 0.3, v * 0.3); col.setXYZ(i * 2 + 1, v, v, v);
  }
  pos.needsUpdate = true; col.needsUpdate = true;
}
/* l'ombre : il devient une silhouette sombre et violette, accroupi ; l'écran se teinte (comme Valeera) */
function entrerOmbre() {
  if (h.ombre || h.ombreR > 0 || h.coup) return;
  h.ombre = true; fumeeOmbre(); for (const e of matsOmbre) e.o.material = e.b; document.body.classList.add('ombre'); majRang();
}
function sortirOmbre() {
  if (!h.ombre) return;
  h.ombre = false; h.ombreR = OMBRE_RECHARGE; fumeeOmbre(); for (const e of matsOmbre) e.o.material = e.a; document.body.classList.remove('ombre'); majRang();
}
function basculerOmbre() { if (h.ombre) sortirOmbre(); else entrerOmbre(); }
function fumeeOmbre() {
  for (let i = 0; i < 14; i++) { const sp = sprite(T_LUEUR.fumeeOmbre, 0.5, false); const a = Math.random() * 6.28, r = Math.random() * 0.4, z = 0.2 + Math.random() * 1.2; sp.position.copy(G(h.x + Math.cos(a) * r, h.y + Math.sin(a) * r * 0.8, z)); monde.add(sp); eclats.push({ sp, vx: Math.cos(a) * 0.8, vy: Math.sin(a) * 0.6, vz: 0.3 + Math.random() * 0.5, vie: 0.6 + Math.random() * 0.3, t: 0, s0: 0.5, grossit: 1 }); }
}
function avancerPisteur(dt, t) {
  h.ombreR = Math.max(0, h.ombreR - dt);
  avancerCoup(dt); avancerTrainee(dt); avancerMannequin(dt, t);
  if (dagueMain && !h.coup) { h.cacheDague = (h.cacheDague || 0) - dt; if (h.cacheDague <= 0) dagueMain.visible = false; }
  const r = h.ombreR / OMBRE_RECHARGE; if (r !== avancerPisteur.r) { avancerPisteur.r = r; $('pOmbre').style.setProperty('--r', r.toFixed(3)); }
  const rs = h.sautR / SAUT.recharge; if (rs !== avancerPisteur.rs) { avancerPisteur.rs = rs; $('pSaut').style.setProperty('--r', rs.toFixed(3)); }
}
/* ---------- le saut : un vrai saut (Higgsfield, Jump_Over_Obstacle_2, sur place) ; le jeu le fait avancer de 3 pas ----------
   Le film dure 0,9 s : il quitte le sol vers 0,08 s, retombe vers 0,70 s. On le joue un peu plus vite (×1,2). Il avance dès l’appel et, dès que ses pieds touchent le sol, il repart (la réception sur place est fondue dans la course en 0,1 s).
   On ne passe pas à travers les murs, l'armure, les lanternes : le saut s'arrête au bord (comme les colonnes du vrai jeu). */
const SAUT = PIST ? PISTEUR_SAUT : { dist: 5, recharge: 1.5,   // (dist : 3 jusqu'au 7 déc. Romain, 13 h 56 : « quand on est en train de courir et qu'on saute, le saut ne sert à rien […] Peut-être pas 2 fois, mais genre plus loin, qui serve à quelque chose. » En course il fait 4 pas/s ; le saut de 3 pas en 0,68 s n'allait pas plus vite. 5 pas : 7,3 pas/s, presque deux fois la course)
   vitesse: 1.2, depart: 0, air: [0, 0.70],   // (il avance dès l'appel du saut : pas d'arrêt au départ non plus)
   sortie: 0.70, fin: 0.82, elan: 2.5 };   // (à l'atterrissage, il enchaîne tout de suite : le reste du film, la réception sur place, est fondu dans la course en 0,1 s)
function sauter(mx, my) {
  if (h.saut || h.sautR > 0 || !actions.saut || h.proj || h.terre > 0 || h.etourdi > 0 || (P2.actif && (P2.code.ouvert || P2.fini || P2.pause))) return;
  if (h.sort) annulerSort();
  const a = Math.hypot(mx || 0, my || 0) > 0.15 ? Math.atan2(my, mx) : h.a;
  h.saut = { t: 0, a, fait: 0, pose: false, dist: SAUT.dist }; h.a = a;
  if (NUIT && crev.ouvert) h.saut.dist = longueurSaut(a);
  if (PIST && PEINT) { const P = sautSalle(a); h.saut.dist = P.dist; h.saut.haut = P.haut; h.saut.allonge = true; }
  h.sautR = SAUT.recharge; h.derap = null; incline.quaternion.identity(); if (NUIT) son('saut');
  if (PIST) { annulerCoup(); poussiere(h.x, h.y, a + Math.PI); }
}
/* la nuit, avec les crevasses (Romain, à la voix, 27 novembre 23 h) : il ne retombe JAMAIS dans une crevasse.
   Assez près du bord : le saut s'allonge (jusqu'à 3,5 pas de plus depuis le 6 décembre ; 1,5 avant) et il passe. Trop loin : le saut se raccourcit, il retombe
   au bord, de son côté (un saut raté ; tout contre le bord, il saute sur place). */
/* projeté par l'explosion du coup de poing (Jump_and_Slam_Back_Down, n° 382 : Romain le préfère au « BeHit_FlyUp ») : on prend le film
   à son décollage (0,40 s : sans l'élan, il est projeté malgré lui), on le soulève un peu plus que le film, il retombe lourdement */
const PROJ = { debut: 0.40, vitesse: 1.0, air: [0.05, 0.80], haut: 0.7 };
function projeter() {
  if (PIST || !actions.projete || h.proj) return;
  if (h.sort) annulerSort(); h.saut = null; h.derap = null; incline.quaternion.identity(); loco.v = 0;
  h.proj = { t: 0, pose: false }; toucher();
}
function poidsProj() { if (!h.proj || !actions.projete) return 0; const d = actions.projete.getClip().duration - PROJ.debut; return Math.min(doux(h.proj.t / 0.08), 1 - doux((h.proj.t - (d - 0.35)) / 0.35)); }
function avancerProj(dt) {
  const P = h.proj; P.t += dt; loco.v = 0; loco.allure = 'garde';
  const u = clamp((P.t - PROJ.air[0]) / (PROJ.air[1] - PROJ.air[0]), 0, 1); corps.position.z = PROJ.haut * Math.sin(Math.PI * u);
  if (!P.pose && u >= 1) { P.pose = true; poussiere(h.x, h.y, h.a); poussiere(h.x, h.y, h.a + Math.PI); fen.bouge = Math.max(fen.bouge, 0.35); }
  if (P.t >= actions.projete.getClip().duration - PROJ.debut) { h.proj = null; corps.position.z = 0; }
}
const SAUT_PLUS = PIST ? 3.5 : 6.5 - SAUT.dist, SAUT_HAUT = 0.75;   // (7 déc. : le saut de base fait 5 pas ; le plus long reste 6,5 pas)
   // (SAUT_PLUS : 1,5 jusqu'au 6 déc. Romain, 14 h 03 : « il y a plusieurs fois où j'ai sauté, je me suis retrouvé coincé derrière la faille. […] il faudrait agrandir un peu le saut. » Une crevasse fait jusqu'à 4,5 pas de large : avec 3 + 1,5 on ne passait pas partout, même collé au bord. Maintenant 3 + 3,5 = 6,5 pas au-dessus d'une crevasse ; ailleurs, toujours 3 pas.)
/* la salle du Pisteur (Romain, 28 novembre, 18 h 06) : « il peut sauter absolument tous les objets, sauf les 4 pylônes et les 2 grands
   murs ». Le saut est prévu dès le départ : il ne retombe jamais SUR un objet. Il saute ses 3 pas si l'arrivée est libre ; sinon il
   saute plus loin (jusqu'à 3 pas de plus) pour passer l'objet ; si derrière c'est le mur, il saute moins loin et retombe devant.
   Il monte assez haut pour passer au-dessus de ce qu'il survole (la hauteur de chaque case, mesurée sur la peinture). */
function sautSalle(a) {
  const c = Math.cos(a), s = Math.sin(a), PAS = 0.1;
  let D = 0; while (D + PAS <= SAUT.dist + 3 + 1e-6 && libreSaut(h.x + c * (D + PAS), h.y + s * (D + PAS))) D += PAS;   // (jusqu'où l'air est libre)
  const ok = d => libre(h.x + c * d, h.y + s * d), pres = d => d <= D + 1e-6 && ok(d);
  let dist = 0;
  if (pres(SAUT.dist)) dist = SAUT.dist;
  else { for (let e = PAS; e <= 3 + 1e-6 && !dist; e += PAS) if (pres(SAUT.dist + e)) dist = SAUT.dist + e + (pres(SAUT.dist + e + 0.2) ? 0.2 : 0);
         for (let d = Math.min(SAUT.dist, D) - PAS; d > 0.05 && !dist; d -= PAS) if (pres(d)) dist = d; }
  let hm = 0; for (let d = 0; d <= dist + 1e-6; d += PAS) hm = Math.max(hm, SOLM ? solHaut(h.x + c * d, h.y + s * d) : GR.haut ? caseDe(GR.haut, h.x + c * d, h.y + s * d) / 20 : 0);
  return { dist, haut: Math.max(SAUT_HAUT, hm + 0.35) };
}
function longueurSaut(a) {
  const ok = D => libre(h.x + Math.cos(a) * D, h.y + Math.sin(a) * D);
  if (ok(SAUT.dist)) return SAUT.dist;
  for (let e = 0.1; e <= SAUT_PLUS + 1e-6; e += 0.1) if (ok(SAUT.dist + e)) return SAUT.dist + e + (ok(SAUT.dist + e + 0.2) ? 0.2 : 0);
  for (let D = SAUT.dist - 0.1; D > 0.05; D -= 0.1) if (ok(D)) return D;
  return 0;
}
function avancerSaut(dt) {
  const S = h.saut; S.t += dt; const tc = SAUT.depart + S.t * SAUT.vitesse;
  const p = clamp((tc - SAUT.air[0]) / (SAUT.air[1] - SAUT.air[0]), 0, 1);
  if (SAUT.murets && p > 0.7 && !S.allonge && dansMuret(h.x + Math.cos(S.a) * (S.dist - S.fait), h.y + Math.sin(S.a) * (S.dist - S.fait))) { S.dist += 1.2; S.allonge = true; }   // (il retomberait sur un muret : il saute un peu plus loin, par-dessus)
  if (PIST && PEINT) corps.position.z = (S.haut || SAUT_HAUT) * Math.sin(Math.PI * p);   // (le film le fait sauter sur place ; on le monte en plus, assez pour passer l'objet)
  else if (NUIT) corps.position.z = (0.18 + 0.4 * clamp((S.dist - SAUT.dist) / SAUT_PLUS, 0, 1)) * Math.sin(Math.PI * p);   // (7 déc. : un bond de 5 pas monte un peu ; allongé au-dessus d'une crevasse, plus haut encore)   // (6 déc. : un saut allongé au-dessus d'une crevasse monte plus haut — un grand bond, pas une glissade)
  const voulu = S.dist * p;
  while (S.fait < voulu - 1e-6 && !S.bloque) {   // par petits bouts, pour s'arrêter au bord d'un obstacle
    const pas = Math.min(0.05, voulu - S.fait), nx = h.x + Math.cos(S.a) * pas, ny = h.y + Math.sin(S.a) * pas;
    if (SAUT.murets || NUIT ? libreSaut(nx, ny) : libre(nx, ny)) { h.x = nx; h.y = ny; S.fait += pas; } else S.bloque = true;
  }
  if (!S.pose && tc >= SAUT.air[1]) {   // les pieds touchent le sol : il repart aussitôt (le pouce poussé : il court ; lâché : un petit pas d'élan, puis il s'arrête)
    S.pose = true; atterrir(); if (PEINT && !libre(h.x, h.y)) horsDuTrou();
    loco.v = Math.max(loco.v, SAUT.elan); loco.allure = 'course'; loco.course = 1; loco.marche = 0; loco.garde = 0;
  }
  if (tc >= SAUT.fin) { h.saut = null; if (PIST && PEINT) corps.position.z = 0; }
  return !S.pose;   // (vrai tant qu'il est en l'air)
}
function poidsSaut() {
  if (!h.saut) return 0; const tc = SAUT.depart + h.saut.t * SAUT.vitesse;
  return Math.min(doux((tc - SAUT.depart) / 0.07), 1 - doux((tc - SAUT.sortie) / (SAUT.fin - SAUT.sortie)));
}
/* à l'atterrissage : un peu de poussière, et des petites notes dorées qui rebondissent autour des pieds */
function atterrir() {
  poussiere(h.x, h.y, h.a + Math.PI); if (NUIT) son('atterrir');
  if (PIST) return;   // (le Pisteur retombe sans bruit : juste un peu de poussière)
  if (MAGE === 'sage') {   // le Sage : une rune bleue s'allume sous ses pieds, et des étincelles rebondissent
    marquesSol.push({ m: runeSol(FX_HEROS.runeSaut, 0), t: 0, vie: 0.55, x: h.x, y: h.y });
    for (let i = 0; i < 9; i++) { const a = i / 9 * 6.28 + Math.random() * 0.4, sp = sprite(FX_HEROS.etSaut, 0.16 + Math.random() * 0.06, true), x = h.x + Math.cos(a) * 0.2, y = h.y + Math.sin(a) * 0.15;
      sp.position.copy(G(x, y, 0.15)); monde.add(sp); notes.push({ sp, x, y, z: 0.15, vx: Math.cos(a) * 1.3, vy: Math.sin(a) * 1.0, vz: 1.1 + Math.random() * 0.5, g: 4, t: 0, vie: 0.55, tourne: (Math.random() - 0.5) * 8 }); }
    const l = prendre(0xa8d4ff, 14, 3.5); if (l) { l.position.copy(G(h.x, h.y, 0.4)); eclats.push({ lum: l, t: 0, vie: 0.35, I: 14 }); }
    return;
  }
  if (MAGE === 'alchimiste') {   // l'Alchimiste : ses fioles tintent, des bulles de potion (bleues et orange) sautent de ses pieds et éclatent
    for (let i = 0; i < 9; i++) { const a = i / 9 * 6.28 + Math.random() * 0.4, s0 = 0.12 + Math.random() * 0.09, sp = sprite(FX_HEROS.bulleSaut[i % 2], s0, false), x = h.x + Math.cos(a) * 0.2, y = h.y + Math.sin(a) * 0.15;
      sp.position.copy(G(x, y, 0.15)); monde.add(sp); notes.push({ sp, s0, bulle: true, x, y, z: 0.15, vx: Math.cos(a) * 1.1, vy: Math.sin(a) * 0.85, vz: 1.0 + Math.random() * 0.6, g: 3.5, t: 0, vie: 0.5 + Math.random() * 0.2, ph: Math.random() * 6 }); }
    const l = prendre(0x9fe3ff, 12, 3.5); if (l) { l.position.copy(G(h.x, h.y, 0.4)); eclats.push({ lum: l, t: 0, vie: 0.35, I: 12 }); }
    return;
  }
  for (let i = 0; i < 9; i++) {
    const a = i / 9 * 6.28 + Math.random() * 0.4, sp = sprite(PETITES.or[i % 2], 0.2 + Math.random() * 0.06, true); const x = h.x + Math.cos(a) * 0.2, y = h.y + Math.sin(a) * 0.15;
    sp.position.copy(G(x, y, 0.15)); monde.add(sp); notes.push({ sp, x, y, z: 0.15, vx: Math.cos(a) * 1.3, vy: Math.sin(a) * 1.0, vz: 1.1 + Math.random() * 0.5, g: 4, t: 0, vie: 0.55 });
  }
  const l = prendre(0xffd890, 14, 3.5); if (l) { l.position.copy(G(h.x, h.y, 0.4)); eclats.push({ lum: l, t: 0, vie: 0.35, I: 14 }); }
}
/* la poussière du dérapage */
const poussieres = [];
function poussiere(x, y, a) {
  for (let i = 0; i < 7; i++) {
    const sp = sprite(T_LUEUR.poussiere, 0.25, false); const ox = (Math.random() - 0.5) * 0.5, oy = (Math.random() - 0.5) * 0.4;
    if (PEINT) sp.material.color.setHex(0x8f8696);   // (la nuit : une poussière grise, pas des boules blanches)
    sp.position.copy(G(x + ox, y + oy, 0.12)); monde.add(sp);
    poussieres.push({ sp, x: x + ox, y: y + oy, vx: Math.cos(a) * (0.8 + Math.random()) + (Math.random() - 0.5), vy: Math.sin(a) * (0.8 + Math.random()) + (Math.random() - 0.5), t: 0 });
  }
}
function avancerPoussiere(dt) {
  for (let i = poussieres.length - 1; i >= 0; i--) {
    const p = poussieres[i]; p.t += dt; const u = p.t / 0.5;
    if (u >= 1) { monde.remove(p.sp); p.sp.material.dispose(); poussieres.splice(i, 1); continue; }
    p.x += p.vx * dt * (1 - u); p.y += p.vy * dt * (1 - u); p.sp.position.copy(G(p.x, p.y, 0.12 + 0.25 * u)); const k = 0.25 + 0.6 * u; p.sp.scale.set(k, k, 1); p.sp.material.opacity = 0.7 * (1 - u);
  }
}
function avancerEclats(dt) {
  for (let i = eclats.length - 1; i >= 0; i--) {
    const e = eclats[i]; e.t += dt; const u = e.t / e.vie;
    if (u >= 1) { if (e.sp) monde.remove(e.sp); if (e.lum) rendreL(e.lum); eclats.splice(i, 1); continue; }
    if (e.lum) { e.lum.intensity = e.I * (1 - u) * (1 - u); continue; }
    e.sp.position.x += e.vx * dt; e.sp.position.y -= e.vy * dt; e.sp.position.z += e.vz * dt;
    e.sp.material.opacity = 1 - u; const k = e.s0 * (e.grossit ? 1 + 1.8 * u : 1 - u * 0.6); e.sp.scale.set(k, k, 1);
  }
}

/* ---------- le pouce gauche, les deux boutons ---------- */
const joy = { id: null, bx: 0, by: 0, mx: 0, my: 0 };
can.addEventListener('pointerdown', e => { if (NUIT && viserAuDoigt(e.clientX, e.clientY)) { e.preventDefault(); return; } if (e.clientX < innerWidth * 0.5 && joy.id === null) { joy.id = e.pointerId; joy.bx = e.clientX; joy.by = e.clientY; try { can.setPointerCapture(e.pointerId); } catch (_) {} } });
can.addEventListener('pointermove', e => { if (e.pointerId !== joy.id) return; const R = Math.max(40, innerHeight * 0.13); let dx = e.clientX - joy.bx, dy = e.clientY - joy.by, dd = Math.hypot(dx, dy); const m = Math.min(1, dd / R); const wx = dx, wy = dy / K, n = Math.hypot(wx, wy) || 1; joy.mx = wx / n * m; joy.my = wy / n * m; const pt = $('pouce'); pt.style.transform = `translate(${dx / dd * Math.min(dd, R) || 0}px,${dy / dd * Math.min(dd, R) || 0}px)`; });
const fin = e => { if (e.pointerId === joy.id) { joy.id = null; joy.mx = joy.my = 0; $('pouce').style.transform = ''; } };
['pointerup', 'pointercancel', 'lostpointercapture'].forEach(n => can.addEventListener(n, fin));
const touches = {}; if (!COMBAT) addEventListener('keydown', e => { touches[e.key.toLowerCase()] = 1; const q = { 1: 'glace', 2: 'feu', 3: 'acide', 4: 'soin' }[e.key]; if (q) lancer(q); if (e.key === ' ') sauter(h.mx, h.my); }); addEventListener('keyup', e => { touches[e.key.toLowerCase()] = 0; });
for (const [id, q] of [['bGlace', 'glace'], ['bFeu', 'feu'], ['bAcide', 'acide'], ['bSoin', 'soin']]) $(id).addEventListener('pointerdown', e => { e.preventDefault(); if (NUIT) son('icone'); lancer(q); });   // (9 déc., 10 h 46 : « un petit bruit vraiment léger […] quand on appuie sur les icônes »)
$('bSaut').addEventListener('pointerdown', e => { e.preventDefault(); if (NUIT) son('icone'); sauter(h.mx, h.my); });
if ($('bFissure')) $('bFissure').addEventListener('click', e => { e.preventDefault(); fissurer(); });
if (NUIT) addEventListener('keydown', e => { if (e.key === 'f' || e.key === 'F') fissurer(); if (e.key === 'v' || e.key === 'V') lancerVague(); if (e.key === 'c' || e.key === 'C') lancerCristaux(); });
if ($('bCristaux')) $('bCristaux').addEventListener('click', e => { e.preventDefault(); lancerCristaux(); });
if ($('bEnchaine')) $('bEnchaine').addEventListener('click', e => { e.preventDefault(); if (peutCristaux()) vg.enchaine = { etape: 0, t: 0 }; });
if ($('bVague')) $('bVague').addEventListener('click', e => { e.preventDefault(); lancerVague(); });
if ($('bCoup')) $('bCoup').addEventListener('click', e => { e.preventDefault(); coupDePoing(); });
if ($('bRepare')) $('bRepare').addEventListener('click', e => { e.preventDefault(); lancerReparateurs(); });
if ($('bMainG')) $('bMainG').addEventListener('click', e => { e.preventDefault(); lancerMain('glace'); });
if ($('bMainF')) $('bMainF').addEventListener('click', e => { e.preventDefault(); lancerMain('feu'); });
if ($('bOrbe')) $('bOrbe').addEventListener('click', e => { e.preventDefault(); lancerOrbe(); });
/* (Romain, 9 déc., 11 h 29 : « j'ai pas les lanternes avec les sorts des lanternes. J'ai pas le bouclier. Il me manque des sorts ») */
for (const [id, f] of [['bDoigts', () => lancerDoigts()], ['bRayon', () => lancerRayon()], ['bCoque', () => lancerCoque()], ['bDanse', () => { if (!T3.danse) lancerDanse(); }], ['bBulle', () => essaiBulle()]])
  if ($(id)) $(id).addEventListener('click', e => { e.preventDefault(); if (P2.pretObj && !P2.actif) f(); });
if (NUIT) addEventListener('keydown', e => { const k = e.key.toLowerCase(); if (k === 'g') lancerMain('glace'); if (k === 'b') lancerMain('feu'); if (k === 'o') lancerOrbe(); });
$('pSaut').addEventListener('pointerdown', e => { e.preventDefault(); sauter(h.mx, h.my); });
$('pDague').addEventListener('pointerdown', e => { e.preventDefault(); frapper('dague'); });
$('pAssomme').addEventListener('pointerdown', e => { e.preventDefault(); frapper('assomme'); });
$('pOmbre').addEventListener('pointerdown', e => { e.preventDefault(); basculerOmbre(); });
if (PIST && !COMBAT) addEventListener('keydown', e => { if (e.key === 'j' || e.key === 'J') frapper('dague'); if (e.key === 'k' || e.key === 'K') frapper('assomme'); if (e.key === 'l' || e.key === 'L') basculerOmbre(); });

/* ---------- où on peut marcher (comme les règles du jeu) ---------- */
function libre(x, y) { if (NUIT) return caseDe(GR.libre, x, y) === 1 && !dansCrevasse(x, y, 0.25) && !contreCristal(x, y);
  if (PIST && PEINT && SOLM) return solMarche(x, y) && Math.hypot(x - MANNEQUIN.x, y - MANNEQUIN.y) >= MANNEQUIN.r + 0.3;   // (le plan vert de Romain, au pixel près)
  if (PIST && PEINT) return caseDe(GR.libre, x, y) === 1 && caseDe(GR.muret, x, y) === 0 && Math.hypot(x - MANNEQUIN.x, y - MANNEQUIN.y) >= MANNEQUIN.r + 0.3;   // (les murets et le mannequin bloquent la marche, pas le saut)
  return libreSans(x, y) && !dansMuret(x, y) && !(PIST && Math.hypot(x - MANNEQUIN.x, y - MANNEQUIN.y) < MANNEQUIN.r + 0.3); }   // (les murets et le mannequin bloquent la marche, pas le saut)
function libreSans(x, y) {
  const r = 0.35, c = L.coin + r * Math.SQRT2;
  if (x < r || x > L.L - r || y < r || y > L.P - r || x + y < c || L.L - x + y < c) return false;
  if (Math.hypot(x - ARM.x, y - ARM.y) < ARM.r + r) return false;
  for (const l of Object.values(LANT)) if (Math.hypot(x - l[0], y - l[1]) < 0.55 + r) return false;
  return true;
}

/* ---------- la nuit : les cases du sol (0,2 pas), les crevasses, la caméra qui suit ---------- */
const GR = PEINT ? (() => { const g = PJ.grille, dec = b => { const t = atob(b), u = new Uint8Array(g.nx * g.ny); for (let i = 0; i < u.length; i++) u[i] = (t.charCodeAt(i >> 3) >> (7 - (i & 7))) & 1; return u; };
  const oct = b => { const t = atob(b), u = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) u[i] = t.charCodeAt(i); return u; };
  return { pas: g.pas, nx: g.nx, ny: g.ny, x0: g.x0 || 0, libre: dec(g.libre), crev: g.crevasse ? dec(g.crevasse) : null, muret: g.muret ? dec(g.muret) : null,
    haut: g.haut ? oct(g.haut) : null }; })() : null;   // (haut : la hauteur de ce qu'on saute, en vingtièmes de pas)   // (x0 : la grille de la nuit commence à x = −3, pour passer à gauche de la lanterne gauche ; muret : la salle du Pisteur)
function caseDe(A, x, y) { const i = Math.floor((x - GR.x0) / GR.pas), j = Math.floor(y / GR.pas); return i >= 0 && j >= 0 && i < GR.nx && j < GR.ny ? A[j * GR.nx + i] : 0; }
const crev = { ouvert: false, t: -1, cases: [], lum: [] };
function dansCrevasse(x, y, r) {
  if (!crev.ouvert) return false; if (caseDe(GR.crev, x, y)) return true;
  if (r) for (const [a, b] of [[r, 0], [-r, 0], [0, r], [0, -r]]) if (caseDe(GR.crev, x + a, y + b)) return true;
  return false;
}
if (NUIT) {   // les cases des crevasses (pour la poussière quand elles s'ouvrent), et quatre lumières tout au fond (violet, bleu-vert)
  const rc = NJ.crev, groupes = [[], [], [], []];
  for (let j = 0; j < GR.ny; j++) for (let i = 0; i < GR.nx; i++) if (GR.crev[j * GR.nx + i]) {
    const x = GR.x0 + (i + 0.5) * GR.pas, y = (j + 0.5) * GR.pas, p = imgDe(x, y, 0);
    crev.cases.push({ x, y, q: (p.v - rc[1]) / rc[3] }); groupes[(x > NJ.xoff + 0.8 ? 2 : 0) + (y > 10 ? 1 : 0)].push({ x, y });
  }
  groupes.forEach((g, k) => { if (!g.length) return; const m = g[Math.floor(g.length / 2)]; const l = new THREE.PointLight(k % 2 ? 0x46e6d2 : 0xa064ff, 0, 3.5, 1.6); l.position.copy(G(m.x, m.y, -0.4)); monde.add(l); crev.lum.push(l); });
}
function fissurer() {   // (pour l'essai : un bouton ; dans le jeu, c'est Grosbec qui frappe le sol, une seule fois)
  if (!NUIT || crev.t >= 0) return; crev.t = 0; crev.ouvert = true; son('crevasses'); nettoyerPlace();
  if (!libre(h.x, h.y)) horsDuTrou();
  const b = $('bFissure'); if (b) b.classList.add('fait');
}
/* (7 déc., 23 h 08, Romain : « Fais en sorte que quand il y a les 2 fractures qui arrivent au 3e tiers, ça nettoie la salle de tous les
   cristaux, de tout ce qu'il y a sur la salle. ») Quand les crevasses s'ouvrent, le sol tremble et tout ce qui est posé sur la place s'en va :
   les cristaux se brisent tous (ceux qui tombent encore se brisent en touchant le sol ; pendant une vague, tout de suite), les tas de pierres
   s'effacent dans la poussière et les rochers qui tombent encore disparaissent avec leur ombre, les orbes s'en vont, la zone d'une main fond,
   les réparateurs grillent. */
function nettoyerPlace() {
  if (vg.t >= 0) { if (!(vg.briseT0 <= vg.twv)) vg.briseT0 = Math.max(0, vg.twv || 0); }
  else if (vg.actifs.length) { if (vg.tc >= 0) vg.casseApres = true; else briserCristaux(); }
  for (const R of ROC.liste) { R.tombe.visible = false; R.ombre.visible = false; if (R.eclat.visible) { R.fond = 0; ROC.vieux.push(R); poussiere(R.x, R.y, Math.random() * 6.283); } else jeterRocher(R); }
  ROC.liste = [];
  retirerOrbe(); for (const r of REP.actifs.slice()) if (r.etat !== 'mort') casserReparateur(r);
  if (ZN.q && ZN.etat !== 'fond' && ZN.etat !== 'eclate') { if (ZN.geste >= 0) { ZN.gAct.timeScale = ZN.gv; ZN.geste = -1; armure.retour = 0.01; } ZN.etat = 'fond'; ZN.t = 0; h.ral = 1; }
}
function horsDuTrou() {   // il était sur la fente : il est poussé vers le bord le plus proche
  let best = null;
  for (let r = 0.2; r < 4 && !best; r += 0.2) for (let k = 0; k < 24; k++) { const a = k / 24 * 6.283, x = h.x + Math.cos(a) * r, y = h.y + Math.sin(a) * r; if (libre(x, y)) { best = { x, y }; break; } }
  if (best) { h.pousse = { x: best.x, y: best.y }; poussiere(h.x, h.y, Math.atan2(best.y - h.y, best.x - h.x)); }
}
function avancerCrevasses(dt, t) {
  if (h.pousse) { const dx = h.pousse.x - h.x, dy = h.pousse.y - h.y, dd = Math.hypot(dx, dy), v = 7 * dt; if (dd <= v) { h.x = h.pousse.x; h.y = h.pousse.y; h.pousse = null; } else { h.x += dx / dd * v; h.y += dy / dd * v; } }
  if (crev.t < 0) return; crev.t += dt;
  const u = clamp(crev.t / 1.3, 0, 1), front = u * 1.35;
  fondMat.uniforms.ouvre.value = u; fondMat.uniforms.lueur.value = 0.3 + 0.3 * Math.sin(t * 2.3);
  if (crev.t < 1.8) fen.bouge = Math.max(fen.bouge, 1 - crev.t / 1.8);   // (le sol tremble)
  if (u < 1) { crev.pouss = (crev.pouss || 0) - dt; if (crev.pouss <= 0) { crev.pouss = 0.07; const c = crev.cases.filter(c => Math.abs(c.q - front + 0.06) < 0.05); for (let k = 0; k < 1 && c.length; k++) { const m = c[Math.floor(Math.random() * c.length)]; poussiere(m.x, m.y, Math.random() * 6.28); } } }
  crev.lum.forEach((l, k) => { l.intensity = u * (6 + 2.5 * Math.sin(t * 2.3 + k * 1.7)); });
}
function cameraNuit(dt) {
  const A = innerWidth / innerHeight, pied = imgDe(h.x, h.y, 0);
  // le cadre : assez serré pour bien voir le héros, mais l'armure (sur le seuil du temple : sa crête à la ligne 320 de la peinture) reste toujours
  // à l'image : plus il descend vers nous, plus on recule un peu
  let Hw = Math.max(1150 / (window.__zoom || 1), (pied.v + 90 - 320) / 0.78), Ww = Hw * A;
  if (Ww > IMW * 1.06) { Ww = IMW * 1.06; Hw = Ww / A; }
  const y1 = Math.min(pied.v + 0.22 * Hw + 90, IMH + 0.12 * Hw), y0 = clamp(y1 - Hw, 0, 320);
  const x0 = Ww >= IMW ? (IMW - Ww) / 2 : clamp(pied.u - Ww / 2, 0, IMW - Ww);
  const k = cameraNuit.vu ? Math.min(1, dt * 4) : 1; cameraNuit.vu = 1;
  fen.cx = (fen.cx === undefined ? x0 : fen.cx + (x0 - fen.cx) * k); fen.cy = (fen.cy === undefined ? y0 : fen.cy + (y0 - fen.cy) * k); fen.H = (fen.H === undefined ? Hw : fen.H + (Hw - fen.H) * k);
  if (fen.bouge > 0) fen.bouge = Math.max(0, fen.bouge - dt * 1.4);
  // (la secousse : une vraie secousse de caméra, souple, qui s'amortit — plus un saut au hasard à chaque image, qui faisait grésiller l'écran ;
  //  un tiers moins forte (Romain, 28 nov. : « juste un peu moins fort ») ; peinture, vidéos et personnages bougent ensemble, puisque c'est la caméra)
  fen.tb = (fen.tb || 0) + dt; const amp = fen.bouge * fen.bouge, tb = fen.tb * 31;
  const W2 = fen.H * A, tx = amp ? 20 * amp * (Math.sin(tb) * 0.6 + Math.sin(tb * 1.73 + 1.3) * 0.4) : 0, ty = amp ? 14 * amp * (Math.sin(tb * 1.31 + 0.7) * 0.6 + Math.sin(tb * 2.11 + 2.1) * 0.4) : 0;
  fen.x0 = fen.cx + tx; fen.y0 = fen.cy + ty; fen.x1 = fen.x0 + W2; fen.y1 = fen.y0 + fen.H;
  cadrerNuit(); fondMat.uniforms.fen.value.set(fen.x0, fen.y0, fen.x1, fen.y1);
  rendu.getDrawingBufferSize(_ecran); for (const P of piliers) P.m.uniforms.ecran.value.copy(_ecran);
}
const _ecran = new THREE.Vector2();
/* ---------- la salle du Pisteur : la caméra qui le suit, les lumières qui vivent, les portes des renforts ---------- */
function fenCible(hx, hy) {   // le morceau de la peinture que montre l'écran quand le héros est là, immobile
  const A = innerWidth / innerHeight, pied = imgDe(hx, hy, 0);
  let Hw = 1250 / (window.__zoom || 1), Ww = Hw * A;
  if (Ww < 1500 / (window.__zoom || 1)) { Ww = 1500 / (window.__zoom || 1); Hw = Ww / A; }   // (un écran étroit : assez de largeur pour voir autour de lui)
  if (Ww > IMW) { Ww = IMW; Hw = Ww / A; }
  const x0 = Ww >= IMW ? (IMW - Ww) / 2 : clamp(pied.u - Ww / 2, 0, IMW - Ww);
  const y0 = Hw >= IMH - 120 ? (IMH - 60 - Hw) / 2 + 30 : clamp(pied.v - 0.6 * Hw, 60, IMH - Hw);   // (il est un peu sous le milieu : on voit plus loin devant lui, vers le fond)
  return { x0, y0, Ww, Hw, A };
}
function cameraSalle(dt) {
  const { x0, y0, Hw, A } = fenCible(h.x, h.y);
  const k = cameraSalle.vu ? Math.min(1, dt * 4) : 1; cameraSalle.vu = 1;
  fen.cx = (fen.cx === undefined ? x0 : fen.cx + (x0 - fen.cx) * k); fen.cy = (fen.cy === undefined ? y0 : fen.cy + (y0 - fen.cy) * k); fen.H = (fen.H === undefined ? Hw : fen.H + (Hw - fen.H) * k);
  fen.x0 = fen.cx; fen.y0 = fen.cy;
  { const s = (window.JEU && window.JEU.sec) || 0; if (s > 0) { fen.x0 += (Math.random() - 0.5) * s * 2.5; fen.y0 += (Math.random() - 0.5) * s * 2.5; } }   // (5 décembre, Romain : la secousse des coups — l'image tremble un instant, là où l'appareil ne sait pas vibrer)
  fen.x1 = fen.x0 + fen.H * A; fen.y1 = fen.y0 + fen.H;
  cadrerNuit(); fondMat.uniforms.fen.value.set(fen.x0, fen.y0, fen.x1, fen.y1);
}
/* les renforts (comme dans le combat du Pisteur, § 17) : la porte s'allume en rouge pendant 2 s, puis s'ouvre ; la bande sortira de là.
   Pour l'essai : le bouton « 🚪 Renforts » (ou la touche P), une porte après l'autre. */
let prochainePorte = 0;
function renforts(i) {
  if (!(PIST && PEINT)) return; const P = salle.portes[i === undefined ? prochainePorte : i]; if (!P || P.t >= 0) return;
  P.t = 0; prochainePorte = 1 - salle.portes.indexOf(P);
}
function particulesSalle() {
  const c = document.createElement('canvas'); c.width = c.height = 32; const g = c.getContext('2d'), gr = g.createRadialGradient(16, 16, 0, 16, 16, 16);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 32, 32);
  const src = [];
  for (const L of SJ.flammes) for (let i = 0; i < 9; i++) src.push({ x: L.x, y: L.y, z: L.z + 0.1, l: 0.35, vz: 1.4, vie: 0.9, coul: new THREE.Color(1, 0.55 + Math.random() * 0.25, 0.15), taille: 1 });
  for (const C of SJ.cristaux) { const fort = C.larg > 0.5; for (let i = 0; i < (fort ? 14 : 6); i++) src.push({ x: C.x, y: C.y + (fort ? 0.8 : 0.5), z: C.z - 0.2, l: C.larg * 0.9, vz: 0.45, vie: 2.6, coul: new THREE.Color(C.coul).lerp(new THREE.Color(1, 1, 1), 0.3), taille: 0.8 }); }
  const n = src.length, pos = new Float32Array(n * 3), col = new Float32Array(n * 3), geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const mat = new THREE.PointsMaterial({ size: 6, map: new THREE.CanvasTexture(c), vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: false });   // (en pixels d'écran : la caméra est loin, des points « en pas » seraient minuscules)
  const pts = new THREE.Points(geo, mat); pts.frustumCulled = false; monde.add(pts);
  src.forEach(P => { P.t = Math.random() * P.vie; P.ox = (Math.random() - 0.5) * P.l; P.oy = (Math.random() - 0.5) * P.l * 0.4; P.dx = (Math.random() - 0.5) * 0.3; });
  salle.part = { src, pos, col, geo };
}
function avancerParticules(dt) {
  if (!salle.part) particulesSalle();
  const { src, pos, col, geo } = salle.part;
  src.forEach((P, i) => {
    P.t += dt; if (P.t > P.vie) { P.t -= P.vie; P.ox = (Math.random() - 0.5) * P.l; P.oy = (Math.random() - 0.5) * P.l * 0.4; P.dx = (Math.random() - 0.5) * 0.3; }
    const u = P.t / P.vie, a = Math.sin(Math.PI * u), w = G(P.x + P.ox + P.dx * u + 0.06 * Math.sin(u * 9 + i), P.y + P.oy, P.z + P.vz * P.t);
    pos[i * 3] = w.x; pos[i * 3 + 1] = w.y; pos[i * 3 + 2] = w.z;
    col[i * 3] = P.coul.r * a; col[i * 3 + 1] = P.coul.g * a; col[i * 3 + 2] = P.coul.b * a;
  });
  geo.attributes.position.needsUpdate = true; geo.attributes.color.needsUpdate = true;
}
function majSalleLum(t) {   // (au début de l'image, avant les golems : les lampes respirent, leur cône suit le Pisteur ; puis l'éclairage du Pisteur lui-même)
  for (const S of salle.lum) {   // les cristaux respirent un peu, les flammes vacillent
    const n = S.L.nom, feu = n.startsWith('torche') || n.startsWith('bougie') || S.L.type === 'feu';
    const k = feu ? 0.86 + 0.1 * Math.sin(t * 9 + S.L.x) + 0.05 * Math.sin(t * 23 + S.L.y) : 0.93 + 0.07 * Math.sin(t * 1.3 + S.L.x * 0.7);
    S.l.intensity = S.I * k; if (S.pt) S.pt.intensity = S.Ip * k;
  }
  for (const O of salle.ombres) {   // (son ombre ne se voit que près de la lumière ; le cône suit le Pisteur : une ombre nette, jamais coupée)
    const d = Math.hypot(h.x - O.x, h.y - O.y), c = O.l.cone; O.I = clamp(1.7 - d / 5.2, 0, 1);
    c.cible.set(h.x, -h.y, 0.6);
    c.angle = clamp(Math.atan2(d + 2.4, Math.max(0.5, O.z - 0.6)) - Math.atan2(Math.max(0, d - 2.4), Math.max(0.5, O.z - 0.6)), 0.35, 1.2) / 2 + 0.08;
  }
  majLampes();
  if (salle.U) salle.majEclairage(salle.U, h.x, h.y, solZ(h.x, h.y) + 0.9 + (h.z || 0));
  if (salle.uHeros) salle.uHeros.value.set(h.x, -h.y, 0).applyMatrix4(monde.matrixWorld);
  if (mannequin && mannequin.U) salle.majEclairage(mannequin.U, MANNEQUIN.x, MANNEQUIN.y, 0.9);
}
function avancerSalle(dt, t) {
  avancerParticules(dt);
  if (h.pousse) { const dx = h.pousse.x - h.x, dy = h.pousse.y - h.y, dd = Math.hypot(dx, dy), v = 7 * dt; if (dd <= v) { h.x = h.pousse.x; h.y = h.pousse.y; h.pousse = null; } else { h.x += dx / dd * v; h.y += dy / dd * v; } }
  /* (les lampes — leur souffle, leur cône — et l'éclairage du Pisteur : majSalleLum, appelée plus tôt dans l'image, avant les golems) */
  /* l'ombre du Pisteur : elle ne se voit que près d'une lampe à ombre (les 4 cristaux des piliers, les 2 grandes torches). Les 2 projecteurs
     se posent sur les 2 lampes les plus proches ; la force de la 3e est retirée aux deux autres en douceur, pour qu'un échange ne se voie pas.
     Loin de tout : rien n'est recalculé et la forme qui reçoit l'ombre n'est même pas dessinée. */
  { const T = salle.ombres.slice().sort((a, b) => b.I - a.I), I3 = T[2] ? T[2].I : 0; let vue = false;
    for (const Pj of salle.proj) if (Pj.O !== T[0] && Pj.O !== T[1]) Pj.O = null;
    for (let k = 0; k < 2 && k < T.length; k++) if (!salle.proj.some(Pj => Pj.O === T[k])) { const Pj = salle.proj.find(Pj => !Pj.O); if (Pj) Pj.O = T[k]; }
    for (const Pj of salle.proj) {
      const O = Pj.O, I = O ? O.I * clamp((O.I - I3) / 0.2, 0, 1) : 0, l = Pj.l;
      if (I > 0) { l.position.copy(O.l.position); l.target.position.copy(O.l.cone.cible); l.target.updateMatrixWorld(); l.angle = O.l.cone.angle; l.distance = O.l.distance; l.decay = O.l.decay; vue = true; }
      l.shadow.intensity = I; l.shadow.needsUpdate = I > 0;
    }
    /* (les 3 premières images, Pisteur chargé : l'ombre est calculée et la forme dessinée une fois pour rien, force 0 — la carte graphique
       prépare ces dessins pendant le départ, pas au moment où on s'approche d'un cristal) */
    if (MOD && (salle.chaud = (salle.chaud || 0) + 1) <= 3) { vue = true; for (const Pj of salle.proj) Pj.l.shadow.needsUpdate = true; }
    for (const m of salle.recepteurs) m.visible = vue;
  }
  const e = fondMat.uniforms.etat.value; fondMat.uniforms.temps.value = t;
  if (!COMBAT) salle.portes.forEach((P, i) => {   // (le combat mène ses portes lui-même : rendu3d.js)
    let ouv = 0, al = 0;
    if (P.t >= 0) {
      P.t += dt; const u = P.t;
      al = u < 2 ? doux(u / 0.3) : u < 5.5 ? 1 - 0.6 * doux((u - 2.5) / 3) : 0.4 * (1 - doux((u - 5.5) / 0.6));
      ouv = u < 2 ? 0 : u < 2.5 ? doux((u - 2) / 0.5) : u < 5.5 ? 1 : 1 - doux((u - 5.5) / 0.6);
      if (u > 6.1) P.t = -1;
    }
    if (i === 0) { e.x = ouv; e.z = al; } else { e.y = ouv; e.w = al; }
    P.l.intensity = 34 * al * (0.8 + 0.2 * Math.sin(t * 9)) + 12 * ouv;
  });
}
if ($('bPortes')) $('bPortes').addEventListener('click', e => { e.preventDefault(); renforts(); });
if (PIST && !COMBAT) addEventListener('keydown', e => { if (e.key === 'p' || e.key === 'P') renforts(); });
/* ================= L'ARMURE DE GROSBEC, EN 3D (28 novembre ; Romain : la plus massive, 3,5 m, sur le seuil du temple) =================
   Le modèle Higgsfield (Meshy, d'après sa planche : origine/armure-base.glb), articulé, avec son mouvement d'attente (ralenti : il est lourd).
   - ses trois lanternes (les deux des épaules, celle de la poitrine) : une vraie lampe dans chacune, qui suit ses os, éclaire son armure,
     et un halo autour ; une lueur chaude sur les dalles à ses pieds (la place est peinte : ses lampes ne l'éclairent pas d'elles-mêmes) ;
   - son ombre : portée par la lumière du temple, dans son dos, elle s'étire vers nous sur la place ;
   - (le rayon doré d'Elyra dans son dos : enlevé le 28 novembre à 5 h 47 ; on ne le voyait pas d'ici). */
const armure = { m: null, mix: null, lampes: [], halos: [], os: [], dec: [] };
/* l'attente de Meshy a un genou qui démarre d'un coup (2° d'une image à l'autre, puis presque rien) : on lisse chaque piste dans le
   temps (deux passes d'un petit filtre 1-4-6-4-1), en tournant en rond (c'est une boucle : la dernière image est la première) */
function lisserBoucle(clip) {
  for (const k of clip.tracks) {
    const n = k.times.length - 1, d = k.getValueSize(), v = k.values; if (n < 6) continue;
    for (let passe = 0; passe < 2; passe++) {
      const src = v.slice(0), at = (i, c) => src[(((i % n) + n) % n) * d + c];
      for (let i = 0; i < n; i++) {
        if (d === 4) {   // (un quaternion : on aligne les signes sur le centre avant de moyenner)
          const q = [0, 0, 0, 0];
          [[-2, 1], [-1, 4], [0, 6], [1, 4], [2, 1]].forEach(([o, w]) => { let s = 0; for (let c = 0; c < 4; c++) s += at(i + o, c) * at(i, c); const sg = s < 0 ? -1 : 1; for (let c = 0; c < 4; c++) q[c] += sg * w * at(i + o, c); });
          const l = Math.hypot(...q); for (let c = 0; c < 4; c++) v[i * d + c] = q[c] / l;
        } else for (let c = 0; c < d; c++) v[i * d + c] = (at(i - 2, c) + 4 * at(i - 1, c) + 6 * at(i, c) + 4 * at(i + 1, c) + at(i + 2, c)) / 16;
      }
      for (let c = 0; c < d; c++) v[n * d + c] = v[c];   // (la dernière = la première)
    }
  }
}
if (NUIT) {
  const place = new THREE.Group(); place.position.copy(G(ARM.x, ARM.y, ARM.z)); monde.add(place);
  const HAUT = 3.6;   // (3,5 m ; 1 pas ≈ 0,97 m)
  const piv = new THREE.Group(); piv.rotation.x = Math.PI / 2; place.add(piv);   // (les modèles glTF ont la hauteur en y ; il nous fait face)
  // la lueur de ses lanternes sur les dalles
  const lueurSol = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: toile(128, 128, x => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,190,90,.55)'); g.addColorStop(0.45, 'rgba(255,150,60,.18)'); g.addColorStop(1, 'rgba(255,120,40,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); }), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }));
  lueurSol.scale.set(5.5, 3.4, 1); lueurSol.position.copy(G(ARM.x, ARM.y + 2.0, ARM.z + 0.02));   // (5 h 50 : poussée devant lui ; centrée à 80 cm, elle éclaircissait le sol juste sous ses pieds, et il avait l'air de flotter)
  lueurSol.renderOrder = -8; monde.add(lueurSol); armure.lueurSol = lueurSol;
  // son ombre : une lumière qui ne sert qu'à ça (aucune clarté), depuis le temple, dans son dos ; elle ne voit que les abords de l'armure
  const lo = new THREE.DirectionalLight(0xffffff, 0); lo.position.copy(G(ARM.x - 0.4, ARM.y - 4, ARM.z + 4.5)); lo.target.position.copy(G(ARM.x, ARM.y + 2.5, ARM.z)); monde.add(lo, lo.target);
  const palier = new THREE.Mesh(new THREE.PlaneGeometry(8, 4.4), new THREE.ShadowMaterial({ opacity: 0.64 })); palier.receiveShadow = true; palier.position.copy(G(ARM.x, -8.1, ARM.z + 0.003)); monde.add(palier);   // (le palier en haut des marches, du seuil de la porte au haut des marches : il reçoit son ombre)
  // (une ombre de contact, sombre et douce, juste sous les pieds : c'est elle qui la pose sur le sol)
  const contact = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: toile(128, 128, x => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(0,0,0,.5)'); g.addColorStop(0.5, 'rgba(0,0,0,.25)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); }), transparent: true, depthWrite: false, toneMapped: false }));
  contact.scale.set(2.6, 1.5, 1); contact.position.copy(G(ARM.x, ARM.y + 0.1, ARM.z + 0.006)); contact.renderOrder = -7; monde.add(contact);
  lo.shadow.camera.layers.set(2);   // (elle ne dessine que l'armure : le héros n'approche jamais du palier)
  lo.castShadow = true; lo.shadow.mapSize.set(1024, 1024); Object.assign(lo.shadow.camera, { left: -3.6, right: 3.6, top: 3.6, bottom: -3.6, near: 1, far: 9.3 }); lo.shadow.bias = -0.0006; lo.shadow.radius = 4; lo.shadow.camera.updateProjectionMatrix();   // (far 9,3 : l'ombre s'arrête au bord du palier ; plus loin, elle retombait sur la place, 2 m plus bas, au pied des marches)
  // (le rayon d'Elyra dans son dos : enlevé à 5 h 47, Romain : « de toute façon on ne le voit pas là »)
  charger('armure.json', g => {
    const m = g.scene; armure.m = m;
    m.traverse(o => { if (o.isMesh) { o.castShadow = true; o.layers.enable(2); o.receiveShadow = false; o.frustumCulled = false; if (o.material) { o.material.envMapIntensity = 0.5; o.material.color.multiplyScalar(0.8); o.material.emissiveIntensity = 1;
        // (ses lanternes avaient l'air éteintes : le verre, le plus clair de sa carte de lueurs, brille trois fois plus ; l'or, un peu moins qu'avant)
        // (5 h 47, Romain : « que le jaune des lanternes de ses épaules devienne presque blanc » : sur elles seules — en haut, sur les côtés du
        //  modèle au repos —, le verre est poussé très fort, et le rendu le blanchit ; le reste garde les réglages d'avant)
        /* GROSBEC SE TRANSFORME À CHAQUE TIERS (Romain, 6 déc., 14 h 04 : « Grosbec, entre les phases, il est censé être une forme différente » ; go à 16 h 14 :
           « tu peux t'occuper du chantier de Grosbec qui se transforme au fur et à mesure des phases »). Bible § 18.14, points 5 et 7. Fait par programme, sur son
           modèle (0 crédit) : la matière de l'armure reçoit quatre réglages (armure.F), pilotés par avancerForme :
           - ventre (0 → 1) : le ventre s'ouvre — un trou aux bords déchiquetés, noir dedans, où brillent les tuyaux du drainage (dorés et rouges, l'énergie y coule) ;
             le bord du métal arraché reste rouge ;
           - cache : les plaques qui suivent ces os-là ne sont plus dessinées (troisième tiers : l'avant-bras et la main droits, une lamelle de la jupe) ;
           - fissures, eteint, rouge : l'armure s'éteint (ses lanternes, son or), se fissure de rouge, et l'énergie du ventre vire au rouge. */
        armure.F = { ventre: { value: 0 }, fissures: { value: 0 }, eteint: { value: 0 }, rouge: { value: 0 }, tempsF: { value: 0 }, cache: { value: new THREE.Vector4(-1, -1, -1, -1) } };
        o.material.onBeforeCompile = sh => {
          Object.assign(sh.uniforms, armure.F);
          sh.vertexShader = 'varying vec3 vPosM;\nuniform vec4 cache;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n  vPosM = position;')
            .replace('#include <project_vertex>', ['#include <project_vertex>', '#ifdef USE_SKINNING',
              '  { float osF = dot(skinIndex, step(0.5, skinWeight)); vec4 dF = abs(vec4(osF) - cache); if (min(min(dF.x, dF.y), min(dF.z, dF.w)) < 0.5) gl_Position = vec4(2.0, 2.0, 2.0, 1.0); }', '#endif'].join('\n'));
          sh.fragmentShader = 'varying vec3 vPosM;\nuniform float ventre; uniform float fissures; uniform float eteint; uniform float rouge; uniform float tempsF;\n' + sh.fragmentShader.replace('#include <color_fragment>', [
            '#include <color_fragment>',
            '  float dansV = 0.0, bordV = 0.0; vec2 dvF = (vPosM.xy - vec2(0.0, 1.70)) / vec2(0.27, 0.28);',
            '  if (ventre > 0.004 && vPosM.z > 0.08) { float aF = atan(dvF.y, dvF.x), rF = length(dvF) * (1.0 + 0.14 * sin(aF * 7.0 + 1.3) + 0.08 * sin(aF * 13.0));',
            '    dansV = 1.0 - smoothstep(ventre * 0.9, ventre, rF); bordV = (1.0 - dansV) * (1.0 - smoothstep(ventre, ventre * 1.4 + 0.03, rF)); }',
            '  diffuseColor.rgb = mix(diffuseColor.rgb * (1.0 - 0.5 * eteint), vec3(0.012, 0.01, 0.014), dansV);'].join('\n')).replace('#include <emissivemap_fragment>', [
            '#include <emissivemap_fragment>',
            '  vec3 E0 = totalEmissiveRadiance; float lumE = max(E0.r, E0.g);',
            '  float verre = smoothstep(0.45, 0.85, lumE), epaule = smoothstep(2.44, 2.5, vPosM.y) * smoothstep(0.34, 0.4, abs(vPosM.x));',   // (armure en pièces, 2 déc. : les lanternes seules, au-dessus des épaulières ; plus bas, leurs fissures restent orange)
            '  vec3 Eblanc = vec3(1.0, 0.93, 0.8) * (2.5 + 8.0 * lumE);',   // (6 h : moitié moins fort, Romain : « j'ai un peu exagéré »)
            '  totalEmissiveRadiance = mix(E0 * (0.55 + 2.6 * verre), Eblanc, smoothstep(0.12, 0.45, lumE) * epaule);',
            '  totalEmissiveRadiance *= 1.0 - 0.85 * eteint;',
            '  if (dansV > 0.001) { float txF = dvF.x * 2.6, idF = floor(txF + 0.5), tubeF = pow(abs(cos(txF * 3.14159)), 5.0);',
            '    float couleF = 0.5 + 0.5 * sin(vPosM.y * 30.0 - tempsF * (5.0 + 2.0 * idF) + idF * 2.1), coeurF = exp(-dot(dvF, dvF) * 2.2) * (0.75 + 0.25 * sin(tempsF * 4.0));',
            '    vec3 ctF = mix(vec3(1.0, 0.6, 0.1), vec3(1.0, 0.09, 0.03), max(rouge, step(0.5, fract(idF * 0.5 + 0.25))));',
            '    totalEmissiveRadiance = mix(totalEmissiveRadiance, ctF * (tubeF * (0.3 + 1.0 * couleF) * 1.3 + coeurF * 0.3), dansV); }',   // (pas plus fort : au-delà, le rendu blanchit tout et on ne voit plus les tuyaux)
            '  totalEmissiveRadiance += vec3(1.0, 0.28, 0.03) * bordV * 1.25 * (0.8 + 0.2 * sin(tempsF * 9.0 + vPosM.x * 30.0));',
            '  if (fissures > 0.004) { float crF = abs(sin(vPosM.x * 9.0 + 2.0 * sin(vPosM.y * 7.0 + 1.3)) * sin(vPosM.y * 8.0 + 2.0 * sin(vPosM.z * 9.0 + vPosM.x * 3.0 + 0.7)));',
            '    totalEmissiveRadiance += vec3(1.0, 0.11, 0.02) * (1.0 - smoothstep(0.0, 0.045, crF)) * fissures * (0.85 + 0.4 * sin(tempsF * 3.0 + vPosM.y * 5.0)) * (1.0 - dansV); }'].join('\n')); }; } } });
    m.scale.setScalar(HAUT / 3.0); piv.add(m);   // (le modèle fait 3 m ; 1 pas ≈ 0,97 m, comme le Barde)
    // ses lanternes : on les place sur la pose de repos, puis elles suivent les os
    m.updateMatrixWorld(true);
    const os = n => m.getObjectByName(n), buste = os('Spine'), gauche = os('LeftEpauliere') || os('LeftShoulder'), droite = os('RightEpauliere') || os('RightShoulder');   // (les lanternes suivent l'épaule, qui pivote un peu avec le bras ; le disque de la poitrine, la cuirasse : chez Meshy, « Spine » est le haut du buste)
    const coteG = Math.sign(piv.worldToLocal(os('LeftShoulder').getWorldPosition(new THREE.Vector3())).x) || 1;
    const cibles = [[gauche, new THREE.Vector3(0.60 * coteG, 2.62, 0.03), 0xffe2b0, 8, 4.2], [droite, new THREE.Vector3(-0.60 * coteG, 2.62, 0.03), 0xffe2b0, 8, 4.2], [buste, new THREE.Vector3(0, 2.11, 0.46), 0xffb050, 6, 3.2]];   // (les épaules : lampes presque blanches et plus fortes)
    for (const [o, p, coul, I, dist] of cibles) {
      const monde_ = piv.localToWorld(p.clone().multiplyScalar(HAUT / 3.0)), loc = o.worldToLocal(monde_.clone());
      const l = new THREE.PointLight(coul, I, dist, 1.6); l.userData.I = I; monde.add(l); armure.lampes.push(l); armure.os.push([o, loc]);
      const epaule = armure.halos.length < 2, hl = sprite(texLueur(epaule ? 'rgba(255,236,196,.9)' : 'rgba(255,200,110,.85)'), epaule ? 1.5 : 1.0, true); hl.userData.o = epaule ? 0.5 : 0.85; if (epaule) { hl.material.depthTest = false; hl.renderOrder = 5; } monde.add(hl); armure.halos.push(hl);   // (la lueur des épaules passe devant le verre, comme un éblouissement)
    }
    armure.locPilote = buste.worldToLocal(piv.localToWorld(new THREE.Vector3(0, 2.8, 0.55).multiplyScalar(HAUT / 3.0)));   // (7 déc. : au troisième tiers, la lampe du disque cassé éclaire Grosbec aux commandes, de face)
    // L'ARMURE EN PIÈCES RIGIDES (Romain, 2 déc. : « chaque élément séparé » — avant, « elle s'étire ») : chaque pièce suit un seul os et ne
    // se déforme plus. Les « suiveurs » : l'épaulière (et sa lanterne) ne suit qu'en partie l'épaule, les lamelles de la jupe ne suivent
    // qu'en partie la cuisse — sinon la lanterne viendrait cogner le casque quand il lève les bras. Le fichier dit qui suit qui, et de combien.
    armure.suiveurs = []; m.traverse(o => { if (o.userData && o.userData.suit) { const c = m.getObjectByName(o.userData.suit); if (c) armure.suiveurs.push([o, c, o.quaternion.clone(), o.userData.part]); } });
    // ses deux bandes de tissu rouge dans le dos (la planche de Romain : deux bandes, une attache dorée en haut) : du vrai tissu, qui pend
    // et suit ses gestes avec un temps de retard. Avant, elles faisaient partie de la peau et se tordaient en zigzag.
    if (armure.suiveurs.length) { const N = 10, ech = HAUT / 3.0, L = 1.84 * ech / (N - 1);
      const tex = toile(64, 512, x => { const g = x.createLinearGradient(0, 0, 64, 0); g.addColorStop(0, '#4a0c16'); g.addColorStop(0.18, '#741422'); g.addColorStop(0.5, '#841928'); g.addColorStop(0.82, '#741422'); g.addColorStop(1, '#4a0c16'); x.fillStyle = g; x.fillRect(0, 0, 64, 512);
        const o = x.createLinearGradient(0, 0, 0, 512); o.addColorStop(0, 'rgba(0,0,0,0)'); o.addColorStop(1, 'rgba(0,0,0,.28)'); x.fillStyle = o; x.fillRect(0, 0, 64, 512);
        x.fillStyle = '#c9983c'; x.fillRect(0, 0, 64, 34); x.fillStyle = '#e8c05a'; x.fillRect(3, 3, 58, 26); x.fillStyle = '#9a6f22'; for (const cx of [18, 46]) { x.beginPath(); x.arc(cx, 16, 5, 0, 7); x.fill(); } x.fillStyle = '#7a5518'; x.fillRect(0, 32, 64, 3); });
      const pt = (x, y, z) => buste.worldToLocal(piv.localToWorld(new THREE.Vector3(x, y, z).multiplyScalar(ech)));
      armure.capes = [1, -1].map(c => { const geo = new THREE.BufferGeometry(), uv = new Float32Array(N * 4), ind = [];
        for (let i = 0; i < N; i++) { uv[i * 4] = 0; uv[i * 4 + 1] = 1 - i / (N - 1); uv[i * 4 + 2] = 1; uv[i * 4 + 3] = 1 - i / (N - 1); if (i < N - 1) ind.push(i * 2, i * 2 + 2, i * 2 + 1, i * 2 + 1, i * 2 + 2, i * 2 + 3); }
        geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 6), 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setIndex(ind);
        const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, side: THREE.DoubleSide, roughness: 0.92, metalness: 0, envMapIntensity: 0.4 })); mesh.frustumCulled = false; mesh.castShadow = true; mesh.layers.enable(2); monde.add(mesh);
        return { a: pt(c * 0.335, 2.10, -0.345), b: pt(c * 0.465, 2.10, -0.345), mesh, p: null, q: null, N, L, l0: 0.13 * ech, l1: 0.18 * ech, c }; });   // (a, b : les deux coins de l'attache, sur le dos de la cuirasse)
      // (ce que le tissu ne traverse pas : le bassin, le ventre, le dos, les cuisses, les tibias — des boules qui suivent les os)
      armure.corps = [['Hips', null, 0.40], ['Spine02', null, 0.40], ['Spine01', null, 0.42], ['Spine', null, 0.44], ['LeftUpLeg', null, 0.30], ['RightUpLeg', null, 0.30], ['LeftUpLeg', 'LeftLeg', 0.27], ['RightUpLeg', 'RightLeg', 0.27], ['LeftLeg', null, 0.25], ['RightLeg', null, 0.25], ['LeftLeg', 'LeftFoot', 0.22], ['RightLeg', 'RightFoot', 0.22]]
        .map(([a, b, r]) => ({ a: os(a), b: b ? os(b) : null, r: r * ech, p: new THREE.Vector3() })).filter(k => k.a);
    }
    if (g.animations.length) {   // son attente (Idle_02, choisi par Romain), ralentie : il est lourd ; elle le tourne d'environ 25° : on le remet face aux héros
      lisserBoucle(g.animations[0]);
      armure.mix = new THREE.AnimationMixer(m); const a = armure.mix.clipAction(g.animations[0]); a.timeScale = 0.7; a.play(); armure.attente = a;
      const k = g.animations[0].tracks.find(k => k.name === 'Hips.quaternion');
      if (k) { let y = 0, w = 0; for (let i = 0; i < k.values.length; i += 4) { y += k.values[i + 1]; w += k.values[i + 3]; } m.rotation.y = -2 * Math.atan2(y, w); } armure.lacet0 = m.rotation.y; armure.vise = 0;
    }
    // ses pieds, tenus au sol (Romain, 5 h 47 : « image par image, les pieds flottent un peu ») : les sommets du dessous de chaque pied ;
    // à chaque image, on mesure où ils sont et on remet le pied sur le palier, à la même place
    { const S = []; m.traverse(o => { if (o.isSkinnedMesh) S.push(o); }); const P = S[0];
      if (P) { const pos = P.geometry.attributes.position, sw = P.geometry.attributes.skinWeight, si = P.geometry.attributes.skinIndex, noms = P.skeleton.bones.map(b => b.name), so = { L: [], R: [] };
        let y0 = 1e9, y1 = -1e9; for (let i = 0; i < pos.count; i++) { const y = pos.getY(i); if (y < y0) y0 = y; if (y > y1) y1 = y; }
        for (let i = 0; i < pos.count; i++) { if (pos.getY(i) > y0 + (y1 - y0) * 0.03) continue; let w = 0, b = 0; for (let k = 0; k < 4; k++) if (sw.getComponent(i, k) > w) { w = sw.getComponent(i, k); b = si.getComponent(i, k); }
          if (/^(Left|Right)(Foot|ToeBase)$/.test(noms[b])) so[noms[b][0]].push(i); }
        armure.peau = P; armure.pieds = [['L', 'LeftFoot'], ['R', 'RightFoot']].map(([c, n]) => ({ os: m.getObjectByName(n), sommets: so[c], cible: null, brut: null })).filter(p => p.os && p.sommets.length); } }
    armure.bras = [['LeftArm', 'LeftForeArm'], ['RightArm', 'RightForeArm']].map(([a, b]) => [m.getObjectByName(a), m.getObjectByName(b)]).filter(([a, b]) => a && b);
    /* GROSBEC ABÎMÉ, EN VRAIS MODÈLES (Romain, 6 déc., 18 h 36 : « les 3 modèles différents de Grosbec : le premier, c'est bon ; le deuxième un peu détruit ;
       le troisième très très abîmé ») : ses pièces refaites abîmées par Higgsfield (13 pièces), montées sur le même squelette (outils/armure/plan2.json, plan3.json).
       Chargées après lui, sans rien bloquer ; même squelette, même matière (le même programme de dessin : rien à préparer en jeu) ; avancerForme montre la bonne. */
    armure.peaux = { 1: armure.peau };
    for (const n of [2, 3]) charger('armure' + n + '.json', g2 => {
      const P0 = armure.peau; let s2 = null; g2.scene.traverse(o => { if (o.isSkinnedMesh && !s2) s2 = o; }); if (!P0 || !s2) return;
      const mt = s2.material; mt.envMapIntensity = 0.5; mt.color.multiplyScalar(0.8); mt.emissiveIntensity = n === 2 ? 2 : 1.4; mt.onBeforeCompile = P0.material.onBeforeCompile;   // (7 déc. : ses fissures rouges brillent plus fort : elles doivent se voir de loin)
      const q = new THREE.SkinnedMesh(s2.geometry, mt); q.name = 'armure' + n; q.position.copy(P0.position); q.quaternion.copy(P0.quaternion); q.scale.copy(P0.scale);
      q.castShadow = true; q.receiveShadow = false; q.layers.mask = P0.layers.mask; q.frustumCulled = false; q.visible = false; P0.parent.add(q); q.bind(P0.skeleton, P0.bindMatrix);
      for (const x of [mt.map, mt.emissiveMap, mt.metalnessMap, mt.roughnessMap]) if (x) try { rendu.initTexture(x); } catch (_) {}   // (ses images envoyées tout de suite : pas d'à-coup au changement de tiers)
      armure.peaux[n] = q;
    }, e => console.warn('armure' + n + '.json', e));
    // il parle (Stand_Talking_Angry, ralenti de moitié : de grands gestes lourds) : le bouton « 🗣 Grosbec » de l'essai
    // son coup de poing au sol (Charged_Ground_Slam, n° 127 ; Romain, 6 h 11 : « Go ») : refait par Higgsfield sur un squelette de 1,70 m,
    // transféré sur le nôtre (recaler.mjs) ; tourné pour qu'il frappe face aux héros, comme son attente
    const aligner = c => {   // (tourné comme son attente : face aux héros)
      const lacet = cl => { const k = cl.tracks.find(k => k.name === 'Hips.quaternion'); let y = 0, w = 0; for (let i = 0; i < k.values.length; i += 4) { y += k.values[i + 1]; w += k.values[i + 3]; } return 2 * Math.atan2(y, w); };
      const d = lacet(g.animations[0]) - lacet(c), qd = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), d), qk = new THREE.Quaternion(), vk = new THREE.Vector3();
      for (const k of c.tracks) { if (k.name === 'Hips.quaternion') for (let i = 0; i < k.values.length; i += 4) { qk.fromArray(k.values, i).premultiply(qd).toArray(k.values, i); }
        if (k.name === 'Hips.position') for (let i = 0; i < k.values.length; i += 3) { vk.fromArray(k.values, i).applyQuaternion(qd).toArray(k.values, i); } } };
    charger('armure-coup.json', p => { if (p.animations[0] && armure.mix) { const c = p.animations[0]; aligner(c);
      armure.coup = armure.mix.clipAction(c); armure.coup.setLoop(THREE.LoopOnce, 1); armure.coup.clampWhenFinished = false; armure.coup.timeScale = 0.85; } }, e => console.error(e));
    // l'appel des cristaux : il lève les deux mains (Charged_Spell_Cast, n° 125, refait par Higgsfield sur son squelette de 1,70 m, transféré
    // sur le nôtre ; Romain, 28 nov., après-midi : « il lève les deux mains, des éclairs dedans »)
    // la vague : il tape du pied (Angry_Ground_Stomp_2, n° 257, 8 crédits ; Romain : « ça sort de ses pieds » — « il tape des pieds »)
    charger('armure-pied.json', p => { if (p.animations[0] && armure.mix) { const c = p.animations[0]; aligner(c);
      armure.pied = armure.mix.clipAction(c); armure.pied.setLoop(THREE.LoopOnce, 1); armure.pied.clampWhenFinished = false; armure.pied.timeScale = 0.9; } }, e => console.error(e));
    // le deuxième tiers : il lève une main et la tient (mage_soell_cast, n° 129 ; la main gauche : le même mouvement dans un miroir)
    for (const [nom, fic] of [['mainG', 'armure-main-g.json'], ['mainD', 'armure-main-d.json']]) charger(fic, p => { if (p.animations[0] && armure.mix) { const c = p.animations[0]; aligner(c);
      armure[nom] = armure.mix.clipAction(c); armure[nom].setLoop(THREE.LoopOnce, 1); armure[nom].clampWhenFinished = false; armure[nom].timeScale = 0.7; } }, e => console.error(e));
    charger('armure-sort.json', p => { if (p.animations[0] && armure.mix) { const c = p.animations[0]; aligner(c);
      armure.sort = armure.mix.clipAction(c); armure.sort.setLoop(THREE.LoopOnce, 1); armure.sort.clampWhenFinished = false; armure.sort.timeScale = 0.8; } }, e => console.error(e));
    charger('armure-parle.json', p => { if (p.animations[0] && armure.mix) { const c = THREE.AnimationUtils.subclip(p.animations[0], 'parle', 0, 180, 30); c.tracks = c.tracks.filter(t => !t.name.startsWith('Hips.position'));   // (son film dure 21 s : on garde les 6 premières, environ 11 s à l'écran)
 armure.parle = armure.mix.clipAction(c); armure.parle.setLoop(THREE.LoopOnce, 1); armure.parle.clampWhenFinished = false; armure.parle.timeScale = 0.55; } }, e => console.error(e));
    pret('armure');
  }, e => { console.error(e); pret('armure'); });
}
const TEX_CONTACT = toile(128, 128, x => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(0,0,0,.92)'); g.addColorStop(0.45, 'rgba(0,0,0,.7)'); g.addColorStop(0.75, 'rgba(0,0,0,.25)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
const _vp = new THREE.Vector3(), _vh = new THREE.Vector3(), _dp = new THREE.Vector3(), _va = new THREE.Vector3(), _b1 = new THREE.Vector3(), _b2 = new THREE.Vector3(), _d1 = new THREE.Vector3(), _d2 = new THREE.Vector3(), _bas = new THREE.Vector3(0, 0, -1), _qw = new THREE.Quaternion(), _qb = new THREE.Quaternion(), _qp = new THREE.Quaternion();
function parleGrosbec() { if (!armure.parle || CP.t >= 0 || ZN.geste >= 0) return; armure.retourDe = armure.parle; armure.parle.reset().setEffectiveWeight(1).fadeIn(0.4).play(); armure.attente.fadeOut(0.4); armure.retour = armure.parle.getClip().duration / armure.parle.timeScale - 0.6; }   // (le retour à l'attente se compte avec le temps du jeu, plus avec une minuterie à part)
if ($('bParle')) $('bParle').addEventListener('click', e => { e.preventDefault(); parleGrosbec(); });
// Les deux bandes de tissu : une chaîne de points qui tombent, retenus l'un à l'autre (chaque point garde son élan, la longueur du tissu
// est tenue, il ne traverse ni le corps ni le palier). Le haut est cousu au dos de la cuirasse.
const _c1 = new THREE.Vector3(), _c2 = new THREE.Vector3(), _c3 = new THREE.Vector3(), _c4 = new THREE.Vector3();
function avancerCapes(dt) {
  for (const k of armure.corps) { k.a.getWorldPosition(k.p); if (k.b) { k.b.getWorldPosition(_c1); k.p.add(_c1).multiplyScalar(0.5); } monde.worldToLocal(k.p); }
  const sol = ARM.z + 0.03, n = Math.max(1, Math.min(5, Math.ceil(dt * 60))), h = dt / n;
  for (const C of armure.capes) {
    const bu = armure.capeOs || (armure.capeOs = armure.m.getObjectByName('Spine')); bu.localToWorld(_c1.copy(C.a)); monde.worldToLocal(_c1); bu.localToWorld(_c2.copy(C.b)); monde.worldToLocal(_c2);
    _c3.addVectors(_c1, _c2).multiplyScalar(0.5); _c4.subVectors(_c2, _c1).normalize();   // (le milieu de l'attache ; le sens de la largeur)
    if (!C.p || C.p[0].distanceTo(_c3) > C.L * 6) { C.p = []; C.q = []; for (let i = 0; i < C.N; i++) { C.p.push(new THREE.Vector3(_c3.x, _c3.y, _c3.z - i * C.L)); C.q.push(C.p[i].clone()); } C.h = 0; }
    if (dt > 0) for (let s = 0; s < n; s++) {
      const r = C.h > 0 ? h / C.h : 0; C.h = h;
      for (let i = 1; i < C.N; i++) { const p = C.p[i], q = C.q[i]; _c1.subVectors(p, q).multiplyScalar(0.975 * Math.min(r, 2)); q.copy(p); p.add(_c1); p.z -= 16 * h * h; }
      for (let it = 0; it < 5; it++) {
        C.p[0].copy(_c3);
        for (let i = 1; i < C.N; i++) { const a = C.p[i - 1], b = C.p[i]; _c1.subVectors(b, a); const l = _c1.length() || 1e-6, e = (l - C.L) / l; if (i === 1) b.addScaledVector(_c1, -e); else { a.addScaledVector(_c1, e * 0.5); b.addScaledVector(_c1, -e * 0.5); } }
        for (let i = 1; i < C.N; i++) { const p = C.p[i]; for (const k of armure.corps) { _c1.subVectors(p, k.p); const l = _c1.length(); if (l < k.r) p.addScaledVector(_c1, (k.r - l) / (l || 1e-6)); } if (p.z < sol) p.z = sol; }
      }
    }
    const pos = C.mesh.geometry.attributes.position;
    for (let i = 0; i < C.N; i++) { const p = C.p[i], a = C.p[Math.max(0, i - 1)], b = C.p[Math.min(C.N - 1, i + 1)];
      _c1.subVectors(b, a).normalize(); _c2.copy(_c4).addScaledVector(_c1, -_c4.dot(_c1)).normalize(); const w = (C.l0 + (C.l1 - C.l0) * i / (C.N - 1)) / 2;   // (la largeur, en travers du tissu)
      pos.setXYZ(i * 2, p.x - _c2.x * w, p.y - _c2.y * w, p.z - _c2.z * w); pos.setXYZ(i * 2 + 1, p.x + _c2.x * w, p.y + _c2.y * w, p.z + _c2.z * w); }
    pos.needsUpdate = true; C.mesh.geometry.computeVertexNormals();
  }
}
function avancerArmure(dt, t) {
  if (!armure.m) return;
  // (le mélangeur d'animations ne réécrit un os que si sa valeur a changé : au tour de boucle, l'attente garde la même pose deux ou trois
  //  images, et la correction des bras de l'image d'avant restait, puis se rajoutait : un saut des bras. On remet donc chaque bras comme
  //  le mouvement l'a laissé avant de mettre à jour, et on corrige après.)
  if (armure.bras) for (const B of armure.bras) if (B[2]) B[0].quaternion.copy(B[2]);
  if (armure.pieds) for (const p of armure.pieds) if (p.brut) p.os.position.copy(p.brut);
  if (armure.chocOk) for (const B of armure.chocOs) B.os.quaternion.copy(B.q);   // (le choc de l'image d'avant : retiré, comme pour les bras)
  if (armure.retour !== undefined && (armure.retour -= dt) <= 0) { armure.retour = undefined; armure.attente.reset().fadeIn(0.6).play(); (armure.retourDe || armure.parle).fadeOut(0.6); }
  if (armure.mix) armure.mix.update(dt);
  if (armure.choc) appliquerChoc(dt);   // (un sort l'a touché : il encaisse)
  if (armure.suiveurs) for (const [o, c, q0, k] of armure.suiveurs) o.quaternion.copy(q0).slerp(c.quaternion, k);   // (l'épaulière ne suit qu'en partie l'épaule, les lamelles la cuisse)
  armure.m.updateMatrixWorld(true);
  if (armure.bras) for (const B of armure.bras) (B[2] || (B[2] = new THREE.Quaternion())).copy(B[0].quaternion);
  const wA = armure.attente ? armure.attente.getEffectiveWeight() : 0;
  if (armure.pieds) for (const p of armure.pieds) {   // chaque pied : le dessous sur le palier (z du palier), et à la place qu'il avait à la première image
    (p.brut || (p.brut = new THREE.Vector3())).copy(p.os.position);
    let zmin = 1e9, sx = 0, sy = 0; for (const i of p.sommets) { armure.peau.getVertexPosition(i, _vp); armure.peau.localToWorld(_vp); monde.worldToLocal(_vp); if (_vp.z < zmin) zmin = _vp.z; sx += _vp.x; sy += _vp.y; }
    sx /= p.sommets.length; sy /= p.sommets.length;
    if (!p.cible) { p.cible = new THREE.Vector3(sx, sy, ARM.z);   // (et une ombre de contact bien noire sous ce pied : elle le colle au palier)
      p.ombre = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: TEX_CONTACT, transparent: true, depthWrite: false, toneMapped: false })); p.ombre.scale.set(0.95, 0.85, 1); p.ombre.renderOrder = -6; monde.add(p.ombre); }
    const dz = p.cible.z - zmin; _dp.set((p.cible.x - sx) * wA, (p.cible.y - sy) * wA, dz > 0 ? dz : dz * wA);   // (un pied qui se lève dans un autre mouvement n'est pas rabattu)
    if (_dp.length() > 0.25) _dp.setLength(0.25);   // (quand il parle, son animation fait un vrai pas : on le laisse faire, on ne tient que la hauteur)
    p.os.getWorldPosition(_va); monde.worldToLocal(_va).add(_dp); monde.localToWorld(_va); p.os.parent.worldToLocal(_va); p.os.position.copy(_va); p.os.updateMatrixWorld(true);
    p.ombre.position.set(sx + _dp.x, sy + _dp.y - 0.04, ARM.z + 0.008);
  }
  // (la correction suit le poids de l'attente : quand il parle, elle s'efface en douceur, et revient de même ; avant, elle se coupait d'un coup)
  const wC = armure.coup ? armure.coup.getEffectiveWeight() * (armure.coup.isRunning() ? 1 : 0) : 0, wS = armure.sort ? armure.sort.getEffectiveWeight() * (armure.sort.isRunning() ? 1 : 0) : 0, wP = armure.pied ? armure.pied.getEffectiveWeight() * (armure.pied.isRunning() ? 1 : 0) : 0, bas = 0.4 * wA + 0.33 * wC + 0.25 * wS + 0.3 * wP;   // (pendant le coup de poing : ses bras montent un tiers moins haut ; levés à la verticale, l'aisselle s'étirait)
  if (armure.bras && bas > 0.001) for (const [bras, avant] of armure.bras) {   // les bras redescendent d'un tiers vers le bas (Romain : « comme s'il tenait quelque chose »)
    bras.getWorldPosition(_b1); avant.getWorldPosition(_b2); _d1.subVectors(_b2, _b1).normalize(); _d2.copy(_d1).lerp(_bas, bas).normalize();
    _qw.setFromUnitVectors(_d1, _d2); bras.getWorldQuaternion(_qb); bras.parent.getWorldQuaternion(_qp);
    bras.quaternion.copy(_qp.invert().multiply(_qw.multiply(_qb))); bras.updateMatrixWorld(true);
  }
  if (armure.capes) avancerCapes(dt);
  armure.os.forEach(([o, loc], i) => { const pil = i === 2 && FORME.reel && FORME.voulu === 3 && armure.locPilote; o.localToWorld(_va.copy(pil ? armure.locPilote : loc)); monde.worldToLocal(_va); armure.lampes[i].position.copy(_va); armure.halos[i].position.copy(_va);
    const f = 0.92 + 0.08 * Math.sin(t * (5.1 + i) + i * 2) * Math.sin(t * 2.3 + i); const eL = LUMS_TIERS[FORME.reel ? FORME.voulu : 0] ? LUMS_TIERS[FORME.voulu][i] : 1 - 0.75 * FORME.t3 * (i < 2 ? 1 : 0.3);   /* (7 déc. : avec ses vrais modèles abîmés, ses lanternes et son disque sont cassés : ils éclairent moins, ou plus du tout) */ armure.lampes[i].intensity = armure.lampes[i].userData.I * f * (pil ? 0.55 : eL); armure.halos[i].material.opacity = pil ? 0 : armure.halos[i].userData.o * f * eL; });   // (troisième tiers : les lanternes de ses épaules s'éteignent presque)
  armure.lueurSol.material.opacity = 0.85 + 0.15 * Math.sin(t * 2.3);
}

/* ================= LE PREMIER TIERS DE LA PHASE 2 : DEUX SORTS — LES CRISTAUX, PUIS LA VAGUE DE FEU =================
   (28 novembre après-midi ; refait à 17 h 19, Romain par écrit : « Ok, vas-y, fais-moi toutes ces modifs », après ses retours à la voix)
   Le sort des cristaux (bouton « 💎 Cristaux », touche C) :
   - Grosbec ramasse l'énergie devant sa poitrine puis lance les deux mains au-dessus de sa tête, des éclairs violets dedans ;
   - six taches sombres apparaissent sur la place, l'une après l'autre, petites, et grandissent ; dès qu'une tache a sa taille, « bam » :
     son cristal tombe du haut de l'écran en quatre images, avec un grand flou de bougé, net d'un coup à l'impact ;
   - l'impact (sa vidéo sur fond vert, détourée à la main, deux fois plus vite : les cailloux n'étaient pas au ralenti par hasard) : rochers,
     poussière, la secousse ; le cratère est dans le sol même, centré sur le pied du cristal ; les cailloux ont la couleur du cratère ;
   - les cristaux restent plantés jusqu'à la vague (Romain : « deux sorts séparés »).
   Le sort de la vague (bouton « 🔥 Vague », touche V ; seulement quand les cristaux sont plantés : jamais de vague sans abri) :
   - Grosbec tape du pied (Angry_Ground_Stomp_2) ; la fournaise part quand son pied touche le palier, puis la vidéo de la vague de Romain ;
   - derrière chaque cristal, l'abri en goutte couchée, son bord en flamme vivante ; le cratère assombrit le sol rougi, puis il est mangé
     en suivant le bord des flammes (la rotoscopie de sa vidéo) ; les cailloux du pied prennent la lumière du sol, le cristal à peine ; les
     flammes passent sur son pied ; le Barde prend la lumière de la vague là où il est (plus sombre dans l'abri) ;
   - le feu s'éteint complètement, puis chaque cristal se brise, ses morceaux tombent et disparaissent.
   Pas de coup de poing tant qu'un cristal est planté ; dès les trois dernières images du bris, il peut frapper (« pour que ça enchaîne »). */
const CR = { N: 6, haut: 3.0, rayon: 0.55, abri: 1.0, cratere: 2.2 };
const OMBRE_CR = 2 * 1.115 * CR.cratere - 0.5;   // (la largeur de l'ombre qui annonce un cristal, à la fin : un peu plus que le cratère)
const CR_PX = 340 / CR.haut, CR_W = 432 / CR_PX, CR_H = 768 / CR_PX, CR_AU = 209 / 432, CR_AV = 1 - 640 / 768;   // (ses vidéos : 432 × 768 ; son pied, le milieu du tas de cailloux : (209, 640))
const IMPACT_FIN = 22 / 24, BRISE_FIN = 69 / 24, BRISE_CASSE = 40 / 24, CHUTE = 0.17, TRAINEE = 14;   // (CHUTE : quatre images ; la traînée du flou : jusqu'à 14 pas)
const SORT = { debut: 0.6, haut: 2.2, bas: 2.95 };   // (son mouvement : il ramasse l'énergie devant sa poitrine de 0,8 à 1,9 s, puis lance les deux mains au-dessus de sa tête à 2,1 s)
const PIED = { frappe: 0.78 };   // (le moment où son pied touche le palier, depuis le lancer de la vague — mesuré sur son mouvement)
const FIN = 6.4, ETEINT = 1.0, BRISE_T0 = FIN, VAGUE_BRULE = 1.0;   // (BRISE_T0 : depuis le 7 déc. à 22 h 17, le plus tard possible ; l'heure de chaque vague : briseDes)   // (7 déc., 18 h 52, Romain : « dès que le feu ne fait plus de dégâts après la vague de lave, direct tu lances l'animation des cristaux qui se brisent » ; avant : 1,25 s après)   // (tw : depuis le départ de la vidéo de la vague ; la place brûle jusqu'à FIN, puis s'éteint)
const vg = { t: -1, tc: -1, actifs: [], touche: 0, pret: false, tw: -1, braises: [], enchaine: null };
let aCharger = 1;
const charge = () => { if (--aCharger === 0) vg.pret = true; };
function videosJeu(chemin, n) {   // (lue d'un bloc, passée au lecteur par une adresse blob: : l'iPhone exige sinon un serveur qui sert les vidéos par morceaux ; n lecteurs du même fichier)
  const els = []; for (let i = 0; i < n; i++) { const el = document.createElement('video'); el.muted = true; el.loop = false; el.playsInline = true; el.setAttribute('playsinline', ''); el.preload = 'auto'; els.push(el); }
  aCharger++; fetch(els[0].canPlayType('video/mp4') ? chemin + '.mp4' : chemin + '.webm').then(r => r.blob()).then(b => { const u = URL.createObjectURL(b); for (const el of els) el.src = u; charge(); }).catch(e => { console.error(e); charge(); });
  return els.map(el => { const tex = new THREE.VideoTexture(el); tex.colorSpace = THREE.NoColorSpace;
    // (Romain, 5 déc. : « il y a une image où le cristal disparaît ». Le jeu passait au film avant que le film ait montré sa première image :
    // on voyait un instant sa vieille dernière image, vide. Maintenant on sait quand le film a vraiment une image : « vue » = une image
    // montrée depuis qu'on l'a lancé ; « image0 » = à l'arrêt sur sa première image, vérifiée — le cristal planté y est bien.)
    const V = { el, tex, parti: false, vue: false, image0: false, rvfc: 'requestVideoFrameCallback' in el };
    if (V.rvfc) { const f = () => { V.vue = true; el.requestVideoFrameCallback(f); }; el.requestVideoFrameCallback(f); }
    V.poser = () => { if (!V.parti && !el.seeking && el.readyState >= 2 && el.currentTime < 0.03 && !window.__sansImage0 && image0Bonne(el)) { V.image0 = true; tex.needsUpdate = true; } };   // (__sansImage0 : pour les essais, comme un appareil qui ne donne pas cette image)
    el.addEventListener('seeked', V.poser); el.addEventListener('loadeddata', V.poser);
    return V; });
}
const _sondeV = document.createElement('canvas'); _sondeV.width = _sondeV.height = 8; const _sondeX = _sondeV.getContext('2d', { willReadFrequently: true });
function image0Bonne(el) {   // (le film montre-t-il bien le cristal debout ? on lit le milieu du cristal, dans la moitié « opacité » de l'image)
  try { const w = el.videoWidth, hh = el.videoHeight; if (!w) return false; _sondeX.clearRect(0, 0, 8, 8); _sondeX.drawImage(el, w * (0.5 + CR_AU / 2) - 4, hh * (470 / 768) - 4, 8, 8, 0, 0, 8, 8);
    const d = _sondeX.getImageData(0, 0, 8, 8).data; let g = 0; for (let i = 1; i < d.length; i += 4) g += d[i]; return g / 64 > 150; } catch (_) { return false; }
}
function amorcer(V) {   // (iPhone, iPad : un film n'a aucune image tant qu'il n'a pas joué — on le lance et on l'arrête aussitôt, revenu sur sa première image)
  if (V.parti || V.image0 || V.amorce || window.__pilote) return; V.amorce = true;
  try { const pr = V.el.play(); if (pr && pr.then) pr.then(() => { V.amorce = false; if (!V.parti) { V.el.pause(); V.el.currentTime = 0; } }).catch(() => { V.amorce = false; }); else V.amorce = false; } catch (_) { V.amorce = false; }
}
const _fours = NUIT ? videosJeu('nuit/fournaise', 3) : null;   // (trois lecteurs du même film : la fournaise de la vague ; la flamme dans la main de Grosbec et celle des sorts qui le touchent — deuxième tiers)
const VID = NUIT ? { impact: videosJeu('nuit/cristaux/impact', CR.N), brise: videosJeu('nuit/cristaux/brise', 2), four: _fours[0], fourM: _fours[1], fourT: _fours[2] } : null;
const texJeu = (f, srgb) => (aCharger++, chargeur.load(f, t => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (!srgb) { t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; } else t.anisotropy = 4; charge(); }, undefined, charge));
const texPlante = NUIT ? texJeu('nuit/cristaux/cristal-plante.jpg', false) : null, texTombe = NUIT ? texJeu('nuit/cristaux/tomber.jpg', false) : null;
if (NUIT) fondMat.uniforms.cratere.value = texJeu('nuit/cristaux/cratere.png', true);
let LUM_FOUR = null; if (NUIT) fetch('nuit/fournaise.json').then(r => r.json()).then(j => { LUM_FOUR = j.lumiere; }).catch(() => {});
charge();
function jouerV(V, t, debut) {   // une vidéo du jeu, à l'instant t (en s) de son film ; debut : la lancer
  if (debut && !V.parti) { V.parti = true; V.vue = false; try { if (V.el.currentTime > 0.02 || V.el.ended) V.el.currentTime = 0; if (!window.__pilote) V.el.play().catch(() => {}); } catch (_) {} }
  if (window.__pilote) { try { const d = (V.el.duration || 9) - 0.04; if (Math.abs(V.el.currentTime - Math.min(t, d)) > 0.03) V.el.currentTime = Math.min(t, d); } catch (_) {} }
  if (V.image0) return true;   // (il attendait sur sa première image : la suite vient sans trou)
  if (window.__pilote) return (V.el.readyState >= 2 || V.el.seeking) && (V.el.currentTime > 0.02 || t < 0.1);
  return V.el.readyState >= 2 && (V.rvfc ? V.vue : !V.el.seeking && V.el.currentTime > 0.02);   // (sinon : seulement quand il a montré une image depuis son départ)
}
function arreter(V) {   // (arrêté et remis sur sa première image, pour la prochaine fois)
  V.parti = false; V.image0 = false;
  try { V.el.pause(); if (V.el.currentTime > 0.02 || V.el.ended) V.el.currentTime = 0; else V.poser(); } catch (_) {}
}
/* un panneau debout, tourné vers nous, de la profondeur de son pied : il cache ce qui est derrière lui, le héros devant le cache */
const VS_PANNEAU = 'uniform vec3 ancre; varying vec2 vU; void main(){ vU = uv; vec4 cp = projectionMatrix * modelViewMatrix * vec4(position, 1.0); vec4 ca = projectionMatrix * viewMatrix * vec4(ancre, 1.0); gl_Position = vec4(cp.xy, clamp(ca.z / ca.w, -1.0, 1.0) * cp.w, cp.w); }';
const GLSL_LIN = 'vec3 lin(vec3 c){ return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }\n';
const GEO_CR = [false, true].map(m => new THREE.PlaneGeometry(CR_W, CR_H).translate(((m ? 1 - CR_AU : CR_AU) - 0.5) * -CR_W, (CR_AV - 0.5) * -CR_H, 0));
const GEO_TOMBE = [false, true].map(m => new THREE.PlaneGeometry(CR_W, CR_H + TRAINEE).translate(((m ? 1 - CR_AU : CR_AU) - 0.5) * -CR_W, -CR_AV * CR_H + (CR_H + TRAINEE) / 2, 0));
/* les couleurs des cristaux (Romain, 7 déc., 15 h 29 : « que les cristaux ne soient pas tous bleus […] un peu plus de violet et de vert ») :
   la couleur des films tournée autour du gris — seulement ce qui est coloré (le cristal), pas le tas de cailloux gris à son pied */
const TEINTES_CR = [0, 0.62, -2.0], LUM_CR = [0xb98cff, 0xe08cff, 0x7cffa8];   // (bleu-violet d'origine, violet, vert)
const GLSL_TEINTE = 'vec3 tourne(vec3 c, float a){ const vec3 k = vec3(0.57735); float ca = cos(a); return max(c * ca + cross(k, c) * sin(a) + k * dot(k, c) * (1.0 - ca), 0.0); }\nvec3 teinter(vec3 c, float a){ if (abs(a) < 0.001) return c; float mx = max(c.r, max(c.g, c.b)), sat = (mx - min(c.r, min(c.g, c.b))) / max(mx, 0.001); return mix(c, tourne(c, a), smoothstep(0.12, 0.3, sat)); }\n';
function matCristal(miroir, pied, teinte) {   // (ses vidéos : la couleur à gauche, l'opacité à droite)
  return new THREE.ShaderMaterial({
    uniforms: { t: { value: texPlante }, ancre: { value: new THREE.Vector3() }, op: { value: 0 }, miroir: { value: miroir ? 1 : 0 }, sombre: { value: 0.9 }, teinteH: { value: teinte || 0 },
      vid: fondMat.uniforms.vid, refV: fondMat.uniforms.refV, vague: fondMat.uniforms.vague, tw: fondMat.uniforms.tw, fen: fondMat.uniforms.fen, ecran: { value: _ecran }, pied: { value: new THREE.Vector2(pied.u, pied.v) }, tPied: { value: 255 } },
    vertexShader: VS_PANNEAU,
    fragmentShader: GLSL_LIN + GLSL_TEINTE + `uniform sampler2D t; uniform float op; uniform float miroir; uniform float sombre; uniform float teinteH; varying vec2 vU;
      uniform sampler2D vid; uniform sampler2D refV; uniform float vague; uniform float tw; uniform vec4 fen; uniform vec2 ecran; uniform vec2 pied; uniform float tPied;
      vec2 uvVid(vec2 q){ return vec2(q.x / ${IMW.toFixed(1)}, 1.0 - (q.y - 250.0) / 1620.0); }
      void main(){
        float x = clamp(miroir > 0.5 ? 1.0 - vU.x : vU.x, 0.003, 0.997); vec2 a = vec2(x * 0.5, vU.y);
        float al = texture2D(t, a + vec2(0.5, 0.0)).g * op; if (al < 0.004) discard;
        vec3 c = teinter(lin(texture2D(t, a).rgb), teinteH) * sombre;   // (un peu plus sombre : la place est de nuit)
        if (vague > 0.001) {
          // la lumière du feu (Romain : « pas criard, naturel ») : le sol au pied du cristal, dans sa vidéo, comparé à la place de nuit ;
          // les cailloux prennent cette lumière comme le sol ; le cristal, qui brille de lui-même, à peine
          vec3 lv = vec3(0.0), lr = vec3(0.0);
          for (int i = 0; i < 5; i++) { vec2 o = vec2(float(i - 2) * 38.0, -12.0 + float(i - 2) * float(i - 2) * 4.0);
            lv += lin(texture2D(vid, uvVid(pied + o)).rgb); lr += lin(texture2D(refV, uvVid(pied + o)).rgb); }
          float gain = clamp((dot(lv, vec3(0.2126, 0.7152, 0.0722)) + 0.01) / (dot(lr, vec3(0.2126, 0.7152, 0.0722)) + 0.01), 1.0, 1.7);
          vec3 teinte = mix(lv / max(max(lv.r, lv.g), max(lv.b, 0.001)), vec3(1.0, 0.38, 0.14), 0.7);   // (la couleur du feu, tirée vers l'orange : jamais de jaune-vert)
          vec3 ratio = mix(vec3(1.0), teinte * gain, vague * smoothstep(1.0, 1.3, gain));
          float mx = max(c.r, max(c.g, c.b)), sat = (mx - min(c.r, min(c.g, c.b))) / max(mx, 0.001);
          float roc = clamp((0.3 - sat) / 0.12, 0.0, 1.0) * clamp((0.45 - mx) / 0.2, 0.0, 1.0);
          // (Romain, 5 déc. : « le cristal ne change pas du tout de couleur avec l'arrivée de la vague » — il ne prenait que 12 % de la lumière.
          // Maintenant, un reflet chaud : fort au pied, il s'efface vers la pointe ; son violet tire vers le rose orangé et ses facettes
          // claires renvoient le feu. Les cailloux, comme avant. Le film du bris passe par ce même calcul : la même teinte, au point près.)
          float force = vague * smoothstep(1.0, 1.3, gain), hb = (vU.y - ${CR_AV.toFixed(4)}) / ${(340 / 768).toFixed(4)}, hc = clamp(hb, 0.0, 1.0), basC = mix(1.0, 0.08, smoothstep(0.0, 0.9, hc));
          vec3 cri = c * mix(vec3(1.0), vec3(1.28, 0.86, 0.66), force * basC) + teinte * (0.03 + dot(c, vec3(0.2126, 0.7152, 0.0722))) * (gain - 1.0) * 0.95 * force * basC;
          // (le cristal : ce qui est au-dessus du tas de cailloux, ou bien violet vif ; le tas de cailloux garde exactement son calcul d'avant)
          float estCri = (1.0 - smoothstep(0.0, 0.35, roc)) * max(smoothstep(0.05, 0.15, hb), smoothstep(0.42, 0.6, sat) * smoothstep(0.1, 0.22, mx));
          c = mix(c * mix(vec3(1.0), ratio, mix(0.12, 0.8, roc)), cri, estCri);
          // les flammes passent sur son pied, une fois que le bord des flammes l'a atteint (la vidéo, là où est ce point de l'écran)
          vec2 e = gl_FragCoord.xy / ecran, q = vec2(mix(fen.x, fen.z, e.x), mix(fen.w, fen.y, e.y));
          vec3 vf = lin(texture2D(vid, uvVid(q)).rgb);
          float fl = smoothstep(0.45, 0.9, vf.r) * smoothstep(0.12, 0.45, vf.g), bas = smoothstep(${(CR_AV - 0.06).toFixed(4)}, ${(CR_AV - 0.01).toFixed(4)}, vU.y) * (1.0 - smoothstep(${(CR_AV + 0.02).toFixed(4)}, ${(CR_AV + 0.1).toFixed(4)}, vU.y));
          c += min(vf, vec3(0.75, 0.42, 0.18)) * fl * bas * vague * smoothstep(tPied + 8.0, tPied + 24.0, tw * 24.0) * 0.22;   // (une lumière de flammes qui vacille sur les cailloux, pas un aplat)
        }
        gl_FragColor = vec4(c, al);
        #include <colorspace_fragment>
      }`,
    transparent: true, depthWrite: false, depthTest: true, toneMapped: false
  });
}
function matTombe(miroir, teinte) {   // le cristal qui tombe du ciel : un grand flou de bougé (la traînée : là où il était un instant avant)
  return new THREE.ShaderMaterial({
    uniforms: { t: { value: texTombe }, ancre: { value: new THREE.Vector3() }, flou: { value: 0 }, miroir: { value: miroir ? 1 : 0 }, teinteH: { value: teinte || 0 } },
    vertexShader: VS_PANNEAU,
    fragmentShader: GLSL_LIN + GLSL_TEINTE + `uniform sampler2D t; uniform float flou; uniform float miroir; uniform float teinteH; varying vec2 vU;
      float h1(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      void main(){
        float x = clamp(miroir > 0.5 ? 1.0 - vU.x : vU.x, 0.003, 0.997), yy = vU.y * ${((CR_H + TRAINEE) / CR_H).toFixed(4)}, j = h1(gl_FragCoord.xy);
        vec3 acc = vec3(0.0); float aa = 0.0;
        for (int i = 0; i < 24; i++) { float y2 = yy - (float(i) + j) / 24.0 * flou;
          if (y2 > 0.0 && y2 < 1.0) { vec2 a = vec2(x * 0.5, y2); float al = texture2D(t, a + vec2(0.5, 0.0)).g; acc += lin(texture2D(t, a).rgb) * al; aa += al; } }
        aa /= 24.0; if (aa < 0.004) discard;
        gl_FragColor = vec4(teinter(acc / (aa * 24.0), teinteH) * 0.95, min(1.0, aa * 1.15));
        #include <colorspace_fragment>
      }`,
    transparent: true, depthWrite: false, depthTest: true, toneMapped: false
  });
}
function matDecal(map, coul) {   // (posé sur le sol, juste après la peinture : le héros marche dessus)
  return new THREE.MeshBasicMaterial({ map, color: coul, opacity: 0, transparent: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthTest: false, depthWrite: false, toneMapped: false });
}
const ombreChute = toile(64, 64, x => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(0,0,0,.8)'); g.addColorStop(0.55, 'rgba(0,0,0,.55)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });
/* la fournaise : deux panneaux de sa vidéo, l'un devant Grosbec (plus petit : les flammes cachent ses jambes), l'autre derrière lui (plus grand, retourné) */
function matFournaise(miroir, cache) {
  return new THREE.ShaderMaterial({
    uniforms: { t: { value: VID.four.tex }, ancre: { value: new THREE.Vector3() }, force: { value: 0 }, miroir: { value: miroir ? 1 : 0 }, cache: { value: cache } },
    vertexShader: VS_PANNEAU,
    fragmentShader: GLSL_LIN + `uniform sampler2D t; uniform float force; uniform float miroir; uniform float cache; varying vec2 vU;
      void main(){
        vec3 f = lin(texture2D(t, vec2(miroir > 0.5 ? 1.0 - vU.x : vU.x, vU.y)).rgb) * force; float L = max(f.r, max(f.g, f.b));
        if (L < 0.002) discard;
        gl_FragColor = vec4(f * 1.5, clamp(L * cache, 0.0, 0.92));   // (de la lumière qui s'ajoute ; le plus vif cache aussi ce qui est derrière)
        #include <colorspace_fragment>
      }`,
    transparent: true, depthWrite: false, depthTest: true, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor
  });
}
const FOUR = { devant: null, derriere: null };
if (NUIT) {
  for (const [nom, W, H, dy, mi, cache] of [['devant', 6.2, 3.5, 1.35, false, 0.55], ['derriere', 8.6, 4.85, -1.1, true, 0.25]]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(W, H).translate(0, (0.5 - 0.22) * H, 0), matFournaise(mi, cache)); m.frustumCulled = false; m.visible = false;
    m.position.copy(G(ARM.x, ARM.y + dy, ARM.z)); m.material.uniforms.ancre.value.copy(G(ARM.x, ARM.y + dy, ARM.z)); monde.add(m); FOUR[nom] = m;
  }
}
/* « quand le bord des flammes arrive ici » : la rotoscopie de la vague (outils/salle-nuit/rotoscopie.py), lue une fois pour savoir quand
   le héros, les cristaux, les cratères sont pris par les flammes */
let arrivee = null;
if (NUIT) { const im = new Image(); im.onload = () => { const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.drawImage(im, 0, 0); arrivee = { w: im.width, h: im.height, d: x.getImageData(0, 0, im.width, im.height).data }; }; im.src = 'nuit/arrivee.png'; }
function arriveFeu(x, y) {   // (en secondes depuis le début de la vidéo ; Infinity : jamais)
  if (!arrivee) return Infinity; const p = imgDe(x, y, 0), u = clamp(Math.floor(p.u / IMW * arrivee.w), 0, arrivee.w - 1), v = clamp(Math.floor(p.v / IMH * arrivee.h), 0, arrivee.h - 1);
  const a = arrivee.d[(v * arrivee.w + u) * 4]; return a >= 254 ? Infinity : a / 24;
}
/* la lumière de la vague sur le Barde (Romain : « tu as fait l'éclairage de Grosbec, mais pas du Barde ») : la couleur de la vidéo sous ses
   pieds, comparée à la place de nuit, lue sur une toute petite copie de l'image (96 × 36), une image sur six */
const LV = { toile: null, x: null, ref: null, n: 0 };
function lumiereVague(px, py) {
  if (!videoEl || videoEl.readyState < 2) return null;
  if (!LV.toile) { LV.toile = document.createElement('canvas'); LV.toile.width = 96; LV.toile.height = 36; LV.x = LV.toile.getContext('2d', { willReadFrequently: true }); }
  if (!LV.ref) { const im = refV.image; if (!im || !im.width) return null; LV.x.drawImage(im, 0, 0, 96, 36); LV.ref = LV.x.getImageData(0, 0, 96, 36).data; }
  if (LV.n++ % 6 === 0 || !LV.img) { try { LV.x.drawImage(videoEl, 0, 0, 96, 36); LV.img = LV.x.getImageData(0, 0, 96, 36).data; } catch (_) { return null; } }
  const i0 = clamp(Math.round(px / IMW * 96), 1, 94), j0 = clamp(Math.round((py - 250) / 1620 * 36), 1, 34), v = [0, 0, 0], r = [0, 0, 0], li = c => Math.pow(c / 255, 2.2);
  for (let j = j0 - 1; j <= j0 + 1; j++) for (let i = i0 - 1; i <= i0 + 1; i++) { const k = (j * 96 + i) * 4; for (let c = 0; c < 3; c++) { v[c] += li(LV.img[k + c]); r[c] += li(LV.ref[k + c]); } }
  return { v: v.map(a => a / 9), r: r.map(a => a / 9) };
}
const ABRI_FONDU = 0.9;
const debout = c => c.etat === 'plante' || c.etat === 'impact' || (c.etat === 'brise' && c.tb < BRISE_CASSE);
function cristalSurLeChemin(x0, y0, x1, y1) {   // (le premier cristal debout que coupe ce bout de trajet : l'endroit où la note le touche)
  const dx = x1 - x0, dy = y1 - y0, L2 = dx * dx + dy * dy, R = CR.rayon + 0.15; let mieux = null;
  for (const c of vg.actifs) { if (!debout(c)) continue; const fx = x0 - c.x, fy = y0 - c.y;
    if (fx * fx + fy * fy <= R * R) { if (!mieux || mieux.t > 0) mieux = { t: 0, x: x0, y: y0, c }; continue; }   // (déjà dedans : tiré tout contre lui)
    if (L2 < 1e-9) continue; const b = (fx * dx + fy * dy) / L2, cc = (fx * fx + fy * fy - R * R) / L2, d = b * b - cc; if (d < 0) continue;
    const t = -b - Math.sqrt(d); if (t >= 0 && t <= 1 && (!mieux || t < mieux.t)) mieux = { t, x: x0 + dx * t, y: y0 + dy * t, c }; }
  return mieux;
}
function contreCristal(x, y) { for (const c of vg.actifs) if (debout(c) && Math.hypot(x - c.x, y - c.y) < CR.rayon + 0.2) return true; return false; }
function formeAbri(c, x, y) {   // l'abri derrière ce cristal (la même forme que dans le fond, sans la flamme qui bouge) : < 0 dedans
  let ux = c.x - ARM.x, uy = c.y - ARM.y; const L = Math.hypot(ux, uy); ux /= L; uy /= L;
  const vx = x - c.x, vy = y - c.y, al = vx * ux + vy * uy - 0.45, pe = Math.abs(vx * uy - vy * ux), Rh = CR.abri, Lt = 4.4;
  return al < 0 ? Math.hypot(al, pe) - Rh : Math.max(pe - Rh * Math.pow(Math.max(0, 1 - al / Lt), 0.85), al - Lt);
}
function abrite(x, y) { for (const c of vg.actifs) if (debout(c) && formeAbri(c, x, y) < 0.12) return true; return false; }   // (7 déc. : 0,12 au lieu de −0,08 — le bord dessiné ondule ; à son bord, on est à l'abri)
/* (v2 de la partition, R 8 déc. 12 h 40 : « toujours le même combat ») : le hasard d'une attaque vient de SA graine (partition.js), donc il
   est le même sur toutes les tablettes et d'une partie à l'autre ; semer(k) : un morceau à part pour chaque chose tirée (les cristaux, leurs
   places, les rochers…), pour qu'une place refusée parce que le héros y était ne décale pas tout le reste. Sans graine (boutons d'essai) : Math.random. */
let RJ = null, GRAINE = null;
const alea = () => RJ ? RJ() : Math.random();
function semer(k) { RJ = GRAINE == null ? null : PART.alea(((GRAINE >>> 0) + k * 2654435761) >>> 0); }
function avecGraine(g, f) { GRAINE = g; semer(0); try { return f(); } finally { GRAINE = null; RJ = null; } }
function tirerPlaces() {   // six places au hasard sur la place : sur le sol libre, écartées, pas sur le héros
  if (window.__tirage) return window.__tirage;   // (pour les essais : [[x, y], …])
  const pris = [];
  for (let essai = 0; essai < 4000 && pris.length < CR.N; essai++) {
    const x = 0.6 + alea() * 19.8, y = 2.0 + alea() * 16.0, sep = essai < 2500 ? 3.6 : 2.8;
    if (caseDe(GR.libre, x, y) !== 1 || caseDe(GR.libre, x + 0.6, y) !== 1 || caseDe(GR.libre, x - 0.6, y) !== 1 || (crev.ouvert && dansCrevasse(x, y, 0.9))) continue;
    if (Math.hypot(x - h.x, y - h.y) < 2.4 || pris.some(p => Math.hypot(x - p[0], y - p[1]) < sep)) continue;
    pris.push([x, y]);
  }
  return pris;
}
/* ce qui est permis, et quand (les boutons suivent) */
const peutCristaux = () => NUIT && vg.pret && vg.tc < 0 && vg.t < 0 && !vg.actifs.length && CP.t < 0 && ZN.geste < 0 && !(vg.casseT >= 0);   // (ZN.geste : il lève une main — deuxième tiers ; la zone, elle, continue pendant ses autres sorts)
const peutVague = () => NUIT && vg.t < 0 && vg.tc < 0 && vg.actifs.length > 0 && vg.actifs.every(c => c.etat === 'plante') && CP.t < 0 && ZN.geste < 0 && !(vg.casseT >= 0);
const peutCoup = () => NUIT && CP.t < 0 && vg.tc < 0 && ZN.geste < 0 && !!CP.zones && !!armure.coup && vg.actifs.every(c => c.etat === 'fini' || (c.etat === 'brise' && c.tb >= BRISE_FIN - 3 / 24));
function etatBoutons() { const met = (id, ok) => { const b = $(id); if (b && b.classList.contains('fait') === ok) b.classList.toggle('fait', !ok); };
  met('bCristaux', peutCristaux()); met('bVague', peutVague()); met('bCoup', peutCoup()); met('bEnchaine', !vg.enchaine && peutCristaux()); }
function lancerCristaux() {
  if (!peutCristaux()) return;
  vg.tc = 0; vg.touche = 0; vg.casseApres = false; for (const V of [...VID.impact, ...VID.brise]) arreter(V);
  for (const V of VID.brise) amorcer(V);
  const melanger = l => { for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(alea() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; };   // (v2 : un vrai mélange, tiré de la graine)
  const ordre = melanger([0, 1, 2, 3, 4, 5]);
  const couleurs = melanger([0, 0, 1, 1, 2, 2]);   // (deux bleus, deux violets, deux verts, au hasard)
  semer(1); const places = tirerPlaces(); semer(2); lancerRochers(places); semer(3);
  places.forEach(([x, y], k) => {
    const miroir = k % 2 === 1, pied = imgDe(x, y, 0), cl = couleurs[k];
    const mesh = new THREE.Mesh(GEO_CR[miroir ? 1 : 0], matCristal(miroir, pied, TEINTES_CR[cl])); mesh.frustumCulled = false; mesh.visible = false; mesh.position.copy(G(x, y, 0)); monde.add(mesh);
    const tombe = new THREE.Mesh(GEO_TOMBE[miroir ? 1 : 0], matTombe(miroir, TEINTES_CR[cl])); tombe.frustumCulled = false; tombe.visible = false; monde.add(tombe);
    const ombre = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), matDecal(ombreChute, 0xffffff)); ombre.renderOrder = -8; ombre.position.copy(G(x, y, 0.01)); monde.add(ombre);
    const tT = 0.7 + ordre[k] * 0.22 + alea() * 0.1, dG = 1.15 + alea() * 0.3;   // (les taches : décalées, puis elles grandissent)
    const a = alea() * 6.283; fondMat.uniforms.crb.value[k].set(Math.cos(a), Math.sin(a), 0, 0); fondMat.uniforms.cra.value[k].set(x, y, CR.cratere, 0);
    vg.actifs.push({ k, x, y, grp: k % 2, cl, miroir, mesh, tombe, ombre, V: VID.impact[k], etat: 'tache', tT, tC: tT + dG, tI: tT + dG + CHUTE, tb: -9, ta: Infinity, braiseT: 0 });
  });
  // il ramasse l'énergie, puis lève les deux mains
  if (armure.sort) { armure.retourDe = armure.sort; armure.sort.reset().setEffectiveWeight(1).fadeIn(0.35).play(); armure.attente.fadeOut(0.35); if (armure.parle && armure.parle.isRunning()) armure.parle.fadeOut(0.3);
    armure.retour = armure.sort.getClip().duration / armure.sort.timeScale - 0.45; }
  vg.mains = prendre(0xb487ff, 0, 9); sonVoix('ciel'); son('cristauxAppel', { jusqua: SORT.haut });   // (il lève les mains au ciel : l'appel monte jusqu'à ce qu'elles soient en haut)
  try { CP.ecl.el.currentTime = 0; if (!window.__pilote) CP.ecl.el.play().catch(() => {}); } catch (_) {}
}
/* Quand les cristaux se brisent (7 déc., 22 h 17, Romain : « J'aimerais bien aussi que dès que la vague de lave est passée, tu lances les
   cristaux qui se cassent. ») Avant : à la fin du feu, 6,4 s après le départ de la vague (BRISE_T0). Depuis 20 h 28, un endroit ne brûle plus
   que pendant le passage de l'anneau (VAGUE_BRULE) : les cristaux n'ont plus à attendre. Ils craquent dès que l'anneau les a dépassés, et
   éclatent — ils ne protègent plus : BRISE_CASSE après — juste quand le feu a fini de passer sur leurs abris. Compté pour chaque vague,
   d'après la carte d'arrivée du feu et la forme de chaque abri. */
function briseDes() {
  let fA = 0, fC = 0;
  for (const c of vg.actifs) {
    const ac = arriveFeu(c.x, c.y); if (ac < 99) fC = Math.max(fC, ac);
    for (let y = c.y - 5.5; y <= c.y + 5.5; y += 0.3) for (let x = c.x - 5.5; x <= c.x + 5.5; x += 0.3) if (formeAbri(c, x, y) < 0.12) { const a = arriveFeu(x, y); if (a < 99) fA = Math.max(fA, a); }
  }
  return clamp(Math.max(fA + VAGUE_BRULE + 0.05 - BRISE_CASSE, fC + 0.4), 0.5, BRISE_T0);
}
function lancerVague() {
  if (!peutVague()) return;
  vg.t = 0; vg.tw = -1; vg.pris = 0; vg.coup30 = false; vg.passe = false; vg.secours = false; vg.tv = -1; vg.tvT = 0; vg.frappe = false; vg.lance = false; vg.sb = [0, 0]; vg.attB = [0, 0]; vg.sansFilm = [false, false]; vg.eteint = false;
  sonVoix('brulez'); son('vagueAnnonce');   // (7 déc., Romain : « il prévienne le sort […] Il crie brûlez. Et après, il tape du pied, et là, il y a la flamme qui arrive »)
  for (const c of vg.actifs) { c.ta = Infinity; c.mesh.material.uniforms.tPied.value = Math.min(254, arriveFeu(c.x, c.y - 0.6) * 24); }
  vg.briseT0 = briseDes();
  // il tape du pied : la fournaise part de là
  if (armure.pied) { armure.retourDe = armure.pied; armure.pied.reset().setEffectiveWeight(1).fadeIn(0.25).play(); armure.attente.fadeOut(0.25); if (armure.parle && armure.parle.isRunning()) armure.parle.fadeOut(0.3);
    armure.retour = armure.pied.getClip().duration / armure.pied.timeScale - 0.4; }
  if (videoEl) { try { videoEl.pause(); videoEl.currentTime = 0; } catch (_) {} }
}
/* la vidéo de la vague de Romain */
let videoEl = null, videoTex = null;
if (NUIT) {
  videoEl = document.createElement('video'); videoEl.muted = true; videoEl.loop = false; videoEl.playsInline = true; videoEl.setAttribute('playsinline', ''); videoEl.preload = 'auto';
  const fic = videoEl.canPlayType('video/mp4') ? 'nuit/vague.mp4' : 'nuit/vague.webm';
  fetch(fic).then(r => r.blob()).then(b => { videoEl.src = URL.createObjectURL(b); }).catch(e => console.error(e));
  videoTex = new THREE.VideoTexture(videoEl); videoTex.colorSpace = THREE.NoColorSpace;   // (décodée dans le shader : sinon, selon le navigateur, elle sort délavée)
  fondMat.uniforms.vid.value = videoTex;
  vg.feuL = new THREE.PointLight(0xff7a2a, 0, 6, 1.4); monde.add(vg.feuL);   // (la lumière de la vague sur le héros)
  vg.charge = new THREE.PointLight(0xff7428, 0, 13, 1.3); vg.charge.position.copy(G(ARM.x, ARM.y + 1.7, ARM.z + 0.45)); monde.add(vg.charge);   // (la fournaise éclaire Grosbec par en dessous)
}
/* LE COUP DE POING DE GROSBEC (Romain, 28 nov., 6 h 11 : « Go » ; sa vidéo de la zone dorée, faite à 1 h 11, envoyée à 6 h 19) :
   il frappe le palier ; sur la place, sa vidéo recalée : les fissures dorées s'ouvrent dans la moitié droite, puis la lumière jaillit
   du sol ; le Barde encore dans la zone à ce moment-là est projeté en l'air. (outils/salle-nuit/coup.py : recalage, zone, temps) */
const COUP_IMPACT = 1.82;   // (dans son film : son poing droit touche le palier ; mesuré sur la main, essai_coup.py)
// (deux zones, deux vidéos de Romain : à droite les fissures dorées et les colonnes de lumière, à gauche les fissures et l'explosion de roche ;
//  à chaque coup, Grosbec en tire une au hasard — Romain, 6 h 45 : « il en choisit qu'une seule, bien sûr » ; il se tourne vers elle, et les
//  éclairs de son gant ont la couleur de la zone : dorés à droite, orange feu à gauche)
const CP = { t: -1, zones: null, Z: null, lance: false, frappe: false, touche: false, eclat: null, cote: null };
function videoCoup(nom) { const el = document.createElement('video'); el.muted = true; el.loop = false; el.playsInline = true; el.setAttribute('playsinline', ''); el.preload = 'auto';
  fetch(el.canPlayType('video/mp4') ? 'nuit/' + nom + '.mp4' : 'nuit/' + nom + '.webm').then(r => r.blob()).then(b => { el.src = URL.createObjectURL(b); }).catch(e => console.error(e));
  const tx = new THREE.VideoTexture(el); tx.colorSpace = THREE.NoColorSpace; return { el, tex: tx }; }
if (NUIT) {
  fetch('nuit/coup.json').then(r => r.json()).then(j => { const Z = {};
    for (const [cote, z] of Object.entries(j.zones)) { const t = atob(z.zone), u = new Uint8Array(GR.nx * GR.ny); for (let i = 0; i < u.length; i++) u[i] = (t.charCodeAt(i >> 3) >> (7 - (i & 7))) & 1;
      const im = { gauche: [coupTexG, refG], droite: [coupTex, refD], centre: [coupTexC, refCe] }[cote] || [coupTex, refD];
      Z[cote] = Object.assign({}, z, { cases: u, img: im[0], ref: im[1], teinteC: new THREE.Color(...z.teinte) }, videoCoup(z.video)); }
    CP.zones = Z; }).catch(e => console.error(e));
  CP.lum = new THREE.PointLight(0xffc860, 0, 18, 1.2); monde.add(CP.lum);
  CP.eclat = sprite(texLueur('rgba(255,214,120,.95)'), 2.4, true); CP.eclat.material.opacity = 0; monde.add(CP.eclat);
  CP.lumPoing = new THREE.PointLight(0xffd080, 0, 7, 1.5); monde.add(CP.lumPoing);
  // les éclairs de son gant : une vidéo d'éclairs sur fond noir (Higgsfield, Seedance 2.5), en gris ; le noir s'efface, la teinte vient de la zone
  const ev = document.createElement('video'); ev.muted = true; ev.loop = true; ev.playsInline = true; ev.setAttribute('playsinline', ''); ev.preload = 'auto';
  fetch(ev.canPlayType('video/mp4') ? 'nuit/eclairs.mp4' : 'nuit/eclairs.webm').then(r => r.blob()).then(b => { ev.src = URL.createObjectURL(b); }).catch(e => console.error(e));
  const et = new THREE.VideoTexture(ev); et.colorSpace = THREE.NoColorSpace;
  const em = new THREE.ShaderMaterial({ uniforms: { t: { value: et }, teinte: { value: new THREE.Color(1, 0.82, 0.45) }, force: { value: 0 } }, transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, toneMapped: false,
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform sampler2D t; uniform vec3 teinte; uniform float force; varying vec2 vU; void main(){ float l = texture2D(t, vU).r; l = max(0.0, l - 0.06) / 0.94; l *= 1.0 - smoothstep(0.55, 0.98, length(vU - 0.5) * 2.0); vec3 c = teinte * l + vec3(1.0) * l * l * 0.8; gl_FragColor = vec4(c * force * 1.7, 1.0); }' });
  CP.ecl = { el: ev, mesh: new THREE.Mesh(new THREE.PlaneGeometry(1, 1), em), tourne: 0, quand: 0 }; CP.ecl.mesh.visible = false; CP.ecl.mesh.frustumCulled = false; CP.ecl.mesh.renderOrder = 6; scene.add(CP.ecl.mesh);
  CP.lumGant = new THREE.PointLight(0xffd080, 0, 7, 1.4); scene.add(CP.lumGant);
  // (la boule de lumière qui englobe son gant — Romain : « que ça fasse un peu cache-misère, que la lumière dépasse son gant » — : un cœur presque blanc,
  //  un grand halo de la couleur de la zone ; les éclairs en partent)
  CP.coeur = sprite(texLueur('rgba(255,255,250,1)'), 1, true); CP.halo = sprite(texLueur('rgba(255,255,255,.85)'), 1, true);
  for (const S of [CP.halo, CP.coeur]) { S.material.depthTest = false; S.renderOrder = 7; S.material.opacity = 0; scene.add(S); }
}
const dansZoneCoup = (x, y) => !!(CP.Z && caseDe(CP.Z.cases, x, y));
function coupDePoing(cote) {
  if (!peutCoup()) return;   // (pas tant qu'un cristal est planté ; dès les trois dernières images de son bris, oui)
  // (trois zones depuis le 5 décembre — Romain : « une version gauche, droite et au centre » ; au centre, ses deux vidéos montées : l'étincelle,
  //  les fissures, la colonne de lumière qui jaillit, enfle, éclaire toute la place et retombe ; outils/salle-nuit/centre/)
  //  (5 déc., 17 h : le premier tiers est validé — le premier coup d'une visite n'est plus forcé au centre : toujours au hasard entre les trois.)
  const cotes = Object.keys(CP.zones);
  CP.cote = cotes.includes(cote) ? cote : cotes[Math.floor(Math.random() * cotes.length)]; const Z = CP.Z = CP.zones[CP.cote];
  CP.halo.material.color.copy(Z.teinteC); fondMat.uniforms.jourT.value.copy(Z.teinteC);
  fondMat.uniforms.vidC.value = Z.tex; fondMat.uniforms.coupImg.value = Z.img; fondMat.uniforms.refC.value = Z.ref; fondMat.uniforms.coupR.value = 0; CP.ecl.mesh.material.uniforms.teinte.value.copy(Z.teinteC); CP.lumGant.color.copy(Z.teinteC);
  CP.t = 0; CP.lance = false; CP.frappe = false; CP.touche = false; CP.boum = false; CP.tf = undefined; armure.retourDe = armure.coup; CP.pan = CP.cote === 'gauche' ? -0.5 : CP.cote === 'droite' ? 0.5 : 0;
  sonVoix('genoux'); son('coupAnnonce', { jusqua: COUP_IMPACT / armure.coup.timeScale, pan: CP.pan * 0.5 });   // (7 déc. : son gant crépite de plus en plus fort, jusqu'au moment où le poing touche)
  // il vise la zone : tourné vers son milieu (un peu plus qu'en vrai, pour qu'on le voie bien)
  armure.vise = 1.6 * Math.atan2(Z.centre[0] - ARM.x, Z.centre[1] - ARM.y);
  armure.coup.reset().setEffectiveWeight(1).fadeIn(0.3).play(); armure.attente.fadeOut(0.3); if (armure.parle && armure.parle.isRunning()) armure.parle.fadeOut(0.3);
  armure.retour = armure.coup.getClip().duration / armure.coup.timeScale - 0.5;
  try { CP.ecl.el.currentTime = 0; if (!window.__pilote) CP.ecl.el.play().catch(() => {}); } catch (_) {}
  const b = $('bCoup'); if (b) b.classList.add('fait');
}
function avancerPoing(dt) {
  if (armure.m && armure.lacet0 !== undefined) {   // (il se tourne vers la zone pendant son coup, puis revient face aux héros)
    const cible = CP.t >= 0 && !(armure.retour !== undefined && armure.retour < 0.3) ? armure.vise : 0; armure.viseC = (armure.viseC || 0) + (cible - (armure.viseC || 0)) * Math.min(1, dt * 3);
    armure.m.rotation.y = armure.lacet0 + armure.viseC;
  }
  if (CP.t < 0) return; CP.t += dt;
  const I = CP.Z, imp = COUP_IMPACT / armure.coup.timeScale, vt = CP.t - (imp - I.fissures);   // (sa vidéo part pour que ses fissures s'ouvrent quand le poing touche)
  // les éclairs : ils crépitent sur son gant pendant qu'il arme, de plus en plus fort ; à l'impact, ils partent dans le sol
  const E = CP.ecl, main = armure.m.getObjectByName('RightHand');
  if (main) {
    main.getWorldPosition(_vh); E.mesh.position.copy(_vh); E.mesh.quaternion.copy(cam.quaternion);
    E.quand -= dt; if (E.quand <= 0) { E.quand = 0.12 + Math.random() * 0.12; E.tourne = Math.random() * 6.283; E.taille = 0.9 + Math.random() * 0.3; }
    E.mesh.rotateZ(E.tourne);
    const u = clamp(CP.t / imp, 0, 1), apres = CP.t - imp, f = apres < 0 ? (0.25 + 0.75 * u * u) * (0.8 + 0.2 * Math.random()) : Math.max(0, 1.4 * Math.exp(-apres * 7));
    E.mesh.scale.setScalar((2.2 + 2.6 * u) * E.taille * (apres > 0 ? 1 + apres * 2 : 1)); E.mesh.material.uniforms.force.value = f * 1.3; E.mesh.visible = f > 0.01;
    CP.lumGant.position.copy(_vh); CP.lumGant.intensity = 30 * f;
    const vac = 0.85 + 0.15 * Math.random(), fb = apres < 0 ? (0.45 + 0.55 * u) * vac : Math.max(0, Math.exp(-apres * 9));
    CP.coeur.position.copy(_vh); CP.coeur.scale.setScalar(0.8 + 1.1 * u); CP.coeur.material.opacity = fb;
    CP.halo.position.copy(_vh); CP.halo.scale.setScalar(1.8 + 2.8 * u); CP.halo.material.opacity = 0.9 * fb;
    if (apres < 0) { monde.worldToLocal(_va.copy(_vh)); const q = imgDe(_va.x, -_va.y, _va.z); fondMat.uniforms.jourO.value.set(q.u, q.v); fondMat.uniforms.jourR.value = 420 + 700 * u; fondMat.uniforms.jourA.value = (0.12 + 0.6 * u * u) * vac; }
    else { fondMat.uniforms.jourO.value.copy(fondMat.uniforms.coupO.value); fondMat.uniforms.jourR.value = 1000 + 900 * Math.min(1, apres * 3); fondMat.uniforms.jourA.value = 0.9 * Math.exp(-apres * 2.6); }   // (à l'impact : elle éclate au sol)
    if (window.__pilote && E.el.readyState >= 2) { try { const d = E.el.duration || 4; const c = CP.t % (d - 0.1); if (Math.abs(E.el.currentTime - c) > 0.05) E.el.currentTime = c; } catch (_) {} }
  }
  if (!CP.frappe && CP.t >= imp) {   // l'impact : le sol tremble, un éclat doré sous ses poings
    CP.frappe = true; fen.bouge = Math.max(fen.bouge, 1); son('coupImpact'); son('coupFissures', { jusqua: I.explosion - I.fissures, pan: CP.pan });   // (Romain : « d'abord, c'est des sortes de craquelures, puis le son, il monte, et après, boum »)
    const m = armure.m, a = m.getObjectByName('LeftHand'), b = m.getObjectByName('RightHand'); a.getWorldPosition(_vh); b.getWorldPosition(_va); _vh.add(_va).multiplyScalar(0.5); monde.worldToLocal(_vh);
    { const q = imgDe(_vh.x, -_vh.y, ARM.z); fondMat.uniforms.coupO.value.set(q.u, q.v); }   // (l'effet part de là où son poing touche le palier)
    CP.eclat.position.set(_vh.x, _vh.y, ARM.z + 0.3); CP.eclat.material.color.copy(I.teinteC); CP.lumPoing.position.set(_vh.x, _vh.y - 0.6, ARM.z + 0.8); CP.lumPoing.color.copy(I.teinteC); CP.tf = 0;
  }
  if (CP.frappe) fondMat.uniforms.coupR.value = 3200 * clamp((CP.t - imp) / 0.7, 0, 1) + 320;
  if (CP.tf !== undefined) { CP.tf += dt; const f = Math.exp(-CP.tf * 4); CP.eclat.material.opacity = f; CP.eclat.scale.setScalar(2.4 + CP.tf * 3); CP.lumPoing.intensity = 40 * f; }
  if (vt >= 0) {
    if (!CP.lance) { CP.lance = true; try { I.el.currentTime = 0; if (!window.__pilote) I.el.play().catch(() => {}); } catch (_) {} }
    if (window.__pilote) { try { const c = Math.min(vt, I.fin - 0.05); if (Math.abs(I.el.currentTime - c) > 0.03) I.el.currentTime = c; } catch (_) {} }
  }
  const ok = (I.el.readyState >= 2 || I.el.seeking) && I.el.currentTime > 0.03, env = vt < 0 ? 0 : Math.min(1, vt / 0.25) * (1 - doux((vt - (I.fin - 0.5)) / 0.5));
  fondMat.uniforms.coupSec.value = ok ? 0 : 1;   // (sans vidéo : la place au moment de l'explosion, en fondu autour de l'explosion)
  fondMat.uniforms.coup.value = ok ? env : env * clamp(1 - Math.abs(vt - I.pic) / 0.9, 0, 1);
  if (coupDevant) { const tv = ok ? I.el.currentTime : vt; coupDevant.material.uniforms.coupX.value = ok ? doux((tv - (I.explosion - 0.1)) / 0.25) : 1; }   // (avant l'explosion, des fissures seulement : rien devant le héros ; sans vidéo, l'image est celle de l'explosion)
  const ex = vt - I.explosion;   // (la lumière qui jaillit éclaire les héros et l'armure)
  CP.lum.color.copy(I.teinteC); CP.lum.position.copy(G(I.centre[0], I.centre[1], 1.6)); CP.lum.intensity = ex > 0 ? 90 * Math.exp(-ex * 1.5) * Math.min(1, ex / 0.25) : vt > 0 ? 10 * Math.min(1, vt / 0.6) : 0;
  if (ex >= 0 && !CP.boum) { CP.boum = true; son('coupBoum', { pan: CP.pan }); }
  if (ex > 0 && ex < 0.5) fen.bouge = Math.max(fen.bouge, 0.45);
  if (!CP.touche && ex >= 0 && ex < (I.fenetre || 0.6) && dansZoneCoup(h.x, h.y)) { CP.touche = true; projeter(); blesser(60); }   // (fenetre : au centre, la colonne dure plus longtemps — on est touché tant qu'elle est là)   // (encore dans la zone quand ça jaillit : projeté)
  if (vt >= I.fin) { CP.t = -1; CP.tf = undefined; CP.eclat.material.opacity = 0; CP.lumPoing.intensity = 0; fondMat.uniforms.coup.value = 0; CP.lum.intensity = 0; CP.ecl.mesh.visible = false; CP.lumGant.intensity = 0; CP.coeur.material.opacity = 0; CP.halo.material.opacity = 0; fondMat.uniforms.jourA.value = 0;
    try { I.el.pause(); CP.ecl.el.pause(); } catch (_) {} const b = $('bCoup'); if (b) b.classList.remove('fait'); }
}
const MSG = {};
function bulle(texte, coul, z) {   // un petit mot au-dessus du héros (« Touché ! », « À l'abri ! »)
  if (!MSG[texte]) MSG[texte] = toile(256, 64, x => { x.font = 'bold 40px system-ui, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineWidth = 7; x.strokeStyle = 'rgba(0,0,0,.85)'; x.strokeText(texte, 128, 34); x.fillStyle = coul; x.fillText(texte, 128, 34); });
  const sp = sprite(MSG[texte], 1.6, false); sp.scale.set(1.9, 0.48, 1); sp.material.depthTest = false; sp.renderOrder = 10; monde.add(sp);
  notes.push({ sp, x: h.x, y: h.y, z: z || 2.2, vx: 0, vy: 0, vz: 0.5, t: 0, vie: 1.3, fixe: true });
}
function toucher() {
  if (vg.touche > 0) return; vg.touche = 1.0;   // (5 déc. : plus de « Touché ! » — le chiffre des dégâts monte à sa place, voir blesser)
  const v = $('rouge'); if (v) { v.style.transition = 'none'; v.style.opacity = '1'; requestAnimationFrame(() => { v.style.transition = 'opacity .6s'; v.style.opacity = '0'; }); }
}
function nettoyer(c) { monde.remove(c.mesh, c.tombe, c.ombre); c.mesh.material.dispose(); c.tombe.material.dispose(); c.ombre.material.dispose(); c.ombre.geometry.dispose(); fondMat.uniforms.cra.value[c.k].w = 0; }
const _violet = new THREE.Color(0.72, 0.5, 1.0), _lv = new THREE.Color();
function braise(c, tw) {   // une braise qui part du bord de l'abri, là où le feu est déjà passé
  let ux = c.x - ARM.x, uy = c.y - ARM.y; const L = Math.hypot(ux, uy); ux /= L; uy /= L;
  const s = Math.random() * 2 - 1, cote = Math.random() < 0.5 ? -1 : 1;
  let al, pe; if (s < -0.35) { const a = (s + 1) / 0.65 * Math.PI * 0.5 + Math.PI * 0.5; al = Math.cos(a) * CR.abri; pe = Math.sin(a) * CR.abri; } else { al = (s + 0.35) / 1.35 * 4.2; pe = CR.abri * Math.pow(Math.max(0, 1 - al / 4.4), 0.85); }
  al += 0.45; const x = c.x + ux * al - uy * pe * cote, y = c.y + uy * al + ux * pe * cote;
  if (arriveFeu(x, y) > tw) return;
  const sp = sprite(Math.random() < 0.3 ? T_LUEUR.or : T_LUEUR.feu, 0.1 + Math.random() * 0.08, true); sp.material.depthTest = true;
  sp.position.copy(G(x, y, 0.05)); monde.add(sp);
  vg.braises.push({ sp, x, y, z: 0.05, vx: (Math.random() - 0.5) * 0.5 + ux * 0.3, vy: (Math.random() - 0.5) * 0.5 + uy * 0.3, vz: 0.7 + Math.random() * 0.9, t: 0, vie: 0.7 + Math.random() * 0.6, s0: sp.scale.x });
}
function avancerBraises(dt) {
  for (let i = vg.braises.length - 1; i >= 0; i--) {
    const b = vg.braises[i]; b.t += dt; const u = b.t / b.vie;
    if (u >= 1) { monde.remove(b.sp); b.sp.material.dispose(); vg.braises.splice(i, 1); continue; }
    b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt; b.vx += Math.sin(b.t * 9 + i) * dt * 0.8;
    b.sp.position.copy(G(b.x, b.y, b.z)); b.sp.material.opacity = (u < 0.15 ? u / 0.15 : 1 - (u - 0.15) / 0.85) * (0.75 + 0.25 * Math.sin(b.t * 30 + i));
    const k = b.s0 * (1 - 0.5 * u); b.sp.scale.set(k, k, 1);
  }
}
function hautHorsEcran(x, y) {   // la hauteur d'où le cristal arrive : juste au-dessus du haut de l'écran
  for (let z = 4; z < 90; z += 2) if (imgDe(x, y, z).v < fen.y0 - 40) return z;
  return 90;
}
function avancerCristaux(dt, t) {   // le sort des cristaux, puis les cristaux tant qu'ils sont là
  if (vg.tc >= 0) {
    vg.tc += dt; const T = vg.tc;
    /* il ramasse l'énergie puis lève les deux mains : des éclairs violets dans chaque main, tout tremble un peu */
    const E = CP.ecl, main = armure.m;
    if (main) {
      if (!vg.eclM) {   // (deux éclairs, un par main, comme celui du coup de poing ; la même vidéo)
        vg.eclM = [0, 1].map(() => { const m = new THREE.Mesh(E.mesh.geometry, E.mesh.material.clone()); m.material.uniforms.t.value = E.mesh.material.uniforms.t.value; m.material.uniforms.teinte.value.copy(_violet); m.frustumCulled = false; m.renderOrder = 6; m.visible = false; scene.add(m); return { m, tourne: 0, quand: 0, taille: 1 }; });
        vg.halosM = [0, 1].map(() => { const s = sprite(texLueur('rgba(220,200,255,.9)'), 1, true); s.material.depthTest = false; s.renderOrder = 7; s.material.opacity = 0; scene.add(s); return s; });
      }
      const u = clamp((T - SORT.debut) / (SORT.haut - SORT.debut), 0, 1), fin = clamp((T - SORT.bas) / 0.45, 0, 1), f = (0.2 + 0.8 * u * u) * (1 - fin);
      ['LeftHand', 'RightHand'].forEach((n, i) => {
        const os = main.getObjectByName(n), M = vg.eclM[i]; if (!os) return; os.getWorldPosition(_vh);
        M.m.position.copy(_vh); M.m.quaternion.copy(cam.quaternion);
        M.quand -= dt; if (M.quand <= 0) { M.quand = 0.1 + Math.random() * 0.12; M.tourne = Math.random() * 6.283; M.taille = 0.85 + Math.random() * 0.35; }
        M.m.rotateZ(M.tourne); M.m.scale.setScalar((1.6 + 1.6 * u) * M.taille); M.m.material.uniforms.force.value = f * (0.8 + 0.4 * Math.random()) * 1.2; M.m.visible = f > 0.01;
        const H = vg.halosM[i]; H.position.copy(_vh); H.scale.setScalar(1.2 + 1.4 * u); H.material.opacity = 0.7 * f;
        if (i === 0) _va.copy(_vh); else _va.add(_vh).multiplyScalar(0.5);
      });
      if (vg.mains) { monde.worldToLocal(_va); vg.mains.position.copy(_va); vg.mains.intensity = 26 * f; }
      if (f <= 0.001 && T > SORT.bas) { vg.eclM.forEach(M => { M.m.visible = false; }); vg.halosM.forEach(H => { H.material.opacity = 0; }); if (vg.mains) { rendreL(vg.mains); vg.mains = null; } }
      if (window.__pilote && E.el.readyState >= 2 && T < SORT.bas + 0.5) { try { const d = E.el.duration || 4; const c = T % (d - 0.1); if (Math.abs(E.el.currentTime - c) > 0.05) E.el.currentTime = c; } catch (_) {} }
      if (T > SORT.haut - 0.1 && T < SORT.haut + 0.7) fen.bouge = Math.max(fen.bouge, 0.3);
    }
    /* les taches, la chute, l'impact */
    for (const c of vg.actifs) {
      const m = c.mesh.material.uniforms, cra = fondMat.uniforms.cra.value[c.k];
      m.ancre.value.copy(G(c.x, c.y + 0.6, 0)); c.mesh.up.set(0, 0, 1); c.mesh.lookAt(cam.position.x, cam.position.y, 0);
      if (c.etat === 'tache' || c.etat === 'chute') {   // une petite tache sombre qui grandit, de plus en plus noire, jusqu'à sa taille
        // (Romain, 5 déc. : l'ombre « est trop petite. Il faudrait qu'elle dépasse légèrement le cratère extérieur, une fois qu'il est au sol » — le cratère
        //  fait 1,76 m de rayon (0,8 × CR.cratere), ses pointes 2,2 m ; l'ombre finit à 2,45 m, ronde, encore bien sombre à 1,95 m. Avant : 1,2 m sur 1,0 m.)
        const u = clamp((T - c.tT) / (c.tC - c.tT), 0, 1), e = 1 - Math.pow(1 - u, 1.6), r = 0.5 + OMBRE_CR * e;
        c.ombre.scale.set(r, r, 1); c.ombre.material.opacity = T < c.tT ? 0 : 0.85 * Math.min(1, (T - c.tT) / 0.12) * (0.55 + 0.45 * e);
      }
      if (c.etat === 'tache' && !c.siffle && T >= c.tI - 0.6) { c.siffle = true; son('chuteSiffle', { jusqua: c.tI - T, pan: clamp((c.x - 10.6) / 12, -0.8, 0.8) }); }   // (7 déc., 15 h 29 : « un whoosh léger avant qu'il tombe […] et juste après, paf » — avant : un long sifflement dès que son ombre paraissait)
      if (c.etat === 'tache' && T >= c.tC) { c.etat = 'chute'; c.z0 = hautHorsEcran(c.x, c.y); c.tombe.visible = true; }
      if (c.etat === 'chute') {   // bam : il tombe du haut de l'écran en quatre images, flou
        const u = clamp((T - c.tC) / CHUTE, 0, 1), z = c.z0 * (1 - u), mt = c.tombe.material.uniforms;
        c.tombe.position.copy(G(c.x, c.y, z)); c.tombe.up.set(0, 0, 1); c.tombe.lookAt(cam.position.x, cam.position.y, z);
        mt.ancre.value.copy(G(c.x, c.y + 0.6, 0)); mt.flou.value = Math.min(TRAINEE, c.z0 / CHUTE / 40) / CR_H;
        if (T >= c.tI) {   // l'impact : le sol tremble, le cratère, un éclair violet ; le héros trop près est touché et repoussé
          c.etat = 'impact'; c.tombe.visible = false; c.mesh.visible = true; c.ti = T; son('cristalChute', { pan: clamp((c.x - 10.6) / 12, -0.8, 0.8) });
          fen.bouge = Math.max(fen.bouge, 0.5);
          const l = prendre(LUM_CR[c.cl || 0], 45, 8); if (l) { l.position.copy(G(c.x, c.y + 0.5, 1.2)); eclats.push({ lum: l, t: 0, vie: 0.45, I: 45 }); }
          orbeSousCristal(c);
          const d = Math.hypot(h.x - c.x, h.y - c.y); if (d < 1.15) { toucher(); blesser(60); const a = Math.atan2(h.y - c.y, h.x - c.x); h.pousse = { x: c.x + Math.cos(a) * 1.5, y: c.y + Math.sin(a) * 1.5 }; }
        }
      }
      if (c.etat === 'impact') {
        const ti = T - c.ti, ok = jouerV(c.V, ti, true);
        if (ok) { m.t.value = c.V.tex; m.op.value = 1; } else { m.t.value = texPlante; m.op.value = 1; }   // (sans sa vidéo : il est planté d'un coup)
        c.ombre.material.opacity *= Math.max(0, 1 - ti / 0.2);
        cra.w = Math.min(1, ti / 0.08); cra.z = CR.cratere * (0.8 + 0.2 * doux(ti / 0.2)); fondMat.uniforms.cratN.value = 1;
        if (ti >= IMPACT_FIN) { c.etat = 'plante'; m.t.value = texPlante; m.op.value = 1; c.ombre.visible = false; arreter(c.V); }
      }
    }
    if (T > 1 && vg.actifs.every(c => c.etat === 'plante')) { vg.tc = -1; if (vg.casseApres) { vg.casseApres = false; briserCristaux(); } }   // (le sort est fini : les cristaux restent jusqu'à la vague — sauf si les crevasses se sont ouvertes pendant leur chute : nettoyerPlace)
  }
  const cri = fondMat.uniforms.cri.value;
  // (8 déc., 0 h 38, Romain : « les zones de sûreté derrière les cristaux, en forme de triangle, ils disparaissent d'un coup et c'est moche.
  // Fais-les disparaître en fondu ») : quand le cristal commence à casser, son abri s'efface en ABRI_FONDU s (le dessin seulement)
  vg.actifs.forEach(c => { c.abriW = debout(c) && c.etat !== 'brise' ? 1 : Math.max(0, (c.abriW ?? 0) - dt / ABRI_FONDU);
    if (c.abriW > 0) cri[c.k].set(c.x, c.y, CR.abri, c.abriW * c.abriW * (3 - 2 * c.abriW)); else cri[c.k].w = 0;
    // (Romain, 5 déc. : « quand le cristal se brise, il faut qu'il ait la même teinte, exactement pareil » : planté, il montre déjà la
    // première image du film de son bris, à l'arrêt ; quand il casse, le film repart de là. Sans cette image : l'image fixe, comme avant.)
    if (c.etat === 'plante') { const Vb = VID.brise[c.grp]; c.mesh.material.uniforms.t.value = Vb.image0 && !Vb.parti ? Vb.tex : texPlante; } });
}
/* les cristaux brisés SANS vague (le passage au troisième tiers : « rien ne reste des deux premiers tiers ») : le même film de bris, la même
   fin que dans la vague (voir avancerVague, 4.) — seule l'horloge change */
/* le bris, en sons (Romain, 7 déc. : « quand il y a les cristaux qui se cassent, […] D'abord une brisure, et après le bruit des verres qui tombent
   au sol ») : chaque groupe de cristaux craque quand son film de bris part, puis éclate et tombe en morceaux quand il casse (BRISE_CASSE) */
function sonsBris(tbG) {   // (7 déc., 15 h 29 : chaque cristal le sien — « ils se cassent pas tous exactement pareil » — : un craquement de glace ou de
  // verre qui se fêle, tiré parmi quatre, puis un bris parmi quatre, un peu décalés d'un cristal à l'autre)
  for (const c of vg.actifs) { if (c.etat === 'fini') continue; const tb = tbG[c.grp], pan = clamp((c.x - 10.6) / 12, -0.75, 0.75);
    if (c.dsb === undefined) { c.dsb = Math.random() * 0.3; c.sb = 0; }
    if (c.sb === 0 && tb >= c.dsb) { c.sb = 1; son('cristalCraque', { pan, g: 0.8 }); }
    if (c.sb === 1 && tb >= BRISE_SON + c.dsb * 0.25) { c.sb = 2; son('cristalBrise', { pan, g: 0.8 }); } }
}
/* (Romain, 8 déc., 11 h 57 : « quand les cristaux sont censés se casser et tomber, il y en a certains qui disparaissent ») Le cristal qui casse
   montre le film de son bris ; tant que ce film n'avait pas d'image, le cristal s'effaçait — sur une tablette qui joue déjà la vague et la
   fournaise, le film d'un groupe peut tarder à partir : ses cristaux disparaissaient sans casser. Maintenant : il reste entier et ATTEND son
   film (son horloge de bris s'arrête, le son aussi), on relance le film ; s'il n'est toujours pas là au bout d'ATTENTE_FILM, le cristal ÉCLATE
   quand même — un éclat de lumière, des morceaux qui volent et retombent, le bruit du verre — au lieu de s'effacer en silence. */
const ATTENTE_FILM = 1.2, BRISE_SON = 27 / 24;   // (BRISE_SON, 9 déc., midi : « le bris des cristaux après la vague mal calé » — le son part à l'image 27 du film du bris)
function relancerV(V, dt) { if (window.__pilote) return; V.relance = (V.relance || 0) - dt; if (V.relance > 0) return; V.relance = 0.4; try { V.el.play().catch(() => {}); } catch (_) {} }
function brisFilms(base, dt) {   // base : l'heure de bris de chaque groupe ; rend l'heure tenue (après l'attente) et si son film a une image
  if (!vg.attB) vg.attB = [0, 0]; if (!vg.sansFilm) vg.sansFilm = [false, false]; if (!vg.eclatTb) vg.eclatTb = [0, 0];
  const tbG = base.map((b, g) => b - vg.attB[g]), okB = [false, false];
  for (let g = 0; g < 2; g++) {
    const tb = tbG[g]; if (tb < 0 || tb >= BRISE_FIN + 0.1 || vg.sansFilm[g]) continue;
    okB[g] = !(window.__filmMuet && window.__filmMuet[g]) && jouerV(VID.brise[g], tb, true);   // (__filmMuet : pour les essais, un film qui ne part pas)
    if (okB[g] || !vg.actifs.some(c => c.grp === g && (c.etat === 'plante' || c.etat === 'brise'))) continue;
    if (vg.attB[g] < ATTENTE_FILM) { vg.attB[g] += dt; tbG[g] = base[g] - vg.attB[g]; relancerV(VID.brise[g], dt); }
    else { vg.sansFilm[g] = true; vg.eclatTb[g] = tbG[g]; eclaterSansFilm(g); }
  }
  return { tbG, okB };
}
function eclaterSansFilm(g) {
  vg.statB = (vg.statB || 0) + 1;
  for (const c of vg.actifs) {
    if (c.grp !== g || (c.etat !== 'plante' && c.etat !== 'brise')) continue;
    c.etat = 'brise'; c.casse = true; c.sb = 2; c.dsb = c.dsb ?? 0;
    const pan = clamp((c.x - 10.6) / 12, -0.75, 0.75); son('cristalBrise', { pan, g: 0.8 });
    const l = prendre(LUM_CR[c.cl || 0], 30, 6); if (l) { l.position.copy(G(c.x, c.y + 0.5, 1.0)); eclats.push({ lum: l, t: 0, vie: 0.4, I: 30 }); }
    const k = new THREE.Color(LUM_CR[c.cl || 0]), col = [k.r, k.g, k.b];
    for (let i = 0; i < 34; i++) { const a = Math.random() * 6.283, v = 0.8 + Math.random() * 2.6; etinc(c.x + (Math.random() - 0.5) * 0.5, c.y, 0.3 + Math.random() * 2.0, Math.cos(a) * v, Math.sin(a) * v * 0.5, 0.5 + Math.random() * 2.4, 0.6 + Math.random() * 0.7, 0.14 + Math.random() * 0.1, i % 4 ? col : C_BLANC, 9); }
  }
}
function peindreBris(c, m, okB) {   // (le cristal qui casse : son film ; en attendant son film, entier ; sans film, il s'efface en éclatant)
  if (okB[c.grp]) { m.t.value = VID.brise[c.grp].tex; m.op.value = 1; }
  else if (vg.sansFilm && vg.sansFilm[c.grp]) { m.t.value = texPlante; m.op.value = Math.max(0, 1 - (c.tb - vg.eclatTb[c.grp]) / 0.25); }
  else { m.t.value = texPlante; m.op.value = 1; }
}
function briserCristaux() { if (vg.t >= 0 || vg.tc >= 0 || !vg.actifs.length || vg.casseT >= 0) return false; vg.casseT = 0; vg.sb = [0, 0]; vg.attB = [0, 0]; vg.sansFilm = [false, false]; for (const V of VID.brise) arreter(V); return true; }
function avancerBris(dt) {
  if (!(vg.casseT >= 0) || vg.t >= 0) return; vg.casseT += dt;
  const { tbG, okB } = brisFilms([0, 1].map(g => vg.casseT - g * 0.35), dt); sonsBris(tbG);
  vg.actifs.forEach(c => {
    const m = c.mesh.material.uniforms, cra = fondMat.uniforms.cra.value[c.k]; c.tb = tbG[c.grp];
    if (c.etat === 'plante' && c.tb >= 0) c.etat = 'brise';
    if (c.etat === 'brise') {
      peindreBris(c, m, okB);
      cra.w = 1 - doux((c.tb - (BRISE_FIN - 0.55)) / 0.55);
      if (!c.casse && c.tb >= BRISE_CASSE - 0.35) { c.casse = true; const l = prendre(LUM_CR[c.cl || 0], 25, 6); if (l) { l.position.copy(G(c.x, c.y + 0.5, 1.0)); eclats.push({ lum: l, t: 0, vie: 0.35, I: 25 }); } }
      if (c.tb >= BRISE_FIN) { c.etat = 'fini'; nettoyer(c); }
    }
  });
  if (vg.actifs.every(c => c.etat === 'fini')) { vg.casseT = -1; vg.actifs = []; fondMat.uniforms.cri.value.forEach(v => v.set(0, 0, 0, 0)); fondMat.uniforms.cratN.value = 0; for (const V2 of VID.brise) arreter(V2); }
}
/* ---------- LA PLUIE DE ROCHERS (Romain, à la voix, 7 déc., 15 h 29) ----------
   « Cette attaque, elle est trop faible. […] les cristaux, là, au final, c'est une aide […] moi, je veux vraiment qu'il fasse écrouler le plafond
   et qu'il y en ait plein partout, que ça soit difficile à éviter […] on se prend 60 d'un coup. Et […] une animation où on tombe au sol […] comme
   si on était un peu étourdi. […] des blocs de cailloux bruts, un peu sombres […] qu'ils arrivent très vite à l'écran avec un flou de bouger et
   qui s'écrasent au sol. Et tu me laisses donc une zone d'ombre au sol. […] ils tombent en miettes et après ils disparaissent. […] tu fais tomber
   le même nombre de cristaux […] C'est juste que tu rajoutes tous ces blocs. »
   Avec ses cristaux, Grosbec fait tomber le plafond : ROC.n rochers au hasard sur la place (pas sur les cristaux), échelonnés sur environ 4 s, et
   ROC.cibles rochers qui visent le héros là où il sera (ils ne visent pas un héros déjà sonné). Chacun : son ombre grandit pendant ROC.alerte s,
   un « whoosh » léger, il tombe du haut de l'écran en un éclair, flou (nuit/roches/chute-*.png), et éclate en mille morceaux (la vidéo
   Seedance détourée, nuit/roches/eclat-*.png, image par image), qui disparaissent aussitôt. Dessous : 60 points, et le héros tombe, sonné
   (ROC.etourdi s : il ne bouge plus, ne lance rien, puis se relève). Trois rochers différents (Higgsfield : images GPT Image, vidéos Seedance 2.5). */
/* (7 déc., 18 h 09 — Romain, à la voix vers 17 h 50, puis « vas-y » : « l'ombre, elle est pas assez claire […] j'aimerais que les bords soient un
   peu moins flous et qu'on voie bien la trace qui grandit et qu'on ait le temps de bouger et de partir » ; « la pluie de cailloux […] je voudrais
   qu'ils tombent tous plus ou moins au même moment, sur à peu près une seconde, une seconde et demie » ; « comme les cristaux : d'abord il y a
   l'ombre, on se décale, et ensuite les cristaux tombent ». Avant : ombre 1,15 s, rochers échelonnés de 1,9 à 6,2 s.)
   Maintenant : toutes les ombres paraissent ensemble (de 1,0 à 2,2 s, en même temps que celles des cristaux), grandissent 2 s, bord net ; tous
   les rochers tombent en 1,2 s (de 3,0 à 4,2 s, juste après les cristaux, qui tombent de 2,0 à 3,5 s). Jamais deux rochers à moins de
   ROC.ecart pas : il reste toujours des passages. */
const ROC = { n: 34, cibles: 8, r: 1.0, degat: 60, alerte: 2.0, chute: 0.2, debut: 3.0, fin: 4.2, ecart: 2.3, ecartVise: 1.5, taille: 1.35, brule: 0.45, efface: 0.5, etourdi: 1.8, t: 0, liste: [], vieux: [], tex: null, info: null };
/* (7 déc., 20 h 03, Romain : « laisse les cailloux tant que la vague n'est pas passée. En fait, c'est la vague qui va effacer tous les
   cailloux. » Avant : le tas restait 1,6 s puis s'effaçait. Maintenant il reste ; quand l'anneau de flammes de la vague arrive sur lui
   (la même carte d'arrivée que pour le héros), il rougeoie et fond en ROC.brule s. Ceux que le feu n'atteint pas : à la fin du feu.) */
const TEINTE_ROC = 0xa39b93;   // (les rochers, un peu assombris : la place est de nuit)
/* le tas de pierres : un panneau tourné vers la caméra. Sa profondeur, point par point : celle d'un point 25 cm au-dessus du point de chute,
   et, plus bas sur l'écran, jamais derrière le sol (juste devant lui).
   (7 déc., 19 h 36 puis 20 h 03, Romain : « le bas des cailloux est coupé, ça fait une ligne » ; « il y a toujours des lignes coupées au
   niveau du bas du caillou ». La vraie cause : le sol invisible qui reçoit l'ombre du héros (solOmbre) écrit la profondeur du sol ; les tas
   dessinés après lui (ceux plus près de nous que le milieu de la place) étaient coupés là où le sol, devant eux, passe devant leur panneau.
   Le 19 h 36 (tout le panneau à la profondeur de son pied) ne suffisait pas : le bas du panneau représente des pierres DEVANT le pied.
   Maintenant, chaque point du tas prend la plus proche des deux profondeurs : celle du pied, ou celle du sol vu à cet endroit de l'écran,
   un peu relevé. Le sol ne coupe plus rien ; un héros derrière le tas reste caché par lui, un héros devant reste devant.) */
const tasAncre = sh => {
  sh.vertexShader = sh.vertexShader.replace('void main() {', 'varying float vZA;\nvarying float vZG;\nvoid main() {').replace('#include <logdepthbuf_vertex>',
    `{ vec4 cA = projectionMatrix * (modelViewMatrix * vec4(0.0, 0.0, 0.25, 1.0)); vZA = cA.z / cA.w;
      vec3 pS = (modelViewMatrix * vec4(0.0, 0.0, -0.02, 1.0)).xyz, nS = normalize(cross((modelViewMatrix * vec4(1.0, 0.0, 0.0, 0.0)).xyz, (modelViewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz));
      float dn = dot(nS, mvPosition.xyz), tS = abs(dn) > 1e-6 ? dot(nS, pS) / dn : -1.0;
      vec4 cG = projectionMatrix * vec4(mvPosition.xyz * tS + nS * 0.06, 1.0); vZG = tS > 0.0 ? cG.z / cG.w : 1.0; }
#include <logdepthbuf_vertex>`);
  sh.fragmentShader = sh.fragmentShader.replace('void main() {', 'varying float vZA;\nvarying float vZG;\nvoid main() {').replace('#include <logdepthbuf_fragment>',
    '#include <logdepthbuf_fragment>\n\tgl_FragDepth = clamp(min(vZA, vZG), -1.0, 1.0) * 0.5 + 0.5;');
};
function matTas(map) { const m = new THREE.SpriteMaterial({ map, color: TEINTE_ROC, transparent: true, depthWrite: false, toneMapped: false }); m.onBeforeCompile = tasAncre; m.customProgramCacheKey = () => 'tas-sol'; return m; }
/* l'ombre douce sous le tas (Romain, 20 h 03 : « il faudrait que tu crées une ombre pour l'incruster mieux dans le décor ») : une tache
   noire très floue, de la largeur des pierres (roches.json, « pied » : outils/roches-pied.py), plus foncée au milieu, sous les pierres */
const ombreTas = toile(64, 64, x => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); [[0, .9], [0.35, .82], [0.6, .55], [0.8, .22], [0.92, .06], [1, 0]].forEach(([t, a]) => g.addColorStop(t, 'rgba(0,0,0,' + a + ')')); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });
const ROUGE_FEU = new THREE.Color(0xff8a48);
const ombreRoc = toile(64, 64, x => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(0,0,0,.92)'); g.addColorStop(0.72, 'rgba(0,0,0,.86)'); g.addColorStop(0.86, 'rgba(0,0,0,.55)'); g.addColorStop(0.95, 'rgba(0,0,0,.12)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });   // (un bord net : du plein noir au vide en un quart du rayon — l'ombre des cristaux, elle, fond sur la moitié)
if (NUIT) {
  fetch('nuit/roches/roches.json').then(r => r.json()).then(j => {
    const ld = new THREE.TextureLoader(), cl = t => { t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; return t; };
    ROC.info = j; ROC.tex = j.roches.map((v, k) => ({ chute: cl(ld.load('nuit/roches/chute-' + k + '.png')), eclat: cl(ld.load('nuit/roches/eclat-' + k + '.png')) }));
    ROC.geo = new THREE.PlaneGeometry(1, 1);
  }).catch(e => console.error(e));
}
function placeLibre(x, y, places) {
  return caseDe(GR.libre, x, y) === 1 && caseDe(GR.libre, x + 0.4, y) === 1 && caseDe(GR.libre, x - 0.4, y) === 1 && !(crev.ouvert && dansCrevasse(x, y, 0.5))
    && !places.some(p => Math.hypot(x - p[0], y - p[1]) < 1.9);   // (jamais sur un cristal : il reste planté)
}
function jeterRocher(R) { monde.remove(R.ombre, R.ombreTas, R.tombe, R.eclat); R.ombre.material.dispose(); R.ombreTas.material.dispose(); R.tombe.material.dispose(); R.eclat.material.map.dispose(); R.eclat.material.dispose(); }
function nettoyerRochers() { for (const R of ROC.liste) jeterRocher(R); ROC.liste = []; }
function lancerRochers(places) {
  if (!ROC.tex || window.__sansRochers) return;
  for (const R of ROC.liste) if (R.eclat.visible) { R.fond = 0; ROC.vieux.push(R); } else jeterRocher(R);   // (des tas d'une pluie d'avant, sans vague entre les deux : ils fondent vite)
  ROC.liste = []; ROC.t = 0; ROC.places = places; ROC.secoue = false;
  const prises = [];
  for (let k = 0, essai = 0; k < ROC.n && essai < 4000; essai++) {
    const x = 0.5 + alea() * 20, y = 1.4 + alea() * 17.6; if (!placeLibre(x, y, places)) continue;
    const tI = ROC.debut + alea() * (ROC.fin - ROC.debut);
    if (prises.some(p => Math.hypot(p.x - x, p.y - y) < ROC.ecart)) continue;   // (ils tombent tous ensemble : écartés les uns des autres)
    prises.push({ x, y, tI, vise: false }); k++;
  }
  for (let k = 0; k < ROC.cibles; k++) prises.push({ x: h.x, y: h.y, tI: ROC.debut + 0.1 + k * (ROC.fin - ROC.debut - 0.1) / (ROC.cibles - 1), vise: true });
  for (const p of prises) {
    const v = Math.floor(alea() * ROC.tex.length), I = ROC.info.roches[v], C = ROC.info.chute[v];
    const ombre = new THREE.Mesh(ROC.geo, matDecal(ombreRoc, 0xffffff)); ombre.renderOrder = -8; ombre.visible = false; monde.add(ombre);
    const tombe = new THREE.Sprite(new THREE.SpriteMaterial({ map: ROC.tex[v].chute, color: TEINTE_ROC, transparent: true, depthWrite: false, toneMapped: false }));   // (la même teinte que le rocher posé de la vidéo : au choc, on passe de l'un à l'autre)
    tombe.center.set(0.5, 0); tombe.scale.set(ROC.taille, ROC.taille * C.h / C.w, 1); tombe.visible = false; monde.add(tombe);
    const tx = ROC.tex[v].eclat.clone(); tx.repeat.set(1 / I.cols, 1 / I.rows); tx.needsUpdate = true;
    const eclat = new THREE.Sprite(matTas(tx));
    const ew = clamp(ROC.taille / I.largeurRoc, 1.5, 9); eclat.center.set(I.u, 1 - I.v); eclat.scale.set(ew, ew * I.h / I.w, 1); eclat.visible = false; monde.add(eclat);   // (à l'échelle du rocher qui tombe)
    const pd = I.pied || [0.2, 0.8, 0.84], lt = (pd[1] - pd[0]) * ew;   // (la largeur des pierres du tas, en pas)
    const ombreTasM = new THREE.Mesh(ROC.geo, matDecal(ombreTas, 0xffffff)); ombreTasM.renderOrder = -8; ombreTasM.visible = false; ombreTasM.scale.set(lt * 1.25, lt * 0.6, 1); monde.add(ombreTasM);
    ROC.liste.push({ x: p.x, y: p.y, tI: p.tI, tO: p.tI - ROC.alerte, vise: p.vise, v, etat: 'attente', ombre, ombreTas: ombreTasM, dxT: ((pd[0] + pd[1]) / 2 - I.u) * ew, tombe, eclat, wh: false });
  }
}
function viserHeros(R) {   // (là où le héros sera quand le rocher tombe, à peu près : il faut bouger ; jamais trop près d'un autre rocher déjà annoncé)
  if (h.etourdi > 0 || h.terre > 0) return false;
  const vx = Math.cos(h.a) * (loco.v || 0), vy = Math.sin(h.a) * (loco.v || 0), L = ROC.alerte * 0.35, a0 = Math.random() * 6.283;
  const libre = (x, y, surLui) => placeLibre(x, y, ROC.places || []) && !ROC.liste.some(Q => Q !== R && (surLui ? Q.pose : !Q.vise || Q.pose) && Math.hypot(Q.x - x, Q.y - y) < ROC.ecartVise);   // (sur lui : seuls les autres rochers qui le visent comptent — un héros qui ne bouge pas est toujours visé)   // (les rochers au hasard sont placés d'avance ; ceux qui visent, quand leur ombre paraît)
  for (const f of [1, 0.5, 0]) { const x = h.x + vx * L * f, y = h.y + vy * L * f; if (libre(x, y, true)) { R.x = x; R.y = y; R.pose = true; return true; } }
  for (const d of [ROC.ecartVise, ROC.ecartVise * 1.6]) for (let k = 0; k < 8; k++) { const a = a0 + k * 0.785, x = h.x + Math.cos(a) * d, y = h.y + Math.sin(a) * d; if (libre(x, y)) { R.x = x; R.y = y; R.pose = true; return true; } }   // (déjà un rocher sur lui : juste à côté)
  return false;
}
function avancerRochers(dt) {
  if (ROC.vieux.length) fondreVieuxTas(dt);
  if (!ROC.liste.length) return; ROC.t += dt; const T = ROC.t;
  for (const R of ROC.liste) {
    if (R.etat === 'attente' && T >= R.tO) {
      if (R.vise && !viserHeros(R)) { R.etat = 'fini'; continue; }   // (pas de place assez loin des autres rochers, ou le héros est déjà à terre : ce rocher-là ne tombe pas)
      R.etat = 'ombre'; R.ombre.position.copy(G(R.x, R.y, 0.01)); R.ombre.visible = true; R.pan = clamp((R.x - 10.6) / 12, -0.8, 0.8);
    }
    if (R.etat === 'ombre') {   // l'ombre grandit, de plus en plus noire (comme celle des cristaux) ; un peu plus grande que la zone touchée
      const u = clamp((T - R.tO) / (R.tI - ROC.chute - R.tO), 0, 1), e = 1 - Math.pow(1 - u, 1.3), r = 0.4 + (ROC.r * 2.25 - 0.4) * e;   // (2,25 de large à la fin : son bord net tombe sur la zone touchée, 1 pas autour du point)
      R.ombre.scale.set(r, r * 0.9, 1); R.ombre.material.opacity = Math.min(1, (T - R.tO) / 0.15) * (0.2 + 0.72 * e);   // (Romain, 18 h 28 : « au début elles sont claires, mais plus elles grandissent, plus elles deviennent foncées […] comme si la pierre était en train d'arriver » — le bord reste net)
      if (!R.wh && T >= R.tI - 0.55) { R.wh = true; if (Math.hypot(h.x - R.x, h.y - R.y) < 6) son('chuteSiffle', { jusqua: R.tI - T, pan: R.pan, g: 0.7 }); }   // (le « whoosh » : seulement ceux qui tombent près du héros — trente-quatre à la fois, ce serait un vacarme)
      if (T >= R.tI - ROC.chute) { R.etat = 'chute'; R.z0 = hautHorsEcran(R.x, R.y); R.tombe.visible = true; }
    }
    if (R.etat === 'chute') {
      const u = clamp((T - (R.tI - ROC.chute)) / ROC.chute, 0, 1); R.tombe.position.copy(G(R.x, R.y, R.z0 * (1 - u * u)));
      R.ombre.material.opacity = 0.9;
      if (T >= R.tI) {   // il s'écrase : mille morceaux ; dessous, 60 points et le héros tombe, sonné
        R.etat = 'eclat'; R.te = T; R.tombe.visible = false; R.eclat.visible = true; R.ta = arriveFeu(R.x, R.y);   // (l'ombre d'alerte s'efface ; l'ombre douce du tas paraît)
        R.eclat.position.copy(G(R.x, R.y, 0.02)); R.ombreTas.position.copy(G(R.x + R.dxT, R.y + 0.1, 0.012)); R.ombreTas.visible = true; R.ombreTas.material.opacity = 0;
        const dR = Math.hypot(h.x - R.x, h.y - R.y); if (dR < 9 || Math.random() < 0.35) son('rocheImpact', { pan: R.pan, g: 0.85 * clamp(1.15 - dR / 10, 0.3, 1) });   // (« paf » : fort tout près, plus doux au loin)
        fen.bouge = Math.max(fen.bouge, ROC.secoue ? 0.45 : 0.75); ROC.secoue = true;   // (Romain, 18 h 47 : « tu fais un peu trembler l'écran, comme ça, ça fera passer la pilule » — un tremblement pour toute la pluie, plus fort au premier rocher)
        if (Math.hypot(h.x - R.x, h.y - R.y) < ROC.r && h.terre <= 0 && !(h.etourdi > 0)) { toucher(); if (blesser(ROC.degat) > 0 && h.vie > 0) etourdir(ROC.etourdi); }
      }
    }
    if (R.etat === 'eclat' || R.etat === 'tas') {
      const I = ROC.info.roches[R.v], de = T - R.te, f = Math.floor(de * I.fps);
      if (R.etat === 'eclat') { const g = Math.min(f, I.n - 1), tx = R.eclat.material.map; tx.offset.set((g % I.cols) / I.cols, 1 - (Math.floor(g / I.cols) + 1) / I.rows); if (f >= I.n) R.etat = 'tas'; }   // (le tas reste posé jusqu'à la vague)
      R.ombre.material.opacity = 0.9 * clamp(1 - de / 0.25, 0, 1); if (de > 0.25) R.ombre.visible = false;
      R.ombreTas.material.opacity = 0.78 * clamp(0.35 + 0.65 * de / (I.n / I.fps), 0, 1);   // (elle s'étale avec les pierres)
      if (vg.twv >= R.ta || (vg.twv > -1e8 && vg.tw >= FIN)) { R.etat = 'brule'; R.tb = T; R.ob = R.ombreTas.material.opacity; R.ombre.visible = false; }   // (la vague arrive sur lui)
    }
    if (R.etat === 'brule') {   // il rougeoie dans les flammes et fond
      const u = (T - R.tb) / ROC.brule; R.eclat.material.color.setHex(TEINTE_ROC).lerp(ROUGE_FEU, clamp(u / 0.3, 0, 1));
      R.eclat.material.opacity = 1 - doux(u); R.ombreTas.material.opacity = R.ob * (1 - doux(u));
      if (u >= 1) { R.etat = 'fini'; R.eclat.visible = false; R.ombreTas.visible = false; }
    }
  }
  if (ROC.liste.every(R => R.etat === 'fini')) nettoyerRochers();
}
function fondreVieuxTas(dt) {   // (les tas d'une pluie d'avant : ils fondent en ROC.efface s)
  for (const R of ROC.vieux) { R.fond += dt; const k = clamp(1 - R.fond / ROC.efface, 0, 1); R.eclat.material.opacity = k; R.ombreTas.material.opacity = Math.min(R.ombreTas.material.opacity, 0.78 * k); R.ombre.visible = false; }
  ROC.vieux = ROC.vieux.filter(R => { if (R.fond < ROC.efface) return true; jeterRocher(R); return false; });
}
/* sonné (un rocher sur la tête) : il tombe à la renverse, ne bouge plus, ne lance rien, puis se relève ; des petites étoiles lui tournent autour */
function etourdir(s) {
  h.etourdi = s; if (h.sort) annulerSort(); h.saut = null; h.derap = null; loco.v = 0; bulle('Sonné !', '#ffd27a', 2.85);   // (plus haut que le « −60 », qui part au même moment)
  if (!h.etoiles) { h.etoiles = [0, 1, 2].map(() => { const e = sprite(T_LUEUR.or, 0.24, true); e.material.depthTest = false; e.renderOrder = 9; e.visible = false; monde.add(e); return e; }); }
}
function avancerEtoiles(dt, t) {
  if (!h.etoiles) return; const on = h.etourdi > 0.05;
  h.etoiles.forEach((e, i) => { e.visible = on; if (!on) return; const a = t * 5 + i * 2.094; e.position.copy(G(h.x + Math.cos(a) * 0.4, h.y + Math.sin(a) * 0.25, 0.55 + 0.08 * Math.sin(t * 7 + i))); e.material.opacity = Math.min(1, h.etourdi / 0.3); });
}
function avancerVague(dt, t) {
  fondMat.uniforms.temps.value = t;
  avancerRochers(dt); avancerEtoiles(dt, t);
  if (vg.touche > 0) vg.touche -= dt;
  avancerBraises(dt);
  avancerCristaux(dt, t);
  if (vg.enchaine) {   // (« ▶ Enchaîner » : cristaux, vague, bris, coup de poing, sans temps mort)
    const N = vg.enchaine; N.t += dt;
    if (N.etape === 0) { if (peutCristaux()) { lancerCristaux(); N.etape = 1; N.t = 0; } }
    else if (N.etape === 1) { if (vg.tc < 0 && peutVague()) { if (!N.pret) { N.pret = true; N.t = 0; } if (N.t > 1.0) { lancerVague(); N.etape = 2; } } }
    else if (N.etape === 2 && peutCoup()) { coupDePoing(); vg.enchaine = null; }
  }
  etatBoutons();
  if (vg.t < 0) { vg.twv = -1e9; if (SONS.nappes.feu) sonNappeFin('feu', 1.5); return; } vg.t += dt; const T = vg.t;
  /* 1. il tape du pied ; la fournaise part quand son pied touche le palier, la vague un quart de seconde après */
  const DEP = PIED.frappe + 0.25, tw = T - DEP; vg.tw = tw;
  if (!vg.frappe && T >= PIED.frappe) { vg.frappe = true; fen.bouge = Math.max(fen.bouge, 0.6); son('pasRobot'); son('vague'); sonNappe('feu', 'feuBoucle', { montee: 1.2, rev: 0.3 }); }   // (le pied du robot, la lave qui jaillit, puis le feu qui reste)
  if (vg.frappe && !vg.eteint && T - DEP >= FIN) { vg.eteint = true; sonNappeFin('feu', ETEINT + 1.6); }   // (« le bruit, il s'éteint petit à petit » : en même temps que les flammes, et un peu après)
  const tf = tw + 0.25;
  if (tf >= 0 && tf < 5.05) {
    const okF = jouerV(VID.four, tf, true), i = LUM_FOUR ? clamp(Math.round(tf * 24), 0, LUM_FOUR.length - 1) : 0, L = LUM_FOUR ? LUM_FOUR[i] : Math.max(0, Math.sin(Math.PI * tf / 4.5));
    FOUR.devant.visible = FOUR.derriere.visible = okF; FOUR.devant.material.uniforms.force.value = 1; FOUR.derriere.material.uniforms.force.value = 0.8;
    for (const P of [FOUR.devant, FOUR.derriere]) { P.up.set(0, 0, 1); P.lookAt(cam.position.x, cam.position.y, P.position.z); }
    vg.charge.intensity = 150 * L;   // (Grosbec éclairé en orange par en dessous, au rythme du feu)
    if (tf > 0.3 && tf < 1.3) fen.bouge = Math.max(fen.bouge, 0.25);
  } else if (FOUR.devant && FOUR.devant.visible) { FOUR.devant.visible = FOUR.derriere.visible = false; vg.charge.intensity = 0; arreter(VID.four); }
  /* 2. la vague : sa vidéo ; elle brûle jusqu'à FIN, puis s'éteint complètement */
  fondMat.uniforms.tw.value = Math.max(0, tw);
  if (tw >= 0 && videoEl) {
    if (!vg.lance) { vg.lance = true; try { videoEl.currentTime = 0; if (!window.__pilote) videoEl.play().catch(() => {}); } catch (_) {} }
    if (window.__pilote) { try { if (Math.abs(videoEl.currentTime - Math.min(tw, 5.1)) > 0.03) videoEl.currentTime = Math.min(tw, 5.1); } catch (_) {} }
    else if (tw < 4.8) { if (videoEl.currentTime !== vg.tv) { vg.tv = videoEl.currentTime; vg.tvT = tw; } if (tw - vg.tvT > 0.7) vg.secours = true; }   // (la vidéo ne défile pas : la place en feu peinte prend le relais)
  }
  const vidOK = videoEl && videoEl.readyState >= 2 && videoEl.currentTime > 0.03;
  fondMat.uniforms.secours.value = vg.secours || !vidOK ? 1 : 0;
  const V = fondMat.uniforms.vague.value = tw < 0 ? 0 : tw < 0.3 ? tw / 0.3 : tw < FIN ? 1 : Math.max(0, 1 - (tw - FIN) / ETEINT);
  /* 3. le héros : le bord des flammes arrive sous lui ; à l'abri derrière un cristal, rien ; la lumière de la vague sur lui */
  /* (7 déc., 15 h 29, Romain : « j'ai quand même eu la sensation qu'à un moment donné, je me suis pris la flamme alors que je n'étais pas dedans ».
     La carte d'arrivée suit bien l'anneau de flammes de sa vidéo, image par image (rotoscopie.py) ; mais le jeu la lisait avec SON horloge,
     et sur un téléphone la vidéo part souvent un peu en retard : les dégâts arrivaient avant les flammes qu'on voit. Maintenant, tant que la
     vidéo défile, on lit la carte à l'heure de la vidéo — ce qu'on voit. Et l'abri compte jusqu'au bord dessiné, qui ondule de ±0,17 pas.) */
  /* (7 déc., 18 h 59, Romain : « je me prends des dégâts alors que la vague n'est pas encore arrivée ». Vérifié image par image (cinq endroits
     de la place, photographiés au moment où la carte dit « le feu est là ») : la carte suit bien les flammes. Le défaut restant : tant que la
     vidéo n'avait pas assez d'images prêtes (readyState < 2, fréquent sur iPhone au démarrage), on retombait sur l'horloge du jeu, en avance
     sur ce qu'on voit. Maintenant : vidéo lancée mais pas encore prête = pas encore de feu ; et 0,12 s de grâce (l'image affichée a souvent
     une ou deux images de retard sur la vidéo). Seul le secours (vidéo bloquée, la place en feu peinte d'un coup) suit l'horloge.) */
  const vidVue = !window.__pilote && vg.lance && !vg.secours && videoEl;
  const vfin = videoEl && (videoEl.ended || videoEl.currentTime >= 5.0), twv = vidVue ? (vfin ? tw : videoEl.readyState >= 2 ? Math.min(videoEl.currentTime, tw) : 0) - 0.12 : tw;
  /* (7 déc., 20 h 01, Romain : « quand on a passé la vague de lave et qu'on sort un peu trop vite de la zone, on se prend les dégâts de la
     vague, alors que la vague, elle est passée depuis longtemps ». Avant : un endroit brûlait de l'arrivée des flammes jusqu'à FIN (6,4 s) ;
     près de Grosbec, ça faisait 5 s après le passage de l'anneau. Mesuré sur sa vidéo (outils/duree_flammes.py) : l'anneau de flammes
     reste 0,4 s sur un endroit (0,8 s au plus pour les trois quarts) ; à 1 s, il n'y a plus que la lave dans les fissures. Maintenant, un
     endroit ne brûle que pendant le passage des flammes : VAGUE_BRULE s. Les 90 points du feu tombent pendant ce passage (90 par seconde
     au lieu de 30) : qui ne bouge pas meurt toujours (30 + 90), qui sort vite survit, et derrière l'anneau on ne craint plus rien.) */
  const ta = arriveFeu(h.x, h.y), brule = twv >= ta && twv < ta + VAGUE_BRULE && tw < FIN, abri = abrite(h.x, h.y); vg.twv = twv;
  if (brule && !vg.passe) { vg.passe = true; if (abri) { bulle('À l’abri !', '#8dffb0'); sonReaction('enerve', { apres: 0.4, pause: 8 }); } }
  if (vg.frappe && !vg.eteint) sonNappeNiveau('feu', brule && !abri ? 1.2 : abri && tw >= ta ? 0.7 : 1);
  if (brule && !abri && !h.saut && !vg.coup30) { vg.coup30 = true; toucher(); blesser(30); }   // (7 déc., Romain : « quand on se prend la vague, on se prend 30 d'un coup. Et après il y a les tics […] 90 points. […] la salve de flamme elle soit mortelle. Mais que si on n'a pas bougé […] Si on a bougé trop tard, on peut survivre. » 30 d'un coup, un vrai coup : il coupe le sort ; puis 30 par seconde, 90 au plus : 120 en tout, plus que ses 100 points de vie)
  else if (brule && !abri && !h.saut) { toucher(); const pris = Math.min(90 / VAGUE_BRULE * dt, 90 - (vg.pris || 0)); if (pris > 0) { vg.pris = (vg.pris || 0) + pris; blesser(pris, 'continu'); vg.aff = (vg.aff || 0) + pris; if (vg.aff >= 9.99) { vg.aff -= 10; mot('−10', '#ff6a4a', h.x + (Math.random() - 0.5) * 0.5, h.y, 2.3, 0.85); } } }   // (90 au plus pour une vague : § 18.14 ; depuis le 7 déc. à 20 h, en VAGUE_BRULE s, le temps que l'anneau passe)
  let I = 0;
  const pp = imgDe(h.x, h.y, 0), lu = V > 0.01 && !vg.secours ? lumiereVague(pp.u, pp.v) : null;
  if (lu) {   // (la couleur de la vidéo sous ses pieds ; plus elle s'est allumée par rapport à la nuit, plus il prend sa lumière ; dans l'abri, beaucoup moins)
    const lv = 0.2126 * lu.v[0] + 0.7152 * lu.v[1] + 0.0722 * lu.v[2], lr = 0.2126 * lu.r[0] + 0.7152 * lu.r[1] + 0.0722 * lu.r[2], mx = Math.max(...lu.v, 1e-4);
    _lv.setRGB(lu.v[0] / mx, lu.v[1] / mx, lu.v[2] / mx, THREE.LinearSRGBColorSpace); vg.feuL.color.lerp(_lv, Math.min(1, dt * 8));
    I = 42 * clamp((lv - lr) / 0.25, 0, 1) * V * (abri ? 0.35 : 1);
  } else if (V > 0.01) I = (brule && !abri ? 30 : tw > 0 && tw < FIN && Math.min(arriveFeu(h.x + 1.2, h.y), arriveFeu(h.x - 1.2, h.y), arriveFeu(h.x, h.y - 1.2)) <= tw ? 12 : 0);
  vg.feuL.position.copy(G(h.x, h.y + 0.3, 0.3)); vg.feuL.intensity += (I - vg.feuL.intensity) * Math.min(1, dt * 6);
  /* 4. les cristaux : les braises au bord de l'abri ; la vague passée, ils se brisent (vg.briseT0 : briseDes) — à l'heure du film de la vague,
     comme les dégâts : si le film prend du retard sur le téléphone, l'abri attend le feu */
  // (twv : l'heure des dégâts ; un abri ne tombe qu'après le feu sur lui)
  const tB = twv, { tbG, okB } = brisFilms([0, 1].map(g => tB - (vg.briseT0 + g * 0.35)), dt); sonsBris(tbG);
  vg.actifs.forEach(c => {
    const m = c.mesh.material.uniforms, cra = fondMat.uniforms.cra.value[c.k]; c.tb = tbG[c.grp];
    if (c.etat === 'plante' || c.etat === 'brise') {
      if (c.ta === Infinity && tw >= Math.min(arriveFeu(c.x, c.y - 0.6), FIN - 1.5)) c.ta = tw;
      if (tw > c.ta && tw < FIN + 0.3 && vg.braises.length < 70) { c.braiseT -= dt; if (c.braiseT <= 0) { c.braiseT = 0.06 + Math.random() * 0.08; braise(c, tw); } }
    }
    if (c.etat === 'plante' && c.tb >= 0) c.etat = 'brise';
    if (c.etat === 'brise') {   // il se brise : ses morceaux tombent, restent un instant, disparaissent ; le cratère s'efface avec eux
      peindreBris(c, m, okB);   // (en attendant la première image du film, il reste là, entier ; sans film au bout d'ATTENTE_FILM, il éclate quand même)
      cra.w = 1 - doux((c.tb - (BRISE_FIN - 0.55)) / 0.55);
      if (!c.casse && c.tb >= BRISE_CASSE - 0.35) { c.casse = true; const l = prendre(LUM_CR[c.cl || 0], 25, 6); if (l) { l.position.copy(G(c.x, c.y + 0.5, 1.0)); eclats.push({ lum: l, t: 0, vie: 0.35, I: 25 }); } }
      if (c.tb >= BRISE_FIN) { c.etat = 'fini'; nettoyer(c); }
    }
  });
  if (tB > vg.briseT0 + 0.35 + BRISE_FIN + 0.05 + Math.max(...(vg.attB || [0])) && tw > FIN + ETEINT && vg.actifs.every(c => c.etat === 'fini')) {   // fini : plus de cristaux, le feu éteint
    vg.t = -1; vg.lance = false; fondMat.uniforms.vague.value = 0; vg.actifs = []; fondMat.uniforms.cri.value.forEach(v => v.set(0, 0, 0, 0)); fondMat.uniforms.cratN.value = 0; vg.feuL.intensity = 0;
    for (const V2 of [...VID.impact, ...VID.brise, VID.four]) arreter(V2);
    if (videoEl) videoEl.pause();
  }
}

/* ================= LE DEUXIÈME TIERS DE LA PHASE 2 : LA MAIN GLACÉE, LA MAIN BRÛLANTE, LES ORBES =================
   (5 décembre ; Romain, à la voix, 16 h 49 : « tu vas pouvoir attaquer le deuxième tiers » ; 17 h 02 : « oui, tu peux y aller ». Bible § 18.14.)
   LA MAIN GLACÉE (bouton « ❄️ Main glacée », touche G) : Grosbec lève sa main gauche ; quand elle est en haut, une flaque de givre part des pieds
   du héros et grandit jusqu'à remplir la place en 10 s. Dans le givre : ralenti de 60 %, pas de dégâts. La note de FEU sur l'armure l'arrête
   (ses 50 points, pas plus). Sinon, la place pleine, il fait éclater le givre : 60 points.
   LA MAIN BRÛLANTE (« 🔥 Main brûlante », touche B) : sa main droite ; la pierre devient bouillante sous les pieds, remplit la place en 6 s ;
   dedans : 5 points par seconde ; la note GLACÉE l'arrête ; sinon elle explose : 60 points (90 en tout si on ne fait rien). Jamais les deux à la fois.
   Les images : la place glacée (Higgsfield, calée au pixel : outils/salle-nuit/glace/) ; pour la pierre brûlante, sa place en feu (« on a une
   salle en feu, tu peux récupérer ça »). Le bord de la zone est dans le fond (« des bordures un peu animées, un truc joli »).
   GROSBEC (« les effets sur Grosbec, il faut qu'ils soient bien visibles […] une arrivée, un début, une fin » ; les deux : son geste, et ce
   qui lui arrive quand nos sorts le touchent) : il lève la main (mage_soell_cast, n° 129 de la bibliothèque de Higgsfield, 8 crédits ; l'autre
   main : le même mouvement dans un miroir, outils/miroir.mjs) et la tient en haut ; dans sa main, une flamme qui naît, enfle et retombe (sa
   vidéo de fournaise ; en bleu et blanc pour le froid), un cœur de lumière, des éclairs, des flocons ou des braises aspirés. Quand un sort le
   touche : il encaisse (le buste et la tête partent en arrière puis reviennent — calculé : plus de crédits Higgsfield pour un mouvement), le
   chiffre des dégâts monte au-dessus de lui, des flammes ou du givre restent un instant sur l'armure. Le bon sort : « Contré ! », sa main
   s'éteint d'un coup, il recule fort, la zone fond du bord vers le milieu.
   LES ORBES (« 🟡 Orbe », touche O ; « pour les orbes, tu trouves aussi une jolie animation ») : voir plus bas.
   LA VIE DU HÉROS : l'essai n'en avait pas ; il en faut une pour voir les 5 par seconde et les 60. Une barre avec son chiffre (verte, orange
   de 61 à 70, rouge à 60 et moins : § 18.14) ; le soin rend 50 ; à zéro, il tombe, se relève à 100, intouchable 4 s (l'essai ne juge pas la mort). */
const MAINS = {
  glace: { type: 1, duree: 10, contre: 'feu', clip: 'mainG', os: 'LeftHand', coul: 0x8fdcff, lueur: 'glace', tic: 0, ral: 0.4, eclat: 60, I: 6 },
  feu: { type: 2, duree: 6, contre: 'glace', clip: 'mainD', os: 'RightHand', coul: 0xff7a2a, lueur: 'feu', tic: 5, ral: 1, eclat: 60, I: 11 },
};
const GESTE_M = { v: 0.7, haut: 0.83, tenue: 0.7 };   // (son mouvement : la main est tout en haut à 0,83 s du film ; joué à 0,7 — il est lourd —, tenu 0,7 s en haut)
const ZN = { q: null, etat: null, t: 0, x: 0, y: 0, r: 0, rmax: 0, force: 0, fonte: 0, eclat: 0, geste: -1, gv: 1, gTenue: 0, gAct: null, fin: false, tic: 0, part: 0, pied: 0, contres: 0, eclats: 0 };
const HM = { pret: false };   // (ce qu'il a dans la main)
const bordZone = (x, y) => 0.55 * Math.sin(x * 0.83 + 1.3) * Math.sin(y * 0.71 + 0.6) + 0.35 * Math.sin(x * 1.9 - y * 1.37 + 2.1) + 0.2 * Math.sin(x * 3.1 + y * 2.6 - 0.8);   // (les mêmes ondes que dans le fond : bordZ)
const distZone = (x, y) => Math.hypot(x - ZN.x, y - ZN.y) - ZN.r - bordZone(x, y) * 0.9 * Math.min(1, ZN.r * 0.45);
const dansZone = (x, y) => ZN.etat === 'grandit' && distZone(x, y) < 0;
/* un mot ou un chiffre qui monte (les dégâts, « Contré ! ») */
function mot(texte, coul, x, y, z, k) {
  const cle = texte + '|' + coul; if (!MSG[cle]) MSG[cle] = toile(256, 64, c => { c.font = 'bold 40px system-ui, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = 7; c.strokeStyle = 'rgba(0,0,0,.85)'; c.strokeText(texte, 128, 34); c.fillStyle = coul; c.fillText(texte, 128, 34); });
  const sp = sprite(MSG[cle], 1.6, false); sp.scale.set(1.9 * (k || 1), 0.48 * (k || 1), 1); sp.material.depthTest = false; sp.renderOrder = 10; monde.add(sp);
  notes.push({ sp, x, y, z, vx: 0, vy: 0, vz: 0.5 * (k || 1), t: 0, vie: 1.3, fixe: true });
}
/* la vie du héros */
h.vie = 100; h.vieMax = 100; h.terre = 0; h.protege = 0; h.ral = 1;
function blesser(n, quoi) {   // (quoi : 'tic' = les petits dégâts qui durent, sans « Touché ! »)
  if (!NUIT || h.terre > 0 || h.protege > 0 || n <= 0) return 0;
  if (P2.actif && (P2.phase === 'transfo' || P2.phase === 'explose' || P2.phase === 'amis' || P2.fini)) return 0;   // (entre deux tiers, en attendant les amis, et à la fin : plus rien ne le touche)
  h.vie = Math.max(0, h.vie - n);
  if (quoi !== 'continu') son(quoi === 'tic' ? 'tic' : 'blesse');
  if (quoi === undefined && h.sort) annulerSort();   // (§ 18.14 : un gros coup reçu interrompt le sort ; les dégâts qui coulent — flammes, pierre brûlante, rayon —, non)
  if (quoi !== 'continu') mot('−' + Math.round(n), quoi === 'tic' ? '#ffb070' : '#ff6a4a', h.x + (Math.random() - 0.5) * 0.5, h.y, 2.3, quoi === 'tic' ? 0.75 : 1);
  if (quoi === 'tic' || quoi === 'onde') {   /* ('onde' : l'impulsion d'une orbe — un vrai coup, mais qu'on ne peut pas éviter : il ne coupe pas le sort) */ const v = $('rouge'); if (v) { v.style.transition = 'none'; v.style.opacity = '0.45'; requestAnimationFrame(() => { v.style.transition = 'opacity .5s'; v.style.opacity = '0'; }); } }
  if (h.vie > 0 && quoi === undefined && n >= 15) sonReaction('rire', { chance: 0.6, pause: 6 });   // (8 déc. : un héros prend un gros coup — Grosbec rit ; pas à chaque fois)
  if (h.vie <= 0) { h.terre = P2.actif ? P2R.mort.attente : 2.6; h.terre0 = h.terre; bulle('À terre !', '#ff6a4a'); if (P2.actif) { toucher(); if (h.sort) annulerSort(); if (h.proj) { h.proj = null; corps.position.z = 0; } h.saut = null; h.derap = null; loco.v = 0; p2Mort(); } else projeter(); sonVoix('tapis'); }   // (7 déc., 18 h 52, Romain : « quand il y a la lave et qu'on meurt, le personnage se relève puis se recouche » — le film « projeté » finit debout, puis il se couchait pour ses 10 s ; mort, il tombe maintenant directement à la renverse)   // (hors du combat : un pis-aller court, pour les essais)
  return n;
}
function soignerHeros(n) { if (h.terre > 0) return; const v = Math.min(h.vieMax, h.vie + n); son('soin'); if (v > h.vie) mot('+' + Math.round(v - h.vie), '#8dffb0', h.x, h.y, 2.3); h.vie = v; }
function majVie(dt) {
  if (h.etourdi > 0) h.etourdi = Math.max(0, h.etourdi - dt);
  if (h.protege > 0) h.protege -= dt;
  if (h.terre > 0) { h.terre -= dt; if (h.terre <= 0) { h.terre = 0; h.vie = h.vieMax; h.protege = P2R.mort.intouchable; if (P2.actif) p2Relever(); } }
  const b = $('vieHeros'), v = Math.round(h.vie); if (!b || majVie.v === v) return; majVie.v = v;
  b.firstElementChild.style.width = (100 * h.vie / h.vieMax).toFixed(1) + '%'; b.lastElementChild.textContent = '♥ ' + v;
  b.className = v > 70 ? '' : v > 60 ? 'orange' : 'rouge';
}
/* Grosbec encaisse (calculé : le buste et la tête partent en arrière, d'un côté, puis reviennent comme une masse) */
const _axeX = new THREE.Vector3(1, 0, 0), _axeZ = new THREE.Vector3(0, 0, 1), _qC = new THREE.Quaternion(), _qT = new THREE.Quaternion(), _qP = new THREE.Quaternion(), _qI = new THREE.Quaternion();
function chocArmure(force, cote) { if (!armure.m) return; if (armure.choc && armure.choc.f > force && armure.choc.t < 0.25) return; armure.choc = { t: 0, f: force, lat: cote || (Math.random() < 0.5 ? -1 : 1) }; }
function appliquerChoc(dt) {
  const C = armure.choc; C.t += dt;
  if (!armure.chocOs) armure.chocOs = [['Spine02', 0.28], ['Spine01', 0.3], ['Spine', 0.42], ['Head', 0.55]].map(([n, k]) => ({ os: armure.m.getObjectByName(n), k, q: new THREE.Quaternion() })).filter(B => B.os);
  for (const B of armure.chocOs) B.q.copy(B.os.quaternion);   // (la pose du mouvement, sans le choc : on la remet avant la mise à jour suivante)
  armure.chocOk = true; if (C.t > 1.5) { armure.choc = null; armure.chocOk = false; return; }
  const u = Math.max(0, C.t - 0.08), e = Math.sin(Math.min(1, C.t / 0.08) * Math.PI / 2) * Math.exp(-u * 3.2) * Math.cos(u * 4.6), ang = 0.36 * C.f * e;
  for (const B of armure.chocOs) {
    _qC.setFromAxisAngle(_axeX, -ang * B.k); _qT.setFromAxisAngle(_axeZ, C.lat * ang * 0.55 * B.k); _qT.multiply(_qC);   // (autour de l'axe de ses épaules, dans ce sens : le haut du corps part vers le temple, loin des héros)
    B.os.parent.getWorldQuaternion(_qP); _qI.copy(_qP).invert();
    B.os.quaternion.premultiply(_qP).premultiply(_qT).premultiply(_qI);   // (le tour est fait dans le repère de la place : en arrière, c'est en arrière)
  }
}
/* un sort touche l'armure : les dégâts (doublés par l'orbe), le chiffre, le choc, ce qui reste sur elle ; le bon sort arrête sa main */
function toucheArmure(s) {
  // (Romain, 6 déc., 18 h 36 : « quand on est dans un rayon, on ait un boost de 100 % de dégâts ») : debout dans le rayon d'une lanterne (on le coupe, il brûle 15 par seconde),
  // les sorts font deux fois plus mal ; le bonus d'une orbe s'y ajoute (+100 % chacun)
  const S = SORTS[s.q], boost = (OR.bonus > 0 ? 1 : 0) + (dansRayon() ? 1 : 0), n = S.degats * (1 + boost), feu = s.q === 'feu';
  const pris = blesserArmure(n); T2.touches++;
  son('impact', { q: s.q, sur: pris === 'bulle' ? 'bulle' : pris === 'coque' ? 'coque' : 'armure' });
  // (8 déc. : sa bulle arrête le sort — il se moque ; un gros sort le touche — il a mal ; un petit, rarement)
  if (pris === 'bulle') sonReaction('moque', { chance: 0.5, pause: 6 }); else if (pris !== 'coque') sonReaction('aie', { chance: feu || boost ? 0.5 : 0.15, pause: 6 });
  // (le chiffre : à côté de lui, à hauteur d'épaule — au-dessus de sa crête, il sortait de l'écran d'un téléphone ; sous la bulle : rien, elle encaisse)
  if (pris !== 'bulle') mot('−' + n, pris === 'coque' ? '#ffd98a' : boost ? '#ffe27a' : feu ? '#ffb070' : s.q === 'acide' ? '#d6ff70' : '#bfeaff', ARM.x + (Math.random() < 0.5 ? -1 : 1) * (1.9 + Math.random() * 0.5), ARM.y + 0.4, ARM.z + 2.3 + Math.random() * 0.5, feu || boost ? 2.6 : 1.9);
  if (pris === 'bulle') P2.ting = 1; else if (pris !== 'coque') chocArmure(feu ? 1 : 0.5, s.x < ARM.x ? 1 : -1);
  // ce qui éclate sur l'armure : la flamme (en givre pour la note glacée, verdâtre pour l'acide) ; puis des braises qui montent, ou des flocons qui tombent
  preparerMain(); if (HM.pret) { arreter(VID.fourT); HM.tt = 0; HM.tk = feu ? 1 : 0.62; const U = HM.touche.material.uniforms; U.froid.value = s.q === 'glace' ? 1 : 0; U.teinte.value.setRGB(...(s.q === 'acide' ? [0.55, 1.25, 0.25] : [1, 1, 1])); try { VID.fourT.el.playbackRate = 3; } catch (_) {} }
  for (let i = 0; i < (feu ? 16 : 9); i++) {
    const x = ARM.x + (Math.random() - 0.5) * 1.6, z = ARM.z + 1.1 + Math.random() * 1.9, sp = sprite(s.q === 'glace' ? texFlocon : T_LUEUR[s.q], 0.2, true);
    sp.material.depthTest = false; sp.renderOrder = 8; sp.position.copy(G(x, ARM.y + 0.5, z)); monde.add(sp);
    eclats.push({ sp, vx: (Math.random() - 0.5) * 0.9, vy: 0, vz: s.q === 'glace' ? -0.5 - Math.random() * 0.8 : 1.6 + Math.random() * 2, vie: 0.6 + Math.random() * 0.6, t: 0, s0: s.q === 'glace' ? 0.3 : 0.15 });
  }
  { const sp = sprite(T_LUEUR[s.q], 1, true); sp.material.depthTest = false; sp.renderOrder = 8; sp.position.copy(G(ARM.x, ARM.y + 0.5, ARM.z + 2.2)); monde.add(sp); eclats.push({ sp, vx: 0, vy: 0, vz: 0, vie: 0.35, t: 0, s0: feu ? 3.2 : 2.2 }); }
  if (ZN.q && (ZN.etat === 'leve' || ZN.etat === 'grandit') && MAINS[ZN.q].contre === s.q) contrer();
}
const T2 = { touches: 0 };
/* ce qu'il a dans la main : la flamme (sa vidéo de fournaise — en bleu et blanc pour le froid), un cœur, un halo, des éclairs, ce qui est aspiré */
function preparerMain() {
  if (HM.pret || !armure.m || !CP.ecl) return; HM.pret = true;
  HM.flamme = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 1.7).translate(0, (0.5 - 0.3) * 1.7, 0), new THREE.ShaderMaterial({
    uniforms: { t: { value: VID.fourM.tex }, force: { value: 0 }, froid: { value: 0 }, teinte: { value: new THREE.Color(1, 1, 1) } },
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: GLSL_LIN + `uniform sampler2D t; uniform float force; uniform float froid; uniform vec3 teinte; varying vec2 vU;
      void main(){
        vec3 f = lin(texture2D(t, vU).rgb); float L = max(f.r, max(f.g, f.b));
        vec3 gl = mix(vec3(0.03, 0.2, 0.85), vec3(0.5, 0.85, 1.0), smoothstep(0.1, 0.95, L)) * L * 1.05;   // (la même flamme, en froid : bleu profond au bord, bleu pâle au cœur)
        vec3 c = mix(f * 1.15 * teinte, gl, froid) * force; if (max(c.r, max(c.g, c.b)) < 0.003) discard;
        gl_FragColor = vec4(c, 1.0);
        #include <colorspace_fragment>
      }`,
    transparent: true, depthWrite: false, depthTest: false, toneMapped: false, blending: THREE.AdditiveBlending }));
  HM.flamme.frustumCulled = false; HM.flamme.visible = false; HM.flamme.renderOrder = 6; scene.add(HM.flamme);
  HM.ecl = new THREE.Mesh(CP.ecl.mesh.geometry, CP.ecl.mesh.material.clone()); HM.ecl.material.uniforms.t.value = CP.ecl.mesh.material.uniforms.t.value; HM.ecl.frustumCulled = false; HM.ecl.visible = false; HM.ecl.renderOrder = 6; scene.add(HM.ecl);
  HM.halo = sprite(texLueur('rgba(255,255,255,.85)'), 1, true); HM.coeur = sprite(texLueur('rgba(255,255,250,1)'), 1, true);
  for (const S of [HM.halo, HM.coeur]) { S.material.depthTest = false; S.renderOrder = 7; S.material.opacity = 0; scene.add(S); }
  HM.aspire = []; HM.tourne = 0; HM.quand = 0; HM.taille = 1; HM.tv = -1;
  // (un sort le touche : la même flamme, en vrai feu ou en givre, éclate sur son buste — bien plus beau que des petites flammes dessinées)
  HM.touche = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 2.6).translate(0, (0.5 - 0.3) * 2.6, 0), HM.flamme.material.clone()); HM.touche.material.uniforms.t.value = VID.fourT.tex; HM.touche.material.uniforms.force.value = 0.85;
  HM.touche.frustumCulled = false; HM.touche.visible = false; HM.touche.renderOrder = 6; scene.add(HM.touche); HM.tt = -1; HM.tk = 1;
}
function avancerTouche(dt) {
  if (!HM.pret || HM.tt < 0) return; HM.tt += dt * 3;   // (son film, trois fois plus vite : une bouffée)
  const ok = HM.tt < 4.3 && jouerV(VID.fourT, HM.tt, true), os = armure.m.getObjectByName('Spine02') || armure.m.getObjectByName('Hips'); os.getWorldPosition(_va);
  HM.touche.visible = ok; HM.touche.position.copy(_va); HM.touche.quaternion.copy(cam.quaternion); HM.touche.scale.setScalar(HM.tk);
  if (HM.tt >= 4.3) { HM.tt = -1; arreter(VID.fourT); HM.touche.visible = false; }
}
const peutMain = () => !!(NUIT && !ZN.q && CP.t < 0 && vg.tc < 0 && !(vg.t >= 0 && vg.t < 2.4) && armure.mainG && armure.mainD && glaceTex.image && !(armure.parle && armure.parle.isRunning()));
function gesteMain(q, v, tenue, haut) {   // (haut : l'instant du film où il tient sa main ; par défaut, tout en haut)
  const a = armure[MAINS[q].clip]; if (!a) return;
  a.timeScale = v; armure.retourDe = a; a.reset().setEffectiveWeight(1).fadeIn(0.3).play(); armure.attente.fadeOut(0.3);
  Object.assign(ZN, { geste: 0, gv: v, gTenue: tenue, gAct: a, gHaut: haut || GESTE_M.haut }); armure.retour = a.getClip().duration / v + tenue - 0.5;
}
function lancerMain(q) {
  if (!peutMain() || !MAINS[q]) return; preparerMain(); son('main', { q }); sonVoix(q === 'glace' ? 'gelez' : 'chaleur');
  Object.assign(ZN, { q, etat: 'leve', t: 0, r: 0, force: 0, fonte: 0, eclat: 0, fin: false, tic: 0, part: 0, pied: 0 });
  gesteMain(q, GESTE_M.v, GESTE_M.tenue);
  if (HM.pret) { HM.tv = 0; arreter(VID.fourM); HM.flamme.material.uniforms.froid.value = q === 'glace' ? 1 : 0; HM.ecl.material.uniforms.teinte.value.setHex(MAINS[q].coul); HM.halo.material.color.setHex(MAINS[q].coul);
    try { VID.fourM.el.playbackRate = 1; CP.ecl.el.currentTime = 0; if (!window.__pilote) CP.ecl.el.play().catch(() => {}); } catch (_) {} }
}
function contrer() {   // le bon sort a touché l'armure : sa main s'éteint, il recule fort, la zone fond
  const M = MAINS[ZN.q]; ZN.contres++; son('contre'); sonNappeFin('zone', 1.2); sonVoix('contre');   // (« Aïe ! Mes vieux os ! »)   // (« même quand on l'interrompt […] toujours en fondu »)
  mot('Contré !', '#8dffb0', h.x, h.y, 2.25, 1.15); chocArmure(1.5);
  if (ZN.geste >= 0) { ZN.gAct.timeScale = ZN.gv; ZN.geste = -1; armure.retour = 0.01; }   // (il lâche son geste)
  bouffeeMain(M.contre === 'feu' ? 'feu' : 'glace', 26);
  ZN.etat = 'fond'; ZN.t = 0; h.ral = 1;
}
function exploser() {   // la place est pleine : il fait éclater le givre (ou la pierre) — 60 points, où qu'on soit sur la place
  const M = MAINS[ZN.q]; ZN.etat = 'eclate'; ZN.t = 0; ZN.eclat = 1; ZN.eclats++; h.ral = 1; son('eclate', { q: ZN.q }); sonNappeFin('zone', 0.6);
  fen.bouge = Math.max(fen.bouge, 0.95);
  toucher(); blesser(M.eclat);
  const l = prendre(M.coul, 34, 14); if (l) { l.position.copy(G(h.x, h.y, 1.4)); eclats.push({ lum: l, t: 0, vie: 0.6, I: 34 }); }
  for (let i = 0; i < 60; i++) {   // des éclats de glace (ou des braises) qui jaillissent du sol, tout autour
    const a = Math.random() * 6.283, r = 0.6 + Math.random() * 8.5, x = h.x + Math.cos(a) * r, y = h.y + Math.sin(a) * r * 0.8; if (caseDe(GR.libre, x, y) !== 1) continue;
    const feu = ZN.q === 'feu', braise = feu && i % 3 > 0, sp = sprite(feu ? (braise ? T_LUEUR.feu : texFlamme) : texFlocon, 0.3, true); sp.position.copy(G(x, y, 0.1)); monde.add(sp);   // (le feu : surtout des braises qui filent, quelques flammes)
    eclats.push({ sp, vx: Math.cos(a) * 1.2, vy: Math.sin(a) * 0.9, vz: (braise ? 3.5 : 2.2) + Math.random() * 3.2, vie: 0.6 + Math.random() * 0.6, t: -Math.random() * 0.12, s0: feu ? (braise ? 0.16 : 0.38) : 0.42 });
  }
  if (HM.pret) { arreter(VID.fourM); HM.tv = 0; try { VID.fourM.el.playbackRate = 1.6; } catch (_) {} }
  bouffeeMain(ZN.q, 22);
}
function bouffeeMain(q, n) {   // une bouffée qui part de sa main (la fin de son sort, ou le sort contré)
  if (!HM.pret) return; const p = HM.pos || G(ARM.x, ARM.y, ARM.z + 4);
  for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, v = 1.5 + Math.random() * 3.5, sp = sprite(q === 'feu' ? T_LUEUR.feu : texFlocon, 0.3, true);
    sp.material.depthTest = false; sp.renderOrder = 8; sp.position.copy(p); monde.add(sp); eclats.push({ sp, vx: Math.cos(a) * v, vy: 0, vz: Math.sin(a) * v, vie: 0.5 + Math.random() * 0.5, t: 0, s0: q === 'feu' ? 0.18 : 0.34 }); }
  const sp = sprite(T_LUEUR[q === 'feu' ? 'feu' : 'glace'], 1, true); sp.material.depthTest = false; sp.renderOrder = 8; sp.position.copy(p); monde.add(sp); eclats.push({ sp, vx: 0, vy: 0, vz: 0, vie: 0.5, t: 0, s0: 3.2 });
}
function finMain() { sonNappeFin('zone', 0.8); ZN.q = null; ZN.etat = null; ZN.force = 0; ZN.fonte = 0; ZN.eclat = 0; h.ral = 1; fondMat.uniforms.zp.value.set(0, 0, 0, 0); }
function avancerMains(dt, t) {
  const b1 = $('bMainG'), b2 = $('bMainF'), ok = peutMain(); if (b1) b1.classList.toggle('fait', !ok); if (b2) b2.classList.toggle('fait', !ok);
  if (ZN.geste >= 0) {   // son geste : la main monte, il la tient en haut, elle redescend
    ZN.geste += dt; const tH = (ZN.gHaut || GESTE_M.haut) / ZN.gv;
    ZN.gAct.timeScale = ZN.geste >= tH && ZN.geste < tH + ZN.gTenue ? 0 : ZN.gv;
    if (ZN.geste > ZN.gAct.getClip().duration / ZN.gv + ZN.gTenue) ZN.geste = -1;
  }
  if (!ZN.q) { avancerLueurMain(dt, T3.niveau || 0); return; }
  const M = MAINS[ZN.q]; ZN.t += dt; let niveau = 0;
  if (ZN.etat === 'leve') {
    const tH = GESTE_M.haut / GESTE_M.v; niveau = 0.2 + 0.8 * doux(ZN.t / tH);
    if (ZN.t >= tH) {   // la main est en haut : la zone part des pieds du héros
      ZN.etat = 'grandit'; ZN.t = 0; ZN.x = h.x; ZN.y = h.y; ZN.r = 0; sonNappe('zone', ZN.q === 'glace' ? 'givreBoucle' : 'pierreBoucle', { montee: 0.8 });   // (Romain : « tant que le sol est en train de geler, on fait le bruit […] du sol qui gèle […] jusqu'au bout »)
      ZN.rmax = Math.max(...[[-0.8, 0.4], [21.2, 0.4], [-0.8, 19.2], [21.2, 19.2]].map(([x, y]) => Math.hypot(x - h.x, y - h.y))) + 1.8;
    }
  } else if (ZN.etat === 'grandit') {
    niveau = 0.85 + 0.15 * Math.sin(t * 7);
    ZN.force = Math.min(1, ZN.t / 0.2); ZN.r = Math.min(ZN.rmax, 0.9 * doux(ZN.t / 0.3) + (ZN.rmax - 0.9) * ZN.t / M.duree);
    const dedans = dansZone(h.x, h.y) && !h.proj;
    h.ral = dedans ? M.ral : 1; sonNappeNiveau('zone', dedans ? 1.15 : 0.75);
    if (dedans && M.tic && !h.saut) { ZN.tic += dt; if (ZN.tic >= 1) { ZN.tic -= 1; blesser(M.tic, 'tic'); } }   // (5 points par seconde)
    if (dedans) { ZN.pied -= dt; if (ZN.pied <= 0) { ZN.pied = 0.16;   // autour de ses pieds : des flocons, ou des petites flammes
        const sp = sprite(M.type === 1 ? texFlocon : texFlamme, 0.2, true), x = h.x + (Math.random() - 0.5) * 0.9, y = h.y + (Math.random() - 0.5) * 0.6; sp.position.copy(G(x, y, 0.08)); monde.add(sp);
        eclats.push({ sp, vx: (Math.random() - 0.5) * 0.3, vy: 0, vz: M.type === 1 ? 0.5 + Math.random() * 0.4 : 1 + Math.random() * 0.8, vie: 0.6 + Math.random() * 0.4, t: 0, s0: M.type === 1 ? 0.2 : 0.3 }); } }
    ZN.part -= dt; if (ZN.part <= 0 && ZN.r < ZN.rmax - 0.5) { ZN.part = 0.05;   // le long du bord : des flocons qui s'envolent, ou des braises
      for (let e = 0; e < 4; e++) { const a = Math.random() * 6.283; let x = ZN.x + Math.cos(a) * ZN.r, y = ZN.y + Math.sin(a) * ZN.r; const d = distZone(x, y); x -= Math.cos(a) * d; y -= Math.sin(a) * d;
        if (caseDe(GR.libre, x, y) !== 1) continue; const sp = sprite(M.type === 1 ? texFlocon : Math.random() < 0.5 ? texFlamme : T_LUEUR.feu, 0.2, true); sp.position.copy(G(x, y, 0.06)); monde.add(sp);
        eclats.push({ sp, vx: Math.cos(a) * 0.5, vy: Math.sin(a) * 0.4, vz: M.type === 1 ? 0.5 + Math.random() * 0.5 : 0.9 + Math.random() * 0.9, vie: 0.7 + Math.random() * 0.5, t: 0, s0: M.type === 1 ? 0.24 : 0.26 }); break; } }
    // il la fait éclater : s'il ne fait rien d'autre, il relève la main, plus vite, et ça éclate quand elle est en haut
    if (!ZN.fin && ZN.t >= M.duree - GESTE_M.haut / 1.15 - 0.05) { ZN.fin = true; if (ZN.geste < 0 && CP.t < 0 && vg.tc < 0 && !(vg.t >= 0 && vg.t < 2.4) && !(armure.parle && armure.parle.isRunning())) gesteMain(ZN.q, 1.15, 0.2); }
    if (ZN.t >= M.duree) exploser();
  } else if (ZN.etat === 'eclate') {
    niveau = 1.7 * Math.exp(-ZN.t * 3.5); ZN.eclat = Math.exp(-ZN.t * 5); ZN.fonte = doux((ZN.t - 0.2) / 1.0); if (ZN.t > 1.35) finMain();
  } else if (ZN.etat === 'fond') {
    niveau = Math.exp(-ZN.t * 7); ZN.fonte = doux(ZN.t / 1.2); ZN.eclat = 0.35 * Math.exp(-ZN.t * 6); if (ZN.t > 1.3) finMain();
  }
  if (ZN.q) { fondMat.uniforms.zn.value.set(ZN.x, ZN.y, ZN.r, M.type); fondMat.uniforms.zp.value.set(ZN.force, ZN.fonte, ZN.eclat, 0); }
  // la lumière de la zone sur le héros (la lampe de la vague, quand la vague ne s'en sert pas)
  if (vg.t < 0) { const sur = dansZone(h.x, h.y); if (sur) vg.feuL.color.setHex(M.coul); vg.feuL.position.copy(G(h.x, h.y + 0.3, 0.35)); vg.feuL.intensity += ((sur ? M.I : 0) - vg.feuL.intensity) * Math.min(1, dt * 6); }
  avancerLueurMain(dt, niveau);
}
function avancerLueurMain(dt, niveau) {
  if (!HM.pret) return; const M = ZN.q ? MAINS[ZN.q] : T3.niveau > 0.004 ? T3.mainM : null;
  if (!M || niveau <= 0.004) { if (HM.halo.material.opacity > 0 || HM.flamme.visible) { HM.halo.material.opacity = HM.coeur.material.opacity = 0; HM.ecl.visible = HM.flamme.visible = false; if (CP.t < 0) CP.lumGant.intensity = 0; arreter(VID.fourM); HM.tv = -1; for (const A of HM.aspire) scene.remove(A.sp); HM.aspire.length = 0; try { if (CP.t < 0 && vg.tc < 0) CP.ecl.el.pause(); } catch (_) {} } return; }
  const os = armure.m.getObjectByName(M.os); if (!os) return; os.getWorldPosition(_vh); (HM.pos || (HM.pos = new THREE.Vector3())).copy(_vh); monde.worldToLocal(HM.pos);
  const vac = 0.88 + 0.12 * Math.random();
  HM.coeur.position.copy(_vh); HM.coeur.scale.setScalar(0.4 + 0.3 * niveau); HM.coeur.material.opacity = Math.min(0.8, 0.7 * niveau) * vac;
  HM.halo.position.copy(_vh); HM.halo.scale.setScalar(1.1 + 1.1 * niveau); HM.halo.material.opacity = Math.min(0.75, 0.55 * niveau) * vac;
  HM.quand -= dt; if (HM.quand <= 0) { HM.quand = 0.1 + Math.random() * 0.12; HM.tourne = Math.random() * 6.283; HM.taille = 0.85 + Math.random() * 0.35; }
  HM.ecl.position.copy(_vh); HM.ecl.quaternion.copy(cam.quaternion); HM.ecl.rotateZ(HM.tourne); HM.ecl.scale.setScalar((1.3 + 1.3 * Math.min(1.2, niveau)) * HM.taille); HM.ecl.material.uniforms.force.value = niveau * (0.7 + 0.4 * Math.random()); HM.ecl.visible = true;
  if (window.__pilote && CP.ecl.el.readyState >= 2) { try { const d = CP.ecl.el.duration || 4, c = tSim % (d - 0.1); if (Math.abs(CP.ecl.el.currentTime - c) > 0.05) CP.ecl.el.currentTime = c; } catch (_) {} }
  if (CP.t < 0) { CP.lumGant.color.setHex(M.coul); CP.lumGant.position.copy(_vh); CP.lumGant.intensity = 16 * Math.min(1.3, niveau); }
  // la flamme dans sa main : sa vidéo part quand il lève la main (elle naît, enfle, retombe), et repart quand il fait éclater la zone
  if (HM.tv >= 0) { HM.tv += dt * (VID.fourM.el.playbackRate || 1); const okF = HM.tv < 5 && jouerV(VID.fourM, HM.tv, true);
    HM.flamme.visible = okF; HM.flamme.position.copy(_vh); HM.flamme.quaternion.copy(cam.quaternion); HM.flamme.material.uniforms.force.value = 0.8; if (HM.tv >= 5) { HM.tv = -1; arreter(VID.fourM); HM.flamme.visible = false; } }
  // ce que sa main aspire : des flocons (ou des braises) qui tournent autour et y tombent
  if (ZN.etat === 'grandit' || ZN.etat === 'leve') { HM.asp = (HM.asp || 0) - dt; if (HM.asp <= 0 && HM.aspire.length < 14) { HM.asp = 0.09; const sp = sprite(M.type === 1 ? texFlocon : texFlamme, 0.3, true); sp.material.depthTest = false; sp.renderOrder = 7; scene.add(sp); HM.aspire.push({ sp, a: Math.random() * 6.283, r: 1.5 + Math.random() * 0.9, t: 0, vie: 0.7 + Math.random() * 0.4, s: Math.random() < 0.5 ? 1 : -1 }); } }
  cam.matrixWorld.extractBasis(_b1, _b2, _d1);
  for (let i = HM.aspire.length - 1; i >= 0; i--) { const A = HM.aspire[i]; A.t += dt; const u = A.t / A.vie; if (u >= 1) { scene.remove(A.sp); A.sp.material.dispose(); HM.aspire.splice(i, 1); continue; }
    const r = A.r * (1 - u) * (1 - u), a = A.a + A.s * u * 5; A.sp.position.copy(_vh).addScaledVector(_b1, Math.cos(a) * r).addScaledVector(_b2, Math.sin(a) * r); A.sp.material.opacity = Math.sin(Math.PI * u) * Math.min(1, niveau); const k = 0.3 * (1 - 0.5 * u); A.sp.scale.set(k, k, 1); }
}

/* ---------- LES ORBES (§ 18.14 ; Romain, 26 nov. et 5 déc. ; refaites le 6 déc. à 16 h 14) ----------
   L'armure, à moitié cassée, ne retient plus l'énergie : elle lâche une orbe, dorée (Elyra) ou rouge (Raban), au hasard, qui tombe devant
   elle (pas au milieu, pas au fond de la place).
   On marche dessus pour la prendre : elle flotte au-dessus de la tête, on peut tout faire en la portant. On la rapporte à la lanterne de sa
   couleur — la lanterne DORÉE à gauche, la lanterne ROUGE à droite, elles ne changent jamais de côté — : la lanterne, déjà pleine, déborde, et
   le trop-plein passe dans le héros : ses sorts frappent deux fois plus fort pendant 15 s. À la mauvaise lanterne : elle explose (20 points
   à moins de 3,4 pas), pas de bonus. La vague ne la détruit pas ; un cristal qui lui tombe dessus la propulse sur le côté.

   LA RÈGLE DU 6 DÉCEMBRE, 16 h 14 (Romain, après avoir rejoué) : « La boule d'énergie qui tombe au sol et qu'on doit ramener : j'aimerais bien
   que toutes les 5 secondes elle fasse une impulsion qui fasse 20 points de dégâts. Et tant qu'elle est sur le terrain, elle reste indéfiniment.
   Du coup, ça oblige vraiment à la porter au pilier. Sinon, on a envie de juste pas les gérer, se prendre les dégâts et ça passe outre. Mais
   s'il y en a 2 qui font des impulsions à 20 chacune, ça va commencer à donner envie de s'en occuper. »
   → elle n'explose plus au bout de 10 s : ELLE RESTE, et toutes les 5 s (comptées depuis qu'elle a touché le sol) elle lâche UNE IMPULSION :
     une onde de sa couleur qui traverse toute la place : 20 points.
   (Romain, 18 h 36 : « quand on les a sur soi, le timer s'arrête, pète plus ») : PORTÉE, SON HORLOGE S'ARRÊTE, elle ne bat plus et se calme.
   Ce qui est de Claude, à faire valider :
   - l'impulsion touche PARTOUT sur la place, à travers les cristaux (sinon il suffirait de s'éloigner, et « ça passe outre ») ;
   - elle ne coupe pas le sort en cours (on ne peut pas l'éviter : un coup qu'on ne peut pas éviter et qui coupe les sorts, c'est injuste) ;
   - DEUX orbes au plus à la fois (ORBE.max ; à trois, 60 points toutes les 5 s : on meurt en boucle), 10 s au moins entre deux arrivées,
     pas de nouvelle orbe pendant qu'on est à terre ; on en porte une seule à la fois.
   Son horloge : l'anneau au sol autour d'elle (là où l'on marche pour la prendre) se remplit en 5 s, rougit sur la fin, l'onde part, il
   recommence. Portée : pas d'anneau au sol (le sol sous les pieds du héros reste libre), et elle ne bat plus. */
const ORBE = { pouls: 5, degats: 20, bonus: 15, max: 2, ecart: 10, rayon: 3.4, anneau: 1.25, prise: 0.95, depot: 1.9, onde: 27, coul: { or: 0xffc94a, rouge: 0xff3a24 } };
const OR = { liste: [], jeux: [], pret: false, bonus: 0, bonusQ: null, rouge: 0, voulu: 0, prises: 0, bons: 0, mauvais: 0, explosees: 0, pouls: 0, tDerniere: -99, dernier: null,
  // (pour les essais et le reste du jeu : « l'orbe » = la plus ancienne des orbes présentes)
  get etat() { return OR.liste.length ? OR.liste[0].etat : null; }, get q() { return OR.liste.length ? OR.liste[0].q : null; },
  get x() { return OR.liste.length ? OR.liste[0].x : 0; }, get y() { return OR.liste.length ? OR.liste[0].y : 0; }, get z() { return OR.liste.length ? OR.liste[0].z : 0; },
  get t() { return OR.liste.length ? OR.liste[0].t : 0; }, get tp() { return OR.liste.length ? OR.liste[0].tp : 0; },
  get cercle() { return OR.jeux[0] && OR.jeux[0].cercle; }, get ombre() { return OR.jeux[0] && OR.jeux[0].ombre; }, get fil() { return OR.jeux[0] && OR.jeux[0].fil; }, get mat() { return OR.jeux[0] && OR.jeux[0].mat; } };
function matOrbe() {
  return new THREE.ShaderMaterial({ uniforms: { t: { value: 0 }, coul: { value: new THREE.Color(1, 0.8, 0.3) }, inst: { value: 0 }, force: { value: 1 } },
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform float t; uniform vec3 coul; uniform float inst; uniform float force; varying vec2 vU;
      float hh(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      void main(){
        vec2 q = vU * 2.0 - 1.0; float r = length(q); if (r > 1.0) discard; float a = atan(q.y, q.x);
        // des filaments d'énergie qui tournent autour du cœur, dans les deux sens ; le cœur presque blanc ; l'aura
        float f1 = 0.5 + 0.5 * sin(a * 3.0 + t * 3.1 + r * 9.0), f2 = 0.5 + 0.5 * sin(a * 5.0 - t * 4.3 + r * 6.0 + 1.7), f3 = 0.5 + 0.5 * sin(a * 2.0 - t * 1.9 - r * 13.0);
        float fil = pow(f1 * f2, 2.2) * 1.9 + pow(f3, 6.0) * 0.6; fil *= smoothstep(0.95, 0.3, r) * smoothstep(0.08, 0.3, r);
        float coeur = exp(-r * r * 22.0), aura = exp(-r * r * 4.0), bat = 0.82 + 0.18 * sin(t * (5.0 + 22.0 * inst * inst));
        // (les étincelles : des petits points ronds qui s'allument et s'éteignent, de plus en plus nombreux quand elle devient instable)
        vec2 ce = floor(q * 7.0), tk = vec2(floor(t * 9.0)); float al = hh(ce + tk * 1.7), ph = fract(t * 9.0);
        vec2 oc = fract(q * 7.0) - 0.5 - (vec2(hh(ce * 1.3 + tk + 4.1), hh(ce * 2.1 - tk + 9.7)) - 0.5) * 0.6;
        float et = smoothstep(0.2, 0.0, length(oc)) * step(0.93 - 0.2 * inst, al) * sin(3.14159 * ph) * smoothstep(1.0, 0.5, r) * (0.5 + 1.2 * inst);
        vec3 c = coul * (aura * 0.85 + fil * 0.9) * bat + vec3(1.0, 0.96, 0.88) * (coeur * 1.9 + et);
        gl_FragColor = vec4(c * force, 1.0);
      }`, transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, toneMapped: false });
}
/* l'anneau au sol : l'horloge de l'impulsion (il se remplit comme une montre, rougit sur la fin, s'allume d'un coup quand l'onde part) ; et là où l'on marche pour la prendre */
function matAnneauOrbe() {
  return new THREE.ShaderMaterial({ transparent: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false, toneMapped: false,
    uniforms: { k: { value: 0 }, coul: { value: new THREE.Color(1, 0.8, 0.3) }, force: { value: 0 }, eclat: { value: 0 }, temps: { value: 0 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform float k; uniform vec3 coul; uniform float force; uniform float eclat; uniform float temps; varying vec2 vUv;
      void main(){ if (force + eclat < 0.003) discard; vec2 p = vUv * 2.0 - 1.0; float r = length(p), a = atan(p.x, p.y) / 6.2831853 + 0.5;
        float anneau = smoothstep(0.74, 0.8, r) * (1.0 - smoothstep(0.92, 1.0, r)), rempli = step(a, k), urgence = smoothstep(0.6, 1.0, k);
        float bat = 0.8 + 0.2 * sin(temps * (5.0 + 22.0 * k * k)), dedans = 1.0 - smoothstep(0.0, 0.8, r);
        vec3 chaud = mix(coul, vec3(1.0, 0.16, 0.06), urgence);                                   // (sur la fin, tout vire au rouge)
        float tete = anneau * exp(-pow((a - k) * 30.0, 2.0)) * 1.6 * step(0.004, k) * step(k, 0.996);
        vec3 c = chaud * (anneau * (0.22 + 1.2 * rempli) * bat + dedans * 0.12 * k * k) + vec3(1.0) * (tete + anneau * rempli * 0.3 * urgence);
        c = c * force + vec3(1.0, 0.86, 0.66) * eclat * (dedans * 1.2 + anneau * 1.5);            // (l'éclat : l'onde part)
        gl_FragColor = vec4(c, 1.0); }` });
}
function preparerOrbe() {
  if (OR.pret) return; OR.pret = true;
  const texOmbre = toile(64, 64, x => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(0,0,0,.9)'); g.addColorStop(0.55, 'rgba(0,0,0,.6)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });
  const texOnde = toile(256, 256, x => { const g = x.createRadialGradient(128, 128, 60, 128, 128, 128); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.72, 'rgba(255,255,255,.15)'); g.addColorStop(0.9, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); });
  const texSol = texLueur('rgba(255,255,255,.9)'), plan = new THREE.PlaneGeometry(1, 1);
  for (let i = 0; i < ORBE.max; i++) {   // (tout ce qu'il faut pour dessiner une orbe, fait d'avance pour chacune : rien n'est créé en plein jeu)
    const mat = matOrbe(), m = new THREE.Mesh(plan, mat); m.frustumCulled = false; m.renderOrder = 9; m.visible = false; scene.add(m);
    const sol = new THREE.Mesh(plan, new THREE.MeshBasicMaterial({ map: texSol, transparent: true, opacity: 0, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, toneMapped: false })); sol.renderOrder = -6; monde.add(sol);
    /* (Romain, 6 déc., 14 h 03 : « ça aurait été bien qu'il y ait une ombre sur le sol parce qu'en fait, on sait pas exactement où elle est ») : son ombre, noire, juste dessous */
    const ombre = new THREE.Mesh(plan, new THREE.MeshBasicMaterial({ map: texOmbre, transparent: true, opacity: 0, depthWrite: false, depthTest: false, toneMapped: false })); ombre.renderOrder = -7; monde.add(ombre);
    const cercle = new THREE.Mesh(new THREE.PlaneGeometry(2 * ORBE.anneau, 2 * ORBE.anneau), matAnneauOrbe()); cercle.renderOrder = -6; cercle.frustumCulled = false; monde.add(cercle);
    const onde = new THREE.Mesh(plan, new THREE.MeshBasicMaterial({ map: texOnde, transparent: true, opacity: 0, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, toneMapped: false })); onde.renderOrder = -5; onde.frustumCulled = false; monde.add(onde);
    /* (14 h 05 : « je sais pas si c'est facile à comprendre qu'il faut amener à droite ou à gauche ») : un fil de lumière de l'orbe à SA lanterne */
    const fil = rubanFlux(1.1, 7, 0.9); fil.renderOrder = 7;
    OR.jeux.push({ m, mat, sol, ombre, cercle, onde, fil, libre: true, ex: null });
  }
  OR.pilier = { or: rubanFlux(2.4, 5, 0.55), rouge: rubanFlux(2.4, 5, 0.55) };   // (la colonne de lumière qui descend dans la lanterne qui attend une orbe)
  for (const q of ['or', 'rouge']) OR.pilier[q].material.uniforms.coul.value.setHex(ORBE.coul[q]);
  OR.aura = new THREE.Mesh(plan, new THREE.MeshBasicMaterial({ map: texCercle, transparent: true, opacity: 0, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, toneMapped: false })); OR.aura.renderOrder = -5; monde.add(OR.aura);
  OR.auraH = sprite(texLueur('rgba(255,255,255,.8)'), 2.2, true); OR.auraH.material.opacity = 0; OR.auraH.renderOrder = 2; monde.add(OR.auraH);
  OR.halos = { or: sprite(texLueur('rgba(255,205,90,.95)'), 3, true), rouge: sprite(texLueur('rgba(255,70,40,.95)'), 3, true) };
  for (const q of ['or', 'rouge']) { const L = RECEP[q], H = OR.halos[q]; H.position.copy(G(L.x, L.y + 0.1, L.z)); H.material.opacity = 0; H.material.depthTest = false; H.renderOrder = 5; monde.add(H); }
  const texJet = toile(8, 64, x => { const g = x.createLinearGradient(0, 0, 0, 64); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.3, 'rgba(255,255,255,.45)'); g.addColorStop(0.5, 'rgba(255,255,255,1)'); g.addColorStop(0.7, 'rgba(255,255,255,.45)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 8, 64); });
  OR.jet = new THREE.Mesh(plan, new THREE.MeshBasicMaterial({ map: texJet, transparent: true, opacity: 0, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, toneMapped: false, side: THREE.DoubleSide })); OR.jet.frustumCulled = false; OR.jet.renderOrder = 8; OR.jet.visible = false; scene.add(OR.jet);
}
const RECEP = NUIT ? { or: nuit.lanternes[0], rouge: nuit.lanternes[1] } : null;   // (la lanterne de gauche : dorée ; celle de droite : rouge)
const peutOrbe = () => !!(NUIT && armure.m && OR.liste.length < ORBE.max);
function lancerOrbe(q) {
  if (!peutOrbe()) return null; preparerOrbe();
  const J = OR.jeux.find(j => j.libre); if (!J) return null; J.libre = false;
  q = q === 'or' || q === 'rouge' ? q : alea() < 0.5 ? 'or' : 'rouge'; OR.voulu = 1;   // (la lanterne de droite vire au rouge à la première orbe, et le reste)
  semer(1); let cx = 10.6, cy = 4.5; for (let e = 0; e < 80; e++) { const x = 4.5 + alea() * 12, y = 2.6 + alea() * 4.2; if (libre(x, y) && Math.hypot(x - h.x, y - h.y) > 1.6 && !OR.liste.some(o => Math.hypot(x - (o.etat === 'vol' ? o.cx : o.x), y - (o.etat === 'vol' ? o.cy : o.y)) < 3)) { cx = x; cy = y; break; } }   // (devant lui : ni au milieu, ni au fond de la place ; pas sur une autre orbe)
  if (window.__orbe) { cx = window.__orbe[0]; cy = window.__orbe[1]; }   // (pour les essais)
  const c = ORBE.coul[q], o = { J, q, etat: 'vol', t: 0, tp: 0, tv: 0, x0: ARM.x, y0: ARM.y + 0.7, z0: ARM.z + 1.9, cx, cy, x: ARM.x, y: ARM.y + 0.7, z: ARM.z + 1.9, lum: prendre(c, 0, 6), eclat: 0 };
  J.mat.uniforms.coul.value.setHex(c); J.sol.material.color.setHex(c); J.cercle.material.uniforms.coul.value.setHex(c); J.fil.material.uniforms.coul.value.setHex(c); J.onde.material.color.setHex(c); J.m.visible = true;
  OR.liste.push(o); OR.tDerniere = P2.t; son('orbe'); sonReaction('effort', { chance: 0.7, pause: 8 });   // (8 déc. : il pousse un grognement en la lançant)
  chocArmure(0.7); { const sp = sprite(T_LUEUR[q], 1, true); sp.material.depthTest = false; sp.renderOrder = 8; sp.position.copy(G(ARM.x, ARM.y + 0.6, ARM.z + 1.9)); monde.add(sp); eclats.push({ sp, vx: 0, vy: 0, vz: 0, vie: 0.5, t: 0, s0: 4 }); }
  return o;
}
function oterOrbe(o) {   // (elle s'en va : ses dessins s'éteignent et retournent dans la réserve)
  const J = o.J, i = OR.liste.indexOf(o); if (i >= 0) OR.liste.splice(i, 1);
  rendreL(o.lum); o.lum = null; o.etat = null; J.m.visible = false; J.sol.material.opacity = 0; J.ombre.material.opacity = 0; J.cercle.material.uniforms.force.value = 0; J.fil.visible = false; J.libre = true;
}
function exploserOrbe(bon, o) {   // (bon : rapportée à la bonne lanterne — pas d'auréole, c'est la lanterne qui déborde ; sinon : à la mauvaise lanterne, elle explose)
  o = o || OR.liste[0]; if (!o) return; const c = ORBE.coul[o.q], x = o.x, y = o.y, J = o.J;
  if (!bon) { OR.explosees++; son('orbeMauvaise'); J.ex = { t: 0, x, y, r: ORBE.rayon, d: 0.6 }; fen.bouge = Math.max(fen.bouge, 0.85);
    const pris = Math.hypot(h.x - x, h.y - y) < ORBE.rayon ? blesser(ORBE.degats) : 0; if (pris) toucher(); OR.dernier = { t: P2.t, pris, quoi: 'explosion' };
    const ce = o.q === 'or' ? C_OR : C_ROUGE; for (let i = 0; i < 46; i++) { const a = Math.random() * 6.283, v = 2.5 + Math.random() * 5.5; etinc(x, y, Math.max(0.4, o.z), Math.cos(a) * v, Math.sin(a) * v, 1.5 + Math.random() * 4, 0.5 + Math.random() * 0.5, 0.2 + Math.random() * 0.16, i % 4 ? ce : C_BLANC, 8); } }
  const l = prendre(c, 55, 10); if (l) { l.position.copy(G(x, y, Math.max(0.6, o.z))); eclats.push({ lum: l, t: 0, vie: 0.5, I: 55 }); }
  oterOrbe(o);
}
/* l'impulsion : une onde de sa couleur traverse toute la place, à travers les cristaux ; 20 points où qu'on soit ; elle ne coupe pas le sort */
function impulsionOrbe(o) {
  OR.pouls++; son('impulsion'); o.eclat = 1; o.J.ex = { t: 0, x: o.x, y: o.y, r: ORBE.onde, d: 0.75 }; fen.bouge = Math.max(fen.bouge, 0.35);
  const pris = blesser(ORBE.degats, 'onde'); OR.dernier = { t: P2.t, pris, quoi: 'impulsion' }; p2Note('impulsion', { q: o.q, pris });
  const ce = o.q === 'or' ? C_OR : C_ROUGE; for (let i = 0; i < 18; i++) { const a = i / 18 * 6.283, v = 5 + Math.random() * 3; etinc(o.x, o.y, Math.max(0.3, o.z), Math.cos(a) * v, Math.sin(a) * v, 0.6 + Math.random() * 1.2, 0.4 + Math.random() * 0.3, 0.2, i % 3 ? ce : C_BLANC, 3); }
  const l = prendre(ORBE.coul[o.q], 34, 12); if (l) { l.position.copy(G(o.x, o.y, Math.max(0.6, o.z))); eclats.push({ lum: l, t: 0, vie: 0.4, I: 34 }); }
}
function orbeSousCristal(c) {   // un cristal lui tombe dessus : elle n'est pas écrasée, elle est propulsée sur le côté
  for (const o of OR.liste) {
    if (o.etat !== 'sol' && o.etat !== 'vol') continue; if (Math.hypot(o.x - c.x, o.y - c.y) > 1.5) continue;
    let a = Math.atan2(o.y - c.y, o.x - c.x); if (Math.hypot(o.x - c.x, o.y - c.y) < 0.05) a = Math.random() * 6.283;
    for (let e = 0; e < 12; e++) { const x = c.x + Math.cos(a) * 2.9, y = c.y + Math.sin(a) * 2.9; if (libre(x, y)) { Object.assign(o, { etat: 'vol', tv: 0, x0: o.x, y0: o.y, z0: Math.max(0.5, o.z), cx: x, cy: y }); break; } a += 0.55; }
  }
}
function lacherOrbes() { for (const o of OR.liste) if (o.etat === 'portee') { o.etat = 'sol'; o.tv = 0; } }   // (le héros tombe : l'orbe qu'il portait reste là où il tombe)
function avancerOrbes(dt, t) {
  const bt = $('bOrbe'); if (bt) bt.classList.toggle('fait', !peutOrbe());
  // la lanterne de droite vire au rouge (sa lampe, son halo, son verre peint) ; les deux lanternes appellent l'orbe de leur couleur
  if (OR.voulu && OR.rouge < 1) { OR.rouge = Math.min(1, OR.rouge + dt / 1.2); const L = RECEP.rouge, k = doux(OR.rouge); L.l.color.setHex(0xffb468).lerp(_rougeL, k); L.pt.color.setHex(0xffb060).lerp(_rougeL, k); if (piliers[1]) { piliers[1].halo.material.color.setRGB(1, 1 - 0.75 * k, 1 - 0.8 * k); piliers[1].m.uniforms.rougeur.value = k; } }
  if (OR.halos) for (const q of ['or', 'rouge']) {   // (SA lanterne s'allume fort, une colonne de lumière y descend ; l'autre reste éteinte)
    const attend = OR.liste.some(o => o.q === q && o.etat !== 'depot'), veut = attend ? 0.8 + 0.2 * Math.sin(t * 6) : OR.debord && OR.debord.q === q ? 1 : 0, H = OR.halos[q];
    H.material.opacity += (veut - H.material.opacity) * Math.min(1, dt * 6); const k = 2.6 + 3.0 * H.material.opacity; H.scale.set(k, k, 1);
    const P = OR.pilier[q], L = RECEP[q]; P.vu = (P.vu || 0) + ((attend ? 1 : 0) - (P.vu || 0)) * Math.min(1, dt * 4);
    if (P.vu > 0.02) { _ra.copy(G(L.x, L.y, L.z + 7.5)).applyMatrix4(monde.matrixWorld); _rb.copy(G(L.x, L.y, L.z)).applyMatrix4(monde.matrixWorld); poserRuban(P, _ra, _rb, 1.5, (0.5 + 0.2 * Math.sin(t * 6)) * P.vu, t); } else P.visible = false;
  }
  if (OR.bonus > 0) {   // le trop-plein dans le héros : une aura de la couleur de l'orbe, qui pâlit sur la fin
    OR.bonus -= dt; const f = Math.min(1, OR.bonus / 2.5), c = ORBE.coul[OR.bonusQ];
    OR.aura.material.color.setHex(c); OR.aura.position.copy(G(h.x, h.y, 0.03)); OR.aura.rotation.z += dt * 2.2; const k = 2.3 + 0.2 * Math.sin(t * 5); OR.aura.scale.set(k, k, 1); OR.aura.material.opacity = 0.85 * f;
    OR.auraH.material.color.setHex(c); OR.auraH.position.copy(G(h.x, h.y, 1.0)); OR.auraH.material.opacity = (0.3 + 0.08 * Math.sin(t * 7)) * f;
    if (Math.random() < dt * 9) { const a = Math.random() * 6.283; etinc(h.x + Math.cos(a) * 0.5, h.y + Math.sin(a) * 0.35, 0.2, 0, 0, 1.4 + Math.random(), 0.6 + Math.random() * 0.4, 0.15, OR.bonusQ === 'or' ? C_OR : C_ROUGE, 0); }
    if (OR.bonus <= 0) { OR.bonus = 0; OR.aura.material.opacity = 0; OR.auraH.material.opacity = 0; }
  }
  if (OR.debord) {   // la lanterne déborde : un jet de sa lumière va de la lanterne au héros
    const D = OR.debord; D.t += dt; const u = D.t / 0.55, L = RECEP[D.q];
    if (u >= 1) { OR.debord = null; OR.jet.visible = false; }
    else { _ra.copy(G(L.x, L.y, L.z)).applyMatrix4(monde.matrixWorld); _rb.copy(G(h.x, h.y, 1.2)).applyMatrix4(monde.matrixWorld); _rc.subVectors(_rb, _ra); const Lg = _rc.length(); _rc.normalize(); _rd.subVectors(cam.position, _ra).cross(_rc).normalize(); _re.crossVectors(_rc, _rd); _rm.makeBasis(_rc, _rd, _re);
      const a = Math.min(1, u * 2.2), b = Math.max(0, u * 2.2 - 1.2);   // (la tête du jet part de la lanterne, sa queue la suit)
      OR.jet.visible = true; OR.jet.material.color.setHex(ORBE.coul[D.q]); OR.jet.quaternion.setFromRotationMatrix(_rm); OR.jet.position.copy(_ra).addScaledVector(_rc, Lg * (a + b) / 2); OR.jet.scale.set(Math.max(0.01, Lg * (a - b)), 0.9, 1); OR.jet.material.opacity = 1; }
  }
  for (const J of OR.jeux) {   // les ondes en cours (l'impulsion : toute la place ; l'explosion à la mauvaise lanterne : 3,4 pas), et l'éclat de l'anneau
    if (J.ex) { const E = J.ex; E.t += dt; const u = E.t / E.d; if (u >= 1) { J.ex = null; J.onde.material.opacity = 0; } else { const k = 2 * E.r * (0.04 + 0.96 * (1 - (1 - u) * (1 - u))); J.onde.position.copy(G(E.x, E.y, 0.05)); J.onde.scale.set(k, k, 1); J.onde.material.opacity = (1 - u) * (E.r > 10 ? 0.85 : 1); } }
    const Uc = J.cercle.material.uniforms; if (Uc.eclat.value > 0) Uc.eclat.value = Math.max(0, Uc.eclat.value - dt / 0.45);
  }
  let portee = OR.liste.some(o => o.etat === 'portee');
  for (const o of OR.liste.slice()) {
    const J = o.J; o.t += dt;
    if (o.etat === 'vol') {   // elle tombe de l'armure en cloche, rebondit un peu
      o.tv += dt; const u = Math.min(1, o.tv / 0.95); o.x = o.x0 + (o.cx - o.x0) * u; o.y = o.y0 + (o.cy - o.y0) * u; o.z = o.z0 + (0.55 - o.z0) * u + 2.6 * Math.sin(Math.PI * u) * (1 - 0.35 * u);
      if (u >= 1) { o.etat = 'sol'; o.tv = 0; son('orbePose'); poussiere(o.x, o.y, Math.random() * 6.283); }
    } else if (o.etat === 'sol') {
      o.tv += dt; o.z = 0.55 + 0.25 * Math.abs(Math.sin(o.tv * 5)) * Math.exp(-o.tv * 2.5) + 0.06 * Math.sin(t * 2.4);
      if (!portee && !h.proj && h.terre <= 0 && Math.hypot(h.x - o.x, h.y - o.y) < ORBE.prise) { o.etat = 'portee'; o.tv = 0; OR.prises++; portee = true; son('orbePrise'); }   // on marche dessus : on la prend (une seule à la fois)
    } else if (o.etat === 'portee') {   // au-dessus de la tête ; on peut tout faire
      o.tv += dt; const k = Math.min(1, dt * 12); o.x += (h.x - o.x) * k; o.y += (h.y - o.y) * k; o.z += (2.12 + 0.06 * Math.sin(t * 3) + corps.position.z - o.z) * k;
      for (const q of ['or', 'rouge']) { const L = RECEP[q]; if (Math.hypot(h.x - L.x, h.y - L.y) < ORBE.depot) { o.etat = 'depot'; o.tv = 0; o.vers = q; o.x0 = o.x; o.y0 = o.y; o.z0 = o.z; break; } }
    } else if (o.etat === 'depot') {   // elle file dans la lanterne
      o.tv += dt; const u = Math.min(1, o.tv / 0.3), L = RECEP[o.vers]; o.x = o.x0 + (L.x - o.x0) * u; o.y = o.y0 + (L.y - o.y0) * u; o.z = o.z0 + (L.z - o.z0) * u;
      if (u >= 1) { if (o.vers === o.q) { OR.bons++; son('orbeBonne'); sonReaction('enerve', { fort: true }); OR.bonus = ORBE.bonus; OR.bonusQ = o.q; OR.debord = { t: 0, q: o.q }; exploserOrbe(true, o); mot('× 2', '#ffe27a', h.x, h.y, 2.7, 1.3); } else { OR.mauvais++; exploserOrbe(false, o); sonReaction('rire', { chance: 0.8, pause: 4 }); } continue; }
    }
    // son horloge : 5 s, comptées depuis qu'elle a touché le sol ; l'impulsion ; et ça recommence, tant qu'elle est là
    // (Romain, 6 déc., 18 h 36 : « les orbes, quand on les a sur soi, le timer s'arrête, pète plus ») : son horloge n'avance qu'au sol ; portée, elle s'arrête (et reprend où elle en était si elle retombe)
    if (o.etat === 'sol') { o.tp += dt; if (o.tp >= ORBE.pouls) { o.tp -= ORBE.pouls; impulsionOrbe(o); J.cercle.material.uniforms.eclat.value = 1; } }
    const U0 = clamp(o.tp / ORBE.pouls, 0, 1); o.uv = o.uv === undefined ? U0 : o.uv + ((o.etat === 'portee' ? 0 : U0) - o.uv) * Math.min(1, dt * 5);   // (portée, elle se calme : ni gonflée, ni tremblante)
    const U = o.uv, bt2 = Math.sin(t * (5 + 22 * U * U)); o.eclat = Math.max(0, o.eclat - dt * 3);
    // son dessin : elle gonfle et bat de plus en plus vite jusqu'à l'impulsion
    J.mat.uniforms.t.value = t; J.mat.uniforms.inst.value = U; J.mat.uniforms.force.value = 1 + 1.2 * o.eclat;
    _ra.copy(G(o.x, o.y, o.z)).applyMatrix4(monde.matrixWorld); J.m.position.copy(_ra); J.m.quaternion.copy(cam.quaternion);
    const tremble = U > 0.6 ? (U - 0.6) * 0.16 : 0, s = (1.7 + 0.9 * U + 0.9 * o.eclat) * (1 + 0.06 * bt2); J.m.scale.set(s, s, 1); J.m.position.x += (Math.random() - 0.5) * tremble; J.m.position.z += (Math.random() - 0.5) * tremble;
    J.sol.position.copy(G(o.x, o.y, 0.02)); const ks = 1.3 + 0.9 * U; J.sol.scale.set(ks, ks * 0.8, 1); J.sol.material.opacity = o.etat === 'portee' || o.etat === 'depot' ? 0 : (0.16 + 0.2 * U) * (0.8 + 0.2 * bt2);
    if (o.lum) { o.lum.position.copy(G(o.x, o.y, o.z)); o.lum.intensity = (10 + 22 * U) * (0.85 + 0.15 * bt2); }
    // son ombre et son anneau ; pendant qu'elle vole, ils sont déjà là où elle va tomber ; portée : ni l'un ni l'autre (le sol sous le héros reste libre)
    const vol = o.etat === 'vol', gx = vol ? o.cx : o.x, gy = vol ? o.cy : o.y, pres = vol ? doux(o.tv / 0.95) : 1, haut = vol ? 0 : Math.max(0, o.z - 0.55), auSol = vol || o.etat === 'sol';
    const ko = (0.55 + 0.45 * pres) * (1 - 0.25 * Math.min(1, haut)); J.ombre.position.copy(G(gx, gy, 0.015)); J.ombre.scale.set(1.7 * ko, 1.2 * ko, 1); J.ombre.material.opacity = auSol ? 0.35 + 0.65 * pres : 0;
    const Uc = J.cercle.material.uniforms; J.cercle.position.copy(G(gx, gy, 0.02)); Uc.k.value = U0; Uc.temps.value = t; Uc.force.value += ((auSol ? 1 : 0) - Uc.force.value) * Math.min(1, dt * 7);
    const Lq = RECEP[o.q], vu = o.etat === 'depot' ? 0 : Math.min(1, o.t / 0.5);
    _rb.copy(G(Lq.x, Lq.y, Lq.z)).applyMatrix4(monde.matrixWorld); poserRuban(J.fil, _ra.copy(G(o.x, o.y, o.z)).applyMatrix4(monde.matrixWorld), _rb, 0.24 + 0.06 * Math.sin(t * 7), 0.8 * vu, t);
    if (Math.random() < dt * (3 + 22 * U)) { const a = Math.random() * 6.283, v = 0.6 + 2 * U; etinc(o.x, o.y, o.z, Math.cos(a) * v, Math.sin(a) * v * 0.6, (Math.random() - 0.3) * v, 0.35 + Math.random() * 0.3, 0.13, o.q === 'or' ? C_OR : C_ROUGE, 0); }
  }
}
const _rougeL = new THREE.Color(0xff3a20);
function avancerTiers2(dt, t) { chaufferTiers2(); majVie(dt); avancerMains(dt, t); avancerTouche(dt); avancerOrbes(dt, t); }
/* ---------- PLUS D'À-COUPS (Romain, 5 déc., 18 h 59 : « des ralentissements quand les robots réparateurs arrivent ») ----------
   La première fois qu'une sorte de chose apparaît, la carte graphique prépare un « programme de dessin » pour elle, et l'image se fige
   pendant ce temps (mesuré ici : une demi-seconde pour un réparateur, autant pour la première main de Grosbec). Deux règles :
   1. garderProgrammes : un programme préparé est gardé pour toujours. Avant, il était jeté dès que le dernier objet qui s'en servait
      disparaissait, et refait à l'apparition suivante : à chaque note lancée (sa traînée, sa lueur au sol), à chaque nouveau groupe de
      réparateurs. (three.js compte les utilisateurs d'un programme : on s'ajoute une fois à chacun, il ne tombe plus jamais à zéro.)
   2. chauffer : ce qui apparaîtra plus tard est dessiné une fois d'avance, tout petit, loin hors de l'écran, pendant le chargement. */
function garderProgrammes() { const P = rendu.info.programs; if (P) for (const p of P) if (!p.__garde) { p.__garde = true; p.usedTimes++; } }
const _geoChauffe = new THREE.PlaneGeometry(0.01, 0.01);
function chauffer(matieres, apres) {
  const gr = new THREE.Group(); gr.position.copy(G(-60, 6, 0));
  for (const m of matieres) { const o = m.isSpriteMaterial ? new THREE.Sprite(m) : new THREE.Mesh(_geoChauffe, m); if (o.isSprite) o.scale.set(0.01, 0.01, 1); o.frustumCulled = false; gr.add(o); }   // (une matière de panneau tourné vers la caméra se prépare sur un panneau)
  const montrer = () => { monde.add(gr); let n = 0; const tour = () => { if (++n < 3) requestAnimationFrame(tour); else { monde.remove(gr); if (apres) apres(); } }; requestAnimationFrame(tour); };
  let p = null; try { p = rendu.compileAsync(gr, cam, scene); } catch (_) {}   // (préparé sans bloquer l'image quand le navigateur sait le faire)
  if (p && p.then) p.then(montrer, montrer); else montrer();
}
function chaufferTiers2() {   // la flamme dans sa main, les éclairs, la flamme d'un coup reçu, l'orbe, le jet de la lanterne ; et la traînée et la lueur au sol d'une note
  if (T2.chaud) return; preparerMain(); if (!HM.pret) return; preparerOrbe(); T2.chaud = 1;
  const temp = [new THREE.MeshBasicMaterial({ map: PORTEE.feu, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false }),
    new THREE.MeshBasicMaterial({ map: T_LUEUR.feu, transparent: true, opacity: 0.45, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })];
  /* (7 déc. après-midi) le cristal debout et celui qui tombe : leurs programmes se préparaient à chaque série (mesuré : deux de plus en pleine
     partie, un à-coup). Ces deux matières-là ne sont JAMAIS jetées : tant qu'elles vivent, three.js garde le même numéro à leurs morceaux de
     programme, et chaque série de cristaux retrouve le programme déjà prêt (jetées, ces numéros changent et tout est refait). */
  T2.garde = [matCristal(false, { u: 0.5, v: 0.5 }, 0), matTombe(false, 0), matTas(T_LUEUR.or)];   // (et le tas de pierres des rochers)
  chauffer([...T2.garde, HM.flamme.material, HM.ecl.material, HM.touche.material, OR.jeux[0].mat, OR.jet.material, OR.jeux[0].cercle.material, OR.jeux[0].ombre.material, OR.jeux[0].fil.material, OR.jeux[0].onde.material, OR.jeux[0].sol.material, ...(coupDevant ? [coupDevant.material] : []), ...temp], () => { for (const m of temp) m.dispose(); T2.chaud = 2; });
}

/* ---------- la boucle ---------- */
const attendu = new Set(NUIT ? ['fond', 'crev', 'crevA', 'feu', 'arrivee', 'pilier-g', 'pilier-d', 'barde', 'armure'] : PIST && PEINT ? ['fond', 'prof', 'portes', 'anim', 'sol', 'barde'].concat(COMBAT ? ['golems'] : []) : ['fond', 'prof', 'barde']); let demarre = false;
const N_ATTENDU = attendu.size;
function pret(n) { attendu.delete(n); window.V3AVANCE = 1 - attendu.size / N_ATTENDU; if (!attendu.size && !demarre) { demarre = true; if (COMBAT && window.COMBAT.chauffer) { try { window.COMBAT.chauffer(); } catch (e) { console.error(e); } }   /* (le combat du Pisteur : ses dessins rares, préparés quand tout est chargé) */ $('charge').style.display = 'none'; window.V3PRET = true; } }
let avant = performance.now(), ips = 60, nImg = 0, t0 = avant;
/* la finesse de l'image s'adapte à la tablette (Romain, 28 nov. : « il faut être à plus de 24 images par seconde sur des tablettes anciennes ») :
   chaque seconde, on compte les images ; deux secondes de suite sous 27 → l'image est calculée un peu moins fine (×2 → ×1,75 → … → ×1) ;
   déjà à ×1 → des ombres moins fines (512 au lieu de 1024, sans recalculer les dessins) ; huit secondes de suite au-dessus de 52 → un cran plus fin.
   Le chiffre en haut à gauche : les images par seconde (et le réglage, s'il a baissé). */
/* (5 décembre au soir, Romain, iPhone 16 Pro : « tout flou, et malgré l'écran flou, moins de 20 images par seconde ; il faut que ça reste
   net ») Le réglage rendait l'image moins fine dès que le compte tombait sous 27, sans regarder si ça servait à quelque chose, et ne
   remontait qu'au-dessus de 52 pendant 8 secondes : jamais sur un téléphone en mode économie d'énergie, qui plafonne à 30. Maintenant :
   - il connaît le RYTHME de l'appareil (le meilleur compte vu : 60, ou 30 en économie d'énergie) et juge par rapport à lui ;
   - il commence par ce qui ne se voit pas (les ombres moins fines), la finesse de l'image ne vient qu'après ;
   - après chaque baisse de finesse, il regarde si le compte a monté ; sinon (ce n'était pas ça qui pesait), il REND la finesse et n'y
     touche plus pendant une minute ;
   - il remonte dès que le compte tient 3 secondes près du rythme (plus longtemps s'il a déjà dû redescendre). */
const QUAL = { max: Math.min(devicePixelRatio || 1, 2), pr: Math.min(devicePixelRatio || 1, 2), bas: 0, haut: 0, ombres: 1024, depuis: 0, rythme: 30, essai: null, repos: 0, attente: 3 };
/* (Romain, 8 déc., 19 h 52 : « même après le go […] il y a eu quand même un ralentissement ») La finesse se réglait PENDANT le combat :
   au GO, l'image la plus fine ; le téléphone peinait ; 2 s plus tard on baissait les ombres (refaites d'un coup), puis la finesse, par
   à-coups. Maintenant : on repart de la finesse que cet appareil a trouvée la dernière fois (gardée) ; la toute première fois, un écran
   tactile (téléphone, tablette) commence déjà raisonnable (finesse 1,5, ombres 512). */
try { const q = JSON.parse(localStorage.getItem('essai3d_qualite') || 'null'); const tactile = matchMedia('(pointer: coarse)').matches;
  if (q && q.pr > 0) { QUAL.pr = Math.min(QUAL.max, q.pr); QUAL.ombres = q.ombres === 512 ? 512 : 1024; }
  else if (tactile) { QUAL.pr = Math.min(QUAL.max, 1.5); QUAL.ombres = 512; } } catch (_) {}
const garderQualite = () => { try { localStorage.setItem('essai3d_qualite', JSON.stringify({ pr: QUAL.pr, ombres: QUAL.ombres })); } catch (_) {} };
function finesse(pr) { QUAL.pr = pr; rendu.setPixelRatio(pr); garderQualite(); }
function ombresPetites() { QUAL.ombres = 512; scene.traverse(o => { if (o.isLight && o.castShadow && o.shadow) { o.shadow.mapSize.set(512, 512); if (o.shadow.map) { o.shadow.map.dispose(); o.shadow.map = null; } } }); garderQualite(); }
function regler() {
  if (window.__pilote || !demarre || document.visibilityState !== 'visible') return;
  if (!QUAL.pose) { QUAL.pose = true; if (Math.abs(rendu.getPixelRatio() - QUAL.pr) > 0.001) rendu.setPixelRatio(QUAL.pr); if (QUAL.ombres === 512) ombresPetites(); }   // (la finesse gardée, posée dès le début : voir QUAL)
  if (++QUAL.depuis < 4) return;   // (les premières secondes : le chargement fausse le compte)
  QUAL.rythme = clamp(Math.max(QUAL.rythme - 0.02, ips), 30, 120);
  const seuilBas = Math.min(27, QUAL.rythme * 0.8), seuilHaut = QUAL.rythme * 0.87;
  if (QUAL.repos > 0) QUAL.repos--;
  if (QUAL.essai) {   // (une baisse de finesse vient d'être faite : a-t-elle servi ?)
    const E = QUAL.essai; E.n++; E.mieux = Math.max(E.mieux, ips);
    if (E.n >= 3) { QUAL.essai = null; if (E.mieux < E.avant * 1.15 + 1) { finesse(E.pr); QUAL.repos = 60; } else QUAL.attente = Math.min(120, QUAL.attente * 3); }   // (utile : on attend plus longtemps avant de remonter, pour ne pas faire le yoyo)
    return;
  }
  if (ips < seuilBas) { QUAL.bas++; QUAL.haut = 0; } else if (ips >= seuilHaut) { QUAL.haut++; QUAL.bas = 0; } else { QUAL.bas = 0; QUAL.haut = 0; }
  if (QUAL.bas >= 2) {
    QUAL.bas = 0;
    if (QUAL.ombres > 512) ombresPetites();
    else if (QUAL.pr > 1.001 && !QUAL.repos) { QUAL.essai = { pr: QUAL.pr, avant: ips, mieux: 0, n: 0 }; finesse(Math.max(1, QUAL.pr - 0.25)); }
  } else if (QUAL.haut >= QUAL.attente && QUAL.pr < QUAL.max - 0.001) { QUAL.haut = 0; finesse(Math.min(QUAL.max, QUAL.pr + 0.25)); }
}
let tSim = 0;
/* ---------- LES RÉPARATEURS (Romain, 5 déc., à la voix) ----------
   « tu les fais arriver en 3D, par les côtés. Il y a des sortes d'escaliers avec alcôve sur les côtés […] quand ils arrivent devant Grosbec, ils font
   un rayon qui le soigne, mais ils le soignent sur la durée. Si on laisse les réparateurs agir, ils vont le soigner de plus en plus. Donc il faut
   vraiment les cibler et les tuer. » 5 points par seconde chacun (« s'il y en a 2, ça fait 20 par seconde, ça fait beaucoup » → 5). « il faut qu'ils
   soient animés proprement » ; le modèle : celui de Tripo (« j'aimais bien le modèle […] du réparateur »), en pièces dures, mouvements calculés
   (outils/reparateur/). Du § 18.14, pas rediscuté : 1 ou 2 à la fois, trois au plus ; on en touche un pour le viser, un sort le casse.
   L'essai n'avait ni vie de l'armure ni dégâts : une barre de vie toute simple (en haut) pour qu'on voie le soin. */
const REP = { modele: null, clips: {}, actifs: [], reserve: [], cible: null, HAUT: 2.4, V: 1.6, PAS: 0.26, TOUR: 0.5, SOIN: 5, MAX: 3, cote: 0,   // (HAUT : 1,6 fois le Barde, sa taille du 5 déc. à 13 h 09 ; PAS et TOUR : ceux de outils/reparateur/mouvements.py — ses pieds ne glissent pas)
  // (leurs chemins : le pied de l'escalier de chaque côté, l'entrée de la place, puis leur poste devant les marches de Grosbec)
  chemins: [[[-7.6, 5.6, 0.9], [-5.2, 6.5, 0], [0.4, 5.2, 0]], [[28.6, 6.9, 0.9], [26.2, 7.6, 0], [20.6, 5.6, 0]]],
  postes: [[8.3, 1.7], [12.9, 1.7], [10.6, 2.9]] };
const texRayon = toile(8, 64, x => { const g = x.createLinearGradient(0, 0, 0, 64); g.addColorStop(0, 'rgba(120,255,140,0)'); g.addColorStop(0.35, 'rgba(120,255,140,.5)'); g.addColorStop(0.5, 'rgba(235,255,235,1)'); g.addColorStop(0.65, 'rgba(120,255,140,.5)'); g.addColorStop(1, 'rgba(120,255,140,0)'); x.fillStyle = g; x.fillRect(0, 0, 8, 64); });
const texVert = texLueur('rgba(120,255,140,.95)');
const texCercle = toile(128, 128, x => { x.strokeStyle = 'rgba(255,225,90,.95)'; x.lineWidth = 9; x.beginPath(); x.arc(64, 64, 52, 0, 6.283); x.stroke(); x.strokeStyle = 'rgba(255,225,90,.35)'; x.lineWidth = 3; x.beginPath(); x.arc(64, 64, 40, 0, 6.283); x.stroke(); });
// (Romain, 5 déc., 16 h 41 : « on doit pouvoir voir qui est sélectionné […] quand on est sur Grosbec, une sorte de petit cercle autour de ses pieds,
//  assez discret ; dès qu'on appuie sur une bestiole, le cercle se met sur la bestiole » : le même cercle doré, plus pâle, sous l'armure)
const cercleArm = NUIT ? new THREE.Mesh(new THREE.PlaneGeometry(1, 1), matDecal(texCercle, 0xffffff)) : null;
if (cercleArm) { cercleArm.renderOrder = -7; cercleArm.scale.set(3.6, 3.6, 1); cercleArm.position.copy(G(ARM.x, ARM.y, ARM.z + 0.03)); cercleArm.material.opacity = 0.9; monde.add(cercleArm); }   // (16 h 48, Romain : « un peu plus visible » : 0,45 → 0,9)
if (NUIT) {
  armure.vieMax = 1000; armure.vie = 700;
  charger('reparateur.json', g => {
    g.scene.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = false; o.frustumCulled = false; if (o.material) { o.material.envMapIntensity = 0.6; o.material.metalness = Math.min(o.material.metalness, 0.35); } } });
    REP.modele = g.scene; for (const c of g.animations) REP.clips[c.name] = c;
    for (let k = 0; k < REP.MAX + 1; k++) REP.reserve.push(fabriquerReparateur());   // (trois en même temps au plus, et un qui finit de tomber)
    chaufferReparateurs();
  }, e => console.error(e));
}
/* (Romain, 5 déc., 18 h 59, à la voix : « j'ai l'impression qu'il y a des ralentissements quand les robots réparateurs arrivent ». Mesuré
   (outils/mesure_acoups.py) : la première image où un réparateur apparaissait durait une demi-seconde — la carte graphique préparait à ce
   moment-là son programme de dessin et ses images — et chaque arrivée fabriquait un robot entier (un dixième de seconde). Maintenant : les
   robots sont fabriqués une fois, au chargement, et rangés cachés dans une réserve ; la carte graphique prépare tout d'avance, un morceau
   par tour d'écran ; un robot cassé retourne dans la réserve au lieu d'être jeté. Rien ne change à l'image ni aux règles.) */
function fabriquerReparateur() {
  const gr = new THREE.Group(), piv = new THREE.Group(), m = cloneSquelette(REP.modele); piv.rotation.x = Math.PI / 2; m.scale.setScalar(REP.HAUT / 0.931); piv.add(m); gr.add(piv); gr.visible = false; monde.add(gr);
  m.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.transparent = true; o.material.opacity = 0; } });
  const mix = new THREE.AnimationMixer(m), act = {}; for (const nc of ['marche', 'rayon', 'mort']) act[nc] = mix.clipAction(REP.clips[nc]);
  act.mort.setLoop(THREE.LoopOnce, 1); act.mort.clampWhenFinished = true;
  const ombre = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), matDecal(ombreChute, 0xffffff)); ombre.renderOrder = -8; ombre.scale.set(2.9, 2.9, 1); ombre.visible = false; monde.add(ombre);
  const cercle = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), matDecal(texCercle, 0xffffff)); cercle.renderOrder = -7; cercle.scale.set(3.2, 3.2, 1); cercle.visible = false; monde.add(cercle);
  const rayon = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: texRayon, transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, toneMapped: false, side: THREE.DoubleSide })); rayon.frustumCulled = false; rayon.visible = false; rayon.renderOrder = 6; scene.add(rayon);
  const lueur = sprite(texVert, 1.5, true); lueur.renderOrder = 7; lueur.material.depthTest = false; lueur.visible = false; scene.add(lueur);
  const tache = sprite(texVert, 2.4, true); tache.renderOrder = 7; tache.material.depthTest = false; tache.visible = false; scene.add(tache);
  return { gr, m, mix, act, ombre, cercle, rayon, lueur, tache, lant: m.getObjectByName('Lanterne'), etat: null };
}
function chaufferReparateurs() {
  const R = REP.reserve.slice(), images = new Set(), suite = [];
  for (const r of R) r.m.traverse(o => { if (o.isMesh) for (const c of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap', 'aoMap']) if (o.material[c]) images.add(o.material[c]); });
  for (const x of [...images, texRayon, texVert, texCercle, ombreChute]) suite.push(() => { try { rendu.initTexture(x); } catch (_) {} });   // (ses images, une par tour d'écran)
  // puis chaque robot est vraiment dessiné une fois, invisible (transparent, loin sur le côté) : son squelette, et tout ce qui resterait
  for (const r of R) {
    const pieces = [r.gr, r.ombre, r.cercle, r.rayon, r.lueur, r.tache], opa = [r.rayon, r.lueur, r.tache].map(o => o.material.opacity);
    suite.push(() => { if (r.etat !== null) return; r.gr.position.copy(G(-60, 6, 0)); for (const o of [r.rayon, r.lueur, r.tache]) { o.material.opacity = 0; o.position.copy(r.gr.position).applyMatrix4(monde.matrixWorld); } for (const o of pieces) o.visible = true; r.chauffe = true; });
    suite.push(() => { if (!r.chauffe) return; r.chauffe = false; [r.rayon, r.lueur, r.tache].forEach((o, i) => { o.material.opacity = opa[i]; }); if (r.etat === null) for (const o of pieces) o.visible = false; });
  }
  suite.push(() => { REP.chaud = true; });
  const pas = () => { const f = suite.shift(); if (f) { f(); requestAnimationFrame(pas); } };
  let p = null; try { p = rendu.compileAsync(R[0].gr, cam, scene); } catch (_) {}   // (son programme de dessin, préparé sans bloquer l'image quand le navigateur sait le faire)
  if (p && p.then) p.then(pas, pas); else pas();
}
function blesserArmure(n) {   // (rend ce qui a encaissé : un nombre (l'armure), 'bulle' ou 'coque')
  if (armure.vie === undefined) return 0;
  if (P2.actif) { if (P2.phase !== 'combat') return 'bulle'; if (T3.coque && T3.coque.fin < 0 && T3.coque.t >= 0) { T3.coque.pv -= n; T3.coque.coup = 1; if (T3.coque.pv <= 0) finCoque(true); return 'coque'; } }   // (pendant son annonce, la coque n'est pas encore là)
  armure.vie = Math.max(0, armure.vie - n); return n;
}
const peutReparateurs = () => !!(NUIT && REP.modele && REP.actifs.filter(r => r.etat !== 'mort').length < REP.MAX);
function lancerReparateurs(combien) {
  if (!peutReparateurs()) return; son('reparateur'); sonVoix('reparez');
  const n = Math.min(combien || (alea() < 0.5 ? 1 : 2), REP.MAX - REP.actifs.filter(r => r.etat !== 'mort').length);
  for (let k = 0; k < n; k++) {
    const cote = REP.cote; REP.cote = 1 - REP.cote; const libres = REP.postes.filter(p => !REP.actifs.some(r => r.etat !== 'mort' && r.poste === p)); if (!libres.length) return;
    const poste = libres.sort((a, b) => (cote ? -1 : 1) * (a[0] - b[0]))[0], ch = REP.chemins[cote].map(p => p.slice()).concat([[poste[0], poste[1], 0]]);
    const r = REP.reserve.pop() || fabriquerReparateur();   // (un robot de la réserve, tout prêt ; on n'en fabrique un que si elle est vide)
    for (const o of [r.gr, r.ombre, r.cercle, r.rayon, r.lueur, r.tache]) o.visible = false;   // (il se montre à son premier pas : avancerReparateurs)
    r.m.traverse(o => { if (o.isMesh) o.material.opacity = 0; }); r.ombre.material.opacity = 0; r.cercle.rotation.z = 0;
    r.mix.stopAllAction(); r.act.marche.timeScale = REP.V / (REP.PAS * (REP.HAUT / 0.931) / REP.TOUR); r.act.marche.play();   // (remis à neuf : la pose de départ, puis la marche depuis son début)
    Object.assign(r, { ch, i: 1, x: ch[0][0], y: ch[0][1], z: ch[0][2], a: Math.atan2(ch[1][1] - ch[0][1], ch[1][0] - ch[0][0]), etat: 'marche', t: -k * 0.9, tr: 0, poste, op: 0, sorti: false });
    r.a0 = r.a; REP.actifs.push(r);
  }
}
function casserReparateur(r) {
  if (r.etat === 'mort') return; r.etat = 'mort'; r.t = 0; son('reparateurCasse'); r.act.mort.reset().play(); r.act.marche.crossFadeTo(r.act.mort, 0.12, false); r.act.rayon.crossFadeTo(r.act.mort, 0.12, false);
  r.rayon.visible = r.lueur.visible = r.tache.visible = r.cercle.visible = false; if (REP.cible === r) REP.cible = null;
  for (let i = 0; i < 14; i++) etincelle(r.x, r.y, r.z + 1.0, 'acide', 3);
}
const _ra = new THREE.Vector3(), _rb = new THREE.Vector3(), _rc = new THREE.Vector3(), _rd = new THREE.Vector3(), _re = new THREE.Vector3(), _rm = new THREE.Matrix4();
function versEcran(x, y, z) { _re.copy(G(x, y, z)).applyMatrix4(monde.matrixWorld).project(cam); return { x: (_re.x + 1) / 2 * innerWidth, y: (1 - _re.y) / 2 * innerHeight }; }
function viserAuDoigt(px, py) {   // (on le touche n'importe où sur son corps, avec de la marge : c'est un petit truc qui bouge)
  let mieux = null, dm = 1e9;
  for (const r of REP.actifs) { if (r.etat === 'mort' || r.t < 0) continue; const e = versEcran(r.x, r.y, r.z + REP.HAUT * 0.5), bas = versEcran(r.x, r.y, r.z), ray = Math.max(34, Math.abs(bas.y - e.y) * 1.25), d = Math.hypot(px - e.x, py - e.y); if (d < ray && d < dm) { dm = d; mieux = r; } }
  if (mieux) { REP.cible = mieux; return true; }
  if (REP.cible) { const e = versEcran(ARM.x, ARM.y, ARM.z + 1.5), bas = versEcran(ARM.x, ARM.y, ARM.z), ray = Math.max(40, Math.abs(bas.y - e.y) * 1.3);   // (toucher Grosbec : le cercle revient sous lui)
    if (Math.hypot(px - e.x, py - e.y) < ray) { REP.cible = null; return true; } }
  return false;
}
function avancerReparateurs(dt) {
  if (!NUIT) return; let soin = 0;
  for (let k = REP.actifs.length - 1; k >= 0; k--) {
    const r = REP.actifs[k]; r.t += dt; if (r.t < 0) continue;   // (le deuxième part un peu après le premier)
    /* (Romain, 10 h 57 : « on devrait faire un petit portail pour éviter de le faire apparaître comme ça par magie […] un petit bruit léger d'ouverture
       de portail […] faire des petits bruits de pattes sur leurs pas » ; midi : un rythme de 4 pattes, 2 fois moins forts) */
    if (!r.sorti) { r.sorti = true; r.pasT = 0.2; const pan = clamp((r.x - 10.6) / 12, -0.8, 0.8); son('repPortail', { pan });
      for (const [s0, vie] of [[3.4, 1.3], [1.8, 0.9]]) { const sp = sprite(texVert, 1, true); sp.material.depthTest = false; sp.renderOrder = 6; sp.position.copy(G(r.x, r.y, r.z + 1.1)); monde.add(sp); eclats.push({ sp, vx: 0, vy: 0, vz: 0, vie, t: 0, s0 }); } }
    if (r.etat === 'marche') { r.pasT -= dt; if (r.pasT <= 0) { r.pasN = (r.pasN || 0) + 1; r.pasT = r.pasN % 2 ? 0.08 : 0.2; son('repPas', { pan: clamp((r.x - 10.6) / 12, -0.8, 0.8) }); } }
    r.mix.update(dt);
    if (r.etat === 'marche') {
      r.op = Math.min(1, r.op + dt / 0.7); let reste = REP.V * dt;
      while (reste > 0 && r.i < r.ch.length) { const c = r.ch[r.i], dx = c[0] - r.x, dy = c[1] - r.y, d = Math.hypot(dx, dy); if (d <= reste) { r.x = c[0]; r.y = c[1]; r.z = c[2]; reste -= d; r.i++; } else { r.x += dx / d * reste; r.y += dy / d * reste; r.z += (c[2] - r.z) * reste / d; reste = 0; } }
      if (r.i < r.ch.length) { const c = r.ch[r.i]; r.a0 = Math.atan2(c[1] - r.y, c[0] - r.x); }
      else { r.etat = 'leve'; r.t = 0; r.a0 = Math.atan2(ARM.y - r.y, ARM.x - r.x); r.act.rayon.reset().play(); r.act.marche.crossFadeTo(r.act.rayon, 0.45, false); }
    } else if (r.etat === 'leve') { if (r.t > 0.7) { r.etat = 'rayon'; r.tr = 0; son('reparateurRayon'); /* (C, 8 déc. : sous la bulle, il se répare lui-même — 15 % en 1 min ; un robot lancé avant qui arrive sous la bulle ne donne plus rien en plus) */ } }   // (§ 18.14 : sous la bulle, ses 50 points attendent le tiers suivant)
    else if (r.etat === 'rayon') { r.tr += dt; soin += REP.SOIN * dt; }
    else if (r.etat === 'mort') { if (r.t > 2.2) r.op = Math.max(0, r.op - dt / 0.8);
      if (r.t > 3.1) { for (const o of [r.gr, r.ombre, r.cercle, r.rayon, r.lueur, r.tache]) o.visible = false; r.etat = null; REP.reserve.push(r); REP.actifs.splice(k, 1); continue; } }   // (il retourne dans la réserve)
    let da = r.a0 - r.a; da = Math.atan2(Math.sin(da), Math.cos(da)); r.a += da * Math.min(1, dt * 5);
    r.gr.visible = r.ombre.visible = true;
    r.gr.position.copy(G(r.x, r.y, r.z)); r.gr.rotation.z = Math.PI / 2 - r.a; r.m.traverse(o => { if (o.isMesh) o.material.opacity = r.op; });
    r.ombre.position.copy(G(r.x, r.y, r.z + 0.012)); r.ombre.material.opacity = 0.7 * r.op;
    r.cercle.visible = REP.cible === r; if (r.cercle.visible) { r.cercle.position.copy(G(r.x, r.y, r.z + 0.02)); r.cercle.rotation.z += dt * 1.2; r.cercle.material.opacity = 0.9 * r.op; }
    // le rayon : de sa lanterne au cœur de l'armure, un ruban tourné vers la caméra, qui bat
    const luit = r.etat === 'rayon'; r.rayon.visible = r.tache.visible = luit; r.lueur.visible = r.etat !== 'mort' && r.op > 0.5;   // (sa lanterne verte luit tout le temps : on le voit venir)
    if (r.lant && r.etat !== 'mort') {
      r.lant.updateWorldMatrix(true, false); _ra.set(0, -0.2, 0).applyMatrix4(r.lant.matrixWorld);   // (le cristal, sous l'anneau)
      const os = armure.m && (armure.m.getObjectByName('Spine02') || armure.m.getObjectByName('Spine01') || armure.m.getObjectByName('Hips')); if (os) os.getWorldPosition(_rb); else _rb.copy(G(ARM.x, ARM.y, ARM.z + 2)).applyMatrix4(monde.matrixWorld);
      if (luit) { const bat = 0.75 + 0.25 * Math.sin(r.tr * 9), ouvre = Math.min(1, r.tr / 0.35);
        _rc.subVectors(_rb, _ra); const L = _rc.length(); _rc.normalize(); _rd.subVectors(cam.position, _ra).cross(_rc).normalize(); _re.crossVectors(_rc, _rd);
        _rm.makeBasis(_rc, _rd, _re); r.rayon.quaternion.setFromRotationMatrix(_rm); r.rayon.position.copy(_ra).addScaledVector(_rc, L / 2); r.rayon.scale.set(L, 0.5 * (0.8 + 0.3 * bat) * ouvre, 1); r.rayon.material.opacity = 0.85 * bat * ouvre;
        r.lueur.material.opacity = 0.9 * bat; r.tache.position.copy(_rb); r.tache.material.opacity = 0.75 * bat * ouvre; }
      else r.lueur.material.opacity = 0.5;
      r.lueur.position.copy(_ra);
    }
  }
  if (armure.vie !== undefined) {
    if (P2.actif && P2.phase !== 'combat') soin = 0; else soin += armure.soinPlus || 0;   // (soinPlus : le rayon d'une lanterne, au troisième tiers)
    armure.soinPlus = 0; const v0 = armure.vie; armure.vie = Math.min(armure.vieMax, armure.vie + soin); const b = $('vieArmure'), sousBulle = P2.actif && P2.phase !== 'combat', repare = P2.actif && P2.phase === 'bulle';
    // (Romain, 6 déc., 14 h 05 : « il faut bien qu'on voie que Grosbec se fait soigner […] des signes qui montrent qu'il se fait soigner ») : chaque seconde, un « + » vert monte de lui (réparateurs et lasers)
    const gagne = armure.vie - v0; armure.soigne = gagne > 0;
    if (gagne > 0) { armure.soinVu = (armure.soinVu || 0) + gagne; armure.soinT = (armure.soinT === undefined ? 0.6 : armure.soinT) + dt; if (armure.soinT >= 1) { armure.soinCote = -(armure.soinCote || 1); son('soinArmure'); mot('+' + Math.max(1, Math.round(armure.soinVu)), '#7dff9a', ARM.x + armure.soinCote * (2.3 + Math.random() * 0.5), ARM.y + 0.3, ARM.z + 1.5 + Math.random() * 0.6, 1.7);   /* (à côté de lui, à gauche puis à droite : au-dessus de sa tête, le chiffre sortait de l'écran) */ armure.soinVu = 0; armure.soinT = 0; } } else { armure.soinT = 0.6; armure.soinVu = 0; }
    if (b) { b.firstElementChild.style.width = (sousBulle && !repare ? 0 : 100 * armure.vie / armure.vieMax).toFixed(1) + '%'; b.classList.toggle('soin', soin > 0 || repare); b.lastElementChild.textContent = repare ? '🛡 ' + Math.round(armure.vie) : sousBulle ? '🛡' : String(Math.round(armure.vie));   // (sous la bulle : on voit sa vie remonter pendant qu'il répare)
      // (Romain, 6 déc., 16 h 14 : « la barre du boss, mets-la plutôt sous le boss en petit. Pas trop petit, mais petit quand même ») : sous ses pieds, elle le suit à l'écran ; les trois points des tiers juste dessous
      const e = versEcran(ARM.x, ARM.y, ARM.z), X = e.x.toFixed(1); b.style.transform = 'translate(' + X + 'px,' + (e.y + 13).toFixed(1) + 'px) translateX(-50%)'; const ti = $('tiers'); if (ti) ti.style.transform = 'translate(' + X + 'px,' + (e.y + 32).toFixed(1) + 'px) translateX(-50%)'; } }
  const bt = $('bRepare'); if (bt) bt.classList.toggle('fait', !peutReparateurs());
  if (cercleArm) { if (REP.cible && REP.cible.etat === 'mort') REP.cible = null; cercleArm.visible = !REP.cible; cercleArm.rotation.z += dt * 0.6; }
}
/* ---------- ON VOIT QU'UN SORT SE LANCE ----------
   Romain, 6 décembre, 14 h, à la voix, après avoir joué la phase 2 : « un truc très important, c'est que quand on lance un sort, il faut
   qu'on voie que le sort est lancé. Parce que là, quand on appuie, on n'a aucun indicateur que le sort est en train de se lancer. »
   (Il n'y avait que le Barde qui gratte et une petite lueur : invisible sur un téléphone.) Proposé, et accepté (« ok, ça me va ») :
   1. une barre de lancement, comme dans World of Warcraft, au-dessus de la barre de vie : elle se remplit dans la couleur du sort, sans
      chiffres ; pleine, le sort part ; coupé, elle devient rouge un instant et disparaît ;
      (15 h 35, après l'avoir vue : « un petit peu plus petite et en dessous du personnage, mais vraiment en dessous des pieds, sinon c'est pas
      bon » — elle est maintenant petite, sans icône, et suit les pieds du héros à l'écran ; les barres de vie sont parties en haut de l'écran)
   2. le bouton touché s'allume et se remplit ; les autres boutons de sort s'assombrissent ;
   3. sous le héros, un cercle de lumière qui se remplit en même temps ; et la lueur du luth nettement plus forte. */
const LANCE = { q: null, k: 0, issue: null, fin: 0, coupe: false, cercle: false, bas: 28, voile: 0.7, coul: { glace: '#5cc8ff', feu: '#ff8a2a', soin: '#5fe08a', acide: '#b8e62a' }, icone: { glace: '❄️', feu: '🔥', soin: '💚', acide: '🧪' }, bouton: { glace: 'bGlace', feu: 'bFeu', soin: 'bSoin', acide: 'bAcide' } };
const cercleSort = PIST || COMBAT ? null : new THREE.Mesh(new THREE.PlaneGeometry(2.5, 2.5), new THREE.ShaderMaterial({ transparent: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false, toneMapped: false,
  uniforms: { k: { value: 0 }, coul: { value: new THREE.Color(0x5cc8ff) }, force: { value: 0 }, eclat: { value: 0 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `uniform float k; uniform vec3 coul; uniform float force; uniform float eclat; varying vec2 vUv;
    void main(){ if (force < 0.003) discard; vec2 p = vUv * 2.0 - 1.0; float r = length(p), a = atan(p.x, p.y) / 6.2831853 + 0.5;
      float anneau = smoothstep(0.76, 0.83, r) * (1.0 - smoothstep(0.93, 1.0, r)), rempli = step(a, k);
      float disque = (1.0 - smoothstep(0.0, 0.8, r)) * (0.06 + 0.3 * k), tete = anneau * exp(-pow((a - k) * 30.0, 2.0)) * 1.3 * step(0.01, k) * step(k, 0.995);
      vec3 c = coul * (anneau * 0.2 + anneau * rempli * 1.2 + disque + tete) + vec3(1.0) * (anneau * rempli * 0.3 + eclat * (anneau * 1.5 + disque * 2.5));
      gl_FragColor = vec4(c * force, 1.0); }` }));
if (cercleSort) { cercleSort.renderOrder = -6; cercleSort.frustumCulled = false; monde.add(cercleSort); }   // (toujours là, éteint : son dessin est prêt dès la première image)
const haloSort = cercleSort ? sprite(texLueur('rgba(255,255,255,.95)'), 1, true) : null;
if (haloSort) { haloSort.material.depthTest = false; haloSort.material.opacity = 0; haloSort.renderOrder = 3; monde.add(haloSort); }
function majLance(dt, t) {
  if (!cercleSort) return;
  const U = cercleSort.material.uniforms, barre = $('lance');
  {
    if (h.sort && (LANCE.q !== h.sort || LANCE.fin > 0 || h.sortT <= dt * 1.5)) {   // un sort commence
      LANCE.q = h.sort; LANCE.fin = 0; LANCE.coupe = false; LANCE.issue = null;
      const c = LANCE.coul[h.sort] || '#ffffff'; U.coul.value.set(c); haloSort.material.color.set(c);
      if (barre) { barre.style.setProperty('--c', c); barre.className = ''; barre.firstElementChild.textContent = LANCE.icone[h.sort] || ''; barre.style.display = 'block'; barre.style.opacity = String(LANCE.voile); }
      for (const q in LANCE.bouton) { const b = $(LANCE.bouton[q]); if (b) { b.classList.toggle('lance', q === h.sort); b.classList.toggle('attend', q !== h.sort); if (q === h.sort) b.style.setProperty('--c', c); } }
    }
  }
  if (h.sort) {
    LANCE.k = clamp(h.sortT / h.sortD, 0, 1); U.k.value = LANCE.k; U.eclat.value = 0; U.force.value = Math.min(1, U.force.value + dt * 8);
    if (barre) barre.lastElementChild.style.width = (LANCE.k * 100).toFixed(1) + '%';
    const b = $(LANCE.bouton[h.sort]); if (b) b.style.setProperty('--k', LANCE.k.toFixed(3));
    haloSort.material.opacity = 0.35 + 0.55 * LANCE.k; haloSort.scale.setScalar((0.5 + 1.1 * LANCE.k) * (1 + 0.08 * Math.sin(t * 14)));
  } else if (LANCE.q) {   // il vient de finir : parti (un éclat) ou coupé (rouge), puis tout s'efface
    if (LANCE.fin === 0) { LANCE.coupe = LANCE.issue !== 'parti';
      if (barre) { barre.classList.add(LANCE.coupe ? 'coupe' : 'parti'); if (!LANCE.coupe) barre.lastElementChild.style.width = '100%'; }
      for (const q in LANCE.bouton) { const b = $(LANCE.bouton[q]); if (b) b.classList.remove('lance', 'attend'); }
      if (LANCE.coupe) U.coul.value.set('#ff4a3a'); else U.k.value = 1; }
    LANCE.fin += dt; const D = LANCE.coupe ? 0.4 : 0.3, u = Math.min(1, LANCE.fin / D);
    U.eclat.value = LANCE.coupe ? 0 : (1 - u); U.force.value = 1 - u; haloSort.material.opacity = (LANCE.coupe ? 0.3 : 0.9) * (1 - u);
    if (barre) barre.style.opacity = String(LANCE.voile * (1 - u * u));
    if (u >= 1) { LANCE.q = null; LANCE.fin = 0; U.force.value = 0; haloSort.material.opacity = 0; if (barre) barre.style.display = 'none'; }
  }
  // (Romain, 6 déc., 15 h 35 : la barre « en dessous du personnage, mais vraiment en dessous des pieds ») : elle suit ses pieds à l'écran
  // (16 h 14 : « enlève la zone autour du personnage, et mets la barre de cast sous les pieds, bien en dessous des pieds, pour qu'on puisse voir quand même les effets qui
  //  sont sous ses pieds. Et mets-la un tout petit peu transparente, genre à 70 % ») : plus de cercle (LANCE.cercle), la barre 28 points d'écran sous ses pieds, à 70 %
  if (!LANCE.cercle) U.force.value = 0;
  if (barre && LANCE.q) { const e = versEcran(h.x, h.y, solZ(h.x, h.y)); barre.style.transform = 'translate(' + e.x.toFixed(1) + 'px,' + Math.min(innerHeight - 13, e.y + LANCE.bas).toFixed(1) + 'px) translateX(-50%)'; }
  if (U.force.value > 0 || haloSort.material.opacity > 0) {
    cercleSort.position.copy(G(h.x, h.y, solZ(h.x, h.y) + 0.03));
    let d = null; try { if (LUTH && (h.luth === 'main' || h.luth === 'sort')) d = bouchePosJeu(0.3); } catch (_) {}
    if (d) haloSort.position.copy(G(d.x, d.y, d.z)); else haloSort.position.copy(G(h.x, h.y, solZ(h.x, h.y) + 1.15));
  }
}

/* ======================================================================================================================
   LES RETOURS DE ROMAIN APRÈS SON ESSAI DE LA PHASE 2 ENCHAÎNÉE (6 décembre, 14 h → 14 h 09, à la voix) : les outils communs
   ====================================================================================================================== */
/* ---------- LES ÉTINCELLES : toutes dans UN seul objet ----------
   Romain, 14 h 09 : « j'aimerais bien que tu rajoutes des effets de particules […] Mais que ça soit pas trop lourd pour le téléphone. »
   Avant, chaque étincelle était une image à part (un dessin de plus pour la carte graphique, à chaque étincelle). Ici : 360 points au plus,
   rangés dans un seul objet — UN dessin par image, qu'il y en ait 3 ou 300 —, et toujours les mêmes : rien n'est créé ni jeté en jeu. */
const ETI = { N: 360, i: 0, vivantes: 0, m: null };
const C_OR = [1.0, 0.78, 0.3], C_FEU = [1.0, 0.42, 0.12], C_ROUGE = [1.0, 0.2, 0.1], C_VERT = [0.45, 1.0, 0.6], C_BLANC = [1.0, 0.95, 0.85];
function preparerEtincelles() {
  if (ETI.m || PIST || COMBAT) return;
  const N = ETI.N, geo = new THREE.BufferGeometry(), att = (a, n) => { const b = new THREE.BufferAttribute(a, n); b.setUsage(THREE.DynamicDrawUsage); return b; };
  ETI.pos = new Float32Array(N * 3); ETI.col = new Float32Array(N * 3); ETI.tai = new Float32Array(N);
  ETI.v = new Float32Array(N * 3); ETI.c0 = new Float32Array(N * 3); ETI.vie = new Float32Array(N); ETI.t = new Float32Array(N); ETI.s0 = new Float32Array(N); ETI.g = new Float32Array(N);
  geo.setAttribute('position', att(ETI.pos, 3)); geo.setAttribute('coul', att(ETI.col, 3)); geo.setAttribute('taille', att(ETI.tai, 1));
  ETI.m = new THREE.Points(geo, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, toneMapped: false, uniforms: { ech: { value: 400 } },
    vertexShader: `attribute vec3 coul; attribute float taille; uniform float ech; varying vec3 vC;
      void main(){ vC = coul; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = taille > 0.001 ? projectionMatrix * mv : vec4(2.0, 2.0, 2.0, 1.0); gl_PointSize = clamp(taille * ech / max(0.5, -mv.z), 1.0, 96.0); }`,
    fragmentShader: `varying vec3 vC; void main(){ vec2 q = gl_PointCoord * 2.0 - 1.0; float r = dot(q, q); if (r > 1.0) discard; float a = 1.0 - r; gl_FragColor = vec4(vC * (a * a * 0.8 + exp(-r * 9.0)), 1.0); }` }));
  ETI.m.frustumCulled = false; ETI.m.renderOrder = 8; monde.add(ETI.m);   // (toujours là, vide : son dessin est prêt dès la première image)
}
function etinc(x, y, z, vx, vy, vz, vie, taille, coul, pes) {   // (dans les mesures du jeu ; pes : ce qui la fait retomber)
  if (!ETI.m) return; const i = ETI.i, j = i * 3; ETI.i = (i + 1) % ETI.N;
  if (!(ETI.vie[i] > 0)) ETI.vivantes++;
  ETI.pos[j] = x; ETI.pos[j + 1] = -y; ETI.pos[j + 2] = z; ETI.v[j] = vx; ETI.v[j + 1] = -vy; ETI.v[j + 2] = vz;
  ETI.c0[j] = coul[0]; ETI.c0[j + 1] = coul[1]; ETI.c0[j + 2] = coul[2]; ETI.vie[i] = vie; ETI.t[i] = 0; ETI.s0[i] = taille; ETI.g[i] = pes || 0;
}
function avancerEtincelles(dt) {
  if (!ETI.m) return; ETI.m.material.uniforms.ech.value = rendu.domElement.height * 0.5 * cam.projectionMatrix.elements[5];
  if (!ETI.vivantes) return;
  const N = ETI.N; let n = 0;
  for (let i = 0; i < N; i++) { if (!(ETI.vie[i] > 0)) continue; const j = i * 3; ETI.t[i] += dt; const u = ETI.t[i] / ETI.vie[i];
    if (u >= 1) { ETI.vie[i] = 0; ETI.tai[i] = 0; continue; } n++;
    ETI.v[j + 2] -= ETI.g[i] * dt; ETI.pos[j] += ETI.v[j] * dt; ETI.pos[j + 1] += ETI.v[j + 1] * dt; ETI.pos[j + 2] += ETI.v[j + 2] * dt;
    const f = (1 - u) * Math.min(1, u * 12); ETI.col[j] = ETI.c0[j] * f; ETI.col[j + 1] = ETI.c0[j + 1] * f; ETI.col[j + 2] = ETI.c0[j + 2] * f; ETI.tai[i] = ETI.s0[i] * (1 - 0.45 * u); }
  ETI.vivantes = n; const A = ETI.m.geometry.attributes; A.position.needsUpdate = A.coul.needsUpdate = A.taille.needsUpdate = true;
}
preparerEtincelles();
/* ---------- LES RUBANS DE LUMIÈRE : un trait d'un point à un autre, tourné vers nous, où des vagues de lumière courent du début vers la fin ----------
   (le laser d'une lanterne vers Grosbec, le fil de l'orbe vers sa lanterne, l'énergie qui descend de la main de Grosbec vers le sol) */
function matFlux(pas, vit, creux) {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, toneMapped: false, side: THREE.DoubleSide,
    uniforms: { coul: { value: new THREE.Color(1, 1, 1) }, op: { value: 0 }, temps: { value: 0 }, lon: { value: 1 }, pas: { value: pas || 1.6 }, vit: { value: vit || 9 }, creux: { value: creux === undefined ? 0.45 : creux } },
    vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform vec3 coul; uniform float op; uniform float temps; uniform float lon; uniform float pas; uniform float vit; uniform float creux; varying vec2 vU;
      void main(){ float e = abs(vU.y * 2.0 - 1.0), coeur = exp(-e * e * 14.0), halo = (1.0 - e) * (1.0 - e);
        float vague = pow(0.5 + 0.5 * sin(6.2831853 * (vU.x * lon - temps * vit) / pas), 3.0);
        float bouts = smoothstep(0.0, 0.03, vU.x) * smoothstep(1.0, 0.97, vU.x);
        vec3 c = coul * halo * (1.0 - creux + creux * vague) * 0.9 + vec3(1.0, 0.97, 0.9) * coeur * (1.0 - creux + creux * vague) * 0.85;
        gl_FragColor = vec4(c * op * bouts, 1.0); }` });
}
function rubanFlux(pas, vit, creux) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), matFlux(pas, vit, creux)); m.frustumCulled = false; m.visible = false; m.renderOrder = 6; scene.add(m); return m; }
function poserRuban(m, A, B, large, op, t) {   // (A, B : deux points du monde ; les vagues vont de A vers B)
  _rc.subVectors(B, A); const L = _rc.length(); if (L < 1e-4 || op <= 0.003) { m.visible = false; return; }
  _rc.multiplyScalar(1 / L); _rd.subVectors(cam.position, A).cross(_rc).normalize(); _re.crossVectors(_rc, _rd); _rm.makeBasis(_rc, _rd, _re);
  m.visible = true; m.quaternion.setFromRotationMatrix(_rm); m.position.copy(A).addScaledVector(_rc, L / 2); m.scale.set(L, Math.max(0.02, large), 1);
  const U = m.material.uniforms; U.op.value = op; U.temps.value = t; U.lon.value = L;
}

/* ---------- GROSBEC SE TRANSFORME À CHAQUE TIERS (go de Romain, 6 déc., 16 h 14 ; Bible § 18.14, points 5 et 7) ----------
   Premier tiers : l'armure entière. Deuxième : LE VENTRE OUVERT (les tuyaux du drainage brillent dedans). Troisième : « un bras d'armure brisé, et à partir
   du coude, une main d'énergie rouge et dorée, à cinq doigts » ; l'armure éteinte et fissurée, une aura rouge. La matière : voir armure.F, au chargement de l'armure.
   Ici : ce qui change avec le tiers, et la main d'énergie (six rubans de lumière et une lueur : l'avant-bras, cinq doigts en éventail, la paume). */
const FORME = { voulu: 0, vu: 0, t3: 0, pret: false };
const LUMS_TIERS = { 2: [0.4, 0.4, 0.35], 3: [0.18, 0, 0.12] };   // (lanterne gauche, lanterne droite — partie avec l'épaule au troisième —, disque de la poitrine : brisé, Grosbec aux commandes se voit au-dessus)
const HAUT_ARMURE = 3.6;   // (sa hauteur dans le monde : voir HAUT, au chargement de l'armure)
const _fa = new THREE.Vector3(), _fb = new THREE.Vector3(), _fd = new THREE.Vector3(), _fp = new THREE.Vector3(), _fe = new THREE.Vector3(), _fc = new THREE.Vector3();
function preparerForme() {
  if (FORME.pret || !armure.m || !armure.F) return; FORME.pret = true;
  let peau = null; armure.m.traverse(o => { if (o.isSkinnedMesh && !peau) peau = o; });
  const os = peau ? peau.skeleton.bones : [], num = n => os.findIndex(b => b.name === n);
  FORME.cache = [num('RightForeArm'), num('RightHand'), num('LeftTassette')]; FORME.coude = armure.m.getObjectByName('RightForeArm'); FORME.poignet = armure.m.getObjectByName('RightHand');
  FORME.bras = rubanFlux(0.9, 6, 0.4); FORME.bras.material.uniforms.coul.value.setHex(0xff5a1e); FORME.bras.renderOrder = 6;
  FORME.doigts = [0, 1, 2, 3, 4].map(() => { const r = rubanFlux(0.55, 5, 0.35); r.material.uniforms.coul.value.setHex(0xffa838); r.renderOrder = 7; return r; });
  FORME.paume = sprite(T_LUEUR.feu, 1, true); FORME.paume.material.depthTest = false; FORME.paume.material.opacity = 0; FORME.paume.renderOrder = 7; scene.add(FORME.paume);
  FORME.aura = sprite(texLueur('rgba(255,56,24,.9)'), 1, true); FORME.aura.material.opacity = 0; FORME.aura.renderOrder = 1; monde.add(FORME.aura);   // (derrière lui : elle dépasse tout autour)
  /* (7 déc., Romain, 11 h 02 : « au troisième tiers […] l'armure soit carrément détruite : il y a des pièces d'armure qui manquent ; son pied gauche,
     son bras, il n'y a plus les armures, on voit juste l'armature à l'intérieur, juste un fil fin de métal […] un bras, ça soit plus qu'un flux
     énergétique, une jambe, ça soit plus qu'un fil qui tient juste très peu ». Avec son troisième modèle (outils/armure/plan4.json : sans casque —
     Grosbec aux commandes —, sans bras droit, sans jambe gauche) : le haut du bras d'énergie (de l'épaule au coude) ; la jambe gauche en fil de métal,
     accroché à ses os (deux tiges fines par segment, des rotules qui rougeoient, quelques câbles qui pendent). */
  FORME.epaule = armure.m.getObjectByName('RightArm');
  FORME.hautBras = rubanFlux(0.9, 6, 0.4); FORME.hautBras.material.uniforms.coul.value.setHex(0xff5a1e); FORME.hautBras.renderOrder = 6;
  const osJ = ['LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase'].map(n => armure.m.getObjectByName(n));
  if (osJ.every(Boolean)) {
    armure.m.updateMatrixWorld(true);
    const mFer = new THREE.MeshStandardMaterial({ color: 0x8a7350, metalness: 0.85, roughness: 0.38, emissive: 0x2a0e04 }), mRot = new THREE.MeshStandardMaterial({ color: 0x3a2a20, metalness: 0.6, roughness: 0.4, emissive: 0xff3a10, emissiveIntensity: 0.9 });
    const mCable = new THREE.MeshStandardMaterial({ color: 0x141018, roughness: 0.7 }), rw = HAUT_ARMURE * 0.016, P = osJ.map(o => o.getWorldPosition(new THREE.Vector3()));
    FORME.fil = new THREE.Group(); FORME.fil.visible = false; const morceaux = [], _u = new THREE.Vector3(0, 1, 0);
    const tige = (A, B, r, m, parent) => { const d = new THREE.Vector3().subVectors(B, A), L = d.length(), o = new THREE.Mesh(new THREE.CylinderGeometry(r, r, L, 6), m);
      o.position.copy(A).addScaledVector(d, 0.5); o.quaternion.setFromUnitVectors(_u, d.normalize()); o.castShadow = true; parent.attach(o); morceaux.push(o); return o; };
    const cote = new THREE.Vector3(), haut = new THREE.Vector3(0, 1, 0);
    for (let i = 0; i < 3; i++) {   // (deux tiges par segment, un peu écartées : une armature, pas un os)
      const A = P[i], B = P[i + 1]; cote.subVectors(B, A).cross(haut).normalize().multiplyScalar(rw * 2.6);
      tige(A.clone().add(cote), B.clone().add(cote), rw, mFer, osJ[i]); tige(A.clone().sub(cote), B.clone().sub(cote), rw * 0.8, mFer, osJ[i]);
      if (i < 2) { const r = new THREE.Mesh(new THREE.SphereGeometry(rw * 1.9, 8, 6), mRot); r.position.copy(B); osJ[i + 1].attach(r); morceaux.push(r); }   // (la rotule du genou, de la cheville)
    }
    const C1 = P[0].clone().lerp(P[1], 0.35), C2 = P[1].clone().lerp(P[2], 0.6); tige(C1, C1.clone().add(new THREE.Vector3(rw * 4, -HAUT_ARMURE * 0.09, rw * 3)), rw * 0.7, mCable, osJ[0]); tige(C2, C2.clone().add(new THREE.Vector3(-rw * 3, -HAUT_ARMURE * 0.06, rw * 2)), rw * 0.6, mCable, osJ[1]);   // (des câbles arrachés qui pendent)
    FORME.filMorceaux = morceaux; for (const o of morceaux) o.visible = false;
    chauffer([mFer, mRot, mCable]);   // (leur programme de dessin préparé dès maintenant : pas d'à-coup au troisième tiers)
  }
}
function avancerForme(dt, t) {
  preparerForme(); if (!FORME.pret) return;
  const F = armure.F, voulu = window.__forme !== undefined ? window.__forme : P2.actif ? Math.max(1, P2.tiers) : 1; F.tempsF.value = t;
  if (voulu !== FORME.voulu) {   // un nouveau tiers : ça se voit — un choc, une gerbe d'étincelles là où l'armure cède
    const monte = voulu > FORME.voulu; FORME.voulu = voulu;
    if (monte && voulu === 2 && armure.m.visible) { chocArmure(1); son('tiers2'); sonVoix('assez'); for (let i = 0; i < 40; i++) { const a = Math.random() * 6.283, v = 2 + Math.random() * 5; etinc(ARM.x + (Math.random() - 0.5) * 0.5, ARM.y + 0.6, ARM.z + 2.0 + (Math.random() - 0.5) * 0.5, Math.cos(a) * v, 1.5 + Math.random() * 4, Math.sin(a) * v * 0.7 + 1, 0.5 + Math.random() * 0.6, 0.22, i % 3 ? C_OR : C_FEU, 7); } }
    if (monte && voulu === 3 && armure.m.visible) { chocArmure(1); son('tiers3'); sonVoix('payer'); FORME.coude.getWorldPosition(_fa); monde.worldToLocal(_fa);
      for (let i = 0; i < 46; i++) { const a = Math.random() * 6.283, v = 1.5 + Math.random() * 5; etinc(_fa.x + (Math.random() - 0.5) * 0.5, -_fa.y + 0.3, _fa.z - Math.random() * 0.8, Math.cos(a) * v, 1 + Math.random() * 3, Math.sin(a) * v * 0.6 + 1.5, 0.6 + Math.random() * 0.7, 0.24, i % 3 ? C_ROUGE : C_OR, 9); } }
  }
  // (6 déc., 18 h 36 : les vrais modèles abîmés, s'ils sont arrivés — sinon, les effets peints sur le modèle entier, comme avant) : on montre celui du tiers,
  // au moment du choc ; les fissures sont alors dans le modèle : plus de fissures peintes, et il reste un peu moins éteint. Le ventre peint (les tuyaux
  // qui brillent) reste : sur le téléphone, Grosbec est petit, et sans lui le deuxième modèle ne se distingue presque pas du premier.
  const PX = armure.peaux, reel = !!(PX && voulu > 1 && PX[voulu]);
  if (PX) for (const n in PX) if (PX[n]) PX[n].visible = +n === (reel ? voulu : 1);
  FORME.reel = reel;
  const versV = voulu >= 2 ? 1 : 0, vers3 = voulu >= 3 ? 1 : 0;
  F.ventre.value += (versV - F.ventre.value) * Math.min(1, dt * 2.6); FORME.t3 += (vers3 - FORME.t3) * Math.min(1, dt * 2.2);
  F.fissures.value = reel ? 0 : FORME.t3; F.eteint.value = FORME.t3 * (reel ? 0.35 : 1); F.rouge.value = FORME.t3;
  if (vers3) F.cache.value.set(FORME.cache[0], FORME.cache[1], FORME.cache[2], -1); else F.cache.value.set(-1, -1, -1, -1);
  // la main d'énergie, du coude au bout des doigts ; l'aura rouge derrière lui
  const k = armure.m.visible ? FORME.t3 : 0;
  const detruit = reel && voulu >= 3;   // (son troisième modèle : sans bras droit ni jambe gauche)
  // (7 déc. : une armure défoncée crache des étincelles par ses fissures, de plus en plus souvent : sur le téléphone, ça se voit de loin)
  if (reel && armure.m.visible && (FORME.etiT = (FORME.etiT || 0) - dt) <= 0) {
    FORME.etiT = (detruit ? 0.4 : 0.75) * (0.6 + Math.random() * 0.8);
    const L = FORME.osEti || (FORME.osEti = ['Spine02', 'Spine', 'LeftShoulder', 'RightShoulder', 'Hips', 'LeftLeg', 'RightLeg', 'LeftForeArm'].map(n => armure.m.getObjectByName(n)).filter(Boolean));
    if (L.length) { L[(Math.random() * L.length) | 0].getWorldPosition(_fe); const x = _fe.x, y = -_fe.y, z = _fe.z / ZS;
      for (let i = 0; i < 9; i++) { const a = Math.random() * 6.283, v = 1 + Math.random() * 2.6; etinc(x, y, z, Math.cos(a) * v, Math.sin(a) * v * 0.6, 0.5 + Math.random() * 2.2, 0.35 + Math.random() * 0.4, 0.13, i % 3 ? C_FEU : C_OR, 7); } }
  }
  if (FORME.filMorceaux && FORME.filMorceaux[0].visible !== detruit) for (const o of FORME.filMorceaux) o.visible = detruit;
  if (detruit && k > 0.02 && FORME.epaule && FORME.coude) { FORME.epaule.getWorldPosition(_fa); FORME.coude.getWorldPosition(_fb); poserRuban(FORME.hautBras, _fa, _fb, 0.5 * (0.9 + 0.1 * Math.sin(t * 9 + 1)), 0.95 * k, t); }
  else if (FORME.hautBras && FORME.hautBras.visible) FORME.hautBras.visible = false;
  if (k > 0.02 && FORME.coude && FORME.poignet) {
    FORME.coude.getWorldPosition(_fa); FORME.poignet.getWorldPosition(_fb); _fd.subVectors(_fb, _fa); const L = _fd.length() || 1; _fd.multiplyScalar(1 / L);
    const bat = 0.9 + 0.1 * Math.sin(t * 9), gros = 1 + 0.5 * Math.max(0, T3.niveau - 0.12);   // (quand il prépare un sort — T3.niveau —, la main enfle)
    _fp.copy(_fb).addScaledVector(_fd, 0.25 * L); poserRuban(FORME.bras, _fa, _fp, 0.42 * bat, 0.95 * k, t);
    cam.getWorldDirection(_fe);
    const ANG = [-1.05, -0.42, -0.05, 0.3, 0.68], LON = [1.0, 1.55, 1.7, 1.55, 1.25];
    for (let i = 0; i < 5; i++) { _fc.copy(_fd).applyAxisAngle(_fe, ANG[i] * (1 + 0.1 * Math.sin(t * 2.3 + i))); _fb.copy(_fp).addScaledVector(_fc, LON[i] * L * 1.15 * gros * (1 + 0.05 * Math.sin(t * 6 + i * 1.7))); poserRuban(FORME.doigts[i], _fp, _fb, 0.17 * gros, 0.95 * k, t); }
    FORME.paume.position.copy(_fp); const s = 0.8 * gros * bat; FORME.paume.scale.set(s, s, 1); FORME.paume.material.opacity = 0.9 * k;
  } else if (FORME.bras.visible || FORME.paume.material.opacity > 0) { FORME.bras.visible = false; for (const d of FORME.doigts) d.visible = false; FORME.paume.material.opacity = 0; }
  FORME.aura.position.copy(G(ARM.x, ARM.y - 0.5, ARM.z + 1.9)); const sa = 8.5 + 0.6 * Math.sin(t * 2.1); FORME.aura.scale.set(sa * 0.85, sa, 1); FORME.aura.material.opacity = k * (0.5 + 0.12 * Math.sin(t * 3.3));
}

/* ======================================================================================================================
   LA PHASE 2 EN ENTIER : LES TROIS TIERS ENCHAÎNÉS
   Romain, 6 décembre, 9 h 38, à la voix : « Normalement tu as tout ce qu'il faut pour faire toute la phase 2. Avec tous les
   enchaînements, avec tous les bons points de vie. […] Il y a peut-être juste les lanternes avec leurs rayons qui restent à faire.
   […] tu peux enchaîner tout. Et on va voir si ça fonctionne. »

   Les règles : Bible § 18.14. Leur première écriture, en formes simples : la maquette v2 (jeu/maquettes/phase2-devant/src/regles.js,
   § 18.15). Ce bloc en reprend la logique et la branche sur les sorts en 3D de l'essai, que Romain a validés un par un.
   - Le tirage : une attaque toutes les 4 s, au hasard, jamais trois fois de suite la même ; seulement parmi celles que le moteur permet
     à ce moment-là (pas de coup de poing tant que des cristaux sont plantés, la vague seulement s'il y en a, etc.). Si rien n'est
     permis, on réessaie un quart de seconde plus tard : dès qu'un sort finit, le suivant part (« il faut enchaîner »).
   - Premier tiers : cristaux, vague, coup de poing (trois zones), réparateurs. Deuxième : cristaux, vague, les deux mains, les orbes.
     Troisième : les crevasses de Romain s'ouvrent ; puis les doigts d'énergie, le rayon d'une lanterne, la coque, la danse des anneaux.
   - 1 000 points par tiers. À zéro : la bulle et le symbole ; les attaques continuent en accélérant (de 4 s à 2 s) ; un faux Pisteur
     crie son code ; on le tape (au ralenti) ; la bulle tombe, le tiers suivant commence. Après le troisième : l'armure est détruite.
   - La mort : 10 s à terre, l'armure garde sa vie, pas de nouveau réparateur, 4 s intouchable en se relevant.
   Ce qui est de Claude ici (pas de Romain) est noté (C) ; tout est listé dans le lisez-moi.
   ====================================================================================================================== */
const SYMS = window.PARTITION.SYMS;   // (les mêmes sur les quatre tablettes : src/partition.js)
const PART = window.PARTITION;
const P2R = {
  rythme: 4, bulle: { de: 4, a: 2 }, mort: { attente: 10, intouchable: 4 }, transfo: 2.2, explose: 3.4, ralenti: 0.3, reserveMax: 300,
  repare: { part: 0.15, dure: 60, pas: 2 },                                   // (R, 8 déc. matin, à la voix) sous la bulle, il répare : 15 % de sa vie en 1 min, un « +5 » toutes les 2 s ; au bout d'1 min sans code, il revient
  releve: [10.6, 14.2],                                                       // (C) où l'on se relève : au milieu de la place, vers l'arrière
  doigts: { n: 5, ecart: 30, serre: 22, annonce: 2, demi: 0.55, reste: 0.5 },   // (R) cinq lignes, 2 s, 60 points ; (C) 30° entre deux, 1,1 pas de large
  rayon: { tous: 15, grace: 3, dure: 8, brule: 15, soigne: [5, 20], demi: 0.8 },   // (R) 3 s de répit, 15 par seconde dedans ; soigne de plus en plus (27 nov.) ; (C) 8 s ; (R, 6 déc. 14 h 05 : « ils soignent trop ») de 5 à 20 par seconde, deux fois moins : 100 points au lieu de 200
  coque: { tous: [15, 20], pv: 50, dure: 10, annonce: 0.8 },                    // (R) 50 points en 8 s, sinon 60 ; (C) toutes les 15 à 20 s ; (R, 6 déc. 14 h 02) il l'annonce : il tape du pied, elle sort à ce moment-là ; (R, 18 h 36 : « 2 secondes de plus sur le bouclier ») 10 s
  rep: { ecart: 25, premier: 12, seul: 2 / 3 },                                // (R, 6 déc. 14 h 01 : « beaucoup de robots réparateurs » au premier tiers) (C) 25 s au moins entre deux arrivées, la première après 12 s ; un seul robot deux fois sur trois
  danse: { tous: 60, dure: 20, n: 5, r0: 9.65, w: 4.1, alerte: 0.6, degat: 30, premiere: 40, motif: [0, 1, 2, 3, 4, 3, 2, 1, 0] }   // (R) 1 par minute, 20 s, 30 par anneau ; (C) 5 anneaux
};
const P2 = { actif: false, pause: false, fini: false, tiers: 0, phase: null, t: 0, reg: { vie: 1000, pisteur: 15, accel: 4, ralenti: 5 },
  prochaine: 0, derniers: [], cotes: [], reserve: 0, tRep: 0, bulleT: 0, symbole: null, cri: null, pisteurT: 0, code: { ouvert: false, saisie: [], ralenti: 0 },
  transfoT: 0, debutTiers: 0, stats: { tiers: [], morts: 0 }, ting: 0, journal: [],
  go: 0, hor: 0, part: null, iv: 0, ivC: false, id: 0, ia: 0, aQuatre: true };   // (ia, v2 : la prochaine attaque écrite dans la partition)   // (8 déc. : l'heure commune depuis le GO, la partition du tiers, à quatre ou essai seul)
try { const a = localStorage.getItem('brumeval_p2_aquatre'); if (a !== null) P2.aQuatre = a === '1'; } catch (_) {}
/* L'HEURE COMMUNE (Romain, 8 déc., 9 h 55 : « je veux vraiment que les 4 phases 2 soient reliées » ; « exactement le même timer pour les flammes ») :
   les secondes vraies depuis le GO (le bouton du départ, puis le GO de chaque tiers, au « 3, 2, 1… GO ! » du Pisteur) — pas le temps du jeu,
   qui ralentit quand on tape un code. Les cristaux et la vague (tiers 1 et 2), la danse (tiers 3) tombent à l'heure de la partition
   (src/partition.js), la même chez les trois de devant et dans le temple du Pisteur (sa nappe de feu). */
const p2Go0 = () => { P2.go = performance.now(); P2.hor = 0; };
const T3 = { doigts: null, rayon: null, coque: null, danse: null, tR: 0, tC: 0, tD: 0, niveau: 0, mainM: { os: 'RightHand', coul: 0xffa040, type: 2 } };
const _vCouche = new THREE.Vector3(), _apex = { x: ARM.x, y: 0.25 }, _cCoque1 = new THREE.Color(0xff2a10), _cCoque2 = new THREE.Color(0xff7a2c);
const p2Note = (quoi, o) => { P2.journal.push(Object.assign({ t: +P2.t.toFixed(2), quoi }, o || {})); if (P2.journal.length > 400) P2.journal.shift(); };

/* ---------- commencer, recommencer ---------- */
const p2Calme = () => vg.t < 0 && vg.tc < 0 && !vg.actifs.length && CP.t < 0 && !ZN.q && ZN.geste < 0 && !OR.liste.length && !REP.actifs.length && !(h.terre > 0);
function p2Recharger(tiers) {   // (repartir d'une page neuve : rien ne traîne d'un essai ou d'un combat d'avant ; le choix passe par window.name)
  try { window.name = JSON.stringify({ brumeval: { tiers, vie: P2.reg.vie, pisteur: P2.reg.pisteur, qui: window.QUI } }); } catch (_) {}
  location.reload();
}
/* (Romain, 9 déc., 18 h 47, dans l'enquête 10 : « quand j'appuie sur Go, c'est pas instantané […] ce que tu peux faire, c'est déjà lancer le
   jeu et ensuite tu viens coller ce message dessus. Et comme ça, si le jeu est lancé […] quand on appuie, il y ait 0 seconde d'attente »)
   enAttente : le combat est lancé pour de bon (ses réglages, sa vie, son premier tiers, ses barres à l'écran, la place dessinée à chaque
   image) mais RETENU — P2.attente : ni son heure ni ses attaques n'avancent, aucun son de début. L'écran « 3, 2, 1… GO ! » de l'enquête 10
   se pose par-dessus ; au toucher de GO, partirCombat() n'a plus qu'à lâcher : l'heure commune part de ce toucher, avec la musique et
   « Approchez… ». Sans enAttente, rien ne change (la page d'essai, les essais pilotés). */
function demarrerCombat(tiers, sansRecharger, enAttente) {
  tiers = tiers || 1; if (!NUIT || PIST || !armure.m) return false;
  if (!sansRecharger && !(p2Calme() && !P2.actif && (tiers === 3 || !crev.ouvert))) { p2Recharger(tiers); return false; }
  p2Go0();   // (le bouton du départ : le GO du premier tiers, en même temps sur les quatre tablettes)
  if (DEP.goT && performance.now() - DEP.goT < 15000) P2.go = DEP.goT; DEP.goT = 0;   // (8 déc. : si les films ont pris un instant après GO, l'heure commune part quand même du toucher)
  if (window.__pilote) P2.aQuatre = !!window.__aQuatre;   // (les essais pilotés (outils/essai_*.py) jouent en essai seul, avec le faux Pisteur, sauf window.__aQuatre)
  Object.assign(P2, { actif: true, pause: false, fini: false, coupe: false, attente: !!enAttente, tiers: tiers - 1, phase: 'combat', t: 0, derniers: [], cotes: [], reserve: 0, bulleT: 0, symbole: null, cri: null,
    code: { ouvert: false, saisie: [], ralenti: 0 }, debutTiers: 0, stats: { tiers: [], morts: 0 }, journal: [] });
  h.vie = h.vieMax; h.terre = 0; h.protege = 0; OR.bonus = 0; OR.tDerniere = -99;
  if (tiers >= 2) OR.voulu = 1;   // (la lanterne de droite est rouge depuis les orbes)
  document.body.classList.add('combat'); if (!enAttente) { son('combat'); sonVoix('approchez'); sonArmureTombe(false); }
  tiersSuivant(); return true;
}
function partirCombat() {   // (le toucher de GO : le combat retenu part, à l'heure de ce toucher)
  if (!P2.actif || !P2.attente) return false;
  P2.attente = false; p2Go0(); avant = performance.now();
  son('combat'); sonVoix('approchez'); sonArmureTombe(false); return true;
}
/* L'ÉCRAN DE DÉPART (Romain, 8 déc., 14 h 58 : « à chaque fois que je lance le combat, ça marche pas bien. Les vidéos se chargent pas […]
   même la voix de Grosbec, normalement, elle est censée commencer par une voix spéciale de début de combat. Là, j'ai jamais tout ça. Est-ce
   que tu peux t'assurer que le début marche bien et que tout se charge bien avant de commencer ? Tu peux faire un chargement »).
   Avant : « Combat » (ou « Rejouer », après une page neuve) lançait le combat tout de suite — les films (vague, coups de poing, cristaux,
   fournaise) n'avaient souvent pas encore d'image, les sons se chargeaient encore (sa voix du début arrivait après), et une page rechargée
   démarrait sans qu'on ait touché l'écran : la tablette n'a alors pas le droit de jouer un son. Maintenant : un écran « Chargement… » avec une
   barre ; il attend l'armure et ses morceaux, les films (chacun lancé et arrêté une fois pour qu'il ait vraiment une image), les sons, les
   dessins préparés ; puis « Prêt ! » et le bouton jaune « GO ! » (au « 3, 2, 1… GO ! » du Pisteur, comme entre deux tiers). Toucher GO ouvre
   le son ; le combat part, avec sa musique et « Approchez… ». Au bout de 40 s, s'il manque encore un film ou un son, on peut partir quand même
   (l'armure, elle, doit être là). */
const DEP = { ouvert: false, tiers: 1, t0: 0, pret: false, part: 0, relance: 0, geste: false, part2: false, goT: 0 };
/* (Romain, 8 déc., 15 h 19 : « il y a eu l'écran de chargement, ça a duré longtemps d'ailleurs. Et après, quand j'ai lancé le combat, les
   vidéos ne se lançaient pas […] il y avait des ralentissements ») Sa tablette refuse de lancer un film tant qu'on ne l'a pas lancé une
   première fois PENDANT un toucher (iPad, Safari, mode économie d'énergie). Les films de l'écran de chargement, lancés « tout seuls », ne
   partaient donc jamais : l'écran attendait 40 s pour rien, et pendant le combat aucun film ne tournait. Imité sur l'ordinateur
   (outils/essai_films_ipad.py : 8 refus, aucun film). Maintenant : chaque toucher avant le combat (« Combat », GO, l'écran lui-même) lance
   et arrête aussitôt chaque film — il est « débloqué » pour toute la partie. */
/* (Romain, 8 déc., 16 h 41 : « ça se lance même plus […] ça tourne, il y a tout qui est bloqué, on peut plus rien faire ») Le premier toucher
   lançait les 16 films EN MÊME TEMPS et ne les arrêtait qu'une fois partis — s'ils mettaient plus de 3 s à partir (tablette chargée), ils
   continuaient de tourner, tous à la fois, derrière l'écran ; et un refus les faisait relancer à chaque toucher. Maintenant : dans le toucher,
   chaque film est lancé et arrêté AUSSITÔT (la tablette le note comme « permis » pour toute la partie, sans rien décoder), une seule fois ;
   puis, pendant le chargement, les films prennent leur première image UN PAR UN (avancerDepart). */
function debloquerFilms(force) {   // (à appeler DANS un toucher)
  if (!NUIT || PIST || COMBAT || window.__pilote) return;   // (les essais pilotés mènent les films eux-mêmes)
  if (!force && navigator.userActivation && !navigator.userActivation.isActive) return;   // (pas dans un toucher — une page neuve : la tablette refuserait ; on attend le vrai toucher)
  let n = 0;
  for (const V of filmsDuCombat()) { const el = V && V.el; if (!el || el.__debloque || !el.src) continue;
    el.__debloque = true; n++;
    if (!el.paused) continue;
    try { const pr = el.play(); if (!(P2.actif && el === videoEl && vg.t >= 0) && !V.parti) el.pause(); if (pr && pr.catch) pr.catch(e => { if (e && e.name === 'NotAllowedError') el.__debloque = false; }); } catch (_) { el.__debloque = false; }   // (refusé : on réessaiera au prochain toucher ; « arrêté par pause() » = permis)
  }
  if (n) DEP.geste = true;
}
function filmsDuCombat() {
  if (!NUIT) return [];
  const L = [videoEl, CP.ecl && CP.ecl.el, ...(CP.zones ? Object.values(CP.zones).map(z => z.el) : [])].filter(Boolean).map(el => ({ el }));
  return L.concat(VID.impact, VID.brise, [VID.four, VID.fourM, VID.fourT]);
}
const filmPret = V => !!(V.el.src && V.el.readyState >= 2);
function amorcerFilm(V) {   // (le lancer et l'arrêter aussitôt sur sa première image : sur tablette, un film n'a pas d'image tant qu'il n'a pas joué)
  if (window.__pilote || !V.el.src || filmPret(V) || !V.el.__debloque) return;   // (pas encore débloqué par un toucher : inutile d'essayer, la tablette refuserait)
  const el = V.el;
  if (V.tex && V.poser) amorcer(V);
  else try { const pr = el.play(); if (pr && pr.then) pr.then(() => { if (!P2.actif || P2.attente) { el.pause(); el.currentTime = 0; } }).catch(() => {}); } catch (_) {}
  setTimeout(() => { if ((!P2.actif || P2.attente) && !V.parti && !el.paused) { el.pause(); try { el.currentTime = 0; } catch (_) {} } }, 1500);   // (8 déc. : jamais un film qui reste à tourner derrière l'écran ; 9 déc. : ni derrière le « 3, 2, 1… GO ! », combat retenu)
}
function ouvrirDepart(tiers, force) {
  tiers = tiers || 1; if (!NUIT || PIST || P2.actif) return false;
  if (!force && !(p2Calme() && (tiers === 3 || !crev.ouvert))) { p2Recharger(tiers); return false; }   // (quelque chose traîne d'un essai : une page neuve d'abord ; force : on vient d'en recharger une — jamais deux de suite)
  Object.assign(DEP, { ouvert: true, tiers, t0: performance.now(), pret: false, part: 0, relance: 0, part2: false, amorce: null }); if (!force) debloquerFilms(); avancerDepart(); return true;   // (« Combat » est un toucher : les films sont débloqués tout de suite)
}
function avancerDepart() {
  if (!DEP.ouvert) return;
  const base = [!!armure.m, !!CP.zones, !!armure.coup, !!vg.pret, !!REP.modele, !!P2.pretObj];
  const films = filmsDuCombat(), nf = films.filter(filmPret).length;
  const sons = SONS.aCharger > 0 ? Math.min(1, (SONS.charges + SONS.rates) / SONS.aCharger) : 0;
  const chaud = !!(REP.chaud && T2.chaud === 2);
  const maint = performance.now(), depuis = (maint - DEP.t0) / 1000;
  // (8 déc., 16 h 41) les films qui n'ont pas encore d'image prennent la leur UN PAR UN (avant : tous à la fois, toutes les 2 s)
  if (DEP.amorce && (filmPret(DEP.amorce) || maint - DEP.amorceT > 1200)) DEP.amorce = null;
  if (!DEP.amorce && maint > DEP.relance) { const V = films.find(f => f.el && f.el.src && !filmPret(f) && f.el.__debloque); if (V) { DEP.amorce = V; DEP.amorceT = maint; amorcerFilm(V); } else DEP.relance = maint + 400; }
  const baseOk = base.every(Boolean), filmsOk = nf === films.length && films.length >= 14, tout = baseOk && filmsOk && sonsPrets() && chaud;
  Object.assign(DEP, { baseOk, filmsOk, tout, sonsOk: sonsPrets(), chaud, nf, nFilms: films.length });   // (pour l'interface finale de l'enquête 10 : jeu/enquete10/ponts/essai.js)
  if (DEP.part2) {   // (GO touché : les films viennent d'être débloqués ; le combat part dès qu'ils ont une image — 4 s au plus —, à l'heure du GO)
    if (filmsOk || maint - DEP.goT > 4000) { DEP.ouvert = false; DEP.part2 = false; dessinerDepart(); demarrerCombat(DEP.tiers, true); }
    else dessinerDepart();
    return;
  }
  DEP.part = Math.round(100 * (0.3 * base.filter(Boolean).length / base.length + 0.3 * (films.length ? nf / Math.max(14, films.length) : 0) + 0.3 * sons + 0.1 * (chaud ? 1 : 0)));
  DEP.manque = { base: base.map(Number).join(''), films: nf + '/' + films.length, sons: SONS.charges + '+' + SONS.rates + '/' + SONS.aCharger, chaud };
  const etait = DEP.pret; DEP.pret = tout || (baseOk && sonsPrets() && chaud && !DEP.geste) || (baseOk && depuis > 25);   // (sans toucher encore — une page neuve —, les films ne peuvent pas se préparer : GO les débloquera)
  if (DEP.pret && !etait) { DEP.part = 100; DEP.pretA = +depuis.toFixed(1); DEP.complet = tout; }
  if (DEP.pret && window.__pilote && !window.__avecDepart) { lancerDepart(); return; }   // (les essais pilotés partent seuls)
  dessinerDepart();
}
function dessinerDepart() {
  const d = $$('depart'); if (!d) return; d.style.display = DEP.ouvert ? 'flex' : 'none'; if (!DEP.ouvert) return;
  const ti = $$('dTitre'), tx = $$('dTexte'), go = $$('dGo'), br = $$('dBarre');
  if (ti) ti.textContent = DEP.part2 ? 'C\u2019est parti !' : DEP.pret ? 'Prêt !' : 'Chargement…';
  if (tx) tx.textContent = DEP.pret ? 'Quand le Pisteur crie « 3, 2, 1… GO ! », tout le monde commence en même temps.' : 'Grosbec astique son armure… Patience, il est vieux.';
  if (go) go.style.display = DEP.pret && !DEP.part2 ? '' : 'none';
  if (br) { br.parentElement.style.display = DEP.pret && !DEP.part2 ? 'none' : ''; br.style.width = (DEP.part2 ? 100 : DEP.part) + '%'; }
}
function lancerDepart() {   // (le bouton GO : ce toucher ouvre le son et débloque les films ; le combat part à l'heure du GO)
  if (!DEP.ouvert || !DEP.pret || DEP.part2) return false;
  sonInit(); debloquerFilms(); DEP.goT = performance.now();
  const films = filmsDuCombat(); if (window.__pilote || (films.length >= 14 && films.every(filmPret))) { DEP.ouvert = false; dessinerDepart(); return demarrerCombat(DEP.tiers, true); }
  DEP.part2 = true; dessinerDepart(); return true;
}
function lireDepart() { try { const t = ['#dTitre', '#dTexte'].map(q => (document.querySelector(q) || {}).textContent || '').join(' '); speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(t.replace(/[«»]/g, '')); u.lang = 'fr-FR'; u.rate = 0.95; speechSynthesis.speak(u); } catch (_) {} }
function arreterCombat() { P2.actif = false; document.body.classList.remove('combat'); p2Recharger(0); }   // (retour à la page d'essai du Barde, toute neuve)
function tiersSuivant() {
  P2.tiers++; P2.phase = 'combat';
  armure.vieMax = P2.reg.vie + P2.reserve; armure.vie = armure.vieMax; P2.reserve = 0;   // (les réparateurs arrivés sous la bulle comptent maintenant)
  P2.part = PART.partition(P2.tiers); P2.iv = 0; P2.ivC = false; P2.id = 0; P2.ia = 0; P2.faites = {};   // (l'heure, elle, part du GO : p2Go0)
  P2.symbole = null; P2.cri = null; P2.derniers = []; P2.prochaine = 2; P2.debutTiers = P2.t; P2.stats.tiers.push({ debut: P2.t }); P2.tRep = P2.t - (P2R.rep.ecart - P2R.rep.premier);
  if (P2.tiers === 3) { T3.tR = 13; T3.tC = 17; T3.tD = P2R.danse.premiere; if (!crev.ouvert) fissurer(); P2.prochaine = crev.t < 2 ? 3.2 : 2;
    if (HM.pret) { HM.flamme.material.uniforms.froid.value = 0; HM.ecl.material.uniforms.teinte.value.setHex(0xffb060); HM.halo.material.color.setHex(0xffa040); } }   // (sa main : plus de glace ni de feu, de l'énergie)
  p2Note('tiers', { tiers: P2.tiers }); p2Ecrans();
}

/* ---------- le tirage ---------- */
const p2Pas3 = x => { const d = P2.derniers; return !(d.length >= 2 && d[d.length - 1] === x && d[d.length - 2] === x); };   // (R) jamais trois fois de suite la même
function p2Eligibles() {
  const L = [], t = P2.tiers;
  if ((t === 1 || t === 2) && window.__p2Force) {   // (8 déc. : les cristaux et la vague viennent de la partition commune ; ici, seulement pour les essais)
    if (peutCristaux()) L.push(['cristaux', 3]);
    if (peutVague()) L.push(['vague', 2]);
  }
  if (t === 1) {
    if (peutCoup() && !vg.actifs.length && p2Pas3('coup')) L.push(['coup', 3]);   // (R, 28 nov.) pas tant qu'un cristal est planté
    if (h.terre <= 0 && peutReparateurs() && p2Pas3('reparateurs') && P2.t - P2.tRep >= P2R.rep.ecart) L.push(['reparateurs', 2]);   // (R) pas de nouveau réparateur pendant qu'on est mort ; (6 déc.) ni à moins de 25 s du précédent : s'il n'a rien d'autre à faire, Grosbec attend
  }
  if (t === 2) {
    if (peutMain() && p2Pas3('main')) L.push(['main', 3]);                      // (R) jamais les deux mains en même temps
    if (peutOrbe() && h.terre <= 0 && P2.t - OR.tDerniere >= ORBE.ecart && p2Pas3('orbe')) L.push(['orbe', 2]);   // (R, 6 déc. 16 h 14) elles restent : deux au plus à la fois ; (C) 10 s entre deux arrivées, aucune pendant qu'on est à terre
  }
  return L;
}
function p2Lancer(q) {
  if (q === 'cristaux') lancerCristaux();
  else if (q === 'vague') lancerVague();
  else if (q === 'coup') {   // (C, accepté) jamais trois fois de suite la même zone
    const Z = Object.keys(CP.zones), d = P2.cotes; let c = Z[Math.floor(Math.random() * Z.length)];
    if (d.length >= 2 && d[d.length - 1] === c && d[d.length - 2] === c) { const autres = Z.filter(z => z !== c); c = autres[Math.floor(Math.random() * autres.length)]; }
    d.push(c); if (d.length > 4) d.shift(); coupDePoing(c);
  } else if (q === 'reparateurs') { lancerReparateurs(Math.random() < P2R.rep.seul ? 1 : 2); P2.tRep = P2.t; }
  else if (q === 'main') { let m = Math.random() < 0.5 ? 'glace' : 'feu'; if (P2.derniereMain === m && Math.random() < 0.6) m = m === 'glace' ? 'feu' : 'glace'; P2.derniereMain = m; lancerMain(m); }
  else if (q === 'orbe') lancerOrbe();
}
function p2Tirer() {
  if (P2.tiers === 3) { if (T3.doigts) return false; lancerDoigts(); p2Note('attaque', { q: 'doigts' }); return true; }
  if (p2Reserve() && !window.__p2Force) return false;   // (les cristaux de la partition arrivent : la place leur est gardée)
  const L = p2Eligibles(); if (!L.length) return false;
  let choix = null; const voulu = window.__p2Force;   // (pour les essais)
  if (voulu && L.some(e => e[0] === voulu)) { choix = voulu; window.__p2Force = null; }
  if (!choix) { let r = Math.random() * L.reduce((s, e) => s + e[1], 0); for (const e of L) { r -= e[1]; if (r <= 0) { choix = e[0]; break; } } choix = choix || L[L.length - 1][0]; }
  P2.derniers.push(choix); if (P2.derniers.length > 4) P2.derniers.shift();
  p2Lancer(choix); p2Note('attaque', { q: choix }); return true;
}
/* la partition commune : les cristaux, puis la vague, à leur heure ; de 5 s avant les cristaux jusqu'à la vague, plus rien d'autre ne part */
function p2Reserve() { const w = P2.part && (P2.tiers === 1 || P2.tiers === 2) ? P2.part.vagues[P2.iv] : null; return !!w && P2.hor >= w.cristaux - 5; }
function p2Partition() {
  const R = PART.R, combat = P2.phase === 'combat' && P2.prochaine < 900;   // (P2.prochaine ≥ 900 : un essai a coupé les attaques)
  if (P2.part && (P2.tiers === 1 || P2.tiers === 2)) {
    const L = P2.part.vagues;
    const attendre = 8;   // (ses cristaux sont lancés mais pas encore plantés — un appareil qui rame : on attend la vague jusqu'à 8 s, plutôt que de la perdre)
    while (P2.iv < L.length && P2.hor - L[P2.iv].vague > (P2.ivC ? attendre : R.retard)) { P2.iv++; P2.ivC = false; }   // (un rendez-vous manqué de loin : sous la bulle, en pause…)
    const w = L[P2.iv];
    if (w && !P2.ivC && P2.hor >= w.cristaux) {
      if (combat && peutCristaux()) { avecGraine(((P2.part.jour * 7919 + P2.tiers * 31 + P2.iv * 104729) >>> 0) || 1, lancerCristaux); P2.ivC = true; P2.derniers.push('cristaux'); if (P2.derniers.length > 4) P2.derniers.shift(); p2Note('attaque', { q: 'cristaux', partition: P2.iv, hor: +P2.hor.toFixed(2) }); }
      else if (P2.hor - w.cristaux > R.retard) P2.ivC = true;   // (pas pu : la vague viendra quand même, s'il en reste de plantés)
    }
    if (w && P2.hor >= w.vague) {
      if (combat && peutVague()) { lancerVague(); P2.iv++; P2.ivC = false; P2.derniers.push('vague'); if (P2.derniers.length > 4) P2.derniers.shift(); p2Note('attaque', { q: 'vague', partition: P2.iv - 1, hor: +P2.hor.toFixed(2) }); }
      else if (P2.hor - w.vague > (P2.ivC ? attendre : R.retard)) { P2.iv++; P2.ivC = false; }
    }
  }
  if (P2.part && P2.tiers === 3) {   // la danse des anneaux : à son heure, chez les quatre
    const L = P2.part.danses; while (P2.id < L.length && P2.hor - L[P2.id] > R.retard) P2.id++;
    if (P2.id < L.length && P2.hor >= L[P2.id]) { P2.id++; if (P2.phase === 'combat' && !T3.danse && !(T3.tD >= 5000)) { lancerDanse(); p2Note('danse', { partition: P2.id - 1, hor: +P2.hor.toFixed(2) }); } }   // (T3.tD ≥ 5000 : un essai a coupé la danse)
  }
}
/* (v2, R 8 déc. 12 h 40) les attaques écrites dans la partition : chacune à son heure (les secondes vraies depuis le GO), sur toutes les
   tablettes ; si cette tablette ne peut pas la lancer tout de suite (un sort pas fini, à terre), elle a PART.R.rattrape secondes, puis la
   laisse passer. occupe : la vague ou la danse prennent toute la place (comme avant). */
function p2Peut(a) {
  if (a.q === 'coup') return peutCoup();
  if (a.q === 'reparateurs') return h.terre <= 0 && peutReparateurs();   // (R) pas de nouveau réparateur pendant qu'on est mort
  if (a.q === 'main') return peutMain();
  if (a.q === 'orbe') return peutOrbe() && h.terre <= 0;                  // (C) aucune orbe pendant qu'on est à terre
  if (a.q === 'doigts') return !T3.doigts && !T3.danse;
  if (a.q === 'rayon') return !!P2.pretObj && !T3.rayon && !T3.danse && h.terre <= 0;
  if (a.q === 'coque') return !!P2.pretObj && !T3.coque && !T3.danse;
  return false;
}
function p2LancerA(a, ia) {
  avecGraine(a.g, () => {
    if (a.q === 'coup') coupDePoing(a.p.cote);
    else if (a.q === 'reparateurs') { lancerReparateurs(a.p.n); P2.tRep = P2.t; }
    else if (a.q === 'main') { P2.derniereMain = a.p.m; lancerMain(a.p.m); }
    else if (a.q === 'orbe') lancerOrbe(a.p.q);
    else if (a.q === 'doigts') lancerDoigts(a.p.tourne);
    else if (a.q === 'rayon') lancerRayon(a.p.q);
    else if (a.q === 'coque') lancerCoque();
  });
  if (a.q !== 'rayon' && a.q !== 'coque') { P2.derniers.push(a.q); if (P2.derniers.length > 4) P2.derniers.shift(); }
  p2Note('attaque', { q: a.q, ecrite: ia, hor: +P2.hor.toFixed(2), retard: +(P2.hor - a.t).toFixed(2) });
}
function p2Ecrites(occupe) {
  const L = P2.part.attaques, R = PART.R, F = P2.faites || (P2.faites = {});
  for (let i = P2.ia; i < L.length && P2.hor >= L[i].t; i++) {
    const a = L[i]; if (F[i]) continue;
    const libre = a.q === 'rayon' || a.q === 'coque' ? true : !occupe;   // (le rayon et la coque ont leur propre heure : comme avant, la vague ne les gêne pas)
    if (libre && p2Peut(a)) { p2LancerA(a, i); F[i] = 1; }   // (sinon : on réessaie à l'image suivante, jusqu'à R.rattrape)
  }
  while (P2.ia < L.length && (F[P2.ia] || P2.hor - L[P2.ia].t > R.rattrape)) { if (!F[P2.ia]) p2Note('passee', { q: L[P2.ia].q, ecrite: P2.ia }); P2.ia++; }   // (pas pu à temps : elle passe)
}
function p2Intervalle() {   // (R) sous la bulle : 4 s au départ, 3 s à mi-chemin, 2 s au bout
  if (P2.phase !== 'bulle') return P2R.rythme;
  const B = P2R.bulle, k = Math.min(1, P2.bulleT / (P2.reg.accel * 60)); return B.de - (B.de - B.a) * k;
}

/* ---------- la bulle, le symbole, le code ---------- */
/* (Romain, 8 déc. matin, à la voix — les tablettes ne sont pas reliées, il faut que les quatre combats restent ensemble) : « dès qu'il fait
   "Pause, pause, je répare" et qu'il a son bouclier, il arrête de faire ses attaques » ; « il répare vraiment » : sa vie remonte, 15 % en
   une minute, un « +5 » qui monte de lui toutes les 2 s ; « si le Pisteur il tarde trop », au bout d'une minute il revient : « Hop là !
   Tout neuf… enfin, presque ! Hé hé. », et le combat reprend sur ce même tiers jusqu'à ce que le code arrive (on peut le taper en se
   battant). Le code bon : « Attends tes amis ! », un bouton jaune « GO ! » ; le tiers suivant part quand on le touche, au « 3, 2, 1… GO ! »
   du Pisteur. Ce qui était déjà lancé finit ; rien de nouveau ne part sous la bulle. */
function essaiBulle() { if (P2.essaiBulle > 0) return; P2.essaiBulle = 6; P2.essaiRep = 1.2; son('bulle'); sonVoix('bulle'); fen.bouge = Math.max(fen.bouge, 0.6); }   // (le bouton d'essai « Bulle » : six secondes de bulle et de réparation, hors du combat)
function entrerBulle() {
  const deja = !!P2.symbole;   // (revenu après une minute, puis battu encore : le même symbole, le Pisteur l'a déjà)
  P2.phase = 'bulle'; P2.bulleT = 0; P2.repareT = 0; if (!deja) { const S = PART.partition(P2.tiers).symboles; P2.symbole = S[window.QUI] || S.barde; P2.cri = null; } son('bulle'); sonVoix('bulle');   // (le symbole : celui que la console du Pisteur attend de ce héros)
  if (!deja) P2.pisteurT = P2.reg.pisteur > 0 && !P2.aQuatre ? P2.reg.pisteur : Infinity;   // (à quatre : le vrai Pisteur crie son code, à voix haute)
  finRayon(); finCoque(false);   // (C) sous la bulle du troisième tiers : ni rayon ni coque (il ne peut plus perdre de vie : ce seraient de fausses menaces)
  const st = P2.stats.tiers[P2.stats.tiers.length - 1]; if (!deja) st.symbole = P2.t; st.bulles = (st.bulles || 0) + 1; fen.bouge = Math.max(fen.bouge, 0.6); p2Eclair(0.35);
  p2Note('bulle', { tiers: P2.tiers, fois: st.bulles }); p2Ecrans();
}
function reparer(dt) {   // sous la bulle : il bricole son armure ; des étincelles là où il répare, un « +5 » vert
  const R = P2R.repare, pas = Math.max(1, Math.round(armure.vieMax * R.part * R.pas / R.dure));
  P2.repareT += dt;
  while (P2.repareT >= R.pas && armure.vie < armure.vieMax * R.part - 0.01) {
    P2.repareT -= R.pas; armure.vie = Math.min(armure.vieMax * R.part, armure.vie + pas); P2.repare = (P2.repare || 0) + pas;
    armure.soinCote = -(armure.soinCote || 1); son('repare', { pan: armure.soinCote * 0.3 });   // (trois sons différents, au hasard : la clé, la soudure, le petit marteau)
    mot('+' + pas, '#7dff9a', ARM.x + armure.soinCote * (2.3 + Math.random() * 0.5), ARM.y + 0.3, ARM.z + 1.5 + Math.random() * 0.6, 1.7);
    etincellesArmure();
  }
}
function etincellesArmure() {   // (une gerbe de soudure sur un morceau de l'armure)
  if (!armure.m) return; const L = etincellesArmure.os || (etincellesArmure.os = ['Spine02', 'Spine', 'LeftShoulder', 'RightShoulder', 'LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm'].map(n => armure.m.getObjectByName(n)).filter(Boolean));
  if (!L.length) return; L[(Math.random() * L.length) | 0].getWorldPosition(_fe); const x = _fe.x, y = -_fe.y, z = _fe.z / ZS;
  for (let i = 0; i < 14; i++) { const a = Math.random() * 6.283, v = 1.2 + Math.random() * 2.8; etinc(x, y, z, Math.cos(a) * v, Math.sin(a) * v * 0.6, 0.4 + Math.random() * 2.4, 0.3 + Math.random() * 0.45, 0.12, i % 3 ? C_OR : C_BLANC, 7); }
}
function revenirApresReparation() {   // (une minute sans code : il revient, rafistolé, et le combat reprend sur ce tiers)
  P2.phase = 'combat'; P2.prochaine = 2.5; P2.repareT = 0; sonVoix('neuf'); chocArmure(1.2); fen.bouge = Math.max(fen.bouge, 0.4);
  const st = P2.stats.tiers[P2.stats.tiers.length - 1]; st.retours = (st.retours || 0) + 1;
  p2Note('revient', { tiers: P2.tiers, vie: Math.round(armure.vie) }); p2Ecrans();
}
function pisteurCrie() {
  if (!P2.symbole || P2.cri || (P2.phase !== 'bulle' && P2.phase !== 'combat')) return false;
  const c = PART.partition(P2.tiers).pisteur.slice();   // (le code que le Pisteur reçoit quand il casse le dos de l'armure : la partition)
  P2.cri = c; son('pisteur'); p2Note('cri'); p2Ecrans(); return true;
}
function ouvrirCode() {
  if ((P2.phase !== 'bulle' && P2.phase !== 'combat') || !P2.symbole || !(P2.cri || P2.aQuatre) || h.terre > 0 || P2.code.ouvert) return false;   // (à quatre : on l'ouvre dès la bulle ; le code, on l'entend)
  P2.code.ouvert = true; P2.code.saisie = []; P2.code.ralenti = P2.reg.ralenti; if (h.sort) annulerSort(); p2Ecrans(); return true;
}
function fermerCode() { if (!P2.code.ouvert) return false; P2.code.ouvert = false; P2.code.saisie = []; P2.code.ralenti = 0; p2Ecrans(); return true; }
function effacerCode() { if (!P2.code.ouvert || !P2.code.saisie.length) return false; P2.code.saisie.pop(); p2Ecrans(); return true; }
function taperCode(sym) {
  const c = P2.code; if (!c.ouvert || c.saisie.length >= 3) return false;
  c.saisie.push(sym); son('touche');
  if (c.saisie.length === 3) { if (c.saisie.join('') === PART.partition(P2.tiers).pisteur.join('')) reussirCode(); else { P2.stats.mauvais = (P2.stats.mauvais || 0) + 1; fermerCode(); son('codeFaux'); p2Note('codeFaux'); } }
  p2Ecrans(); return true;
}
function retirerOrbe() { for (const o of OR.liste.slice()) oterOrbe(o); }   // (toutes les orbes : la bulle tombe, le tiers change)
function reussirCode() {
  P2.code.ouvert = false; P2.code.saisie = []; P2.code.ralenti = 0;
  P2.stats.tiers[P2.stats.tiers.length - 1].code = P2.t;
  // tout ce qui menaçait s'arrête : la zone d'une main fond, l'orbe s'éteint, les réparateurs grillent, l'énergie retombe
  if (ZN.q && (ZN.etat === 'leve' || ZN.etat === 'grandit')) { if (ZN.geste >= 0) { ZN.gAct.timeScale = ZN.gv; ZN.geste = -1; armure.retour = 0.01; } ZN.etat = 'fond'; ZN.t = 0; h.ral = 1; }
  retirerOrbe(); for (const r of REP.actifs.slice()) casserReparateur(r);
  T3.doigts = null; lacherMainDanse(); T3.danse = null; finRayon(); finCoque(false);
  P2.symbole = null; P2.cri = null; P2.transfoT = 0; P2.transfoPas = 0;
  P2.phase = 'amis'; son('codeBon'); sonArret('rayon');
  p2Note('codeBon', { tiers: P2.tiers }); p2Ecrans();
}
function partirGo() {   // (le bouton « GO ! » : au « 3, 2, 1… GO ! » du Pisteur, tout le monde touche en même temps)
  if (!P2.actif || P2.phase !== 'amis') return false;
  p2Go0();   // (l'heure du tiers suivant part d'ici, sur les quatre tablettes)
  P2.phase = P2.tiers >= 3 ? 'explose' : 'transfo'; P2.transfoT = 0; P2.transfoPas = 0; sonReaction('enerve', { fort: true });
  p2Eclair(0.7); chocArmure(2.2); fen.bouge = Math.max(fen.bouge, 0.85);
  p2Note('go', { tiers: P2.tiers }); p2Ecrans(); return true;
}
function lireAmis() {   // 🔊 (jamais tout seul : seulement au toucher) — la voix de l'appareil
  try { const t = ['#amis .titre', '#amis p'].map(q => (document.querySelector(q) || {}).textContent || '').join(' '); speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(t.replace(/[«»]/g, '')); u.lang = 'fr-FR'; u.rate = 0.95; speechSynthesis.speak(u); } catch (_) {}
}
function p2Lent(dtReel) {   // le ralenti pour taper le code (le temps vrai le fait fondre)
  if (!P2.actif || !(P2.code.ralenti > 0)) return 1;
  P2.code.ralenti = Math.max(0, P2.code.ralenti - dtReel); return P2R.ralenti;
}

/* ---------- la mort ---------- */
function p2Mort() {
  P2.stats.morts++; son('mort'); if (P2.code.ouvert) fermerCode();
  lacherOrbes();   // (l'orbe qu'il portait reste là où il tombe)
  finRayon();                                                // (R, 27 nov.) le héros mort : plus de rayon, pas de double peine
  p2Note('mort'); p2Ecrans();
}
function p2Relever() {   // (C) au milieu de la place, vers l'arrière ; sur du sol libre
  son('releve');
  let [x, y] = P2R.releve, ok = libre(x, y);
  for (let r = 0.4; r < 7 && !ok; r += 0.4) for (let k = 0; k < 16 && !ok; k++) { const a = k / 16 * 6.283, px = P2R.releve[0] + Math.cos(a) * r, py = P2R.releve[1] + Math.sin(a) * r; if (libre(px, py)) { x = px; y = py; ok = true; } }
  h.x = x; h.y = y; h.pousse = null; h.ral = 1; p2Note('releve'); p2Ecrans();
}

/* ---------- la boule d'énergie autour de lui : la bulle (bleutée, entre deux tiers) et la coque (rouge et or, au troisième) ---------- */
function sphereEnergie(c1, c2) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 24), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, toneMapped: false,
    uniforms: { c1: { value: new THREE.Color(c1) }, c2: { value: new THREE.Color(c2) }, force: { value: 0 }, temps: { value: 0 }, coup: { value: 0 }, jauge: { value: -1 }, fente: { value: 0 } },
    vertexShader: 'varying vec3 vN; varying vec3 vV; varying vec3 vP; void main(){ vP = position; vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }',
    fragmentShader: `uniform vec3 c1; uniform vec3 c2; uniform float force; uniform float temps; uniform float coup; uniform float jauge; uniform float fente; varying vec3 vN; varying vec3 vV; varying vec3 vP;
      void main(){ float f = 1.0 - abs(dot(normalize(vN), normalize(vV))), bord = pow(f, 2.2);
        float bandes = 0.5 + 0.5 * sin(vP.z * 9.0 - temps * 2.4 + 2.5 * sin(vP.x * 3.0 + temps)), veines = 0.5 + 0.5 * sin(atan(vP.y, vP.x) * 6.0 + vP.z * 5.0 + temps * 1.3);
        vec3 c = mix(c1, c2, bandes * 0.7 + bord * 0.3) * (bord * 1.3 + 0.08 + 0.16 * bandes * veines);
        if (jauge > -0.5) {   // (le bouclier du troisième tiers, 6 déc. : il se remplit de rouge, de bas en haut, comme une jauge ; plein, il explose. Et il se fissure quand on le frappe.)
          float niv = jauge * 2.0 - 1.0, sous = 1.0 - smoothstep(niv - 0.04, niv + 0.04, vP.z), ligne = exp(-pow((vP.z - niv) * 15.0, 2.0)) * step(0.01, jauge) * step(jauge, 0.99);
          vec3 plein = mix(vec3(1.0, 0.42, 0.1), vec3(1.0, 0.1, 0.04), jauge);
          c = c * (1.0 - 0.5 * sous) + plein * sous * (0.26 + 0.6 * bord + 0.3 * bandes * veines) + vec3(1.0, 0.95, 0.8) * ligne * (0.45 + 0.55 * bord);
          float cr = abs(sin(vP.x * 7.0 + 2.0 * sin(vP.z * 5.0 + 1.3)) * sin(vP.y * 6.0 + 2.0 * sin(vP.x * 4.0 + 0.7)));
          c += vec3(1.0, 0.97, 0.9) * (1.0 - smoothstep(0.0, 0.09, cr)) * fente * 1.5;
        }
        c += vec3(1.0) * coup * (0.2 + bord);
        gl_FragColor = vec4(c * force, 1.0); }` }));
  m.frustumCulled = false; m.visible = false; m.renderOrder = 5; m.position.copy(G(ARM.x, ARM.y, ARM.z + 1.85)); monde.add(m); return m;
}
function preparerCombat() {   // (une fois, dès que l'armure est là : les objets du combat, cachés ; leurs dessins préparés d'avance)
  if (P2.pretObj || !armure.m) return; P2.pretObj = true;
  P2.sphere = sphereEnergie(0x7fc8ff, 0xe8f6ff); T3.sphere = sphereEnergie(0xffa52e, 0xffe6a0); T3.sphere.material.uniforms.jauge.value = 0;
  T3.faisceau = rubanFlux(2.6, 10, 0.5);   // (6 déc. : un ruban où des vagues de lumière courent de la lanterne vers Grosbec — on voit que ça va vers lui)
  T3.mainFil = rubanFlux(1.3, 9, 0.6); T3.mainFil.material.uniforms.coul.value.setHex(0xffa040);   // (l'énergie qui descend de sa main jusqu'au pied des marches : les doigts)
  T3.bouts = [0, 1].map(() => { const s = sprite(texLueur('rgba(255,255,255,.9)'), 1.4, true); s.material.depthTest = false; s.renderOrder = 7; s.visible = false; scene.add(s); return s; });
  P2.halo = sprite(texLueur('rgba(255,236,170,.9)'), 2.4, true); P2.halo.material.depthTest = false; P2.halo.renderOrder = 4; P2.halo.material.opacity = 0; monde.add(P2.halo);
  chauffer([P2.sphere.material, T3.faisceau.material]);
}

/* ---------- LE TROISIÈME TIERS : il n'y a plus d'armure, plus que de l'énergie ---------- */
/* Les doigts d'énergie (R) : il tend la main vers le sol ; de chaque doigt part une ligne, en éventail (cinq lignes, du pied des marches) ;
   elles s'allument 2 s, puis explosent : 60 points ; elles ne bougent pas. On se place entre deux lignes, et on continue à taper.
   (R, 27 nov.) Quand un rayon de lanterne est là : la main se resserre, et aucun doigt sur le rayon — pour donner envie d'y aller. */
function surDoigt(a, x, y, marge) {
  const rx = x - _apex.x, ry = y - _apex.y;
  for (const an of a) { const dx = Math.cos(an), dy = Math.sin(an); if (rx * dx + ry * dy > 0 && Math.abs(rx * dy - ry * dx) < P2R.doigts.demi + (marge || 0)) return true; }
  return false;
}
function lancerDoigts(tourne) {
  const D = P2R.doigts, R = T3.rayon, ec = (R ? D.serre : D.ecart) * Math.PI / 180, etendue = ec * (D.n - 1), milieu = (Math.PI - etendue) / 2;
  const angles = a0 => Array.from({ length: D.n }, (_, i) => a0 + i * ec);
  let a = angles(milieu + (tourne !== undefined ? tourne : (alea() - 0.5) * 0.52));   // (C) l'éventail tourné au hasard, de 15° de chaque côté ; (v2) le tour vient de la partition
  if (R) {   // aucune ligne sur la trace du rayon (de la lanterne au pied des marches)
    const pts = []; for (let u = 0; u <= 1.001; u += 0.04) { const x = R.L.x + (ARM.x - R.L.x) * u, y = R.L.y + (ARM.y - R.L.y) * u; if (y > 0.4) pts.push([x, y]); }
    const libreDe = A => !pts.some(([x, y]) => surDoigt(A, x, y, 0.75));
    for (let e = 0; e < 60 && !libreDe(a); e++) a = angles(milieu + (alea() - 0.5) * 1.7);
    if (!libreDe(a)) a = angles(R.q === 'or' ? 0.12 : Math.PI - etendue - 0.12);   // (au pire : tout l'éventail de l'autre côté)
  }
  T3.doigts = { a, t: 0, boum: false }; son('doigts', { jusqua: P2R.doigts.annonce }); sonVoix('geste');
  fondMat.uniforms.dgA.value = a.slice(); fondMat.uniforms.dgP.value.z = D.demi;
  if (ZN.geste < 0 && armure.mainD && !(armure.pied && armure.pied.isRunning())) gesteMain('feu', 0.9, 1.05);   // (il tend la main : en haut au bout d'une seconde, tenue jusqu'à l'éclat ; pas pendant qu'il tape du pied pour son bouclier)
  if (HM.pret) { HM.tv = 0; arreter(VID.fourM); HM.flamme.material.uniforms.froid.value = 0; HM.ecl.material.uniforms.teinte.value.setHex(0xffb060); HM.halo.material.color.setHex(0xffa040); try { VID.fourM.el.playbackRate = 1.7; CP.ecl.el.currentTime = 0; if (!window.__pilote) CP.ecl.el.play().catch(() => {}); } catch (_) {} }
}
/* Le rayon d'une lanterne (R) : une seule s'allume, la dorée (à gauche) ou la rouge (à droite), au hasard ; son rayon part vers Grosbec, tout fin
   d'abord : pendant 3 s il ne le soigne pas, le temps de courir ; ensuite, tant qu'il n'est pas coupé, Grosbec reprend de la vie — peu au
   début, puis de plus en plus (27 nov.). Pour le couper, on se met dedans : il brûle, 15 points par seconde. */
function lancerRayon(q) {
  if (h.terre > 0 || T3.rayon || T3.danse || !P2.pretObj) return false;
  q = q === 'or' || q === 'rouge' ? q : Math.random() < 0.5 ? 'or' : 'rouge'; OR.voulu = 1;
  T3.rayon = { q, L: RECEP[q], t: 0, coupe: false, u: 1, tic: 0, soin: 0, force: 0 };
  const c = ORBE.coul[q]; T3.faisceau.material.uniforms.coul.value.setHex(c); for (const b of T3.bouts) b.material.color.setHex(c);
  fen.bouge = Math.max(fen.bouge, 0.3);   // (6 déc. : la lanterne qui s'allume se remarque — la place tressaille, le bord de l'écran s'allume de son côté)
  sonBoucle('rayon', { q, d: P2R.rayon.grace + P2R.rayon.dure, grace: P2R.rayon.grace }); sonVoix('lanterne');
  p2Note('attaque', { q: 'rayon', couleur: q }); return true;
}
const dansRayon = () => !!(T3.rayon && !T3.rayon.fin && T3.rayon.coupe);   // (le héros est dans le rayon d'une lanterne : ses sorts font deux fois plus mal — Romain, 6 déc., 18 h 36)
function finRayon() { if (!T3.rayon) return; if (!T3.rayon.fin) sonArret('rayon'); T3.rayon.fin = true; }   // (il s'éteint en un quart de seconde : avancerTiers3)
/* La coque d'énergie (R) : il s'entoure d'une boule d'énergie qui grossit et brille ; il faut lui enlever 50 points en 8 s, sinon elle explose
   dans toute la place : 60 points. N'importe quel sort la casse. */
/* (Romain, 6 déc., 14 h 02 : « le sort de la bulle, c'est pas clair. Je pense que le boss, il doit faire une animation avant de mettre sa bulle, et que sa bulle,
   elle doit évoluer pour qu'on ait vraiment un timer. Mais ce serait un timer un peu visuel : la bulle, elle grossit ou alors elle rougit, on montre que ça va exploser. »)
   1. il l'annonce : il tape du pied (au troisième tiers, ce geste ne sert qu'à ça) ; l'énergie monte de ses pieds, la coque sort au moment où le pied frappe ;
   2. le minuteur, c'est elle : elle grossit (de 2,4 à 4,1), passe de l'or au rouge, se REMPLIT de rouge de bas en haut comme une jauge, bat de plus en plus vite ;
      les 2 dernières secondes, elle crache des étincelles, lance des éclairs blancs, et la place tremble ;
   3. chaque coup qu'elle reçoit la fissure : on voit où on en est des 50 points. Pendant l'annonce, elle n'est pas encore là : les sorts touchent Grosbec. */
function lancerCoque() {
  if (T3.coque || T3.danse || !P2.pretObj) return false; T3.coque = { pv: P2R.coque.pv, t: -P2R.coque.annonce, coup: 0, fin: -1, ph: 0 }; son('coqueAnnonce'); sonVoix('toucher');
  if (armure.pied && ZN.geste < 0 && CP.t < 0) { armure.retourDe = armure.pied; armure.pied.reset().setEffectiveWeight(1).fadeIn(0.25).play(); armure.attente.fadeOut(0.25); armure.retour = armure.pied.getClip().duration / armure.pied.timeScale - 0.4; }
  p2Note('attaque', { q: 'coque' }); return true;
}
function finCoque(cassee) {
  const C = T3.coque; if (!C || C.fin >= 0) return; C.fin = 0; C.cassee = !!cassee; sonNappeFin('coque', 0.25, true);
  if (cassee) { son('coqueCasse'); p2Note('coqueCassee'); sonReaction('aie', { fort: true }); for (let i = 0; i < 26; i++) { const a = Math.random() * 6.283, b = (Math.random() - 0.3) * 1.6, v = 3 + Math.random() * 4, sp = sprite(T_LUEUR[i % 2 ? 'feu' : 'or'], 0.3, true); sp.material.depthTest = false; sp.renderOrder = 8; sp.position.copy(G(ARM.x, ARM.y, ARM.z + 1.9)); monde.add(sp); eclats.push({ sp, vx: Math.cos(a) * v, vy: 0.4, vz: b * v, vie: 0.5 + Math.random() * 0.5, t: 0, s0: 0.3 }); } }
}
/* La danse des anneaux (R) : une fois par minute, pendant 20 s, toute seule. Il libère son énergie dans le sol : la place est découpée en
   anneaux autour de lui ; l'anneau sûr avance vers le fond, puis revient ; tous les autres explosent de lumière. 30 points par anneau raté. */
const anneauDe = (x, y) => clamp(Math.floor((Math.hypot(x - ARM.x, y - ARM.y) - P2R.danse.r0) / P2R.danse.w), 0, P2R.danse.n - 1);
function lancerDanse() {
  T3.danse = { t: 0, k: 0, st: 0, explose: false, flash: 0 }; T3.doigts = null; if (T3.mainFil) T3.mainFil.visible = false; finRayon(); finCoque(false);   // (R) la danse arrive toute seule
  if (armure.pied && armure.pied.isRunning()) armure.pied.fadeOut(0.3);
  fondMat.uniforms.an.value.set(P2R.danse.r0, P2R.danse.w, 0, 0); son('danse'); sonVoix('dansez');
  /* (Romain, 12 h 13 – 12 h 37 : la musique seulement pendant le sort de la danse, en rythme avec ses coups, « une sorte de valse, beaucoup plus joyeuse, un peu fun » ;
     « fais-moi un deuxième morceau au cas où » : une danse sur deux, la fête foraine puis la polka) */
  T3.danseN = (T3.danseN || 0) + 1; if (T3.danseN % 2) sonNappe('musique', 'musique', { depart: 0.148, montee: 0.25 }); else sonNappe('musique', 'musique2', { depart: 0.889, montee: 0.25 });
  /* (7 déc., 22 h 15, Romain : « Quand il fait le sort de la danse, ce serait cool qu'il laisse sa main en l'air. Avec un sort dessus.
     Histoire de dire qu'il fait quelque chose, parce que là, pendant la danse, il regarde le spectacle, il fait rien. »)
     → il lève sa main d'énergie (la droite, le geste de sa main de feu) et la TIENT en l'air toute la danse ; le sort y brûle, enfle avant
     chaque explosion et éclate avec elle (avancerTiers3) ; il ne la baisse qu'après la dernière. (Avant : il levait les deux mains une
     seconde, puis regardait.) */
  if (armure.mainD && !ZN.q && (ZN.geste < 0 || ZN.gAct === armure.mainD)) {
    const tenue = P2R.danse.dure - DANSE_MAIN.avant;
    if (ZN.geste >= 0) { ZN.gTenue = Math.max(ZN.gTenue, ZN.geste - (ZN.gHaut || GESTE_M.haut) / ZN.gv + tenue); armure.retour = ZN.gAct.getClip().duration / ZN.gv + ZN.gTenue - 0.5 - ZN.geste; }   // (sa main est déjà levée — la main au sol — : il la garde en l'air)
    else { if (armure.parle && armure.parle.isRunning()) armure.parle.fadeOut(0.3); gesteMain('feu', DANSE_MAIN.v, Math.max(1, tenue - DANSE_MAIN.haut / DANSE_MAIN.v), DANSE_MAIN.haut); }
    T3.danseMain = true;
  } else if (armure.sort && ZN.geste < 0) { armure.retourDe = armure.sort; armure.sort.reset().setEffectiveWeight(1).fadeIn(0.35).play(); armure.attente.fadeOut(0.35); armure.retour = armure.sort.getClip().duration / armure.sort.timeScale - 0.45; }   // (il lève les deux mains)
  p2Note('attaque', { q: 'danse' });
}
const DANSE_MAIN = { v: 0.9, haut: 0.64, avant: 0.35, braise: 0.1 };   // (il lève la main en 0,7 s et la tient à 0,64 s du film : 50 cm au-dessus de sa tête — tout en haut, 0,83 s, elle sortait de l'écran sur le téléphone, 6 pixels du bord ; il commence à la baisser 0,35 s avant la fin de la danse ; une braise toutes les 0,1 s)
const _dm = new THREE.Vector3();
function lacherMainDanse() { if (T3.danseMain && ZN.geste >= 0) { ZN.gAct.timeScale = ZN.gv; ZN.geste = -1; armure.retour = 0.01; } T3.danseMain = false; }
function mainDanse() { const os = T3.danseMain && armure.m && armure.m.getObjectByName(T3.mainM.os); if (!os) return false; os.getWorldPosition(_dm); _dm.set(_dm.x, -_dm.y, _dm.z / ZS); return true; }   // (sa main, dans les mesures de la place)
function avancerTiers3(dt, t) {
  const U = fondMat.uniforms; let niveau = 0;
  // les doigts
  const Dg = T3.doigts, D = P2R.doigts;
  if (Dg) {
    Dg.t += dt; niveau = Math.max(niveau, 0.3 + 0.7 * Math.min(1, Dg.t / D.annonce));
    if (!Dg.boum && Dg.t >= D.annonce) {
      Dg.boum = true; fen.bouge = Math.max(fen.bouge, 0.6); son('doigtsBoum'); p2Note('doigtsBoum');
      if (h.terre <= 0 && surDoigt(Dg.a, h.x, h.y, 0.18)) { projeter(); blesser(60); p2Note('touche', { q: 'doigts' }); }
      // (Romain, 6 déc., 14 h 07 : « j'aimerais bien qu'il y ait un peu plus d'effet quand il fait sa main au sol, tu sais, les rayons qui partent de sa main […]
      //  rajouter encore un petit effet visuel, un peu plus joli ») : à l'éclat, un mur d'étincelles jaillit de chaque ligne, du pied des marches jusqu'au fond
      for (const an of Dg.a) for (let i = 0; i < 24; i++) { const r = 0.6 + (i + Math.random()) * 0.8, x = _apex.x + Math.cos(an) * r, y = _apex.y + Math.sin(an) * r; if (caseDe(GR.libre, x, y) !== 1 || dansCrevasse(x, y, 0)) continue; etinc(x, y, 0.12, (Math.random() - 0.5) * 1.4, (Math.random() - 0.5) * 1.4, 3 + Math.random() * 5.5, 0.45 + Math.random() * 0.5, 0.2 + Math.random() * 0.14, i % 3 ? C_FEU : C_OR, 9); }
      const l = prendre(0xffb060, 30, 12); if (l) { l.position.copy(G(h.x, h.y, 1.4)); eclats.push({ lum: l, t: 0, vie: 0.4, I: 30 }); }
    }
    if (!Dg.boum && Math.random() < dt * 30) { const an = Dg.a[Math.floor(Math.random() * Dg.a.length)], r = 0.6 + Math.random() * Math.min(19, Dg.t * 44), x = _apex.x + Math.cos(an) * r, y = _apex.y + Math.sin(an) * r;   // (des braises montent des lignes pendant qu'elles chauffent)
      if (caseDe(GR.libre, x, y) === 1 && !dansCrevasse(x, y, 0)) etinc(x, y, 0.08, 0, 0, 0.7 + Math.random() * 1.3, 0.5 + Math.random() * 0.4, 0.13, Math.random() < 0.5 ? C_OR : C_FEU, 0); }
    { const os = armure.m.getObjectByName(T3.mainM.os), pr = Math.min(1, Dg.t / D.annonce), ap = Dg.boum ? Math.max(0, 1 - (Dg.t - D.annonce) / D.reste) : 1;   // (l'énergie descend de sa main jusqu'au pied des marches : les lignes partent bien de lui)
      if (os && T3.mainFil) { os.getWorldPosition(_ra); _rb.copy(G(_apex.x, _apex.y, 0.05)).applyMatrix4(monde.matrixWorld); poserRuban(T3.mainFil, _ra, _rb, Dg.boum ? 1.0 : 0.3 + 0.4 * pr, (Dg.boum ? 1 : doux(Dg.t / 0.5) * (0.45 + 0.4 * pr)) * ap, t); } }
    U.dgP.value.x = Dg.boum ? Math.max(0, 1 - (Dg.t - D.annonce) / 0.25) : Math.min(1, Dg.t / D.annonce);
    U.dgP.value.y = Dg.boum ? Math.exp(-(Dg.t - D.annonce) * 7) : 0;
    if (Dg.t >= D.annonce + D.reste) { T3.doigts = null; if (T3.mainFil) T3.mainFil.visible = false; }
  } else if (U.dgP.value.x + U.dgP.value.y > 0) { U.dgP.value.x = Math.max(0, U.dgP.value.x - dt * 4); U.dgP.value.y = Math.max(0, U.dgP.value.y - dt * 6); }
  // le rayon d'une lanterne
  const R = T3.rayon, C = P2R.rayon;
  if (R) {
    R.t += dt; const actif = R.t >= C.grace && !R.fin;
    if (R.fin) { R.force -= dt * 4; if (R.force <= 0) { if (OR.aura && !(OR.bonus > 0)) { OR.aura.material.opacity = 0; OR.auraH.material.opacity = 0; } T3.rayon = null; U.ry.value.z = 0; T3.faisceau.visible = false; for (const b of T3.bouts) b.visible = false; rendreL(R.lum); R.lum = null; p2Note('rayonFin', { soin: Math.round(R.soin) }); } }
    else R.force = Math.min(1, R.force + dt * 3);
    if (T3.rayon) {
      const ax = R.L.x, ay = R.L.y, bx = ARM.x - ax, by = ARM.y - ay, u = clamp(((h.x - ax) * bx + (h.y - ay) * by) / (bx * bx + by * by), 0, 1), d = Math.hypot(h.x - (ax + bx * u), h.y - (ay + by * u));
      const coupeAvant = R.coupe; R.coupe = !R.fin && h.terre <= 0 && d < C.demi; R.u = R.coupe ? u : 1; if (R.coupe && !coupeAvant && actif) son('rayonCoupe');
      if (R.coupe && !coupeAvant) { mot('× 2', '#ffe27a', h.x, h.y, 2.7, 1.3); son('orbePrise'); }   // (18 h 36 : on entre dans le rayon — les sorts font deux fois plus mal)
      if (actif) {
        if (R.coupe) { R.tic += dt; if (R.tic >= 1) { R.tic -= 1; blesser(C.brule, 'tic'); } }   // (R) 15 par seconde ; ça ne coupe pas les sorts
        else if (P2.phase === 'combat') { const taux = C.soigne[0] + (C.soigne[1] - C.soigne[0]) * clamp((R.t - C.grace) / C.dure, 0, 1), s = taux * dt; armure.soinPlus = (armure.soinPlus || 0) + s; R.soin += s; }
      }
      if (!R.fin && R.t >= C.grace + C.dure) finRayon();
      if (OR.aura && !(OR.bonus > 0)) { const vu = R.coupe ? 1 : 0, c = ORBE.coul[R.q]; R.aura = (R.aura || 0) + (vu - (R.aura || 0)) * Math.min(1, dt * 8);   // (l'aura du « × 2 », comme le trop-plein d'une orbe)
        OR.aura.material.color.setHex(c); OR.aura.position.copy(G(h.x, h.y, 0.03)); OR.aura.rotation.z += dt * 2.2; const k = 2.3 + 0.2 * Math.sin(t * 5); OR.aura.scale.set(k, k, 1); OR.aura.material.opacity = 0.85 * R.aura;
        OR.auraH.material.color.setHex(c); OR.auraH.position.copy(G(h.x, h.y, 1.0)); OR.auraH.material.opacity = (0.3 + 0.08 * Math.sin(t * 7)) * R.aura; }
      // son dessin : un ruban de la lanterne à Grosbec (ou au héros qui le coupe) ; fin et tremblant pendant le répit, large ensuite
      // (Romain, 6 déc., 14 h 05 : « on le voit pas forcément […] faut que ça soit un peu plus clair, il faut vraiment qu'on le voie ») : presque deux fois plus large,
      //  bien visible dès le répit ; et sur Grosbec, tant que le laser le soigne : une lumière verte sur l'armure, des étincelles vertes qui montent (et les « + », avec sa vie)
      const large = (actif ? 1.15 + 0.2 * Math.sin(t * 11) : 0.36 + 0.1 * Math.sin(t * 23)) * R.force, bat = actif ? 0.9 + 0.1 * Math.sin(t * 9) : 0.6 + 0.25 * Math.sin(t * 17);
      const soigne = actif && !R.coupe && P2.phase === 'combat';
      if (soigne) { if (!R.lum) R.lum = prendre(0x6dff9a, 0, 11); if (R.lum) { R.lum.position.copy(G(ARM.x, ARM.y + 1.6, ARM.z + 2.2)); R.lum.intensity = 26 + 10 * Math.sin(t * 8); }
        if (Math.random() < dt * 16) etinc(ARM.x + (Math.random() - 0.5) * 2.4, ARM.y + 0.5, ARM.z + 0.3 + Math.random() * 2.8, 0, 0, 1.2 + Math.random() * 1.4, 0.7 + Math.random() * 0.5, 0.22, C_VERT, 0); }
      else if (R.lum) { rendreL(R.lum); R.lum = null; }
      { const cote = R.fin ? '' : (R.q === 'or' ? 'g' : 'd') + (actif ? (R.coupe ? ' coupe' : ' actif') : '');   // (le bord de l'écran, du côté d'où il vient)
        if (cote !== T3.coteVu) { T3.coteVu = cote; const e = $$('cote'); if (e) { e.style.setProperty('--c', R.q === 'or' ? '#ffc94a' : '#ff4a2e'); e.className = cote; } } }
      _ra.copy(G(R.L.x, R.L.y, R.L.z - 0.1)).applyMatrix4(monde.matrixWorld);
      if (R.coupe) _rb.copy(G(h.x, h.y, 1.25 + corps.position.z)).applyMatrix4(monde.matrixWorld); else { const os = armure.m.getObjectByName('Spine02') || armure.m.getObjectByName('Spine01'); if (os) os.getWorldPosition(_rb); else _rb.copy(G(ARM.x, ARM.y, ARM.z + 2)).applyMatrix4(monde.matrixWorld); }
      poserRuban(T3.faisceau, _ra, _rb, large, bat * R.force, t);
      T3.bouts[0].visible = T3.bouts[1].visible = true; T3.bouts[0].position.copy(_ra); T3.bouts[1].position.copy(_rb);
      const kb = (actif ? 2.5 : 1.2) * (0.9 + 0.2 * Math.sin(t * 13)); T3.bouts[0].scale.setScalar(kb); T3.bouts[1].scale.setScalar(kb * (R.coupe ? 1.5 : 1.1)); T3.bouts[0].material.opacity = T3.bouts[1].material.opacity = 0.8 * R.force;
      U.ry.value.set(R.L.x, R.L.y, R.force * (actif ? 1 : 0.45), R.q === 'rouge' ? 1 : 0); U.ryU.value = R.u;
      if (R.coupe && actif && Math.random() < dt * 14) { const sp = sprite(T_LUEUR[R.q], 0.2, true), a = Math.random() * 6.283; sp.position.copy(G(h.x + Math.cos(a) * 0.3, h.y, 1.1 + Math.random() * 0.5)); monde.add(sp); eclats.push({ sp, vx: Math.cos(a) * 1.5, vy: 0, vz: 1 + Math.random() * 2, vie: 0.35 + Math.random() * 0.3, t: 0, s0: 0.22 }); }
    }
  }
  // la coque
  const Q = T3.coque, S = T3.sphere;
  if (Q && S) {
    const m = S.material.uniforms, K = P2R.coque; m.temps.value = t; Q.coup = Math.max(0, Q.coup - dt * 4);
    if (Q.fin < 0) {
      const avant = Q.t < 0; Q.t += dt; const an = Q.t < 0 ? 1 + Q.t / K.annonce : 1, u = clamp(Q.t / K.dure, 0, 1), bat = Math.sin(t * (4 + 20 * u * u)), tard = clamp((u - 0.75) / 0.25, 0, 1);
      if (avant && Q.t >= 0) { fen.bouge = Math.max(fen.bouge, 0.6); Q.coup = 1; son('coque'); sonNappe('coque', 'coqueMonte', { depart: 0, montee: 0.15 });   /* (midi : « un power-up du début jusqu'à la fin ») */   // (son pied frappe : elle jaillit)
        for (let i = 0; i < 30; i++) { const a = Math.random() * 6.283; etinc(ARM.x + Math.cos(a) * 1.6, ARM.y + 0.4, ARM.z + 0.2, Math.cos(a) * 3.5, 0.6, 2 + Math.random() * 4, 0.5 + Math.random() * 0.4, 0.22, i % 2 ? C_OR : C_FEU, 7); } }
      if (Q.t < 0 && Math.random() < dt * 34) { const a = Math.random() * 6.283; etinc(ARM.x + Math.cos(a) * 2.3, ARM.y + 0.4, ARM.z + 0.1, -Math.cos(a) * 2.2, 0, 1.6 + Math.random() * 2, 0.5, 0.18, C_OR, 0); }   // (l'annonce : l'énergie monte de ses pieds)
      S.visible = true; const k = Q.t < 0 ? 0.5 + 0.7 * an * an : (2.4 + 1.7 * u) * Math.min(1, 0.5 + Q.t / 0.36) * (1 + (0.02 + 0.05 * u) * bat); S.scale.set(k, k, k * 1.12);
      m.force.value = (Q.t < 0 ? 0.5 * an : 0.6 + 0.85 * u) * (0.65 + 0.35 * Q.pv / K.pv) * (1 + 0.12 * u * bat);
      m.jauge.value = Q.t < 0 ? 0 : u; m.fente.value = 1 - clamp(Q.pv / K.pv, 0, 1);
      if (Q.t >= 0) { const p0 = Math.floor(Q.ph); Q.ph += dt * (1.1 + 3.6 * u * u); if (Math.floor(Q.ph) !== p0) son('coqueBat', { u }); }   // (son cœur : un battement sourd, de plus en plus rapide)
      m.c1.value.setHex(0xffa52e).lerp(_cCoque1, u); m.c2.value.setHex(0xffe6a0).lerp(_cCoque2, u);   // (de l'or au rouge)
      if (tard > 0) {   // (les 2 dernières secondes : des éclairs blancs, des étincelles, la place tremble)
        Q.coup = Math.max(Q.coup, 0.45 * tard * (0.5 + 0.5 * bat)); fen.bouge = Math.max(fen.bouge, 0.1 + 0.22 * tard);
        if (Math.random() < dt * 40 * tard) { const a = Math.random() * 6.283, b = Math.random() * 2 - 0.6, r = k * 0.95; etinc(ARM.x + Math.cos(a) * r, ARM.y + 0.3, ARM.z + 1.85 + b * r * 0.6, Math.cos(a) * 3, 0.5, b * 3, 0.4 + Math.random() * 0.3, 0.2, Math.random() < 0.5 ? C_ROUGE : C_BLANC, 5); } }
      niveau = Math.max(niveau, 0.5 + 0.5 * u);
      if (Q.t >= P2R.coque.dure) {   // trop tard : elle explose dans toute la place
        finCoque(false); Q.boum = true; fen.bouge = Math.max(fen.bouge, 1); son('coqueExplose'); p2Eclair(0.75); p2Note('coqueExplose');
        for (let i = 0; i < 70; i++) { const a = Math.random() * 6.283, v = 5 + Math.random() * 9; etinc(ARM.x, ARM.y + 0.5, ARM.z + 1.9, Math.cos(a) * v, 2 + Math.random() * 9, (Math.random() - 0.3) * 6, 0.6 + Math.random() * 0.6, 0.26, i % 3 ? C_ROUGE : C_BLANC, 6); }
        if (h.terre <= 0) { projeter(); blesser(60); }
      }
    } else {
      m.jauge.value = Q.boum ? 1 : m.jauge.value;
      Q.fin += dt; const u = Q.fin / (Q.boum ? 0.5 : 0.3); if (u >= 1) { T3.coque = null; S.visible = false; }
      else { const k = S.scale.x * (1 + dt * (Q.boum ? 9 : Q.cassee ? 2 : -3)); S.scale.set(k, k, k * 1.12); m.force.value *= Math.max(0, 1 - dt * (Q.boum ? 4 : 8)); if (Q.cassee) Q.coup = 1 - u; }
    }
    m.coup.value = Q.coup;
  } else if (S && S.visible) S.visible = false;
  if (!T3.rayon && T3.coteVu) { T3.coteVu = ''; const e = $$('cote'); if (e) e.className = ''; }
  // la danse des anneaux
  const Z = T3.danse, DZ = P2R.danse;
  if (!Z) sonNappeFin('musique', 1.2, true);
  if (Z) {
    const T = DZ.dure / DZ.motif.length; Z.t += dt; Z.st += dt;
    niveau = Math.max(niveau, 0.85 + 0.3 * (Z.explose ? 0 : doux(Z.st / (T * DZ.alerte))) + 0.3 * Z.flash);   // (le sort dans sa main levée : il enfle avant chaque explosion, éclate avec elle)
    if (mainDanse() && (Z.braise = (Z.braise || 0) - dt) <= 0) { Z.braise = DANSE_MAIN.braise; for (let i = 0; i < 2; i++) { const a = Math.random() * 6.283, v = 0.3 + Math.random() * 0.7; etinc(_dm.x, _dm.y, _dm.z, Math.cos(a) * v, Math.sin(a) * v * 0.6, 1.2 + Math.random() * 1.6, 0.5 + Math.random() * 0.4, 0.12 + Math.random() * 0.06, i ? C_OR : C_FEU, 1.5); } }   // (des braises montent de sa main)
    if (!Z.explose && Z.st >= T * DZ.alerte) {
      Z.explose = true; Z.flash = 1; fen.bouge = Math.max(fen.bouge, 0.5); son('anneaux'); p2Note('anneauxBoum', { sur: DZ.motif[Z.k] });
      if (mainDanse()) for (let i = 0; i < 22; i++) { const a = Math.random() * 6.283, v = 1.6 + Math.random() * 3; etinc(_dm.x, _dm.y, _dm.z, Math.cos(a) * v, Math.sin(a) * v * 0.6, 0.5 + Math.random() * 3.5, 0.35 + Math.random() * 0.35, 0.16 + Math.random() * 0.08, i % 3 ? C_FEU : C_OR, 6); }   // (sa main éclate avec les anneaux)
      // (Romain, 6 déc., 14 h 09 : « j'aimerais bien que tu rajoutes des effets de particules un petit peu quand ça explose, par-dessus les effets que tu as déjà faits.
      //  Mais que ça soit pas trop lourd pour le téléphone. ») : 120 étincelles jaillissent des anneaux qui explosent (pas de l'anneau sûr), dans l'objet commun : un seul dessin
      for (let i = 0, n = 0; i < 500 && n < 120; i++) { const x = 0.6 + Math.random() * 20.3, y = 1.1 + Math.random() * 17.8; if (anneauDe(x, y) === DZ.motif[Z.k] || caseDe(GR.libre, x, y) !== 1 || dansCrevasse(x, y, 0)) continue; n++;
        etinc(x, y, 0.1, (Math.random() - 0.5) * 1.3, (Math.random() - 0.5) * 1.3, 3 + Math.random() * 6.5, 0.6 + Math.random() * 0.6, 0.24 + Math.random() * 0.18, n % 3 ? C_FEU : n % 2 ? C_OR : C_BLANC, 8); }
      if (h.terre <= 0 && anneauDe(h.x, h.y) !== DZ.motif[Z.k]) { blesser(DZ.degat); p2Note('touche', { q: 'anneaux' }); }
    }
    Z.flash = Math.max(0, Z.flash - dt * 3.2);
    U.an.value.z = DZ.motif[Z.k]; U.an.value.w = Z.explose ? Math.max(0.15, 1 - (Z.st - T * DZ.alerte) / (T * (1 - DZ.alerte)) * 0.85) * 0.5 : 0.25 + 0.75 * doux(Z.st / (T * DZ.alerte)); U.anF.value = Z.flash;
    if (Z.st >= T) { Z.k++; Z.st = 0; Z.explose = false; if (Z.k >= DZ.motif.length) { T3.danse = null; T3.danseMain = false; P2.prochaine = 1.5; p2Note('danseFin'); } }   // (sa main redescend d'elle-même : le geste est réglé sur la danse)
  } else if (U.an.value.w + U.anF.value > 0) { U.an.value.w = Math.max(0, U.an.value.w - dt * 3); U.anF.value = Math.max(0, U.anF.value - dt * 4); }
  T3.niveau += ((P2.actif && P2.tiers === 3 && P2.phase === 'combat' ? Math.max(niveau, 0.12) : 0) - T3.niveau) * Math.min(1, dt * 6);   // (sa main d'énergie)
}

/* ---------- le chef d'orchestre ---------- */
function avancerCombat(dt, t) {
  preparerCombat();
  if (window.__intent && !P2.actif) { const I = window.__intent; window.__intent = null; if (I.vie) P2.reg.vie = I.vie; if (I.pisteur !== undefined) P2.reg.pisteur = I.pisteur; if (I.tiers > 0) ouvrirDepart(I.tiers, true); p2Ecrans(); }   // (8 déc. : une page neuve ouvre l'écran de départ — le combat part au GO)
  avancerDepart();   // (tiers 0 : la page d'essai du Barde, sans combat — « ✕ Arrêter »)
  if (P2.pretObj) avancerTiers3(dt, t);
  p2Dessins(dt, t);
  if (!P2.actif || P2.fini || P2.attente) return;   // (attente : lancé derrière l'écran « 3, 2, 1… GO ! », retenu jusqu'au toucher — partirCombat)
  P2.t += dt; P2.hor = window.__pilote ? P2.hor + dt : (performance.now() - P2.go) / 1000;   // (l'heure commune ; en essai piloté, elle suit le jeu)
  if (P2.phase === 'combat' || P2.phase === 'bulle') {
    p2Partition();
    if (P2.phase === 'combat' && armure.vie <= 0) entrerBulle();
    if (P2.symbole && !P2.cri) { P2.pisteurT -= dt; if (P2.pisteurT <= 0) pisteurCrie(); }   // (le Pisteur crie le code quand il l'a : sous la bulle, ou pendant le combat qui a repris)
    if (P2.phase === 'bulle') { P2.bulleT += dt; reparer(dt); if (P2.bulleT >= P2R.repare.dure && !P2.code.ouvert) revenirApresReparation(); }
    const combat = P2.phase === 'combat', occupe = vg.t >= 0 || !!T3.danse;   // (la vague et la danse prennent toute la place : le tirage attend)
    if (P2.vagueAvant && vg.t < 0) P2.prochaine = Math.min(P2.prochaine, 0.3);   // (R) à peine les flammes éteintes, la suite arrive
    P2.vagueAvant = vg.t >= 0;
    const ecrites = !!(P2.part && P2.part.attaques) && !window.__p2Force && !window.__p2Tirage;   // (v2 : les attaques écrites ; __p2Force / __p2Tirage : les anciens essais)
    if (combat && ecrites) p2Ecrites(occupe);   // (sous la bulle : plus aucune attaque — celles de la partition passent)
    else if (combat && !occupe) { P2.prochaine -= dt; if (P2.prochaine <= 0) P2.prochaine = p2Tirer() ? p2Intervalle() : 0.25; }   // (sous la bulle : plus aucune attaque)
    if (combat && P2.tiers === 3 && !T3.danse && !ecrites) {   // le troisième tiers : chaque chose à son heure (les horloges s'arrêtent sous la bulle)
      T3.tR -= dt; T3.tC -= dt; T3.tD -= dt;
      if (!P2.part && T3.tD <= 0) { lancerDanse(); T3.tD = P2R.danse.tous; }   // (sans partition seulement : sinon, la danse vient de la partition)
      else {
        if (T3.tR <= 0) { if (P2.phase === 'combat' && !T3.rayon && h.terre <= 0) lancerRayon(); T3.tR = P2R.rayon.tous - 2 + Math.random() * 4; }
        if (T3.tC <= 0) { if (P2.phase === 'combat' && !T3.coque) lancerCoque(); const K = P2R.coque.tous; T3.tC = K[0] + Math.random() * (K[1] - K[0]); }
      }
    }
  } else if (P2.phase === 'transfo') {   // entre deux tiers : ce qui était lancé finit, puis le tiers suivant
    P2.transfoT += dt; const libreDeTout = vg.t < 0 && vg.tc < 0 && CP.t < 0 && !ZN.q, tard = P2.transfoT > 14;
    if (P2.tiers === 1) { if ((P2.transfoT >= P2R.transfo && libreDeTout) || tard) tiersSuivant(); }
    else {   // vers le troisième : les cristaux se brisent ; il lève les deux mains et fend la place (les crevasses de Romain)
      if (P2.transfoPas === 0 && (libreDeTout || tard)) { P2.transfoPas = 1; P2.tPas = 0; briserCristaux();
        if (armure.sort) { armure.retourDe = armure.sort; armure.sort.reset().setEffectiveWeight(1).fadeIn(0.35).play(); armure.attente.fadeOut(0.35); armure.retour = armure.sort.getClip().duration / armure.sort.timeScale - 0.45; } }
      else if (P2.transfoPas === 1) { P2.tPas += dt; if (P2.tPas >= SORT.haut) { P2.transfoPas = 2; P2.tPas = 0; if (!crev.ouvert) fissurer(); } }
      else if (P2.transfoPas === 2) { P2.tPas += dt; if ((P2.tPas >= 1.6 && !vg.actifs.length) || P2.tPas > 6) tiersSuivant(); }
    }
  } else if (P2.phase === 'explose') {   // la fin : l'armure est détruite
    const av = P2.transfoT; P2.transfoT += dt; const T = P2.transfoT; if (av === 0) sonVoix('fin');
    fen.bouge = Math.max(fen.bouge, 0.35 + 0.5 * Math.min(1, T / 1.6));
    if (Math.random() < dt * 14) { const sp = sprite(T_LUEUR[Math.random() < 0.5 ? 'feu' : 'or'], 0.4, true); sp.material.depthTest = false; sp.renderOrder = 8; sp.position.copy(G(ARM.x + (Math.random() - 0.5) * 2, ARM.y + 0.4, ARM.z + 0.6 + Math.random() * 3)); monde.add(sp); eclats.push({ sp, vx: (Math.random() - 0.5) * 3, vy: 0, vz: 1 + Math.random() * 3, vie: 0.5 + Math.random() * 0.4, t: 0, s0: 0.5 }); }
    /* (Romain, 8 déc., 19 h 52 : « à la fin quand on a réussi la phase 2, il faut rajouter à Grosbec […] des explosions de l'armure. Et là,
       au moment où il y a les explosions de l'armure, paf, on passe à la cinématique instantanément ») Trois explosions sur l'armure
       (0,3 s, 0,75 s, 1,15 s : une gerbe de feu et d'or, une lumière, un grand boum, l'écran qui bouge), puis la grosse (1,5 s) : là,
       P2.coupe — l'interface finale de l'enquête 10 passe aussitôt à sa cinématique, qui commence elle aussi sur des explosions. */
    for (const [k, tk] of [[0, 0.3], [1, 0.75], [2, 1.15], [3, 1.5]]) if (av < tk && T >= tk) {
      const grosse = k === 3, ex = ARM.x + (k === 3 ? 0 : (k - 1) * 0.9), ey = ARM.y + 0.3, ez = ARM.z + (grosse ? 2.2 : 1.4 + k * 0.6);
      for (let i = 0; i < (grosse ? 90 : 40); i++) { const a = Math.random() * 6.283, v = (grosse ? 4 : 2.5) + Math.random() * 5; etinc(ex, ey, ez, Math.cos(a) * v, Math.sin(a) * v * 0.6, (Math.random() - 0.2) * v, 0.5 + Math.random() * 0.6, grosse ? 0.2 : 0.15, Math.random() < 0.5 ? C_FEU : C_OR, 4); }
      const l = prendre(0xffa040, grosse ? 120 : 70, grosse ? 30 : 16); if (l) { l.position.copy(G(ex, ey, ez)); eclats.push({ lum: l, t: 0, vie: grosse ? 0.9 : 0.5, I: grosse ? 120 : 70 }); }
      son('coupBoum', { pan: (ex - ARM.x) * 0.2 }); fen.bouge = Math.max(fen.bouge, grosse ? 1 : 0.7); if (grosse) { p2Eclair(0.8); P2.coupe = true; p2Note('coupe'); }
    }
    if (av < 1.7 && T >= 1.7) { p2Eclair(1); son('fin'); sonArmureTombe(true); armure.m.visible = false; const l = prendre(0xffd080, 90, 30); if (l) { l.position.copy(G(ARM.x, ARM.y + 1, ARM.z + 2)); eclats.push({ lum: l, t: 0, vie: 1.2, I: 90 }); } }
    if (T >= P2R.explose) { P2.phase = 'fin'; P2.fini = true; P2.stats.total = P2.t; son('victoire'); p2Note('fini'); p2Ecrans(); }
  }
}

/* ---------- ce qu'on voit du combat : la bulle sur lui, le halo de celui qui se relève, les écrans ---------- */
const $$ = id => document.getElementById(id);
function p2Eclair(f) { const v = $$('eclair'); if (!v) return; v.style.transition = 'none'; v.style.opacity = String(f); requestAnimationFrame(() => { v.style.transition = 'opacity .7s'; v.style.opacity = '0'; }); }
function p2Dessins(dt, t) {
  if (!P2.pretObj) return;
  const S = P2.sphere, m = S.material.uniforms, veut = (P2.actif && (P2.phase === 'bulle' || P2.phase === 'amis')) || P2.essaiBulle > 0 ? 1 : 0;
  if (P2.essaiBulle > 0) { P2.essaiBulle -= dt; P2.essaiRep -= dt; if (P2.essaiRep <= 0 && P2.essaiBulle > 0.8) { P2.essaiRep = 2; armure.soinCote = -(armure.soinCote || 1); son('repare', { pan: armure.soinCote * 0.3 }); } if (P2.essaiBulle <= 0) sonVoix('neuf'); }
  P2.ting = Math.max(0, P2.ting - dt * 4); m.coup.value = P2.ting; m.temps.value = t;
  m.force.value += (veut * 0.8 - m.force.value) * Math.min(1, dt * 5); S.visible = m.force.value > 0.01; const k = 3.3 * (1 + 0.015 * Math.sin(t * 2.3)); S.scale.set(k, k, k * 1.15);
  // celui qui se relève : un halo doré tant qu'il est intouchable
  const prot = P2.actif && h.protege > 0 && h.terre <= 0 ? Math.min(1, h.protege / 0.6) : 0; P2.halo.material.opacity += (prot * (0.5 + 0.15 * Math.sin(t * 9)) - P2.halo.material.opacity) * Math.min(1, dt * 8); P2.halo.position.copy(G(h.x, h.y + 0.05, 1.0));
  // l'attente, à terre : un rond qui se remplit (pas de chiffres)
  const mo = $$('mort'); if (mo) { const montre = P2.actif && h.terre > 0; if (montre !== p2Dessins.m) { p2Dessins.m = montre; mo.style.display = montre ? 'flex' : 'none'; } if (montre) mo.style.setProperty('--r', (1 - h.terre / (h.terre0 || 10)).toFixed(3)); }
}
function p2Ecrans() {   // (les écrans ne bougent qu'aux événements)
  const set = (id, vu, disp) => { const e = $$(id); if (e) e.style.display = vu ? (disp || 'flex') : 'none'; return e; };
  const attend = P2.actif && !!P2.symbole && (P2.phase === 'bulle' || P2.phase === 'combat'), bulle = attend, code = P2.code.ouvert;   // (le symbole, le cri du Pisteur, le bouton du code : sous la bulle, et pendant le combat qui a repris)
  const pips = $$('tiers'); if (pips) [...pips.children].forEach((e, i) => { e.className = !P2.actif ? '' : i + 1 < P2.tiers || P2.fini || (i + 1 === P2.tiers && P2.phase !== 'combat' && P2.phase !== 'bulle') ? 'fait' : i + 1 === P2.tiers ? 'la' : ''; });
  const s = set('symb', bulle && !P2.cri && !code); if (s) s.firstElementChild.textContent = P2.symbole || '';
  const c = set('cri', bulle && !!P2.cri && !code); if (c) c.firstElementChild.textContent = P2.cri ? '🗡️ ' + P2.cri.join(' ') : '';
  set('bPisteur', bulle && !P2.cri && !(P2.reg.pisteur > 0) && !P2.aQuatre, 'block');
  const bm = $$('bMode'); if (bm) bm.textContent = P2.aQuatre ? '👥 À quatre' : '🧍 Essai seul';
  const b2 = $$('bCode2'); if (b2) b2.hidden = !P2.aQuatre;   // (à quatre : le bouton du code est à côté de son symbole, dès la bulle)
  const k = set('code', code); if (k) { k.querySelector('.cri').textContent = P2.cri ? P2.cri.join(' ') : ''; [...k.querySelectorAll('.cases i')].forEach((e, i) => { e.textContent = P2.code.saisie[i] || ''; }); }
  set('amis', P2.actif && P2.phase === 'amis');
  set('menu', P2.actif && P2.pause);
  const f = set('fin', P2.fini); if (f && P2.fini) { const mn = x => Math.floor(x / 60) + ':' + String(Math.floor(x % 60)).padStart(2, '0'); $$('finT').textContent = '⏱ ' + mn(P2.stats.total || P2.t) + '   ☠ ' + P2.stats.morts + '   ' + P2.stats.tiers.map((T, i) => '①②③'[3 - P2.stats.tiers.length + i] + ' ' + mn((T.code || P2.t) - T.debut)).join('  '); }
  const so = $$('mSon'); if (so) so.textContent = SONS.actif ? '🔊 Son : oui' : '🔇 Son : non';
  const v = $$('mVie'); if (v) v.textContent = 'Vie : ' + P2.reg.vie; const pi = $$('mPisteur'); if (pi) pi.textContent = 'Pisteur : ' + (P2.reg.pisteur > 0 ? P2.reg.pisteur + ' s' : 'bouton');
}
if (NUIT && !PIST && !COMBAT && $$('bCombat')) {
  const clic = (id, f) => { const e = $$(id); if (e) e.addEventListener('click', ev => { ev.preventDefault(); f(ev); }); };
  clic('bCombat', () => { if (window.__pilote && !window.__avecDepart) demarrerCombat(1); else ouvrirDepart(1); });   // (8 déc. : l'écran de départ ; les essais pilotés d'avant partent tout de suite)
  clic('dGo', () => lancerDepart()); clic('dLire', () => lireDepart());
  clic('bMode', () => { P2.aQuatre = !P2.aQuatre; try { localStorage.setItem('brumeval_p2_aquatre', P2.aQuatre ? '1' : '0'); } catch (_) {} p2Ecrans(); });
  clic('aGo', () => partirGo()); clic('aLire', () => lireAmis());
  clic('bPause', () => { if (!P2.actif || P2.fini) return; P2.pause = true; p2Ecrans(); });
  clic('mReprendre', () => { P2.pause = false; avant = performance.now(); p2Ecrans(); });
  clic('mArret', () => arreterCombat());
  clic('mVie', () => { P2.reg.vie = P2.reg.vie === 1000 ? 400 : 1000; p2Ecrans(); });
  clic('mSon', () => { sonInit(); sonRegler(!SONS.actif); p2Ecrans(); });
  clic('mPisteur', () => { const L = [15, 30, 60, 0]; P2.reg.pisteur = L[(L.indexOf(P2.reg.pisteur) + 1) % L.length]; p2Ecrans(); });
  document.querySelectorAll('#menu [data-t]').forEach(b => b.addEventListener('click', ev => { ev.preventDefault(); p2Recharger(+b.dataset.t); }));
  clic('bCode', () => ouvrirCode()); clic('bCode2', () => ouvrirCode()); clic('bPisteur', () => pisteurCrie()); clic('cEfface', () => effacerCode()); clic('cFerme', () => fermerCode()); clic('fRejouer', () => p2Recharger(1));
  const T = document.querySelector('#code .touches'); if (T) for (const sy of SYMS) { const b = document.createElement('button'); b.textContent = sy; b.addEventListener('click', ev => { ev.preventDefault(); taperCode(sy); }); T.appendChild(b); }
}
function boucle(maint) {
  if (!COMBAT) requestAnimationFrame(boucle);   // (le combat appelle window.V3TICK à chaque image, après ses règles)
  const dt = Math.min(0.05, (maint - avant) / 1000); avant = maint;
  nImg++; if (maint - t0 > 1000) { ips = Math.round(nImg * 1000 / (maint - t0)); nImg = 0; t0 = maint; regler(); $('ips').textContent = ips + (QUAL.pr < QUAL.max ? ' · ' + QUAL.pr.toFixed(2).replace(/0$/, '') : '') + (QUAL.ombres < 1024 ? ' · o' : ''); }
  if (!window.__pilote && demarre && !P2.pause) { const k = p2Lent(dt); tSim += dt * k; etape(dt * k, tSim); }
  if (DEP.ouvert && NUIT && !PIST && !COMBAT) avancerDepart();   // (k : le ralenti pendant qu'on tape le code)
  if (coupDevant) coupDevant.visible = fondMat.uniforms.coup.value > 0.001;
  if (DEP.ouvert && !DEP.pret && (nImg % 6)) return;   // (8 déc. : pendant le chargement, derrière l'écran de départ, une image sur six — la tablette garde ses forces pour charger les sons et les films)
  rendu.render(scene, cam); garderProgrammes();
}
function avancer(sec) { for (let k = 0; k < Math.round(sec * 60); k++) { tSim += 1 / 60; etape(1 / 60, tSim); } }   // (pour les essais : le temps du jeu pas à pas)
function etape(dt, t) {
  /* déplacer le héros */
  let mx = joy.mx, my = joy.my; const kx = (touches.arrowright || touches.d ? 1 : 0) - (touches.arrowleft || touches.q || touches.a ? 1 : 0), ky = (touches.arrowdown || touches.s ? 1 : 0) - (touches.arrowup || touches.z || touches.w ? 1 : 0);
  if (kx || ky) { const n = Math.hypot(kx, ky), lent = touches.shift ? 0.25 : 1; mx = kx / n * lent; my = ky / n * lent; }
  if (h.terre > 0 || h.etourdi > 0 || (P2.actif && (P2.code.ouvert || P2.fini))) { mx = 0; my = 0; }   // (à terre, ou devant la fenêtre du code : il ne bouge plus)
  if (h.sort && Math.hypot(mx, my) > 0.15) annulerSort();   // pousser le pouce pendant le sort le coupe : il range son luth en courant
  const bouge = !h.sort && Math.hypot(mx, my) > 0.15;
  h.sautR = Math.max(0, (h.sautR || 0) - dt); h.mx = mx; h.my = my;
  if (h.proj && !COMBAT) avancerProj(dt);   // (projeté : on ne le dirige plus jusqu'à ce qu'il se relève)
  else if (COMBAT) { if (window.COMBAT.piloter) window.COMBAT.piloter(dt, t); }   // (le combat : le héros suit les règles du jeu, window.JEU.P)
  else if (PIST && h.coup) { loco.v = Math.max(0, loco.v - 20 * dt); if (loco.v < 0.05) loco.allure = h.ombre ? 'guet' : 'garde'; }   // (il frappe sur place)
  else if (!h.saut || !avancerSaut(dt)) avancerHeros(dt, mx, my);   // (en l'air, c'est le saut qui le fait avancer ; dès qu'il touche le sol, le pouce reprend la main)
  h.tl += dt; if (h.geste !== undefined) h.geste += dt;
  if (h.luth === 'sort' && h.tl >= 0.85) { h.luth = 'main'; h.tl = 0; }
  if (h.luth === 'range' && h.tl >= 0.8) { h.luth = 'dos'; h.tl = 0; }
  if (!h.sort && sortSuivant) { const q = sortSuivant; sortSuivant = null; marquerSuivant(); lancer(q); }   // (le sort qui attendait part dès que l'autre est parti ; s'il ne peut pas partir — en l'air, sonné —, il est oublié)
  if (h.sort) {
    h.sortT += dt; if (h.sort !== 'soin') h.a = window.__face !== undefined && window.__face !== false ? (typeof window.__face === 'number' ? window.__face : Math.PI / 2) : Math.atan2(ARM.y - h.y, ARM.x - h.x);
    const joue = h.luth === 'main' || (h.luth === 'sort' && h.tl > 0.6);
    if (joue && LUTH) {   // il gratte : des petites notes, et une lueur qui monte dans le luth
      h.petite = (h.petite || 0) - dt; if (h.petite <= 0) { petiteNote(h.sort); h.petite = h.sort === 'soin' ? 0.16 : 0.22; }
      if (!lumCharge) lumCharge = prendre(SORTS[h.sort].charge, 0, 2.5);
      if (lumCharge) { const d = bouchePosJeu(0.3); lumCharge.position.copy(G(d.x, d.y, d.z)); lumCharge.intensity = 16 * doux(h.sortT / h.sortD); }   // (6 déc. : 9 → 16, « on n'a aucun indicateur »)
    }
    if (MAGE) { const k = doux(h.sortT / h.sortD), d = chargeMage(dt, h.sort, k); if (!lumCharge) lumCharge = prendre(SORTS[h.sort].charge, 0, 2.5); if (lumCharge) { lumCharge.position.copy(G(d.x, d.y, d.z)); lumCharge.intensity = 16 * k; } }
    if (h.sortT >= h.sortD) { if (MAGE) finChargeMage(); if (h.sort === 'soin') soigner(); else { const tir = partir(h.sort, LUTH ? bouchePosJeu() : MAGE ? mainPosJeu() : null); if (NUIT && tir) tir.vol = sonVol({ q: h.sort }); }   /* (9 déc., Romain : « en fonction du trajet, il faut couper le son. Si le trajet est long, le son il est long. Si le trajet est court, le son il est court » : le son du vol part avec le sort, et s'arrête quand il arrive — avancerTirs, sonVolFin) */ LANCE.issue = 'parti'; if (NUIT) son('part', { q: h.sort }); h.dernier = h.sort; h.sort = null; h.garde = 0.9; h.geste = 0; h.eclair = false; rendreL(lumCharge); lumCharge = null; }
  } else {
    if (h.luth === 'main') { h.garde -= dt; if (bouge || h.garde <= 0) { h.luth = 'range'; h.tl = 0; } }

  }
  majLance(dt, t);
  /* le Barde tourne doucement vers où il va */
  if (h.derap) {   // le dérapage : le corps pivote vite, penché vers où il repart, puis se redresse
    const D = h.derap; D.t += dt; const u = Math.min(1, D.t / 0.22), e = 1 - Math.pow(1 - u, 3);
    barde.rotation.z = D.rz0 + D.da * e;
    const pen = 0.38 * Math.sin(Math.min(1, D.t / 0.3) * Math.PI), dw = new THREE.Vector3(Math.cos(D.a1), -Math.sin(D.a1), 0);
    incline.quaternion.setFromAxisAngle(new THREE.Vector3(0, 0, 1).cross(dw).normalize(), pen);
    if (D.t >= 0.3) { h.derap = null; incline.quaternion.identity(); }
  } else { const cible = Math.PI / 2 - h.a; let da = cible - barde.rotation.z; da = Math.atan2(Math.sin(da), Math.cos(da)); barde.rotation.z += da * Math.min(1, dt * (h.saut || h.coup ? 30 : 12)); }
  incline.position.copy(G(h.x, h.y, solZ(h.x, h.y)));
  if ((P2.actif && h.terre > 0) || h.etourdi > 0 || h.couche > 0) {   // (mort : il reste couché sur le dos ses 10 s, puis se relève ; sonné par un rocher : pareil, le temps de reprendre ses esprits)
    h.couche = clamp((h.couche || 0) + ((h.terre > 0 && !h.proj) || h.etourdi > 0.35 ? dt / 0.3 : -dt / 0.35), 0, 1);
    if (h.couche > 0) incline.quaternion.setFromAxisAngle(_vCouche.set(Math.sin(h.a), Math.cos(h.a), 0), -1.45 * doux(h.couche)); else incline.quaternion.identity();   // (à la renverse)
  }
  const r = h.sautR / SAUT.recharge; if (r !== etape.r) { etape.r = r; $('bSaut').style.setProperty('--r', r.toFixed(3)); }
  if (melangeur) { locomotion(dt); melangeur.update(dt); }
  if (NUIT) avancerArmure(dt, t);
  redresser();
  barde.updateMatrixWorld(true); animerLuth(dt, t);
  if (NUIT) { avancerCrevasses(dt, t); avancerVague(dt, t); avancerBris(dt); avancerPoing(dt); avancerReparateurs(dt); avancerTiers2(dt, t); avancerCombat(dt, t); avancerForme(dt, t); }
  avancerTirs(dt); avancerEclats(dt); avancerEtincelles(dt); avancerNotes(dt); avancerEclairs(dt); avancerPoussiere(dt); avancerGouttes(dt); avancerSoins(dt); if (PIST) avancerPisteur(dt, t);
  /* les flammes, les lumières qui vacillent */
  for (const f of flammes) { const k = 0.85 + 0.15 * Math.sin(t * 11 + f.b[0] + f.i * 2) + 0.08 * Math.sin(t * 27 + f.i); const w = (0.42 - f.i * 0.09) * k; f.f.scale.set(w, w * 1.6, 1); f.f.position.x = Math.sin(t * 7 + f.i * 2.1) * 0.04 + (f.i - 1) * 0.06; }
  brasiers.forEach((l, i) => { l.intensity = 40 * (0.85 + 0.12 * Math.sin(t * 9 + i * 3) + 0.06 * Math.sin(t * 23 + i)); });
  if (lueurArmure) lueurArmure.intensity = 45 * (0.9 + 0.1 * Math.sin(t * 2.1));
  for (const L of nuit.lanternes) {   // les lanternes vacillent un peu ; leur ombre ne se voit que près d'elles
    const k = 0.9 + 0.07 * Math.sin(t * 9 + L.x) + 0.04 * Math.sin(t * 23 + L.y); L.l.intensity = 70 * k; L.pt.intensity = 18 * k;
    L.l.shadow.intensity = clamp(1.5 - Math.hypot(h.x - L.x, h.y - L.y) / 5, 0, 1);
    L.l.shadow.autoUpdate = false; L.l.shadow.needsUpdate = L.l.shadow.intensity > 0;   // (loin d'elle, son ombre ne se voit pas : on ne la recalcule pas — une image plus légère)
  }
  for (const P of piliers) P.halo.material.opacity = 0.16 + 0.05 * Math.sin(t * 9 + P.x) + 0.03 * Math.sin(t * 21);
  if (PIST && PEINT) majSalleLum(t);
  if (COMBAT && window.COMBAT.apres) window.COMBAT.apres(dt, t);   // (le combat : les golems, les zones rouges sur le sol, ce qui vole)
  if (PIST && PEINT) { avancerSalle(dt, t); cameraSalle(dt); return; }
  if (NUIT) { cameraNuit(dt); return; }
  /* la caméra suit le héros (comme dans le jeu) */
  const hx = px(h.x), hy = py(h.y, 0);
  const cxT = SW <= Ws ? (SW - Ws) / 2 : clamp(hx - Ws / 2, 0, SW - Ws), haut = py(ARM.y, 4.9) - 10;
  let cyT = Math.max(haut - 30, hy + 50 - Hs); cyT = SH <= Hs ? (SH - Hs) / 2 : clamp(cyT, 0, SH - Hs);
  if (!boucle.vu) { camX = cxT; camY = cyT; boucle.vu = 1; } const kc = Math.min(1, dt * 5); camX += (cxT - camX) * kc; camY += (cyT - camY) * kc;
  cadrer(); fondMat.uniforms.fen.value.set(camX / SW, camY / SH, (camX + Ws) / SW, (camY + Hs) / SH);
}
if (COMBAT) window.V3TICK = () => boucle(performance.now()); else requestAnimationFrame(boucle);
function pieds() {   // (pour les essais) les orteils, en coordonnées du jeu
  const r = {}; if (!MOD) return r;
  for (const n of ['LeftToeBase', 'RightToeBase']) { const o = MOD.getObjectByName(n); if (!o) continue; o.updateWorldMatrix(true, false); const v = new THREE.Vector3().setFromMatrixPosition(o.matrixWorld); r[n] = [v.x, -v.y, v.z / ZS]; }
  return r;
}
function piedsModele() { const r = {}; for (const n of ['LeftToeBase', 'Hips']) { const o = MOD.getObjectByName(n); o.updateWorldMatrix(true, false); const v = new THREE.Vector3().setFromMatrixPosition(o.matrixWorld); MOD.worldToLocal(v); r[n] = [v.x, v.y, v.z]; } r.t = actions.marche ? actions.marche.time : 0; r.ts = actions.marche ? actions.marche.getEffectiveTimeScale() : 0; return r; }
function poser(nom, t) {   // (essai) un seul mouvement, à un instant donné
  for (const n in actions) { actions[n].play(); actions[n].setEffectiveWeight(n === nom ? 1 : 0); actions[n].timeScale = 0; }
  actions[nom].time = t; melangeur.update(0); MOD.updateMatrixWorld(true); const r = piedsModele(); for (const n of ['LeftUpLeg', 'LeftLeg', 'Hips']) { const o = MOD.getObjectByName(n); r[n + '_q'] = o.quaternion.toArray(); r[n + '_p'] = o.position.toArray(); } r.pistes = actions[nom].getClip().tracks.slice(0, 6).map(k => k.name); r.nbPistes = actions[nom].getClip().tracks.length; r.duree = actions[nom].getClip().duration; return r;
}
window.__essai = { posesDe, actionsHeros: () => actions, loco, DEP, ouvrirDepart, lancerDepart, partirCombat, filmPret, debloquerFilms, dessinerDepart, p2Ecrans, filmsDuCombat, VID, SONS_PRETS: () => sonsPrets(), PART, p2Partition, THREE, rendu, scene, coupDevant, ROC, lancerRochers, etourdir, sonVoix, sonReaction, partirGo, sonNappe, sonNappeFin, NOMS_VRAIS, etape, QUAL, regler, ETI, etinc, LANCE, cercleSort, ARM, FORME, dansRayon, toucheArmure, SONS, son, sonInit, sonRegler, sonMesure, NOMS_SONS, sonBoucle, sonArret, longueurSaut, SAUT_PLUS, armure, ZN, MAINS, OR, ORBE, HM, T2, RECEP, P2, P2R, T3, SYMS, demarrerCombat, p2Eligibles, p2Tirer, p2Intervalle, entrerBulle, pisteurCrie, ouvrirCode, fermerCode, taperCode, reussirCode, tiersSuivant, lancerDoigts, lancerRayon, lancerCoque, lancerDanse, surDoigt, anneauDe, briserCristaux, p2Calme, blesserArmure, retirerOrbe, finCoque, finRayon, pretAChaud: () => !!(REP.chaud && T2.chaud === 2), garderProgrammes, lancerMain, lancerOrbe, exploserOrbe, impulsionOrbe, oterOrbe, peutMain, peutOrbe, dansZone, distZone, blesser, chocArmure, piliersM: piliers, parleGrosbec, coupDePoing, projeter, dansZoneCoup, REP, lancerReparateurs, casserReparateur, viserAuDoigt, versEcran, get CP() { return CP; }, cam, get fondU() { return fondMat.uniforms; }, get proj() { return h.proj; }, solOmbre, osM: noms => { const r = {}; for (const n of noms) { const o = MOD.getObjectByName(n); if (!o) continue; o.updateWorldMatrix(true, false); const v = new THREE.Vector3().setFromMatrixPosition(o.matrixWorld); MOD.worldToLocal(v); r[n] = [v.x, v.y, v.z]; } return r; }, frapper, basculerOmbre, mq, MURETS, COUPS, sauter, SAUT, get tirs() { return tirs.map(s => ({ x: s.x, y: s.y, z: s.z, q: s.q })); }, ecran: (x, y, z) => { if (NUIT || PEINT) { cam.updateMatrixWorld(); const v = G(x, y, z).project(cam); return { x: (v.x + 1) / 2 * innerWidth, y: (1 - v.y) / 2 * innerHeight }; } return { x: (px(x) - camX) * innerWidth / Ws, y: (py(y, z) - camY) * innerHeight / Hs }; }, fissurer, lancerVague, lancerCristaux, peutCoup, peutVague, peutCristaux, renforts, salle, SJ, fondMat, get vague() { return vg; }, video: () => videoEl ? [videoEl.currentSrc.split('/').pop(), videoEl.readyState, videoEl.paused, videoEl.currentTime] : null, cristaux: () => vg.actifs.map(c => ({ x: c.x, y: c.y, etat: c.etat, tb: c.tb })), arriveFeu, formeAbri, abriEn: (x, y) => abrite(x, y), abrite: () => abrite(h.x, h.y), imgDe, solImg, fen, crev, NJ, libre, dansCrevasse, nuit, piliers, poser, piedsModele, pieds, avancer, taille, joy, loco, h, get ips() { return ips; }, lancer, OS: () => OS, LUTH: () => LUTH, get pret() { return demarre; }, get vue() { return { camX, camY, Ws, Hs, hx: px(h.x), hy: py(h.y) }; } };
/* le combat du Pisteur en 3D (2 décembre) : ce que combat-pisteur-3d/src/rendu3d.js utilise du moteur de l'essai */
if (COMBAT) {
  window.V3 = { ecran: window.__essai.ecran,
    /* où tombe un point du jeu (x, y : la salle) sur l'écran posé autour du héros immobile en (hx, hy) : de 0 à 1 (pour « un golem que le joueur n'a pas sous les yeux ne voit pas ») */
    surEcran: (x, y, hx, hy) => { const c = fenCible(hx, hy), p = imgDe(x, y, 0); return [(p.u - c.x0) / c.Ww, (p.v - c.y0) / c.Hw]; } };
  window.__moteur = { THREE, gl, scene, monde, cam, rendu, G, h, loco, actions, corps, barde, incline, COUPS, SAUT, SAUT_HAUT, matsOmbre, fumeeOmbre, poussiere, traineeDebut, traineeFin,
    get dagueMain() { return dagueMain; }, get melangeur() { return melangeur; }, sprite, T_LUEUR, eclats, prendre, rendreL, salle, fondMat, solHaut, solMarche, solSaute, solZ, charger, pret, doux, SJ, imgDe, fen, toile, texEtoile };
}

/* le son : les navigateurs n'en laissent sortir aucun avant le premier toucher — c'est lui qui le réveille (le choix du héros, « ▶ Combat », le pouce…) */
if (NUIT && !PIST && !COMBAT) { sonPrepare(); for (const ev of ['pointerdown', 'touchend', 'keydown']) addEventListener(ev, sonInit, { capture: true, passive: true });
  for (const ev of ['touchend', 'click', 'keydown']) addEventListener(ev, () => { if (!P2.actif || P2.attente || DEP.ouvert) debloquerFilms(); }, { capture: true, passive: true }); }   // (8 déc. : les films aussi — un toucher, pas un appui, pour Safari)   // (7 déc. : préparé pendant le chargement ; le premier toucher ne fait que le réveiller)
