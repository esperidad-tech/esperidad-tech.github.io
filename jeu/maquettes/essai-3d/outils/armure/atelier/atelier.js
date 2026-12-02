// atelier.js : un petit atelier pour regarder des modèles 3D sous tous les angles (vues droites, sans perspective), seuls ou superposés,
// au repos ou dans un mouvement. Sert à assembler l'armure en pièces et à la comparer à l'ancienne.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
const can = document.getElementById('c'); const W = 900, H = 1100; can.width = W; can.height = H;
const r = new THREE.WebGLRenderer({ canvas: can, antialias: true, preserveDrawingBuffer: true }); r.setPixelRatio(1); r.setSize(W, H, false);
r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.NoToneMapping;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x5a6070);
scene.add(new THREE.HemisphereLight(0xffffff, 0x555566, 1.4));
const pm = new THREE.PMREMGenerator(r); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.6;
const soleil = new THREE.DirectionalLight(0xffffff, 1.6); scene.add(soleil, soleil.target);
const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.01, 100);
const objets = {};
window.charger = (nom, url, opt) => new Promise((ok, ko) => new GLTFLoader().load(url, g => {
  opt = opt || {}; if (objets[nom]) scene.remove(objets[nom].racine);
  const m = g.scene; m.traverse(o => { if (o.isMesh) { o.frustumCulled = false; if (opt.fantome) { o.material = new THREE.MeshBasicMaterial({ color: opt.fantome, wireframe: true, transparent: true, opacity: 0.35 }); } else if (opt.lueurs) { o.material = new THREE.MeshBasicMaterial({ map: o.material.emissiveMap, side: THREE.DoubleSide }); } else if (opt.uni) { o.material = new THREE.MeshStandardMaterial({ color: opt.uni, roughness: 0.7, metalness: 0.1 }); } } });
  m.traverse(o => { if (o.userData && o.userData.suit) o.userData.q0 = o.quaternion.clone(); });   // (les suiveurs : épaulières…)
  scene.add(m); m.updateMatrixWorld(true);
  const b = new THREE.Box3().setFromObject(m); let tri = 0; m.traverse(o => { if (o.isMesh) tri += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; });
  objets[nom] = { racine: m, anims: g.animations, mix: null };
  ok({ min: b.min.toArray().map(x => +x.toFixed(3)), max: b.max.toArray().map(x => +x.toFixed(3)), triangles: tri, animations: g.animations.length });
}, undefined, ko));
window.poser = (nom, url, t) => new Promise((ok, ko) => new GLTFLoader().load(url, a => {   // le mouvement d'un autre fichier, à l'instant t
  const O = objets[nom]; const c = a.animations[0]; O.mix = new THREE.AnimationMixer(O.racine); const act = O.mix.clipAction(c); act.play(); O.mix.setTime(t);
  O.racine.traverse(o => { if (o.userData && o.userData.suit) { const c = O.racine.getObjectByName(o.userData.suit); if (c) o.quaternion.copy(o.userData.q0).slerp(c.quaternion, o.userData.part); } });   // (un suiveur ne suit qu'en partie son os)
  O.racine.updateMatrixWorld(true); ok(c.duration);
}, undefined, ko));
window.montrer = (nom, oui) => { if (objets[nom]) objets[nom].racine.visible = oui; };
window.vue = (quoi, centre, demi) => {   // quoi : face, dos, gauche, droite, dessus, tq (trois quarts), tqd (trois quarts dos) ; centre [x, y, z] ; demi : demi-hauteur vue
  const D = { face: [0, 0, 1], dos: [0, 0, -1], gauche: [1, 0, 0], droite: [-1, 0, 0], dessus: [0, 1, 0.001], tq: [0.7, 0.35, 0.8], tqd: [-0.7, 0.35, -0.8], tqg: [-0.7, 0.35, 0.8] }[quoi];
  const c = new THREE.Vector3(...centre), d = new THREE.Vector3(...D).normalize();
  cam.position.copy(c).addScaledVector(d, 20); cam.up.set(0, 1, 0); cam.lookAt(c);
  cam.top = demi; cam.bottom = -demi; cam.right = demi * W / H; cam.left = -demi * W / H; cam.updateProjectionMatrix();
  soleil.position.copy(c).addScaledVector(d, 10).add(new THREE.Vector3(3, 6, 2)); soleil.target.position.copy(c);
  r.render(scene, cam);
};
window.pret = true;
