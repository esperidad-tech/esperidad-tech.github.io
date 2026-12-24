"""La réserve de bois, en lisière. De loin, on dirait des rondins bien empilés. De près, il y a des portes, des fenêtres, des échelles et des cheminées : les écureuils y ont bâti leur ville.
C'est Fagotin, le charbonnier, tout noir et tout timide, qui leur fabrique leurs meubles la nuit. Il croit que personne ne le sait."""
from vie import *
import interieurs as N
from salle_scierie import grume
from salle_grange import citrouille
RF, VF, JF, BF, CF = '#b8453a', '#5f8a5a', '#e3b04a', '#4f7f9f', '#f1e6cf'
def ecureuil(I, k=1.0, c='#b5622f'):
    s = k; I.boule((0, 0, .07*s), (.035*s, .045*s, .06*s), TI, 2, ton=nu(I, c)); I.boule((0, -.03*s, .065*s), (.024*s, .025*s, .045*s), TI, 2, ton=C[CF]); I.boule((0, -.025*s, .145*s), (.03*s, .034*s, .029*s), TI, 2, ton=nu(I, c)); I.boule((0, -.056*s, .138*s), .008*s, EM, 1, ton=C['noir']); [I.boule((q*.02*s, -.048*s, .153*s), .006*s, EM, 1, ton=C['noir']) or I.tube([(q*.017*s, -.012*s, .168*s), (q*.022*s, -.01*s, .2*s)], [.009*s, .002*s], TI, nu(I, c), 6) or I.boule((q*.025*s, -.03*s, .012*s), (.013*s, .024*s, .011*s), TI, 1, ton=nu(I, c)) or I.tube([(q*.028*s, -.02*s, .1*s), (q*.02*s, -.055*s, .09*s)], .008*s, TI, nu(I, c), 6) for q in (-1, 1)]; I.boule((0, -.062*s, .092*s), (.013*s, .013*s, .016*s), B, 1, ton=nu(I, 'chene')); I.tube([(0, .035*s, .03*s), (0, .08*s, .06*s), (0, .085*s, .14*s), (0, .055*s, .19*s), (0, .07*s, .22*s)], [.012*s, .028*s, .036*s, .03*s, .01*s], TI, nu(I, c), 10, 3)
def porte_e(I, k=0, r=.12):
    """une porte ronde d'écureuil : sa poignée, son paillasson, sa lanterne"""
    c = (RF, VF, BF, JF, '#7a5a86')[k % 5]; I.rond((0, .0, 0), (0, -.02, 0), r, r, 22, B, ton=nu(I, c)); I.tube([(math.cos(a)*r, -.014, math.sin(a)*r) for a in [i/24*tau for i in range(24)]], .013, B, nu(I, 'miel'), 7, 0, True); I.boule((r*.55, -.028, 0), .012, ME, 1, ton=C['laiton']); I.rond((0, -.02, r*.35), (0, -.024, r*.35), r*.24, r*.24, 12, 'Lumiere'); I.bloc((0, -.06, -r*.98), (r*1.5, .1, .016), B, .005, ton=nu(I, 'miel')); pose(I, O.lanterne, r*1.25, -.03, r*.6, .075, .022, .015)
