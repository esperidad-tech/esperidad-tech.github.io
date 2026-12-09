# essais/coince.py — les chargements qui coincent (Romain, 9 déc., 18 h 47 : « ça bloque au chargement. Ça arrive assez souvent […] il faut
# que tu règles vraiment ce souci »). On fait coincer le chargement exprès, de plusieurs façons, et on vérifie que le jeu s'en sort SEUL,
# sans qu'on touche rien, jusqu'à l'écran d'avant le jeu.
#   python3 essais/coince.py [fichier] [manifeste] [boite] [page] [taille]      (sans rien : tous)
# Il faut le serveur d'essai (serveur_essai.py) sur le port 8777.
#   fichier   : pendant le téléchargement, deux fichiers ne répondent jamais la première fois (comme un wifi qui lâche une demande)
#   manifeste : le manifeste ne répond pas la première fois
#   boite     : le « service worker » de la boîte ne s'installe jamais
#   page      : la page du combat reste figée à 50 % la première fois (comme une page qui attend un fichier qui ne vient pas)
#   taille    : un fichier arrive coupé (plus court que prévu) la première fois
import sys, time, json
from playwright.sync_api import sync_playwright
QUOI = [a for a in sys.argv[1:]] or ['fichier', 'manifeste', 'boite', 'page', 'taille']
URL = 'http://localhost:8777/brumeval/enquete10/?essai=1'
ok = []
def note(bon, quoi, detail=''):
    ok.append(bon); print(('   OK  ' if bon else '  RATÉ ') + quoi + ((' — ' + str(detail)) if detail != '' else ''), flush=True)

def essai(p, nom):
    print('===', nom, flush=True)
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = b.new_context(viewport={'width': 900, 'height': 420})
    vus = {}
    def une_fois(route, cle, comment):
        vus[cle] = vus.get(cle, 0) + 1
        if vus[cle] == 1:
            if comment == 'muet': return               # (jamais de réponse)
            if comment == 'coupe': return route.fulfill(status=200, body=b'x' * 1000, headers={'Content-Type': 'application/octet-stream'})
        route.continue_()
    if nom == 'fichier':
        ctx.route('**/p1-barde/images/temple.jpg*', lambda r: une_fois(r, 'temple', 'muet'))
        ctx.route('**/polices/nunito-latin-900-normal.woff2*', lambda r: une_fois(r, 'police', 'muet'))
    if nom == 'manifeste': ctx.route('**/manifeste.json*', lambda r: une_fois(r, 'manifeste', 'muet'))
    if nom == 'taille': ctx.route('**/p1-barde/images/temple.jpg*', lambda r: une_fois(r, 'temple', 'coupe'))
    if nom == 'boite': ctx.add_init_script("if (navigator.serviceWorker && window === top) navigator.serviceWorker.register = () => new Promise(() => {});")
    if nom == 'page': ctx.add_init_script("""if (/p1-barde/.test(location.pathname) && !/[&?]r=/.test(location.search))
      setInterval(() => { const P = window.E10P; if (P && P.adaptateur) { P.adaptateur.etat = () => 'charge'; P.adaptateur.progres = () => 0.5; } }, 30);""")
    pg = ctx.new_page(); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:200]))
    pg.goto(URL, wait_until='commit'); time.sleep(1.5)
    pg.click('#heros [data-h="barde"]'); pg.click('#modes [data-m="seul"]'); t0 = time.time(); pg.click('#bJouer')
    vue = None; textes = []
    while time.time() - t0 < 110:
        s = pg.evaluate("[document.getElementById('nombre').textContent, document.getElementById('cTexte').textContent, !document.getElementById('bReessayer').hidden]")
        if s[1] not in textes: textes.append(s[1])
        f = next((x for x in pg.frames if '/p1-' in x.url), None)
        try: vue = f.evaluate("window.E10P ? E10P.vue || '' : ''") if f else ''
        except Exception: vue = ''
        if vue in ('go', 'tourne'): break
        time.sleep(0.5)
    d = time.time() - t0
    soucis = json.loads(pg.evaluate("localStorage.getItem('e10-soucis') || '[]'"))
    note(vue in ('go', 'tourne'), 'le jeu arrive seul à son écran d\'avant le jeu', '%.0f s' % d)
    if nom in ('fichier', 'manifeste', 'taille'): note(all(v >= 2 for v in vus.values()) and len(vus) > 0, 'ce qui ne répondait pas a été redemandé', vus)
    if nom in ('boite', 'page'): note(len(soucis) > 0, 'le souci est noté pour Romain (au bas de l\'accueil)', soucis[-1][:150] if soucis else '')
    print('      textes vus :', textes, '| soucis notés :', soucis, '| erreurs :', err[:3], flush=True)
    b.close()

with sync_playwright() as p:
    for q in QUOI: essai(p, q)
print('TOUT BON' if all(ok) else 'À REVOIR')
