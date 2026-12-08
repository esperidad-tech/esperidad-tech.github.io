# essai.py [quoi] : essaie la maquette dans Chromium (sans écran), la vue « les 4 tablettes ici ».
#   questions : départ « aux questions », photos pendant l'arrivée de la question 1, une réponse touchée chez le Sage, vérifie que Raban répond ;
#   choix : départ « au choix », les quatre ne sont pas d'accord (essai 2), puis d'accord pour le tuer → la fin, puis la fin gardée ;
#   tout : les deux (par défaut).
# Le serveur est dans ce script ; le navigateur est le Chromium de Playwright, sans réglage particulier. Photos : dans le dossier du brouillon.
import functools, http.server, os, sys, threading, time
from playwright.sync_api import sync_playwright
ICI = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(ICI, 'site')
PHOTOS = sys.argv[2] if len(sys.argv) > 2 else '/tmp'
class Silencieux(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Silencieux, directory=SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/index.html' % srv.server_address[1]
QUOI = sys.argv[1] if len(sys.argv) > 1 else 'tout'
ok = True
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)

def ouvrir(b, depart):
    err = []
    pg = b.new_page(viewport={'width': 1280, 'height': 720})
    pg.on('pageerror', lambda e: err.append(str(e)[:300]))
    pg.on('console', lambda m: m.type == 'error' and err.append(m.text[:300]))
    pg.goto(URL)
    pg.evaluate("localStorage.removeItem('fin-raban-vue')")
    pg.click('#modes button[data-m=quatre]'); pg.click('#depart button[data-d=%s]' % depart); pg.click('#bJouer')
    pg.wait_for_selector('#dernierGo.on', timeout=60000)
    pg.click('#bGo'); time.sleep(0.5)
    return pg, err

