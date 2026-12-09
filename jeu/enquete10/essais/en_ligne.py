# essais/en_ligne.py — le VRAI site (https://esperidad-tech.github.io/brumeval/enquete10/), ouvert d'ici par Chrome à travers le relais de la
# session (9 déc. : ça marche — avant, on croyait ne pas pouvoir ouvrir le site depuis une session).
#   python3 essais/en_ligne.py [phase de départ 1-4] [héros] [secondes au plus]
# Choisit le héros (tout seul), télécharge ce qu'il faut dans la boîte, attend l'écran d'avant le jeu ; dit en combien de temps, combien de
# fichiers sont dans la boîte, les soucis notés, les erreurs. La phase 4 seule (7 Mo) : 3 s ; depuis la phase 2 (313 Mo) : 36 s d'ici.
import time, sys, os
from playwright.sync_api import sync_playwright
PHASE = int(sys.argv[1]) if len(sys.argv) > 1 else 4
HEROS = sys.argv[2] if len(sys.argv) > 2 else 'sage'
with sync_playwright() as p:
    px = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'], proxy={'server': px} if px else None)
    ctx = b.new_context(viewport={'width': 900, 'height': 420})
    pg = ctx.new_page(); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:200]))
    pg.on('requestfailed', lambda r: err.append('ECHEC ' + r.url[-70:] + ' ' + str(r.failure)))
    try: pg.goto('https://esperidad-tech.github.io/brumeval/enquete10/?essai=1', wait_until='commit', timeout=30000)
    except Exception as e: print('ouverture ratée :', str(e)[:300]); b.close(); sys.exit(1)
    time.sleep(3)
    print('titre :', pg.title(), '| polices :', pg.evaluate("document.fonts.size"), '| souci :', pg.evaluate("document.getElementById('aSouci') ? 'ligne là' : 'ANCIENNE PAGE'"))
    pg.click('#heros [data-h="%s"]' % HEROS); pg.click('#modes [data-m="seul"]'); pg.click('#phases [data-p="%d"]' % PHASE); t0 = time.time(); pg.click('#bJouer')
    der = None; vue = None
    while time.time() - t0 < float(sys.argv[3]) if len(sys.argv) > 3 else time.time() - t0 < 150:
        s = pg.evaluate("document.getElementById('nombre').textContent + ' | ' + document.getElementById('cTexte').textContent.slice(0, 40) + ' | ' + document.getElementById('cDiag').textContent")
        f = next((x for x in pg.frames if '/p1-' in x.url or '/p2' in x.url or '/p3/' in x.url or '/p4/' in x.url), None)
        try: vue = f.evaluate("window.E10P ? [E10P.vue || '', E10P.relus, E10P.journal.slice(-3)] : null") if f else None
        except Exception: vue = None
        if s != der: print(round(time.time() - t0, 1), s, vue, flush=True); der = s
        if vue and vue[0] in ('go', 'tourne'): break
        time.sleep(1)
    print('écran :', vue, '— %.0f s' % (time.time() - t0), '| ctl :', pg.evaluate("navigator.serviceWorker.controller && navigator.serviceWorker.controller.scriptURL.slice(-20)"),
          '| boîte :', pg.evaluate("caches.open('e10-fichiers').then(c => c.keys()).then(k => k.length)"), 'fichiers | soucis :', pg.evaluate("localStorage.getItem('e10-soucis')"))
    print('erreurs :', err[:5])
    b.close()
