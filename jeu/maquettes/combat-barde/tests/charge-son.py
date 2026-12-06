# la charge du son, section par section (les plus lourdes du jeu) : combien de fois plus vite que le temps réel il se fabrique
# (le meilleur de 3 essais de 8 s, la musique seule). Sous 1, le son prend du retard et TOUT le jeu, réglé sur lui, ralentit.
# Usage : python3 tests/charge-son.py [fréquence d'échantillonnage, 48000 par défaut] [niveau « léger » 0-2]
import pathlib, sys, json
from playwright.sync_api import sync_playwright
src = pathlib.Path(__file__).resolve().parent.parent / 'src'
code = (src / 'son.js').read_text() + '\n' + (src / 'musique.js').read_text()
sr = int(sys.argv[1]) if len(sys.argv) > 1 else 48000; leger = int(sys.argv[2]) if len(sys.argv) > 2 else 0
html = "<!DOCTYPE html><html><body><script>" + code + r"""
async function mesure(ch, sec, dur, sr, leger) {
  const off = new OfflineAudioContext(2, sr * dur, sr);
  Son.construire(off); if (Son.leger) Son.leger(leger); Musique.demarrer(0.05, {}, ch, 3);
  if (sec) Object.assign(Musique.M, { sec, file: [sec], bpm: sec[0] === 'T' ? Musique.TUBE.bpm : Musique.CHANSONS[ch].bpm });
  let t = 0; while (t < dur - 0.3) { t += 0.05; Musique.planifier({ currentTime: t }); }
  const t0 = performance.now(); await off.startRendering(); return Math.round(100 * dur / ((performance.now() - t0) / 1000)) / 100;
}
</script></body></html>"""
with sync_playwright() as p:
    nav = p.chromium.launch(); pg = nav.new_page(); pg.set_content(html); res = []
    for ch, sec in [(3, 'M'), (3, 'G4'), (3, 'TD'), (3, 'TM'), (3, 'TN'), (2, 'M'), (1, 'M')]:
        v = max(pg.evaluate(f"mesure({ch}, '{sec}', 8, {sr}, {leger})") for _ in range(3)); res.append(v)
        print(f'chanson {ch} {sec:2s} : {v:5.2f} fois le temps réel', flush=True)
    print(f'le pire : {min(res):.2f} ({sr} Hz, léger {leger})'); nav.close()
