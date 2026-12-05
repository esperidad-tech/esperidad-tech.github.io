# essai_teinte.py : la même première image du film du bris, relue par le navigateur selon l'étiquette de couleur du film, comparée à l'image fixe
import time, subprocess, sys
from playwright.sync_api import sync_playwright
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8772', '--directory', '/tmp/hf/teinte'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.2)
try:
    with sync_playwright() as p:
        for nom, lance in (('Chrome', lambda: p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])), ('moteur de Safari', lambda: p.webkit.launch())):
            b = lance(); pg = b.new_page(); pg.goto('http://localhost:8772/index.html'); R = pg.evaluate('mesurer()'); b.close()
            print(nom); ref = R["image PNG d'origine"]
            for k, v in R.items(): print('   %-30s %s%s' % (k, v, '' if isinstance(v, str) or k.startswith('image PNG') else '   écart ' + str([round(a - b, 1) for a, b in zip(v, ref)])))
finally: srv.terminate()
