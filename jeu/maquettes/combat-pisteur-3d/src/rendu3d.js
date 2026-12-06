/* ======================= le combat du Pisteur en 3D (2 décembre) : ce que la 3D montre de l'état du jeu =======================
   Les règles sont celles du combat validé par Romain (combat-pisteur/src : vagues, bandes remplacées, colères, colosse, bandages,
   ombre, cartes…), recopiées sans changement. Elles tournent dans la page (window.JEU) ; ici, à chaque image :
   - le Pisteur 3D de l'essai suit le Pisteur du jeu (sa place, son regard, ses gestes : dague, embuscade, assommer, saut, bandage,
     plaqué au sol) ; dans l'ombre, il devient la silhouette violette accroupie ;
   - chaque golem du jeu a son golem 3D. Depuis le 6 décembre, les NEUF sont les modèles de Tripo (les images d'Elyra), découpés en pièces
     dures et animés par calcul (essai-3d/outils/golems ; le rôdeur : essai-3d/outils/rodeur ; le réparateur : essai-3d/outils/reparateur) :
     rôdeur, porte-dalle, faucheur, javelot, bélier, mortier, cuirassé (et sa boule), colosse, réparateur. Leurs films sont dans leur fichier ;
     FILMS_B dit quel film va avec quel moment du jeu. (Les anciens modèles du combat du Barde ne sont plus chargés ; le code qui les animait
     est resté plus bas, sans servir.)
   - les zones rouges, les regards, la piste : le dessin vu de haut de la page (window.JEU.solC), posé sur le sol peint ; ce qui est
     devant (les piliers, les caisses…) le cache ;
   - ce qui vole (les javelots, les obus du mortier), la dalle plantée, les portes des renforts. */
import * as THREE from 'three';
import * as SkeletonUtils from 'three/examples/jsm/utils/SkeletonUtils.js';

const M = window.__moteur, C3 = window.COMBAT;
const { scene, monde, G, h, loco, actions, corps, barde, incline, COUPS, SAUT, SAUT_HAUT, matsOmbre, salle, fondMat } = M;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, doux = M.doux;
const J = () => window.JEU;

/* ---------------- les modèles des golems ---------------- */
/* (4 décembre, Romain : « ils sont tout petits ») : environ 30 % plus grands qu'au 2 décembre ; le Pisteur fait 1,55 */
const MOD3 = {
  chien: { f: 'rodeur', haut: 1.45, recul: 0.45, ombre: [2.3, 0.9] },   // (5 décembre : le rôdeur de Tripo, en pièces dures ; Romain : sa tête à peu près au niveau de celle du Pisteur)
  dalle: { f: 'g-porte-dalle', haut: 2.0, bipede: true, ombre: [2.6, 2.0] },   // (5 décembre : le porte-dalle de Tripo, en pièces dures, sa dalle dans les mains ; taille choisie par Romain)
  faucheur: { f: 'g-faucheur', haut: 2.5, bipede: true, ombre: [2.3, 1.6] },   // (6 décembre : le faucheur de Tripo, en pièces dures ; ses bras, son bouclier et sa faux ne font qu'une pièce : c'est tout le haut du corps qui fauche)
  belier: { f: 'g-belier', haut: 1.5, bipede: true, ombre: [2.2, 1.25] },   // (6 décembre : le bélier de Tripo, en pièces dures ; à quatre pattes : essai-3d/outils/golems/quadrupede.py)
  colosse: { f: 'g-colosse', haut: 5.1, bipede: true, ombre: [5.0, 4.0], H3: 5.5, lourd: true, cheminees: [[0.062, 0.478, -0.202], [0.166, 0.475, -0.286]] },   // (6 décembre, Romain : « c'est vraiment le boss de fin, je voudrais que tu le fasses grandir de 50 % au moins, qu'il soit énorme » : 3,4 → 5,1 ; H3 : la hauteur de sa barre de vie ; lourd : ses pas font trembler le sol ; cheminees : la bouche de ses deux cheminées, dans le repère de l'os « Torse »)   // (6 décembre : le colosse de Tripo, en pièces dures ; les flammes de ses cheminées ont leur os, qui tremble et grandit sans arrêt)
  mortier: { f: 'g-mortier', haut: 2.2, bipede: true, ombre: [2.6, 2.3] },   // (6 décembre : le mortier de Tripo, en pièces dures : la bête, le bras de sa catapulte, la boule)
  javelot: { f: 'g-javelot', haut: 2.3, bipede: true, ombre: [1.6, 0.9] },   // (6 décembre : le javelot de Tripo, en pièces dures ; il reste de profil, la lance levée ; taille choisie par Romain)
  cuirasse: { f: 'g-cuirasse', haut: 2.3, bipede: true, boule: true, ombre: [1.9, 1.7] },   // (6 décembre : le cuirassé de Tripo, en pièces dures ; quand il roule, c'est son modèle en boule — g-boule — qui tourne)
  repare: { f: 'g-reparateur', haut: 1.9, bipede: true, ombre: [1.7, 1.5] },   // (6 décembre : le réparateur de Tripo, animé par la conversation de l'essai en vraie 3D — essai-3d/outils/reparateur ; trois pattes, sa lanterne)
};
const NEUFS = ['g-porte-dalle', 'g-faucheur', 'g-javelot', 'g-belier', 'g-mortier', 'g-cuirasse', 'g-colosse', 'g-reparateur'];   // (les golems de Tripo refaits en pièces dures : essai-3d/outils/golems ; leurs mouvements sont dans leur fichier)
const FICHIERS = { rodeur: 'attaque' }; for (const n of NEUFS) FICHIERS[n] = '';   // (les anciens bélier et colosse ne sont plus chargés : ceux de Tripo les remplacent)
const modeles = {};
const charger = f => new Promise((ok, ko) => M.charger(f + '.json', ok, ko));
const peutEtre = f => charger(f).catch(() => null);
function mesurerPas(base, clip) {   // (repris du combat du Barde en 3D : quand chaque pied se pose, de combien le corps avance par pas)
  const o = SkeletonUtils.clone(base), mx = new THREE.AnimationMixer(o), a = mx.clipAction(clip); a.play();
  const Tc = clip.duration, N = 120, pieds = ['LeftFoot', 'RightFoot'].map(n => o.getObjectByName(n)), hanche = o.getObjectByName('Hips');
  if (!pieds[0] || !pieds[1] || !hanche) return { T: Tc, cycle: 1.2 };
  const y = [[], []], z = [[], []], p = new THREE.Vector3(), q = new THREE.Vector3();
  for (let i = 0; i < N; i++) { mx.setTime(Tc * i / N); o.updateMatrixWorld(true); hanche.getWorldPosition(q); pieds.forEach((f, k) => { f.getWorldPosition(p); y[k].push(p.y); z[k].push(p.z - q.z); }); }
  const vit = [];
  for (let k = 0; k < 2; k++) {
    const mn = Math.min(...y[k]), mxh = Math.max(...y[k]), seuil = mn + (mxh - mn) * 0.12, pts = [];
    for (let i = 0; i < N; i++) if (y[k][i] <= seuil) pts.push([Tc * i / N, z[k][i]]);
    if (pts.length > 4) { let sl = 0, c = 0; for (let j = 1; j < pts.length; j++) { const dt = pts[j][0] - pts[j - 1][0]; if (dt > 0 && dt < Tc / N * 1.5) { sl += (pts[j][1] - pts[j - 1][1]) / dt; c++; } } if (c) vit.push(Math.abs(sl / c)); }
  }
  const v = vit.length ? vit.reduce((s, x) => s + x, 0) / vit.length : 0.8;
  return { T: Tc, cycle: Math.max(0.4, v * Tc) };   // (cycle : la distance parcourue pendant un tour du film)
}
function manche(base) {
  base.updateMatrixWorld(true); const bb = new THREE.Box3().setFromObject(base), hh = bb.max.y - bb.min.y, v = new THREE.Vector3(); let sx = 0, sz = 0, n = 0;
  base.traverse(x => { if (!x.isMesh) return; const a = x.geometry.attributes.position; for (let i = 0; i < a.count; i += 3) { v.fromBufferAttribute(a, i).applyMatrix4(x.matrixWorld); if (v.y < bb.min.y + hh * 0.3) { sx += v.x; sz += v.z; n++; } } });
  return { x: n ? sx / n : 0, z: n ? sz / n : 0, y0: bb.min.y };
}
function surPlace(clip) {
  const k = clip && clip.tracks.find(t => t.name === 'Hips.position'); if (!k) return clip;
  const x0 = k.values[0], z0 = k.values[2]; for (let i = 0; i < k.values.length; i += 3) { k.values[i] = x0; k.values[i + 2] = z0; } return clip;
}
const noms = Object.keys(FICHIERS);
const PROPRES = new Set(['rodeur', ...NEUFS]);   // (ses mouvements sont dans son propre fichier, par leur nom ; calculés : essai-3d/outils/rodeur/mouvements.py)
/* le rôdeur : un mouvement par moment du jeu. marche / course (selon sa vitesse), repos, guette (la flèche rouge se remplit), saut (le plaquage),
   reception (il retombe sur sa proie), etale (plaquage raté), mord, bond (le petit bond), coup, mort. De combien il avance par tour de film : */
