# essais/duree_go.py — combien de temps le toucher de GO occupe-t-il la page ? (Romain, 9 déc., 18 h 47 : « quand j'appuie sur Go, c'est
# pas instantané […] il y ait 0 seconde d'attente »)
#   python3 essais/duree_go.py <heros> <phase 2|3> [port] [ipad]
# On mesure, dans la page, le temps passé d'un bloc dans le toucher de GO (ce que fait le pont : ouvrir le son, lâcher ou lancer le
# combat, débloquer les films), puis le temps jusqu'à la première image dessinée ensuite. Marche avec l'ancienne version du site comme
# avec la nouvelle (pour comparer : servir l'ancienne sur un autre port). Chrome sans écran dessine très lentement (2 à 3 images par
# seconde) : le temps « d'un bloc » est le chiffre qui compte ; il est bien plus petit sur une vraie tablette, mais dans les mêmes rapports.
import sys, time
from playwright.sync_api import sync_playwright
HEROS = sys.argv[1] if len(sys.argv) > 1 else 'barde'
PHASE = int(sys.argv[2]) if len(sys.argv) > 2 else 2
PORT = next((a for a in sys.argv[3:] if a.isdigit()), '8777')
IPAD = 'ipad' in sys.argv
REGLE = """(() => { const o = HTMLMediaElement.prototype.play; window.__geste = false;
  for (const ev of ['pointerdown', 'pointerup', 'click', 'touchend', 'keydown']) addEventListener(ev, () => { window.__geste = true; setTimeout(() => { window.__geste = false; }, 0); }, true);
  HTMLMediaElement.prototype.play = function () { if (!this.__debloqueIPAD && !window.__geste) return Promise.reject(new DOMException('refusé hors toucher', 'NotAllowedError'));
    this.__debloqueIPAD = true; const r = o.call(this); r.then(() => { this.__aJoue = true; }).catch(() => {}); return r; };
  const d = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, 'readyState');
  Object.defineProperty(HTMLMediaElement.prototype, 'readyState', { get() { const v = d.get.call(this); return this.__aJoue ? v : Math.min(v, 1); } }); })();"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = b.new_context(viewport={'width': 900, 'height': 420})
    if IPAD: ctx.add_init_script(REGLE)
    pg = ctx.new_page()
    pg.goto('http://localhost:%s/brumeval/enquete10/?essai=1' % PORT, wait_until='commit'); time.sleep(1.5)
    pg.click('#heros [data-h="%s"]' % HEROS); pg.click('#modes [data-m="quatre"]'); pg.click('#phases [data-p="%d"]' % PHASE)
    t0 = time.time(); pg.click('#bJouer'); f = None; vu = None
    while time.time() - t0 < 300:
        pg.evaluate('1')
        f = next((x for x in pg.frames if '/p2' in x.url or '/p3/' in x.url), None)
        try: vu = f.evaluate("window.E10P ? E10P.vue || '' : ''") if f else ''
        except Exception: vu = ''
        if vu == 'go': break
        if vu in ('tourne', 'toucher'):
            print('   premier écran (%s) : touché à %.1f s' % (vu, time.time() - t0)); f.click('#e10gobt'); time.sleep(0.5)
        time.sleep(0.3)
    print('   écran GO à %.1f s' % (time.time() - t0))
    time.sleep(2.5)
    f.evaluate("""(() => { const P = E10P, A = P.adaptateur, M = window.__mes = { debut: 0, fin: 0, image: 0, parts: {} };
      const enrober = (o, n) => { const f0 = o[n]; if (!f0) return; o[n] = function () { const t = performance.now(); if (!M.debut) M.debut = t; try { return f0.apply(this, arguments); } finally { M.fin = performance.now(); M.parts[n] = Math.round(M.fin - t); } }; };
      enrober(P, 'ouvrirSon'); enrober(P, 'debloquer'); enrober(A, 'partir');
      const b = document.getElementById('e10gobt'); addEventListener('click', e => { if (e.target === b) { M.clic = performance.now(); requestAnimationFrame(() => requestAnimationFrame(() => { M.image = performance.now(); })); } }, true); })()""")
    f.click('#e10gobt'); time.sleep(4)
    m = f.evaluate("(() => { const M = window.__mes; return { bloc: Math.round(M.fin - M.debut), parts: M.parts, image: M.image ? Math.round(M.image - M.clic) : null, journal: E10P.journal.slice(-5) }; })()")
    print('   LE TOUCHER DE GO : %d ms d\'un bloc %s ; deuxième image dessinée %s ms après le toucher' % (m['bloc'], m['parts'], m['image']))
    print('   journal du pont :', m['journal'])
    b.close()
