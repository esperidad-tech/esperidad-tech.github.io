# essais/voir.py — regarder une phase de l'enquête 10 sur un écran de téléphone (debout ou couché) : des photos à plusieurs moments.
#   python3 essais/voir.py <heros> <phase> <debout|couche|tablette|ordi> [secondes après le départ…]
# Il faut le serveur d'essai (serveur_essai.py) sur le port 8777. Les photos : /tmp/e10-voir/<heros>-p<phase>-<écran>-<moment>.jpg
# Sert à voir ce qui est écrit à l'écran pendant un jeu (Romain, 9 déc., 18 h 47 : « enlève tout ce qui est écriture de tutoriel »).
import os, sys, time
from playwright.sync_api import sync_playwright
HEROS, PHASE, ECRAN = sys.argv[1], int(sys.argv[2]), sys.argv[3]
MOMENTS = [float(x) for x in sys.argv[4:]] or [1, 6, 14]
TAILLES = {'debout': (390, 844, True), 'couche': (844, 390, True), 'tablette': (1180, 820, True), 'ordi': (1440, 900, False)}
W, H, TACTILE = TAILLES[ECRAN]
CAP = '/tmp/e10-voir'; os.makedirs(CAP, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = b.new_context(viewport={'width': W, 'height': H}, has_touch=TACTILE, device_scale_factor=1)
    pg = ctx.new_page(); err = []
    pg.on('pageerror', lambda e: err.append('page : ' + str(e)[:300]))
    pg.goto('http://localhost:8777/brumeval/enquete10/?essai=1', wait_until='commit'); time.sleep(1.5)
    pg.click('#heros [data-h="%s"]' % HEROS, timeout=8000); pg.click('#modes [data-m="seul"]', timeout=8000)
    if PHASE != 1: pg.click('#phases [data-p="%d"]' % PHASE)
    pg.click('#bJouer', timeout=8000)
    nom = '%s/%s-p%d-%s' % (CAP, HEROS, PHASE, ECRAN)
    t = time.time(); f = None; vues = set(); parti = False
    while time.time() - t < 240:
        pg.evaluate('1')   # (sans un appel à la page, Playwright ne voit ni les nouveaux cadres ni les demandes)
        f = next((x for x in pg.frames if '/p1-' in x.url or '/p2' in x.url or '/p3/' in x.url or '/p4/' in x.url), None)
        try: v = f.evaluate("window.E10P ? E10P.vue || '' : ''") if f else ''
        except Exception: v = ''
        if v and v not in vues:
            vues.add(v); time.sleep(0.4); pg.screenshot(path='%s-ecran-%s.jpg' % (nom, v), quality=70, timeout=15000); print('écran :', v, '%.1f s' % (time.time() - t), flush=True)
        if v == 'go': break
        if v == 'tourne' and 'tourne+' not in vues:   # (« tourne ton téléphone », ou le ▶ d'un appareil qui veut un toucher : on touche son bouton jaune)
            vues.add('tourne+'); f.click('#e10gobt', timeout=20000)
            if PHASE == 1: parti = True; break       # (en phase 1, ce bouton lance le jeu)
        time.sleep(0.3)
    if not parti: f.click('#e10gobt')
    t0 = time.time()
    for m in MOMENTS:
        time.sleep(max(0, m - (time.time() - t0)))
        pg.screenshot(path='%s-%03d.jpg' % (nom, m), quality=70, timeout=15000); print('photo à', m, 's', flush=True)
    print('erreurs :', err[:5])
    b.close()