const PAS_R = { course: 0.80, marche: 0.50 }, FILMS_R = ['repos', 'marche', 'course', 'guette', 'saut', 'reception', 'etale', 'mord', 'bond', 'coup', 'mort'];
const anim = (g, nom) => g && g.animations.find(a => a.name === nom);
Promise.all([
  Promise.all(noms.map(n => PROPRES.has(n) ? Promise.all([charger(n)]) : Promise.all([charger(n), charger(n + '-marche'), peutEtre(n + '-coup'), peutEtre(n + '-' + FICHIERS[n]), peutEtre(n + '-mort')]))),
  peutEtre('dalle'), Promise.resolve(null), Promise.resolve(null), peutEtre('g-boule'),   // (la faux à part et le frondeur — l'ancien mortier — ne sont plus chargés)
]).then(([gs, dalle, faux, frondeur, boule]) => {
  noms.forEach((n, i) => {
    const [g, m, coup, att, mort] = gs[i], base = g.scene;
    base.traverse(x => { if (x.isMesh) { x.frustumCulled = false; x.castShadow = false; if (x.material) { x.material.envMapIntensity = 0.6; x.material.metalness = Math.min(x.material.metalness || 0, 0.3); } } });
    const bb = new THREE.Box3().setFromObject(base);
    modeles[n] = PROPRES.has(n) ? { base, h0: bb.max.y - bb.min.y, propre: true, marche: anim(g, 'marche'), mort: anim(g, 'mort'), films: Object.fromEntries(g.animations.map(a => [a.name, a])) }
      : { base, h0: bb.max.y - bb.min.y, marche: m.animations[0], repos: g.animations[0], coup: coup && coup.animations[0], attaque: att && (n === 'belier' ? surPlace(att.animations[0]) : att.animations[0]), mort: mort && mort.animations[0] };
    if (!modeles[n].propre) modeles[n].pas = mesurerPas(base, modeles[n].marche); else modeles[n].pieces = mesurerPieces(base);
  });
  for (const [n, gl] of [['dalle', dalle], ['faux', faux], ['frondeur', frondeur], ['g-boule', boule]]) if (gl) {
    const base = gl.scene; base.traverse(x => { if (x.isMesh) { x.frustumCulled = false; x.castShadow = false; } });   // (5 décembre au soir : seul le Pisteur fait une ombre portée)
    const bb = new THREE.Box3().setFromObject(base); modeles[n] = { base, h0: bb.max.y - bb.min.y, manche: manche(base) };
  }
  try { preparerDessins(); } catch (e) { console.error(e); }
  M.pret('golems');
}).catch(e => { console.error(e); M.pret('golems'); });
/* (5 décembre, Romain, sur son iPhone : « quand il rentre, ça fait de gros ralentissements et toute l'image devient un peu floue »)
   La première fois qu'un golem d'une nouvelle sorte apparaissait, la carte graphique préparait son dessin et chargeait ses images en plein
   jeu : un arrêt d'une demi-seconde par sorte (trois à la vague 2). Le jeu comptait alors moins de 27 images par seconde deux secondes de
   suite, croyait l'appareil trop lent et rendait l'image moins fine (`regler`, dans l'essai). Maintenant : pendant le chargement, un golem de
   chaque sorte est posé loin de tout, vu et « pas encore vu » (transparent), et dessiné une fois dans un seul point de l'écran. Plus rien à préparer pendant le jeu. */
function preparerDessins() {
  const E = window.__essai; if (!E || !E.rendu || !E.scene) return;
  const tmp = [];
  for (const type in MOD3) for (const fant of [false, true]) {
    const R = creer({ type, x: 0, y: 0, r: 0.5, fa: 0, etat: 'normal', flash: 0 }); if (!R) continue;
    R.racine.position.set(-400, -400, 0); R.sh.position.set(-400, -400, 0.03);
    if (fant) for (const m of R.mats) { m.transparent = true; m.opacity = 0.32; m.depthWrite = false; m.needsUpdate = true; }
    tmp.push(R);
  }
  if (!tmp.length) return;
  const volants = [fabJavelot(), fabObus()]; if (modeles.dalle) volants.push(fabDalle(true));   // (et ce qui vole, la dalle plantée : leur dessin aussi)
  try { volants.push(M.sprite(M.T_LUEUR.feu, 0.9, true)); } catch (e) {}   // (la lueur d'un obus : une image qui regarde toujours la caméra)
  for (const o of volants) { o.position.set(-400, -400, 0); monde.add(o); }
  E.scene.updateMatrixWorld(true);
  const v = new THREE.Vector3(); tmp[0].racine.getWorldPosition(v);
  const cam = new THREE.PerspectiveCamera(50, 1, 0.1, 100); cam.position.set(v.x + 6, v.y + 6, v.z + 6); cam.lookAt(v); cam.updateMatrixWorld(true);
  /* (dessiné pour de bon à l'écran — dans une image à part, la carte préparerait d'autres dessins que ceux du jeu — mais dans un seul point, en bas à gauche) */
  const ciseau = E.rendu.getScissorTest(), zone = new THREE.Vector4(); E.rendu.getScissor(zone);
  E.rendu.setScissorTest(true); E.rendu.setScissor(0, 0, 1, 1); E.rendu.render(E.scene, cam);
  E.rendu.setScissor(zone); E.rendu.setScissorTest(ciseau);
  for (const R of tmp) oublier(R); for (const o of volants) monde.remove(o);
}

/* Le Pisteur aussi (Romain, 6 décembre : « des ralentissements quand le Pisteur a attaqué »). Mesuré (`tests/fluidite_attaques.py`) : à sa
   première entrée dans l'ombre et à son premier coup, la carte fabriquait cinq matières et chargeait une image en plein jeu (sa silhouette
   violette, sa dague, la traînée de sa lame, la fumée). On les dessine donc une fois, dans un seul point de l'écran : dans l'ombre, puis à
   découvert, la dague en main. Appelé par l'essai quand TOUT est chargé (le Pisteur et les golems), juste avant d'allumer le bouton « Jouer ». */
C3.chauffer = () => {
  const E = window.__essai; if (!E || !E.rendu || !E.scene) return;
  const ciseau = E.rendu.getScissorTest(), zone = new THREE.Vector4(); E.rendu.getScissor(zone);
  E.rendu.setScissorTest(true); E.rendu.setScissor(0, 0, 1, 1);
  try {
    const dg = M.dagueMain, dgv = dg ? dg.visible : false, ph = new THREE.Vector3(); corps.getWorldPosition(ph);
    const images = [M.sprite(M.T_LUEUR.fumeeOmbre, 0.5, false), M.sprite(M.T_LUEUR.poussiere, 0.25, false)];
    for (const t of Object.values(M.T_LUEUR)) if (t && t.isTexture) E.rendu.initTexture(t);   // (les petites lueurs : envoyées à la carte maintenant, pas au premier éclat)
    for (const o of images) { monde.add(o); o.position.copy(monde.worldToLocal(ph.clone())); }
    if (dg) dg.visible = true; M.traineeDebut(0xb27bff);
    E.scene.updateMatrixWorld(true);
    const cam2 = new THREE.PerspectiveCamera(50, 1, 0.1, 100); cam2.position.set(ph.x + 4, ph.y + 4, ph.z + 4); cam2.lookAt(ph); cam2.updateMatrixWorld(true);
    for (const jumelle of [true, false]) { for (const e of matsOmbre) e.o.material = jumelle ? e.b : e.a; E.rendu.render(E.scene, cam2); }
    for (const e of matsOmbre) e.o.material = h.ombre ? e.b : e.a;
    if (dg) dg.visible = dgv; M.traineeFin(); for (const o of images) { monde.remove(o); o.material.dispose(); }
    if (typeof preparerEffets === 'function') preparerEffets(E.rendu, E.scene, cam2);
  } catch (e) { console.error(e); }
  E.rendu.setScissor(zone); E.rendu.setScissorTest(ciseau);
};

