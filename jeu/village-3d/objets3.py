"""Des objets d'époque, faits au village : pour remplacer tout ce qui sortait du temps (coucous, échecs, cirque, sacs à main, ballons…)."""
import math
from mathutils import Matrix, Vector, noise
import objets as O, deco as D, visages as V_
from objets import C, nu, mel, u, B, P, EN, CU, TI, OS, ME, PA, MA, EM, CI, VE, FE, LI
T, R, tau = Matrix.Translation, Matrix.Rotation, math.tau
def ns(x, y=0, z=0): return noise.noise(Vector((x, y, z)))
def pose(I, f, x, y, z, *a, rz=0, **k):
    with I.dans(T((x, y, z)) @ R(rz, 4, 'Z')): f(I, *a, **k)
# ---------------------------------------------------------------- compter les heures
def sablier(I, h=.24):
    r = h*.26; [I.tour([(r*1.25, 0), (r*1.3, .008), (r*1.2, .02), (.002, .021)], 14, B, (0, 0, z), ton=nu(I, '#7a5a3d'), irr=.02) for z in (0, h-.02)]; [I.rond((math.cos(a)*r*1.08, math.sin(a)*r*1.08, .015), (math.cos(a)*r*1.08, math.sin(a)*r*1.08, h-.012), .007, .007, 7, B, ton=nu(I, '#8f6d49')) for a in (.5, 2.6, 4.7)]
    m = h/2; I.tour([(.002, .022), (r*.72, .03), (r*.85, h*.2), (r*.5, h*.4), (r*.09, m), (r*.5, h*.6), (r*.85, h*.8), (r*.72, h-.03), (.002, h-.022)], 14, VE, ton=C['verre']); I.tour([(.002, .026), (r*.7, .03), (r*.6, h*.16), (.004, h*.27)], 12, MA, ton=nu(I, '#cbb07a')); I.tour([(r*.08, m+.004), (r*.55, h*.64), (.003, h*.66)], 12, MA, ton=nu(I, '#cbb07a'))
def bougie_heures(I, h=.3, k=6):
    """une grosse bougie marquée d'encoches : une encoche, une heure"""
    r = .034; I.tour([(.085, 0), (.09, .012), (.05, .02), (.002, .02)], 14, B, ton=nu(I, '#6f5238'), irr=.03); I.tour([(r, .018), (r*.96, h), (r*.7, h+.006), (.003, h-.006)], 14, CI, ton=nu(I, '#d8c08a')); [I.tube([(math.cos(a)*r*1.01, math.sin(a)*r*1.01, .05+(h-.07)*i/k) for a in [q/14*tau for q in range(14)]], .0028, CI, nu(I, '#7a5230'), 4, 0, True) for i in range(k)]; O.flamme(I, (0, 0, h+.01), .034)
def planche_heures(I, n=3):
    """trois bougies à encoches, plus ou moins brûlées, sur leur planche"""
    I.bloc((0, -.1, -.02), (.12*n+.1, .19, .034), B, .012, ton=nu(I, '#6f5238')); [I.poutre((s*.05*n, -.02, -.17), (s*.05*n, -.15, -.035), .034, .034, B, .009, ton=nu(I, '#6f5238')) for s in (-1, 1)]; [pose(I, bougie_heures, (i-(n-1)/2)*.13, -.1, 0, .1+.09*((i*2+1) % 3), 6) for i in range(n)]
def batons(I, l=.24, h=.42):
    """les bâtons à encoches : un par semaine, liés ensemble"""
    n = max(3, int(l/.04)); I.rond((-l/2, -.03, h*.4), (l/2, -.03, h*.4), .011, .009, 7, B, ton=nu(I, '#7a5a3d'))
    for i in range(n):
        x = -l/2+l*(i+.5)/n; e = h*I.r.uniform(.55, .85); c = nu(I, I.r.choice(('#a98a62', '#8f6d49', '#c2a273'))); I.tube([(x, -.035, h*.37), (x+u(I, .005), -.04, h*.37-e)], [.011, .009], B, c, 6); I.tube([(x, -.03, h*.4+.012), (x, -.05, h*.36)], .003, TI, nu(I, '#8f7a58'), 4); [I.bloc((x, -.047, h*.33-e*q/8), (.014, .005, .005), MA, .001, ton=C['#3b2a1d']) for q in range(1, I.r.randint(3, 8))]
def clepsydre(I, h=1.7):
    """l'horloge à eau : l'eau goutte d'un pot dans l'autre ; quand le dernier est plein, il est midi"""
    [O.poutre_tordue(I, (s*.24, -.06, 0), (s*.2, -.04, h), .07, .07, '#6a4d35', .7, 6, False) for s in (-1, 1)]; [I.bloc((0, -.06, z), (.5, .06, .05), B, .012, ton=nu(I, '#6a4d35')) for z in (.12, h-.06)]
    for i, (z, r, c) in enumerate(((h*.74, .13, '#9c6a48'), (h*.46, .125, '#a88a62'), (h*.16, .15, '#7a4f34'))):
        I.bloc((0, -.15, z-.02), (.44, .24, .036), B, .012, ton=nu(I, '#7a5a3d')); I.tour([(r*.6, .001), (r*.98, r*.7), (r*1.02, r*1.2), (r*.8, r*1.65), (r*.86, r*1.75), (r*.76, r*1.76), (r*.7, r*1.6), (.003, r*1.5)], 18, EM, (0, -.15, z), ton=nu(I, c), irr=.02); I.rond((0, -.15-r*.9, z+r*.3), (0, -.15-r*1.25, z+r*.26), .013, .01, 7, B, ton=nu(I, '#a98a62')) if i < 2 else [I.bloc((r*.3, -.15-r*1.0, z+r*.4+.035*j), (.05, .012, .005), MA, .001, ton=C['#e2d2b0']) for j in range(5)]
