#!/usr/bin/env python3
"""La planche des golems découpés (version 10) : chaque golem dans ses états. Usage : python3 voir-pantins.py"""
import pathlib, threading, http.server, functools, socketserver
from playwright.sync_api import sync_playwright
ici = pathlib.Path(__file__).resolve().parent; racine = ici.parent; src = racine / 'src'
code = '\n'.join((src / f).read_text() for f in ['outils.js', 'pantins-data.js', 'films-data.js', 'golems.js'])
html = "<!DOCTYPE html><html><body style='margin:0;background:#2a2438'><canvas id=c></canvas><script>" + code + r"""
const types = ['trotteur', 'soldat', 'bouclier', 'lanceur', 'fonceur', 'danseur', 'gros'];
const ETATS = [{ phi: 0.05, pied: 0 }, { phi: 0.6, pied: 0 }, { yaw: 1, phi: 0.3, pied: 1 }, { etat: 'arme', ta: 0.4, P: 0.5 }, { etat: 'frappe', u: 0.5, tf: 0.2 }, { yaw: -1, phi: 0.8 }, { gele: true }];
const SPEC = { bouclier: { sansBouclier: true }, fonceur: { etat: 'charge', t: 0.3 }, danseur: { etat: 'tourne', k: 1 }, lanceur: { tf: 0.2 }, gros: { teinte: 'rgba(110,4,0,.6)', grandit: 0.6 } };
const CW = 300, CH = 380, c = document.getElementById('c'); c.width = CW * 8; c.height = CH * 7; const g = c.getContext('2d');
g.fillStyle = '#2a2438'; g.fillRect(0, 0, c.width, c.height);
Golems.prevoir(types);
function tout() {
  g.fillStyle = '#2a2438'; g.fillRect(0, 0, c.width, c.height);
  types.forEach((ty, j) => [...ETATS, SPEC[ty] || {}].forEach((o, i) => {
    const T = Golems.TYPES[ty], x = i * CW + CW / 2, y = j * CH + CH - 20, sc = Math.min(1, (CH - 50) / T.haut);
    g.strokeStyle = 'rgba(255,255,255,.15)'; g.beginPath(); g.moveTo(x - 120, y); g.lineTo(x + 120, y); g.stroke();
    Golems.dessiner(g, ty, x, y, sc, { yaw: 0, etat: 'marche', phi: 0.5, pied: 0, t: 1, id: 3, ...o });
    if (!i) { g.fillStyle = '#fff'; g.font = '15px sans-serif'; g.fillText(T.nom, x - 140, y - CH + 40); }
  }));
}
window.pret = () => Golems.file === 0; window.tout = tout;
</script></body></html>"""
(ici / 'vues').mkdir(exist_ok=True); (racine / 'planche-pantins.html').write_text(html)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(racine))); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    nav = p.chromium.launch(); pg = nav.new_page(viewport={'width': 2400, 'height': 2660}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/planche-pantins.html'); pg.wait_for_function('window.pret && window.pret()', timeout=15000); pg.wait_for_timeout(300)
    pg.evaluate('tout()'); pg.screenshot(path=str(ici / 'vues' / 'pantins.png')); print('erreurs :', err or 'aucune'); nav.close()
srv.shutdown(); (racine / 'planche-pantins.html').unlink()
