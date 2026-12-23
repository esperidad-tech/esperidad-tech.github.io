"""La grange. En bas, le travail : le foin, le grain, la charrette, les outils pour l'hiver. En haut... les grands n'ont pas le droit de monter.
C'est LE REPAIRE des enfants du village : une cabane de draps, un drapeau de pirate, un toboggan qui finit dans le foin, une balançoire, un téléphone en boîtes de conserve, et la carte de tous leurs secrets."""
from vie import *
import remplir as N
from ferme_betes import *
from salle_ferme import botte, foin_tas, outils_ferme
from salle_ecurie import roue
from betes import oiseau, souris, nichoir
R1, V1, J1, B1, C1, O1 = '#b8453a', '#4f7f5f', '#e3b04a', '#4f7f9f', '#f0e4cc', '#d9803a'; TON = ('#9a7048', '#8a6038', '#a57a50', '#7f5a38')
def murs_planches(S, H, rise, cols={}):
    """des murs de planches debout, larges et étroites, avec leurs traverses ; les pignons montent jusqu'au faîte"""
    I = S.I
    for m in S.P.murs:
        L = m['L']; f = -1 if m['nom'] in 'ad' else 1; pig = m['nom'] in 'gd'
        with I.dans(m['M']), I.obj('#murs de planches'):
            x = -L/2
            while x < L/2-.01:
                l = min(I.r.uniform(.17, .32), L/2-x); l = L/2-x if L/2-x-l < .1 else l; c = x+l/2; h = H+(rise*(1-abs(c)/(L/2+.33))-.25 if pig else .25); k = nu(I, cols.get(m['nom'], TON)[int(I.r.random()*4)], .82, 1.1); z = 0
                for a, b_ in sorted((t[2], t[3]) for t in m['trous'] if t[0]-.02 < c < t[1]+.02)+[(h, h)]:
                    if a-z > .03: I.bloc((c, .012, (z+a)/2), (l-.008, .03, a-z), B, .008, (0, u(I, .002), 0), ton=k)
                    z = max(z, b_)
                x += l
            for z in (.28, 1.0 if False else 2.6, H-.05):
                xs = [-L/2+.05]; [xs.extend((t[0]-.02, t[1]+.02)) for t in sorted(m['trous']) if t[2] < z+.1 and t[3] > z-.1]; xs.append(L/2-.05); [I.bloc(((a+c)/2, -.025, z), (c-a, .045, .12), B, .014, ton=nu(I, '#6a4630')) for a, c in zip(xs[::2], xs[1::2]) if c-a > .1]
            for t in m['trous']:
                if t[2] > .4: [I.bloc((x, -.03, (t[2]+t[3])/2), (.09, .07, t[3]-t[2]+.18), B, .016, ton=nu(I, ('miel', B1, R1, V1)[int(I.r.random()*4)])) for x in (t[0]-.03, t[1]+.03)]; [I.bloc(((t[0]+t[1])/2, -.03-(.04 if q else 0), z), (t[1]-t[0]+.2, .07+(.09 if q else 0), .08), B, .016, ton=nu(I, 'miel')) for z, q in ((t[3]+.04, 0), (t[2]-.04, 1))]
def charpente(S, H, rise, xs):
    """les fermes de chêne, les pannes, les chevrons, et le chaume entre eux"""
    I = S.I; X, Y = S.X, S.Y; zt = lambda y: H+rise*(1-abs(y)/(Y+.33))-.22
    with I.obj('#charpente'):
        for x in xs: O.poutre_tordue(I, (x, -Y, H-.02), (x, Y, H-.02), .26, .28, '#6a4630', .8); [O.poutre_tordue(I, (x, s*(Y-.05), zt(Y)-.1), (x, 0, zt(0)-.05), .2, .22, '#6a4630', .6) for s in (-1, 1)]; O.poutre_tordue(I, (x, 0, H), (x, 0, zt(0)-.1), .2, .2, '#7a5232', .6); [O.poutre_tordue(I, (x, 0, H+1.0), (x, s*1.75, zt(1.75)-.1), .15, .16, '#7a5232', .6) for s in (-1, 1)]; [O.poutre_tordue(I, (x, s*(Y-.06), H-1.1), (x, s*(Y-1.05), H-.1), .16, .17, '#7a5232', .6) for s in (-1, 1)]; [O.poutre_tordue(I, (x, s*(Y-.1), 0), (x, s*(Y-.1), H-.1), .22, .22, '#6a4630', .8) for s in (-1, 1)]
        for q in (.0, 1.75, 3.3): [O.poutre_tordue(I, (-X, s*q, zt(q)-.02), (X, s*q, zt(q)-.02), .16, .17, '#7a5232', .5) for s in ((1,) if q == 0 else (-1, 1))]
        for i in range(19): x = -X+.3+(2*X-.6)*i/18; [I.poutre((x+u(I, .04), s*(Y+.05), zt(Y+.05)+.12), (x+u(I, .04), 0, zt(0)+.14), .08, .09, B, .015, ton=nu(I, '#8a6540')) for s in (-1, 1)]
    with I.obj('#chaume du dedans'):
        for s in (-1, 1): I.nappe(lambda a, b: (-X+2*X*a, s*(Y+.2)*(1-b), zt((Y+.2)*(1-b))+.17+.02*ns(a*30, b*20, s)), 60, 26, MA, lambda a, b: nu(I, mel('#a5803f', '#6f5530', .5+.5*ns(a*95, b*7, s)), .82, 1.1))