def fen_e(I, k=0): I.bloc((0, -.008, 0), (.1, .01, .1), 'Lumiere', .001); [I.bloc(q, s, B, .003, ton=nu(I, (CF, JF)[k % 2])) for q, s in (((0, -.016, .055), (.13, .02, .018)), ((0, -.016, -.055), (.13, .02, .018)), ((.055, -.016, 0), (.018, .02, .13)), ((-.055, -.016, 0), (.018, .02, .13)), ((0, -.018, 0), (.01, .016, .1)))]; I.bloc((0, -.04, -.075), (.12, .05, .035), B, .004, ton=nu(I, RF)); [I.boule((-.04+.02*i, -.045, -.05), .013, EM, 1, ton=nu(I, (RF, JF, CF)[i % 3])) for i in range(5)]
def echelle_e(I, h=.5): [I.tube([(s*.03, -.03, 0), (s*.028, -.015, h)], .006, B, nu(I, 'miel'), 5) for s in (-1, 1)]; [I.tube([(-.03, -.03+.015*i/int(h/.05), .03+.05*i), (.03, -.03+.015*i/int(h/.05), .03+.05*i)], .0045, B, nu(I, 'chene'), 4) for i in range(int(h/.05))]
def pile(I, L=5.6, p=1.25, nz=6, r=.19):
    """une pile de rondins vue en bout, avec la ville des écureuils sur sa façade"""
    pas = r*2.03; nx = int(L/pas); H_ = {}
    for k in range(nz):
        for i in range(nx-(k % 2)):
            x, z = -L/2+pas*(i+.5)+(k % 2)*pas/2, r+k*pas*.875; q = r*I.r.uniform(.9, 1.0); y0 = -p/2+u(I, .05); I.rond((x, y0, z), (x, p/2+u(I, .05), z), q, q, 13, B, ton=nu(I, '#8a6038', .7, 1.02)); I.rond((x, y0-.003, z), (x, y0, z), q*.93, q*.93, 13, B, ton=nu(I, '#d9b07a', .9, 1.05)); [I.tube([(x+math.cos(a)*q*t, y0-.004, z+math.sin(a)*q*t) for a in [j/14*tau for j in range(14)]], .003, B, nu(I, '#a5784a'), 3, 0, True) for t in (.35, .66)]; H_[(i, k)] = (x, y0-.005, z)
    return H_
def ville(I, L=5.6, p=1.25, nz=6, g=0):
    H_ = pile(I, L, p, nz); ks = sorted(H_); I.r.shuffle(ks); n = 0; pris = set()
    for q in ks:
        if n > 25: break
        i, k = q
        if k == 0 and g == 0 and False or any((i+a, k+b_) in pris for a in (-1, 0, 1) for b_ in (-1, 0, 1)): continue
        x, y, z = H_[q]; pris.add(q); (porte_e if n % 2 == 0 else fen_e) and pose(I, porte_e if n % 2 == 0 else fen_e, x, y, z, n//2); n += 1
        if n % 2 and k > 0 and n % 4 == 1: pose(I, echelle_e, x, y-.05, 0, z-.1)
        if n % 5 == 2 and k < nz-1: I.bloc((x, y-.12, z-.17), (.5, .22, .02), B, .005, ton=nu(I, 'miel')); [I.tube([(x+s*.23, y-.21, z-.16), (x+s*.23, y-.21, z-.06)], .006, B, nu(I, RF), 5) for s in (-1, 1)]; I.tube([(x-.23, y-.21, z-.07), (x+.23, y-.21, z-.07)], .005, B, nu(I, RF), 5); pose(I, ecureuil, x+.05, y-.12, z-.16, 1.0)
    zt = .19+(nz-1)*.386*.875+.19
    for i in range(3): x = -L*.33+L*.33*i; I.tour([(.045, 0), (.05, .02), (.04, .16), (.055, .18), (.055, .2)], 10, P, (x, -p*.25, zt-.02), ton=nu(I, 'pierre'))
def passerelle_e(I, a, b): f = lambda t: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t-.16*math.sin(t*math.pi)); [I.bloc(f(t), (.05, .16, .012), B, .003, (0, 0, math.atan2(b[1]-a[1], b[0]-a[0])), ton=nu(I, 'miel')) for t in [i/30 for i in range(31)]]; d = Vector((b[0]-a[0], b[1]-a[1])).normalized(); [I.tube([(f(t)[0]-d.y*s*.08, f(t)[1]+d.x*s*.08, f(t)[2]+.09) for t in [i/12 for i in range(13)]], .004, TI, nu(I, 'lin_'), 4) for s in (-1, 1)]
def meule(I):
    """la meule à charbon : un gros dôme de terre, ses rondins qui dépassent, sa cheminée, ses braises"""
    ray = lambda a, b: 1.62*math.sin((1-a)*math.pi/2)**.8*(1+.05*ns(b*9, a*4))+.16
    I.nappe(lambda a, b: (math.cos(b*tau)*ray(a, b), math.sin(b*tau)*ray(a, b), 1.75*math.sin(a*math.pi/2)), 26, 72, MA, '#54443a' if False else nu(I, '#5a4a3c'))
    for k in range(9):          # des mottes de terre et d'herbe posées comme des tuiles
        a = .02+k*.1; n = max(7, int(tau*ray(a, 0)/.36))
        for i in range(n):
            b = (i+.5*(k % 2)+u(I, .12))/n; q = ray(a, b); t = I.r.random(); I.boule((math.cos(b*tau)*q, math.sin(b*tau)*q, 1.75*math.sin(a*math.pi/2)), (.13+.05*t, .13+.05*t, .1+.03*I.r.random()), MA, 2, .16, ton=nu(I, ('#66543f', '#5f4c3c', '#6d6a45', '#74653f', '#5c5f40')[I.r.randrange(5)]))
            if t > .72: [I.tube([(math.cos(b*tau)*q*1.05+u(I, .06), math.sin(b*tau)*q*1.05+u(I, .06), 1.75*math.sin(a*math.pi/2)+.05), (math.cos(b*tau)*q*1.1+u(I, .09), math.sin(b*tau)*q*1.1+u(I, .09), 1.75*math.sin(a*math.pi/2)+.19)], [.007, .002], FE, nu(I, '#7c8450'), 3) for _ in range(5)]
    [I.tube([(math.cos(a)*1.72, math.sin(a)*1.72, .1), (math.cos(a)*1.5, math.sin(a)*1.5, .5)], .055, B, nu(I, '#7a5a3c'), 7) for a in [i/17*tau for i in range(17)]]; I.tour([(.2, 1.6), (.16, 1.95), (.18, 2.0), (.12, 2.0), (.12, 1.7)], 12, P, ton=nu(I, 'pierre', .6, .8)); I.boule((0, 0, 1.85), .1, 'Lumiere', 1); [I.boule((math.cos(a)*1.68, math.sin(a)*1.68, .06), .03, 'Lumiere', 1) for a in (-1.2, -1.6, -2.0)]
