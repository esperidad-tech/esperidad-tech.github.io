/* ---------- les bruits de pas du Pisteur ----------
   (Romain, 9 déc., 12 h 57 : « tu mets aussi la phase 1 du pisteur, la phase 2 du pisteur. Tu mets aussi les bruits de pas pour lui, tu lui
   fabriques ses bruits de pas à lui » ; et, pour tous les héros, à midi : des pas « légers et discrets », calés sur les animations de marche et
   de course, pas au hasard — chaque héros a sa vitesse, donc ses pas à lui.)
   - De vrais pas (sons/pas-1…4.mp3 : quatre pas feutrés du lot de Kenney, CC0 — outils/pas_pisteur.py), pas un son fabriqué.
   - Un pas chaque fois qu'un de ses pieds se pose dans le film qu'il joue. Ces moments sont mesurés dans la vraie page (essai-3d,
     __essai.posesDe : la pointe du pied qui redescend) : la marche (4,2 s, six pas), la course (0,5 s : deux pas, donc quatre pas par
     seconde), à pas de loup (1,17 s, deux pas). Le moteur 3D dit où en est chaque film (window.__essai.loco : tm, tc, tf).
   - Le même niveau que les pas des trois héros de devant (essai-3d/src/sons.js : 1,6 × 0,22, × 0,7 en marchant) ; à pas de loup, dans
     l'ombre, presque rien (× 0,3 : il se cache). Jamais le même pas deux fois de suite, un rien plus aigu ou plus grave à chaque fois.
   - Il passe par le moteur des sons du combat (SON.pour) : le bouton du son, la pause et le volume général le coupent comme le reste. */
const PAS_PISTEUR = (() => {
  const POSES = { marche: { d: 4.2, t: [0.105, 0.7, 1.61, 2.31, 2.765, 3.71] }, course: { d: 0.5, t: [0, 0.258] }, furtif: { d: 1.1667, t: [0.369, 0.933] } };
  const NIVEAU = 1.6 * 0.22, FORCE = { course: 1, marche: 0.7, furtif: 0.3 };
  const etat = { poses: 0, joues: 0, charges: 0, POSES };
  const bruts = [], sons = []; let bus = null, busA = null, dernier = -1, allure = null, temps = 0;
  for (let i = 1; i <= 4; i++) fetch('sons/pas-' + i + '.mp3').then(r => r.ok ? r.arrayBuffer() : null).then(b => { if (b) bruts.push(b); }).catch(() => {});
  function jouer(g) {
    const M = SON.pour(), AC = M.AC, A = M.A; if (!AC || !A || AC.state !== 'running') return;
    while (bruts.length) { const b = bruts.pop(); try { const p = AC.decodeAudioData(b, x => { sons.push(x); etat.charges = sons.length; }, () => {}); if (p && p.catch) p.catch(() => {}); } catch (e) {} }
    if (!sons.length) return;
    if (busA !== A) { busA = A; bus = A.bus(A.prise(AC.currentTime, 1), { rev: 0.14, hp: 60, pan: 0 }); }   // (comme les vrais sons de la phase 2 : un rien de salle)
    let n = 0; if (sons.length > 1) do { n = Math.floor(Math.random() * sons.length); } while (n === dernier); dernier = n;
    const s = AC.createBufferSource(), v = AC.createGain(); s.buffer = sons[n]; s.playbackRate.value = 0.92 + Math.random() * 0.16; v.gain.value = NIVEAU * g;
    s.connect(v); v.connect(bus); s.start(); s.onended = () => { try { v.disconnect(); } catch (e) {} };
    etat.joues++;
  }
  function image() {
    requestAnimationFrame(image);
    const E = window.__essai, L = E && E.loco, h = E && E.h; if (!L) return;
    const a = POSES[L.allure] ? L.allure : null;
    if (!a || !(L[a] > 0.5) || !(L.v > 0.3) || (h && (h.saut || h.proj || h.terre > 0))) { allure = null; return; }
    const P = POSES[a], t1 = (((a === 'course' ? L.tc : a === 'marche' ? L.tm : L.tf) % P.d) + P.d) % P.d, t0 = allure === a ? temps : t1;
    if (t0 !== t1) for (const x of P.t) if (t0 < t1 ? x > t0 && x <= t1 : x > t0 || x <= t1) { etat.poses++; jouer(FORCE[a]); break; }
    allure = a; temps = t1;
  }
  requestAnimationFrame(image);
  return etat;
})();
window.PAS_PISTEUR = PAS_PISTEUR;   // (pour les essais : tests/pas.py)
