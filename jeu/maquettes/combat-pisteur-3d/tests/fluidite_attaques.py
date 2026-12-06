# fluidite_attaques.py [port 8770] : ce que la page demande à la carte graphique PENDANT les attaques du Pisteur, image par image.
# (Romain, 6 décembre : « il y avait des ralentissements quand le Pisteur a attaqué ».) On compte les appels coûteux : matières fabriquées
# (compileShader, linkProgram), images et tampons envoyés (texImage2D, bufferData), objets créés, dessins. Une ligne par image où ça bouge.
import time, sys, json
from playwright.sync_api import sync_playwright
port = sys.argv[1] if len(sys.argv) > 1 else '8770'
ESPION = """(() => { const C = window.__gl = {}; const P = WebGL2RenderingContext.prototype;
  for (const n of ['compileShader','linkProgram','texImage2D','texSubImage2D','texStorage2D','bufferData','bufferSubData','createBuffer','createTexture','createFramebuffer','renderbufferStorage','drawElements','drawArrays','readPixels','generateMipmap','createVertexArray']) {
    const f = P[n]; if (!f) continue; P[n] = function (...a) { C[n] = (C[n] || 0) + 1;
      if (n === 'bufferData' || n === 'bufferSubData') { const d = a[n === 'bufferData' ? 1 : 2]; C.octets = (C.octets || 0) + (d && d.byteLength || (typeof d === 'number' ? d : 0)); }
      if (n === 'texImage2D' || n === 'texSubImage2D') { const s = a[a.length - 1]; C.points = (C.points || 0) + ((s && s.width) ? s.width * s.height : (typeof a[3] === 'number' && typeof a[4] === 'number' ? a[3] * a[4] : 0)); }
      return f.apply(this, a); }; } })();"""
SUITE = {12: "P.ombre=true;P.fondu=1;lancer(1)", 45: "lancer(1)", 66: "lancer(1)", 87: "lancer(1)", 115: "P.ombre=true;P.fondu=1;lancer(2)", 150: "lancer(1)", 171: "lancer(1)", 192: "lancer(1)", 220: "P.ombre=true;P.fondu=1;lancer(1)",
         255: "sautDemande=true", 285: "P.ombre=true;P.fondu=1;P.hp=40;lancer(4)", 330: "tuer(G[0],\\\"dague\\\")", 350: "tuer(G[0],\\\"dague\\\")", 365: "P.ombre=true;P.fondu=1;"}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}, device_scale_factor=1); err = []; pg.on('pageerror', lambda e: err.append(str(e))); pg.add_init_script(ESPION)
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5)
    X, Y = 19.0, 12.6
    pg.evaluate("__essai.QUAL.depuis=-1e9; __pt.invincible(true); __pt.scene([%s,%s,0], [{t:'dalle',x:%s,y:%s,fa:3.14},{t:'colosse',x:%s,y:%s,fa:0},{t:'chien',x:%s,y:%s,fa:3.14}])" % (X, Y, X - 2.6, Y, X + 2.9, Y + 0.4, X - 1.5, Y + 2.0))
    pg.evaluate("__pt.ev('for(const g of G){g.hp=g.max=900;}')"); time.sleep(1.0)
    pg.evaluate('(()=>{let T=performance.now();window.__T=T;performance.now=()=>window.__T;})()'); pg.evaluate('__pt.figer(true)'); time.sleep(0.3)
    import os; os.makedirs('/tmp/perf', exist_ok=True); [os.remove('/tmp/perf/' + x) for x in os.listdir('/tmp/perf') if x.startswith('prog_')]
    connus = set(pg.evaluate("__essai.rendu.info.programs.map(p => p.name + ' #' + p.id + ' ' + p.cacheKey)")); open('/tmp/perf/prog_avant.txt', 'w').write('\n'.join(sorted(connus)))
    avant = pg.evaluate("JSON.stringify(window.__gl)"); avant = json.loads(avant); tot = {}; lignes = []
    for f in range(420):
        if f in SUITE: pg.evaluate("__pt.ev('%s')" % SUITE[f])
        r = json.loads(pg.evaluate("(()=>{ const t0 = Date.now(); __pt.pas(2); window.__T += 1000/30; window.V3TICK(); const i = __essai.rendu.info; return JSON.stringify({gl: window.__gl, e: JEU.P.etat, ms: Date.now() - t0, prog: i.programs.length, geo: i.memory.geometries, tex: i.memory.textures, hs: JEU.hitstop}); })()"))
        d = {k: r['gl'].get(k, 0) - avant.get(k, 0) for k in r['gl']}; avant = r['gl']
        cle = r['e']; t = tot.setdefault(cle, {'n': 0, 'ms': 0, 'dessins': 0, 'octets': 0, 'points': 0}); t['n'] += 1; t['ms'] += r['ms']; t['dessins'] += d.get('drawElements', 0) + d.get('drawArrays', 0); t['octets'] += d.get('octets', 0); t['points'] += d.get('points', 0)
        rare = {k: v for k, v in d.items() if v and k in ('compileShader', 'linkProgram', 'createBuffer', 'createTexture', 'createFramebuffer', 'renderbufferStorage', 'texStorage2D', 'readPixels', 'generateMipmap', 'createVertexArray')}
        if d.get('linkProgram'):
            noms = pg.evaluate("__essai.rendu.info.programs.map(p => p.name + ' #' + p.id + ' ' + p.cacheKey)"); neufs = [n for n in noms if n not in connus]; connus.update(noms)
            for n in neufs: lignes.append('      NOUVELLE MATIÈRE : ' + n[:60]); open('/tmp/perf/prog_%d.txt' % f, 'a').write(n + '\n')
        if rare or f in SUITE: lignes.append('%3d %-10s %4d ms  dessins %3d  prog %d geo %d tex %d  %s%s' % (f, cle, r['ms'], d.get('drawElements', 0) + d.get('drawArrays', 0), r['prog'], r['geo'], r['tex'], rare or '', '   <- ' + SUITE[f] if f in SUITE else ''))
    print('\n'.join(lignes)); print()
    for k, t in tot.items(): print('%-10s %3d images : %5.0f ms, %5.1f dessins, %7.0f octets de tampons, %8.0f points d\'image envoyés — par image' % (k, t['n'], t['ms'] / t['n'], t['dessins'] / t['n'], t['octets'] / t['n'], t['points'] / t['n']))
    print('erreurs', err[:3]); b.close()
