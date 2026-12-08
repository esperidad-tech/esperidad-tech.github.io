/* ==========================================================
   (v9, Romain 8 déc. 0 h 24 : « fabrique-moi la phase 3 avec le cristal ») — LE CRISTAL DE RABAN, EN 3D
   Raban enferme un héros dans un cristal, au centre de la salle (là où il était) : le même cristal que celui qui le tenait prisonnier.
   Un amas de prismes rouge sombre, presque transparent (on voit le héros dedans), des arêtes qui brillent, des reflets qui passent ;
   il pousse du sol en 1 s ; il se fissure peu à peu pendant 25 s (c'est son horloge : pas de chiffres) ; puis il éclate (les éclats :
   dessin3d-corps.js). Une lumière rose-rouge à l'intérieur éclaire le prisonnier.
   ========================================================== */
import * as THREE from 'three';

function prisme(r, h) {   // un prisme à six faces, la pointe en haut, ses faces nettes (une normale par face)
  const pts = [new THREE.Vector2(0, 0), new THREE.Vector2(r * 0.92, 0), new THREE.Vector2(r, h * 0.08), new THREE.Vector2(r * 0.97, h * 0.66), new THREE.Vector2(r * 0.62, h * 0.86), new THREE.Vector2(0, h)];
  const g = new THREE.LatheGeometry(pts, 6).toNonIndexed(); g.computeVertexNormals(); return g;
}
export function Cristal(scene) {
  const U = { uT: { value: 0 }, uFente: { value: 0 }, uFort: { value: 1 }, uPouls: { value: 0 }, uVoile: { value: 1 } };
  const vs = 'varying vec3 vN; varying vec3 vV; varying vec3 vP; void main(){ vP = position; vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }';
  const fs = (dos) => `
    uniform float uT, uFente, uFort, uPouls, uVoile; varying vec3 vN; varying vec3 vV; varying vec3 vP;
    float h31(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
    void main(){
      vec3 n = normalize(vN), v = normalize(vV);
      float fr = pow(1.0 - abs(dot(n, v)), 2.2);
      // les reflets qui passent sur les faces (une bande de lumière qui monte)
      float bande = smoothstep(0.9, 1.0, sin(vP.y * 3.0 - uT * 1.7 + vP.x * 2.0) * 0.5 + 0.5);
      float scint = pow(max(0.0, dot(reflect(-v, n), normalize(vec3(0.3, 0.8, 0.5)))), 28.0);
      // les fissures : des lignes qui apparaissent par morceaux, de plus en plus nombreuses (uFente : 0 → 1)
      float n1 = sin(vP.x * 5.3 + sin(vP.y * 2.7) * 1.6 + vP.z * 2.1) * sin(vP.y * 4.1 + vP.z * 3.3 + sin(vP.x * 3.0));
      float trait = 1.0 - smoothstep(0.0, 0.045, abs(n1));
      float morceau = step(h31(floor(vP * vec3(2.2, 1.6, 2.2))), uFente * 1.1);
      float fente = trait * morceau;
      vec3 rouge = vec3(0.55, 0.03, 0.08), rose = vec3(1.0, 0.45, 0.55), blanc = vec3(1.0, 0.92, 0.95);
      vec3 col = (mix(rouge, rose, fr) * (${dos ? '0.55' : '1.0'}) + blanc * (scint * 0.8 + bande * 0.3 * fr)) * uVoile + vec3(1.0, 0.85, 0.9) * fente * (1.4 + 1.2 * uPouls);
      float a = (${dos ? '0.05 + 0.2 * fr' : '0.05 + 0.65 * pow(fr, 1.4)'} + scint * 0.25) * uVoile + fente * 0.7;   // (v10) presque rien au milieu des faces : on voit le héros dedans
      gl_FragColor = vec4(col * uFort, clamp(a * uFort, 0.0, 1.0));
      #include <colorspace_fragment>
    }`;
  const matDos = new THREE.ShaderMaterial({ uniforms: U, vertexShader: vs, fragmentShader: fs(true), transparent: true, depthWrite: false, side: THREE.BackSide, toneMapped: false });
  const matFace = new THREE.ShaderMaterial({ uniforms: U, vertexShader: vs, fragmentShader: fs(false), transparent: true, depthWrite: false, side: THREE.FrontSide, toneMapped: false });
  const matArete = new THREE.LineBasicMaterial({ color: 0xffb8c8, transparent: true, opacity: 0.6, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
  const g = new THREE.Group(); g.visible = false; scene.add(g);
  const pousse = new THREE.Group(); g.add(pousse);
  // le grand prisme (le héros est dedans) et des éclats autour, penchés vers l'extérieur
  const morceaux = [[0, 0, 0, 0, 0.5, 1.75], [0.42, 0.1, 0.5, -0.32, 0.26, 0.95], [-0.45, -0.02, -0.4, 0.3, 0.24, 0.85], [0.18, 0.45, 0.18, 0.5, 0.2, 0.7],
    [-0.2, -0.42, -0.25, -0.45, 0.22, 0.75], [0.5, -0.35, 0.3, 0.42, 0.16, 0.55], [-0.5, 0.36, -0.45, -0.2, 0.17, 0.6]];
  morceaux.forEach(([x, z, rz, rx, r, h]) => {
    const geo = prisme(r, h);
    const d = new THREE.Mesh(geo, matDos), f = new THREE.Mesh(geo, matFace);
    d.renderOrder = 5; f.renderOrder = 6;
    const ar = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 32), matArete); ar.renderOrder = 7;   // les arêtes, qui brillent : on lit un vrai cristal
    const m = new THREE.Group(); m.add(d); m.add(f); m.add(ar); m.position.set(x, -0.02, z); m.rotation.set(rx, 0, rz); m.rotation.y = x * 2.1;
    pousse.add(m);
  });
  const lum = new THREE.PointLight(0xff4a66, 0, 4.5, 1.6); lum.position.set(0, 0.8, 0.25); g.add(lum);
  const lumH = new THREE.PointLight(0xffe6ee, 0, 2.2, 1.2); lumH.position.set(0, 0.7, 0.55); g.add(lumH);   // (v10) le héros éclairé de face, dans le cristal
  // le halo au sol, sous le cristal
  const halo = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), gr = x.createRadialGradient(64, 64, 4, 64, 64, 63);
    gr.addColorStop(0, 'rgba(255,90,120,0.9)'); gr.addColorStop(0.45, 'rgba(255,40,70,0.35)'); gr.addColorStop(1, 'rgba(255,20,40,0)'); x.fillStyle = gr; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
  const sol = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 3.2), new THREE.MeshBasicMaterial({ map: halo, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
  sol.rotation.x = -Math.PI / 2; sol.position.y = 0.02; sol.renderOrder = 2; g.add(sol);
  return {
    groupe: g,
    // k : sa pousse (0 → 1) ; fente : ses fissures (0 → 1) ; t : l'horloge ; pos : là où il est (dans la 3D) ;
    // (v10) fissures : le cristal est filmé (monde.js) ; d'ici, on ne garde que ses fissures qui s'étendent (son horloge), à la taille du cristal filmé
    maj(visible, pos, k, fente, t, fondu, fissures) {
      g.visible = visible; if (!visible) { lum.intensity = 0; lumH.intensity = 0; return; }
      const f = fondu === undefined ? 1 : fondu;
      g.position.copy(pos);
      const s = k < 1 ? Math.min(1.08, 1.0 - Math.pow(1 - k, 3) + 0.08 * Math.sin(k * Math.PI)) : 1;
      const ex = fissures ? 0.92 : 1, ey = fissures ? 1.15 : 1;
      pousse.scale.set((0.6 + 0.4 * s) * ex, Math.max(0.001, s) * ey, (0.6 + 0.4 * s) * ex); U.uVoile.value = fissures ? 0.1 : 1;
      pousse.visible = !fissures;   // (v11) le cristal est l'image détourée (monde.js) : d'ici, seulement sa lumière
      U.uT.value = t; U.uFente.value = fente; U.uFort.value = f; g.visible = f > 0.01;
      const pouls = fente > 0.82 ? Math.pow(Math.sin(t * (6 + 10 * (fente - 0.82) / 0.18)) * 0.5 + 0.5, 2) : 0;   // (il bat de plus en plus vite juste avant d'éclater)
      U.uPouls.value = pouls; matArete.opacity = (fissures ? 0 : 0.55 + 0.4 * pouls) * f;
      lum.intensity = (3 + 3 * fente + 4 * pouls) * Math.min(1, s) * f; lumH.intensity = (fissures ? 2.5 : 5) * Math.min(1, s) * f;
      sol.material.opacity = (fissures ? 0.3 : 0.55) * Math.min(1, s) * (0.85 + 0.15 * Math.sin(t * 3)) * f;
    }
  };
}
