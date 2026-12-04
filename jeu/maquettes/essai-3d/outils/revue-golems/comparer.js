// deux vues en grand d'un .glb : trois-quarts face (à hauteur de chien) et la vue du jeu (de haut, comme la caméra de la salle)
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
window.voir2 = async (url, rot) => {
  const W = 1400, H = 700;
  const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  r.setSize(W, H); r.setPixelRatio(1); document.body.appendChild(r.domElement);
  r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping;
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x30343e);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x404050, 1.7));
  const d = new THREE.DirectionalLight(0xffffff, 2.4); d.position.set(3, 6, 5); scene.add(d);
  const d2 = new THREE.DirectionalLight(0xbfd0ff, 0.8); d2.position.set(-4, 3, -4); scene.add(d2);
  const g = await new GLTFLoader().loadAsync(url); const m = g.scene; m.rotation.y = rot || 0;
  const box = new THREE.Box3().setFromObject(m); const size = box.getSize(new THREE.Vector3()); const c = box.getCenter(new THREE.Vector3());
  m.position.sub(c); scene.add(m);
  const cam = new THREE.PerspectiveCamera(24, (W / 2) / H, 0.01, 200);
  const dist = Math.max(size.x, size.y, size.z) * 2.6;
  r.setScissorTest(true);
  [[0.75, 0.12], [0.5, 0.75]].forEach(([a, el], i) => {
    cam.position.set(Math.sin(a) * dist * Math.cos(el), Math.sin(el) * dist, Math.cos(a) * dist * Math.cos(el)); cam.lookAt(0, 0, 0);
    r.setViewport(i * W / 2, 0, W / 2, H); r.setScissor(i * W / 2, 0, W / 2, H); r.render(scene, cam);
  });
  return true;
};
window.pret = true;
