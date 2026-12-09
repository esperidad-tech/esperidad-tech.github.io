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
   - Il passe par le moteur des sons du combat (SON.pour) : le bouton du son, la pause et le volume général le coupent comme le reste.
   (9 déc., 19 h 53, Romain) TROIS SORTES DE PAS :
   - « réduire par 2 le son de quand il n'est pas en furtif » : la marche et la course, deux fois moins fort qu'à 13 h (FORCE) ;
   - « en fonction de là où il marche […] soit c'est de la pierre, soit c'est un tapis […] ils changent de bruit quand ils marchent sur le
     tapis » : dans la salle de la phase 1, le long tapis rouge et le tapis rond du milieu (repérés sur la peinture : surTapis — la caméra de
     la peinture, comme le plan vert) → de vrais pas sur un tapis (sons/pas-t1…4.mp3). La phase 2 (le temple) n'a pas de tapis : tout est en marbre ;
   - « quand il est en mode furtif, qu'il ait un bruit de chaussons […] vraiment tout étouffé, un tout petit bruit » : à pas de loup, de vrais
     pas en tissu (sons/pas-c1…4.mp3), très bas et étouffés (coupés au-dessus de 900 Hz), sur la pierre comme sur le tapis. */
const PAS_PISTEUR = (() => {
  const POSES = { marche: { d: 4.2, t: [0.105, 0.7, 1.61, 2.31, 2.765, 3.71] }, course: { d: 0.5, t: [0, 0.258] }, furtif: { d: 1.1667, t: [0.369, 0.933] } };
  const NIVEAU = 1.6 * 0.22, FORCE = { course: 0.5, marche: 0.35, furtif: 0.3 };
  const etat = { poses: 0, joues: 0, charges: 0, POSES, tapis: 0, chaussons: 0, sol: 'pierre' };
  const LOTS = { pierre: { pre: 'pas-', bruts: [], sons: [], dernier: -1 }, tapis: { pre: 'pas-t', bruts: [], sons: [], dernier: -1 }, chausson: { pre: 'pas-c', bruts: [], sons: [], dernier: -1 } };
  let bus = null, busA = null, allure = null, temps = 0;
  for (const k in LOTS) for (let i = 1; i <= 4; i++) fetch('sons/' + LOTS[k].pre + i + '.mp3').then(r => r.ok ? r.arrayBuffer() : null).then(b => { if (b) LOTS[k].bruts.push(b); }).catch(() => {});
  /* le tapis de la salle de la phase 1, sur la peinture (en parts de sa largeur et de sa hauteur) : le long tapis rouge, et le tapis rond posé
     dessus. On passe de la place du Pisteur à la peinture par la caméra de la peinture (pisteur/salle.json : les mêmes nombres que le plan vert). */
  const CAM = { w: 4384, h: 1872, f: 4452, cx: 2215.1, cy: -1785.9, camH: 31, xoff: 15.9, dmax: 60.3 };
  const TAPIS = { long: [0.466, 0.528, 0.394, 0.826], rond: [0.497, 0.606, 0.051, 0.083] };
  function surTapis(x, y) {
    if (typeof PH2 !== 'undefined') return false;   // (la phase 2 : le temple, tout en marbre)
    const D = CAM.dmax - y; if (!(D > 0.5)) return false;
    const u = ((x - CAM.xoff) * CAM.f / D + CAM.cx) / CAM.w, v = (CAM.cy + CAM.camH * CAM.f / D) / CAM.h, L = TAPIS.long, R = TAPIS.rond;
    return (u >= L[0] && u <= L[1] && v >= L[2] && v <= L[3]) || Math.hypot((u - R[0]) / R[2], (v - R[1]) / R[3]) <= 1;
  }
  function jouer(g, lot, sourd) {
    const M = SON.pour(), AC = M.AC, A = M.A; if (!AC || !A || AC.state !== 'running') return;
    for (const k in LOTS) { const Q = LOTS[k]; while (Q.bruts.length) { const b = Q.bruts.pop(); try { const p = AC.decodeAudioData(b, x => { Q.sons.push(x); if (k === 'pierre') etat.charges = Q.sons.length; }, () => {}); if (p && p.catch) p.catch(() => {}); } catch (e) {} } }
    const Q = LOTS[lot].sons.length ? LOTS[lot] : LOTS.pierre, sons = Q.sons; if (!sons.length) return;   // (pas encore chargés : les pas sur la pierre)
    if (busA !== A) { busA = A; bus = A.bus(A.prise(AC.currentTime, 1), { rev: 0.14, hp: 60, pan: 0 }); }   // (comme les vrais sons de la phase 2 : un rien de salle)
    let n = 0; if (sons.length > 1) do { n = Math.floor(Math.random() * sons.length); } while (n === Q.dernier); Q.dernier = n;
    const s = AC.createBufferSource(), v = AC.createGain(); s.buffer = sons[n]; s.playbackRate.value = 0.92 + Math.random() * 0.16; v.gain.value = NIVEAU * g;
    if (sourd) { const f = AC.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 900; s.connect(f); f.connect(v); } else s.connect(v);
    v.connect(bus); s.start(); s.onended = () => { try { v.disconnect(); } catch (e) {} };
    etat.joues++; if (Q === LOTS.tapis) etat.tapis++; if (Q === LOTS.chausson) etat.chaussons++;
  }
  function image() {
    requestAnimationFrame(image);
    const E = window.__essai, L = E && E.loco, h = E && E.h; if (!L) return;
    const a = POSES[L.allure] ? L.allure : null;
    if (h) etat.sol = surTapis(h.x, h.y) ? 'tapis' : 'pierre';
    if (!a || !(L[a] > 0.5) || !(L.v > 0.3) || (h && (h.saut || h.proj || h.terre > 0))) { allure = null; return; }
    const P = POSES[a], t1 = (((a === 'course' ? L.tc : a === 'marche' ? L.tm : L.tf) % P.d) + P.d) % P.d, t0 = allure === a ? temps : t1;
    if (t0 !== t1) for (const x of P.t) if (t0 < t1 ? x > t0 && x <= t1 : x > t0 || x <= t1) { etat.poses++; jouer(FORCE[a], a === 'furtif' ? 'chausson' : etat.sol === 'tapis' ? 'tapis' : 'pierre', a === 'furtif'); break; }
    allure = a; temps = t1;
  }
  requestAnimationFrame(image);
  etat.surTapis = surTapis;
  return etat;
})();
window.PAS_PISTEUR = PAS_PISTEUR;   // (pour les essais : tests/pas.py)
