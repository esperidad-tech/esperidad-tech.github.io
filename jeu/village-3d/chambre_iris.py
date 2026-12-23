"""L'étage d'Iris : son lieu de vie. Ni sachets ni plantes de vente : un cocon peint avec ses propres pigments, des rosiers qui grimpent, des tissus, des fleurs séchées en tableaux."""
from salles import *
import objets as O, objets2 as M2, deco as D
def edredon(I, l, L, z, cols=('camo', 'rouge_', 'lavande', 'sauge', 'souci', 'embleu')):
    """un couvre-lit en morceaux de tissu cousus"""
    W = l+.5; n, m = 9, 10; ph = u(I, 5); K = [[I.r.choice(cols) for _ in range(m)] for _ in range(n)]
    def g(a, b): s = (a-.5)*W; e = max(0, abs(s)-(l/2-.02)); x = s if e == 0 else math.copysign(l/2+.02+.035*math.sin(b*11+ph)*min(1, e*5), s); return (x, -L/2+b*L, z+.03+.022*abs(math.sin(a*n*math.pi)*math.sin(b*m*math.pi))**.5-e*1.02+(-.1*max(0, .06-b)*8 if b < .06 else 0))
    I.nappe(g, n*4, m*4, TI, lambda a, b: C['creme'] if (a*n) % 1 < .13 or (b*m) % 1 < .13 else mel(K[int(a*n)][int(b*m)], 'creme', .25+.12*(int(a*n*4)+int(b*m*4) & 1)), tu=W, tv=L)
def lit_fleuri(I, l=1.5, L=2.0, H=2.3):
    """le lit à colonnes : le bois peint en blanc cassé, un ciel de lit en voile, des rideaux noués ; la tête vers +y"""
    c = '#efe3cf'; X, Y = l/2, L/2
    for a in (-1, 1):
        for b_ in (-1, 1): O.poutre_tordue(I, (a*X, b_*Y, .001), (a*(X+.01), b_*Y, H), .1, .1, c, .9, 8, False); [I.tour([(.07, 0), (.085, .025), (.07, .05)], 14, B, (a*X, b_*Y, z), ton=nu(I, 'souci', .8, .95)) for z in (.62, 1.45)]; I.boule((a*X, b_*Y, H+.05), .07, B, 2, ton=nu(I, c))
        I.bloc((a*X, 0, .36), (.06, L-.08, .2), B, .018, ton=nu(I, c)); O.poutre_tordue(I, (a*X, -Y, H-.05), (a*X, Y, H-.05), .07, .07, c, .8, 7, False)
    for b_ in (-1, 1): O.poutre_tordue(I, (-X, b_*Y, H-.05), (X, b_*Y, H-.05), .07, .07, c, .8, 7, False)
    n = 7; [I.bloc((-X+.06+(i+.5)*(l-.12)/n, Y, .72+.13*math.sin((i+.5)/n*math.pi)), ((l-.12)/n-.004, .045, .85+.26*math.sin((i+.5)/n*math.pi)), B, .012, ton=nu(I, c)) for i in range(n)]; I.bloc((0, -Y, .42), (l-.08, .05, .42), B, .016, ton=nu(I, c))
    I.bloc((0, 0, .5), (l-.1, L-.1, .2), TI, .06, ton=C['creme']); 
    with I.dans(T((0, -.17, 0))): edredon(I, l-.02, L-.42, .6)
    for x, y, a, k, l_, p in ((-.35, .74, .1, 'camo', .62, .42), (.35, .74, -.08, 'camo', .62, .42), (-.24, .52, .3, 'lavande', .44, .36), (.27, .5, -.25, 'rouge_', .42, .34), (.02, .4, .05, 'souci', .34, .26)):
        with I.dans(T((x*l/1.5, y, .66)) @ R(a, 4, 'Z') @ R(.62, 4, 'X')): O.coussin(I, l_, p, .14, mel(k, 'creme', .15))
    # le voile du ciel de lit et les rideaux noués
    I.nappe(lambda a, b: ((a-.5)*(l+.12), (b-.5)*(L+.12), H-.0-.12*math.sin(a*math.pi)*math.sin(b*math.pi)+.0), 12, 14, TI, lambda a, b: C['camo'] if int(b*14) % 4 else mel('lavande', 'creme', .4), tu=l, tv=L)
    for a in (-1, 1):
        for b_ in (-1, 1):
            ph = u(I, 5); w = lambda t: .34-.24*math.sin(min(1, t/.62)*math.pi/2)**2 if t < .62 else .1+.3*(t-.62); I.nappe(lambda q, t: (a*(X+.05+.022*math.sin(q*tau*2.6+ph)*(.6+.4*t)), b_*(Y-.02-q*w(t)), H-.03-t*(H-.12)), 22, 24, TI, lambda q, t: mel('lavande', 'creme', .18) if int(t*24) in (21, 22) else mel('camo', 'lavande', .16+.16*(int(q*11) % 2)), tu=.4, tv=2); I.tube([(a*(X+.0), b_*(Y+.0), H*.44), (a*(X+.1), b_*(Y-.06), H*.4), (a*(X+.02), b_*(Y-.13), H*.41)], .016, TI, nu(I, 'souci'), 7, 2)
        ph = u(I, 4)
    for b_, x0, x1 in ((-1, -X, X),): q = 26; I.nappe(lambda a_, t: (x0+(x1-x0)*a_, b_*(Y+.05)+.014*math.sin(a_*tau*6), H+.0-t*(.13+.05*abs(math.sin(a_*math.pi*5)))), q, 4, TI, lambda a_, t: mel('lavande', 'creme', .15) if t > .74 else C['camo'], tu=l, tv=.2)
def armoire(I, l=1.35, p=.56, h=1.98, c='#5e8078'):
    """l'armoire peinte ; les bouquets des portes sont ajoutés au pinceau"""
    I.bloc((0, -p/2, h/2+.05), (l, p, h-.1), B, .02, ton=nu(I, c)); [I.poutre((a*(l/2-.05), -p+.05, .001), (a*(l/2-.05), -p+.05, .12), .1, .1, B, .02, ton=nu(I, c, .8, .9)) for a in (-1, 1)]; n = 9; [I.bloc((-l/2-.05+(i+.5)*(l+.1)/n, -p/2-.03, h+.06+.09*math.sin((i+.5)/n*math.pi)), ((l+.1)/n+.004, p+.12, .13+.12*math.sin((i+.5)/n*math.pi)), B, .012, ton=nu(I, c, .82, .95)) for i in range(n)]
    for a in (-1, 1):
        with I.dans(T((a*l*.245, -p-.018, h*.53))): lw, lh = l*.46, h*.8; I.bloc((0, 0, 0), (lw, .03, lh), B, .008, ton=nu(I, '#e8d9b8')); [I.bloc((s*(lw/2-.035), -.016, 0), (.07, .03, lh), B, .01, ton=nu(I, c, .95, 1.15)) for s in (-1, 1)]; [I.bloc((0, -.016, z*(lh/2-.035)), (lw-.1, .03, .07), B, .01, ton=nu(I, c, .95, 1.15)) for z in (-1, 0, 1)]; I.boule((-a*(lw/2-.04), -.05, .05), .02, ME, 2, ton=C['laiton'])
def fauteuil(I, c='rouge_', c2='creme'):
    """un fauteuil rebondi, tout en coussins"""
    k = mel(c, 'creme', .12); [I.boule((a*.27, b_*.27, .07), (.035, .035, .08), B, 2, ton=nu(I, 'chene')) for a in (-1, 1) for b_ in (-1, 1)]; I.bloc((0, 0, .25), (.7, .68, .24), TI, .09, ton=nu(I, k)); 
    with I.dans(T((0, -.03, .34))): O.coussin(I, .52, .58, .2, mel(c, 'creme', .3))
    n, m = 14, 12; f = lambda a, b, s: Vector(((a-.5)*(.74-.18*b*b), .2+.06*b+(-.06*math.sin(a*math.pi)*math.sin(b*math.pi) if s < 0 else .13+.05*math.sin(a*math.pi)), .3+b*(.72+.12*math.sin(a*math.pi)))); ch = lambda a, b: mel(c, 'creme', .3 if (int(a*n)+int(b*m)) % 4 else .75)
    for s in (-1, 1): I.nappe(lambda a, b, s=s: f(a, b, s), n, m, TI, ch)
    bord = [(0, i/m) for i in range(m)]+[(i/n, 1) for i in range(n)]+[(1, 1-i/m) for i in range(m+1)]; N = len(bord)-1; I.nappe(lambda t, w: f(*bord[round(t*N)], -1).lerp(f(*bord[round(t*N)], 1), w), N, 2, TI, nu(I, k)); I.tube([f(*q, -1).lerp(f(*q, 1), .3) for q in bord[::2]], .06, TI, nu(I, k), 10, 2)
    for a in (-1, 1): I.tube([(a*.34, .26, .5), (a*.38, .0, .56), (a*.37, -.27, .53), (a*.36, -.34, .42), (a*.355, -.35, .2)], [.075, .085, .085, .07, .055], TI, nu(I, k), 12, 3)
    with I.dans(T((.06, .1, .52)) @ R(.2, 4, 'Z') @ R(1.05, 4, 'X')): O.coussin(I, .34, .34, .13, c2)
