/* (R, 7 déc. 19 h 46) La partie de Raban qu'il faut viser, pour le joueur qui a l'info : « plus clair que juste un petit éclair… toute la
   jambe différente du corps… avec des petites lueurs dorées, parce que peut-être qu'il y a Elyra qui donne des indices ».
   Tout le membre devient doré : la lumière d'Elyra (or) monte en ondes le long du membre, ses bords brillent, son rouge s'éteint,
   et des paillettes dorées flottent autour. Seulement sur la tablette qui a l'info (comme avant). */
import * as THREE from 'three';

// les os de Raban → les six parties du jeu (même sens que OS_PART dans monde.js : « gauche » = à gauche de l'écran = son bras droit)
const PART_OS = {
  tete: ['neck', 'Head', 'head_end', 'headfront'],
  torse: ['Hips', 'Spine', 'Spine01', 'Spine02', 'LeftShoulder', 'RightShoulder'],
  brasG: ['RightArm', 'RightForeArm', 'RightHand'],
  brasD: ['LeftArm', 'LeftForeArm', 'LeftHand'],
  jambeG: ['RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase'],
  jambeD: ['LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase'],
};
// les chaînes d'os le long desquelles flottent les paillettes
const CHAINE = {
  tete: ['neck', 'Head', 'head_end'], torse: ['Hips', 'Spine', 'Spine01', 'Spine02', 'neck'],
  brasG: ['RightShoulder', 'RightArm', 'RightForeArm', 'RightHand'], brasD: ['LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand'],
  jambeG: ['RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase'], jambeD: ['LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase'],
};
const ORDRE = ['tete', 'torse', 'brasG', 'brasD', 'jambeG', 'jambeD'];
const RAYON = { tete: 0.16, torse: 0.26, brasG: 0.11, brasD: 0.11, jambeG: 0.14, jambeD: 0.14 };

// les uniformes partagés par le corps, les enveloppes rouges et la couche d'or
export const OR = { uSelA: { value: new THREE.Vector3() }, uSelB: { value: new THREE.Vector3() }, uOr: { value: 0 }, uTo: { value: 0 } };

// chaque sommet : combien il appartient à chaque partie (la somme des poids de ses os) → deux attributs vec3
export function marquerParties(mesh) {
  const g = mesh.geometry, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, n = si.count;
  if (g.attributes.aPA) return;
  const partDOs = mesh.skeleton.bones.map(b => { for (let k = 0; k < 6; k++) if (PART_OS[ORDRE[k]].includes(b.name)) return k; return 1; });
  const A = new Float32Array(n * 3), B = new Float32Array(n * 3);
  for (let v = 0; v < n; v++) {
    for (let j = 0; j < 4; j++) {
      const w = sw.getComponent(v, j); if (!w) continue;
      const k = partDOs[si.getComponent(v, j)]; if (k < 3) A[v * 3 + k] += w; else B[v * 3 + k - 3] += w;
    }
  }
  g.setAttribute('aPA', new THREE.BufferAttribute(A, 3)); g.setAttribute('aPB', new THREE.BufferAttribute(B, 3));
}

// le morceau de shader commun : la part du sommet qui appartient à la partie choisie
const DECL_V = 'attribute vec3 aPA; attribute vec3 aPB; uniform vec3 uSelA; uniform vec3 uSelB; varying float vPart; varying vec3 vPosO;\n';
const CALC_V = '\n vPart = clamp(dot(aPA, uSelA) + dot(aPB, uSelB), 0.0, 1.0); vPosO = position;';
function brancher(sh) { sh.uniforms.uSelA = OR.uSelA; sh.uniforms.uSelB = OR.uSelB; sh.uniforms.uOr = OR.uOr; sh.uniforms.uTo = OR.uTo; }