def billot_hache(I): 
    I.tour([(.34, 0), (.32, .1), (.31, .5), (.003, .505)], 18, B, ton=nu(I, '#8a6038')); I.tour([(.3, .5), (.29, .512), (.003, .514)], 18, B, ton=nu(I, '#d9b07a')); I.tube([(.06, 0, .53), (.3, -.1, .85), (.5, -.16, 1.1)], .018, B, nu(I, 'miel'), 7, 2); I.bloc((.02, .02, .56), (.2, .03, .13), ME, .01, (0, .6, -.3), ton=C['#8f989c'])
import objets3 as O3
def maison_ecureuil(I):
    """un bout de tronc creux, un trou, un toit d'écorce : Fagotin en taille un par hiver"""
    I.rond((0, -.02, 0), (0, -.02, .3), .12, .11, 13, B, ton=nu(I, '#6f5238')); I.bloc((0, -.03, .33), (.32, .3, .03), B, .012, (.12, .05, 0), ton=nu(I, '#5d4430')); I.rond((0, -.12, .17), (0, -.142, .17), .045, .045, 14, B, ton=nu(I, '#8f6d49')); I.rond((0, -.14, .17), (0, -.1435, .17), .034, .034, 14, MA, ton=C['#1f1711']); I.rond((0, -.12, .09), (0, -.21, .09), .009, .008, 6, B, ton=nu(I, '#8f6d49'))