with sync_playwright() as p:
    b = p.chromium.launch()
    if QUOI in ('tout', 'questions'):
        print('== les questions', flush=True)
        pg, err = ouvrir(b, 'q1')
        regle('quatre tablettes à l\'écran', pg.evaluate("document.querySelectorAll('.tab').length") == 4)
        time.sleep(4); pg.screenshot(path=os.path.join(PHOTOS, 'fin-q1-arrivee.png'))
        pg.wait_for_selector('.tab[data-r=sage] .reponses.on', timeout=30000)
        time.sleep(1.5); pg.screenshot(path=os.path.join(PHOTOS, 'fin-q1-reponses.png'))
        n = pg.evaluate("[...document.querySelectorAll('.tab[data-r=sage] .reponses button')].map(b=>b.textContent)")
        regle('la question 1 chez le Sage, avec « C\'est moi »', "C'est moi" in n, n)
        autres = pg.evaluate("[...document.querySelectorAll('.tab:not([data-r=sage]) .reponses.on')].length")
        regle('les trois autres n\'ont pas de réponses à toucher', autres == 0, autres)
        chu = pg.evaluate("document.querySelector('.tab[data-r=barde] .visage').classList.contains('on')")
        regle('le Barde chuchote (son visage apparaît chez lui)', chu)
        pg.click('.tab[data-r=sage] .reponses button >> nth=0')
        t = pg.evaluate("__fin.Son.ctx.currentTime"); time.sleep(1.2)
        regle('Raban répond (l\'horloge du son tourne)', pg.evaluate("__fin.Son.ctx.currentTime") > t + 0.8)
        time.sleep(6); pg.screenshot(path=os.path.join(PHOTOS, 'fin-q1-revelation.png'))
        regle('les réponses se sont effacées', not pg.evaluate("document.querySelector('.tab[data-r=sage] .reponses').classList.contains('on')"))
        regle('aucune erreur dans la page', not err, err[:3])
        pg.close()
    if QUOI in ('tout', 'choix'):
        print('== le choix', flush=True)
        pg, err = ouvrir(b, 'choix')
        time.sleep(3); pg.screenshot(path=os.path.join(PHOTOS, 'fin-villageois.png'))
        pg.wait_for_selector('.tab[data-r=pisteur] .choix.on', timeout=40000)
        time.sleep(1); pg.screenshot(path=os.path.join(PHOTOS, 'fin-choix.png'))
        regle('les deux boutons chez les quatre', pg.evaluate("[...document.querySelectorAll('.choix.on .bTuer')].length") == 4)
        def choisir(role, quoi): pg.click('.tab[data-r=%s] .%s' % (role, 'bTuer' if quoi == 'tuer' else 'bEpargner'))
        def taper(role):
            for ami in ('pisteur', 'barde', 'sage', 'alchimiste'):
                if ami == role: continue
                s = pg.evaluate("document.querySelector('.tab[data-r=%s] .moi .sym').textContent" % ami)
                pg.click('.tab[data-r=%s] .ami[data-h=%s]' % (role, ami))
                pg.click('.tab[data-r=%s] .grille button:text-is("%s")' % (role, s))
        # essai 1 : trois veulent le tuer, l'Alchimiste veut l'épargner → pas d'accord
        for r in ('pisteur', 'barde', 'sage'): choisir(r, 'tuer')
        choisir('alchimiste', 'epargner')
        syms = pg.evaluate("[...document.querySelectorAll('.moi .sym')].map(e=>e.textContent)")
        regle('un symbole pour « tuer », un autre pour « épargner »', len(set(syms)) == 2, syms)
        for r in ('pisteur', 'barde', 'sage', 'alchimiste'): taper(r)
        time.sleep(1); pg.screenshot(path=os.path.join(PHOTOS, 'fin-desaccord.png'))
        time.sleep(5.5)
        e = pg.evaluate("[...document.querySelectorAll('.essai')].map(e=>e.textContent)")
        regle('pas d\'accord : les boutons reviennent, « Essai 2 » partout', e == ['Essai 2'] * 4 and pg.evaluate("[...document.querySelectorAll('.choix.on .bTuer')].length") == 4, e)
        # essai 2 : les quatre le tuent
        for r in ('pisteur', 'barde', 'sage', 'alchimiste'): choisir(r, 'tuer')
        syms2 = pg.evaluate("[...document.querySelectorAll('.moi .sym')].map(e=>e.textContent)")
        regle('à l\'essai 2, d\'autres symboles', len(set(syms2)) == 1 and syms2[0] not in syms, (syms, syms2))
        # une faute de frappe d'abord, chez le Pisteur
        pg.click('.tab[data-r=pisteur] .ami[data-h=barde]'); pg.click('.tab[data-r=pisteur] .grille button:text-is("🐱")')
        for r in ('pisteur', 'barde', 'sage', 'alchimiste'): taper(r)
        time.sleep(6.5); pg.screenshot(path=os.path.join(PHOTOS, 'fin-tue.png'))
        fins = pg.evaluate("[...document.querySelectorAll('.fin.on')].map(e=>e.textContent)")
        regle('d\'accord : la fin « on le tue » sur les quatre', len(fins) == 4 and all('tue' in f for f in fins), fins[:1])
        regle('la fin est gardée', pg.evaluate("localStorage.getItem('fin-raban-vue')") == 'tuer')
        regle('aucune erreur dans la page', not err, err[:3])
        pg.close()
        # on rejoue le choix : plus de boutons, la même fin
        err2 = []
        pg = b.new_page(viewport={'width': 1280, 'height': 720}); pg.on('pageerror', lambda e: err2.append(str(e)[:300]))
        pg.goto(URL); pg.evaluate("localStorage.setItem('fin-raban-vue','tuer')")
        pg.click('#modes button[data-m=quatre]'); pg.click('#depart button[data-d=choix]'); pg.click('#bJouer')
        pg.wait_for_selector('#dernierGo.on', timeout=60000); pg.click('#bGo')
        pg.wait_for_selector('.tab[data-r=pisteur] .fin.on', timeout=60000)
        regle('rejoué : plus de boutons, la même fin', pg.evaluate("[...document.querySelectorAll('.choix.on')].length") == 0 and 'déjà vue' in pg.evaluate("document.querySelector('.fin.on').textContent"))
        regle('aucune erreur dans la page', not err2, err2[:3])
        pg.close()
    b.close()
srv.shutdown()
print('TOUT EST BON' if ok else 'IL Y A DES SOUCIS', flush=True)
sys.exit(0 if ok else 1)