/* un objet tenu (la faux, la dalle) : rattaché à la main (comme dans le combat du Barde) */
function tenir(o, nomOs, Mo, { haut, prise, devant }) {
  if (!Mo) return null; const os = o.getObjectByName(nomOs); if (!os) return null;
  const ry = o.rotation.y, pos = o.position.clone(), sc = o.scale.clone(); o.rotation.y = 0; o.position.set(0, 0, 0); o.updateMatrixWorld(true);
  const p = Mo.base.clone(); p.scale.setScalar(haut / Mo.h0 * (Mo.base.scale.x || 1));
  const m = new THREE.Vector3(); os.getWorldPosition(m); const k = haut / Mo.h0;
  p.position.set(m.x - Mo.manche.x * k, m.y - (Mo.manche.y0 + prise * Mo.h0) * k, m.z - Mo.manche.z * k + devant);
  const tmp = new THREE.Group(); tmp.add(p); p.updateMatrixWorld(true); os.attach(p);
  o.rotation.y = ry; o.position.copy(pos); o.scale.copy(sc); o.updateMatrixWorld(true); return p;
}
function lueur(m) {   // (un éclat blanc quand il est touché : ajouté à sa lumière propre)
  m.userData.ajout = { value: new THREE.Color(0, 0, 0) }; const avant = m.onBeforeCompile;
  m.onBeforeCompile = (sh, r) => { if (avant) avant(sh, r); sh.uniforms.uAjout = m.userData.ajout; sh.fragmentShader = 'uniform vec3 uAjout;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  totalEmissiveRadiance += uAjout;'); };
  m.needsUpdate = true; return m;
}
const TEX_OMBRE = M.toile(64, 64, x => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(0,0,0,.6)'); g.addColorStop(0.6, 'rgba(0,0,0,.35)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });
const ATTAQUES = new Set(['base', 'fauche', 'plaque', 'tete', 'bondit', 'tire', 'zone', 'vise', 'arme', 'leve', 'gratte', 'etale', 'volte', 'chaine']);
const G3 = new Map();
function creer(g) {
  const D = MOD3[g.type] || MOD3.chien, B = modeles[D.f]; if (!B) return null;
  const racine = new THREE.Group(), tourne = new THREE.Group(), debout = new THREE.Group(); debout.rotation.x = Math.PI / 2; tourne.add(debout); racine.add(tourne); monde.add(racine);
  const o = B.marche ? SkeletonUtils.clone(B.base) : B.base.clone(); o.scale.setScalar(D.haut / B.h0 * (B.base.scale.x || 1)); debout.add(o);
  if (D.recul) o.position.z = -D.recul;   /* (le rôdeur est long : sa gueule à hauteur de sa place dans le jeu, le corps derrière) */
  const mats = [];
  o.traverse(x => { if (x.isMesh) { x.material = lueur(x.material.clone()); x.material.forceSinglePass = true;   /* (6 décembre : à moitié transparent — pas encore vu, le fantôme du faucheur — il était dessiné deux fois, l'envers puis l'endroit) */ if (D.provisoire) { x.material.color = (x.material.color || new THREE.Color(1, 1, 1)).clone().lerp(new THREE.Color(D.provisoire), 0.55); } mats.push(x.material); x.castShadow = false; x.frustumCulled = false; } });   // (pas d'ombre portée : une tache sombre sous lui ; plus léger pour les tablettes)
  const sh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: TEX_OMBRE, transparent: true, depthWrite: false, toneMapped: false })); sh.scale.set(...(D.ombre || [g.r * 2.6, g.r * 2.2]), 1); sh.renderOrder = 2; monde.add(sh);
  const R = { g, D, B, racine, tourne, o, mats, sh, A: {}, mx: null, etat: '', t: 0, flash: 0, att: null, mort: false };
  if (B.propre) {   // (le rôdeur : tous ses films tournent, arrêtés ; on les place à la main et on dose leur poids)
    const mx = R.mx = new THREE.AnimationMixer(o); R.propre = true;
    for (const n in B.films) { const a = R.A[n] = mx.clipAction(B.films[n]); a.play(); a.timeScale = 0; a.setEffectiveWeight(n === 'repos' ? 1 : 0); }
    R.osDalle = o.getObjectByName('Dalle') || null;
    { const C = (FILMS_B[g.type] || {}).cache; R.osCache = C ? o.getObjectByName(C.os) || null : null; }
    R.osFlammes = o.getObjectByName('Flammes') || null; R.phase = Math.random() * 20;
    if (D.H3) g.H3 = D.H3;
    if (D.cheminees) { R.osTorse = o.getObjectByName('Torse') || null; if (R.osTorse) { R.fumee = fabFumee(); monde.add(R.fumee.pts); } }
    if (D.boule && modeles['g-boule']) {   // (sa boule : le même modèle roulé en boule, à la même échelle ; cachée tant qu'il ne roule pas)
      const Mo = modeles['g-boule'], b = Mo.base.clone(), bb = new THREE.Box3().setFromObject(Mo.base), c = bb.getCenter(new THREE.Vector3()), k = o.scale.x, ray = (bb.max.y - bb.min.y) / 2 * k;
      b.scale.setScalar(k); b.position.set(-c.x * k, -c.y * k, -c.z * k); b.traverse(x => { if (x.isMesh) { x.material = lueur(x.material.clone()); x.material.forceSinglePass = true; mats.push(x.material); x.castShadow = false; x.frustumCulled = false; } });
      R.boule = new THREE.Group(); R.boule.position.y = ray; R.boule.add(b); R.boule.visible = false; R.bouleR = ray; debout.add(R.boule);
    }
  } else if (B.marche) {
    const mx = R.mx = new THREE.AnimationMixer(o);
    for (const n of ['marche', 'repos', 'coup', 'attaque', 'mort']) if (B[n]) { const a = R.A[n] = mx.clipAction(B[n]); a.play(); a.setEffectiveWeight(0); }
    for (const n of ['coup', 'attaque', 'mort']) if (R.A[n]) { R.A[n].setLoop(n === 'attaque' && D.fonce ? THREE.LoopRepeat : THREE.LoopOnce, 1); R.A[n].clampWhenFinished = true; R.A[n].stop(); }
    R.A.marche.timeScale = 0; R.A.marche.setEffectiveWeight(1);
    if (D.dalle) R.dalle = tenir(o, 'LeftHand', modeles.dalle, { haut: 1.05, prise: 0.45, devant: 0.16 });
    if (D.faux) R.faux = tenir(o, 'RightHand', modeles.faux, { haut: 1.55, prise: 0.42, devant: 0.02 });
    if (D.javelot) {   // (un javelot dans la main droite, en attendant son vrai modèle)
      const j = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 1.5, 6), new THREE.MeshStandardMaterial({ color: 0x8a6a3a, roughness: 0.7 }));
      const pointe = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.2, 6), new THREE.MeshStandardMaterial({ color: 0xd8dde4, metalness: 0.7, roughness: 0.3 })); pointe.position.y = 0.85; j.add(pointe);
      const os = o.getObjectByName('RightHand'); if (os) { const s = 1 / o.scale.x; j.scale.setScalar(s); os.add(j); j.position.set(0, 0, 0); }
    }
    for (const p of [R.dalle, R.faux]) if (p) p.traverse(x => { if (x.isMesh) { x.material = lueur(x.material.clone()); mats.push(x.material); } });
  }
  /* (5 décembre au soir : les lampes de la salle, légères — les 4 plus fortes là où il est, les autres fondues ; essai-3d/src/main.js, LAMPES) */
  R.U = salle.eclairage(); racine.traverse(x => { if (x.isMesh && x !== sh) for (const m of [].concat(x.material)) salle.eclairer(m, R.U); });
  G3.set(g, R); return R;
}
/* pour juger les tailles (essais ; le jeu ne s'en sert pas) : des modèles immobiles posés dans la salle. liste : [{f, haut, x, y, fa, tourne}] */
const STATUES = [];
window.__statues = liste => { for (const o of STATUES) monde.remove(o); STATUES.length = 0; return Promise.all((liste || []).map(async s => {
  const g = await charger(s.f), o = g.scene, bb = new THREE.Box3().setFromObject(o), k = s.haut / (bb.max.y - bb.min.y);
  const racine = new THREE.Group(), tourne = new THREE.Group(), debout = new THREE.Group(), pivot = new THREE.Group(); debout.rotation.x = Math.PI / 2; tourne.add(debout); racine.add(tourne); debout.add(pivot); pivot.add(o);
  o.scale.setScalar(k); o.position.set(-(bb.min.x + bb.max.x) / 2 * k, -bb.min.y * k, -(bb.min.z + bb.max.z) / 2 * k); pivot.rotation.y = s.tourne || 0; tourne.rotation.z = Math.PI / 2 - (s.fa || 0);
  o.traverse(x => { if (x.isMesh) { x.frustumCulled = false; if (x.material) { x.material.envMapIntensity = 0.6; x.material.metalness = Math.min(x.material.metalness || 0, 0.3); } } });
  racine.position.copy(G(s.x - J().DX, s.y, 0)); monde.add(racine); STATUES.push(racine); return [s.f, +(bb.max.y - bb.min.y).toFixed(3)];
})); };
function oublier(R) { monde.remove(R.racine); monde.remove(R.sh); R.sh.material.dispose(); if (R.fumee) { monde.remove(R.fumee.pts); R.fumee.pts.geometry.dispose(); } G3.delete(R.g); }
function poids(R, cibles, dt) { for (const n in R.A) { const a = R.A[n], w = a.getEffectiveWeight(), c = cibles[n] || 0; a.setEffectiveWeight(w + (c - w) * Math.min(1, dt * 10)); } }
function uneFois(R, n, ts) { const a = R.A[n]; if (!a) return 0; a.reset(); a.timeScale = ts || 1; a.play(); return a.getClip().duration / a.timeScale; }
const _c = new THREE.Color();
/* les golems debout refaits en pièces dures (essai-3d/outils/golems) : un film par moment du jeu.
   zone : le film suit la zone rouge qui se remplit, jusqu'à tant de secondes de film, puis le coup part et le film continue seul ;
   fois : joué une fois quand l'état commence ; boucle : tourne tout seul pendant l'état ; pas : de combien il avance par tour de « marche ». */