def perchoir(I, h=1.05):
    """le coq dort dedans : c'est lui, le réveil"""
    import ferme_betes as FB
    I.bloc((0, 0, .03), (.34, .34, .05), B, .015, ton=nu(I, '#6a4d35')); O.poutre_tordue(I, (0, 0, .04), (.02, .01, h), .07, .07, '#7a5a3d', 1, 6, False); I.tube([(-.24, .01, h), (.24, .0, h+.01)], .022, B, nu(I, '#8f6d49'), 8, 0); pose(I, FB.poule, 0, 0, h+.02, '#8a4a2c', .95); [I.boule((u(I, .12), u(I, .12), .06), (.012, .01, .003), MA, 1, ton=C['#e2d6bb']) for _ in range(6)]
def corne(I, L=.26): I.tube([(0, 0, .012), (L*.3, .02, .02), (L*.65, .06, .04), (L, .14, .08)], [.038, .032, .02, .007], CI, nu(I, '#bfa67c'), 10, 4); I.tube([(-.002, math.cos(a)*.037, .014+math.sin(a)*.037) for a in [i/12*tau for i in range(12)]], .004, ME, nu(I, '#8b7348'), 5, 0, True)
# ---------------------------------------------------------------- jouer
def jeu_moulin(I, s=.32):
    """le jeu du moulin, gravé au couteau sur une planche, avec des cailloux clairs et des cailloux sombres"""
    I.bloc((0, 0, .012), (s, s, .024), B, .008, ton=nu(I, '#a98a62')); f = '#4b3524'; L = []
    for k in (.42, .28, .14): q = s*k; L += D.trait([(-q, -q), (q, -q), (q, q), (-q, q), (-q, -q)], s*.014, f, 1)
    L += sum((D.trait([(a*s*.42, b*s*.42), (a*s*.14, b*s*.14)], s*.014, f, 1) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))), [])
    with I.dans(T((0, 0, .0252)) @ R(-math.pi/2, 4, 'X')): V_.pose_dessin(I, L, 0)
    [I.boule((x*s, y*s, .034), (s*.036, s*.032, s*.022), P, 1, .1, ton=nu(I, ('#d2c7b0', '#4a443f')[i % 2])) for i, (x, y) in enumerate(((-.42, -.42), (0, -.42), (.28, .28), (-.28, 0), (.42, 0), (.14, -.14), (-.14, .14), (0, .28), (-.42, .42)))]; [I.boule((s*.62+u(I, .05), u(I, .1), .009), (.012, .011, .008), P, 1, ton=nu(I, ('#d2c7b0', '#4a443f')[i % 2])) for i in range(5)]
def osselets(I): [I.boule((u(I, .07), u(I, .07), .01), (.014, .009, .01), CI, 1, .15, ton=nu(I, '#d8cba8')) for _ in range(6)]; I.boule((.05, -.06, .028), (.028, .028, .028), CU, 2, .03, ton=nu(I, '#8a5a3a'))
def quille(I, x=0, y=0, h=.3, c='#a98a62', a=0):
    with I.dans(T((x, y, .0 if not a else .035)) @ R(a, 4, 'X')): I.tour([(h*.12, 0), (h*.16, h*.1), (h*.17, h*.32), (h*.08, h*.62), (h*.07, h*.7), (h*.11, h*.84), (h*.08, h*.97), (.002, h)], 12, B, ton=nu(I, c), irr=.05)