def pouf(I, r=.27, h=.32, c=('souci', 'creme')): n = 16; I.tour([(r*.8, .002), (r, h*.25), (r*1.03, h*.6), (r*.82, h*.94), (r*.25, h), (.003, h*.97)], n, TI, ton=[nu(I, mel(c[i % 2], 'creme', .1)) for _ in range(5) for i in range(n)]+[C[c[0]]]*(n+2)); I.boule((0, 0, h), .03, TI, 1, ton=C['rouge_'])
def coiffeuse(I, l=1.1, p=.5, h=.76):
    """la coiffeuse : un plateau peint, un jupon de tissu fleuri"""
    I.bloc((0, 0, h-.02), (l, p, .045), B, .016, ton=nu(I, '#efe3cf')); [I.poutre((a*(l/2-.06), b_*(p/2-.06), .001), (a*(l/2-.05), b_*(p/2-.05), h-.04), .055, .055, B, .012, ton=nu(I, '#efe3cf')) for a in (-1, 1) for b_ in (-1, 1)]; ph = u(I, 4)
    n = 58; I.nappe(lambda a, t: ((a-.5)*(l-.02), -p/2+.02-.022*math.sin(a*tau*9+ph)*(.35+.65*t)-.02*t, h-.045-t*(h-.07)), n, 14, TI, lambda a, t: C['lavande'] if int(t*14) == 12 else C['rouge_'] if int(a*n) % 6 == 2 and int(t*14) % 4 == 1 else C['jaune'] if int(a*n) % 6 == 5 and int(t*14) % 4 == 3 else C['camo'], tu=l, tv=h)
def chevalet(I, dessin, l=.62, h=.78):
    """le chevalet et la toile en cours"""
    for a in (-1, 1): I.poutre((a*.33, -.12, .001), (a*.08, .03, 1.75), .04, .03, B, .008, ton=nu(I, 'miel'))
    I.poutre((0, .5, .001), (0, .05, 1.65), .04, .03, B, .008, ton=nu(I, 'miel')); I.bloc((0, -.115, .74), (.8, .1, .035), B, .01, ton=nu(I, 'miel'))
    with I.dans(T((0, -.1, .765)) @ R(-.1, 4, 'X')):
        I.bloc((0, 0, h/2), (l, .025, h), TI, .004, ton=C['camo'])
        with I.obj('toile'): pass
        for k, (pts, c) in enumerate(dessin): I.ajoute([(x, -.0145-.0006*(k % 40), z) for x, z in pts], [list(range(len(pts)))], MA, nu(I, c, .93, 1.05))
def paravent(I, n=3, l=.52, h=1.7, c='#efe3cf'):
    """trois panneaux de toile peinte, en zigzag"""
    x = -n*l*.47
    for i in range(n):
        s = 1 if i % 2 else -1; M = T((x+l*.47, 0, 0)) @ R(s*.34, 4, 'Z'); x += l*.94
        with I.dans(M): [I.poutre((a*(l/2-.02), 0, .001), (a*(l/2-.02), 0, h), .04, .035, B, .01, ton=nu(I, c)) for a in (-1, 1)]; [I.bloc((0, 0, z), (l-.05, .032, .045), B, .01, ton=nu(I, c)) for z in (.12, h-.05)]; I.bloc((0, 0, h/2+.03), (l-.07, .012, h-.18), TI, .001, ton=nu(I, ('#d9c6e0', '#e9d4b4', '#cbd6b6')[i % 3], .98, 1.02))
def jardiniere(I, l=.8, fl=('rouge_', 'camo', 'lavande'), c='embleu'):
    """un bac de bois peint, débordant de fleurs"""
    I.bloc((0, 0, .1), (l, .2, .2), B, .014, ton=nu(I, mel(c, 'creme', .2))); I.bloc((0, 0, .195), (l-.05, .15, .02), MA, .002, ton=C['charbon']); r = I.r
    for i in range(int(l*46)): x, y = u(I, l*.45), u(I, .06); hh = r.uniform(.07, .24); I.tube([(x, y, .2), (x+u(I, .03), y+u(I, .05), .2+hh)], .003, MA, nu(I, 'feuillef'), 4); [O.feuille(I, (x, y, .2+hh*k), (u(I, 1), u(I, 1), .5), .06, .026, r.choice(('feuille', 'sauge', 'feuillef'))) for k in (.3, .6, .85)]; O.fleur(I, (x+u(I, .03), y+u(I, .05), .205+hh), r.uniform(.022, .036), r.choice(fl), 7, (u(I, .6), u(I, .6)-.3, 1)) if i % 2 else None
    for x in (-l*.38, -l*.1, l*.2, l*.42): D.grimpante(I, [(x, -.07, .2), (x+u(I, .04), -.13, .17), (x+u(I, .06), -.125, -.02), (x+u(I, .08), -.12, -r.uniform(.12, .3))], fl[:2], .9, gf=.022)