def echelle_g(I, h=3.0, l=.62, p=.85): [I.poutre((s*l/2, 0, 0), (s*l/2, p, h+.75), .06, .07, B, .014, ton=nu(I, 'miel')) for s in (-1, 1)]; n = int(h/.27); [I.rond((-l/2, p*(z/(h+.75)), z), (l/2, p*(z/(h+.75)), z), .021, .021, 8, B, ton=nu(I, (R1, J1, V1, B1, O1)[i % 5])) for i, z in enumerate([.27*(i+1) for i in range(n)])]
def toboggan(I, h=2.75, L=3.6, l=.62):
    """LE TOBOGGAN : de vieilles planches polies par les fonds de culotte"""
    z = lambda t: h*(1-t)**1.25+.32*t**3*(1 if t < .9 else 1); f = lambda a, b: ((b-.5)*l, -L*a, z(a)-.03+.05*(2*b-1)**2); I.nappe(f, 30, 8, B, lambda a, b: nu(I, 'miel', .97, 1.03) if abs(b-.5) < .4 else nu(I, R1)); [I.nappe(lambda a, b, s=s: (s*(l/2+.015), -L*a, z(a)-.06+.24*b), 30, 3, B, nu(I, R1)) for s in (-1, 1)]; [I.tube([(s*(l/2+.015), -L*i/20, z(i/20)+.19) for i in range(21)], .028, B, nu(I, J1), 8, 1) for s in (-1, 1)]; [[I.poutre((s*l*.5, -L*t, 0), (s*l*.44, -L*t, z(t)-.04), .08, .08, B, .015, ton=nu(I, '#7a5232')) for s in (-1, 1)] for t in (.12, .42)]
def balancoire(I, h=3.2): [I.tube([(s*.24, 0, 0), (s*.22, .06, -h+.5)], .014, TI, nu(I, 'lin_'), 7, 2) for s in (-1, 1)]; I.bloc((0, .06, -h+.48), (.6, .22, .035), B, .012, ton=nu(I, R1)); [I.tube([(s*.22+math.cos(a)*.03, .06+math.sin(a)*.03, -h+.52) for a in [i/9*tau for i in range(9)]], .012, TI, nu(I, 'lin_'), 5, 0, True) for s in (-1, 1)]
def drapeau_pirate(I, h=1.7):
    """le pavillon : une citrouille qui rigole sur deux épées de bois"""
    I.tube([(0, 0, 0), (0, 0, h)], .02, B, nu(I, 'miel'), 8); I.boule((0, 0, h+.02), .035, B, 2, ton=nu(I, J1)); y = lambda x: .05*math.sin(x*7); I.nappe(lambda a, b: (.02+.85*a, y(a), h-.05-.55*b+.03*a), 20, 8, TI, C['#2f2c33']); L = D.tr(D.trait([(-.2, -.15), (.2, .15)], .03, C1, 1)+D.trait([(-.2, .15), (.2, -.15)], .03, C1, 1), 0, 0)+D.rond(0, 0, .13, O1, 16)+[([(-.07, .02), (-.02, .02), (-.045, .06)], '#2f2c33'), ([(.02, .02), (.07, .02), (.045, .06)], '#2f2c33')]+D.trait([(-.08, -.03), (-.04, -.06), (0, -.045), (.04, -.06), (.08, -.03)], .018, '#2f2c33', 1)+[([(-.015, .12), (.015, .12), (.025, .17), (-.005, .165)], V1)]
    for s in (-1, 1): I.ajoute([(.44+x*s*-1 if s > 0 else .44+x, y((.42+(x if s < 0 else -x))/.85)+s*.006, h-.31+z) for P_, c in L for x, z in P_], *_faces(L, s, I))
def _faces(L, s, I): 
    F_, t, k = [], [], 0
    for P_, c in L: n = len(P_); F_.append(list(range(k, k+n)) if s < 0 else list(range(k+n-1, k-1, -1))); t.append(C[c]); k += n
    return F_, TI, t
