# essais/reprise.py — (10 déc.) le retour d'une pause, comme sur l'iPhone de Romain (mesure du 10 déc., 0 h 11) :
#   python3 essais/reprise.py [heros] [quatre|seul] [phase] [eteint]
# Il faut le serveur d'essai (serveur_essai.py) sur le port 8777. Le jeu jusqu'au GO de la phase, le combat 5 s, puis on imite l'iPhone :
# la page passe « cachée », chaque film qui jouait est arrêté et chaque moteur de son coupé PAR LE TÉLÉPHONE (les vraies fonctions, prises
# dans un autre cadre : le jeu ne le voit pas, comme sur l'iPhone), puis la page revient. Avec l'essai allumé (« e10-reprise » = 1),
# tout doit repartir seul ; avec « eteint », rien ne doit changer par rapport à avant (rien de branché).
import sys, time
from playwright.sync_api import sync_playwright
HEROS = sys.argv[1] if len(sys.argv) > 1 else 'barde'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'seul'
PHASE = int(sys.argv[3]) if len(sys.argv) > 3 else 2
ETEINT = 'eteint' in sys.argv
URL = 'http://localhost:8777/brumeval/enquete10/?essai=1'
ok = []
def note(bon, quoi, detail=''):
    ok.append(bon); print(('   OK  ' if bon else '  RATÉ ') + quoi + ((' — ' + str(detail)) if detail != '' else ''), flush=True)

CACHER = """(h) => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => h });
  Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => h ? 'hidden' : 'visible' });
  document.dispatchEvent(new Event('visibilitychange')); }"""
# l'iPhone arrête tout lui-même (les vraies fonctions, d'un autre cadre : le pont ne les voit pas)
IPHONE_COUPE = """() => { const f = document.createElement('iframe'); document.body.appendChild(f); const W = f.contentWindow;
  const L = (window.E10P ? E10P.medias : []).concat([...document.querySelectorAll('video,audio')]);
  let films = 0, sons = 0;
  for (const m of new Set(L)) { m.__testCoupe = false; if (!m.paused) { W.HTMLMediaElement.prototype.pause.call(m); m.__testCoupe = true; films++; } }
  for (const g of (window.E10P ? E10P.gains : [])) { const c = g.context; if (c.state === 'running' && !(c instanceof OfflineAudioContext)) { W.AudioContext.prototype.suspend.call(c); sons++; } }
  f.remove(); return { films, sons }; }"""