/* cache : un os réduit à rien pendant un bout de film (la lance du javelot, partie : il en reprend une dans son dos) */
const FILMS_B = {
  dalle: { zone: { leve: ['leve', 1.2] }, fois: { base: 'frappe' }, boucle: { charge: 'charge' }, pas: 0.50 },
  belier: { fois: { tete: 'tete' }, boucle: { gratte: 'gratte', charge: 'charge' }, pas: 0.42 },   // (6 décembre : refait — ses pieds se posent et ne glissent plus ; un trot enlevé, un vrai galop pour charger)
  mortier: { fois: { tire: 'tire' }, pas: 0.24, cache: { os: 'Boule', film: 'tire', de: 0.52, a: 1.95 } },
  cuirasse: { fois: { base: 'frappe', ramasse: 'ramasse' }, pas: 0.17 },
  colosse: { zone: { zone: ['pilon', 1.0] }, fois: { chaine: 'chaine' }, pas: 0.34 },   // (0,34 × 5,1 = 1,73 pas du jeu par tour de film : deux pas de géant ; la même longueur est donnée au son de ses pas, construire.py)
  repare: { quand: { penche: 'rayon' }, pas: 0.26 },   // (quand : un film qui tourne tant qu'un drapeau du golem est levé — penché sur un blessé, il lève sa lanterne)
  faucheur: { zone: { fauche: ['fauche', 1.0] }, fois: { base: 'coupe', volte: 'volte' }, pas: 0.46 },   // (fauche : 1,0 s pour se tordre en arrière, puis la faux balaie ; coupe : son petit coup, à 0,5 s)
  javelot: { zone: { arme: ['arme', 1.0] }, fois: { base: 'pique', recul: 'recul' }, pas: 0.36, cache: { os: 'Lance', film: 'arme', de: 1.0, a: 1.72 } },
};
function majBipede(R, dt) {
  const g = R.g, A = R.A, e = g.etat, F = FILMS_B[g.type] || {}, k = R.o.scale.x, fige = g.sonne > 0 || g.dort;
  const dur = n => A[n].getClip().duration, poser = (n, t) => { A[n].time = Math.max(0, Math.min(dur(n) - 1e-3, t)); };
  if (e !== R.etatJ) {
    if (e === 'mort') { R.un = { n: 'mort', t: 0 }; R.mort = true; }
    else if (F.fois && A[F.fois[e]]) R.un = { n: F.fois[e], t: 0 };
    else if (e === 'recup' && F.zone && F.zone[R.etatJ]) R.un = { n: F.zone[R.etatJ][0], t: F.zone[R.etatJ][1] };   // (la zone est pleine : le coup part)
    else if (F.zone && F.zone[e]) R.un = null;
    R.etatJ = e;
  }
  let cibles, vite = 1.5;
  if (R.un && R.un.n !== 'mort' && g.bouge && R.un.t > dur(R.un.n) * 0.75) R.un = null;   // (il repart : on ne finit pas le film)
  if (R.un) { const n = R.un.n; if (!fige) R.un.t += dt * (n === 'mort' ? 1.2 : 1); poser(n, R.un.t); cibles = { [n]: 1 }; vite = 2.5; if (R.un.t >= dur(n) && n !== 'mort') R.un = null; }
  else if (F.zone && F.zone[e] && A[F.zone[e][0]]) { const [n, a] = F.zone[e]; poser(n, (g.zone ? clamp(g.zone.p, 0, 1) : 1) * a); cibles = { [n]: 1 }; vite = 3; }
  else if (F.quand && Object.keys(F.quand).some(q => g[q] && A[F.quand[q]])) { const n = F.quand[Object.keys(F.quand).find(q => g[q] && A[F.quand[q]])]; if (!fige) R.tQ = ((R.tQ || 0) + dt) % dur(n); poser(n, R.tQ); cibles = { [n]: 1 }; vite = 1.2; }
  else if (F.boucle && A[F.boucle[e]]) { const n = F.boucle[e]; if (!fige) R.tB = ((R.tB || 0) + dt) % dur(n); poser(n, R.tB); cibles = { [n]: 1 }; vite = 2; }
  else if (g.bouge || e === 'entre') { poser('marche', ((g.marche || 0) / ((F.pas || 0.5) * k)) % 1 * dur('marche')); cibles = { marche: 1 }; }
  else { if (!fige) R.tRepos = ((R.tRepos || 0) + dt) % dur('repos'); poser('repos', R.tRepos); cibles = { repos: 1 }; }
  poids(R, cibles, dt * vite); R.mx.update(0);
  if (R.osDalle) R.osDalle.scale.setScalar(g.aDalle === false ? 0.0001 : 1);   // (sa dalle est plantée dans le sol : il ne l'a plus)
  if (R.D.lourd) {   // (ses pas : à chaque pied posé — le film de sa marche le pose à 0 et à la moitié du tour —, la poussière sous le pied et le sol qui tremble)
    const demi = Math.floor((g.marche || 0) / ((F.pas || 0.5) * k) * 2);
    if (R.demi !== undefined && demi !== R.demi && g.bouge && R.o.visible && !fige) {
      const j = J(), pied = R.o.getObjectByName(demi % 2 ? 'RightFoot' : 'LeftFoot'), v = _ev;
      if (pied) { pied.getWorldPosition(v); monde.worldToLocal(v); M.poussiere(v.x, -v.y, Math.random() * 6.283); M.poussiere(v.x, -v.y, Math.random() * 6.283); }
      if (j.secousse) j.secousse(clamp(3.4 - Math.hypot(g.x - j.P.x, g.y - j.P.y) * 0.22, 0.8, 3.2));
    }
    R.demi = demi;
  }
  if (R.fumee) { if (R.osFlammes) R.osFlammes.scale.setScalar(1e-4); }   // (le vrai feu les remplace : modelées en dur, les flammes ressemblaient à deux cornes)
  else if (R.osFlammes) { const t = performance.now() / 1000 + R.phase, f = R.osFlammes; f.scale.set(1 + 0.09 * Math.sin(t * 17), 1 + 0.2 * Math.sin(t * 11 + 1) + 0.1 * Math.sin(t * 23), 1 + 0.09 * Math.sin(t * 19 + 2)); f.rotation.z = 0.07 * Math.sin(t * 9); f.rotation.x = 0.05 * Math.sin(t * 7 + 1); }   // (les flammes des cheminées du colosse, modelées en dur : elles tremblent et grandissent)
  if (R.osCache) { const C = F.cache; R.osCache.scale.setScalar(R.un && R.un.n === C.film && R.un.t > C.de && R.un.t < C.a ? 0.0001 : 1); }
}
function majRodeur(R, dt) {
  const g = R.g, A = R.A, e = g.etat, k = R.o.scale.x, fige = g.sonne > 0 || g.dort;
  const dur = n => A[n].getClip().duration, poser = (n, t) => { A[n].time = Math.max(0, Math.min(dur(n) - 1e-3, t)); };
  const m = g.marche || 0; if (dt > 0) R.vit = (R.vit || 0) + ((m - (R.mAv === undefined ? m : R.mAv)) / dt - (R.vit || 0)) * Math.min(1, dt * 8); R.mAv = m;
  if (e !== R.etatJ) {   // (le jeu change d'état : les films qui se jouent une fois partent ici)
    if (e === 'mort') { R.un = { n: 'mort', t: 0 }; R.mort = true; }
    else if (e === 'base') R.un = { n: 'mord', t: 0 };
    else if (e === 'etale') R.un = { n: 'etale', t: 0 };
    else if (e === 'recup' && R.etatJ === 'plaque') R.un = { n: 'reception', t: 0 };
    else if (e === 'vise' || e === 'plaque' || e === 'bondit') R.un = null;
    R.etatJ = e;
  }
  let cibles, vite = 1;
  if (R.un && R.un.n !== 'mort' && R.un.n !== 'etale' && g.bouge && R.un.t > 0.12) R.un = null;   // (il repart : on ne finit pas le film)
  if (R.un) {
    const n = R.un.n; if (!fige) R.un.t += dt * (n === 'coup' ? 1.4 : n === 'mort' ? 1.3 : 1);
    poser(n, R.un.t); cibles = { [n]: 1 }; vite = n === 'reception' || n === 'etale' ? 2.5 : 1.5;
    if (R.un.t >= dur(n) && n !== 'mort') R.un = null;
  } else if (e === 'vise') { poser('guette', (g.zone ? clamp(g.zone.p, 0, 1) : 1) * dur('guette')); cibles = { guette: 1 }; }
  else if (e === 'plaque') { poser('saut', (g.t || 0) / 0.6 * dur('saut')); cibles = { saut: 1 }; vite = 4; }
  else if (e === 'bondit') { poser('bond', (g.t || 0) / 0.35 * dur('bond')); cibles = { bond: 1 }; vite = 3; }
  else if (g.bouge || e === 'entre') {
    const c = clamp(((R.vit || 0) - 1.9) / 0.9, 0, 1);   // (lent : il marche ; vite : il court)
    poser('course', (m / (PAS_R.course * k)) % 1 * dur('course')); poser('marche', (m / (PAS_R.marche * k)) % 1 * dur('marche'));
    cibles = { course: c, marche: 1 - c };
  } else { if (!fige) R.tRepos = ((R.tRepos || 0) + dt) % dur('repos'); poser('repos', R.tRepos); cibles = { repos: 1 }; }
  poids(R, cibles, dt * vite); R.mx.update(0);
}
/* ---------------- les cheminées du colosse : du feu, des étincelles, de la fumée ----------------
   (Romain, 6 décembre : « le dessus de sa tête, on sait pas ce que c'est. Il a deux sortes de cheminées bizarres. Si tu pouvais faire une
   animation comme quoi on voit bien que c'est des cheminées. ») Les flammes modelées en dur (deux torsades) sont cachées ; à leur place, à
   la bouche de chaque cheminée : une lueur qui bat, des flammes qui montent, des étincelles, et de la fumée sombre qui s'élève.
   Tout est fait de POINTS ronds et flous, dans UN seul dessin (72 points au plus) : la fumée cache ce qui est derrière, le feu s'ajoute. */
const MAT_FUMEE = new THREE.ShaderMaterial({ uniforms: { uHaut: { value: 300 } }, transparent: true, depthWrite: false,
  blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
  vertexShader: `attribute vec4 aCoul; attribute float aTaille; uniform float uHaut; varying vec4 vC;
    void main() { vC = aCoul; vec4 mv = modelViewMatrix * vec4( position, 1.0 ); gl_Position = projectionMatrix * mv; gl_PointSize = aTaille * uHaut * projectionMatrix[ 1 ][ 1 ] / max( gl_Position.w, 0.001 ); }`,
  fragmentShader: `varying vec4 vC; void main() { vec2 d = gl_PointCoord - 0.5; float m = max( 0.0, 1.0 - dot( d, d ) * 4.0 ); gl_FragColor = vC * m * m; }` });