def cabane_draps(I, l=1.9, p=1.6, h=1.65):
    """LA CABANE : trois draps, des pinces à linge, une guirlande de lampions, des coussins"""
    [I.tube([(sx*l/2, sy*p/2, 0), (sx*l/2*.96, sy*p/2*.96, h)], .025, B, nu(I, 'miel'), 7) for sx in (-1, 1) for sy in (-1, 1)]; [I.tube([(-l/2, sy*p/2*.96, h), (0, sy*p/2*.96, h-.06), (l/2, sy*p/2*.96, h)], .01, TI, nu(I, 'lin_'), 5, 4) for sy in (-1, 1)]; I.tube([(-l/2, 0, h+.35), (l/2, 0, h+.35)], .022, B, nu(I, 'miel'), 7); [I.tube([(s*l/2, 0, 0), (s*l/2, 0, h+.35)], .025, B, nu(I, 'miel'), 7) for s in (-1, 1)]
    ray = lambda c1, c2, n: (lambda a, b: C[c1] if int(a*n) % 2 else C[c2]); [I.nappe(lambda a, b, s=s: ((a-.5)*l*1.04, s*p/2*b*1.05, h+.36-.36*b-.05*math.sin(b*math.pi)-.03*math.sin(a*math.pi)*b), 26, 10, TI, ray(R1, C1, 12)) for s in (-1, 1)]; I.nappe(lambda a, b: ((a-.5)*l, p/2+.02*math.sin(a*30), h*(1-b)), 40, 8, TI, ray(B1, C1, 16)); [I.nappe(lambda a, b, s=s: (s*(l/2+.02*math.sin(a*26)), (a-.5)*p, h*(1-b)), 30, 8, TI, C[(J1, V1)[s > 0]]) for s in (-1, 1)]; [I.nappe(lambda a, b, s=s: (s*(l/2-.42*a*(1-.45*math.sin(b*2.6))), -p/2-.03*math.sin(a*18), h*(1-b)), 16, 12, TI, C[C1]) for s in (-1, 1)]
    [I.boule((s*(l/2-.02), y, h*.5+u(I, .4)), .001, TI, 1) for s in () for y in ()]; [(I.tube([(x, -p/2*.98, h-.02), (x, -p/2*.98, h-.1)], .003, TI, C['lin_'], 3), I.boule((x, -p/2*.98, h-.15), (.05, .05, .055), 'Lumiere', 2)) for x in [-l/2+l*(i+.5)/6 for i in range(6)]]; pose(I, coussins_u, 0, .1, .01, (R1, J1, B1), .55); [V_.pose_dessin(I, D.tr(D.etoile(.07, C1, 5), x, h*.5+z), -p/2-.045) for x, z in ()]
def carte_secrets(I, l=1.25, h=.9):
    """la carte des secrets : le village vu par des enfants, les fils rouges, les croix"""
    I.bloc((0, -.012, 0), (l, .02, h), B, .01, ton=nu(I, 'chene')); L = [([(-l*.46, -h*.45), (l*.46, -h*.44), (l*.47, h*.45), (-l*.47, h*.44)], '#efe0ba')]+D.trait([(-l*.45, -h*.28), (-l*.2, -h*.22), (0, -h*.3), (l*.2, -h*.2), (l*.45, -h*.1)], .035, '#7fb0c0', 5); mais = lambda c, c2, s=1: [([(-.04*s, 0), (.04*s, 0), (.04*s, .05*s), (-.04*s, .05*s)], c), ([(-.055*s, .05*s), (.055*s, .05*s), (0, .1*s)], c2)]
    L += sum((D.tr(mais(*c), x*l, z*h) for x, z, c in ((-.3, .05, (C1, R1)), (-.12, .15, (J1, B1)), (.08, .08, (C1, V1)), (.26, .2, (J1, R1)), (-.05, -.08, (C1, O1)), (.33, -.02, (C1, B1)), (-.36, .28, (J1, V1)))), [])+D.tr([([(-.02, 0), (.02, 0), (.02, .12), (-.02, .12)], C1), ([(-.03, .12), (.03, .12), (0, .2)], B1)], .1*l, .22*h)+sum((D.tr([([(-.03, 0), (.03, 0), (0, .08)], V1)], x*l, z*h) for x, z in ((-.43, .1), (-.4, .2), (-.2, .34), (0, .36), (.15, .36), (.4, .34), (.44, .22))), [])
    for x, z in ((-.22, -.02), (.2, .02), (.38, .14)): L += D.tr(D.trait([(-.025, -.025), (.025, .025)], .012, R1, 1)+D.trait([(-.025, .025), (.025, -.025)], .012, R1, 1), x*l, z*h)
    V_.pose_dessin(I, L, -.0235); [I.boule((x*l, -.03, z*h), .009, EM, 1, ton=C[c]) for x, z, c in ((-.22, -.02, R1), (.2, .02, B1), (.38, .14, J1), (.1, .3, R1))]; I.tube([(-.22*l, -.034, -.02*h), (.1*l, -.034, .3*h), (.38*l, -.034, .14*h), (.2*l, -.034, .02*h)], .0028, TI, C[R1], 3)
def mains(I, n=6):
    """les mains de tous les membres du club, à la peinture"""
    I.bloc((0, -.012, 0), (1.15, .024, .42), B, .012, ton=nu(I, 'miel')); V_.pose_dessin(I, sum((D.tr(D.rond(0, 0, .035*k, c, 12)+sum(([D.petale(math.cos(a)*.028*k, math.sin(a)*.028*k, L_*k, .02*k, a-math.pi/2 if False else a, c)] if not isinstance(D.petale(0, 0, .05, .02, a, c), list) else D.petale(math.cos(a)*.028*k, math.sin(a)*.028*k, L_*k, .02*k, a, c) for a, L_ in ((.25, .05), (1.05, .062), (1.45, .07), (1.85, .066), (2.25, .055))), []), -.48+.19*i, -.03+.05*(i % 2), .12*((i % 3)-1)) for i, (c, k) in enumerate(((R1, 1), (B1, 1.15), (J1, .9), (V1, 1.1), (O1, .8), ('#7a5a86', 1.0)))), []), -.0255)
def telephone(I, a, b_): 
    [I.tour([(.042, 0), (.042, .1), (.038, .1), (.038, .01), (.003, .01)], 14, ME, p, ton=nu(I, c)) for p, c in ((a, R1), (b_, B1))]; I.tube([(a[0], a[1], a[2]+.05), tuple((a[i]+b_[i])/2-(.25 if i == 2 else 0) for i in range(3)), (b_[0], b_[1], b_[2]+.05)], .003, TI, C['creme'], 4, 6)
