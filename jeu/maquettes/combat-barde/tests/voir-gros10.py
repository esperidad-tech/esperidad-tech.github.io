#!/usr/bin/env python3
"""Grosbec en 2D (version 10) : ses gestes, un par case. Usage : python3 voir-gros10.py"""
import pathlib, threading, http.server, functools, socketserver
from playwright.sync_api import sync_playwright
ici = pathlib.Path(__file__).resolve().parent; racine = ici.parent; src = racine / 'src'
code = '\n'.join((src / f).read_text() for f in ['outils.js', 'pantins-data.js', 'grosbec.js'])
html = "<!DOCTYPE html><html><head><meta charset=utf-8></head><body style='margin:0;background:#2a2438'><canvas id=c></canvas><script>" + code + r"""
const CW = 330, CH = 420, CAS = [
  ['repos', {}, null], ['envoi : il arme', {}, ['envoi', -1, 0.12]], ['envoi : il jette', {}, ['envoi', -1, 0.3]], ['décharge', {}, ['decharge', 1, 0.36]],
  ['touché', {}, ['touche', 1, 0.06]], ['SILENCE !', {}, ['silence', 1, 0.42]], ['les oreilles', { oreilles: true }, null], ['mal à la tête', { malTete: true }, null],
  ['sonné', { sonne: true }, null], ['la danse (refrain)', { mega: 1, folie: true, phase: 0.1, pul: 0.8 }, null]];
const c = document.getElementById('c'); c.width = CW * 5; c.height = CH * 2; const g = c.getContext('2d');
Gros.construire(1, 0.62);
window.pret = () => Gros.pret;
window.tout = () => {
  g.fillStyle = '#2a2438'; g.fillRect(0, 0, c.width, c.height);
  CAS.forEach(([nom, E, ge], i) => {
    const x = (i % 5) * CW + CW / 2, y = Math.floor(i / 5) * CH + CH - 20, t0 = 100 + i * 10;
    if (ge) Gros.jouer(ge[0], t0 + 1.2, ge[1], 0.5);
    const tfin = ge ? t0 + 1.2 + ge[2] : t0 + 2;
    for (let t = t0; t <= tfin + 1e-6; t += 0.02) Gros.rafraichir(t, { pul: 0, mode: 'combat', phase: 0.5, n: 1, P: 0.5, ...E });
    Gros.dessiner(g, x, y); g.fillStyle = '#fff'; g.font = '16px sans-serif'; g.fillText(nom, x - 150, y - CH + 40);
  });
};
</script></body></html>"""
(racine / 'planche-gros.html').write_text(html)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(racine))); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    nav = p.chromium.launch(); pg = nav.new_page(viewport={'width': 1650, 'height': 840}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/planche-gros.html'); pg.wait_for_function('window.pret && window.pret()', timeout=15000)
    pg.evaluate('tout()'); (ici / 'vues').mkdir(exist_ok=True); pg.screenshot(path=str(ici / 'vues' / 'gros10.png')); print('erreurs :', err or 'aucune'); nav.close()
srv.shutdown(); (racine / 'planche-gros.html').unlink()
