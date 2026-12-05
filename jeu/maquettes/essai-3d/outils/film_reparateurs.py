# film_reparateurs.py <sortie.mp4> : un petit film des réparateurs dans l'essai (image par image, 15 par seconde) : la fin de leur marche, la lanterne levée, le rayon, puis l'un des deux cassé
import time, sys, os, subprocess, shutil
from playwright.sync_api import sync_playwright
D = '/tmp/v6/film'; shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=3)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.REP.modele&&window.__essai.armure.coup)'): break
        time.sleep(0.5)
    time.sleep(1); pg.evaluate('window.__pilote = true; __essai.h.x = 10.5; __essai.h.y = 12; __essai.avancer(0.3); __essai.lancerReparateurs(2)')
    pg.evaluate('for (let i = 0; i < 225; i++) __essai.avancer(1/30)')   # (7,5 s : ils sont sur la place)
    clip = {'x': 250, 'y': 10, 'width': 360, 'height': 250}; n = 0
    def tourne(images):
        global n
        for k in range(images): pg.evaluate('__essai.avancer(1/30); __essai.avancer(1/30)'); time.sleep(0.12); pg.screenshot(path='%s/f%04d.png' % (D, n), clip=clip); n += 1
    tourne(105)   # (7 s : la fin de la marche, la lanterne levée, le rayon)
    pg.evaluate('__essai.casserReparateur(__essai.REP.actifs[0])'); tourne(45)
    b.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '15', '-i', D + '/f%04d.png', '-vf', 'scale=1080:750:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-movflags', '+faststart', sys.argv[1]], check=True); print('film', n, 'images', os.path.getsize(sys.argv[1]))