// le corps de Raban : le membre choisi devient doré (lumière propre, en ondes qui montent)
export function dorerCorps(mat) {
  const avant = mat.onBeforeCompile;
  mat.onBeforeCompile = (sh, r) => {
    if (avant) avant(sh, r);
    brancher(sh);
    sh.vertexShader = DECL_V + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>' + CALC_V);
    sh.fragmentShader = 'uniform float uOr; uniform float uTo; varying float vPart; varying vec3 vPosO;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>',
      `#include <emissivemap_fragment>
       float mOr = smoothstep(0.3, 0.75, vPart) * uOr;
       float ondeOr = 0.5 + 0.5 * sin(vPosO.y * 26.0 - uTo * 4.5);
       diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.55, 0.38, 0.1), mOr * 0.8);   // de l'or sombre (la lumière rouge de la salle s'y ajoute)
       totalEmissiveRadiance = mix(totalEmissiveRadiance, vec3(0.75, 0.48, 0.1) * (0.3 + 0.35 * ondeOr), mOr);`);
  };
  mat.customProgramCacheKey = () => 'raban-or';
  mat.needsUpdate = true;
}

// les enveloppes rouges : elles s'effacent sur le membre doré (le rouge ne le cache plus)
export function eteindreRouge(sh) {
  brancher(sh);
  sh.vertexShader = DECL_V + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>' + CALC_V);
  sh.fragmentShader = 'uniform float uOr; varying float vPart; varying vec3 vPosO;\n' + sh.fragmentShader.replace('#include <dithering_fragment>',
    '#include <dithering_fragment>\n gl_FragColor.rgb *= 1.0 - 0.9 * smoothstep(0.3, 0.75, vPart) * uOr;');
}

// la couche d'or : une enveloppe dorée un peu gonflée autour du membre (bords brillants, ondes qui montent, scintillement)
export function coucheOr(mesh) {
  const mat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
  mat.onBeforeCompile = sh => {
    brancher(sh);
    sh.vertexShader = DECL_V + 'varying vec3 vNrmO; varying vec3 vVueO;\n' + sh.vertexShader
      .replace('#include <skinning_vertex>', '#include <skinning_vertex>' + CALC_V + '\n transformed += normalize(objectNormal) * 0.035 * vPart;')
      .replace('#include <project_vertex>', '#include <project_vertex>\n vNrmO = normalize(transformedNormal); vVueO = normalize(-mvPosition.xyz);');
    sh.fragmentShader = 'uniform float uOr; uniform float uTo; varying float vPart; varying vec3 vPosO; varying vec3 vNrmO; varying vec3 vVueO;\n' +
      'float hOr(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }\n' + sh.fragmentShader
      .replace('vec4 diffuseColor = vec4( diffuse, opacity );',
        `float mOr = smoothstep(0.3, 0.8, vPart) * uOr;
         float fr = pow(1.0 - abs(dot(normalize(vNrmO), normalize(vVueO))), 1.8);
         float onde = pow(0.5 + 0.5 * sin(vPosO.y * 26.0 - uTo * 4.5), 3.0);
         vec3 cel = floor(vPosO * 60.0); float sc = step(0.94, hOr(cel)) * (0.5 + 0.5 * sin(uTo * 9.0 + hOr(cel + 3.1) * 40.0));
         vec4 diffuseColor = vec4(vec3(1.0, 0.68, 0.16) * (0.04 + 0.75 * fr + 0.22 * onde) * mOr + vec3(1.0, 0.85, 0.45) * sc * mOr * 0.8, 1.0);`);
  };
  const e = new THREE.SkinnedMesh(mesh.geometry, mat); e.bind(mesh.skeleton, mesh.bindMatrix); e.frustumCulled = false; e.renderOrder = 5; e.userData.env = true;
  mesh.parent.add(e); return e;
}