def cible(I, r=.4): [I.rond((0, -.02-.004*i, 0), (0, -.026-.004*i, 0), r*(1-i*.2), r*(1-i*.2), 26, B, ton=nu(I, (R1, C1)[i % 2])) for i in range(5)]; [I.tube([(u(I, r*.5), -.04, u(I, r*.5)), (u(I, r*.5), -.3, u(I, r*.6))], [.004, .008], B, nu(I, c), 5) for c in (J1, B1, V1)]
def citrouille(I, r=.17, c=O1): [I.boule((math.cos(a)*r*.45, math.sin(a)*r*.45, r*.72), (r*.62, r*.62, r*.72), EM, 2, ton=nu(I, c, .92, 1.06)) for a in [i/8*tau for i in range(8)]]; I.tube([(0, 0, r*1.25), (.01, 0, r*1.55), (.04, 0, r*1.75)], [.022, .016, .02], B, nu(I, V1), 7, 2)
def chariot_foin(I, L=2.3, l=1.25):
    """la grande charrette à foin, chargée jusqu'au ciel"""
    [I.poutre((-L*.5, s*l*.3, .82), (L*.8, s*l*.24, .7), .09, .1, B, .02, ton=nu(I, V1)) for s in (-1, 1)]; I.bloc((-.1, 0, .9), (L*.95, l*.9, .05), B, .015, ton=nu(I, 'chene')); [([I.poutre((x, s*l*.44, .88), (x, s*l*.6, 1.75), .055, .055, B, .012, ton=nu(I, V1)) for x in [-L*.55+L*.95*i/6 for i in range(7)]], I.poutre((-L*.58, s*l*.6, 1.72), (L*.42, s*l*.6, 1.72), .06, .06, B, .012, ton=nu(I, J1))) for s in (-1, 1)]
    for s in (-1, 1):
        with I.dans(T((-.15, s*(l*.5+.14), .62))): roue(I, .62, V1, J1, 12)
    I.rond((-.15, -l*.5-.22, .62), (-.15, l*.5+.22, .62), .045, .045, 10, B, ton=nu(I, 'sombre')); I.poutre((L*.72, 0, 0), (L*.7, 0, .68), .07, .07, B, .014, ton=nu(I, 'chene'))
    with I.dans(T((-.1, 0, .92))): foin_tas(I, L*1.0, l*1.12, 0, 1.15, 620)