const N_FUMEE = 72, _vp = new THREE.Vector4(), _fm = new THREE.Vector3();
function fabFumee() {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N_FUMEE * 3), 3)); geo.setAttribute('aCoul', new THREE.BufferAttribute(new Float32Array(N_FUMEE * 4), 4)); geo.setAttribute('aTaille', new THREE.BufferAttribute(new Float32Array(N_FUMEE), 1));
  const pts = new THREE.Points(geo, MAT_FUMEE); pts.frustumCulled = false; pts.renderOrder = 3;
  return { pts, p: Array.from({ length: N_FUMEE }, () => ({ k: 0, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, t: 0, vie: 1, s: 1 })), reste: [0, 0, 0], t: Math.random() * 10 };
}
/* k : 1 la fumée, 2 une flamme, 3 une étincelle. par seconde et par cheminée : 6 fumées, 13 flammes, 3 étincelles */
const FUMEE_DEBIT = [0, 6, 13, 3];
function majFumee(R, dt, allume) {
  const F = R.fumee, E = window.__essai, e = R.D.haut / 5.1, pos = F.pts.geometry.attributes.position, coul = F.pts.geometry.attributes.aCoul, ta = F.pts.geometry.attributes.aTaille;
  E.rendu.getCurrentViewport(_vp); MAT_FUMEE.uniforms.uHaut.value = _vp.w / 2; F.t += dt;
  const bouches = []; if (allume) for (const c of R.D.cheminees) { _fm.set(c[0], c[1], c[2]); R.osTorse.localToWorld(_fm); monde.worldToLocal(_fm); bouches.push([_fm.x, _fm.y, _fm.z]); }
  /* les nouvelles */
  if (allume) for (let k = 1; k <= 3; k++) {
    F.reste[k - 1] += FUMEE_DEBIT[k] * bouches.length * dt;
    while (F.reste[k - 1] >= 1) {
      F.reste[k - 1] -= 1; const q = F.p.find(o => o.k === 0); if (!q) break; const b = bouches[Math.floor(Math.random() * bouches.length)], a = Math.random() * 6.283, r = Math.random() * 0.16 * e;
      q.k = k; q.t = 0; q.x = b[0] + Math.cos(a) * r; q.y = b[1] + Math.sin(a) * r; q.z = b[2];
      if (k === 1) { q.vie = 2.2 + Math.random() * 0.8; q.vx = (Math.random() - 0.5) * 0.6; q.vy = (Math.random() - 0.5) * 0.6; q.vz = (1.7 + Math.random() * 0.6) * e; q.s = (0.7 + Math.random() * 0.3) * e; q.z += 0.5 * e; }
      else if (k === 2) { q.vie = 0.35 + Math.random() * 0.25; q.vx = (Math.random() - 0.5) * 0.5; q.vy = (Math.random() - 0.5) * 0.5; q.vz = (2.6 + Math.random() * 1.4) * e; q.s = (0.75 + Math.random() * 0.3) * e; }
      else { q.vie = 0.7 + Math.random() * 0.5; q.vx = (Math.random() - 0.5) * 2.2; q.vy = (Math.random() - 0.5) * 2.2; q.vz = (3 + Math.random() * 2.5) * e; q.s = (0.09 + Math.random() * 0.05) * e; }
    }
  }
  /* toutes : elles montent, grossissent ou s'éteignent */
  let n = 0;
  for (const q of F.p) {
    if (!q.k) continue; q.t += dt; const u = q.t / q.vie; if (u >= 1) { q.k = 0; continue; }
    q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt; let s, r, g, b, al;
    if (q.k === 1) { q.vz *= 1 - dt * 0.4; s = q.s * (1 + u * 2.4); al = 0.78 * Math.min(1, u * 6) * (1 - u) * (1 - u * 0.6); r = 0.21 * al; g = 0.20 * al; b = 0.25 * al; }   // (sombre : elle cache)
    else if (q.k === 2) { s = q.s * (1 - u * 0.7); const i = (1 - u) * 0.9; r = i; g = i * (0.7 - u * 0.45); b = i * (0.3 - u * 0.28); al = 0; }                       // (la flamme : jaune, puis orange, puis rouge ; elle s'ajoute)
    else { q.vz -= 5 * dt; s = q.s; const i = (1 - u) * 1.2; r = i; g = i * 0.62; b = i * 0.2; al = 0; }                                                                // (l'étincelle retombe)
    pos.setXYZ(n, q.x, q.y, q.z); coul.setXYZW(n, r, g, Math.max(0, b), al); ta.setX(n, s); n++;
  }
  /* la lueur dans la bouche de chaque cheminée : elle bat */
  for (const b of bouches) if (n < N_FUMEE) { const i = 0.38 + 0.1 * Math.sin(F.t * 13 + b[0] * 9) + 0.06 * Math.sin(F.t * 29); pos.setXYZ(n, b[0], b[1], b[2] + 0.15 * e); coul.setXYZW(n, i, i * 0.5, i * 0.12, 0); ta.setX(n, 1.5 * e); n++; }
  F.pts.geometry.setDrawRange(0, n); F.pts.visible = n > 0; pos.needsUpdate = coul.needsUpdate = ta.needsUpdate = true;
}
/* (ce dessin-là aussi est préparé pendant le chargement : C3.chauffer) */
function preparerEffets(rendu, sc, cam) {
  const F = fabFumee(), v = new THREE.Vector3(); corps.getWorldPosition(v); monde.worldToLocal(v); monde.add(F.pts);
  F.pts.geometry.attributes.position.setXYZ(0, v.x, v.y, v.z + 1); F.pts.geometry.attributes.aCoul.setXYZW(0, 0.1, 0.1, 0.1, 0.1); F.pts.geometry.attributes.aTaille.setX(0, 0.5); F.pts.geometry.setDrawRange(0, 1);
  rendu.render(sc, cam); monde.remove(F.pts); F.pts.geometry.dispose();
}

/* ---------------- la mort : il tombe en morceaux ----------------
   (Romain, 6 décembre : « Il y a beaucoup d'ennemis qui, quand ils meurent, ne se réduisent pas en miettes. Ils disparaissent et font une
   descente. Il faut vraiment que tous les ennemis disparaissent en miettes, que les morts soient bien faites. Pour les plus gros, tu peux
   laisser tomber des pièces d'armure au sol et les faire disparaître. »)
   Chaque golem est fait de pièces dures, une par os. À sa mort, chaque os est détaché du squelette (rattaché au golem lui-même, à la même
   place) et devient une pièce libre : elle part, tombe, rebondit une fois, se couche à plat, reste un moment au sol, puis rétrécit jusqu'à
   rien. Les petits golems éclatent ; les gros s'effondrent presque sur place et leurs pièces restent plus longtemps. Les cailloux et les
   éclats qui volent autour sont ceux du jeu (dessinés par-dessus, comme avant). Aucune matière nouvelle : rien à préparer. */
function mesurerPieces(base) {   // pour chaque os : la boîte de ses sommets, dans le repère de l'os (c : son centre, d : ses demi-côtés)
  const P = {}, v = new THREE.Vector3(); base.updateMatrixWorld(true);
  base.traverse(x => {
    if (!x.isSkinnedMesh) return; const sk = x.skeleton, pos = x.geometry.attributes.position, si = x.geometry.attributes.skinIndex, sw = x.geometry.attributes.skinWeight;
    const boites = sk.bones.map(() => new THREE.Box3());
    for (let i = 0; i < pos.count; i++) {
      let b = si.getX(i), w = sw.getX(i);
      if (sw.getY(i) > w) { w = sw.getY(i); b = si.getY(i); } if (sw.getZ(i) > w) { w = sw.getZ(i); b = si.getZ(i); } if (sw.getW(i) > w) { w = sw.getW(i); b = si.getW(i); }
      v.fromBufferAttribute(pos, i).applyMatrix4(x.bindMatrix).applyMatrix4(sk.boneInverses[b]); boites[b].expandByPoint(v);
    }
    sk.bones.forEach((os, b) => { if (!boites[b].isEmpty()) P[os.name] = { c: boites[b].getCenter(new THREE.Vector3()), d: boites[b].getSize(new THREE.Vector3()).multiplyScalar(0.5) }; });
    /* Les triangles à cheval sur deux pièces (ou dont un sommet suit deux os à la fois : les articulations souples du rôdeur) s'étireraient
       en longues lames quand les pièces se séparent : la forme « du mort » est la même sans eux (mêmes sommets, une autre liste de triangles). */
    const idx = x.geometry.index, garde = [], maitre = new Int16Array(pos.count); let otes = 0;
    for (let i = 0; i < pos.count; i++) {
      let o = si.getX(i), w = sw.getX(i);
      if (sw.getY(i) > w) { w = sw.getY(i); o = si.getY(i); } if (sw.getZ(i) > w) { w = sw.getZ(i); o = si.getZ(i); } if (sw.getW(i) > w) { w = sw.getW(i); o = si.getW(i); }
      maitre[i] = w > 0.98 ? o : -1 - i;   // (un sommet partagé entre deux os : il ne va avec personne)
    }
    if (idx) {
      for (let t = 0; t < idx.count; t += 3) { const a = idx.getX(t), b = idx.getX(t + 1), c = idx.getX(t + 2); if (maitre[a] >= 0 && maitre[a] === maitre[b] && maitre[a] === maitre[c]) garde.push(a, b, c); else otes++; }
      if (otes) { const gm = x.geometry.clone(); gm.setIndex(garde); (P.__morts = P.__morts || {})[x.name || x.uuid] = gm; x.userData.cleMort = x.name || x.uuid; }
      (window.__pieces = window.__pieces || []).push([base.name || '', x.name, idx.count / 3, otes]);
    }
  });
  return P;
}
/* v : la vitesse des pièces vers l'extérieur ; haut : leur saut ; pousse : la poussée du coup (loin du Pisteur) ; tenue : le temps où les
   pièces restent au sol ; etale : le temps que met le golem à se défaire (0 : tout part d'un coup ; les gros : du haut vers le bas) */