// les paillettes dorées qui flottent autour du membre (la lumière d'Elyra)
export function Paillettes(scene, rondTex) {
  const N = 70, pos = new Float32Array(N * 3), tai = new Float32Array(N), alp = new Float32Array(N);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('taille', new THREE.BufferAttribute(tai, 1)); g.setAttribute('alpha', new THREE.BufferAttribute(alp, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uTex: { value: rondTex }, uEch: { value: 300 } },
    vertexShader: 'attribute float taille; attribute float alpha; varying float vA; uniform float uEch; void main(){ vA = alpha; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = taille * uEch / -mv.z; }',
    fragmentShader: 'uniform sampler2D uTex; varying float vA; void main(){ float a = texture2D(uTex, gl_PointCoord).a * vA; gl_FragColor = vec4(vec3(1.0, 0.68, 0.18) * a + vec3(1.0, 0.9, 0.6) * pow(a, 3.0) * 0.7, a); }' });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false; pts.renderOrder = 6; pts.visible = false; scene.add(pts);
  const P = []; for (let i = 0; i < N; i++) P.push({ age: 1 + Math.random(), vie: 1, s: 0, u: 0, a: 0, r: 0, dy: 0, ph: 0 });
  const A = new THREE.Vector3(), B = new THREE.Vector3();
  return {
    maj(perso, nom, force, taille, cam, H, dt, t) {
      pts.visible = force > 0.01 && !!nom && !!perso; if (!pts.visible) return;
      const ch = CHAINE[nom].filter(o => perso.os[o]); if (ch.length < 1) { pts.visible = false; return; }
      m.uniforms.uEch.value = cam.projectionMatrix.elements[5] * H / 2 * 0.02 * 50;
      for (let i = 0; i < N; i++) {
        const q = P[i]; q.age += dt / q.vie;
        if (q.age >= 1) { q.age = Math.random() * 0.2; q.vie = 0.9 + Math.random() * 0.9; q.s = Math.floor(Math.random() * Math.max(1, ch.length - 1)); q.u = Math.random();
          q.a = Math.random() * Math.PI * 2; q.r = (0.6 + 0.7 * Math.random()) * RAYON[nom]; q.dy = 0.15 + 0.3 * Math.random(); q.ph = Math.random() * 7; }
        perso.os[ch[q.s]].getWorldPosition(A); perso.os[ch[Math.min(ch.length - 1, q.s + 1)]].getWorldPosition(B); A.lerp(B, q.u);
        const r = q.r * taille, a = q.a + q.age * 1.6;
        pos[i * 3] = A.x + Math.cos(a) * r; pos[i * 3 + 1] = A.y + q.dy * q.age * taille; pos[i * 3 + 2] = A.z + Math.sin(a) * r;
        tai[i] = (0.035 + 0.03 * Math.sin(t * 7 + q.ph) ** 2) * taille;
        alp[i] = Math.sin(Math.PI * q.age) * (0.55 + 0.45 * Math.sin(t * 11 + q.ph)) * force;
      }
      g.attributes.position.needsUpdate = g.attributes.taille.needsUpdate = g.attributes.alpha.needsUpdate = true;
    },
    cacher() { pts.visible = false; },
  };
}

// chaque image : quelle partie (−1 : aucune), en fondu
const etatOr = { k: 0, nom: null };
export function majOr(i, dt, t) {
  const voulu = i >= 0 ? ORDRE[i] : null;
  if (voulu && voulu !== etatOr.nom) { if (etatOr.k < 0.05 || !etatOr.nom) etatOr.nom = voulu; }
  const cible = voulu && voulu === etatOr.nom ? 1 : 0;
  etatOr.k += (cible - etatOr.k) * Math.min(1, dt * (cible ? 5 : 7));
  if (etatOr.k < 0.01 && !voulu) etatOr.nom = null;
  const j = etatOr.nom ? ORDRE.indexOf(etatOr.nom) : -1;
  OR.uSelA.value.set(j === 0 ? 1 : 0, j === 1 ? 1 : 0, j === 2 ? 1 : 0); OR.uSelB.value.set(j === 3 ? 1 : 0, j === 4 ? 1 : 0, j === 5 ? 1 : 0);
  OR.uOr.value = etatOr.k; OR.uTo.value = t;
  return etatOr;
}
