# Sort les données du plan (../plan/plan.html) vers plan.json : relief, maisons, arbres, arrêts, chemins, canal, ruisseaux.
# 1) fabrique export.html = le plan + de quoi noter chaque maison et chaque arbre ; 2) l'ouvre dans Chromium (Playwright) et écrit plan.json.
import os, json
from collections import Counter
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))

s = open(HERE + '/../plan/plan.html').read()
def rep(a, b):
    global s
    assert a in s, 'le plan a changé, morceau introuvable : ' + a[:70]
    s = s.replace(a, b, 1)
rep("function tree(x,y,s,t){", "const TREES=[],LOT=[];function tree(x,y,s,t){TREES.push([x,y,s,t]);")
rep(" if(p<.04){ctx.restore();rubble(x,y,14);continue}", " if(p<.04){LOT.push([x,y,a,'rubble',t,v]);ctx.restore();rubble(x,y,14);continue}")
rep("  if(r()<.5){for(let i=0;i<3;i++)", "  if(r()<.5){LOT.push([x,y,a,'potager',t,v]);for(let i=0;i<3;i++)")
rep("  else{const c=Math.cos(a),s2=Math.sin(a);ctx.restore();", "  else{LOT.push([x,y,a,'verger',t,v]);const c=Math.cos(a),s2=Math.sin(a);ctx.restore();")
rep(" if(p<.04+.24+.3*v){", " if(p<.04+.24+.3*v){LOT.push([x,y,a,'jardin',t,v]);")
rep("ctx.save();ctx.translate(x,y);ctx.rotate(a);ctx.fillStyle=mix('#504a3f','#c2ad84',t);", "LOT.push([x,y,a,'maison',t,v]);ctx.save();ctx.translate(x,y);ctx.rotate(a);ctx.fillStyle=mix('#504a3f','#c2ad84',t);")
open(HERE + '/export.html', 'w').write(s)

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 760, 'height': 900})
    pg.goto('file://' + HERE + '/export.html'); pg.wait_for_timeout(3000)
    d = pg.evaluate('''()=>{const X0=-240,Y0=-240,S=2,NX=581,NY=591,G=new Array(NX*NY);
      for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){const x=X0+i*S,y=Y0+j*S;G[j*NX+i]=Math.round(terr(H(x,y),x,y)*100)/100}
      return {grid:{x0:X0,y0:Y0,step:S,nx:NX,ny:NY,h:G},lots:LOT,trees:TREES,stops:SP,edges:ED,canal:C,streams:STR,voie:VS,park:PK,pillars:PIL}}''')
    json.dump(d, open(HERE + '/plan.json', 'w'))
    print(len(d['lots']), 'terrains,', len(d['trees']), 'arbres,', len(d['stops']), 'arrets,', len(d['edges']), 'chemins')
    print(Counter(l[3] for l in d['lots']))
    b.close()