def fanion_corde(I, a, b, n=16): D.fanions(I, a, b, n, .16, (R1, J1, V1, B1, C1), .17, .2)
def salle(b, I):
    A = pieces_de(b, I, 'grange')[0]; S = Vie(I, b, A); r = I.r; X, Y, H = S.X, S.Y, S.H; rise = b['rise']; XM, ZM = -1.9, 2.75; A.zones = [rect(-1.7, 1.7, -Y, -Y+1.2)]; A.cibles = [(0, -Y+.8), (0, 0), (-3.0, -1.0), (2.2, -.4), (-.6, 3.2)]
    murs_planches(S, H, rise, {'v':('#9c4a3c', '#8f4236', '#a85646', '#843c32'), 'd':('#5f7f78', '#557269', '#6a8b82', '#4d6961')}); charpente(S, H, rise, (-1.9, 2.0)); plinthes(S, '#4a3526', .17) if False else None
    with I.obj('#sol'):         # la terre battue, et les dalles de l'entrée
        I.nappe(lambda a, b_: ((a-.5)*S.w, (b_-.5)*S.d, .012*ns(a*9, b_*7)+.004*ns(a*40, b_*30)-.004), 60, 46, 'Terre' if False else MA, lambda a, b_: nu(I, mel('#a5855c', '#8a6a48', .5+.5*ns(a*6, b_*5, 3)), .95, 1.05))
    # l'étage du foin : le plancher, ses poteaux, sa barrière
    with I.obj('#plancher du repaire'):
        y = -Y
        while y < Y-.01: h_ = min(r.uniform(.18, .3), Y-y); h_ = Y-y if Y-y-h_ < .1 else h_; I.bloc(((-X+XM)/2, y+h_/2, ZM-.025), (XM+X, h_-.006, .05), B, .008, ton=nu(I, TON[int(r.random()*4)], .85, 1.12)); y += h_
        [O.poutre_tordue(I, (x, -Y, ZM-.16), (x, Y, ZM-.16), .17, .2, '#6a4630', .6) for x in (-X+.15, -4.7, -3.3, XM-.02)]; [O.poutre_tordue(I, (XM-.02, y, 0), (XM-.02, y, ZM-.25), .2, .2, '#6a4630', .8) for y in (-1.6, 1.5)]
    [A.bloque(rect(XM-.14, XM+.1, y-.12, y+.12), 0, 2.6, 'poteau') for y in (-1.6, 1.5)]; YE, YT = 3.1, -2.75
    with I.obj('#barriere'):
        for y0, y1 in ((-Y+.05, YT-.4), (YT+.4, YE-.42), (YE+.42, Y-.05)):
            if y1-y0 < .15: continue
            m = max(1, int((y1-y0)/.24)); [I.poutre((XM-.05, y0, ZM+z), (XM-.05, y1, ZM+z), .06, .06, B, .014, ton=nu(I, 'miel')) for z in (.12, .84)]; [I.bloc((XM-.05, y0+(y1-y0)*(i+.5)/m, ZM+.48), (.03, .13, .82+u(I, .06)), B, .012, (u(I, .03), 0, 0), ton=nu(I, (R1, J1, V1, B1, C1, O1)[i % 6])) for i in range(m)]
    with I.dans(T((XM+.94, YE, 0)) @ R(math.pi/2, 4, 'Z')), I.obj('echelle'): echelle_g(I, ZM, .62, .86)
    A.bloque(rect(XM, XM+.95, YE-.36, YE+.36), 0, 2.5, 'echelle'); S.occ.append(('v', XM-.1, XM+.2, 0, 3))
    with I.dans(T((XM+.02, YT, 0)) @ R(math.pi/2, 4, 'Z')), I.obj('toboggan'): toboggan(I, ZM+.02, 3.1)
    A.bloque(rect(XM+.05, XM+2.6, YT-.36, YT+.36), .0, 2.6, 'toboggan') if False else None
    # en bas : le travail
    S.sol(fort_de_foin, 3.35, 1.75, 0, 2.35, 2.1, 1.9, nom='chateau de foin'); S.sol(epouvantail_c, .1, 2.35, 15, .9, .45, 1.75, nom='epouvantail aux fleches'); S(cible, .1, 2.17, 1.05, 15, .2); S.sol(botte, -.2, .55, 25, 1.0, .5, .45, 1, nom='bottes de foin'); S.sol(citrouille_visage, -.75, -.35, 0, .5, .5, .5, nom='citrouille'); [S.sol(tambour_seau, x, y, 0, .34, .34, .4, k, nom='tambour de seau') for k, (x, y) in enumerate(((2.0, .6), (-.9, .9)))]
    S.sol(chariot_foin, 3.9, -2.0, 180, 3.0, 1.8, 2.1, nom='charrette a foin'); 
    for x, y, a, n in ((-5.5, -3.9, 0, 4), (-4.4, -3.95, 4, 3), (-5.55, -3.3, 0, 3), (-3.35, -3.95, -3, 2), (-5.6, -2.55, 90, 2)): S.sol(botte, x, y, a, 1.0, .5, .42*n, n, nom='bottes de foin')
    with I.obj('tas de foin'):
        with I.dans(T((1.55, YT, 0))): foin_tas(I, 1.5, 1.35, 0, .5, 520)
    A.bloque(rect(.95, 2.2, YT-.6, YT+.6), 0, .5, 'tas de foin'); S.contre('d', 2.6, silo_g, 1.75, .85, 1.3, centre=True); S.contre('d', .9, silo_g, 1.3, .8, 1.1, 1.2, .7, .9, '#c9a36a', centre=True); S.contre('v', 3.3, outil_etabli, 1.6, .62, .9, centre=True)
    [S.sol(sac_g, x, y, u(I, 30), .5, .42, .7, k, nom='sac de grain') for x, y, k in ((-5.7, 1.2, 0), (-5.65, 1.75, 1), (-5.15, 1.5, 2), (-5.7, 2.35, 0), (1.35, 4.1, 1), (.75, 4.15, 2))]; [S.sol(citrouille, x, y, 0, 2*q+.02, 2*q+.02, .4, q, c, nom='citrouille') for x, y, q, c in ((-4.9, .4, .2, O1), (-4.55, .65, .15, '#c9693a'), (-5.0, .8, .13, J1), (-5.4, .55, .22, O1), (1.95, 3.6, .19, O1), (2.25, 4.15, .13, '#8f9f5a'))]
    S.contre('g', -.9, O.tonneau_ouvert, .01, .01, .01) if False else None; S.sol(roue_seule, -5.75, -.6, 90, 1.2, .3, 1.2, nom='roue de charrette'); S.sol(brouette, -3.4, 2.0, 40, 1.4, .65, .75, nom='brouette'); S.place([('v', -3.4), ('d', -3.2)], (1.95, 1.8), outils_ferme, 1.05, 1.5, .1); S.place([('d', -1.2), ('v', 1.0 if False else 4.0)], (1.95,), outils_ferme, 1.05, 1.5, .1); S.place([('g', .1), ('v', -4.0)], (1.55,), cible, .85, .42, .42)
    PT = [(O.pot, .09, .07, .17, 'gres', 'embleu'), (O.panier, .13, .12, .1, False, 'miel'), (citrouille, .13, .1), (O.bougie, .07, .12, .02), (O.bobine, .06)]; S.bords(('gres', 'paniers', 'vides', 'boites'), PT, ('etagere',), ('coffre', 'tonneaux'), cols=(R1, C1, V1), maxi=7); S.comble(('gres', 'paniers', 'vides'), [(lambda I, k=k: nichoir(I, (B1, R1, V1)[k], J1, 1.1), .3, .06, .32, (2.2,)) for k in range(3)], 20, (1.5, 1.95), (1.4, 1.7, 2.0)); menage_u(S, 'a', 2.4) if S.libre_mur('a', 2.4, .4, 0, 1.4) else menage_u(S, 'd', -.3); S.coins([(O.seau, .34, .34, .3, .13, .24, True), (O.sabots, .3, .3, .12), (O.panier, .5, .5, .4, .22, .26, True, 'miel')])
    S(balancoire, 1.05, .9, H-.12, 0, 3.25); A.bloque(rect(.7, 1.4, .7, 1.2), .3, 3, 'balancoire'); S(marelle, -.05, -1.9 if False else -1.15, .012, 0)
    with I.obj('paille par terre'): [I.tube([(x, y, .012), (x+u(I, .12), y+u(I, .12), .018)], .004, B, nu(I, '#dcb458', .75, 1.12), 4) for x, y in [(r.gauss(cx, q), r.gauss(cy, q)) for cx, cy, q in ((3.7, -.6, .7), (1.4, -2.4, .6), (-4.2, -2.6, .8), (-1.0, .8, 1.2), (3.2, 2.8, .7)) for _ in range(120)] if abs(x) < X-.1 and abs(y) < Y-.1]
    with I.obj('chouette'): pose(I, oiseau, 2.02, 1.2, H+.12, '#a58a68', C1, 'souci', 1.7, None, 'pose', rz=.4)
    with I.obj('pigeons'): [pose(I, oiseau, x, y, H+.13, c, C1, 'souci', .9, rz=q) for x, y, c, q in ((-1.9, -1.0, '#8f97a3', .8), (-1.9, -.65, '#b5aca0', 1.2), (2.0, -1.9, '#8f97a3', -.7))]
    with I.obj('fanions'): fanion_corde(I, (-1.8, -3.3, H+.35), (5.9, -1.2, H+.5), 24); fanion_corde(I, (-1.8, 3.6, H+.4), (5.9, 2.4, H+.6), 24)
    L2, U = repaire(I, b, X, Y, XM, ZM, YE, YT, H, rise); lampes(S, (), .1, .3)
    for x, y, z, e in ((0, -1.8, 3.35, 34), (3.4, .6, 3.35, 34), (-3.6, .2, 2.45, 24), (-3.8, -2.2, 2.45, 18), (.6, 2.9, 3.35, 26)): S(O.lanterne, x, y, z, 0, .34, .11, .2); S.lum.append(((x, y, z-.7), e, W_))
    S.monte(1.0, 0, 6.2, 34, (.9, .78, .6)); S.jour(9); S.fini(); return [(p, e*.75, c) for p, e, c in S.lum]+L2, [A, U]
