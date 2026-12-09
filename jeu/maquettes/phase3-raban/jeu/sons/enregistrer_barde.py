# enregistre, dans la vraie page de la phase 2, les accords de luth du Barde (fabriqués par le moteur du jeu) pour une durée de lancement donnée
import time, sys, json, base64, struct, wave
from playwright.sync_api import sync_playwright
INIT = """(() => { const AC0 = window.AudioContext || window.webkitAudioContext; window.__rec = []; window.__recOn = false;
  class AC1 extends AC0 { constructor(o) { super(o); const g = super.createGain(), sp = super.createScriptProcessor(4096, 2, 2), muet = super.createGain(); muet.gain.value = 0;
      g.connect(super.destination); g.connect(sp); sp.connect(muet); muet.connect(super.destination);
      sp.onaudioprocess = e => { if (window.__recOn) { const a = e.inputBuffer.getChannelData(0), b = e.inputBuffer.getChannelData(1), m = new Float32Array(a.length); for (let i = 0; i < a.length; i++) m[i] = (a[i] + b[i]) / 2; window.__rec.push(m); } };
      this.__faux = g; }
    get destination() { return this.__faux || super.destination; } }
  window.AudioContext = AC1; window.webkitAudioContext = AC1; })();"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); pg.add_init_script(INIT); pg.goto('http://localhost:8767/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
    for i in range(300):
        if E('!!(window.__essai&&window.__essai.pret)'): break
        time.sleep(0.5)
    E('__essai.sonInit()')
    for i in range(600):
        if E('__essai.SONS_PRETS()'): break
        time.sleep(0.5)
    time.sleep(1.5)
    for nom, q, D in (('sort-barde', 'feu', 3.0), ('soin-barde', 'soin', 2.0)):
        E("window.__rec = []; window.__recOn = true"); time.sleep(0.25)
        E("__essai.son('charge', { d: %s, q: '%s' }); setTimeout(() => __essai.son('part', { q: '%s' }), %d)" % (D, q, q, int(D * 1000))); time.sleep(D + 3.2)
        r = E("(() => { window.__recOn = false; const n = window.__rec.reduce((a, x) => a + x.length, 0), o = new Float32Array(n); let k = 0; for (const x of window.__rec) { o.set(x, k); k += x.length; } const u = new Uint8Array(o.buffer); let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode.apply(null, u.subarray(i, i + 8192)); return [btoa(s), (new (Object.getPrototypeOf(AudioContext))()).sampleRate]; })()")
        raw = base64.b64decode(r[0]); open('sons/roles/%s.f32 (chemin à adapter)' % nom, 'wb').write(raw); print(nom, len(raw) // 4 / r[1], 's à', r[1], 'Hz')
    b.close()
