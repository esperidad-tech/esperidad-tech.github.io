# essais/boite_du_jeu.py — la tablette a déjà joué au jeu (la boîte du jeu, /brumeval/sw.js, est installée) : la première ouverture de
# l'enquête 10 ne doit PAS recopier ses 300 Mo dans la boîte du jeu (voir index.html, preparerBoite : le petit cadre vide.html).
import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 900, 'height': 420}); pg = ctx.new_page()
    pg.goto('http://localhost:8777/brumeval/index.html'); pg.wait_for_function("document.title === 'jeu prêt'"); time.sleep(1)
    pg.goto('http://localhost:8777/brumeval/enquete10/?essai=1')
    print('servie d\'abord par :', pg.evaluate("navigator.serviceWorker.controller && navigator.serviceWorker.controller.scriptURL"))
    pg.click('#heros [data-h="barde"]'); pg.click('#modes [data-m="seul"]'); pg.click('#bJouer')
    t = time.time()
    while time.time() - t < 300:
        f = [x for x in pg.frames if '/p1-' in x.url]
        v = f[0].evaluate("window.E10P ? [E10P.vue, E10P.etat(), E10P.progres()] : null") if f else None
        if int(time.time() - t) % 10 == 0: print('  ', int(time.time() - t), pg.evaluate("document.getElementById('nombre').textContent"), v, flush=True)
        if v and v[0] == 'go': break
        time.sleep(0.5)
    print('écran GO après %.1f s' % (time.time() - t))
    r = pg.evaluate("""(async () => { const o = {}; for (const k of await caches.keys()) { const c = await caches.open(k), ks = await c.keys(); o[k] = [ks.length, ks.filter(r => /enquete10\\/p[123]/.test(r.url)).length]; } return o; })()""")
    print('boîtes (entrées, dont fichiers des combats) :', r)
    ok = r.get('brumeval-test', [0, 0])[1] == 0 and r.get('e10-fichiers', [0, 0])[1] > 50
    print('BON' if ok else 'RATÉ : la boîte du jeu a recopié des fichiers des combats')
    b.close()