def marelle(I): [V_.pose_dessin(I, D.trait([(x-.22, y-.22), (x+.22, y-.22), (x+.22, y+.22), (x-.22, y+.22), (x-.22, y-.22)], .025, C1, 1)+D.tr(q, x, y), 0, R(-math.pi/2, 4, 'X'), .0005) for x, y, q in [(0, .45*i, D.etoile(.07, (R1, J1, B1)[i % 3], 5)) for i in (0, 1, 3)]+[(s*.225, .9, D.rond(0, 0, .06, (V1, O1)[s > 0], 12)) for s in (-1, 1)]+[(s*.225, 1.8, D.coeur(.06, (R1, B1)[s > 0])) for s in (-1, 1)]]
def silo_g(I, l=1.65, p=.75, h=1.05, c='#e0b04f'): 
    from salle_moulin import silo; silo(I, l, p, h)
def sac_g(I, k=0): 
    from salle_moulin import sac; sac(I, k, .58)
def roue_seule(I):
    with I.dans(T((0, 0, .58)) @ R(-.12, 4, 'X')): roue(I, .56, 'chene', B1, 12)
def brouette(I): I.bloc((.05, 0, .42), (.75, .5, .04), B, .012, ton=nu(I, V1)); [I.bloc((.05, s*.27, .54), (.8, .03, .24), B, .012, (s*-.25, 0, 0), ton=nu(I, V1)) or I.poutre((-.75, s*.24, .5), (.62, s*.14, .34), .045, .05, B, .012, ton=nu(I, 'miel')) or I.poutre((-.2, s*.2, 0), (-.18, s*.22, .42), .05, .05, B, .01, ton=nu(I, 'miel')) for s in (-1, 1)]; pose(I, _petite_roue, .58, 0, .21); [pose(I, citrouille, x, y, .44, q) for x, y, q in ((-.1, -.08, .13), (.2, .09, .12), (.1, -.14, .09))]
def _petite_roue(I): roue(I, .2, 'chene', R1, 6)
def outil_etabli(I): O.table_u(I, 1.5, .58, .86, False, 1.4); [pose(I, O.panier, -.45, .08, .872, .13, .12, False, 'miel')]; [I.tube([(-.05+.12*i, -.12, .885), (.02+.12*i, .12, .885)], .012, B, nu(I, 'miel'), 6) or I.bloc((.02+.12*i, .13, .89), (.05, .03, .025), ME, .005, ton=C['fer']) for i in range(4)]; pose(I, O.bobine, .6, .1, .872); pose(I, O.bougie, .55, -.12, .872, .12, .02)
def repaire(I, b, X, Y, XM, ZM, YE, YT, H, rise):
    """LE REPAIRE, tout en haut"""
    U = N.Piece(I, 'Grange (le repaire)', rect(-X, XM-.12, -Y, Y), [m for m in N.murs_rect(2*X, 2*Y, {}) if m['nom'] == 'g'], ZM, 2.4, [], 'repaire'); q = dict(b); S = Vie(I, q, U, 2*X, 2*Y, 2.5); S.noms = 'g'; r = I.r; U.zones = [rect(XM-1.0, XM-.12, YE-.5, YE+.5), rect(XM-.9, XM-.12, YT-.45, YT+.45)]; U.cibles = [(XM-.55, YE), (XM-.55, YT), (-3.0, .2)]
    S.sol(cabane_draps, -4.95, 1.15, 90, 2.0, 1.7, 2.1, nom='cabane de draps'); S.lum.append(((-4.3, 1.15, 1.3), 13, W_)); S(drapeau_pirate, -3.6, -.55 if False else 2.55, 0, 20, 1.75); S.sol(table_club, -4.5, -1.35, 0, .85, .85, .85, nom='table du club'); [S.sol(coussin_g, x, y, 0, .42, .42, .16, c, nom='coussin') for x, y, c in ((-5.15, -1.35, R1), (-4.5, -2.0, B1), (-3.85, -1.3, J1), (-4.45, -.7, V1))]
    S.acc('g', -1.5, 1.45, carte_secrets, 1.3, .5, .5); S.acc('g', -1.5, 2.12, mains, 1.2, .22, .22) if False else S.acc('g', -.3 if False else -2.85, 1.35, mains, 1.2, .22, .22); S.contre('g', -3.55 if False else -2.85, O.coffre, .95, .5, .5, .9, .46, .44, True, R1, centre=True); S.sol(longue_vue, -2.6, -1.2, 60, .6, .6, 1.4, nom='longue-vue'); S.contre('g', 3.2, etagere_club, 1.2, .36, 1.5); [S.acc('g', t, z, f, .3, .4, .4, *k) for t, z, f, k in ((-.35, 1.2, epee_mur, (0,)), (-.05, 1.3, epee_mur, (1,)))]
    [S.sol(botte, x, y, a, 1.0, .5, .45*n, n, nom='bottes de foin') for x, y, a, n in ((-3.2, -4.05, 0, 1), (-4.3, -4.05, 0, 2), (-2.9, 4.1, 0, 1), (-4.1, 4.1, 3, 1))]; S(D.tapis_rond, -4.5, -1.35, .003, 0, .95, (R1, C1, J1, B1)); S(tapis_u, -3.0, .9, .003, 90, .9, 1.5, (V1, C1, O1, B1)); S.sol(caisse_jouets, -3.4, 3.1, 90, .65, .45, .5); [S(dessin_enfant_mur, *S.pos('g', t, .03)[:2], z, 90, k) for k, (t, z) in enumerate(((2.35, 1.7), (3.95, 1.75), (.55 if False else 4.2, 1.2)))]
    S.H = 3.6; S.garnir([(dessin_enfant_mur, .36, .15, .15, (.75, 1.15, 1.55, 1.9, 2.25, 2.6), k) for k in range(16)]+[(crochet_u, .3, .52, .06, (1.5, 2.0, 2.4)) for _ in range(9)]+[(planche_pleine, .8, .2, .34, (1.6, 2.1), .74, .19, ('boites', 'livres', 'vides')) for _ in range(3)]+[(fleurs_u, .24, .2, .14, (1.2, 1.8, 2.4)) for _ in range(5)], 700, noms='g', maxi=30); S.H = 2.5
    S.coins([(caisse_l_, .65, .5, .5), (citrouille_visage, .5, .5, .5), (O.panier, .42, .42, .4, .18, .2, True, 'miel')]); S.milieu([(tambour_seau, .36, .36, .4, 1), (coussin_g, .45, .45, .16, O1), (caisse_jouets, .66, .46, .42, .6, .4, .3, J1), (coussin_g, .45, .45, .16, V1)], .3)
    with I.obj('telephone'): telephone(I, (XM-.05, -.6, ZM+.9), (5.5, 3.6, 1.35))
    with I.obj('guirlande de lampions'):
        for i in range(9): y = -Y+.6+i*(2*Y-1.2)/8; z = H+1.35+.14*math.sin(i*2); I.boule((XM-.4, y, z), (.075, .075, .085), 'Lumiere', 2); I.tube([(XM-.4, y, z+.08), (XM-.4, y, z+.16)], .003, TI, C['lin_'], 3)
        I.tube([(XM-.4, -Y+.6+i*(2*Y-1.2)/8, H+1.5+.14*math.sin(i*2)) for i in range(9)], .005, TI, nu(I, 'lin_'), 4, 2)
    S.lum += [((-3.0, -1.6, 1.9), 18, W_), ((-3.2, 2.4, 1.9), 14, W_), ((-4.5, -1.35, 1.6), 12, W_)]; S.fini(); return [((x, y, z+ZM), e*.75, c) for (x, y, z), e, c in S.lum], U