def quilles(I, n=6): [quille(I, (i % 3-1)*.17+(i//3)*.08+u(I, .01), (i//3)*.16-.1, .3+u(I, .015), I.r.choice(('#a98a62', '#8f6d49', '#c2a273'))) for i in range(n-1)]; quille(I, .1, -.36, .3, '#a98a62', math.pi/2) if n > 5 else None; I.boule((-.25, -.34, .075), .075, B, 3, .04, ton=nu(I, '#7a5a3d'))
def balle(I, x=0, y=0, z=0, r=.05, c='#8a5a3a'): I.boule((x, y, z+r), r, CU, 3, .03, ton=nu(I, c)); [I.tube([(x+math.cos(a)*r*1.01*(1 if k else math.cos(.4)), y+math.sin(a)*r*1.01*(0 if k else 1), z+r+(math.sin(a)*r*1.01 if k else r*.02)) for a in [i/16*tau for i in range(16)]], .0025, TI, nu(I, '#c9b48c'), 4, 0, True) for k in (0, 1)]
def balles(I): [balle(I, *q, r=.045, c=c) for q, c in (((-.06, 0, 0), '#8a5a3a'), ((.05, .02, 0), '#6a4632'), ((0, -.07, 0), '#a8764a'))]
def palets(I): I.bloc((0, 0, .03), (.42, .42, .05), B, .015, ton=nu(I, '#7a5a3d')); [I.tour([(.05, 0), (.052, .012), (.002, .013)], 14, ME if i % 2 else P, (u(I, .13), u(I, .13), .056+.0*i), ton=nu(I, ('#6b6661', '#a59a88')[i % 2])) for i in range(5)]
def toupie(I, k=1.0): 
    with I.dans(R(.35, 4, 'Y')): I.tour([(.003, 0), (.012*k, .012*k), (.045*k, .06*k), (.04*k, .075*k), (.01*k, .082*k), (.008*k, .12*k), (.002, .122*k)], 12, B, ton=nu(I, '#a98a62'))
def cheval_baton(I, L=1.05):
    """un bâton, une tête de cheval taillée dedans, une crinière de laine"""
    I.tube([(0, 0, 0), (.01, 0, L)], [.015, .018], B, nu(I, '#8f6d49'), 8); I.boule((0, -.02, L+.05), (.045, .075, .1), B, 2, .05, ton=nu(I, '#a98a62')); I.boule((0, -.11, L+.03), (.034, .075, .045), B, 2, .04, ton=nu(I, '#a98a62')); [I.boule((s*.022, .0, L+.155), (.01, .012, .03), B, 1, ton=nu(I, '#a98a62')) for s in (-1, 1)]; [I.tube([(u(I, .01), .04, L+.13-.022*i), (u(I, .03), .09, L+.09-.022*i)], .008, TI, nu(I, '#5a4636'), 5) for i in range(7)]; [I.boule((s*.04, -.05, L+.07), .008, EM, 1, ton=C['#241c18']) for s in (-1, 1)]
def poupee(I, h=.26, c='#9c5a44', x=0, y=0, z=0):
    """une poupée de chiffon et de paille, assise"""
    with I.dans(T((x, y, z))): I.boule((0, 0, h*.32), (h*.2, h*.15, h*.3), TI, 2, .06, ton=nu(I, c)); I.boule((0, 0, h*.76), (h*.17, h*.15, h*.18), TI, 2, .04, ton=nu(I, '#d8c9a8')); [I.tube([(s*h*.1, -.02, h*.12), (s*h*.16, -h*.4, h*.05)], [h*.06, h*.05], TI, nu(I, '#cdbb95'), 7) or I.tube([(s*h*.16, 0, h*.48), (s*h*.34, -h*.1, h*.24)], [h*.05, h*.04], TI, nu(I, c), 7) or I.boule((s*h*.06, -h*.145, h*.78), h*.018, MA, 1, ton=C['#3a2d24']) for s in (-1, 1)]; [I.tube([(math.cos(a)*h*.1, math.sin(a)*h*.08, h*.92), (math.cos(a)*h*.21, math.sin(a)*h*.18, h*.74+u(I, .01))], h*.02, OS, nu(I, '#c9a867'), 4) for a in [i/9*math.pi for i in range(10)]]
def charrette_jouet(I, k=1.0): I.bloc((0, 0, .085*k), (.13*k, .24*k, .02*k), B, .005, ton=nu(I, '#8f6d49')); [I.bloc((s*.06*k, 0, .11*k), (.012*k, .24*k, .05*k), B, .004, ton=nu(I, '#7a5a3d')) for s in (-1, 1)]; [I.rond((s*.075*k, y*k, .05*k), (s*.09*k, y*k, .05*k), .05*k, .05*k, 14, B, ton=nu(I, '#a98a62')) for s in (-1, 1) for y in (-.07, .07)]; [I.tube([(s*.03*k, -.12*k, .08*k), (s*.02*k, -.26*k, .05*k)], .005*k, B, nu(I, '#7a5a3d'), 5) for s in (-1, 1)]
def bete_bois(I, k=1.0, quoi=0, c=None):
    """une bête taillée au couteau dans un bout de bois"""
    c = nu(I, c or I.r.choice(('#a98a62', '#8f6d49', '#c2a273'))); I.boule((0, 0, .075*k), (.034*k, .07*k, .036*k), B, 2, .06, ton=c); I.boule((0, -.075*k, .11*k), (.02*k, .032*k, .024*k), B, 2, .05, ton=c); [I.tube([(s*.018*k, y*k, .055*k), (s*.02*k, y*k*1.05, 0)], .008*k, B, c, 6) for s in (-1, 1) for y in (-.045, .045)]
    if quoi % 4 == 0: [I.tube([(s*.012*k, -.07*k, .13*k), (s*.04*k, -.06*k, .17*k), (s*.05*k, -.075*k, .2*k)], [.004*k, .0035*k, .002*k], B, c, 5, 1) for s in (-1, 1)]
    if quoi % 4 == 1: [I.boule((s*.012*k, -.065*k, .15*k), (.006*k, .008*k, .025*k), B, 1, ton=c) for s in (-1, 1)]
    if quoi % 4 == 2: I.tube([(0, .065*k, .085*k), (0, .1*k, .06*k)], [.008*k, .003*k], B, c, 5); [I.boule((s*.02*k, -.07*k, .125*k), (.008*k, .006*k, .012*k), B, 1, ton=c) for s in (-1, 1)]
    if quoi % 4 == 3: I.tube([(0, -.09*k, .1*k), (0, -.12*k, .105*k)], [.012*k, .01*k], B, c, 7)
# ---------------------------------------------------------------- pêcher, porter, ranger
def nasse(I, L=.8, r=.17, debout=False):
    """une nasse d'osier : le poisson entre, il ne sort plus"""
    M = Matrix.Identity(4) if debout else T((0, 0, r)) @ R(math.pi/2, 4, 'Y') @ T((0, 0, -L/2))
    with I.dans(M):
        f = lambda t: r*(1-.62*t**2.2); [I.tube([(math.cos(a)*f(t), math.sin(a)*f(t), L*t) for t in (0, .25, .5, .75, 1)], .005, OS, nu(I, '#a98a55'), 5, 2) for a in [i/16*tau for i in range(16)]]; [I.tube([(math.cos(a)*f(t)*1.02, math.sin(a)*f(t)*1.02, L*t) for a in [i/20*tau for i in range(20)]], .008, OS, nu(I, '#8f7347'), 5, 0, True) for t in (0, .2, .42, .66, .98)]; [I.tube([(math.cos(a)*r*.95, math.sin(a)*r*.95, .01), (math.cos(a)*r*.3, math.sin(a)*r*.3, L*.34)], .004, OS, nu(I, '#a98a55'), 4) for a in [i/12*tau for i in range(12)]]
def rames(I, L=1.9): [I.tube([(s*.09, 0, 0), (s*.05, .05, L*.68)], .02, B, nu(I, '#8f6d49'), 8) or I.bloc((s*.04, .06, L*.83), (.13, .022, L*.33), B, .01, (.02, 0, 0), ton=nu(I, '#a08058')) for s in (-1, 1)]
def poissons_secs(I, n=5, l=.7):
    """des poissons fendus qui sèchent sur une baguette"""
    I.rond((-l/2, -.05, 0), (l/2, -.05, 0), .011, .009, 7, B, ton=nu(I, '#7a5a3d')); [I.tube([(s*l*.45, 0, .06), (s*l*.45, -.05, 0)], .005, TI, nu(I, '#b9a47e'), 5) for s in (-1, 1)]
    for i in range(n): x = -l/2+l*(i+.5)/n; h = I.r.uniform(.2, .28); c = nu(I, I.r.choice(('#8a7a68', '#a08c70', '#6f6a62'))); I.boule((x, -.055, -.03-h*.5), (.03, .012, h*.5), MA, 2, .04, ton=c); I.ajoute([(x, -.055, -.02), (x-.03, -.055, .025), (x+.03, -.055, .025)], [[0, 1, 2]], MA, c)
def barque(I, L=.55, c='#8f6d49'):
    """une barque de rivière taillée dans un bout de bois"""
    n = 14; f = lambda t: .5*L*.34*math.sin(math.pi*t)**.55; z = lambda t: .05*L*(2*t-1)**4*2+.0; vs = []; F = []
    for i in range(n+1): t = min(.985, max(.015, i/n)); x = (i/n-.5)*L; w = f(t); q = z(i/n); vs += [(x, -w, .17*L+q), (x, -w*.62, .02+q), (x, w*.62, .02+q), (x, w, .17*L+q), (x, w*.86, .165*L+q), (x, w*.5, .05*L+q), (x, -w*.5, .05*L+q), (x, -w*.86, .165*L+q)]
    for i in range(n): F += [[i*8+k, i*8+(k+1) % 8, (i+1)*8+(k+1) % 8, (i+1)*8+k] for k in range(8)]
    I.ajoute(vs, F, B, nu(I, c), True); [I.bloc((x*L, 0, .13*L), (.05*L, .26*L, .02*L), B, .003, ton=nu(I, c, .7, .85)) for x in (-.18, .14)]
def besace(I, l=.28, h=.24, c='#8a5a3a', pendue=False):
    """une besace de cuir mou : ventrue en bas, un rabat fermé par un bout de bois, une longue lanière qui retombe (pendue : la lanière monte au clou, l'origine est au clou)"""
    k = nu(I, c); H = h*2.0; o = T((0, -.06, -H-h*.5)) if pendue else Matrix.Identity(4)
    with I.dans(o):
        n = 16; V = []; F_ = []
        for z, w, e in ((0, .62, .5), (.05, .86, .85), (.25, 1.0, 1.0), (.55, .94, .86), (.85, .82, .56), (1.0, .76, .34)):
            for q in range(n): a = q/n*tau; V.append((math.copysign(abs(math.cos(a))**.7, math.cos(a))*l*.54*w+u(I, .003), math.sin(a)*.075*e+u(I, .002), z*h))
        F_ = [[r_*n+q, r_*n+(q+1) % n, (r_+1)*n+(q+1) % n, (r_+1)*n+q] for r_ in range(5) for q in range(n)]+[list(range(n))[::-1], [5*n+q for q in range(n)]]; I.ajoute(V, F_, CU, k, True)
        I.nappe(lambda a, b: ((a-.5)*l*(.86-.12*b), .02-.1*min(1, b*3.2)-.014*math.sin(a*math.pi)*(b > .2), h*(1.02+.03*math.sin(b*3)-.62*max(0, b-.18)/.82*(1-.5*abs(a-.5)))), 12, 9, CU, nu(I, c, .74, .86)); I.tube([(-.022, -.1, h*.46), (.022, -.1, h*.45)], .008, B, nu(I, '#a98a62'), 6)
        L_ = [(-l*.4, .01, h*.92), (-l*.24, .03, h*1.3), (0, .045, H+h*.44), (l*.24, .03, h*1.3), (l*.4, .01, h*.92)] if pendue else [(-l*.4, .01, h*.92), (-l*.18, .02, h*1.1), (l*.2, -.02, h*1.08), (l*.46, -.09, h*.55), (l*.56, -.13, .012), (l*.3, -.17, .01), (l*.5, -.1, .012), (l*.58, -.02, h*.5), (l*.4, .01, h*.92)]
        I.tube(L_, 1, CU, nu(I, c, .62, .78), sect=[(-.004, -.012), (.004, -.012), (.004, .012), (-.004, .012)], souple=4)
def gourde(I, h=.24, c='#7a4f34'): I.boule((0, 0, h*.42), (h*.34, h*.2, h*.42), CU, 3, .03, ton=nu(I, c)); I.rond((0, 0, h*.8), (0, 0, h), .018, .014, 9, B, ton=nu(I, '#a98a62')); I.tube([(-h*.3, 0, h*.55), (-h*.2, .01, h*1.15), (h*.2, .01, h*1.15), (h*.3, 0, h*.55)], .007, CU, nu(I, c, .65, .8), 5, 2)
def paillasse(I, l=.9, L=1.9, c='#cdb988'): I.bloc((0, 0, .09), (l, L, .17), TI, .07, ton=nu(I, c)); [I.tube([(s*l/2+u(I, .02), y, .12+u(I, .04)), (s*(l/2+.08), y+u(I, .06), .06)], .003, OS, nu(I, '#c9a867'), 3) for s in (-1, 1) for y in [-L/2+L*(i+.5)/9 for i in range(9)]]
def paille_sol(I, l=2, p=1.4, n=160, h=.03):
    """de la paille répandue ; surtout pas un tas"""
    for i in range(n): x, y = u(I, l/2), u(I, p/2); a = I.r.uniform(0, tau); L = I.r.uniform(.12, .3); z = I.r.uniform(.006, h); I.ajoute([(x, y, z), (x+math.cos(a)*L, y+math.sin(a)*L, z+I.r.uniform(-.004, .02)), (x+math.cos(a)*L-math.sin(a)*.008, y+math.sin(a)*L+math.cos(a)*.008, z), (x-math.sin(a)*.008, y+math.cos(a)*.008, z)], [[0, 1, 2, 3]], MA, nu(I, '#c9ab68', .72, 1.15))
def botte(I, l=.8, p=.42, h=.36, c='#c2a35f'):
    """une gerbe de paille liée, pas un ballot de machine"""
    n = 90; [I.tube([(-l/2+u(I, .08), math.cos(a)*p*.5*q, h*.5+math.sin(a)*h*.5*q), (0, math.cos(a)*p*.36*q, h*.42+math.sin(a)*h*.36*q), (l/2+u(I, .08), math.cos(a)*p*.56*q, h*.5+math.sin(a)*h*.54*q)], .011, 'Paille', nu(I, c, .75, 1.15), 4, 1) for a, q in [(i*2.4, math.sqrt((i+.5)/n)) for i in range(n)]]; I.tube([(0, math.cos(a)*p*.4, h*.42+math.sin(a)*h*.4) for a in [i/14*tau for i in range(14)]], .014, OS, nu(I, '#8f7347'), 6, 0, True)
def fourche(I, L=1.5, dents=3): I.tube([(0, 0, 0), (.02, .06, L*.72)], .016, B, nu(I, '#8f6d49'), 7); [I.tube([(.02, .06, L*.72), (.02+s*.07, .06, L*.8), (.02+s*.085, .08, L)], [.013, .011, .005], B, nu(I, '#8f6d49'), 6, 2) for s in ((-1, 0, 1) if dents == 3 else (-1, 1))]
def faux(I, L=1.6): I.tube([(0, 0, 0), (.03, .08, L*.5), (0, .1, L)], .016, B, nu(I, '#8f6d49'), 7, 2); I.tube([(0, .1, L*.97), (-.3, .09, L*1.0), (-.62, .08, L*.86)], [.02, .017, .003], ME, nu(I, '#77736c'), 5, 3)
def pelle(I, L=1.3): I.tube([(0, 0, .25), (.01, .06, L)], .017, B, nu(I, '#8f6d49'), 7); I.bloc((0, -.005, .15), (.2, .02, .28), B, .012, (.03, 0, 0), ton=nu(I, '#9b7b55')); I.bloc((0, -.02, .015), (.21, .02, .05), ME, .006, ton=nu(I, '#6b6661'))
def outils_appuyes(I): pose(I, fourche, -.16, 0, 0); pose(I, pelle, .05, -.02, 0); pose(I, faux, .3, .0, 0, 1.45)
def marionnette(I, k=0, h=.42):
    """un pantin de bois, pendu par ses fils ; habits de laine"""
    c = nu(I, ('#a98a62', '#8f6d49', '#c2a273')[k % 3]); v = nu(I, ('#8a4a38', '#7a6a4a', '#5f6d72', '#a88f6c')[k % 4]); I.tube([(-.07, 0, 0), (.07, 0, 0)], .009, B, c, 6); I.tube([(0, -.05, 0), (0, .05, 0)], .009, B, c, 6); z = -.16
    I.boule((0, 0, z), (h*.1, h*.1, h*.12), B, 2, .05, ton=c); I.boule((0, -h*.1, z), (h*.025, h*.03, h*.025), B, 1, ton=c); I.tour([(h*.17, -h*.4), (h*.13, -h*.22), (h*.08, -h*.02), (.002, 0)], 12, TI, (0, 0, z-h*.1), ton=v, irr=.05); I.tour([(h*.11, 0), (h*.07, h*.1), (.004, h*.2)], 10, TI, (0, 0, z+h*.05), ton=v)
    for s in (-1, 1): I.tube([(s*h*.1, 0, z-h*.16), (s*h*.24, -.01, z-h*.28), (s*h*.22, -.03, z-h*.42)], h*.03, B, c, 6, 0); I.tube([(s*h*.07, 0, z-h*.48), (s*h*.08, -.01, z-h*.66), (s*h*.07, .0, z-h*.86)], h*.035, B, c, 6, 0); I.boule((s*h*.07, -h*.04, z-h*.89), (h*.04, h*.075, h*.03), B, 1, ton=c); I.tube([(s*h*.22, -.03, z-h*.42), (s*.07, 0, 0)], .0015, TI, nu(I, '#c9b48c'), 3)
    I.tube([(0, 0, z+h*.1), (0, 0, 0)], .0015, TI, nu(I, '#c9b48c'), 3)
def marionnettes_mur(I, n=3): I.rond((-n*.15, -.06, .02), (n*.15, -.06, .02), .014, .012, 8, B, ton=nu(I, '#6a4d35')); [pose(I, marionnette, (i-(n-1)/2)*.29, -.1, -.01, i+I.r.randint(0, 3), I.r.uniform(.36, .44), rz=u(I, .4)) for i in range(n)]
def tambour(I, r=.24, h=.34):
    """un tambour : un fût, une peau, des cordes en zigzag"""
    I.tour([(r*.98, 0), (r, .02), (r, h-.02), (r*.98, h), (.002, h+.002)], 22, B, ton=nu(I, '#7a5a3d')); I.tour([(r*1.02, h-.05), (r*1.03, h-.01), (r*.99, h+.006), (.002, h+.008)], 22, CU, ton=nu(I, '#cdb58c')); n = 10
    for i in range(n): a, b = i/n*tau, (i+.5)/n*tau; I.tube([(math.cos(a)*r*1.03, math.sin(a)*r*1.03, h-.05), (math.cos(b)*r*1.03, math.sin(b)*r*1.03, .04)], .004, TI, nu(I, '#b9a47e'), 4); I.tube([(math.cos(b)*r*1.03, math.sin(b)*r*1.03, .04), (math.cos(a+tau/n)*r*1.03, math.sin(a+tau/n)*r*1.03, h-.05)], .004, TI, nu(I, '#b9a47e'), 4)
    I.tube([(-.1, -.05, h+.02), (.14, .05, h+.03)], .008, B, nu(I, '#a98a62'), 6)
def echasses_u(I, h=1.45): [I.tube([(s*.13, 0, 0), (s*.1, .02, h)], .02, B, nu(I, '#8f6d49'), 8, 2) or I.bloc((s*.13, -.06, .38), (.06, .14, .05), B, .012, ton=nu(I, '#6a4d35')) or I.tube([(s*.13-.03, -.02, .42), (s*.13, -.1, .5), (s*.13+.03, -.02, .42)], .007, CU, nu(I, '#7a4f34'), 5, 1) for s in (-1, 1)]
def treteau(I, l=1.5, p=.7, h=.55):
    """la planche sur ses tréteaux, avec sa toile de lin : c'est le théâtre des foires"""
    [I.poutre((sx*(l/2-.15)+a*.12, sy*(p/2-.05), 0), (sx*(l/2-.15), sy*(p/2-.12), h-.03), .055, .055, B, .014, ton=nu(I, '#7a5a3d')) for sx in (-1, 1) for sy in (-1, 1) for a in (-1, 1)]; [I.bloc((0, -p/2+p*(i+.5)/4, h), (l, p/4-.006, .035), B, .009, ton=nu(I, '#8f6d49')) for i in range(4)]
    [O.poutre_tordue(I, (s*(l/2-.05), p/2-.05, h), (s*(l/2-.05), p/2-.05, h+1.1), .05, .05, '#7a5a3d', .8, 5, False) for s in (-1, 1)]; I.rond((-l/2-.05, p/2-.05, h+1.1), (l/2+.05, p/2-.05, h+1.1), .017, .015, 8, B, ton=nu(I, '#6a4d35')); I.nappe(lambda a, b: ((a-.5)*l*.96, p/2-.06-.022*math.sin(a*tau*4.5)*(.4+b), h+1.1-b*1.0), 40, 14, TI, lambda a, b: nu(I, '#a88f6c', .9, 1) if .86 < b < .92 else nu(I, '#cdbb95', .96, 1.03))
def table_moulin_u(I, r=.5, h=.72):
    """la table du grand match : un bout de tronc, le jeu gravé dans le plateau"""
    I.tour([(.3, 0), (.26, .1), (.22, h*.5), (.27, h-.1), (.3, h-.04)], 14, B, ton=nu(I, '#5d4430'), irr=.08); I.tour([(r*.97, h-.07), (r, h-.04), (r*.99, h-.005), (.003, h)], 30, B, ton=nu(I, '#9b7b55'), irr=.03); f = '#3f2d1f'; L = []; s = r*1.25
    for k in (.42, .28, .14): q = s*k; L += D.trait([(-q, -q), (q, -q), (q, q), (-q, q), (-q, -q)], .012, f, 1)
    L += sum((D.trait([(a*s*.42, b*s*.42), (a*s*.14, b*s*.14)], .012, f, 1) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))), [])
    with I.dans(T((0, 0, h+.0012)) @ R(-math.pi/2, 4, 'X')): V_.pose_dessin(I, L, 0)
    [I.boule((x*s, y*s, h+.012), (.026, .023, .014), P, 1, .1, ton=nu(I, ('#d2c7b0', '#4a443f')[i % 2])) for i, (x, y) in enumerate(((-.42, -.42), (0, -.42), (.28, .28), (-.28, 0), (.42, 0), (.14, -.14), (-.14, .14), (0, .28), (-.42, .42), (.14, 0)))]; [I.boule((r*.8*math.cos(a), r*.8*math.sin(a), h+.01), (.022, .02, .012), P, 1, ton=nu(I, ('#d2c7b0', '#4a443f')[a > 3])) for a in (.1, .25, .4, 3.2, 3.35, 3.5)]
def souche(I, r=.2, h=.45): I.tour([(r*1.18, 0), (r*1.05, .05), (r, h*.4), (r*.98, h-.02), (r*.93, h), (.003, h+.002)], 15, B, ton=nu(I, '#5f4a36'), irr=.09); I.tour([(r*.9, h+.003), (.002, h+.005)], 15, B, ton=nu(I, '#b39568')); [I.tube([(math.cos(a)*r*t, math.sin(a)*r*t, h+.006) for a in [i/18*tau for i in range(18)]], .002, B, nu(I, '#7d5c3e'), 3, 0, True) for t in (.3, .55, .78)]
def panneau_scores(I, l=.8, h=.6):
    """les victoires, comptées à l'entaille : à gauche l'un, à droite l'autre"""
    [I.bloc((0, -.014, -h/2+h*(i+.5)/3), (l, .026, h/3-.005), B, .008, ton=nu(I, '#7d5c3e')) for i in range(3)]; I.bloc((0, -.03, 0), (.012, .006, h*.9), B, .002, ton=nu(I, '#3f2d1f')); [I.bloc((s*(.08+.045*(i % 6))+(.0), -.03, h*.32-.14*(i//6)), (.007, .005, .09), MA, .001, (0, u(I, .1), 0), ton=C['#d9c8a2']) for s, m in ((-1, 17), (1, 18)) for i in range(m)]
def carte_peau(I, l=1.3, h=.85):
    """la carte du pays, dessinée au charbon et à la terre sur une peau tendue par des lacets"""
    f = I.r.uniform(0, 9); ns = lambda x, y: noise.noise(Vector((x, y, f))); n, m = 26, 16; bord = lambda a, b: 1-.09*abs(ns(a*5, b*5))*(max(abs(a-.5), abs(b-.5)) > .3); [I.tube([(sx*l*.56, -.02, -h*.6), (sx*l*.555, -.02, h*.6)], .017, B, nu(I, '#6a4d35'), 7, 2) for sx in (-1, 1)]; [I.tube([(-l*.6, -.02, sz*h*.57), (l*.6, -.02, sz*h*.565)], .017, B, nu(I, '#6a4d35'), 7, 2) for sz in (-1, 1)]
    I.nappe(lambda a, b: ((a-.5)*l*bord(a, b), -.03-.006*ns(a*6, b*6), (.5-b)*h*bord(a, b)), n, m, CU, lambda a, b: nu(I, '#cdb58c' if min(a, 1-a, b, 1-b) > .05 else '#a88a60', .95, 1.04)); [I.tube([(sx*l*.48, -.03, z*h), (sx*l*.555, -.03, z*h+u(I, .02))], .004, CU, nu(I, '#7a4f34'), 4) for sx in (-1, 1) for z in (-.4, -.2, 0, .2, .4)]
    c = '#4b3524'; r = '#8a4a34'; L = D.trait([(-l*.4, h*.3), (-l*.2, h*.12), (-l*.05, h*.16), (l*.1, -h*.05), (l*.22, -h*.1), (l*.4, -h*.34)], .016, '#6f7a78', 5)+D.trait([(-l*.38, -h*.3), (-l*.18, -h*.12), (l*.08, h*.02), (l*.2, h*.22), (l*.38, h*.3)], .006, r, 5)
    for x, z in ((-.3, .32), (-.24, .36), (-.17, .33), (.3, .05), (.36, .09)): L += D.trait([(x*l-.045, z*h-.03), (x*l, z*h+.04), (x*l+.045, z*h-.03)], .008, c, 1)
    for x, z in ((-.1, -.02), (.2, .24), (-.34, -.27), (.3, -.2)): L += D.trait([(x*l-.02, z*h-.02), (x*l-.02, z*h+.012), (x*l, z*h+.032), (x*l+.02, z*h+.012), (x*l+.02, z*h-.02), (x*l-.02, z*h-.02)], .005, c, 1)
    for i in range(16): x, z = -.36+.045*(i % 8)+.02*(i//8), -.36-.03*(i//8)+.012*(i % 3); L += D.trait([(x*l+.1, z*h), (x*l+.1, z*h+.022)], .005, c, 1)+D.rond(x*l+.1, z*h+.03, .011, '#5f6b3f', 6)
    V_.pose_dessin(I, L, -.041)
def baluchon(I, r=.16, c='#a88f6c', baton=False):
    I.boule((0, 0, r*.85), (r, r*.9, r*.85), TI, 3, .07, ton=nu(I, c)); [I.tube([(0, 0, r*1.6), (math.cos(a)*r*.35, math.sin(a)*r*.35, r*2.0), (math.cos(a)*r*.6, math.sin(a)*r*.6, r*1.8)], [.02, .026, .008], TI, nu(I, c), 6, 2) for a in (.6, 2.2, 3.7, 5.3)]; I.tube([(math.cos(a)*r*.17, math.sin(a)*r*.17, r*1.62) for a in [i/10*tau for i in range(10)]], .009, TI, nu(I, '#7a5a3d'), 5, 0, True)
    if baton: I.tube([(-.55, .0, r*1.1), (.1, 0, r*1.75), (.5, .02, r*2.15)], .016, B, nu(I, '#7a5a3d'), 7)
def tas_baluchons(I): pose(I, O.coffre, -.3, 0, 0, .75, .42, .4, False, 'brun'); pose(I, baluchon, -.45, 0, .42, .15, '#a88f6c'); pose(I, besace, -.1, 0, .42, .3, .24); pose(I, baluchon, .35, -.02, 0, .19, '#8a6a4a', True); pose(I, baluchon, .62, .05, 0, .13, '#b9a47e')
def tas_foin(I, l=2.0, p=1.1, h=.9, c='#b39a55', coin=False):
    """un tas de foin, avec ses brins qui dépassent"""
    f = I.r.uniform(0, 9); ns = lambda x, y: noise.noise(Vector((x, y, f))); H = lambda x, y: h*max(0, 1-(abs(2*x/l)**2.4+abs(2*y/p)**2.4))**.55*(1+.22*ns(x*2.2, y*2.2))+.02
    I.nappe(lambda a, b: ((a-.5)*l, (b-.5)*p, H((a-.5)*l*.999, (b-.5)*p*.999)-.015), max(14, int(l/.09)), max(10, int(p/.09)), 'Paille', lambda a, b: nu(I, c, .82, 1.1), tu=l, tv=p)
    for i in range(int(l*p*190)): x, y = u(I, l*.49), u(I, p*.49); a = I.r.uniform(0, tau); L = I.r.uniform(.1, .26); z = H(x, y)-.01; w = .005; dz = I.r.uniform(-.02, .1); I.ajoute([(x, y, z), (x+math.cos(a)*L, y+math.sin(a)*L, max(.005, H(x+math.cos(a)*L, y+math.sin(a)*L) if abs(x+math.cos(a)*L) < l/2 and abs(y+math.sin(a)*L) < p/2 else 0)+dz*.5+.01), (x+math.cos(a)*L-math.sin(a)*w, y+math.sin(a)*L+math.cos(a)*w, max(.005, H(x+math.cos(a)*L, y+math.sin(a)*L) if abs(x+math.cos(a)*L) < l/2 and abs(y+math.sin(a)*L) < p/2 else 0)+dz*.5+.01), (x-math.sin(a)*w, y+math.cos(a)*w, z)], [[0, 1, 2, 3]], MA, nu(I, c, .75, 1.25))
def auge(I, l=1.5, p=.5, h=.5, eau=True):
    """une auge creusée dans un tronc, sur deux billots"""
    [I.boule((s*l*.34, 0, h*.24), (.13, p*.55, h*.25), B, 2, .06, ton=nu(I, '#5f4a36')) for s in (-1, 1)]; n = 16; R_ = p*.52
    I.nappe(lambda a, b: ((a-.5)*l, -math.cos(b*math.pi)*R_*(1+.03*math.sin(a*9)), h-math.sin(b*math.pi)*R_*.62), 18, 12, B, lambda a, b: nu(I, '#7a5f45', .86, 1.08)); I.nappe(lambda a, b: ((a-.5)*l*.92, -math.cos(b*math.pi)*R_*.8, h+.0-math.sin(b*math.pi)*R_*.44), 14, 10, B, nu(I, '#5f4a36')); [I.ajoute([(s*l/2, -math.cos(t)*R_, h-math.sin(t)*R_*.62) for t in [i/12*math.pi for i in range(13)]], [list(range(13))], B, nu(I, '#a08058')) for s in (-1, 1)]; [I.nappe(lambda a, b: (((a-.5)*l), s*R_*(1-.2*b), h+.004), 12, 1, B, nu(I, '#8f7150')) for s in (-1, 1)]; [I.nappe(lambda a, b: (s*l*(.5-.04*b), (a-.5)*2*R_*.98, h+.004), 6, 1, B, nu(I, '#8f7150')) for s in (-1, 1)]
    if eau: I.bloc((0, 0, h-.06), (l*.91, R_*1.5, .008), LI, .001, ton=(.1, .13, .12))
def sac_avoine(I, r=.2, h=.5):
    import salles; salles.sac(I, r, h, '#c2a35f', True, '#a8946c')
def mur_outils(I, l=1.5):
    """une barre à chevilles et les outils de l'écurie, pendus tête en haut"""
    I.bloc((0, -.02, 0), (l, .036, .08), B, .014, ton=nu(I, '#6a4d35')); L = (fourche, pelle, lambda I: fourche(I, 1.4, 2), lambda I: D.balai_seul(I, 1.25))
    for i, f in enumerate(L): x = -l/2+l*(i+.5)/len(L); [I.tube([(x+s*.05, -.03, 0), (x+s*.05, -.11, .02)], .011, B, nu(I, '#8f6d49'), 6) for s in (-1, 1)]; pose(I, f, x, -.1, -1.28)

def ballot(I, l=.3, p=.24, h=.2):
    """ce qu'on envoie d'un village à l'autre : un ballot de toile cousu, une caissette de bois, un paquet de cuir ; toujours une ficelle de chanvre"""
    k = I.r.choice((0, 0, 1, 2)); f = '#a08a5f'
    if k == 1:
        c = I.r.choice(('#8f6d49', '#a98a62', '#7a5a3d')); n = 3; [I.bloc((0, 0, h*(i+.5)/n), (l, p, h/n-.005), B, .008, (0, 0, u(I, .012)), ton=nu(I, c)) for i in range(n)]; [I.bloc((s*l*.36, 0, h/2), (.03, p+.012, h*.96), B, .006, ton=nu(I, c, .75, .85)) for s in (-1, 1)]
    else:
        q = I.r.uniform(.38, .5); g = lambda v: math.copysign(abs(v)**q, v); o = I.r.random()*50; m = TI if k == 0 else CU; c = nu(I, I.r.choice(('#c2ab80', '#b39c72', '#cdbb95', '#a8926a')) if k == 0 else I.r.choice(('#8a5f3e', '#7a5238', '#96704a')))
        I.nappe(lambda a, b: (l*.49*g(math.cos(a*tau))*max(.02, math.sin(b*math.pi))**.32*(1+.05*ns(a*7+o, b*5)), p*.49*g(math.sin(a*tau))*max(.02, math.sin(b*math.pi))**.32*(1+.05*ns(a*6, b*6+o)), h*(.5-.5*g(math.cos(b*math.pi)))*(1+.03*ns(a*5+o, b*3))), 26, 14, m, c, True)
    e = .004
    for x in (-l*.16, l*.2)[:1+(l > .22)]: I.tube([(x, -p/2-e, .004), (x+u(I, .01), -p/2-e, h*.96), (x, 0, h+e*.6), (x+u(I, .01), p/2+e, h*.96), (x, p/2+e, .004)], .0035, TI, nu(I, f), 5)
    I.tube([(-l/2-e, 0, .004), (-l/2-e, u(I, .01), h*.96), (0, 0, h+e), (l/2+e, u(I, .01), h*.96), (l/2+e, 0, .004)], .0035, TI, nu(I, f), 5); [I.tube([(0, 0, h+.004), (s*.03, -.012, h+.016), (s*.045, -.03, h+.004)], .003, TI, nu(I, f), 4, 2) for s in (-1, 1)]
