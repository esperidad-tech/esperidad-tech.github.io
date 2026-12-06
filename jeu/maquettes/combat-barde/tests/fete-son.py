# la fin du jeu (le tube, section TN, la plus chargée) avec les six boutons de la fête tapés à toute vitesse : la vitesse de
# fabrication du son (fois le temps réel ; sous 1, le son prend du retard et le jeu, réglé sur lui, saccade puis se fige).
# Usage : python3 tests/fete-son.py   (sans fête / fête tapée sans limite / fête avec la limite du jeu : 5 sons de fête à la fois)
import pathlib, re, sys
from playwright.sync_api import sync_playwright
src = pathlib.Path(__file__).resolve().parent.parent / 'src'
jeu = (src / 'jeu.js').read_text()
fete = jeu[jeu.index('const FETE = ['):jeu.index('\n];', jeu.index('const FETE = [')) + 3]
code = (src / 'son.js').read_text() + '\n' + (src / 'musique.js').read_text()
html = "<!DOCTYPE html><html><body><script>" + code + r"""
const G = { jamK: 0 }; let I;
""" + fete + r"""
async function mesure(parSec, limite, dur, seul = -1, salleDur = 0) {
  const sr = 32000, off = new OfflineAudioContext(2, sr * dur, sr);   // (le jeu fabrique son son à 32 000 Hz depuis le 6 déc.)
  Son.construire(off); I = Son.I; const sa = Musique.CHANSONS[3].salle; if (salleDur) Musique.CHANSONS[3].salle = salleDur;
  Musique.demarrer(0.05, {}, 3, 3); Musique.CHANSONS[3].salle = sa;
  Object.assign(Musique.M, { sec: 'TN', file: ['TN'], bpm: Musique.TUBE.bpm });
  let t = 0; while (t < dur - 0.3) { t += 0.05; Musique.planifier({ currentTime: t }); }
  let n = 0, joues = 0, sons = []; const dernier = {};
  if (parSec) for (let k = 0; k * (1 / parSec) < dur - 0.6; k++) {
    const tt = 0.3 + k / parSec, i = seul >= 0 ? seul : (k * 5 + (k >> 2)) % 6;
    if (tt - (dernier[i] || -9) < 0.09) continue; dernier[i] = tt; n++;
    sons = sons.filter(x => x.fin > tt);
    if (limite && sons.reduce((a, x) => a + x.poids, 0) + FETE[i].poids > limite) continue;
    sons.push({ fin: tt + FETE[i].dur, poids: FETE[i].poids }); joues++;
    FETE[i].son(tt, Musique.tonsChant(tt));
  }
  const t0 = performance.now(); await off.startRendering();
  return [Math.round(100 * dur / ((performance.now() - t0) / 1000)) / 100, n, joues];
}
</script></body></html>"""
with sync_playwright() as p:
    nav = p.chromium.launch(); pg = nav.new_page(); pg.on("pageerror", lambda e: print("erreur :", e)); pg.set_content(html)
    cas = [(0, 0, 'sans fête'), (25, 0, 'fête, 25 appuis/s, sans limite'), (25, 4, 'fête, 25 appuis/s, charge 4 (le jeu)'),
           (25, 3, 'fête, 25 appuis/s, charge 3'), (40, 4, 'fête, 40 appuis/s, charge 4 (le jeu)')]
    res = {c: [] for c in cas}
    for _ in range(5):
        for c in cas: res[c].append(pg.evaluate(f"mesure({c[0]}, {c[1]}, 6)"))
    for c in cas:
        v = sorted(x[0] for x in res[c]); print(f"{c[2]:38s} : {v[len(v) // 2]:5.2f} fois le temps réel (de {v[0]} à {v[-1]} ; {res[c][0][1]} appuis, {res[c][0][2]} sons joués)", flush=True)
    if len(sys.argv) > 1:
        for i, nom in enumerate(['Hé', 'Boum', 'Zap', 'Accord', 'Corne', 'Note']):
            v = [pg.evaluate(f"mesure(8, 0, 6, {i})") for _ in range(3)]
            print(f"  {nom:8s} seul, 8 appuis/s : {max(x[0] for x in v):5.2f} fois le temps réel", flush=True)
    nav.close()
