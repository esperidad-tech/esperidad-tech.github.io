#!/usr/bin/env python3
"""Le rôdeur animé (les images tirées des vidéos) dans le temple : trois rôdeurs posés (gauche, droite, devant), une suite
d'images prises toutes les 1/12 s. Usage : python3 rodeur10.py [iphone|pc]"""
import sys, pathlib, threading, http.server, functools, socketserver
from playwright.sync_api import sync_playwright
ici = pathlib.Path(__file__).resolve().parent; app = sys.argv[1] if len(sys.argv) > 1 else 'iphone'
tailles = {'iphone': dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True), 'pc': dict(viewport={'width': 1280, 'height': 800})}
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(ici.parent))); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
out = ici / 'captures10' / 'rodeur'; out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    nav = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = nav.new_context(**tailles[app]).new_page(); err = []
    pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/combat-barde.html'); pg.wait_for_timeout(600)
    pg.evaluate("Golems.prevoir(['trotteur'])"); pg.wait_for_function('Golems.file === 0', timeout=20000)
    pg.click('#bGo'); pg.wait_for_timeout(1800)
    pg.evaluate("""() => { const { G, L } = __barde; G.robot = null;
      const mk = (i, x, f) => ({ id: 800 + i, type: 'trotteur', entree: null, x, y: L.placeY0 + (L.bardeY - L.placeY0) * f, px: x, py: 0, pv: 99, pvMax: 99, etat: 'marche', armeN: -99, frappeN: -99, sonneFin: -9, geleFin: -9, tBouge: -9, tNe: -9, tFlash: -9, tCoeur: 0, par: 0, zig: 1, mort: false, n0: 9999 });
      G.sbires = [mk(0, 60, 0.35), mk(1, 360, 0.5), mk(2, 222, 0.78)]; G.sbires.forEach(s => s.py = s.y); }""")
    for k in range(14):
        pg.wait_for_timeout(83); pg.screenshot(path=str(out / f'{k:02d}.png'))
    nav.close()
srv.shutdown(); print('erreurs :', err or 'aucune')
