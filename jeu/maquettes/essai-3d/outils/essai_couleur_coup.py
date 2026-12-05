# essai_couleur_coup.py : ce que le jeu « voit » d'un film du coup de poing dans le navigateur — l'image du film comparée à son image de départ
# (le jeu ne montre du film que ce qui s'en écarte de plus de 9 niveaux sur 255, pleinement au-delà de 28). Sur l'image calme, rien ne doit dépasser.
import time, sys, json
from playwright.sync_api import sync_playwright
JS = '''async ([nom, temps]) => {
  const v = document.createElement('video'); v.muted = true; v.playsInline = true; v.src = 'nuit/' + nom + '.mp4'; await new Promise(r => { v.onloadeddata = r; v.load(); });
  const im = new Image(); im.src = 'nuit/' + nom + '-ref.jpg'; await im.decode();
  const W = 1096, H = 468, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d', { willReadFrequently: true });
  x.drawImage(im, 0, 0, W, H); const R = x.getImageData(0, 0, W, H).data; const out = [];
  for (const t of temps) { v.currentTime = t; await new Promise(r => { v.onseeked = r; }); await new Promise(r => setTimeout(r, 120));
    x.drawImage(v, 0, 0, W, H); const D = x.getImageData(0, 0, W, H).data; let a = 0, b = 0, sr = 0, sg = 0, sb = 0;
    for (let i = 0; i < D.length; i += 4) { const d = Math.max(Math.abs(D[i] - R[i]), Math.abs(D[i+1] - R[i+1]), Math.abs(D[i+2] - R[i+2])); if (d > 9) a++; if (d > 28) b++; sr += D[i] - R[i]; sg += D[i+1] - R[i+1]; sb += D[i+2] - R[i+2]; }
    const n = D.length / 4; out.push([t, (100 * a / n).toFixed(2), (100 * b / n).toFixed(2), (sr / n).toFixed(2), (sg / n).toFixed(2), (sb / n).toFixed(2)]); }
  return out; }'''
with sync_playwright() as p:
    for moteur in ('chrome',):
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = b.new_page(); pg.goto('http://localhost:8766/vide.html')
        for nom in ('coup-c', 'coup-g', 'coup-d'):
            for r in pg.evaluate(JS, [nom, [0.02, 0.1, 3.96]]): print('%s  film %.2f s : au-dessus de 9 : %s %% ; au-dessus de 28 : %s %% ; écart moyen rouge %s vert %s bleu %s' % (nom, *r), flush=True)
        b.close()