def tableau_fleurs(I, l=.36, h=.46, k=0):
    """un tableau de fleurs séchées, en relief : couronne, bouquet ou cœur"""
    c = I.r.choice(('miel', '#efe3cf', 'vert', 'laiton', 'rouge')); [I.bloc((0, -.018, s*h/2), (l+.05, .035, .045), B, .012, ton=nu(I, c)) for s in (-1, 1)]; [I.bloc((s*l/2, -.018, 0), (.045, .035, h), B, .012, ton=nu(I, c)) for s in (-1, 1)]; I.bloc((0, -.008, 0), (l, .01, h), TI, .001, ton=nu(I, ('camo', '#cdd8c4', '#e4cfe0', '#e9d4b4')[k % 4], .97, 1)); F = ('rouge_', 'souci', 'lavande', 'camo', 'embleu', 'jaune')
    if k % 3 == 0: n = 20; R_ = min(l, h)*.34; [(O.feuille(I, (math.cos(i/n*tau)*R_, -.018, math.sin(i/n*tau)*R_), (-math.sin(i/n*tau)+u(I, .5), -.2, math.cos(i/n*tau)+u(I, .5)), .07, .03, 'sauge' if i % 2 else 'feuillef', MA, (0, -1, 0)), O.fleur(I, (math.cos(i/n*tau)*R_, -.03, math.sin(i/n*tau)*R_), .024, F[i % 6], 7, (0, -1, 0)) if i % 2 else None) for i in range(n)]
    elif k % 3 == 1: [(I.tube([(0, -.016, -h*.38), (x*.5, -.02, -h*.05), (x, -.022, z)], .003, MA, nu(I, 'feuillef'), 5, 2), O.fleur(I, (x, -.03, z), .034, F[i % 6], 8, (0, -1, 0)), [O.feuille(I, (x*.5, -.02, -h*.08), (s, -.2, .7), .07, .026, 'sauge', MA, (0, -1, 0)) for s in (-1, 1)]) for i, (x, z) in enumerate(((-.28*l, h*.12), (-.13*l, h*.26), (.02, h*.33), (.16*l, h*.22), (.3*l, h*.08), (-.02, h*.1)))]; I.bloc((0, -.022, -h*.24), (.05, .012, .022), TI, .004, ton=C['rouge_'])
    else: [O.fleur(I, (math.sin(a)**3*l*.34, -.022-.004*(i % 3), (13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/16*h*.27), .022, F[(i*5) % 6], 7, (0, -1, 0)) for i, a in enumerate([q/26*tau for q in range(26)])]
def voilage(I, l=.9, h=1.1, c='camo', q='lavande'):
    """de petits rideaux de lin, festonnés, avec un bandeau"""
    I.tube([(-l/2-.1, -.075, 0), (l/2+.1, -.075, 0)], .011, B, nu(I, '#efe3cf'), 8); [I.boule((s*(l/2+.12), -.075, 0), .024, B, 1, ton=nu(I, 'souci')) for s in (-1, 1)]
    for s in (-1, 1): ph = u(I, 5); W = lambda b: .27-.13*math.sin(min(1, b/.7)*math.pi/2)**2 if b < .7 else .14+.26*(b-.7); I.nappe(lambda a, b: (s*(l/2+.03-a*W(b)), -.075-.02*math.sin(a*tau*2.4+ph)*(.6+.4*b), -.01-b*h), 22, 22, TI, lambda a, b: C[q] if int(b*22) == 19 else mel(q, c, .3) if int(a*22) % 6 == 2 and int(b*22) % 4 == 1 else C[c], tu=.3, tv=h); I.tube([(s*(l/2+.05), -.06, -h*.7), (s*(l/2-.05), -.115, -h*.7), (s*(l/2-.13), -.07, -h*.69)], .011, TI, nu(I, 'souci'), 7, 2)
    I.nappe(lambda a, b: ((a-.5)*(l+.1), -.105-.012*math.sin(a*tau*7), .015-b*(.14+.05*abs(math.sin(a*math.pi*6)))), 48, 4, TI, lambda a, b: C[q] if b > .74 else C[c], tu=l, tv=.15)
def lampion(I, c='rouge_', r=.13):
    """un lampion de papier peint à la main"""
    I.tube([(0, 0, 0), (0, 0, -.22)], .003, TI, C['lin_'], 5); n = 16; k = mel(c, 'creme', .35); I.tour([(r*.45, 0), (r*.85, r*.35), (r, r*.95), (r*.85, r*1.55), (r*.45, r*1.9)], n, FE, (0, 0, -.22-r*1.9), ton=[tuple(x*.62 for x in (k if i % 4 < 2 else C['creme'])) for j in range(4) for i in range(n)]+[C['noir']]*(n+2)); [I.tour([(r*.46, 0), (r*.5, .008), (r*.46, .016)], 14, B, (0, 0, z), ton=C['miel']) for z in (-.225-r*1.9, -.23)]
def balancoire(I, h=1.75, l=.72):
    """la balançoire pendue à la poutre, ses cordes fleuries et son coussin ; l'origine est à la poutre"""
    I.bloc((0, 0, -h), (l, .3, .045), B, .016, ton=nu(I, '#efe3cf')); 
    with I.dans(T((0, 0, -h+.02))): O.coussin(I, l-.12, .28, .09, mel('rouge_', 'creme', .25))
    for s in (-1, 1): I.tube([(s*(l/2-.05), 0, 0), (s*(l/2-.045), .004, -h*.5), (s*(l/2-.05), 0, -h-.04)], .012, TI, nu(I, 'lin_'), 7, 2); D.grimpante(I, [(s*(l/2-.05)+.022*math.cos(k*1.5), .022*math.sin(k*1.5), -h+.1+(h-.12)*k/14) for k in range(15)], ('camo', 'rouge_', 'lavande'), .9)
def plante_suspendue(I, L=.35, r=.11, c='terre', fl=None):
    """un pot dans son filet de corde, le feuillage qui retombe"""
    [I.tube([(0, 0, 0), (math.cos(a)*r*1.05, math.sin(a)*r*1.05, -L), (math.cos(a)*r*.7, math.sin(a)*r*.7, -L-r*1.3), (0, 0, -L-r*1.75)], .004, TI, C['lin_'], 5, 2) for a in (.3, 2.4, 4.5)]
    with I.dans(T((0, 0, -L-r*1.3))): O.pot_plante(I, r, r*1.25, c, 'feuille', fl)
    for k in range(6): a = k*1.05; D.grimpante(I, [(math.cos(a)*r*.7, math.sin(a)*r*.7, -L), (math.cos(a)*r*1.35, math.sin(a)*r*1.35, -L-.04), (math.cos(a+.1)*r*1.4, math.sin(a+.1)*r*1.4, -L-I.r.uniform(.2, .5))], (fl or 'camo',), .8, (math.cos(a), math.sin(a), .1), gf=.02)
def robes(I, L=.95, h=1.62):
    """un portant : ses robes teintes de toutes les couleurs, un chapeau"""
    for s in (-1, 1): I.poutre((s*L/2, 0, .03), (s*L/2, 0, h), .045, .045, B, .012, ton=nu(I, '#efe3cf')); I.poutre((s*L/2, -.22, .03), (s*L/2, .22, .03), .05, .05, B, .012, ton=nu(I, '#efe3cf'))
    I.tube([(-L/2-.06, 0, h-.03), (L/2+.06, 0, h-.03)], .016, B, nu(I, 'souci'), 8)
    for i, c in enumerate(('rouge_', 'lavande', 'sauge', 'souci')):
        x = -L*.36+i*L*.24; k = mel(c, 'creme', .15); H_ = h-.1; n = 18; ph = u(I, 5); I.tube([(x, 0, h-.03), (x+.0, 0, h-.08)], .005, ME, C['fer'], 5)
        W = ((0, .035, .2), (.12, .05, .2), (.38, .035, .125), (.42, .04, .13), (.75, .06, .21), (1.0, .075, .27)); vs = [(x+math.cos(j/n*tau)*a*(1+.22*math.sin(j*3+ph)*t), math.sin(j/n*tau)*b_*(1+.12*math.sin(j*4+ph)*t), H_-t*1.12) for t, a, b_ in W for j in range(n)]; m = len(W); I.ajoute(vs, [[q*n+j, q*n+(j+1) % n, (q+1)*n+(j+1) % n, (q+1)*n+j] for q in range(m-1) for j in range(n)]+[list(range(n))[::-1]], TI, [nu(I, C['creme'] if q == 2 or q == 4 and j % 3 == 0 else k, .94, 1.06) for q in range(m-1) for j in range(n)]+[nu(I, k)], True)
        [I.tube([(x, s*.17, H_-.03), (x, s*.24, H_-.22), (x, s*.25, H_-.42)], [.045, .05, .06], TI, nu(I, k), 9, 3) for s in (-1, 1)]
def coffre_peint(I, l=.78, p=.42, h=.5, c='#6f92a0'): I.bloc((0, 0, h*.4), (l, p, h*.72), B, .02, ton=nu(I, c)); I.tour([(p*.5, -l/2), (p*.5, l/2)], 14, B, ton=nu(I, c)) if False else [I.bloc((0, (j-2)*p*.19, h*.8+.05*math.cos((j-2)*.6)), (l+.03, p*.2, .06), B, .014, ton=nu(I, c, .85, 1)) for j in range(5)]; [I.bloc((s*l*.32, -p/2-.006, h*.42), (.045, .012, h*.7), ME, .003, ton=nu(I, 'laiton')) for s in (-1, 1)]
def chat(I, c='#c98a4a'):
    """un chat roulé en boule, qui dort"""
    I.boule((0, 0, .075), (.17, .13, .085), TI, 3, .04, ton=nu(I, c)); I.boule((.13, -.05, .07), (.065, .06, .055), TI, 3, .02, ton=nu(I, c)); [I.ajoute([(.13+s*.03-.018, -.05, .11), (.13+s*.03+.018, -.05, .11), (.13+s*.036, -.05, .152), (.13+s*.03, -.03, .11)], [[0, 1, 2], [1, 3, 2], [3, 0, 2]], TI, nu(I, c)) for s in (-1, 1)]; I.tube([(-.16, -.03, .05), (-.12, -.13, .04), (.0, -.165, .035), (.1, -.14, .035)], [.026, .024, .02, .014], TI, nu(I, c, .8, .9), 9, 3); [I.boule((x, 0, .1), (.012, .11, .062), TI, 2, ton=nu(I, c, .6, .7)) for x in (-.09, -.03, .03)]
def etabli_peintre(I, l=3.3, p=.6, h=.78):
    """un long établi peint, taché de toutes les couleurs, avec une tablette en bas et des tiroirs"""
    k = '#8fa6a0'; O.planche(I, -l/2, l/2, -p/2, p/2, h, .05, 'clair', 4); [I.poutre((x, y, .001), (x+u(I, .015), y, h-.05), .07, .07, B, .016, ton=nu(I, k)) for x in (-l/2+.08, -l/6, l/6, l/2-.08) for y in (-p/2+.06, p/2-.06)]; I.bloc((0, 0, .14), (l-.12, p-.1, .035), B, .01, ton=nu(I, k)); I.bloc((0, -p/2+.05, h-.11), (l-.1, .03, .13), B, .01, ton=nu(I, k))
    for i in range(6): x = -l/2+.12+(i+.5)*(l-.24)/6; I.bloc((x, -p/2+.028, h-.11), ((l-.24)/6-.03, .02, .1), B, .008, ton=nu(I, ('#efe3cf', '#c98a7a', '#b7a3c6')[i % 3])); I.boule((x, -p/2+.008, h-.11), .014, ME, 1, ton=C['laiton'])
    for i in range(34): I.boule((u(I, l*.48), u(I, p*.45), h), (I.r.uniform(.008, .03), I.r.uniform(.008, .026), .0025), MA, 1, .2, ton=nu(I, I.r.choice(('rouge_', 'souci', 'jaune', 'embleu', 'lavande', 'emvert', 'camo'))))
def pot_pinceaux(I, n=7, c='embrun'): O.pot(I, .05, .12, c, None, False); [(I.tube([(math.cos(a)*.02, math.sin(a)*.02, .04), (math.cos(a)*.06, math.sin(a)*.06, .25+.045*(i % 3))], .0045+.002*(i % 2), B, nu(I, ('miel', 'rouge', 'vert')[i % 3]), 6), I.tour([(.008, 0), (.013+.006*(i % 2), .025), (.004, .06)], 9, TI, (math.cos(a)*.061, math.sin(a)*.061, .25+.045*(i % 3)), ton=nu(I, ('rouge_', 'jaune', 'emvert', 'lavande', 'brun', 'embleu')[i % 6]))) for i, a in enumerate([k/n*tau for k in range(n)])]
def palette(I, r=.15):
    n = 22; I.ajoute([(math.cos(i/n*tau)*r*(1.25 if math.cos(i/n*tau) < 0 else 1.05)*(1-.22*max(0, math.cos(i/n*tau-.6))**8), math.sin(i/n*tau)*r, z) for z in (.002, .014) for i in range(n)], [list(range(n))[::-1], [n+i for i in range(n)]]+[[i, (i+1) % n, n+(i+1) % n, n+i] for i in range(n)], B, nu(I, 'miel')); I.boule((r*.6, -r*.1, .0142), (.017, .021, .0015), MA, 1, ton=C['noir']); [I.boule((math.cos(1.2+i*.52)*r*.78, math.sin(1.2+i*.52)*r*.68, .017), (.021, .019, .01), EM, 2, .18, ton=nu(I, c)) for i, c in enumerate(('rouge_', 'souci', 'jaune', 'emvert', 'embleu', 'lavande', 'camo', 'brun'))]; I.tube([(-.05, -.02, .024), (.2, .06, .022)], .0045, B, nu(I, 'rouge'), 6)
def molette(I):
    """la plaque de marbre et la molette de verre pour broyer la couleur à l'huile"""
    I.bloc((0, 0, .013), (.34, .28, .024), P, .006, ton=nu(I, 'creme')); I.boule((-.03, .01, .027), (.1, .075, .004), EM, 2, .2, ton=nu(I, 'embleu')); I.tour([(.034, .03), (.032, .045), (.016, .07), (.026, .1), (.003, .115)], 14, VE, (.03, .02, 0), ton=C['verre']); I.bloc((.1, -.07, .03), (.11, .03, .004), ME, .001, (0, 0, .5), ton=C['fer'])
def chiffon(I): [I.nappe(lambda a, b, k=k: ((a-.5)*.2, (b-.5)*.17, .012+.022*k+.02*math.sin(a*9+k)*math.sin(b*8+k*2)), 12, 10, TI, lambda a, b, k=k: C[('rouge_', 'jaune', 'embleu')[k]] if (int(a*12)*3+int(b*10)*5+k) % 11 == 0 else C['creme']) for k in range(2)]
def bocal_couleur(I, r=.05, h=.16, c='rouge_'): I.tour([(r*.88, .001), (r, .01), (r, h*.76), (r*.8, h*.86), (r*.8, h*.92)], 16, VE, ton=C['verre']); I.tour([(r*.86, .008), (r*.92, .018), (r*.92, h*.68), (r*.3, h*.74), (.003, h*.75)], 14, MA, ton=nu(I, c, .95, 1.1)); I.tour([(r*.86, 0), (r*.88, .028), (r*.7, .036), (.003, .038)], 14, B, (0, 0, h*.88), ton=nu(I, 'liege'))
def caisse_couleurs(I): caissette(I, .4, .3, .13, False); [I.tour([(.03, .001), (.034, .01), (.034, .1), (.02, .12), (.02, .135), (.003, .137)], 12, EM, ((i % 4-1.5)*.088, (i//4-.5)*.12, .02), ton=nu(I, ('rouge_', 'souci', 'jaune', 'emvert', 'embleu', 'lavande', 'camo', 'brun')[i])) for i in range(8)]
def esquisse(I, l=.2, h=.27, k=0): I.bloc((0, -.004, 0), (l, .003, h), PA, .001, ton=nu(I, 'papier', .94, 1)); G = (D.tr(D.tulipe(.05), 0, .02)+D.tr(D.brin(.1), 0, -.12), D.tr(D.oiseau(.06), 0, .03), D.tr(D.fleur(.06, 'lavande', 'souci', 7), 0, .02)+D.trait([(0, -.04), (.01, -.11)], .006, 'feuillef', 3), D.tr(D.papillon(.06), 0, 0))[k % 4]; [I.ajoute([(x, -.0062-.0004*j, z) for x, z in pts], [list(range(len(pts)))], MA, nu(I, c, .95, 1.05)) for j, (pts, c) in enumerate(G)]; I.boule((0, -.008, h*.46), (.008, .006, .008), EM, 1, ton=C['rouge_'])
def drap_tache(I, l=1.7, L=1.5):
    """le drap de lin sous le chevalet, avec toutes ses taches"""
    ph = u(I, 6); I.nappe(lambda a, b: ((a-.5)*l*(1+.05*math.sin(b*8+ph)), (b-.5)*L*(1+.05*math.sin(a*7+ph)), .006+.007*(1+math.sin(a*9+b*6+ph)*math.sin(b*11-a*3))), 30, 26, TI, lambda a, b: nu(I, 'camo', .88, .98), tu=l, tv=L); r = I.r
    for i in range(46):
        x, y, q = u(I, l*.42), u(I, L*.42), r.uniform(.012, .06)*(1 if i % 4 else 1.4); a, b = x/l+.5, y/L+.5; n = 9; I.ajoute([(x+math.cos(k/n*tau)*q*r.uniform(.7, 1.15), y+math.sin(k/n*tau)*q*r.uniform(.7, 1.15), .0135+.007*math.sin(a*9+b*6+ph)*math.sin(b*11-a*3)+.0016+i*.00004) for k in range(n)], [list(range(n))], MA, nu(I, r.choice(('rouge_', 'souci', 'jaune', 'emvert', 'embleu', 'lavande', '#c8658a'))))
def toile_finie(I, l, h, D_, f): I.bloc((0, 0, h/2), (l, .03, h), B, .008, ton=nu(I, 'miel')); I.bloc((0, -.017, h/2), (l-.05, .006, h-.05), TI, .001, ton=C[f]); [I.ajoute([(x, -.0208-.0005*(j % 40), z) for x, z in pts], [list(range(len(pts)))], MA, nu(I, c, .95, 1.05)) for j, (pts, c) in enumerate(D_)]
COUR = (('rouge_', 'camo', 'rouge_'), ('lavande', 'camo', 'jaune'), ('souci', 'jaune', 'rouge_'), ('camo', '#c8658a', 'camo'), ('embleu', 'camo', 'lavande'))
def couronne(I, r=.13, k=0):
    """une couronne de fleurs fraîches, posée à plat"""
    n = 26; I.tube([(math.cos(i/18*tau)*r, math.sin(i/18*tau)*r, .02) for i in range(18)], .008, B, nu(I, 'feuillef', .7, .9), 6, 0, True); F = COUR[k % 5]
    for i in range(n): a = i/n*tau; p = (math.cos(a)*r, math.sin(a)*r, .024); [O.feuille(I, p, (math.cos(a+s*1.2), math.sin(a+s*1.2), u(I, .5)), .05, .022, ('sauge', 'feuillef')[i % 2]) for s in (-1, 1)]; O.fleur(I, (math.cos(a)*r*(1+.06*(-1)**i), math.sin(a)*r*(1+.06*(-1)**i), .036), I.r.uniform(.019, .03), F[i % 3], 8, (math.cos(a)*.5, math.sin(a)*.5, 1)) if i % 2 or i % 3 == 0 else None
def couronne_murale(I, r=.16, k=0):
    """une couronne accrochée au mur, avec ses rubans"""
    with I.dans(T((0, -.02, 0)) @ R(math.pi/2, 4, 'X')): couronne(I, r, k)
    [I.nappe(lambda a, b, s=s: (s*(.02+.05*b+.012*math.sin(b*8))+(a-.5)*.028, -.03-.01*math.sin(b*7), -r-.02-b*(.2+.03*s)), 2, 10, TI, C[COUR[k % 5][0]]) for s in (-1, 1)]; I.boule((0, -.045, -r), (.03, .016, .02), TI, 1, ton=C[COUR[k % 5][0]])
def tete_couronne(I, k=0):
    """une tête de bois tourné, pour essayer la taille, coiffée d'une couronne"""
    I.tour([(.075, .001), (.08, .015), (.03, .03), (.028, .09), (.06, .12), (.085, .19), (.08, .26), (.045, .305), (.003, .315)], 18, B, ton=nu(I, 'clair'))
    with I.dans(T((0, 0, .235)) @ R(.16, 4, 'X')): couronne(I, .092, k)
def rubans(I):
    """les bobines de rubans sur leur présentoir"""
    I.bloc((0, 0, .012), (.34, .14, .022), B, .006, ton=nu(I, 'chene')); [I.poutre((s*.15, 0, .02), (s*.15, 0, .19), .02, .06, B, .005, ton=nu(I, 'chene')) for s in (-1, 1)]; I.rond((-.17, 0, .15), (.17, 0, .15), .008, .008, 8, B, ton=nu(I, 'miel'))
    for i, c in enumerate(('rouge_', 'lavande', 'souci', 'creme', 'embleu')): x = -.115+.057*i; I.rond((x-.018, 0, .15), (x+.018, 0, .15), .05, .05, 16, TI, ton=nu(I, c)); [I.rond((x+s*.02-.002, 0, .15), (x+s*.02+.002, 0, .15), .058, .058, 16, B, ton=nu(I, 'clair')) for s in (-1, 1)]; I.nappe(lambda a, b, x=x: (x+(a-.5)*.03+.01*math.sin(b*6), -.052-.03*b-.01*math.sin(b*9), .15-b*.143), 2, 9, TI, C[c])
def seau_fleurs(I, r=.14, c='rouge_'):
    """un seau d'eau plein de fleurs fraîches coupées"""
    O.seau(I, r, r*1.75, True); h = r*1.7
    for i in range(30): a = i*2.4; q = r*.75*math.sqrt(i/30); t = r*1.5*math.sqrt(i/30); z = h+I.r.uniform(.12, .3)*(1.25-.5*i/30); I.tube([(math.cos(a)*q*.4, math.sin(a)*q*.4, h*.5), (math.cos(a)*q, math.sin(a)*q, h), (math.cos(a)*t, math.sin(a)*t, z)], .003, MA, nu(I, 'feuillef'), 4, 1); O.fleur(I, (math.cos(a)*t, math.sin(a)*t, z), I.r.uniform(.028, .045), c if i % 4 else 'camo' if c != 'camo' else 'jaune', 8, (math.cos(a)*.7, math.sin(a)*.7, 1)); [O.feuille(I, (math.cos(a)*(q+t)/2, math.sin(a)*(q+t)/2, (h+z)/2), (u(I, 1), u(I, 1), .4), .07, .028, 'sauge' if i % 2 else 'feuillef') for _ in range(2)]
def coffre_tissus(I, l=1.2, p=.52, h=.52):
    """le grand coffre ouvert : des tissus teints, des rubans, un châle qui déborde"""
    c = '#b8674a'; I.bloc((0, -p/2+.015, h/2), (l, .03, h), B, .012, ton=nu(I, c)); I.bloc((0, p/2-.015, h/2), (l, .03, h), B, .012, ton=nu(I, c)); [I.bloc((s*(l/2-.015), 0, h/2), (.03, p, h), B, .012, ton=nu(I, c)) for s in (-1, 1)]; I.bloc((0, 0, .05), (l-.04, p-.04, .05), B, .01, ton=nu(I, c, .6, .7)); [I.bloc((s*l*.33, -p/2-.006, h/2), (.05, .014, h-.02), ME, .003, ton=nu(I, 'laiton', .8, 1)) for s in (-1, 1)]
    with I.dans(T((0, p/2, h)) @ R(-1.22, 4, 'X')): I.bloc((0, -p/2, .02), (l+.03, p, .045), B, .014, ton=nu(I, c, .85, 1)); [I.bloc((s*l*.33, -p/2, .046), (.05, p-.02, .01), ME, .003, ton=nu(I, 'laiton', .8, 1)) for s in (-1, 1)]
    T_ = ('lavande', 'camo', 'souci', 'sauge', 'rouge_', 'embleu', '#c8658a', 'jaune')
    for i in range(4):
        for j in range(3): x = -l/2+.17+i*(l-.34)/3; I.bloc((x+u(I, .01), .01, .3+.06*j+.02*(i % 2)), ((l-.2)/4-.012, p-.12, .056), TI, .024, ton=nu(I, mel(T_[(i*3+j) % 8], 'creme', .15)))
    ph = u(I, 4); I.nappe(lambda a, b: (.12+(a-.5)*.42, .1-b*.42 if b < .75 else .1-.315-.05-.02*math.sin(a*14+ph), h+.03+.02*math.sin(a*12+ph) if b < .75 else h+.03-(b-.75)*1.25), 20, 20, TI, lambda a, b: C['rouge_'] if (int(a*20)//3+int(b*20)//3) % 2 else mel('camo', 'souci', .2), tu=.42, tv=.7); [I.tube([(.12-.2+.034*i, .1-.315-.055, h+.03-.31), (.12-.2+.034*i, .1-.315-.06, h+.03-.37)], .004, TI, C['camo'], 4) for i in range(13)]
def gradins_fleurs(I, l=1.8, p=.54):
    """trois marches peintes, couvertes de pots tous différents"""
    for k in range(3): z = .2+.24*k; y = -p/2+.09+.18*k; I.bloc((0, y, z), (l, .19, .03), B, .01, ton=nu(I, '#efe3cf')); I.bloc((0, y-.08, z-.05), (l-.04, .02, .07), B, .006, ton=nu(I, '#b7a3c6'))
    [I.poutre((s*(l/2-.06), -p/2+.05+.18*k, .001), (s*(l/2-.06), -p/2+.05+.18*k, .19+.24*k), .045, .045, B, .01, ton=nu(I, '#efe3cf')) for s in (-1, 1) for k in range(3)]; r = I.r; FL = ('rouge_', 'lavande', 'souci', 'camo', 'embleu', 'jaune', '#c8658a')
    for k in range(3):
        n = (7, 6, 5)[k]
        for i in range(n): rr = r.uniform(.058, .078); x = -l/2+.12+(l-.24)*(i+.5)/n; pose(I, O.pot_plante, x, -p/2+.09+.18*k, .216+.24*k, rr, rr*r.uniform(1.3, 1.8), r.choice(('terre', 'embrun', 'gres', 'emvert', 'creme', 'embleu')), r.choice(('feuille', 'sauge', 'feuillef')), FL[(i*3+k*2) % 7], r.uniform(.8, 1.05))
def chambre(U, b, I):
    I.T = Matrix.Identity(4); r = I.r; S = Salle(I, b, U); w, d, H = b['wi'], b['dsi'], b['H2']; S.w, S.d, S.H = w, d, H; X, Y = w/2, d/2; z0 = U.z; ivoire = '#efe3cf'
    U.b = [q for q in U.b]; U.zones = [rect(3.24, X, 2.4, Y)]; U.cibles = [(3.7, 2.6), (.4, -.2), (-1.5, 1.05), (1.3, -2.7), (-2.6, -1.5)]
    murs(S, '#ecd3b8', 0, True, (), {'v':'#cdbbd6', 'g':'#ecd3b8', 'a':'#dfe0bd', 'd':'#ecd3b8'}, '#8fa27c', .78)
    plinthes(S, ivoire, .16)
    # ---- le plafond : un lambris bleu ciel, des solives ivoire et lavande, des rinceaux
    with I.obj('#plafond de la chambre'):
        q = 22
        for i in range(q):
            x = -X
            while x < X-.01: l_ = min(r.uniform(1.6, 3.1), X-x); l_ = X-x if X-x-l_ < .5 else l_; I.bloc((x+l_/2, -Y+(i+.5)*2*Y/q, z0+H-.05), (l_, 2*Y/q+.004, .024), B, .005, ton=nu(I, '#b9cfd2', .92, 1.06), main=.35); x += l_
    with I.dans(T((0, 0, z0))):
        with I.obj('#solives peintes'): [O.poutre_tordue(I, (x, -Y-.02, H-.14), (x, Y+.02, H-.14), .13, .14, ('#efe3cf', '#b7a3c6', '#efe3cf', '#a9b88e')[i % 4], .55, noeuds=False) for i, x in enumerate([-X+.09+(w-.18)*i/8 for i in range(9)])]
        with I.obj('#poutre peinte'): [O.poutre_tordue(I, (-X, y, H-.31), (X, y, H-.31), .22, .22, '#d8b98c', .7, noeuds=False) for y in (-1.5, 1.35)]
    pin = D.Pinceau(I); pp = D.Pinceau(I, ('#poutre peinte',)); ps = D.Pinceau(I, ('#solives peintes',)); pl = D.Pinceau(I, ('#plafond de la chambre',)); sol = D.Pinceau(I, None)
    for y in (-1.5, 1.35): D.poutre_peinte(S, pp, y, -X+.1, X-.1, z0+H-.31, D.rinceau, .15, ('rouge_', 'souci', 'embleu'), pas=.36)
    for i in range(9): x = -X+.09+(w-.18)*i/8; D.sous_poutre(S, ps, x, -Y+.2, x, Y-.2, z0+H-.14, [D.fleur(.038, 'rouge_', 'jaune', 6), D.petale(-.05, 0, .1, .035, 0, 'feuillef'), D.fleur(.034, 'embleu', 'souci', 5), D.petale(-.05, 0, .1, .035, 0, 'feuillef')], .17)
    for i in range(8):        # entre les solives : des hirondelles, des étoiles et des pâquerettes
        x = -X+.09+(w-.18)*(i+.5)/8
        for y in (-3.4, -2.5, -.6, .4, 2.2, 3.3): pl(T((x+u(I, .12), y+u(I, .2), z0+H-.06)) @ R(r.uniform(-.6, .6), 4, 'Z') @ R(-math.pi/2, 4, 'X'), r.choice((D.oiseau(.1, 'embleu'), D.fleur(.09, 'camo', 'jaune', 11, 0, .34), D.etoile(.07, 'jaune', 8), D.fleur(.07, 'lavande', 'souci', 6), D.papillon(.08, 'rouge_', 'souci'))), portee=.3)
    # ---- le sol : le plancher peint au pochoir, une bordure et des semis de fleurs
    P0 = lambda x, y, a=0: T((x, y, z0+.02)) @ R(a, 4, 'Z') @ R(-math.pi/2, 4, 'X'); vide = lambda x, y: x > .1 and y > 2.55
    for i in range(int(w/.42)+1):
        for j in range(int(2*Y/.42)+1):
            x, y = -X+.24+i*.42, -Y+.24+j*.42
            if x > X-.1 or y > Y-.1 or vide(x, y): continue
            bord = min(x+X, X-x, y+Y, Y-y) < .3; sol(P0(x, y, 0 if (i+j) % 2 else math.pi/4), (D.losange(.34, .34, '#8fa27c')+D.tr(D.fleur(.1, 'camo', 'souci', 6), 0, 0)) if bord else (D.fleur(.075, 'camo', 'jaune', 8, 0, .45) if (i+j) % 2 else D.losange(.13, .13, '#b7a3c6')+D.losange(.06, .06, 'camo')), .2, .12, fond='chene')
    # ---- les murs : le jardin peint, les filets, les grands bouquets
    for nom in 'avgd': D.frise(S, pin, nom, .8, D.jardin, .5, .15); D.frise(S, pin, nom, .775, D.filet, 0, .032, 'camo', partout=True); D.frise(S, pin, nom, .735, D.filet, 0, .012, 'souci', partout=True); D.frise(S, pin, nom, .4, lambda I, L: sum((D.tr(D.tulipe(.07, 'camo', 'souci') if k % 2 else D.losange(.05, .12, '#6d8360'), (k+.5)*.24, 0) for k in range(int(L/.24))), []), partout=True)
    D.frise(S, pin, 'v', 2.12, D.rinceau, .2, ('camo', 'rouge_', 'souci'), x0=-X+.2, x1=.4); D.peint(S, pin, 'g', 1.62, .92, D.grand_bouquet(1.35, .95, ('rouge_', 'creme'), ('lavande', 'souci', 'embleu', 'camo', 'rouge_')))
    # ---- LE LIT, au fond à gauche, sous les roses
    bx = -2.35; S.sol(lit_fleuri, bx, Y-1.1, 0, 1.62, 2.12, 2.2, 1.5, 2.0, 2.08, nom='lit a colonnes'); S.lum.append(((bx, Y-1.3, 1.75), 5, (1, .72, .5)))
    for sx in (-1, 1):
        with I.dans(T((bx+sx*.75, Y-2.1, z0))), I.obj('rosier du lit'): D.grimpante(I, [(sx*.02+.095*math.cos(k*1.25), .095*math.sin(k*1.25), .1+.13*k) for k in range(16)], ('rouge_', 'camo'), .9)
    with I.dans(T((bx, Y-2.16, z0+2.12))), I.obj('guirlande du lit'): D.guirlande(I, (-.8, -.04, .03), (0, -.04, .05), .1); D.guirlande(I, (0, -.04, .05), (.8, -.04, .03), .1)
    hc = S.sol(O.tabouret_u, -3.72, Y-.42, 0, .44, .44, .55, .2, .54, nom='chevet'); S(O.bougie, -3.8, Y-.38, hc if hc else .545, 0, .12, .02) if False else None
    ht = S.sol(O.table_u, -1.16, Y-.36, 0, .56, .5, .6, .52, .46, .6, nom='table de nuit'); [S(f, -1.12+x, Y-.36+y, ht+.004, a, *k) for f, x, y, a, *k in ((O.pile_livres, .1, .05, 20, 3), (O.lampe, -.13, -.02, 0), (D.pigment, .14, -.14, 0, 'lavande', .04))]
    S.lum.append(((-1.2, Y-.5, 1.15), 8, (1, .7, .4))); S.sol(O.sabots, -1.15, Y-1.05, 200, .3, .3, .12, nom='pantoufles')
    # ---- LE COIN LECTURE, contre le conduit tiède de la cheminée
    S.sol(fauteuil, -2.72, .12, 90, .8, .8, 1.1, 'rouge_', 'camo', nom='fauteuil'); S.sol(pouf, -1.92, .5, 0, .56, .56, .33, nom='pouf'); hg = S.sol(O.table_u, -2.95, -.75, 0, .58, .58, .56, .56, .56, .55, rond=True, nom='gueridon'); [S(f, -2.95+x, -.75+y, hg+.004, a, *k) for f, x, y, a, *k in ((O.theiere, -.08, .08, 30, '#7d9ab0' if False else 'laiton', .07), (O.chope, .13, -.04, 40, 'creme', 'embleu', .036, .07), (O.livre_ouvert, -.05, -.15, 12, .24, .17, 'papier', O.lignes))]
    S(O.lanterne, -2.75, -.1, H-.38, 0, .32, .1, .12); S.lum.append(((-2.6, -.1, H-.78), 20, (1, .72, .42)))
    etageres(S, -X+.03, 2.42, 90, .72, 1.95, .26, (['livres'], ['livres'], ['plantes'], ['livres'], ['cruches']), None, 'gris', 'clair', 1)
    m = mur_de(S, 'g')['M']; S.sol(O.panier, -3.88, 1.42, 0, .4, .4, .3, .18, .22, False, 'miel', nom='panier a laine')
    with I.dans(T((-3.88, 1.42, z0+.2))), I.obj('pelotes'): [I.boule((math.cos(i*2.4)*.09, math.sin(i*2.4)*.09, .02+.03*(i % 2)), .055, TI, 2, .06, ton=nu(I, ('rouge_', 'souci', 'lavande', 'camo', 'embleu')[i % 5])) for i in range(7)]
    # ---- LA BANQUETTE sous les fenêtres de devant, pleine de coussins, des livres dessous
    bl = 3.55; xb = -2.2; S.sol(lambda I: (I.bloc((0, 0, .4), (bl, .5, .05), B, .016, ton=nu(I, ivoire)), [I.bloc((-bl/2+.03+(bl-.06)*i/5, 0, .19), (.045, .46, .38), B, .012, ton=nu(I, ivoire)) for i in range(6)], I.bloc((0, 0, .03), (bl, .46, .05), B, .01, ton=nu(I, ivoire)), I.bloc((0, 0, .47), (bl-.04, .47, .1), TI, .04, ton=mel('lavande', 'creme', .35))), xb, -Y+.3, 0, bl, .5, .5, nom='banquette')
    for i in range(5):
        xx = xb-bl/2+.03+(bl-.06)*(i+.5)/5
        with I.dans(T((xx, -Y+.24, z0+.056)) @ R(math.pi, 4, 'Z')), I.obj('dans la banquette'): (O.rang_livres(I, .56, .27, .2) if i in (0, 3) else [pose(I, linge_plie, 0, .02, 0, k) for k in (i,)] if i in (1, 4) else O.panier(I, .16, .2, False, 'miel'))
    for i, (x, c, a) in enumerate(((-3.75, 'rouge_', .3), (-3.4, 'camo', -.15), (-2.95, 'souci', .1), (-1.6, 'embleu', -.2), (-1.2, 'camo', .25), (-.72, 'rouge_', .1), (-2.3, 'sauge', .05))):
        with I.dans(T((x, -Y+.38, z0+.53)) @ R(math.pi+a*.5, 4, 'Z') @ R(1.12, 4, 'X') @ T((0, .16, -.05))), I.obj('coussin'): O.coussin(I, .36, .34, .13, mel(c, 'creme', .15))
    S(O.chat if hasattr(O, 'chat') else pouf, -2.0, -Y+.3, .525, 0) if False else None
    # ---- les fenêtres : rideaux de lin, jardinières et rosiers qui grimpent autour
    for nom, x in (('a', -3.37), ('a', -1.12), ('a', 1.12), ('a', 3.37), ('g', -2.63), ('d', -2.2), ('d', 2.2)):
        mural(S, nom, x, 1.98, voilage, .82, 1.1, y=-.075)
        m = mur_de(S, nom)['M'] @ T((-x if nom in 'ad' else x, -.085, z0))
        if (nom, x) in (('a', -1.12), ('a', 3.37), ('d', 2.2), ('g', -2.63)):
            with I.dans(m), I.obj('rosier grimpant'): s_ = -1 if nom == 'd' or x > 2 else r.choice((-1, 1)); D.grimpante(I, [(s_*.66, .0, .5 if x < 2 else .98), (s_*.72, -.03, 1.0 if x < 2 else 1.2), (s_*.66, -.02, 1.45), (s_*.7, -.03, 1.95), (s_*.5, -.05, 2.13), (0, -.04, 2.17), (-s_*.45, -.05, 2.13), (-s_*.66, -.03, 1.95), (-s_*.7, -.03, 1.6)], ('rouge_', 'camo') if x < 0 else ('lavande', 'camo'), 1.1)
    # ---- L'ATELIER DE PEINTURE : l'établi du peintre d'un bout à l'autre, sous les fenêtres de droite
    xe, le = 2.33, 3.3; he = S.sol(etabli_peintre, xe, -Y+.33, 180, le, .62, .8, le, nom='etabli du peintre')
    he = .782; teintes = ('rouge_', 'souci', 'jaune', 'emvert', 'embleu', 'lavande', 'brun', 'camo', '#c8658a', '#4f9a94', '#d9783a', '#7a2f52')
    for i, k in enumerate(teintes): S(D.pigment, 1.5+.15*(i % 6), -Y+.2+.17*(i//6), he, 0, k, .058)
    for x, y, f, a, *k in ((.88, .3, D.pinceaux, 0, 9), (1.08, .3, pot_pinceaux, 0, 6, 'embrun'), (1.03, .5, D.pinceaux, 40, 5), (1.3, .46, palette, 30), (2.62, .3, molette, 0), (3.02, .3, pot_pinceaux, 0, 8, 'emvert'), (3.2, .4, palette, -20), (3.62, .3, O.cruche, 160, .07, .19, 'creme', 'embleu'), (3.86, .3, pot_pinceaux, 0, 7, 'creme'), (3.5, .45, O.torchon if False else chiffon, 20), (2.34, .5, O.livre_ouvert, 180, .3, .21, 'papier', O.montagnes if hasattr(O, 'montagnes') else O.lignes)): S(f, x, -Y+y, he, a, *k)
    for i, (x, f, k) in enumerate(((1.0, O.panier, (.17, .2, False, 'miel')), (1.55, D.caisse_bocaux, (4, 2, .055, .17)), (2.1, caisse_couleurs, ()), (2.62, O.pot, (.12, .28, 'gres', 'embleu')), (2.9, O.pot, (.1, .22, 'embrun', None)), (3.65, caisse_couleurs, ()))): S(f, x, -Y+.34, .165, 0, *k)
    with I.dans(T((3.2, -Y+.36, z0+.17))), I.obj('rouleaux de toile'): [I.rond((-.2, .0+.085*(i % 3)-.09, .04+.075*(i//3)), (.18, .0+.085*(i % 3)-.09+u(I, .01), .04+.075*(i//3)), .036, .036, 12, TI, ton=nu(I, ('camo', 'creme', 'lin_')[i % 3])) for i in range(6)]
    # entre les fenêtres : l'étagère aux pigments et les esquisses punaisées
    for z, L_ in ((1.36, 6), (1.72, 6)): console(S, 'a', 1.72, 2.6, z, .18, ivoire, 2); etal(S, 'a', 1.75, 2.57, z, [(bocal_couleur, .052, .15+.03*((i*7) % 3)/2, teintes[(i*5+int(z*9)) % 12]) for i in range(L_)], y=-.11)
    for x, z, k in ((-.12, 1.74, 0), (.17, 1.62, 1), (-.08, 1.36, 2), (.2, 1.24, 3)): mural(S, 'a', x, z, esquisse, .2, .27, k, rz=u(I, .09))
    # au milieu : le chevalet, la palette sur son tabouret, le drap taché ; contre le mur, les toiles finies
    S(drap_tache, 2.45, -2.3, .004, 12, 1.7, 1.5); toile = D.tr(D.grand_bouquet(.7, .5), 0, .04); S.sol(chevalet, 2.6, -2.45, 205, .8, .75, 1.8, toile, dy=.18, nom='chevalet'); ts = S.sol(O.tabouret_u, 1.95, -2.05, 0, .38, .38, .5, .19, .5, nom='tabouret'); S(palette, 1.95, -2.05, .505, 60); S.sol(O.tabouret_u, 2.75, -1.55, 0, .38, .38, .5, .18, .46, nom='tabouret')
    for i, (y, l_, h_, D_, f_) in enumerate(((-3.0, .62, .8, D.tr(D.soleil(.22), 0, .4), '#8fb3bd'), (-2.86, .5, .66, D.tr(D.oiseau(.17, 'embleu'), 0, .36)+D.tr(D.brin(.4), -.15, .05, -.5), '#e9d4b4'), (-3.2, .42, .5, D.tr(D.tulipe(.16), 0, .27), '#cdd8c4'))):
        with I.dans(T((X-.16-.07*i, y, z0+.004)) @ R(-math.pi/2, 4, 'Z') @ R(-.13, 4, 'X')), I.obj('toile finie'): toile_finie(I, l_, h_, D_, f_)
    # ---- L'ATELIER DES COURONNES : ses commandes en cours, les fleurs fraîches en seaux, les rubans
    tc = (-1.35, -2.62, 4); hc2 = S.sol(O.table_u, *tc, 1.75, .85, .78, 1.7, .82, .78, nom='table des couronnes')
    for f, x, y, a, *k in ((tete_couronne, -.6, .12, 10, 0), (tete_couronne, .02, .2, -20, 1), (couronne, -.22, -.16, 0, .13, 2), (couronne, .33, -.12, 0, .12, 3), (rubans, .62, .16, 0), (O.bol, .62, -.2, 0, .07, .05, 'creme', 'embleu', 'souci'), (O.bougie, -.72, -.2, 0, .1, .018)): S(f, tc[0]+x, tc[1]+y, hc2+.004, a, *k)
    for x, y, c_, q in ((-2.55, -2.5, 'rouge_', .15), (-2.5, -2.95, 'camo', .13), (-.22, -2.9, 'souci', .14), (-.2, -2.5, 'lavande', .13)): S.sol(seau_fleurs, x, y, 0, 2*q, 2*q, .5, q, c_, nom='seau de fleurs')
    S.sol(O.tabouret_u, -1.3, -1.98, 0, .38, .38, .5, .19, .48, nom='tabouret')
    for y, z, k, q in ((-1.0, 1.75, 0, .16), (-1.42, 1.82, 1, .19), (-1.02, 1.28, 2, .14), (-1.42, 1.3, 3, .15), (-1.72, 1.5, 4, .12)): mural(S, 'g', y, z, couronne_murale, q, k)
    # ---- LE COFFRE AUX TISSUS, au pied du lit ; LES GRADINS DE FLEURS devant la rambarde ; SON BALAI
    S.sol(coffre_tissus, bx, Y-2.62, 0, 1.25, .56, .95, nom='coffre aux tissus'); S.sol(gradins_fleurs, 1.8, 2.42, 0, 1.9, .56, .9, 1.85, dy=0, nom='gradins de fleurs')
    with I.dans(T((-3.3, .86, z0)) @ R(math.pi/2, 4, 'Z')), I.obj('balai d iris'): D.balai_seul(I, 1.42, True)
    # ---- LA COIFFEUSE et l'ARMOIRE PEINTE, sur le mur de droite
    hq = .755; S.sol(coiffeuse, X-.3, -.72, -90, 1.15, .54, .78, nom='coiffeuse'); mural(S, 'd', -.72, 1.42, D.miroir, .24, 'laiton'); S.sol(pouf, X-.92, -.72, 0, .52, .52, .4, .24, .42, ('lavande', 'camo'), nom='pouf de la coiffeuse')
    for f, x, y, *k in ((O.flacon, -.12, -1.13, .034, .13, 'lavande'), (O.flacon, -.2, -1.04, .028, .17, 'rouge_'), (O.flacon, -.1, -.98, .03, .1, 'embleu'), (O.bougie, -.14, -.32, .13, .018), (D.pigment, -.3, -.42, 'rouge_', .035), (O.bol, -.33, -.62, .05, .035, 'creme', 'embleu'), (O.pot, -.13, -.5, .045, .12, 'creme', 'emvert', False)): S(f, X+x-.05, y, hq, 0, *k)
    S(O.bouquet, X-.18, -.5, hq+.11, 0, 'lavande', .22, 12, .07); S.lum.append(((X-.5, -.5, 1.25), 7, (1, .72, .45)))
    S.sol(armoire, X-.03, .7, -90, 1.45, .6, 2.1, dy=-.3, nom='armoire'); pa = D.Pinceau(I, ('armoire',)); [pa(T((X-.03-.56-.034, .7+s*.33, z0+z)) @ R(-math.pi/2, 4, 'Z'), D.tr(q, 0, 0), .06, .12, fond='creme') for s in (-1, 1) for z, q in ((.32, D.grand_bouquet(.62, .42, ('rouge_', 'creme'))), (1.13, D.grand_bouquet(.6, .42, ('embleu', 'creme'), ('souci', 'lavande', 'rouge_', 'camo', 'jaune'))))]
    # ---- L'ESCALIER qui arrive : la rambarde fleurie, le paravent
    with I.obj('rambarde fleurie'): D.grimpante(I, [(.38+.24*k, 2.85+.075*math.cos(k*1.7), z0+.965+.08*math.sin(k*1.7)) for k in range(13)], ('lavande', 'camo', 'rouge_'), 1.2, (0, -.55, .8))
    S.sol(paravent, -.42, 2.12, 74, 1.5, .34, 1.75, nom='paravent'); pv = D.Pinceau(I, ('paravent',)); Mp = T((-.42, 2.12, z0)) @ R(math.radians(74), 4, 'Z')
    for i in range(3):
        for face in (0, math.pi): pv(Mp @ T((-3*.52*.47+.52*.47+i*.52*.94, 0, .2)) @ R((1 if i % 2 else -1)*.34+face, 4, 'Z'), D.grand_bouquet(1.35, .42, (('embleu', 'creme'), ('rouge_', 'creme'), ('souci', 'creme'))[i], (('rouge_', 'souci', 'lavande', 'camo', 'embleu'), ('embleu', 'jaune', 'souci', 'camo', 'lavande'), ('lavande', 'rouge_', 'embleu', 'camo', 'souci'))[(i+(face > 0)) % 3]), .06, .1) 
    # ---- les tableaux de fleurs séchées
    for nom, x, z, l, h, k in (('d', -1.24, 1.5, .26, .34, 0), ('d', -.18, 1.62, .28, .36, 1), ('d', -.2, 1.18, .24, .24, 2), ('d', -3.5, 1.6, .5, .62, 1), ('v', -.55, 1.72, .36, .48, 0), ('v', -.55, 1.2, .3, .3, 2), ('g', -3.65, 1.55, .4, .52, 1)): mural(S, nom, x, z, tableau_fleurs, l, h, k, rz=u(I, .03))
    # ---- la balançoire, les robes, le coffre, les plantes suspendues, le goûter sur le tapis, le chat
    S(balancoire, .55, -1.5, H-.42, 0, 1.6); U.bloque(rect(.15, .95, -1.7, -1.3), 0, 2, 'balancoire'); S.sol(robes, -.3, 3.5, 74, 1.1, .5, 1.65, nom='robes')
    hc = S.sol(coffre_peint, .22, -Y+.27, 180, .76, .46, .52, .7, nom='coffre peint'); D.Pinceau(I, ('coffre peint',))(T((.22, -Y+.27+.21, z0+.2)) @ R(math.pi, 4, 'Z'), D.rinceau(I, .5, .16, ('camo', 'rouge_', 'jaune'), 'creme', .25) if False else D.tr(D.fleur(.09, 'camo', 'souci', 8), 0, 0)+D.tr(D.brin(.2, 'creme'), .05, 0, -1.4)+D.tr(D.brin(.2, 'creme'), -.05, 0, 1.4), .06, .15)
    S(O.pot, .06, -Y+.24, .505, 0, .075, .2, 'creme', 'embleu', False); S(O.bouquet, -.12, -Y+.24, .66, 0, 'souci', .3, 18, .12) if False else S(O.bouquet, .06, -Y+.24, .66, 0, 'lavande', .3, 18, .11); S(O.pile_livres, .36, -Y+.26, .505, 12, 3)
    for x, y, L_, q, cc, fl in ((3.55, -1.95, .4, .11, 'embrun', 'lavande'), (-3.62, -1.95, .36, .12, 'terre', 'rouge_'), (-.95, 3.55, .3, .1, 'gres', None), (3.75, 1.95, .34, .1, 'terre', 'souci')): S(plante_suspendue, x, y, H-.19, 0, L_, q, cc, fl)
    S(O.coussin, .02, .7, .018, 20, .52, .48, .2, mel('lavande', 'creme', .1)); S(O.coussin, 1.28, .42, .018, -35, .52, .48, .2, mel('souci', 'creme', .15)); S(O.coussin, .72, -.66, .018, 60, .48, .46, .19, mel('sauge', 'creme', .1)); S(O.plateau, .62, .1, .02, 15) if False else None; S.sol(O.table_u, .62, .12, 0, .62, .62, .3, .6, .6, .27, rond=True, nom='table basse')
    for f, x, y, *k in ((O.theiere, .5, .2, 'laiton', .075), (O.chope, .74, .22, 'creme', 'rouge_', .034, .065), (O.chope, .7, -.02, 'creme', 'embleu', .034, .065), (O.assiette, .53, .0, .09, 'creme', 'rouge_')): S(f, x, y, .278, 30, *k)
    S(chat, -1.95, .5, .335, 40); S(chat, bx+.3, Y-1.55, .68, 160, '#d8d2c4')
    # ---- les tapis, et ce qui pend
    S(D.tapis_rond, .55, .1, .004, 0, 1.3, ('lavande', 'camo', 'rouge_', 'camo', 'souci', 'sauge')); S(D.tapis_tisse, -1.02, 1.62, .004, 90, .7, 1.1, 'fleurs', ('sauge', 'rouge_', 'creme', 'jaune')) if False else S(D.peau, -1.12, 2.62, .004, 0, 1.15, .72, 'creme', 'racine'); S(D.tapis_tisse, 2.35, -1.62, .004, 90, .62, 1.0, 'rayures', ('lavande', 'camo', 'rouge_', 'souci')) if False else None
    for x, y, c, q in ((.5, .1, 'rouge_', .15), (2.3, -2.4, 'souci', .13), (-.9, -2.9, 'lavande', .13), (3.0, 1.75, 'souci', .12), (-.2, -1.0, 'camo', .11)): S(lampion, x, y, H-.17, 0, c, q); S.lum.append(((x, y, H-.75), 14, (1, .74, .48)))
    S(D.mobile, 1.55, .95, H-.18, 20, .5); S(D.mobile, -1.4, -.9, H-.18, 60, .42)
    for a_, b_ in (((-X+.2, -1.74, H-.38), (-1.4, -1.74, H-.38)), ((-1.4, -1.74, H-.38), (1.4, -1.74, H-.38)), ((1.4, -1.74, H-.38), (X-.2, -1.74, H-.38))):
        with I.dans(T((0, 0, z0))), I.obj('guirlande'): D.guirlande(I, a_, b_, .13)
    with I.dans(T((0, 0, z0))), I.obj('fanions'): D.fanions(I, (-1.4, 1.12, H-.38), (1.2, 1.12, H-.38), 11, .15, ('lavande', 'camo', 'rouge_', 'souci', 'sauge'), .15, .17); D.fanions(I, (1.2, 1.12, H-.38), (X-.7, 1.12, H-.38), 9, .13, ('souci', 'camo', 'lavande', 'embleu', 'rouge_'), .15, .17)
    S.fini(); return S.lum
def linge_plie(I, k=0): [(I.bloc((u(I, .008), 0, .025+.05*i), (.44, .3, .046), TI, .018, ton=nu(I, mel(('camo', 'lavande', 'rouge_', 'sauge', 'souci')[(i+k) % 5], 'creme', .2)))) for i in range(5)]
