// vues orthographiques d'un .glb (profil, dessus, face), avec une grille tous les 0,05 : pour placer les articulations à la main
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
window.vue = async (url, axe, S) => {
  const W = 1400, H = 900;
  const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); r.setPixelRatio(1); document.body.appendChild(r.domElement);
  r.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x202530);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x505060, 2.2)); const d = new THREE.DirectionalLight(0xffffff, 1.5); d.position.set(2, 3, 4); scene.add(d);
  const g = await new GLTFLoader().loadAsync(url); scene.add(g.scene);
  const s = S || 0.6, cam = new THREE.OrthographicCamera(-s * W / H, s * W / H, s, -s, -10, 10);
  if (axe === 'profil') cam.position.set(5, 0, 0); else if (axe === 'dessus') { cam.position.set(0, 5, 0); cam.up.set(1, 0, 0); } else cam.position.set(0, 0, 5);
  cam.lookAt(0, 0, 0);
  // la grille
  const pts = []; for (let v = -1; v <= 1.0001; v += 0.05) { const a = Math.abs(Math.round(v * 20) % 4) === 0;
    if (axe === 'profil') { pts.push(0.3, v, -1, 0.3, v, 1, 0.3, -1, v, 0.3, 1, v); } else if (axe === 'dessus') { pts.push(v, 0.4, -1, v, 0.4, 1, -1, 0.4, v, 1, 0.4, v); } else { pts.push(v, -1, 0.6, v, 1, 0.6, -1, v, 0.6, 1, v, 0.6); } }
  const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
  scene.add(new THREE.LineSegments(gg, new THREE.LineBasicMaterial({ color: 0x00ffcc, transparent: true, opacity: 0.25 })));
  r.render(scene, cam); return true;
};
window.pret = true;
