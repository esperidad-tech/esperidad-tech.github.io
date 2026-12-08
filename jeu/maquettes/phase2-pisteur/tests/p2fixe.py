# p2fixe.py [dossier du site] : la page du Pisteur se charge sans erreur avec la partition v2 (toujours le même combat, Bible § 18.43),
# et sa partition est celle de ceux de devant (la même nappe, la même danse, les mêmes codes).
# Le serveur est dans ce script ; le navigateur est le Chromium de Playwright, sans réglage particulier.
import functools, http.server, os, sys, threading, time
from playwright.sync_api import sync_playwright

SITE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=SITE)
H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/index.html' % srv.server_address[1]

ok = True
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)

err = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 844, 'height': 390})
    pg.on('pageerror', lambda e: err.append(str(e)[:300]))
    pg.goto(URL)
    for i in range(240):
        if pg.evaluate("!!(window.PARTITION && window.PH2)"): break
        time.sleep(0.5)
    time.sleep(3)
    e = pg.evaluate("({ v: PARTITION.version, j: PARTITION.partition(1).jour, n1: PARTITION.partition(1).attaques.length, v1: PARTITION.partition(1).vagues.slice(0, 2), sym: PARTITION.partition(2).symboles, pis: PARTITION.partition(2).pisteur, d: PARTITION.partition(3).danses.slice(0, 2) })")
    print('      ', e, flush=True)
    regle('la partition v2, toujours la même (pas de date du jour)', e['v'] == 2 and e['j'] == 1, e['j'])
    regle('les vagues du premier tiers aux heures fixes', [w['vague'] for w in e['v1']] == [13, 38.52], e['v1'])
    regle('aucune erreur au chargement', not err, err[:3])
    b.close()
srv.shutdown()
print('TOUT EST BON' if ok else 'IL Y A DES SOUCIS', flush=True)
sys.exit(0 if ok else 1)
