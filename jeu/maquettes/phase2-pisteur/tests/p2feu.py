# La vague de lave et les abris (Romain, 8 décembre, 12 h 57), dans la vraie page, image par image :
#  - les dégâts de ceux de devant : le front de la lave, 30 d'un coup ; derrière, des tics de 10 toutes les 0,3 s ; 120 en tout si l'on reste ;
#    30 si l'on se cache aussitôt, 40 ou 50 un peu après ; ressorti trop tôt : que des tics de 10 ; la même chose pour un garde ;
#  - les abris : de petites gouttes en pointe derrière les objets hauts ;
#  - les gardes : ils courent d'abord à un abri ; le Pisteur dans le même abri : ils se battent sans en sortir ; ailleurs, le corps à corps
#    attend la fin du feu, le javelot qui le voit tire.
# python3 tests/p2feu.py [port]
import time, sys, json
from playwright.sync_api import sync_playwright
port = sys.argv[1] if len(sys.argv) > 1 else '8780'
ok = []; ko = []
def verif(nom, cond, info=''):
    (ok if cond else ko).append(nom); print(('OK  ' if cond else 'RATÉ') + ' ' + nom + (' — ' + str(info) if info != '' else ''), flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 640, 'height': 296}); err = []
    pg.on('pageerror', lambda e: err.append('ERR ' + str(e)))
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(400):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.3)
    pg.evaluate('__pt.figer(true); __pt.invincible(false)')
    E = lambda s: pg.evaluate('__pt.ev(%s)' % json.dumps(s))
    J = lambda s: json.loads(E('JSON.stringify(' + s + ')'))
    E("PH2.aQuatre=false;PH2.escT=9999;")
    # les abris
    A = J("__p2.ABRIS||(__p2.abriDe(0,0),__p2.ABRIS)")
    col = [a for a in A if a['nom'].startswith('colonne')]
    verif('un abri derrière chaque objet haut (%d)' % len(A), len(A) >= 15 and len(col) == 6, [a['nom'] for a in A])
    surf = E("(()=>{const A=__p2.ABRIS.find(a=>a.nom==='colonne_4');let n=0;for(let x=A.x-4;x<A.x+4;x+=0.05)for(let y=A.y-4;y<A.y+4;y+=0.05)if(__p2.abriDe(x,y)===A.id&&!obsEn(x,y,0.02,false))n++;return n*0.0025;})()")
    verif('derrière une colonne : un petit abri (moins de 2 pas carrés où se tenir)', 0.6 < surf < 2.0, round(surf, 2))
    pointe = E("(()=>{const A=__p2.ABRIS.find(a=>a.nom==='colonne_4');const L=A.off+A.Lt*0.8,p=(k)=>__p2.abriDe(A.x+A.ux*L-A.uy*k,A.y+A.uy*L+A.ux*k)===A.id;return [p(0),p(0.35)];})()")
    verif('en pointe : étroit au bout (dedans au milieu, dehors à 0,35 pas de côté)', pointe == [True, False], pointe)

    def vague(apres=-0.05):
        E("for(const g of G){g.etat='mort';g.t=9;}G=[];PH2.vg=null;PH2.avert=0;PH2.hor=PH2.part.vagues[PH2.iv].feu+(%f);P.hp=1000;P.etat='libre';P.ombre=false;" % apres)
    # (les boucles image par image tournent dans la page : une seule demande par essai)
    E("""window.__suivre=function(pos,sec,cache,apres){const coups=[];let hp=P.hp,t30=null;
      for(let k=0;k<sec*60;k++){
        if(cache&&t30!=null){if(PH2.hor-t30>=apres){P.x=cache[0];P.y=cache[1];}}else{P.x=pos[0];P.y=pos[1];}
        __pt.pas(1,1/60);const h2=P.hp;
        if(h2<hp){coups.push([PH2.vg?+PH2.vg.t.toFixed(3):-1,hp-h2]);if(t30==null&&hp-h2>=30)t30=PH2.hor;}
        hp=h2;if(!PH2.vg&&k>30)break;}
      return coups;}""")
    def suivre(pos, sec, cache=None, apres_front=None):
        return J("__suivre(%s,%f,%s,%f)" % (json.dumps(pos), sec, json.dumps(cache), apres_front or 0))
    # un endroit à découvert, sur le chemin de la lave, et la place derrière la colonne d'à côté
    ouvert = J("(()=>{const A=__p2.ABRIS.find(a=>a.nom==='colonne_4');return [A.x-A.uy*1.6,A.y+A.ux*1.6];})()")
    abri = J("(()=>{const A=__p2.ABRIS.find(a=>a.nom==='colonne_4'),L=A.off+0.9;return [A.x+A.ux*L,A.y+A.uy*L];})()")
    verif('la place de l\'essai est à découvert, la cachette dans l\'abri', E("__p2.abriDe(%f,%f)" % tuple(ouvert)) == -1 and E("__p2.abriDe(%f,%f)>=0" % tuple(abri)), [ouvert, abri])
    # 1. il reste dans la lave : 30, puis des tics de 10 toutes les 0,3 s ; 120 en tout
    vague(); c = suivre(ouvert, 7.2)
    print('   coups :', c)
    verif('le front : 30 d\'un coup, au moment où la lave arrive', len(c) > 0 and c[0][1] == 30, c[:1])
    tics = c[1:]
    verif('derrière : des tics de 10', len(tics) > 0 and all(d == 10 for _, d in tics), [d for _, d in tics])
    ec = [round(tics[i + 1][0] - tics[i][0], 2) for i in range(len(tics) - 1)]
    verif('toutes les 0,3 s', len(ec) > 0 and all(abs(e - 0.3) < 0.04 for e in ec) and len(tics) > 0 and abs(tics[0][0] - c[0][0] - 0.3) < 0.04, ec)
    verif('120 en tout s\'il ne se cache pas', sum(d for _, d in c) == 120, sum(d for _, d in c))
    # 2. il se prend le front et file aussitôt dans l'abri : 30 ; un peu plus tard : 40, 50
    for apres, att in [(0.1, 30), (0.4, 40), (0.7, 50)]:
        vague(); c = suivre(ouvert, 7.2, cache=abri, apres_front=apres)
        verif('le front, puis à l\'abri %.1f s après : %d' % (apres, att), sum(d for _, d in c) == att, c)
    # 3. à l'abri pendant que le front passe, ressorti trop tôt : que des tics de 10
    vague(); arr = E("(()=>{const F=MO.feu,x=%f,y=%f,i=Math.floor((x-DX-F.x0)/F.pas),j=Math.floor((y-F.y0)/F.pas);return F.arr[j*F.nx+i];})()" % tuple(ouvert))
    coups = J("""(()=>{const c=[];let hp=P.hp;for(let k=0;k<7.2*60;k++){const w=PH2.vg?PH2.vg.t:-1,q=w<%f+0.6?%s:%s;P.x=q[0];P.y=q[1];__pt.pas(1,1/60);if(P.hp<hp)c.push(hp-P.hp);hp=P.hp;if(!PH2.vg&&k>30)break;}return c;})()""" % (arr, json.dumps(abri), json.dumps(ouvert)))
    verif('ressorti trop tôt : que des tics de 10 (pas de front)', len(coups) > 0 and all(d == 10 for d in coups), coups)
    # 4. sans abri, il meurt (100 points de vie)
    vague(); E("P.hp=100;"); suivre(ouvert, 4)
    verif('sans abri, la vague le tue', E("P.hp") <= 0 or E("P.etat") in ('mort', 'aterre'), J("[P.hp,P.etat]"))
    E("P.hp=1000;P.etat='libre';try{etatJeu='jeu';defaiteDans=0;}catch(e){}")
    # 5. un garde assommé à découvert : les mêmes dégâts
    vague(); E("(()=>{const g=nouveauGolem('faucheur',%f,%f,%f,%f,{grp:90});g.etat='normal';g.hp=g.max=1000;g.sonne=99;G.push(g);})()" % tuple(ouvert + ouvert))
    E("P.x=TP.ax;P.y=21;"); pg.evaluate('__pt.pas(432, 1/60)')
    gp = E("(()=>{const g=G.find(o=>o.grp===90);return g?1000-g.hp:-1})()")
    verif('un garde pris dans la lave : 120 aussi', gp == 120, gp)
    # 6. les gardes courent à un abri dès le préavis
    E("for(const g of G){g.etat='mort';g.t=9;}G=[];PH2.vg=null;PH2.avert=0;PH2.hor=PH2.part.vagues[PH2.iv].feu-2.7;P.x=TP.ax;P.y=21;P.ombre=true;")
    E("for(let k=0;k<4;k++){const g=nouveauGolem(['faucheur','chien','javelot','belier'][k],TP.ax-6+k*4,8+(k%2)*2,TP.ax-6+k*4,8+(k%2)*2,{grp:80+k});g.etat='normal';G.push(g);}")
    pg.evaluate('__pt.pas(168, 1/60)')
    dedans = J("G.filter(g=>vivant(g)).map(g=>[g.type,__p2.abriG(g)])")
    verif('au début du feu, les gardes sont dans un abri', all(a >= 0 for _, a in dedans), dedans)
    pg.evaluate('__pt.pas(390, 1/60)')
    vie = J("G.filter(g=>g.grp>=80&&g.grp<84).map(g=>[g.type,g.hp,g.max])")
    verif('ils ne brûlent pas', all(h == m for _, h, m in vie), vie)
    # 7. le Pisteur dans le même abri qu'un garde de corps à corps : il se bat, sans sortir de l'abri
    pts = J("__p2.ABRIP.filter(q=>__p2.ABRIS[q.id].nom==='colonne_4').map(q=>[q.x,q.y])")
    verif('des places dans l\'abri de la colonne (%d)' % len(pts), len(pts) >= 2, pts)
    print('   places en tout :', E("__p2.ABRIP.length"), J("(()=>{const n={};for(const q of __p2.ABRIP){const k=__p2.ABRIS[q.id].nom;n[k]=(n[k]||0)+1;}return n;})()"))
    a, bq = pts[0], max(pts, key=lambda q: (q[0] - pts[0][0]) ** 2 + (q[1] - pts[0][1]) ** 2)
    E("for(const g of G){g.etat='mort';g.t=9;}G=[];for(const q of __p2.ABRIP)q.n=0;PH2.vg=null;PH2.avert=0;PH2.hor=PH2.part.vagues[PH2.iv].feu+0.5;P.hp=1000;P.ombre=false;P.etat='libre';"); pg.evaluate('__pt.pas(1, 1/60)')
    E("(()=>{const g=nouveauGolem('faucheur',%f,%f,%f,%f,{grp:70});g.etat='normal';g.hp=g.max=1000;G.push(g);})()" % (a[0], a[1], a[0], a[1]))
    sorti, frappe = J("""(()=>{let s=0,f=0,hp=P.hp;for(let k=0;k<240;k++){P.x=%f;P.y=%f;__pt.pas(1,1/60);const g=G.find(o=>o.grp===70);if(__p2.abriG(g)<0)s++;if(P.hp<hp)f++;hp=P.hp;}return [s,f];})()""" % tuple(bq))
    verif('même abri : le garde frappe le Pisteur', frappe > 0, frappe)
    verif('même abri : le garde ne sort pas de l\'abri', sorti == 0, sorti)
    # 8. le Pisteur ailleurs, à découvert, tout près : le corps à corps attend dans son abri
    E("for(const g of G){g.etat='mort';g.t=9;}G=[];for(const q of __p2.ABRIP)q.n=0;PH2.vg=null;PH2.avert=0;PH2.hor=PH2.part.vagues[PH2.iv].feu+0.5;P.hp=1000;P.ombre=false;"); pg.evaluate('__pt.pas(1, 1/60)')
    E("(()=>{const g=nouveauGolem('faucheur',%f,%f,%f,%f,{grp:71});g.etat='normal';g.hp=g.max=1000;G.push(g);})()" % (a[0], a[1], a[0], a[1]))
    pres = J("(()=>{const A=__p2.ABRIS.find(a=>a.nom==='colonne_4');for(let r=1.6;r<5;r+=0.2)for(let k=0;k<24;k++){const x=%f+Math.cos(k/24*6.283)*r,y=%f+Math.sin(k/24*6.283)*r;if(__p2.abriDe(x,y)<0&&!obsEn(x,y,0.4,false)&&!horsSalle(x,y,0.5)&&vue(%f,%f,x,y,true))return [x,y];}return null;})()" % (a[0], a[1], a[0], a[1]))
    sorti = E("""(()=>{let s=0;for(let k=0;k<180;k++){P.x=%f;P.y=%f;P.hp=1000;__pt.pas(1,1/60);const g=G.find(o=>o.grp===71);if(__p2.abriG(g)<0)s++;}return s;})()""" % tuple(pres))
    verif('pas le même abri : le corps à corps reste dans le sien', sorti == 0, [sorti, pres])
    # 9. le javelot, dans son abri, qui voit le Pisteur : il tire
    E("for(const g of G){g.etat='mort';g.t=9;}G=[];for(const q of __p2.ABRIP)q.n=0;javs.length=0;PH2.vg=null;PH2.avert=0;PH2.hor=PH2.part.vagues[PH2.iv].feu+0.3;P.hp=1000;P.ombre=false;"); pg.evaluate('__pt.pas(1, 1/60)')
    loin = J("(()=>{for(let r=5;r<9;r+=0.3)for(let k=0;k<36;k++){const x=%f+Math.cos(k/36*6.283)*r,y=%f+Math.sin(k/36*6.283)*r;if(__p2.abriDe(x,y)<0&&!obsEn(x,y,0.4,false)&&!horsSalle(x,y,0.5)&&vue(%f,%f,x,y,false))return [x,y];}return null;})()" % (a[0], a[1], a[0], a[1]))
    E("(()=>{const g=nouveauGolem('javelot',%f,%f,%f,%f,{grp:72});g.etat='normal';g.hp=g.max=1000;g.cdS=0;g.fa=g.reg=g.regC=Math.atan2(%f-g.y,%f-g.x);G.push(g);})()" % (a[0], a[1], a[0], a[1], loin[1], loin[0]))
    tire, sorti = J("""(()=>{let s=0,n=0;for(let k=0;k<240;k++){P.x=%f;P.y=%f;P.hp=1000;__pt.pas(1,1/60);const g=G.find(o=>o.grp===72);if(__p2.abriG(g)<0)s++;n=Math.max(n,javs.length);}return [n,s];})()""" % tuple(loin))
    verif('le javelot, de son abri, tire sur le Pisteur qu\'il voit', tire > 0, [tire, loin])
    verif('le javelot ne sort pas de son abri', sorti == 0, sorti)
    print('pages :', err[:4])
    print('%d / %d' % (len(ok), len(ok) + len(ko))); b.close()