ETAT = """() => { const L = [...new Set((window.E10P ? E10P.medias : []).concat([...document.querySelectorAll('video,audio')]))];
  return { films: L.filter(m => !m.paused).map(m => [m.currentTime, (m.currentSrc || m.src).split('/').pop().slice(0, 30)]),
    sons: (window.E10P ? E10P.gains : []).map(g => g.context).filter(c => !(c instanceof OfflineAudioContext)).map(c => c.state),
    journal: window.E10P ? E10P.journal.slice(-8) : [], reprise: !!(window.E10P && E10P.reprise),
    coupes: L.filter(m => m.__testCoupe).map(m => m.ended ? 'fini' : m.paused ? 'ARRÊTÉ' : 'joue') }; }"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
                                                                         '--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 900, 'height': 420})
    pg = ctx.new_page(); err = []
    pg.on('pageerror', lambda e: err.append('page : ' + str(e)[:300]))
    pg.goto(URL)
    pg.evaluate("(o) => { if (o) localStorage.removeItem('e10-reprise'); else localStorage.setItem('e10-reprise', '1'); }", ETEINT)
    pg.reload()
    note(pg.inner_text('#bMesure') == ('🔧' if ETEINT else '🧪🔧'), 'la clé dit si l’essai est allumé', pg.inner_text('#bMesure'))
    pg.click('#heros [data-h="%s"]' % HEROS); pg.click('#modes [data-m="%s"]' % MODE); pg.click('#phases [data-p="%d"]' % PHASE)
    pg.click('#bJouer')
    def cadre():
        for f in pg.frames:
            if '/p%d' % PHASE in f.url: return f
        return None
    t = time.time(); f = None; vu = 0
    while time.time() - t < 400:
        f = cadre()
        try:
            if f and f.evaluate("window.E10P && E10P.vue === 'go'"): break
        except Exception: pass
        if time.time() - t > vu: vu += 20; print('   …', int(time.time() - t), 's', pg.inner_text('#nombre'), [x.url.split('/')[-2:] for x in pg.frames[1:]], flush=True)
        time.sleep(0.5)
    note(f is not None and f.evaluate("window.E10P && E10P.vue === 'go'"), 'écran GO de la phase %d' % PHASE, '%.0f s' % (time.time() - t))
    f.click('#e10gobt')
    time.sleep(6)
    a = f.evaluate(ETAT)
    note(a['reprise'] != ETEINT, 'la reprise est ' + ('absente (éteint)' if ETEINT else 'branchée dans la page'))
    print('   avant :', len(a['films']), 'films en lecture', a['films'][:4], '· sons', a['sons'])
    # le téléphone : on quitte (la page est cachée), il coupe tout, on revient 3 s plus tard — deux fois : il coupe après que la page
    # se sait cachée, puis (comme le son sur l'iPhone de Romain, déjà « interrupted » au moment où la page l'apprend) juste avant
    for tour, avant in ((1, False), (2, True)):
        a = f.evaluate(ETAT)
        if avant: c = f.evaluate(IPHONE_COUPE); time.sleep(0.3)
        f.evaluate(CACHER, True); pg.evaluate(CACHER, True)
        if not avant: c = f.evaluate(IPHONE_COUPE)
        time.sleep(3)
        b0 = f.evaluate(ETAT)
        print('   tour %d — coupé par « le téléphone » %s :' % (tour, 'avant' if avant else 'après'), c, '→ films en lecture', len(b0['films']), '· sons', b0['sons'])
        pg.evaluate(CACHER, False); f.evaluate(CACHER, False)
        time.sleep(2.5)
        r = f.evaluate(ETAT); time.sleep(0.8); r2 = f.evaluate(ETAT)
        avance = sum(1 for x, y in zip(r['films'], r2['films']) if y[0] != x[0])
        if ETEINT:
            note(all(x != 'joue' for x in r['coupes']) and all(s != 'running' for s in r['sons']), 'éteint : rien ne repart (comme avant : le défaut est là)', 'films coupés %s, sons %s' % (r['coupes'], r['sons']))
            break
        note(c['films'] > 0 and all(x != 'ARRÊTÉ' for x in r['coupes']), 'tour %d : les films coupés par le téléphone repartent' % tour, r['coupes'])
        note(('films %d' % c['films']) in ' '.join(r['journal'][-2:]), 'tour %d : le pont en a relancé autant, pas un de plus' % tour, r['journal'][-1:])
        note(avance == len(r2['films']), 'tour %d : ils avancent vraiment' % tour, avance)
        note(all(s == 'running' for s in r['sons']) and len(r['sons']) > 0, 'tour %d : le son repart' % tour, r['sons'])
        print('   journal du pont :', r['journal'][-3:])
    # la page se met en pause elle-même pendant qu'on est parti (son « suspend », son film « pause ») : on ne doit PAS la relancer
    if not ETEINT:
        f.evaluate(CACHER, True)
        f.evaluate("() => { for (const g of E10P.gains) { const c = g.context; if (!(c instanceof OfflineAudioContext)) c.suspend(); } for (const m of new Set(E10P.medias.concat([...document.querySelectorAll('video,audio')]))) m.pause(); }")
        time.sleep(1); f.evaluate(CACHER, False); time.sleep(2.5)
        q = f.evaluate(ETAT)
        note(len(q['films']) == 0 and all(s != 'running' for s in q['sons']), 'une pause voulue par la page reste en pause', '%d films, sons %s' % (len(q['films']), q['sons']))
    note(not err, 'aucune erreur', err[:3])
    b.close()
print('TOUT BON' if all(ok) else 'RATÉ')
