# photos_mages.py <sortie.jpg> : le Sage et l'Alchimiste sur la place de nuit, dans la vraie page : au repos, pendant chaque sort (à mi-charge, puis
# juste après le départ), recadrés sur le héros ; une rangée par héros.
import sys, time, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
out = sys.argv[1]; rangs = []; err = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    for q in ('sage', 'alchimiste'):
        pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg.on('pageerror', lambda e: err.append(str(e)[:200]))
        pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('%s')" % q); E = pg.evaluate
        for i in range(300):
            if E('!!(window.__essai&&window.__essai.pret&&window.__essai.pretAChaud())'): break
            time.sleep(0.5)
        E("window.__pilote = true; __essai.h.x = 10.6; __essai.h.y = 12.5; __essai.avancer(1)")
        ims = []
        def photo(nom):
            c = E("(() => { const h = __essai.h, e = __essai.ecran(h.x, h.y - 2.2, 1.3); return [e.x, e.y]; })()")
            im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB'); x, y = c[0] * 2, c[1] * 2
            r = im.crop((int(x - 170), int(y - 230), int(x + 170), int(y + 230))); ImageDraw.Draw(r).text((6, 6), q + ' : ' + nom, fill=(255, 255, 255)); ims.append(r)
        photo('repos')
        for s, d in (('glace', 1.5), ('feu', 3.0), ('soin', 2.0)):
            E("__essai.lancer('%s'); __essai.avancer(%f)" % (s, d * 0.55)); photo(s + ' (charge)')
            E("__essai.avancer(%f)" % (d * 0.45 + 0.12)); photo(s + ' (part)'); E("__essai.avancer(2.5)")
        W = Image.new('RGB', (340 * len(ims), 460)); [W.paste(im, (340 * i, 0)) for i, im in enumerate(ims)]; rangs.append(W)
        pg.close()
    T = Image.new('RGB', (rangs[0].width, 460 * len(rangs))); [T.paste(r, (0, 460 * i)) for i, r in enumerate(rangs)]
    T.save(out, quality=86); print('écrit', out, 'erreurs', err[:3]); b.close()
