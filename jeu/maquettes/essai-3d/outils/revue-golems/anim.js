// un .glb animé : la pose d'un mouvement à un instant, vue de trois quarts (pour vérifier les mouvements image par image)
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
let r, scene, cam, mx, g, acts = {};
window.charger = async (url) => {
  const W = 640, H = 480; r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); r.setPixelRatio(1); document.body.appendChild(r.domElement);
  r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping;
  scene = new THREE.Scene(); scene.background = new THREE.Color(0x30343e);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x404050, 1.8)); const d = new THREE.DirectionalLight(0xffffff, 2.2); d.position.set(3, 6, 5); scene.add(d);
  const sol = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), new THREE.MeshStandardMaterial({ color: 0x55504a })); sol.rotation.x = -Math.PI / 2; scene.add(sol);
  g = await new GLTFLoader().loadAsync(url); scene.add(g.scene); mx = new THREE.AnimationMixer(g.scene);
  for (const a of g.animations) acts[a.name] = mx.clipAction(a);
  cam = new THREE.PerspectiveCamera(30, W / H, 0.01, 50); return g.animations.map(a => [a.name, a.duration]);
};
window.poser = (nom, t, az, el, dist, yc, cache) => {
  for (const k in acts) { acts[k].stop(); }
  const a = acts[nom]; a.play(); a.paused = false; mx.setTime(0); a.time = t; mx.update(0);
  const D = dist || 1.6, A = az ?? 0.9, E = el ?? 0.25; const Y = yc ?? 0.25; cam.position.set(Math.sin(A) * D * Math.cos(E), Y + 0.05 + Math.sin(E) * D, Math.cos(A) * D * Math.cos(E)); cam.lookAt(0, Y, 0);
  if (cache !== undefined) g.scene.traverse(o => { if (o.isBone && o.name === cache[0]) o.scale.setScalar(cache[1]); });   // (cacher une pièce : son os réduit à rien)
  r.render(scene, cam); return true;
};
window.pret = true;