def coussin_g(I, c=R1): O.coussin(I, .4, .4, .14, c)
def epee_mur(I, k=0):
    with I.dans(T((0, -.04, -.32)) @ R(.12 if k else -.12, 4, 'Y')): epee_bois(I, .7, 'miel', (R1, B1)[k])
def dessin_enfant_mur(I, k=0): dessin_enfant(I, k, .3, .22)
def table_club(I): O.tonneau(I, .27, .42, 'miel'); I.tour([(.42, .42), (.43, .44), (.42, .46), (.003, .462)], 26, B, ton=nu(I, J1)); pose(I, O.bougie, .2, .15, .463, .1, .02); pose(I, O.cartes, -.1, .12, .463); pose(I, O.chope, -.22, -.12, .463, C1, R1, .036, .08); pose(I, O.chope, .1, -.25, .463, C1, B1, .036, .08); [I.boule((.05+u(I, .1), u(I, .08), .478), .014, VE, 1, ton=C[c]) for c in (R1, B1, V1, J1, O1, R1, B1)]
def longue_vue(I): [I.tube([(0, 0, .95), (math.cos(a)*.27, math.sin(a)*.27, 0)], [.016, .02], B, nu(I, 'miel'), 7) for a in (.5, 2.6, 4.7)]; [I.rond((0, a, .98-a*.15), (0, a2, .98-a2*.15), q0, q1, 14, m, ton=nu(I, c)) for a, a2, q0, q1, m, c in ((-.4, -.08, .05, .045, PA, B1), (-.08, .2, .042, .038, PA, R1), (.2, .36, .034, .03, PA, J1))]
def etagere_club(I): 
    [I.bloc((s*.55, -.15, .7), (.04, .3, 1.4), B, .01, ton=nu(I, B1)) for s in (-1, 1)]; [I.bloc((0, -.15, z), (1.1, .3, .03), B, .008, ton=nu(I, B1)) for z in (.05, .5, .95, 1.38)]; [pose(I, O.pile_livres, -.35, -.15, .07, 5), pose(I, bocal_billes, .05, -.15, .07), pose(I, bocal_billes, .3, -.15, .07, 1), pose(I, O.sabliers if False else O.des, -.3, -.12, .52), pose(I, souris, -.05, -.15, .52), pose(I, bocal_billes, .3, -.15, .52, 2), pose(I, O.rang_livres, 0, -.0, .965, .9, .28, .2), pose(I, citrouille, -.3, -.15, 1.4, .1), pose(I, O.bougie, .1, -.15, 1.4, .1, .02), pose(I, O.panier, .35, -.15, 1.4, .1, .1, False, 'miel')]
