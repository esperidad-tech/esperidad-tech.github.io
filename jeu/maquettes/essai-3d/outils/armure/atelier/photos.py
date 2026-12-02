# photos.py <sortie.jpg> <centre x,y,z> <demi-hauteur> <vues,…> <nom=fichier.glb[:fantome=couleur|:uni=couleur]> … [--pose nom=fichier.glb@t]
# Une planche de vues droites des modèles donnés (superposés). Sert l'atelier depuis /tmp/arm/atelier (les .glb y sont copiés).
import sys, time, subprocess, shutil, os, json
from playwright.sync_api import sync_playwright
from PIL import Image
out = sys.argv[1]; centre = [float(v) for v in sys.argv[2].split(',')]; demi = float(sys.argv[3]); vues = sys.argv[4].split(',')
mods = []; poses = []
args = sys.argv[5:]; i = 0
while i < len(args):
    if args[i] == '--pose': poses.append(args[i + 1]); i += 2
    else: mods.append(args[i]); i += 1
A = '/tmp/arm/atelier'; os.makedirs(A + '/m', exist_ok=True)
srv = subprocess.Popen(['python3', '-m', 'http.server', '8771'], cwd=A, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = b.new_page(viewport={'width': 900, 'height': 1100}); err = []
        pg.on('pageerror', lambda e: err.append(str(e))); pg.on('console', lambda m: err.append(m.text[:200]) if m.type == 'error' else None)
        pg.goto('http://localhost:8771/index.html'); pg.wait_for_function('window.pret', timeout=60000)
        for k, m in enumerate(mods):
            nom, reste = m.split('=', 1); parts = reste.split(':'); f = parts[0]; opt = {}
            for o in parts[1:]: a, v = o.split('='); opt[a] = v
            shutil.copy(f, f'{A}/m/{k}.glb'); print(nom, pg.evaluate('([n, u, o]) => charger(n, u, o)', [nom, f'm/{k}.glb', opt]))
        for k, ps in enumerate(poses):
            nom, reste = ps.split('=', 1); f, t = reste.split('@'); shutil.copy(f, f'{A}/m/p{k}.glb'); print('pose', nom, pg.evaluate('([n, u, t]) => poser(n, u, t)', [nom, f'm/p{k}.glb', float(t)]))
        ims = []
        for v in vues:
            pg.evaluate('([q, c, d]) => vue(q, c, d)', [v, centre, demi]); pg.screenshot(path=f'{A}/v.png'); ims.append(Image.open(f'{A}/v.png').convert('RGB'))
        W = Image.new('RGB', (900 * len(ims), 1100)); [W.paste(im, (900 * i, 0)) for i, im in enumerate(ims)]
        ech = min(1.0, 2000 / W.width); W.resize((int(W.width * ech), int(1100 * ech))).save(out, quality=88)
        if err: print('erreurs', err[:4])
        b.close()
finally: srv.terminate()
