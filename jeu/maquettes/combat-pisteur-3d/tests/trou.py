import time, sys, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); pg.goto('http://localhost:8770/index.html')
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !!window.SOL3 && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5)
    r = pg.evaluate("""()=>{ const out={};
      const libre=(x,y,m)=>__pt.ev('!horsSalle('+x+','+y+','+m+')&&!obsEn('+x+','+y+','+m+',false)');
      const boites=[[10.5,12.3,17.7,19.5,[10.8,18.1],[12.1,19.1],'caisse de gauche, coin bas-gauche']];
      for(const [x0,x1,y0,y1,A,B,nom] of boites){ const s=0.04,W=Math.round((x1-x0)/s),H=Math.round((y1-y0)/s); let res=[];
        for(const m of [0.20,0.25,0.30,0.33,0.35,0.38,0.40,0.42]){ const L=new Uint8Array(W*H); for(let j=0;j<H;j++)for(let i=0;i<W;i++)L[j*W+i]=libre(x0+(i+0.5)*s,y0+(j+0.5)*s,m)?1:0;
          const ia=Math.floor((A[0]-x0)/s)+Math.floor((A[1]-y0)/s)*W, ib=Math.floor((B[0]-x0)/s)+Math.floor((B[1]-y0)/s)*W; const vu=new Uint8Array(W*H), q=[ia]; vu[ia]=1; let ok=false;
          while(q.length){const c=q.pop(); if(c===ib){ok=true;break;} const i=c%W,j=(c/W)|0; for(const [di,dj] of [[1,0],[-1,0],[0,1],[0,-1]]){const a=i+di,b2=j+dj; if(a<0||b2<0||a>=W||b2>=H)continue; const n=b2*W+a; if(!vu[n]&&L[n]){vu[n]=1;q.push(n);}}}
          res.push(m+':'+(L[ia]&&L[ib]?(ok?'passe':'NE PASSE PAS'):'départ ou arrivée pris')); }
        out[nom]=res; }
      out.heros=[[11.25,18.55],[11.35,18.6],[11.45,18.65],[11.2,18.5],[11.55,18.7]].map(([x,y])=>[x,y,SOL3.marche(x-JEU.DX,y)]);
      return out; }""")
    print(json.dumps(r, ensure_ascii=False)); b.close()
