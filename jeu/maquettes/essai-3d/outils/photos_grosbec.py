# photos_grosbec.py <sortie.jpg> : Grosbec sur la place, à ses trois tiers (premier : propre ; deuxième : un peu détruit ; troisième : très très abîmé),
# dans la vraie page, côte à côte, recadré sur lui (en plein écran de téléphone, en dessous, pour voir sa vraie taille).
# Romain, 6 déc., 18 h 36 : « les 3 modèles différents de Grosbec : le premier, c'est bon ; le deuxième un peu détruit ; le troisième très très abîmé ».
import sys, time, io
from playwright.sync_api import sync_playwright
from PIL import Image
out = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:200]))
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
    for i in range(300):
        if E('!!(window.__essai&&window.__essai.pret&&window.__essai.armure.peaux&&window.__essai.armure.peaux[2]&&window.__essai.armure.peaux[3]&&window.__essai.pretAChaud())'): break
        time.sleep(0.5)
    E("window.__pilote = true; __essai.h.x = 4; __essai.h.y = 16; __essai.avancer(0.5)")
    gros, plein = [], []
    for f in (1, 2, 3):
        E("window.__forme = %d; __essai.avancer(3)" % f)
        E("document.querySelectorAll('#vieArmure, #tiers, #vieHeros').forEach(e => e.style.visibility = 'hidden')")
        im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB'); plein.append(im)
        L, H = 360, 520   # (Grosbec, en haut de la place : recadré là où il est, sans ses barres, agrandi deux fois)
        gros.append(im.crop((975 - 90, 0, 975 + 90, 260)).resize((L, H), Image.LANCZOS))
        E("document.querySelectorAll('#vieArmure, #tiers, #vieHeros').forEach(e => e.style.visibility = '')")
    W = Image.new('RGB', (max(3 * 360, 3 * 563), 520 + 260), (20, 20, 28))
    for i, g in enumerate(gros): W.paste(g, (i * 360 + (W.width - 3 * 360) // 2, 0))
    for i, im in enumerate(plein): W.paste(im.resize((563, 260)), (i * 563, 520))
    W.save(out, quality=88); print('écrit', out, 'erreurs', err[:3])
    b.close()