const ECLAT = {
  petit: { v: 2.6, haut: 3.6, pousse: 1.6, tenue: 1.0, etale: 0, tourne: 1 },
  gros: { v: 1.5, haut: 2.2, pousse: 0.7, tenue: 2.6, etale: 0.28, tourne: 0.6 },
  colosse: { v: 2.4, haut: 2.6, pousse: 0.4, tenue: 3.4, etale: 0.7, tourne: 0.45 },
};
const ECLAT_DE = { dalle: 'gros', cuirasse: 'gros', mortier: 'gros', belier: 'gros', colosse: 'colosse' };
const GRAVITE = 13, _eq = new THREE.Quaternion(), _eq2 = new THREE.Quaternion(), _ea = new THREE.Vector3(), _ez = new THREE.Vector3(), _ev = new THREE.Vector3();
function eclater(R) {
  const g = R.g, F = ECLAT[ECLAT_DE[g.type] || 'petit'], Pc = R.B.pieces || {}, j = J();
  R.o.visible = true; if (R.boule) R.boule.visible = false;
  R.racine.updateMatrixWorld(true);
  const os = []; R.o.traverse(x => { if (x.isBone) os.push(x); });
  for (const b of os) R.racine.attach(b);   // (chaque os devient libre : rattaché au golem, à la même place et dans la même pose)
  if (Pc.__morts) R.o.traverse(x => { const gm = x.isSkinnedMesh && Pc.__morts[x.userData.cleMort]; if (gm) x.geometry = gm; });   // (sans les triangles à cheval sur deux pièces)
  let px = g.x - j.P.x, py = -(g.y - j.P.y); { const n = Math.hypot(px, py) || 1; px /= n; py /= n; }   // (loin du Pisteur ; le monde a y inversé)
  const E = R.eclat = { t: 0, p: [], F, fini: false, fin: 0, pouf: false }; let hmax = 0.01;
  for (const b of os) {
    const m = Pc[b.name]; if (!m) continue;
    if (b.scale.x < 0.01 || b === R.osFlammes) { b.scale.setScalar(1e-4); continue; }   // (une lance déjà partie, les flammes du colosse : elles s'éteignent)
    const s0 = b.scale.clone(), d = m.d.clone().multiply(s0), off = m.c.clone().multiply(s0), C = off.clone().applyQuaternion(b.quaternion).add(b.position);
    const mince = d.x <= d.y && d.x <= d.z ? new THREE.Vector3(1, 0, 0) : d.y <= d.z ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(0, 0, 1);
    const dir = new THREE.Vector3(C.x, C.y, 0), L = dir.length(), a = Math.random() * 6.283; if (L > 0.05) dir.multiplyScalar(1 / L); else dir.set(Math.cos(a), Math.sin(a), 0);
    const v = dir.multiplyScalar(F.v * (0.45 + Math.random() * 0.8)); v.x += px * F.pousse + (Math.random() - 0.5) * 0.8; v.y += py * F.pousse + (Math.random() - 0.5) * 0.8; v.z = F.haut * (0.3 + Math.random() * 0.7);
    E.p.push({ b, s0, off, C, v, q: b.quaternion.clone(), axe: new THREE.Vector3(Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5).normalize(), w: (3 + Math.random() * 7) * F.tourne,
      ep: Math.max(0.035, Math.min(d.x, d.y, d.z) * 0.85), mince, sol: 0, pose: false, h0: C.z, depart: 0, fin: 0 });
    hmax = Math.max(hmax, C.z);
  }
  /* les gros : ils se défont du haut vers le bas (la tête et les épaules d'abord, les jambes cèdent en dernier) ; chaque pièce disparaît à son tour */
  E.p.sort((a, b) => b.h0 - a.h0);
  E.p.forEach((p, i) => { p.depart = F.etale * (1 - p.h0 / hmax) * (0.7 + Math.random() * 0.6); p.fin = F.tenue + F.etale + 0.35 + i * 0.05 + Math.random() * 0.1; E.fin = Math.max(E.fin, p.fin + 0.4); });
  M.poussiere(g.x - j.DX, g.y, Math.atan2(g.y - j.P.y, g.x - j.P.x));
}
function majEclat(R, dt) {
  const E = R.eclat, g = R.g, j = J(); if (E.fini) { R.racine.visible = false; R.sh.visible = false; return; }
  E.t += dt; R.sh.material.opacity = Math.max(0, 1 - E.t * 3);
  for (const p of E.p) {
    if (E.t < p.depart) continue;   // (pas encore lâchée : elle tient en place)
    if (!p.pose) {
      p.v.z -= GRAVITE * dt; p.C.addScaledVector(p.v, dt);
      _eq.setFromAxisAngle(p.axe, p.w * dt); p.q.premultiply(_eq);
      if (p.C.z < p.ep && p.v.z < 0) {   // le sol : un rebond amorti, puis elle s'arrête
        p.C.z = p.ep; p.sol++; p.v.z *= -0.3; p.v.x *= 0.5; p.v.y *= 0.5; p.w *= 0.4;
        if (p.v.z < 1.0) { p.pose = true; p.v.set(0, 0, 0); p.w = 0; }
      }
    }
    if (p.sol) {   // elle se couche : son côté le plus mince se tourne vers le haut (sinon une jambe resterait plantée debout dans le sol)
      _ea.copy(p.mince).applyQuaternion(p.q); _ez.set(0, 0, _ea.z >= 0 ? 1 : -1); _eq.setFromUnitVectors(_ea, _ez); _eq2.identity().slerp(_eq, Math.min(1, dt * 9)); p.q.premultiply(_eq2);
    }
    const k = clamp((E.t - p.fin) / 0.4, 0, 1), sc = Math.max(1e-4, 1 - k * k);   // (à la fin : elle rétrécit jusqu'à rien)
    p.b.quaternion.copy(p.q).normalize(); p.b.scale.copy(p.s0).multiplyScalar(sc); p.b.position.copy(p.C).sub(_ev.copy(p.off).multiplyScalar(sc).applyQuaternion(p.b.quaternion));
    if (k > 0) p.b.position.z -= p.ep * k * 0.6;
  }
  if (!E.pouf && E.t > E.F.tenue + E.F.etale + 0.3) { E.pouf = true; M.poussiere(g.x - j.DX, g.y, Math.random() * 6.283); }   // (un peu de poussière quand les pièces s'en vont)
  if (E.t >= E.fin) { E.fini = true; R.racine.visible = false; R.sh.visible = false; }
}
function majGolem(R, dt, t) {
  const g = R.g, D = R.D, j = J();
  const vu = g.vuMaint !== false, fant = !vu && !g.jamaisVu;
  if (!vu && g.jamaisVu && g.etat !== 'mort') { R.racine.visible = false; R.sh.visible = false; return; }
  R.racine.visible = true; R.sh.visible = true;
  const x = (fant ? g.vx : g.x) - j.DX, y = fant ? g.vy : g.y;
  R.racine.position.copy(G(x, y, (g.z || 0) * 1.2)); R.sh.material.opacity = g.z > 0.1 ? 0.5 : 1;
  if (R.U) salle.majEclairage(R.U, x, y, (g.z || 0) * 1.2 + D.haut * 0.55);
  { /* (hors de l'image : on ne le dessine pas — ses milliers de triangles étaient calculés même quand on ne le voyait pas) */
    const E = window.__essai, a = E.ecran(x, y, 0), b = E.ecran(x, y, D.haut * 1.3), mg = Math.abs(a.y - b.y) * 1.6 + 40;
    R.o.visible = !(a.x < -mg || a.x > innerWidth + mg || b.y > innerHeight + mg || a.y < -mg);
  }
  if (R.boule) {   // (le cuirassé qui roule : sa boule tourne selon le chemin parcouru ; son corps debout est caché)
    const roule = g.etat === 'roule', d = R.bx === undefined ? 0 : Math.hypot(g.x - R.bx, g.y - R.by); R.bx = g.x; R.by = g.y;
    R.boule.visible = roule && R.o.visible; if (roule) { R.boule.rotation.x += d / R.bouleR; R.o.visible = false; }
  }
  { const a = R.tourne.rotation.z - Math.PI / 2, rc = D.recul || 0; R.sh.position.copy(G(x - Math.cos(-a) * rc, y - Math.sin(-a) * rc, 0.03)); if (D.ombre) R.sh.rotation.z = a; }   /* (son ombre suit son corps) */
  /* il tourne doucement vers où il regarde (le corps suit la direction du jeu) */
  const cible = Math.PI / 2 - g.fa; let da = cible - R.tourne.rotation.z; da = Math.atan2(Math.sin(da), Math.cos(da)); R.tourne.rotation.z += da * Math.min(1, dt * (g.etat === 'charge' || g.etat === 'roule' ? 30 : 10));
  /* la couleur : l'éclat quand il est touché ; pâle derrière un mur ; le fantôme du faucheur ; endormi ou sonné, un peu éteint */
  if (g.flash > R.flash + 0.3 && R.A.coup && !ATTAQUES.has(g.etat) && g.etat !== 'charge' && g.etat !== 'mort') { if (R.propre) { if (!R.un) R.un = { n: 'coup', t: 0 }; } else { uneFois(R, 'coup', 1.6); R.coupT = 0.35; } }
  R.flash = g.flash;
  const f = R.eclat ? Math.max(0, 0.9 - R.eclat.t * 3.5) : Math.max(g.flash || 0, 0), al = R.fin ? 1 - clamp((R.fin + 0.6 - (R.A.mort ? R.A.mort.getClip().duration / 1.4 : 0.6)) / 0.8, 0, 1) : fant ? 0.32 : g.fantome ? 0.35 : 1;
  for (const m of R.mats) {
    m.userData.ajout.value.setRGB(f * 0.9 + (g.fantome ? 0.12 : 0), f * 0.9 + (g.fantome ? 0.1 : 0), f * 0.9 + (g.fantome ? 0.3 : 0));
    const tr = al < 0.99; if (m.transparent !== tr) { m.transparent = tr; m.needsUpdate = true; } m.opacity = al; m.depthWrite = !tr;
  }
  if (!R.mx) {   // (le frondeur, sans squelette : il se balance un peu en marchant, se penche pour tirer)
    const pen = ATTAQUES.has(g.etat) ? -0.25 : 0; R.o.rotation.x += (pen - R.o.rotation.x) * Math.min(1, dt * 8);
    R.o.position.y = g.bouge ? Math.abs(Math.sin((g.marche || 0) * 3)) * 0.06 : 0;
    if (g.etat === 'mort') { R.racine.scale.setScalar(Math.max(0.01, 1 - (g.t || 0) * 1.6)); }
    return;
  }
  if (R.fumee) majFumee(R, dt, vu && g.etat !== 'mort' && R.o.visible);
  if (R.propre && (g.etat === 'mort' || R.eclat)) { if (!R.eclat) eclater(R); R.mort = true; return majEclat(R, dt); }   // (6 décembre : il tombe en morceaux)
  if (R.propre) return (D.bipede ? majBipede : majRodeur)(R, dt);
  /* les mouvements */
  let cibles;
  if (g.etat === 'mort') {
    if (!R.mort) { R.mort = true; uneFois(R, 'mort', 1.4); }
    cibles = { mort: R.A.mort ? 1 : 0, marche: R.A.mort ? 0 : 1 };
  } else if (g.etat === 'charge' || g.etat === 'roule') {
    if (D.fonce && R.A.attaque) { if (R.etat !== 'charge') { R.A.attaque.reset().play(); R.A.attaque.timeScale = 1.4; } cibles = { attaque: 1 }; }
    else { cibles = { marche: 1 }; R.A.marche.time = ((g.marche || 0) / R.B.pas.cycle * R.B.pas.T) % R.B.pas.T; }
    R.etat = 'charge';
  } else if (ATTAQUES.has(g.etat) && R.A.attaque) {
    const a = R.A.attaque, d = a.getClip().duration;
    if (R.etat !== 'attaque' || R.attEtat !== g.etat) { a.reset().play(); a.timeScale = 0; R.attT = 0; R.attEtat = g.etat; R.lance = false; }
    R.etat = 'attaque';
    /* l'élan suit la zone rouge qui se remplit (60 % du film) ; quand elle se fige, le coup part (le reste, à vitesse normale) */
    const z = g.zone;
    if (z && !z.fige && !R.lance) a.time = clamp(z.p, 0, 1) * 0.6 * d;
    else { R.lance = true; a.time = Math.min(d - 1e-3, Math.max(a.time, 0.6 * d * (z ? 1 : 0)) + dt * 1.25); }
    cibles = { attaque: 1 };
  } else {
    R.etat = g.bouge ? 'marche' : 'garde';
    if (R.coupT > 0 && R.A.coup) { R.coupT -= dt; cibles = { coup: 1 }; }
    else if (g.bouge || g.etat === 'entre') { cibles = { marche: 1 }; R.A.marche.time = ((g.marche || 0) / R.B.pas.cycle * R.B.pas.T) % R.B.pas.T; }
    else if (R.A.repos && !g.sonne && !g.dort) cibles = { repos: 1 };
    else cibles = { marche: 1 };   // (immobile : le film de la marche arrêté, les pieds posés)
  }
  poids(R, cibles, dt);
  R.mx.update(g.sonne > 0 || g.dort ? 0 : dt);
}

