# essais/cine.py — les trois cinématiques, image par image (Cine.voir), sans le reste : /tmp/e10-captures/c<n>-<t>.jpg puis une planche.
import sys, time
from playwright.sync_api import sync_playwright
from PIL import Image
T = {1: [0.6, 1.0, 1.6, 2.4, 3.4, 4.4, 5.15, 6.2, 7.6], 2: [0.05, 0.3, 0.8, 1.5, 2.4, 3.4, 4.6, 5.6, 7.0], 3: [0.8, 2.0, 3.0, 4.2, 4.95, 5.4, 6.0, 7.4, 9.0]}
W, H = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (900, 420)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': W, 'height': H})
    pg.goto('http://localhost:8777/brumeval/enquete10/'); pg.evaluate('E10.Cine.charger(); document.getElementById("accueil").classList.remove("on")'); time.sleep(1.5)
    for n in (1, 2, 3):
        ims = []
        for t in T[n]:
            pg.evaluate('([n, t]) => E10.Cine.voir(n, t)', [n, t]); f = '/tmp/e10-captures/c%d-%.1f.jpg' % (n, t)
            pg.screenshot(path=f, quality=70); ims.append(Image.open(f).convert('RGB'))
        s = 0.4; w, h = int(W * s), int(H * s); pl = Image.new('RGB', (w * 3, h * 3))
        for i, im in enumerate(ims): pl.paste(im.resize((w, h)), ((i % 3) * w, (i // 3) * h))
        pl.save('/tmp/apercu/planche-cine%d.jpg' % n, quality=78)
    b.close()
