#!/usr/bin/env python3
"""Les sept golems côte à côte sur le parvis, avec le Barde (pour juger les tailles). Usage : python3 tailles10.py [iphone|pc]"""
import sys, pathlib, threading, http.server, functools, socketserver
from playwright.sync_api import sync_playwright
ici = pathlib.Path(__file__).resolve().parent; app = sys.argv[1] if len(sys.argv) > 1 else 'iphone'
tailles = {'iphone': dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True), 'pc': dict(viewport={'width': 1280, 'height': 800})}
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(ici.parent))); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    nav = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = nav.new_context(**tailles[app]).new_page(); err = []
    pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/combat-barde.html'); pg.wait_for_timeout(800)
    pg.evaluate("Golems.prevoir(['trotteur','soldat','bouclier','lanceur','fonceur','danseur','gros'])"); pg.wait_for_function('Golems.file === 0', timeout=15000)
    pg.click('#bGo'); pg.wait_for_timeout(2500)
    pg.evaluate("""() => { const { G, L } = __barde; const ty = ['trotteur','soldat','bouclier','lanceur','fonceur','danseur','gros'];
      G.sbires = ty.map((type, i) => ({ id: 900 + i, type, entree: null, x: 30 + i * 60, y: L.placeY0 + (L.bardeY - L.placeY0) * 0.55 + (i % 2) * 8, px: 30 + i * 60, py: 0,
        pv: 9, pvMax: 9, etat: 'marche', armeN: -9, frappeN: -9, sonneFin: -9, geleFin: -9, tBouge: -9, tNe: -9, tFlash: -9, tCoeur: 0, par: 0, zig: 1, mort: false, n0: 0 }));
      G.sbires.forEach(s => s.py = s.y); G.vague = null; }""")
    pg.wait_for_timeout(120); pg.screenshot(path=str(ici / 'captures10' / f'tailles-{app}.png'))
    nav.close()
srv.shutdown(); print('erreurs :', err or 'aucune')