def bocal_billes(I, k=0): I.tour([(.065, 0), (.07, .02), (.07, .14), (.05, .17), (.05, .19)], 16, VE, ton=C['verre']); [I.boule((math.cos(i*2.4)*.04*math.sqrt((i % 7)/7), math.sin(i*2.4)*.04*math.sqrt((i % 7)/7), .02+.022*(i//7)), .014, EM, 1, ton=C[(R1, B1, J1, V1, O1, C1)[(i+k) % 6]]) for i in range(32)]
def fort_de_foin(I):
    """LE CHÂTEAU DE FOIN : des murs en bottes, des créneaux, un pont-levis de planches, une bannière"""
    P_ = [(-.8, .78, 0), (.18, .78, 0), (-.93, 0, 90), (.93, .1, 90), (.68, .78, 0), (-.72, -.78, 0), (.74, -.78, 0)]
    for x, y, a in P_:
        with I.dans(T((x*.92, y, 0)) @ R(math.radians(a), 4, 'Z')): botte(I, 2, .9, .42, .4)
    for x, y, a in ((-.9, .78, 0), (0, .78, 0), (.84, .78, 0), (-.86, -.25, 90), (.86, .45, 90)):
        with I.dans(T((x*.92, y, .8)) @ R(math.radians(a), 4, 'Z')): botte(I, 1, .46, .4, .36)
    I.bloc((0, -1.0, .06), (.6, .75, .04), B, .01, (.1, 0, 0), ton=nu(I, 'miel')); [I.tube([(s*.28, -1.3, .1), (s*.3, -.75, .85)], .01, TI, nu(I, 'lin_'), 5) for s in (-1, 1)]; pose(I, coussins_u, 0, .1, 0, (R1, B1, J1), .4)
    for x, c, c2 in ((-.83, R1, J1), (.8, B1, C1)): I.tube([(x, .78, .8), (x, .78, 1.85)], .018, B, nu(I, 'miel'), 7); I.nappe(lambda a, b: (x+.02+.42*a, .78+.04*math.sin(a*6), 1.82-.3*b*(1-.5*a)), 14, 5, TI, lambda a, b: C[c] if int(a*4) % 2 else C[c2])
    [pose(I, epee_bois, x, -.55, .02, .7, 'miel', c, rz=a) for x, c, a in ((-.62, R1, .4), (.6, B1, -.3))]
def epouvantail_c(I):
    from salle_moulin import epouvantail
    epouvantail(I, 3, False)
def citrouille_visage(I): citrouille(I, .22); V_.pose_dessin(I, [([(-.09, .03), (-.03, .03), (-.06, .08)], '#3a2a20'), ([(.03, .03), (.09, .03), (.06, .08)], '#3a2a20')]+D.trait([(-.09, -.03), (-.045, -.065), (0, -.045), (.045, -.065), (.09, -.03)], .02, '#3a2a20', 1), -.238, T((0, 0, .16)))
def tambour_seau(I, k=0): c, c2 = ((R1, J1), (B1, C1))[k]; I.tour([(.14, 0), (.16, .02), (.16, .34), (.15, .36)], 20, B, ton=nu(I, c)); I.tour([(.158, .35), (.003, .356)], 20, CU, ton=nu(I, C1)); [I.tube([(math.cos(a)*.164, math.sin(a)*.164, .04), (math.cos(a+.32)*.164, math.sin(a+.32)*.164, .33)], .006, TI, nu(I, c2), 4) for a in [i/10*tau for i in range(10)]]; [I.tube([(s*.05, -.1, .375), (s*.02, .14, .4)], .009, B, nu(I, 'miel'), 6) for s in (-1, 1)]
def caisse_l_(I):
    from salle_halle import cagette
    pose(I, cagette, 0, 0, 0, .58, .42, 'pommes', 'chene')