def salle(b, I):
    w, d = b['wi'], b['di']; H = 2.6; X, Y = w/2, d/2; M = T((-1.2, 0, 0)); I.T = M.copy(); A = N.Piece(I, 'Reserve de bois', rect(-X, X, -Y, Y), [], 0, H, [], 'bois'); S = Vie(I, b, A); S.noms = ''; r = I.r; A.zones = [rect(-X, X, -.35, .55)]; A.cibles = [(.55, -Y+.6), (-1.8, .1), (1.8, .1)]
    with I.obj('#sol'): I.nappe(lambda a, c: ((a-.5)*(w+.2), (c-.5)*(d+.2), .02+.012*ns(a*9, c*7)), 84, 84, MA, lambda a, c: nu(I, mel('#8f7450', '#7a7a48', .5+.5*ns(a*7, c*6, 5)), .97, 1.03)); I.bloc((0, 0, -.2), (w+.2, d+.2, .4), MA, .001, ton=nu(I, '#7a6448'))
    S.sol(pile, 0, 1.95, 0, 5.7, 1.45, 2.3, 5.5, 1.25, 6, nom='la grande pile de bois'); S.sol(pile, -1.35, -1.85, 180, 2.9, 1.2, 1.6, 2.8, 1.0, 4, nom='la petite pile de bois'); S.sol(billot_hache, 1.75, -1.55, 20, .8, .8, 1.1, nom='billot'); S.sol(etabli_e, 2.05, -2.6, 0, 1.4, .6, .9, nom='etabli de Fagotin') ; [S.sol(O.tas_buches, x, y, a, .9, .45, .5, .8, .42, .36, nom='tas de buches') for x, y, a in ((2.55, -1.15, 90),)]
    with I.obj('nichoirs a ecureuils'): [pose(I, maison_ecureuil, x, y, z, rz=a) for x, y, z, a in ((-1.9, 1.3, 1.62, 0), (1.3, 1.3, 1.2, 0), (-2.2, -1.32, .95, math.pi))]
    with I.obj('ecureuils'): [pose(I, ecureuil, x, y, z, k, rz=a) for x, y, z, k, a in ((-.6, 1.6, 2.1, 1.3, .4), (2.2, 1.75, 2.1, 1.2, -.6), (-2.2, -1.7, 1.47, 1.2, 2.6), (1.78, -1.62, .515, 1.25, -.5), (.4, .5, .03, 1.3, 1.0), (.6, .62, .03, 1.1, 2.4))]; [I.boule((.5+u(I, .25), .55+u(I, .2), .04), (.016, .016, .02), B, 1, ton=nu(I, 'chene')) for _ in range(14)]
    with I.obj('fanions des ecureuils'): D.fanions(I, (-2.7, 1.1, 2.3), (2.7, 1.1, 2.3), 40, .1, (RF, JF, VF, CF, BF), .07, .08)
    for x, y in ((-1.7, -.1), (1.6, .1)): S(O.lanterne, x, y, 2.45, 0, .32, .1, .15); S.lum.append(((x, y, 1.75), 22, W_))
    S.lum.append(((0, .75, 1.2), 14, W_)); S.fini(); L = [(tuple(M @ Vector(p)), e, c) for p, e, c in S.lum]; I.T = Matrix.Identity(4)
    with I.obj('meule a charbon'): pose(I, meule, b['w']/2-.75, .3, 0)
    L.append(((b['w']/2-.75, -1.7, .5), 14, (1, .45, .15))); return L, [A]
def etabli_e(I):
    """l'établi de nuit : des chaises, des lits et des tables pour écureuils"""
    O.table_u(I, 1.35, .55, .8, False, 1.4); [(I.bloc((x, .05, .87), (.07, .07, .01), B, .003, ton=nu(I, c)), [I.tube([(x+q*.027, .05+w*.027, .87), (x+q*.027, .05+w*.027, .81)], .005, B, nu(I, c), 4) for q in (-1, 1) for w in (-1, 1)], I.bloc((x, .083, .91), (.07, .009, .08), B, .003, ton=nu(I, c))) for x, c in ((-.5, RF), (-.38, VF), (-.26, BF))]; I.bloc((.02, .05, .84), (.16, .1, .03), B, .006, ton=nu(I, 'miel')); I.bloc((.02, .05, .865), (.14, .085, .025), TI, .008, ton=nu(I, JF)); I.bloc((-.055, .05, .88), (.01, .1, .08), B, .004, ton=nu(I, 'miel')); pose(I, D.pinceaux, .3, .1, .812, 5); [pose(I, D.pigment, .42+.09*i, .1, .812, c, .032) for i, c in enumerate((RF, BF))]; pose(I, O.bougie, .55, -.12, .812, .1, .018); pose(I, porte_e, .12, -.15, .93, 4, .09) if False else None; pose(I, O.lunettes, .2, -.12, .812)
