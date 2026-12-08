# essais/bords.py — (Romain, 8 déc., 23 h 45 : en paysage, « les jeux […] comme en 16/9. Et les boutons, ils sont pas bien sur les côtés du
# téléphone ») chaque page de combat prend tout l'écran, et ses boutons se placent contre les bords du téléphone (l'encoche, les coins).
# Chrome n'a pas d'encoche : on en invente une (la coquille dit à la page « 47 px à gauche et à droite, 21 px en bas », comme un iPhone en
# paysage) et on regarde : le cadre de la page = tout l'écran ; ses éléments placés avec env(safe-area-inset-…) ont bougé d'autant.
#   python3 essais/bords.py [heros…]   (serveur_essai.py sur 8777) → /tmp/e10-bords/*.jpg
import os, sys, time, json
from playwright.sync_api import sync_playwright
HEROS = sys.argv[1:] or ['pisteur', 'barde', 'sage', 'alchimiste']
CAP = '/tmp/e10-bords'; os.makedirs(CAP, exist_ok=True)
FAUX = "window.E10_marges = () => ({ top: 0, right: 47, bottom: 21, left: 47 })"
MESURE = """(() => { const r = []; for (const el of document.querySelectorAll('body *')) {
  const s = getComputedStyle(el); if (s.position !== 'fixed' && s.position !== 'absolute') continue;
  const b = el.getBoundingClientRect(); if (b.width < 30 || b.width > innerWidth * 0.6 || b.height < 30 || s.display === 'none' || s.visibility === 'hidden') continue;
  r.push([el.id || el.className.toString().slice(0, 20), Math.round(b.left), Math.round(innerWidth - b.right), Math.round(innerHeight - b.bottom)]); }
  return r.slice(0, 40); })()"""
ok = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    for h in HEROS:
        for n in ([1, 2, 3] if h in ('pisteur', 'barde') else [1]):
            pg = b.new_context(viewport={'width': 844, 'height': 390}).new_page(); err = []
            pg.on('pageerror', lambda e: err.append(str(e)[:200]))
            pg.goto('http://localhost:8777/brumeval/enquete10/?essai=1')
            pg.click('#heros [data-h="%s"]' % h); pg.click('#modes [data-m="seul"]'); pg.click('#phases [data-p="%d"]' % n); pg.click('#bJouer')
            t = time.time(); f = None
            while time.time() - t < 240:
                f = next((x for x in pg.frames if '/index.html?heros=' in x.url), None)
                try:
                    if f and f.evaluate("window.E10P && E10P.vue") == 'go': break
                except Exception: pass
                if int(time.time() - t) % 20 == 0: print('   (attente :', [x.url[-40:] for x in pg.frames], pg.evaluate("[document.getElementById('nombre').textContent, document.getElementById('cTexte').textContent.slice(0, 30), !!navigator.serviceWorker.controller]"), ')', flush=True)
                time.sleep(0.5)
            f.click('#e10gobt'); time.sleep(5)
            cadre = pg.evaluate("(() => { const r = document.querySelector('#scene iframe').getBoundingClientRect(); return [r.left, r.top, r.width, r.height, innerWidth, innerHeight]; })()")
            avant = f.evaluate(MESURE)
            pg.evaluate(FAUX); f.evaluate('E10P.bords()'); time.sleep(1.5)
            apres = f.evaluate(MESURE)
            pg.screenshot(path='%s/%s-%d.jpg' % (CAP, h, n), quality=70)
            bouge = [(a[0], a[1:], c[1:]) for a, c in zip(avant, apres) if a[0] == c[0] and a[1:] != c[1:]]
            plein = cadre[0] == 0 and cadre[1] == 0 and cadre[2] == cadre[4] and cadre[3] == cadre[5]
            print('%-10s phase %d : cadre %s %s ; %d éléments recalés contre les bords %s ; erreurs %s' % (h, n, 'PLEIN ÉCRAN' if plein else 'PAS PLEIN', cadre, len(bouge), bouge[:4], err[:2]))
            ok.append(plein and not err)
            pg.context.close()
    b.close()
print('TOUT BON' if all(ok) else 'À REVOIR')
