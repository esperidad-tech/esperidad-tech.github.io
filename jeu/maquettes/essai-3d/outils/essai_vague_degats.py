# essai_vague_degats.py : les dégâts de la vague de feu (7 déc., 20 h 01, Romain : « quand on a passé la vague de lave et qu'on sort un peu trop
# vite de la zone, on se prend les dégâts de la vague, alors que la vague, elle est passée depuis longtemps »). Trois cas, sans les rochers :
#  A. le héros ne bouge pas, en plein feu : il doit mourir (30 d'un coup + 90 pendant le passage des flammes) ;
#  B. il attend loin devant, puis va là où l'anneau est passé il y a plus d'une seconde : aucun dégât ;
#  C. il est pris, et sort des flammes 0,4 s après : il survit.
import time, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
    for i in range(300):
        if E('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.CP.zones&&window.__essai.armure.coup)'): break
        time.sleep(0.5)
    time.sleep(1); E('window.__pilote = true; window.__sansRochers = true; window.__tirage = [[3, 4], [18, 4], [3, 15], [18, 15], [6, 18.5], [15, 18.5]]; __essai.avancer(0.3)')
    S, F = (10.6, 8.5), (10.6, 18.6)
    print('arrivée du feu : S', E(f'__essai.arriveFeu({S[0]}, {S[1]})'), ' F', E(f'__essai.arriveFeu({F[0]}, {F[1]})'), ' près de Grosbec', E('__essai.arriveFeu(10.6, 4.5)'))
    js = """([S, F, cas]) => {
      const e = __essai, h = e.h, vg = e.vague; h.vie = 100; h.etourdi = 0; h.terre = 0;
      for (let i = 0; i < 600 && !(e.peutCristaux ? e.peutCristaux() : (vg.tc < 0 && vg.t < 0 && !vg.actifs.length)); i++) e.avancer(1 / 30);
      e.lancerCristaux(); for (let i = 0; i < 600 && !e.peutVague(); i++) e.avancer(1 / 30);
      if (cas === 'B') { const tS = e.arriveFeu(S[0], S[1]); let best = null; for (let y = 19.5; y >= 10 && !best; y -= 0.5) for (let x = 1; x <= 20; x += 0.5) { const a = e.arriveFeu(x, y); if (a > tS + 1.5 && a < 99) { best = [x, y]; break; } } if (best) F = best; }   // (un endroit où le feu arrive bien plus tard : il attend là, comme à l'abri)
      h.x = cas === 'B' ? F[0] : S[0]; h.y = cas === 'B' ? F[1] : S[1]; h.vie = 100; e.avancer(1 / 30);
      const taS = e.arriveFeu(S[0], S[1]); e.lancerVague(); const log = []; let parti = false, mini = 100, prem = null;
      for (let i = 0; i < 400 && vg.t >= 0; i++) {
        e.avancer(1 / 30); const tw = vg.tw;
        if (cas === 'B' && !parti && tw >= taS + 1.15) { h.x = S[0]; h.y = S[1]; parti = true; log.push(['va en S', +tw.toFixed(2)]); }
        if (cas === 'C' && !parti && tw >= taS + 0.4) { h.x = 10.6; h.y = 4.5; parti = true; log.push(['sort du feu', +tw.toFixed(2)]); }
        if (h.vie < mini) { if (prem === null) prem = +tw.toFixed(2); mini = h.vie; }
      }
      return { taS, F, taF: e.arriveFeu(F[0], F[1]), premierDegat: prem, vieMin: Math.round(mini), abri: e.abrite(), log };
    }"""
    for cas in 'ABC':
        r = E(js, [list(S), list(F), cas]); print(cas, json.dumps(r, ensure_ascii=False), flush=True)
        E('__essai.avancer(3)')
    print('erreurs', err[:6]); b.close()
