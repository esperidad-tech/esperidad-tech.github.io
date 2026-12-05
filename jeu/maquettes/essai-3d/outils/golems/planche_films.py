# planche_films.py <fichier .glb dans revue-golems> <sortie.jpg> '<[["film", [t…]], …]>' [azimut] [distance] [hauteur visée] [os caché] : des images d'un golem animé, dans le vrai moteur
import sys, json, subprocess, time, io, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
ici = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'revue-golems'); glb, sortie, plan = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
az = float(sys.argv[4]) if len(sys.argv) > 4 else 0.7; dist = float(sys.argv[5]) if len(sys.argv) > 5 else 3.2; yc = float(sys.argv[6]) if len(sys.argv) > 6 else 0.45; cache = sys.argv[7] if len(sys.argv) > 7 else None
srv = subprocess.Popen(['python3', '-m', 'http.server', '8773'], cwd=ici, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = b.new_page(viewport={'width': 640, 'height': 480}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto('http://localhost:8773/anim.html'); pg.wait_for_function('window.pret', timeout=30000); print(pg.evaluate("charger('%s')" % glb))
        ims = []
        for nom, ts in plan:
            for t in ts:
                pg.evaluate("poser('%s', %f, %f, 0.35, %f, %f%s)" % (nom, t, az, dist, yc, (", ['%s', %s]" % (cache, '0.0001')) if cache else ''))
                im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB').resize((400, 300)); ImageDraw.Draw(im).text((6, 4), '%s %.2f s' % (nom, t), fill='yellow'); ims.append(im)
        cols = 4; rows = (len(ims) + cols - 1) // cols; S = Image.new('RGB', (400 * cols, 300 * rows), (48, 52, 62)); [S.paste(im, ((i % cols) * 400, (i // cols) * 300)) for i, im in enumerate(ims)]
        S.save(sortie, quality=84); print('erreurs', err[:3]); b.close()
finally: srv.terminate()