/* ---------------- le sol : les zones rouges, les regards, la piste (le dessin vu de haut du jeu) ---------------- */
let solPlan = null, solTex = null;
function preparerSol() {
  const j = J(); if (!j || solPlan) return;
  const MO = j.MO, W = MO.cnx * MO.cpas, H = MO.cny * MO.cpas;
  /* (5 décembre au soir : ce dessin est renvoyé à la carte graphique à chaque image. Avant, le navigateur devait d'abord le retourner de
     haut en bas et recalculer chacun de ses points (couleurs « non multipliées ») : le plus gros travail du programme à chaque image.
     Maintenant il part tel quel — pas retourné, couleurs déjà multipliées par leur transparence — et une petite matière le pose comme ça,
     le haut en bas remis à l'affichage. Le résultat à l'écran est le même, au point près.) */
  solTex = new THREE.CanvasTexture(j.solC); solTex.colorSpace = THREE.NoColorSpace; solTex.flipY = false; solTex.premultiplyAlpha = true; solTex.generateMipmaps = false; solTex.minFilter = THREE.LinearFilter;
  solPlan = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.ShaderMaterial({ uniforms: { map: { value: solTex } },
    vertexShader: 'varying vec2 vU; void main(){ vU = vec2(uv.x, 1.0 - uv.y); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform sampler2D map; varying vec2 vU; void main(){ gl_FragColor = texture2D(map, vU); }',
    transparent: true, depthWrite: false, toneMapped: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor }));
  solPlan.position.copy(G(MO.x0 - MO.dx + W / 2, MO.y0 + H / 2, 0.02)); solPlan.renderOrder = 3; solPlan.frustumCulled = false; monde.add(solPlan);
}

/* ---------------- ce qui vole : les javelots, les obus ; la dalle plantée ---------------- */
const MAT_JAV = new THREE.MeshStandardMaterial({ color: 0x9a7a4a, roughness: 0.6, emissive: 0x332211, emissiveIntensity: 0.4 });
const javs3 = new Map(), obus3 = new Map(), dalles3 = new Map();
/* (5 décembre au soir : chacun a ses matières à lui, éclairées par les lampes de la salle ; plus d'ombre portée : seul le Pisteur en fait une) */
function eclaire(o) { const U = salle.eclairage(); o.traverse(x => { if (x.isMesh && x.material && x.material.isMeshStandardMaterial) { x.material = x.material.clone(); salle.eclairer(x.material, U); x.castShadow = false; } }); o.userData.U = U; return o; }
function fabJavelot() {
  const m = new THREE.Group(), c = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.3, 6), MAT_JAV); c.rotation.z = Math.PI / 2; m.add(c);
  const p = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.22, 6), new THREE.MeshStandardMaterial({ color: 0xe0e6ee, metalness: 0.8, roughness: 0.3 })); p.rotation.z = -Math.PI / 2; p.position.x = 0.75; m.add(p);
  return eclaire(m);
}
function fabObus() { return eclaire(new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8), new THREE.MeshStandardMaterial({ color: 0x3a2a20, roughness: 0.8, emissive: 0xff5a10, emissiveIntensity: 0.9 }))); }
function fabDalle(large) {
  const Mo = modeles.dalle, p = Mo.base.clone(), haut = 1.25; p.scale.setScalar(haut / Mo.h0 * (Mo.base.scale.x || 1));
  const grp = new THREE.Group(), deb = new THREE.Group(); deb.rotation.x = Math.PI / 2; deb.add(p); grp.add(deb); grp.rotation.z = large ? 0 : Math.PI / 2;
  return eclaire(grp);
}
function majVolants(dt, t) {
  const j = J();
  for (const [k, m] of javs3) if (!j.javs.includes(k) || k.fini) { monde.remove(m); javs3.delete(k); }
  for (const q of j.javs) {
    if (q.fini) continue; let m = javs3.get(q);
    if (!m) { m = fabJavelot(); monde.add(m); javs3.set(q, m); }
    m.position.copy(G(q.x - j.DX, q.y, 0.85)); m.rotation.z = -q.a; salle.majEclairage(m.userData.U, q.x - j.DX, q.y, 0.85);
  }
  for (const [k, m] of obus3) if (!j.obus.includes(k) || k.fini) { monde.remove(m.s); monde.remove(m.l); obus3.delete(k); }
  for (const o of j.obus) {
    if (o.fini) continue; let m = obus3.get(o);
    if (!m) { const s = fabObus(), l = M.sprite(M.T_LUEUR.feu, 0.9, true); monde.add(s, l); m = { s, l }; obus3.set(o, m); }
    const k = clamp(o.t / o.dur, 0, 1), x = o.x0 + (o.x1 - o.x0) * k, y = o.y0 + (o.y1 - o.y0) * k, z = 1.2 + Math.sin(Math.PI * k) * 5.5 - k * 1.2;
    m.s.position.copy(G(x - j.DX, y, z)); m.l.position.copy(m.s.position); salle.majEclairage(m.s.userData.U, x - j.DX, y, z);
  }
  /* la dalle plantée par le porte-dalle : un vrai obstacle du jeu tant qu'elle tient debout */
  const plantees = j.OBS.filter(o => o.plantee || o.k === 'dalle');
  for (const [k, m] of dalles3) if (!plantees.includes(k)) { monde.remove(m); dalles3.delete(k); }
  for (const o of plantees) {
    let grp = dalles3.get(o);
    if (!grp) { if (!modeles.dalle) continue; grp = fabDalle(o.w > o.d); grp.position.copy(G(o.x - j.DX, o.y, 0)); monde.add(grp); dalles3.set(o, grp); }
    salle.majEclairage(grp.userData.U, o.x - j.DX, o.y, 0.7);
  }
}

