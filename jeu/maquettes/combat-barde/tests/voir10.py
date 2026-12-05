#!/usr/bin/env python3
"""Version 10 (le temple, les golems découpés, Grosbec en 2D) : le robot joue, on prend des photos.
Usage : python3 voir10.py <secondes> <appareil: iphone|tablette|pc|tabdebout> [photos toutes les N s]
La page est servie par un petit serveur (les images sont des fichiers à côté de la page, comme sur claude.ai)."""
import sys, time, json, pathlib, threading, http.server, functools, socketserver
from playwright.sync_api import sync_playwright
ici = pathlib.Path(__file__).resolve().parent
duree = float(sys.argv[1]) if len(sys.argv) > 1 else 30
app = sys.argv[2] if len(sys.argv) > 2 else 'iphone'
pas = float(sys.argv[3]) if len(sys.argv) > 3 else 6
tailles = {'iphone': dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True),
           'tablette': dict(viewport={'width': 1024, 'height': 768}, device_scale_factor=1, has_touch=True),
           'tabdebout': dict(viewport={'width': 768, 'height': 1024}, device_scale_factor=2, has_touch=True),
           'pc': dict(viewport={'width': 1280, 'height': 800})}
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ici.parent))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(ici.parent))); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
cap = ici / 'captures10'; cap.mkdir(exist_ok=True)
with sync_playwright() as p:
    nav = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    ctx = nav.new_context(**tailles[app]); pg = ctx.new_page(); err = []
    pg.on('pageerror', lambda e: err.append('page: ' + str(e)))
    pg.on('console', lambda m: err.append('console: ' + m.text) if m.type == 'error' else None)
    pg.goto(f'http://127.0.0.1:{port}/combat-barde.html'); pg.wait_for_timeout(1500)
    pg.screenshot(path=str(cap / f'{app}-0-regles.png'))
    pg.click('#bGo'); pg.evaluate('__barde.robot(true, 0.03, 0.9, 0.92)')
    t0 = time.time(); k = 0; prochaine = 3
    while time.time() - t0 < duree:
        pg.wait_for_timeout(250); el = time.time() - t0
        if el > prochaine:
            k += 1; prochaine += pas; e = pg.evaluate('__barde.etat()')
            pg.screenshot(path=str(cap / f'{app}-{k:02d}-{int(el)}s.png')); print(int(el), 's', e.get('mode'), 'golems', e.get('sbires'), 'coeurs', e.get('coeurs'))
    print('qualité', pg.evaluate('__barde.qualite()'))
    nav.close()
srv.shutdown()
print('erreurs :', err[:8] or 'aucune')
