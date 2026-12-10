# essais/figes.py — (10 déc., 1 h 30) les films figés de la phase 3 et la boîte noire (pont.js, essai 🧪 allumé) :
#   python3 essais/figes.py [heros] [quatre|seul]
# Il faut le serveur d'essai (serveur_essai.py) sur le port 8777. (1) Un vrai combat contre Raban pendant 40 s : AUCUN film ne doit être
# pris pour figé (pas de fausse alerte). (2) Un film qui « joue » mais n'avance plus (vitesse 0, comme un décodeur bloqué) : le pont le
# voit, le relance, le recharge — et il repart. (3) La boîte noire est gardée, et la page de mesure la recopie.
import sys, time, json
from playwright.sync_api import sync_playwright
HEROS = sys.argv[1] if len(sys.argv) > 1 else 'barde'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'quatre'
URL = 'http://localhost:8777/brumeval/enquete10/?essai=1'
ok = []
def note(bon, quoi, detail=''):
    ok.append(bon); print(('   OK  ' if bon else '  RATÉ ') + quoi + ((' — ' + str(detail)) if detail != '' else ''), flush=True)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
                                                                         '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 900, 'height': 420}); err = []
    pg.on('pageerror', lambda e: err.append('page : ' + str(e)[:300]))
    pg.goto(URL); pg.evaluate("localStorage.setItem('e10-reprise', '1'); localStorage.removeItem('e10-boite-noire')"); pg.reload()
    pg.click('#heros [data-h="%s"]' % HEROS); pg.click('#modes [data-m="%s"]' % MODE); pg.click('#phases [data-p="3"]'); pg.click('#bJouer')
    t = time.time(); f = None
    while time.time() - t < 400:
        f = next((x for x in pg.frames if '/p3/' in x.url), None)
        try:
            if f and f.evaluate("window.E10P && E10P.vue === 'go'"): break
        except Exception: pass
        if int(time.time() - t) % 30 == 0: print('   …', int(time.time() - t), 's', pg.inner_text('#nombre'), pg.inner_text('#cDiag'), [x.url[-50:] for x in pg.frames[1:]], flush=True)
        time.sleep(1)
    note(f is not None, 'écran GO de la phase 3', '%.0f s' % (time.time() - t))
    f.click('#e10gobt')
    # (1) un vrai combat, 40 s : combien de films ont joué, et aucune fausse alerte
    vus = set()
    for k in range(80):
        time.sleep(0.5)
        for n in f.evaluate("() => E10P.medias.filter(m => m.tagName === 'VIDEO' && !m.paused).map(m => (m.currentSrc || m.src).slice(-12))"): vus.add(n)
    j = f.evaluate("E10P.journal.slice()")
    fausses = [l for l in j if 'figé' in l]
    note(len(vus) >= 1, 'des films ont joué pendant le combat', len(vus))
    note(not fausses, 'aucun film pris pour figé à tort', fausses[:3])
    # (2) un film qui dit jouer mais n'avance plus
    r = f.evaluate("""async () => {
      const b = await (await fetch('boule.mp4')).blob(); const v = document.createElement('video'); v.muted = true; v.playsInline = true; v.loop = true;
      v.src = URL.createObjectURL(b); window.__essaiFilm = v; await v.play(); await new Promise(o => setTimeout(o, 1500));
      const t0 = v.currentTime; v.playbackRate = 0; return { t0, nom: (v.currentSrc || '').slice(0, 5) }; }""")
    time.sleep(6)
    s = f.evaluate("() => { const v = window.__essaiFilm; return { paused: v.paused, t: v.currentTime, rate: v.playbackRate, j: E10P.journal.filter(l => l.includes('figé')) }; }")
    time.sleep(1)
    t2 = f.evaluate("window.__essaiFilm.currentTime")
    note(any('→ relancé' in l for l in s['j']), 'le film figé est vu et relancé', s['j'][:1])
    note(any('→ rechargé' in l for l in s['j']), 'toujours figé : rechargé', s['j'][1:2])
    note(any('boule.mp4' in l for l in s['j']), 'la boîte noire sait quel film (par sa taille)', s['j'][:1])
    note(not s['paused'] and t2 != s['t'], 'après le rechargement, il repart', 'vitesse %s, %.2f → %.2f s' % (s['rate'], s['t'], t2))
    # (2b) (10 déc., 1 h 56 : la boîte noire de Romain — « ERREUR 3 », le téléphone n'a pas su décoder) un film cassé PENDANT qu'il joue,
    # qui se remet après un rechargement : rechargé tout de suite, là où il devrait en être ; un film qui reste cassé : arrêté après 3
    # rechargements ; un film cassé AVANT que la page le lance : rechargé au départ. (L'erreur est imitée : le téléphone d'ici décode tout.)
    PREP = """async (n) => { const b = await (await fetch('boule.mp4')).blob(); const v = document.createElement('video'); v.muted = true; v.playsInline = true; v.loop = true;
      v.src = URL.createObjectURL(b); window[n] = v; await v.play(); await new Promise(o => setTimeout(o, 1200)); return v.currentTime; }"""
    CASSER = "(n) => { Object.defineProperty(window[n], 'error', { configurable: true, get: () => ({ code: 3 }) }); window[n].dispatchEvent(new Event('error')); }"
    f.evaluate("() => { window.__essaiFilm.pause(); }")
    ta = f.evaluate(PREP, '__fA'); f.evaluate(CASSER, '__fA'); time.sleep(0.4)
    f.evaluate("() => { delete window.__fA.error; }"); time.sleep(2)
    j = f.evaluate("E10P.journal.filter(l => l.includes('erreur'))")
    tA = f.evaluate("window.__fA.currentTime"); time.sleep(0.6); tA2 = f.evaluate("window.__fA.currentTime")
    note(any('film en erreur 3' in l and '→ rechargé à' in l for l in j), 'film cassé en jouant : rechargé tout de suite', j[-1:])
    note(tA2 != tA and not f.evaluate("window.__fA.paused"), 'il repart', '%.2f → %.2f s' % (tA, tA2))
    f.evaluate("() => { window.__fA.pause(); }")
    f.evaluate(PREP, '__fB'); f.evaluate(CASSER, '__fB'); time.sleep(7)
    j = f.evaluate("E10P.journal.filter(l => l.includes('boule'))")
    note(any('3 rechargements' in l for l in j) and f.evaluate("window.__fB.paused"), 'film qui reste cassé : arrêté (la peinture)', j[-1:])
    f.evaluate(PREP, '__fC'); f.evaluate("() => window.__fC.pause()")
    f.evaluate("(n) => Object.defineProperty(window[n], 'error', { configurable: true, get: () => ({ code: 3 }) })", '__fC')
    f.evaluate("() => { window.__fC.play().catch(() => {}); }"); time.sleep(0.3)
    j = f.evaluate("E10P.journal.filter(l => l.includes('au départ'))")
    note(any('film en erreur 3 au départ : boule.mp4' in l for l in j), 'film cassé avant d’être lancé : rechargé au départ', j[-1:])
    f.evaluate("() => { delete window.__fC.error; window.__fC.pause(); window.__fB.pause(); }")
    # (3) la boîte noire, puis la page de mesure qui la recopie
    bn = json.loads(pg.evaluate("localStorage.getItem('e10-boite-noire') || 'null'") or 'null')
    note(bool(bn) and bn.get('page') == 'p3' and bn.get('figes', 0) >= 2, 'la boîte noire est gardée', bn and {k: bn[k] for k in ('h', 'page', 'films', 'figes')})
    pg.goto(URL); time.sleep(2); pg.click('#bMesure'); txt = ''
    for k in range(20):   # (lu par la page elle-même : la liste des cadres de Playwright est parfois en retard)
        time.sleep(0.5)
        txt = pg.evaluate("(() => { const f = [...document.querySelectorAll('iframe')].pop(); try { return (f.contentDocument.querySelector('#j') || {}).textContent || ''; } catch (e) { return ''; } })()")
        if 'fin de la boîte noire' in txt or 'boîte noire : vide' in txt: break
    note('la boîte noire du dernier combat' in txt and 'boule.mp4' in txt, 'la page de mesure la recopie', [l for l in txt.split('\n') if 'boîte noire' in l][:1])
    note(not err, 'aucune erreur', err[:3])
    b.close()
print('TOUT BON' if all(ok) else 'RATÉ')
