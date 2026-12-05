#!/usr/bin/env python3
"""Acte 4 (tous les golems) : le robot joue, une photo toutes les N s. Usage : python3 acte4.py <secondes> [iphone|tablette]"""
import sys, time, pathlib, threading, http.server, functools, socketserver
from playwright.sync_api import sync_playwright
ici = pathlib.Path(__file__).resolve().parent; duree = float(sys.argv[1]) if len(sys.argv) > 1 else 40
app = sys.argv[2] if len(sys.argv) > 2 else 'iphone'
tailles = {'iphone': dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True), 'tablette': dict(viewport={'width': 1024, 'height': 768}, device_scale_factor=1, has_touch=True)}
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(ici.parent))); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
out = ici / 'captures10' / 'acte4'; out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    nav = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = nav.new_context(**tailles[app]).new_page(); err = []
    pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/combat-barde.html'); pg.wait_for_timeout(800)
    pg.click('#bGo'); pg.wait_for_timeout(500); pg.evaluate('__barde.nouvellePartie(3); __barde.robot(true, 0.03, 0.6, 0.9)')
    t0 = time.time(); k = 0
    while time.time() - t0 < duree:
        pg.wait_for_timeout(5000); k += 1; pg.screenshot(path=str(out / f'{app}-{k:02d}.png')); print(k, pg.evaluate('__barde.etat()')['sbires'])
    print('qualité', pg.evaluate('__barde.qualite()'))
    nav.close()
srv.shutdown(); print('erreurs :', err or 'aucune')
