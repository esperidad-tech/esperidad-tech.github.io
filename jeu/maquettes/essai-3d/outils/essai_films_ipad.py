# essai_films_ipad.py : les films du combat sur une tablette qui refuse de lancer un film sans qu'on ait touché l'écran (comme un iPad
# en mode économie d'énergie, ou Safari) — Romain, 8 déc., 15 h 19 : « quand j'ai lancé le combat, les vidéos ne se lançaient pas ».
# On imite la règle : play() refusé hors d'un toucher, sauf pour un film déjà lancé une fois pendant un toucher. Puis on joue le combat en
# temps réel et on regarde quels films ont vraiment tourné. Argument « tel » : sans l'imitation (comme avant).
import time, sys, json
from playwright.sync_api import sync_playwright
REGLE = """(() => { const o = HTMLMediaElement.prototype.play; window.__refus = 0; window.__geste = false;
  for (const ev of ['pointerdown', 'pointerup', 'click', 'touchend', 'keydown']) addEventListener(ev, () => { window.__geste = true; setTimeout(() => { window.__geste = false; }, 0); }, true);
  HTMLMediaElement.prototype.play = function () { if (!this.__debloqueIPAD && !window.__geste) { window.__refus++; return Promise.reject(new DOMException('refusé hors toucher', 'NotAllowedError')); }
    this.__debloqueIPAD = true; const r = o.call(this); r.then(() => { this.__aJoue = true; }).catch(() => {}); return r; };
  const d = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, 'readyState');   // (et, comme Safari, pas d'image tant que le film n'a pas joué une fois)
  Object.defineProperty(HTMLMediaElement.prototype, 'readyState', { get() { const v = d.get.call(this); return this.__aJoue ? v : Math.min(v, 1); } }); })();"""
ipad = 'tel' not in sys.argv
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 520, 'height': 240})
    if ipad: ctx.add_init_script(REGLE)
    pg = ctx.new_page(); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    E = pg.evaluate
    pg.goto('http://localhost:8766/index.html'); pg.click('#choix [data-q="barde"]')
    for i in range(400):
        if E("!!(window.__essai && window.__essai.pret && document.querySelector('#bCombat'))"): break
        time.sleep(0.25)
    time.sleep(1)
    if 'page' in sys.argv:
        E("window.name = JSON.stringify({ brumeval: { tiers: 1, vie: 1000, pisteur: 15, qui: 'barde' } }); location.reload()"); time.sleep(2)
        for i in range(400):
            if E("!!(window.__essai && window.__essai.DEP && window.__essai.DEP.ouvert)"): break
            time.sleep(0.25)
    else: pg.click('#bCombat')
    t1 = time.time()
    for i in range(300):
        if E('__essai.DEP.pret'): break
        time.sleep(0.25)
    print('prêt après %.1f s ; complet : %s ; %s' % (time.time() - t1, E('__essai.DEP.complet'), E('__essai.DEP.manque')), flush=True)
    pg.click('#dGo'); t2 = time.time()
    for i in range(40):
        if E('__essai.P2.actif'): break
        time.sleep(0.25)
    print('combat parti %.1f s après GO' % (time.time() - t2), flush=True)
    E("""(() => { window.__vus = {}; const nom = el => el.__nom || (el.__nom = (el.src || '').slice(-12) + '#' + Math.random().toString(36).slice(2, 5));
      setInterval(() => { for (const el of window.__essai.filmsDuCombat().map(V => V.el)) { if (!el.paused && el.currentTime > 0.15) { const k = el.__etiq || '?'; window.__vus[k] = (window.__vus[k] || 0) + 1; } } }, 200); })()""")
    E("""(() => { const e = window.__essai; const F = e.filmsDuCombat(); const noms = ['vague', 'éclairs', ...Object.keys(e.CP.zones).map(z => 'coup-' + z)];
      F.forEach((V, i) => { V.el.__etiq = i < noms.length ? noms[i] : (e.VID.impact.includes(V) ? 'impact' : e.VID.brise.includes(V) ? 'bris' : 'fournaise'); }); })()""")
    attaques = []
    print('partition du tiers 1 :', E("({ vagues: __essai.PART.partition(1).vagues.slice(0, 3), attaques: __essai.PART.partition(1).attaques.slice(0, 8).map(a => [a.t, a.q]) })"), flush=True)
    while time.time() - t2 < 75:
        time.sleep(2); E("__essai.h.vie = Math.max(__essai.h.vie, 60)")
    j = E("__essai.P2.journal.filter(e => e.quoi === 'attaque').map(e => e.q)")
    vus = E('window.__vus'); refus = E('window.__refus || 0')
    print('attaques :', j); print('films qui ont vraiment tourné :', vus); print('play() refusés :', refus, '; images/s :', E("document.querySelector('#ips').textContent"))
    print('erreurs', err[:4]); b.close()
