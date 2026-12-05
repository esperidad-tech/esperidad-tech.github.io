import time, sys, json
from playwright.sync_api import sync_playwright
W, H = 844, 390
PR = float(sys.argv[1]) if len(sys.argv) > 1 else 1
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': W, 'height': H}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:8770/index.html')
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !!window.SOL3 && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5); pg.evaluate("__pt.invincible(true); __essai.QUAL.depuis=-1e9; __essai.rendu.setPixelRatio(%s)" % PR)
    G5 = "[{t:'dalle',x:14.5,y:12.8,fa:0},{t:'javelot',x:13,y:10.5,fa:0},{t:'chien',x:19,y:14,fa:3.1},{t:'chien',x:15.5,y:14.6,fa:0},{t:'faucheur',x:19.5,y:11,fa:3.1}]"
    def scene(pos, sc):
        pg.evaluate("__pt.figer(false); __pt.scene(%s, %s)" % (pos, sc))
        pg.evaluate("__pt.ev('for(const g of G){g.mode=\"chasse\";g.voit=true;g.rem=1;g.su={x:P.x,y:P.y};g.suT=tReel;g.reagit=0;g.jamaisVu=true;g.vuMaint=true;g.sonne=99;}')")
        time.sleep(2.5); pg.evaluate("__pt.figer(true)"); time.sleep(0.8)
    pg.evaluate("""()=>{ window.__mes=(n)=>{const E=__essai,gl=E.rendu.getContext(),px=new Uint8Array(4); const un=()=>{ for(const l of (E.salle.proj||[])) if(l.l.shadow.intensity>0) l.l.shadow.needsUpdate=true; E.rendu.render(E.scene,E.cam); gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);}; un(); un(); const t=performance.now(); for(let i=0;i<n;i++)un(); const d=(performance.now()-t)/n; const i=E.rendu.info.render; let lum=0; E.scene.traverse(o=>{if(o.isLight)lum++;}); return [Math.round(d), i.calls, i.triangles, lum, (E.salle.proj||[]).map(l=>+l.l.shadow.intensity.toFixed(2)).join('/')];}; }""")
    def mes(nom, n=4):
        r = pg.evaluate("__mes(%d)" % n); print('%-44s %5d ms   appels %3d  triangles %7d  lumières %d  ombres %s' % (nom, r[0], r[1], r[2], r[3], r[4])); return r[0]
    scene("[17,12.5,0]", "[]"); mes('centre, 0 golem')
    scene("[17,12.5,0]", G5); mes('centre, 5 golems')
    scene("[9.2,15.2,0]", "[{t:'dalle',x:11.5,y:15.5,fa:3.1},{t:'chien',x:7.5,y:13.6,fa:1.5},{t:'chien',x:10.5,y:17.3,fa:3.1}]"); mes('près du cristal (ombre), 3 golems')
    scene("[9.2,15.2,0]", "[]"); mes('près du cristal (ombre), 0 golem')
    print(err[:2]); b.close()
