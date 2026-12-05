import time, sys, json
from playwright.sync_api import sync_playwright
vague = int(sys.argv[1]) if len(sys.argv) > 1 else 2
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:8770/index.html')
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !!window.SOL3 && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click("#btnGo", force=True); time.sleep(0.5); pg.evaluate("__pt.invincible(true); __essai.QUAL.depuis=-1e9; __essai.rendu.setPixelRatio(1)")
    print(pg.evaluate("Object.keys(__pt).join(',')"))
    print(pg.evaluate("Object.keys(JEU).join(',')"))
    sc = sys.argv[2] if len(sys.argv) > 2 else "[{t:'dalle',x:13,y:12.8,fa:0},{t:'javelot',x:12,y:11,fa:0},{t:'chien',x:14,y:14,fa:0},{t:'chien',x:11,y:13,fa:0},{t:'faucheur',x:10,y:12,fa:0}]"
    pg.evaluate("__pt.scene([17,12.5,0], %s)" % sc)
    pg.evaluate("__pt.ev('for(const g of G){g.mode=\"chasse\";g.voit=true;g.rem=1;g.su={x:P.x,y:P.y};g.suT=tReel;g.reagit=0;g.jamaisVu=true;g.vuMaint=true;}')")
    time.sleep(3)
    cdp = pg.context.new_cdp_session(pg)
    cdp.send('Profiler.enable'); cdp.send('Profiler.setSamplingInterval', {'interval': 500}); cdp.send('Profiler.start')
    pg.evaluate("""()=>{const R=__essai.rendu; window.__n=0; window.__calls=[]; const o=R.render.bind(R); R.info.autoReset=false; window.__rr=0; R.render=function(s,c){window.__rr++; return o(s,c);};}""")
    t0=time.time(); time.sleep(8)
    prof = cdp.send('Profiler.stop')['profile']
    r = pg.evaluate("""()=>{const R=__essai.rendu,i=R.info; let sk=0,mesh=0,lum=0,omb=0; __essai.scene.traverse(o=>{if(o.isSkinnedMesh)sk++; if(o.isMesh)mesh++; if(o.isLight){lum++; if(o.castShadow)omb++;}}); return {ips:__essai.ips, pr:__essai.QUAL.pr, rendusParAppel:window.__rr, prog:i.programs.length, tex:i.memory.textures, geo:i.memory.geometries, sk,mesh,lum,omb, G:JEU.G.length};}""")
    print(r, 'en', round(time.time()-t0,1),'s')
    # agrège
    nodes = {n['id']: n for n in prof['nodes']}
    dt = prof['timeDeltas']; samples = prof['samples']
    self_t = {}
    for s, d in zip(samples, dt):
        n = nodes[s]; cf = n['callFrame']; k = (cf['functionName'] or '(anonyme)', cf['url'].split('/')[-1], cf['lineNumber'])
        self_t[k] = self_t.get(k, 0) + d
    tot = sum(self_t.values())
    print('total échantillonné', round(tot/1e6,2),'s')
    for k, v in sorted(self_t.items(), key=lambda x: -x[1])[:45]:
        print('%6.1f %%  %s  %s:%s' % (v*100/tot, k[0], k[1], k[2]))
    json.dump(prof, open('/tmp/perf/prof.json','w'))
    print('erreurs', err[:2]); b.close()
