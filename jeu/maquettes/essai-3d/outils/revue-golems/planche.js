// une planche de plusieurs .glb côte à côte (une vue de trois quarts chacun) : pour montrer des modèles avant de les animer
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
window.planche = async (liste, cols, T, az, el) => {
  const rows = Math.ceil(liste.length / cols), W = cols * T, H = rows * T;
  const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); r.setPixelRatio(1); document.body.appendChild(r.domElement);
  r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping; r.setScissorTest(true);
  for (let i = 0; i < liste.length; i++) {
    const scene = new THREE.Scene(); scene.background = new THREE.Color(0x30343e);
    scene.add(new THREE.HemisphereLight(0xffffff, 0x404050, 1.7)); const d = new THREE.DirectionalLight(0xffffff, 2.4); d.position.set(3, 6, 5); scene.add(d);
    const d2 = new THREE.DirectionalLight(0xbfd0ff, 0.8); d2.position.set(-4, 3, -4); scene.add(d2);
    const g = await new GLTFLoader().loadAsync(liste[i].url); const m = g.scene; const pivot = new THREE.Group(); pivot.add(m);
    if (liste[i].rx) m.rotation.x = liste[i].rx; pivot.rotation.y = liste[i].rot || 0;
    const box = new THREE.Box3().setFromObject(pivot), size = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3()); pivot.position.sub(c); scene.add(pivot);
    const cam = new THREE.PerspectiveCamera(24, 1, 0.01, 200), dist = Math.max(size.x, size.y, size.z) * (liste[i].d || 2.7), a = az ?? 0.6, e = el ?? 0.22;
    cam.position.set(Math.sin(a) * dist * Math.cos(e), Math.sin(e) * dist, Math.cos(a) * dist * Math.cos(e)); cam.lookAt(0, 0, 0);
    const x = (i % cols) * T, y = H - T - Math.floor(i / cols) * T; r.setViewport(x, y, T, T); r.setScissor(x, y, T, T); r.render(scene, cam);
  }
  return true;
};
window.pret = true;
