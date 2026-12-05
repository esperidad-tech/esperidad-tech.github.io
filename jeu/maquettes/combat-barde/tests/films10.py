#!/usr/bin/env python3
"""Les golems filmés (rôdeur, faucheur, porte-dalle avec et sans sa dalle) (les images tirées des vidéos) dans le temple : trois rôdeurs posés (gauche, droite, devant), une suite
d'images prises toutes les 1/12 s. Usage : python3 films10.py [iphone|pc] [mort]  (mort : celui du milieu meurt, une photo à chaque image)"""
import sys, pathlib, threading, http.server, functools, socketserver
from playwright.sync_api import sync_playwright
ici = pathlib.Path(__file__).resolve().parent; app = next((a for a in sys.argv[1:] if a in ('iphone', 'pc')), 'iphone'); MORT = 'mort' in sys.argv[1:]; COUP = 'coup' in sys.argv[1:]
tailles = {'iphone': dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True), 'pc': dict(viewport={'width': 1280, 'height': 800})}
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(ici.parent))); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
out = ici / 'captures10' / (('films-mort' if MORT else 'films-coup' if COUP else 'films') + ('-autres' if 'autres' in sys.argv[1:] else '')); out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    nav = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = nav.new_context(**tailles[app]).new_page(); err = []
    pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/combat-barde.html' + ('#autres' if 'autres' in sys.argv[1:] else '#derriere' if 'derriere' in sys.argv[1:] else '')); pg.wait_for_timeout(600)
    pg.evaluate("Golems.prevoir(['trotteur', 'soldat', 'bouclier', 'gros', 'fonceur', 'lanceur', 'danseur'])"); pg.wait_for_function('Golems.file === 0', timeout=20000)
    pg.click('#bGo'); pg.wait_for_timeout(1800)
    pg.evaluate("""() => { const { G, L } = __barde; G.robot = null;
      const mk = (i, x, f) => ({ id: 800 + i, type: 'trotteur', entree: null, x, y: L.placeY0 + (L.bardeY - L.placeY0) * f, px: x, py: 0, pv: 99, pvMax: 99, etat: 'marche', armeN: -99, frappeN: -99, sonneFin: -9, geleFin: -9, tBouge: -9, tNe: -9, tFlash: -9, tCoeur: 0, par: 0, zig: 1, mort: false, n0: 9999 });
      G.sbires = location.hash === '#derriere' ? [mk(0, 110, 0.45), mk(1, 320, 0.3), mk(2, 120, 0.62), mk(3, 280, 0.72)] : [mk(0, 70, 0.3), mk(1, 320, 0.3), mk(2, 120, 0.72), mk(3, 280, 0.72)];
      G.sbires[0].type = 'soldat'; G.sbires[1].type = 'bouclier'; G.sbires[2].type = 'bouclier'; G.sbires[2].sansBouclier = true; G.sbires[2].sansBouclierFin = 1e9; G.sbires[3].type = 'trotteur';
      if (location.hash === '#autres') { G.sbires[0].type = 'gros'; G.sbires[1].type = 'lanceur'; G.sbires[2].type = 'fonceur'; G.sbires[2].sansBouclier = false; G.sbires[3].type = 'danseur'; G.sbires[1].poste = { x: G.sbires[1].x, y: G.sbires[1].y }; }
      G.sbires.forEach(s => s.py = s.y); }""")
    if COUP:   # les quatre frappent ensemble : une photo tous les 1/20 s
        pg.wait_for_timeout(400); pg.evaluate('[0, 1, 2, 3].forEach(i => __barde.frapper(i))')
        for k in range(14): pg.screenshot(path=str(out / f'{k:02d}.png'), clip={'x': 0, 'y': 330, 'width': 390, 'height': 330})
    elif MORT:   # le rôdeur du milieu meurt : une photo tous les 1/20 s
        pg.wait_for_timeout(400); pg.evaluate('__barde.tuer(0)' if 'derriere' in sys.argv[1:] else '__barde.tuer(0); __barde.tuer(2); __barde.tuer(3)')
        for k in range(24): pg.screenshot(path=str(out / f'{k:02d}.png'), clip={'x': 0, 'y': 330, 'width': 390, 'height': 330}); print(k, round(pg.evaluate('performance.now()')))
    else:
        for k in range(14):
            pg.wait_for_timeout(83); pg.screenshot(path=str(out / f'{k:02d}.png'))
    nav.close()
srv.shutdown(); print('erreurs :', err or 'aucune')