/* ---------------- le Pisteur : il suit le Pisteur du jeu ---------------- */
const pil = { etat: '', vx: 0, vy: 0, v: 0, px: null, py: null, ombre: false, aterre: 0 };
function ombre3(on) {
  if (h.ombre === on) return; h.ombre = on; M.fumeeOmbre();
  for (const e of matsOmbre) e.o.material = on ? e.b : e.a;
}
/* (5 décembre, Romain : « c'est le mouvement qui est moche » → de nouveaux mouvements de la bibliothèque, « joli et clair » dans le temps
   du coup). Le coup du jeu part 0,08 s après l'appui (0,16 pour l'embuscade et le coup qui assomme) : l'élan entier (de a jusqu'au coup)
   est joué en t1 secondes, puis la suite (jusqu'à b) à la vitesse v. Mesuré sur la main droite (sa vitesse, sa hauteur) :
   1 : Charged_Slash (n° 242) : le grand balayage en tournant (la main la plus rapide à 1,20 s) ;
   2 : Weapon_Combo (n° 199), son 2e coup : la main au-dessus de la tête, puis le coup de haut en bas (2,25 s) ;
   3 : Weapon_Combo_2 (n° 241), son 1er coup : la main levée, puis la grande diagonale (1,15 s) ;
   l'embuscade : Sword_Judgment (n° 102) : il bondit et frappe en retombant (1,07 s). Le coup qui assomme ne change pas. */
const COUPS3 = {
  d1: { anim: 'd1', a: 0.80, impact: 1.22, b: 1.65, v: 1.0, t1: 0.14 },
  d2: { anim: 'd2', a: 1.80, impact: 2.25, b: 2.62, v: 1.0, t1: 0.14 },
  d3: { anim: 'd3', a: 0.55, impact: 1.15, b: 1.60, v: 0.75, t1: 0.14 },
  embuscade: { anim: 'emb', a: 0.55, impact: 1.07, b: 1.60, v: 1.2, t1: 0.22 },
};
function coup3(nom, rang) {
  const k = nom === 'dague' ? 'd' + rang : nom, N = COUPS3[k];
  if (N && actions[N.anim]) {
    const C = Object.assign({}, COUPS[k], N);
    h.coup = { nom, C, t: 0, tc: C.a, touche: false, fait: true, elan: 0, avance: 0 };
    const dg = M.dagueMain; if (dg) dg.visible = true;
    M.traineeDebut(nom === 'embuscade' ? 0xb27bff : 0xdff3ff); return;
  }
  const C0 = COUPS[k]; if (!C0 || !actions[C0.anim]) return;
  const frappe = nom === 'dague' ? 0.08 : 0.16, debut = Math.max(C0.a, C0.impact - (frappe + 0.04) * C0.v), C = Object.assign({}, C0, { a: debut });
  h.coup = { nom, C, t: 0, tc: debut, touche: false, fait: true, elan: 0, avance: 0 };
  const dg = M.dagueMain; if (dg) dg.visible = nom !== 'assomme';
  M.traineeDebut(nom === 'embuscade' ? 0xb27bff : 0xdff3ff);
}
C3.piloter = (dt, t) => {
  const j = J(); if (!j) return; const P = j.P;
  preparerSol();
  const nx = P.x - j.DX, ny = P.y;
  /* sa vitesse (pour choisir l'allure et le rythme des pieds) */
  if (pil.px === null) { pil.px = nx; pil.py = ny; }
  const d = Math.hypot(nx - pil.px, ny - pil.py), v = dt > 0 ? d / dt : 0; pil.px = nx; pil.py = ny;
  pil.v += (Math.min(v, 6) - pil.v) * Math.min(1, dt * 10);
  h.x = nx; h.y = ny; h.a = P.fa;
  /* l'ombre : la silhouette violette, accroupie */
  ombre3(P.fondu > 0.5 && P.etat !== 'aterre');
  /* les gestes : au début de chacun, son mouvement */
  const e = P.etat, neuf = e !== pil.etat || (e === 'dague' && P.t < pil.t);
  if (neuf) {
    if (e === 'dague') coup3('dague', P.rangCoup || 1);
    else if (e === 'embuscade' || e === 'assomme') coup3(e);
    else if (e === 'saut' || e === 'vol' || e === 'chaine') {
      if (h.coup) { h.coup = null; M.traineeFin(); }
      const a = e === 'chaine' ? Math.atan2(P.by - P.ay, P.bx - P.ax) : Math.atan2(P.vy || 0, P.vx || 0), L = e === 'chaine' ? Math.hypot(P.bx - P.ax, P.by - P.ay) : Math.hypot(P.vx || 0, P.vy || 0) * (P.dur || 0.32);
      let hm = 0; for (let s = 0; s <= L + 1e-6; s += 0.1) hm = Math.max(hm, M.solHaut(nx + Math.cos(a) * s, ny + Math.sin(a) * s));
      h.saut = { t: 0, a, fait: 0, pose: false, dist: L, haut: Math.max(e === 'saut' ? SAUT_HAUT : 0.5, hm + 0.35), jeu: e };
      M.poussiere(nx, ny, a + Math.PI);
    } else if (e === 'sautOmbre') { M.fumeeOmbre(); }
    if (pil.etat === 'sautOmbre') M.fumeeOmbre();
  }
  pil.etat = e; pil.t = P.t;
  /* en l'air : le film du saut suit le saut du jeu (il quitte le sol au début, retombe à la fin) */
  const S = h.saut;
  if (S) {
    if (S.jeu === e) {
      const k = clamp(P.t / Math.max(0.05, P.dur || 0.32), 0, 1), tc = SAUT.air[0] + k * (SAUT.air[1] - SAUT.air[0]);
      S.t = (tc - SAUT.depart) / SAUT.vitesse; corps.position.z = S.haut * Math.sin(Math.PI * k);
    } else {   // (posé : la fin du film, fondue dans la course)
      if (!S.pose) { S.pose = true; M.poussiere(nx, ny, h.a + Math.PI); corps.position.z = 0; }
      S.t += dt; if (SAUT.depart + S.t * SAUT.vitesse >= SAUT.fin) h.saut = null;
    }
  }
  if (h.coup && !(e === 'dague' || e === 'embuscade' || e === 'assomme') && h.coup.tc >= h.coup.C.impact) { /* (le geste finit tout seul) */ }
  if (h.coup && (e === 'saut' || e === 'plaque' || e === 'vol' || e === 'aterre' || e === 'sonne' || e === 'chaine')) { h.coup = null; M.traineeFin(); }
  /* l'allure */
  const enGeste = !!h.coup || !!(S && !S.pose);
  if (P.fondu > 0.5) loco.allure = pil.v > 0.25 ? 'furtif' : 'guet';
  else if (e === 'bandage') loco.allure = 'guet';
  else loco.allure = pil.v > 2.7 ? 'course' : pil.v > 0.25 ? 'marche' : 'garde';
  loco.v = enGeste ? Math.max(0, loco.v - 20 * dt) : pil.v;
  /* plaqué, à terre : il tombe à la renverse (le corps se couche) ; il se relève quand le jeu le libère */
  const couche = e === 'plaque' || e === 'aterre';
  pil.aterre += ((couche ? 1 : 0) - pil.aterre) * Math.min(1, dt * (couche ? 9 : 5));
  if (pil.aterre > 0.01 && !h.derap) {
    const dw = new THREE.Vector3(-Math.cos(h.a), Math.sin(h.a), 0);   // (il tombe en arrière)
    incline.quaternion.setFromAxisAngle(new THREE.Vector3(0, 0, 1).cross(dw).normalize(), 1.35 * doux(pil.aterre));
  } else if (!h.derap) incline.quaternion.identity();
};

/* ---------------- après le héros : les golems, le sol, les portes ---------------- */
C3.apres = (dt, t) => {
  const j = J(); if (!j) return;
  if (solTex && window.SOLMAJ !== C3.solMaj) { C3.solMaj = window.SOLMAJ; solTex.needsUpdate = true; }
  const vus = new Set();
  for (const g of j.G) { vus.add(g); let R = G3.get(g); if (!R) R = creer(g); if (R) majGolem(R, dt, t); }
  for (const [g, R] of G3) if (!vus.has(g)) {   // (le jeu l'a retiré : son corps finit de tomber, puis s'enfonce dans le sol et s'efface)
    if (R.eclat) { if (R.eclat.fini) oublier(R); else majGolem(R, dt, t); continue; }   // (ses morceaux finissent de tomber et de disparaître)
    if (g.etat !== 'mort' || !R.mort) { oublier(R); continue; }
    R.fin = (R.fin || 0) + dt; majGolem(R, dt, t);
    const D = R.A.mort ? R.A.mort.getClip().duration / 1.4 : 0.6, k = clamp((R.fin + 0.6 - D) / 0.8, 0, 1);
    R.racine.position.z -= k * 0.6 * R.D.haut; for (const m of R.mats) { if (!m.transparent) { m.transparent = true; m.needsUpdate = true; } m.opacity = 1 - k; m.depthWrite = false; }
    R.sh.material.opacity = 1 - k; if (k >= 1) oublier(R);
  }
  majVolants(dt, t);
  /* les portes des renforts : l'œil rouge s'allume, puis la porte s'ouvre (comme le jeu : alerte, porte) */
  const E = fondMat.uniforms.etat.value;
  C3.portes = C3.portes || [0, 0];
  for (let i = 0; i < 2; i++) {
    C3.portes[i] = j.alerte[i] || 0;
    const ouv = clamp(j.porte[i] * 1.6, 0, 1);
    if (i === 0) { E.x = ouv; E.z = Math.max(C3.portes[i], ouv * 0.4); } else { E.y = ouv; E.w = Math.max(C3.portes[i], ouv * 0.4); }
    const L = salle.portes[i]; if (L && L.l) L.l.intensity = 34 * Math.max(C3.portes[i], ouv * 0.4) * (0.8 + 0.2 * Math.sin(t * 9)) + 12 * ouv;
    if (L) L.t = -1;
  }
};
