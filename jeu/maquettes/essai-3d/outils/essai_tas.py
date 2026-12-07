# essai_tas.py : les tas de pierres (7 déc., 20 h 03, Romain : « il y a toujours des lignes coupées au niveau du bas du caillou » ; « crée une
# ombre pour l'incruster mieux » ; « laisse les cailloux tant que la vague n'est pas passée, c'est la vague qui va effacer tous les cailloux »).
# Photos de près dans captures/tas-7dec/ : les tas les plus près de nous, le héros devant puis derrière un tas, et la vague qui les efface.
import time, os
os.makedirs('captures/tas-7dec', exist_ok=True)
from playwright.sync_api import sync_playwright
from PIL import Image
D = 2
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=D); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
    for i in range(300):
        if E('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.CP.zones&&window.__essai.armure.coup&&window.__essai.ROC.tex)'): break
        time.sleep(0.5)
    time.sleep(2); E('window.__pilote = true; __essai.avancer(0.3); __essai.h.x = 3; __essai.h.y = 17.5; __essai.h.vie = 100')
    E('__essai.lancerCristaux()')
    def av(s):
        n = int(round(s * 30))
        for _ in range(n): E('__essai.avancer(1/30)')
    av(7.5)
    etats = lambda: E("__essai.ROC.liste.reduce((a, R) => (a[R.etat] = (a[R.etat] || 0) + 1, a), {})")
    print('après la pluie (7,5 s) :', etats(), flush=True)
    time.sleep(0.4); pg.screenshot(path='captures/tas-7dec/tas-pose.png'); Image.open('captures/tas-7dec/tas-pose.png').convert('RGB').save('captures/tas-7dec/tas-pose.jpg', quality=85)
    # les tas les plus près de nous
    tas = E("__essai.ROC.liste.filter(R => R.etat === 'tas').map(R => ({ x: R.x, y: R.y, e: __essai.ecran(R.x, R.y, 0) })).sort((a, b) => b.y - a.y)")
    im = Image.open('captures/tas-7dec/tas-pose.png'); Image.open('captures/tas-7dec/tas-pose.png').convert('RGB').save('captures/tas-7dec/tas-pose.jpg', quality=85); vues = []
    for t in tas[:4]:
        cx, cy = t['e']['x'] * D, t['e']['y'] * D
        vues.append(im.crop((int(cx - 170), int(cy - 110), int(cx + 170), int(cy + 70))))
    W = Image.new('RGB', (680, 360)); [W.paste(v, ((i % 2) * 340, (i // 2) * 180)) for i, v in enumerate(vues)]; W.save('captures/tas-7dec/tas-pres.jpg', quality=90)
    # le héros devant puis derrière un tas du devant
    t = tas[0]
    for nom, dy in [('devant', 0.75), ('derriere', -0.55)]:
        E(f"__essai.h.x = {t['x']}; __essai.h.y = {t['y'] + dy}; __essai.h.etourdi = 0"); E('__essai.avancer(1/30)'); time.sleep(0.4)
        pg.screenshot(path='captures/tas-7dec/h.png'); im = Image.open('captures/tas-7dec/h.png'); cx, cy = t['e']['x'] * D, t['e']['y'] * D
        im.crop((int(cx - 170), int(cy - 200), int(cx + 170), int(cy + 80))).save(f'captures/tas-7dec/heros-{nom}.jpg', quality=90)
    E('__essai.h.x = 3; __essai.h.y = 17.5; __essai.h.vie = 100')
    # la vague
    for i in range(60):
        if E('!!(__essai.peutVague && __essai.peutVague())') or E("__essai.vague.actifs.every(c => c.etat === 'plante')"): break
        av(0.2)
    E('__essai.lancerVague()'); print('vague lancée ; tas :', etats(), flush=True)
    for k, cible in enumerate([2.6, 3.4, 4.2, 5.2, 7.6]):
        while E('__essai.vague.t') < cible: av(1 / 30 * 3)
        time.sleep(0.4); pg.screenshot(path=f'captures/tas-7dec/vague-{cible:.1f}.jpg', type='jpeg', quality=85)
        print(f'vague à {cible} s :', etats(), flush=True)
    print('erreurs', err[:6]); b.close()
