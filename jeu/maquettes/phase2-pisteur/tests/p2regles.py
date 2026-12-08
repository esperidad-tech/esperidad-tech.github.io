# Les règles de la phase 2 du Pisteur, à pas fixes, dans la vraie page (sans écran) : chaque étape, vérifiée
import time, sys, json
from playwright.sync_api import sync_playwright
port = sys.argv[1] if len(sys.argv) > 1 else '8780'
ok = []; ko = []
def verif(nom, cond, info=''):
    (ok if cond else ko).append(nom); print(('OK  ' if cond else 'RATÉ') + ' ' + nom + (' — ' + str(info) if info != '' else ''))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}); err = []
    pg.on('pageerror', lambda e: err.append('ERR ' + str(e)))
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(400):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.3)
    pg.evaluate('__pt.figer(true); __pt.invincible(true)')
    E = lambda s: pg.evaluate('__pt.ev(%s)' % json.dumps(s))
    J = lambda s: json.loads(E('JSON.stringify(' + s + ')'))
    def jouer(sec, garder=None):
        n = int(sec * 6)
        for k in range(n):
            pg.evaluate('__pt.pas(10)')
            if garder: E(garder)
    E("PH2.aQuatre=false;")   # (essai tout seul : le faux devant crie ; à quatre, plus bas)
    # (8 déc.) la partition commune : la première nappe de feu tombe à l'heure de la première vague de ceux de devant
    W0 = J('PH2.part.vagues[0]'); vu = {}
    for k in range(int((W0['feu'] + 1) * 6)):
        pg.evaluate('__pt.pas(10)')
        if 'avert' not in vu and E('PH2.avert'): vu['avert'] = E('PH2.hor')
        if 'vg' not in vu and J('PH2.vg') is not None: vu['vg'] = E('PH2.hor') - E('PH2.vg.t')
    verif('la nappe de feu part à l\'heure de la partition (à 0,2 s près)', 'vg' in vu and abs(vu['vg'] - W0['feu']) < 0.2, [W0, vu])
    verif('« Cache-toi ! » 2,6 s avant', 'avert' in vu and abs(vu['avert'] - (W0['feu'] - 2.6)) < 0.25, vu.get('avert'))
    verif('les symboles de la console = ceux de devant (partition)', J('p2Attendu()') == J("(()=>{const S=PARTITION.partition(1).symboles;return[S.barde,S.sage,S.alchimiste];})()"), J('p2Attendu()'))
    st = J('{etat:PH2.etat,tiers:PH2.tiers,P:[P.x,P.y,P.ombre]}')
    verif('tiers 1, chasse', st['etat'] == 'chasse' and st['tiers'] == 1, st)
    n1 = E("G.length+file.length"); verif("une escouade est entrée tout de suite", n1 >= 2, n1)
    E("P.x=15.9+DX;P.y=21.3;")
    jouer(17.5); verif('une deuxième escouade au bout de 30 s', E('renforts.length') == 2, E('renforts.length'))
    jouer(31 * 2.2)
    verif('quatre escouades au plus', E('escVivantes()') <= 4, [E('escVivantes()'), E('renforts.length')])
    verif('le faux devant a crié ses symboles (90 s)', J('PH2.sym') is not None, J('PH2.sym'))
    # l'aura : il s'approche de Grosbec, il prend des coups
    pg.evaluate('__pt.invincible(false)'); E("P.hp=100;P.x=TP.gx;P.y=2.0;P.ombre=false;")
    jouer(1.2, "P.x=TP.gx;P.y=2.0;")
    hp = E('P.hp'); verif('l\'aura de feu brûle (20 par seconde)', hp <= 84, hp)
    pg.evaluate('__pt.invincible(true)'); E("P.hp=100;")
    # la console
    E("P.x=TP.cx;P.y=TP.cy;"); jouer(0.3, "P.x=TP.cx;P.y=TP.cy;")
    verif('la console s\'ouvre quand il s\'y tient', E('PH2.ouvert') and pg.evaluate("document.getElementById('p2console').classList.contains('on')"))
    avant = E('renforts.length'); faux = E("(()=>{const s=PH2.sym;return SYMS.find(x=>x!==s[0]);})()")
    for s in [faux, faux, faux]: E("p2Taper(%s)" % json.dumps(s))
    verif('une erreur : une escouade de plus, tout de suite', E('renforts.length') == avant + 1 and E('PH2.stats.erreurs') == 1, [avant, E('renforts.length')])
    for i in range(3): E("p2Taper(PH2.sym[%d])" % i)
    verif('le bon code : l\'aura tombe, Grosbec est étourdi', E('PH2.etat') == 'frappe', E('PH2.etat'))
    n_av = E('renforts.length'); jouer(35, "P.x=TP.cx;P.y=TP.cy;")
    verif('après le code : plus aucune escouade nouvelle', E('renforts.length') == n_av, [n_av, E('renforts.length')])
    verif('l\'aura est éteinte', E('PH2.auraK') < 0.05, E('PH2.auraK'))
    # le dos de l'armure : la dague
    for g in range(0): pass
    E("for(const g of G){g.etat='mort';g.t=9;}G=[];")
    E("P.x=ARMD.x;P.y=ARMD.y+ARMD.r+0.9;P.fa=-Math.PI/2;P.ombre=false;")
    coups = 0
    for k in range(80):
        if E("PH2.etat") != 'frappe': break
        E("P.x=ARMD.x;P.y=ARMD.y+ARMD.r+0.9;P.fa=-Math.PI/2;__pt.appui(1)"); jouer(0.35); coups += 1
    verif('200 points à la dague : tout s\'arrête, son code apparaît', E('PH2.etat') == 'amis' and J('PH2.code') is not None, [coups, E('ARMD.hp'), J('PH2.code')])
    verif('son code = celui qu\'attendent ceux de devant (partition)', J('PH2.code') == J('PARTITION.partition(1).pisteur'), J('PH2.code'))
    verif('son code et le bouton GO sont montrés', pg.evaluate("document.getElementById('p2code').classList.contains('on')&&!!document.getElementById('p2go')"))
    E("(()=>{const g=nouveauGolem('chien',P.x+3,P.y,P.x+3,P.y,{grp:97});g.etat='normal';G.push(g);})()"); g0 = J("(()=>{const g=G.find(o=>o.grp===97);return[g.x,g.y]})()")
    jouer(7.5); verif('tout reste figé jusqu\'au GO (le garde ne bouge pas)', E('PH2.etat') == 'amis' and J("(()=>{const g=G.find(o=>o.grp===97);return[g.x,g.y]})()") == g0, E('PH2.etat'))
    E("for(const g of G){g.etat='mort';g.t=9;}G=[];")
    pg.evaluate("document.getElementById('p2go').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}))")
    verif('GO : Grosbec se relève, l\'heure du tiers repart', E('PH2.etat') == 'transfo' and E('PH2.hor') < 0.1, [E('PH2.etat'), E('PH2.hor')])
    jouer(2.5); verif('tiers 2 (2,2 s après le GO)', E('PH2.tiers') == 2 and E('PH2.etat') == 'chasse', [E('PH2.tiers'), E('PH2.etat')])
    # les orbes
    E("P.x=15.9+DX;P.y=21.3;"); jouer(13)
    o = J('PH2.orbe'); verif('une orbe tombe devant Grosbec', o is not None, o)
    if o:
        E("P.x=PH2.orbe.x;P.y=PH2.orbe.y;"); jouer(0.3, "P.x=PH2.orbe.x;P.y=PH2.orbe.y;")
        verif('il la ramasse', E('PH2.orbe&&PH2.orbe.porte'))
        E("const L=PH2.orbe.coul==='or'?TP.lo:TP.lr;P.x=L[0]+1.0;P.y=L[1];"); jouer(0.2)
        verif('la bonne lanterne : sa dague ×2 pendant 20 s', E('PH2.bonusT') > 18 and not E('!!PH2.orbe'), E('PH2.bonusT'))
        dg = E("(()=>{const g=nouveauGolem('chien',P.x+1,P.y,P.x+1,P.y,{grp:99});g.etat='normal';G.push(g);const h0=g.hp;blesserG(g,10,'dague');return h0-g.hp;})()")
        verif('la dague fait deux fois plus', dg == 20, dg)
    jouer(14)
    o = J('PH2.orbe'); 
    if o:
        hp0 = E('P.hp'); E("P.x=PH2.orbe.x;P.y=PH2.orbe.y;"); jouer(0.3, "P.x=PH2.orbe.x;P.y=PH2.orbe.y;")
        pg.evaluate('__pt.invincible(false)'); E("P.hp=100;")
        E("const L=PH2.orbe.coul==='or'?TP.lr:TP.lo;P.x=L[0]+1.0;P.y=L[1];"); jouer(0.2)
        verif('la mauvaise lanterne : elle explose (20)', E('P.hp') == 80, E('P.hp'))
        pg.evaluate('__pt.invincible(true)')
    # la vague de flammes (tiers 2 aussi)
    pg.evaluate('__pt.invincible(false)')
    E("for(const g of G){g.etat='mort';g.t=9;}G=[];PH2.vg=null;PH2.hor=PH2.part.vagues[PH2.iv].feu-0.05;P.hp=100;P.x=TP.ax+5;P.y=9;P.ombre=false;")
    jouer(4, "P.x=TP.ax+5;P.y=9;")
    hp = E('P.hp'); verif('la vague de flammes à découvert : elle tue (30 puis des tics de 10, 120 en tout)', hp <= 0 or E("P.etat") == 'aterre', [hp, E("P.etat")])
    jouer(10.5)   # (8 déc., 12 h 57 : la vague tue ; il revient au bout de 10 s)
    # derrière une colonne
    col = J("OBS.find(o=>o.k==='pilier'&&o.y>9&&o.y<12&&o.x>TP.ax)")
    jouer(4); E("PH2.vg=null;PH2.hor=PH2.part.vagues[PH2.iv].feu-0.05;P.hp=100;")
    pos = E("(()=>{const o=OBS.find(o=>o.k==='pilier'&&o.y>9&&o.y<12&&o.x>TP.ax),a=Math.atan2(o.y-TP.ay,o.x-TP.ax),d=Math.hypot(o.x-TP.ax,o.y-TP.ay)+o.r+0.55;return [TP.ax+Math.cos(a)*d,TP.ay+Math.sin(a)*d];})()")
    E("P.x=%f;P.y=%f;" % tuple(pos)); verif('derrière la colonne : à l\'abri (calcul)', E("abrite(P.x,P.y)"), pos)
    jouer(4, "P.x=%f;P.y=%f;" % tuple(pos))
    verif('derrière la colonne : pas brûlé', E('P.hp') == 100, E('P.hp'))
    # la mort : 10 s, il revient dans l'ombre, dans son abri ; pas d'escouade pendant ce temps
    E("PH2.escT=0.5;P.hp=5;"); E("blesserP(30,{nom:'test'})")
    verif('à terre', E("P.etat") == 'aterre' and E('PH2.mortT') > 9, [E('P.etat'), E('PH2.mortT')])
    n0 = E('renforts.length'); jouer(5); verif('pas de nouvelle escouade pendant qu\'il est à terre', E('renforts.length') == n0)
    jouer(5.3); verif('il revient au bout de 10 s, dans l\'ombre, dans son abri', E("P.etat") == 'libre' and E('P.ombre') and abs(E('P.y') - 21.3) < 0.01 and E('P.hp') == 100, J('[P.etat,P.ombre,P.x,P.y,P.hp]'))
    verif('il a gardé ce qu\'il a fait (tiers 2)', E('PH2.tiers') == 2)
    # le tiers 3 : la danse des anneaux, le colosse
    pg.evaluate('__pt.invincible(true)')
    E("__pt.suivant()"); verif('essai : tiers 3', E('PH2.tiers') == 3)
    E("PH2.hor=PH2.part.danses[0]-0.01;P.x=15.9+DX;P.y=21.3;"); jouer(0.2)
    verif('la danse des anneaux commence', J('PH2.danse') is not None)
    E("(()=>{const g=nouveauGolem('dalle',TP.ax+3,TP.ay+6,TP.ax+3,TP.ay+6,{grp:98});g.etat='normal';G.push(g);})()")
    r0 = E("anneauDe(G[G.length-1].x,G[G.length-1].y)")
    jouer(8)
    verif('le garde danse (il change d\'anneau)', E("(()=>{const g=G.find(o=>o.grp===98);return g?anneauDe(g.x,g.y):-1;})()") != r0 or E("!G.some(o=>o.grp===98)"), [r0, E("(()=>{const g=G.find(o=>o.grp===98);return g?anneauDe(g.x,g.y)+' '+g.hp:-1;})()")])
    jouer(14); verif('la danse finit', J('PH2.danse') is None)
    E("PH2.tT=Math.max(PH2.tT,P2P.devant*P2P.colosse+1);"); jouer(1)
    verif('un colosse arrive au milieu du tiers 3', E("PH2.colosse") and E("G.some(g=>g.type==='colosse')||file.some(s=>s.type==='colosse')"))
    # la fin
    E("p2Crier();for(let i=0;i<3;i++)p2Taper(PH2.sym[i]);"); E("PH2.ouvert=true;for(let i=0;i<3;i++)p2Taper(PH2.sym[i]);")
    if E('PH2.etat') == 'frappe':
        E("ARMD.hp=10;"); E("blesserArmure(20,'dague')")
    jouer(1); E("p2Go()"); jouer(14)
    verif('tiers 3 fini : Grosbec tombe, la victoire', E('PH2.fini') and E('etatJeu') in ('gagne', 'fin'), [E('PH2.etat'), E('etatJeu')])
    print('erreurs de la page :', err[:6])
    # à quatre : personne ne crie ; la console attend quand même, et prend les symboles de la partition
    E("demarrer(0,false);"); pg.evaluate('__pt.figer(true)'); E("PH2.aQuatre=true;P.x=TP.cx;P.y=TP.cy;"); jouer(0.4, "P.x=TP.cx;P.y=TP.cy;")
    verif('à quatre : la console attend sans cri', E('PH2.ouvert') and J('PH2.sym') is None and not pg.evaluate("document.getElementById('p2console').classList.contains('attend')"))
    E("for(const s of p2Attendu())p2Taper(s);"); verif('à quatre : les symboles de ceux de devant ouvrent le dos de Grosbec', E('PH2.etat') == 'frappe', E('PH2.etat'))
    verif('à quatre : le faux devant ne crie jamais', not pg.evaluate("document.getElementById('p2devant').classList.contains('on')"))
    print('\n%d bons, %d ratés' % (len(ok), len(ko)), ko)
    b.close()
