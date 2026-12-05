import time, sys, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1)
    pg.goto('http://localhost:8770/index.html')
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !!window.SOL3 && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(1.5); pg.evaluate("__pt.invincible(true); __essai.QUAL.depuis=-1e9; __essai.rendu.setPixelRatio(0.5)")
    pg.evaluate("window.__k0 = new Set(__essai.rendu.info.programs.map(p=>p.cacheKey))")
    pg.evaluate("__pt.scene([17,12.5,0], [{t:'dalle',x:13,y:12.8,fa:0},{t:'javelot',x:10,y:11,fa:0},{t:'chien',x:21,y:14,fa:3.1},{t:'mortier',x:11,y:6,fa:0},{t:'faucheur',x:22,y:11,fa:3.1},{t:'belier',x:9,y:14,fa:0},{t:'repare',x:23,y:9,fa:3},{t:'cuirasse',x:24,y:13,fa:3},{t:'colosse',x:14,y:5,fa:1.5}])")
    pg.evaluate("__pt.ev('for(const g of G){g.mode=\"chasse\";g.voit=true;g.rem=1;g.su={x:P.x,y:P.y};g.suT=tReel;g.reagit=0;g.jamaisVu=true;}')")
    time.sleep(30)
    r = pg.evaluate("""()=>{const P=__essai.rendu.info.programs, vieux=P.filter(p=>window.__k0.has(p.cacheKey)), out=[];
      for(const p of P){ if(window.__k0.has(p.cacheKey)) continue; const a=p.cacheKey.split(',');
        let best=null,bd=1e9; for(const q of vieux){ if(q.name!==p.name) continue; const c=q.cacheKey.split(','); let d=0; const n=Math.max(a.length,c.length); for(let i=0;i<n;i++) if(a[i]!==c[i]) d++; if(d<bd){bd=d;best=c;} }
        const diff=[]; if(best){ const n=Math.max(a.length,best.length); for(let i=0;i<n;i++) if(a[i]!==best[i]) diff.push(i+': '+String(best[i]).slice(0,60)+' → '+String(a[i]).slice(0,60)); }
        out.push({nom:p.name, type:p.type, n:a.length, diff:diff.slice(0,12)}); }
      return out;}""")
    for x in r: print(json.dumps(x, ensure_ascii=False)[:1500]); print('--')
    b.close()
