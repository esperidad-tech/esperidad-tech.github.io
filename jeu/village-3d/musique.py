"""Les instruments, tous modelés à la main : luths, vielle, harpe, tambours, flûtes, cor, orgue à bouteilles, partitions."""
from vie import *
def luth(I, k=1.0, c='#c98a45', c2='#7a4426', casse=False, n=6):
    """un luth, manche en haut, table vers -y, z = 0 au bas de la caisse"""
    L, l = .42*k, .15*k; prof = lambda t: l*math.sin(min(1, t*1.06)*math.pi)**.62*(1-.42*t)*1.28
    for i in range(9): a0, a1 = -math.pi/2+math.pi*i/9, -math.pi/2+math.pi*(i+1)/9; I.nappe(lambda a, b: (math.sin(a0+(a1-a0)*a)*prof(b), .0+math.cos(a0+(a1-a0)*a)*prof(b)*.72, b*L), 3, 16, B, nu(I, c if i % 2 else c2))
    P_ = [(prof(t), t*L) for t in [i/18 for i in range(19)]]; I.ajoute([(x, -.004*k, z) for x, z in P_]+[(-x, -.004*k, z) for x, z in reversed(P_)], [list(range(37, -1, -1))[::-1]], B, nu(I, '#e3c08a')); I.rond((0, -.006*k, L*.56), (0, -.0075*k, L*.56), .042*k, .042*k, 18, MA, ton=C['#3a2418']); I.tube([(math.cos(a)*.044*k, -.008*k, L*.56+math.sin(a)*.044*k) for a in [i/18*tau for i in range(18)]], .004*k, B, nu(I, c2), 5, 0, True); I.bloc((0, -.012*k, L*.24), (.13*k, .014*k, .014*k), B, .003, ton=nu(I, c2))
    I.bloc((0, .0, L+.13*k), (.046*k, .022*k, .3*k), B, .006, ton=nu(I, c2)); I.bloc((0, .05*k, L+.31*k), (.05*k, .13*k, .02*k), B, .005, (.5, 0, 0), ton=nu(I, c2)); [I.tube([(s*.022*k, .01*k+.018*k*i, L+.3*k+.01*k*i), (s*.05*k, .01*k+.018*k*i, L+.3*k+.01*k*i)], .006*k, B, nu(I, 'sombre'), 6) for s in (-1, 1) for i in range(4)]; [I.bloc((0, -.0125*k, L+.02*k+.034*k*i), (.046*k, .003*k, .004*k), ME, .001, ton=C['laiton']) for i in range(7)]
    for i in range(n):
        x = (i-(n-1)/2)*.0075*k
        if casse and i % 2: I.tube([(x*2, -.018*k, L*.25), (x*3+.03*k*math.sin(i), -.03*k, L*.6), (x*4+.07*k*math.sin(i*2), -.05*k, L*.75)], .0011*k, ME, C['creme'], 3, 2)
        else: I.tube([(x*2, -.019*k, L*.24), (x, -.015*k, L+.28*k)], .0011*k, ME, C['creme'], 3)
def vielle(I, k=1.0, c='#8a4a2c'):
    """une vielle à roue : le corps en huit, la manivelle, les touches"""
    P_ = [(.0, .0), (.09, .015), (.125, .08), (.1, .16), (.085, .2), (.11, .26), (.1, .34), (.05, .38)]; Q = [(x*k, z*k) for x, z in P_]+[(-x*k, z*k) for x, z in P_[::-1]]; n = len(Q); I.ajoute([(x, -.03*k, z) for x, z in Q]+[(x, .05*k, z) for x, z in Q], [list(range(n-1, -1, -1))[::-1], list(range(2*n-1, n-1, -1))]+[[i, (i+1) % n, (i+1) % n+n, i+n] for i in range(n)], B, nu(I, c)); I.rond((0, -.035*k, .1*k), (0, -.05*k, .1*k), .05*k, .05*k, 20, B, ton=nu(I, 'miel')); I.bloc((0, -.045*k, .3*k), (.07*k, .04*k, .16*k), B, .008, ton=nu(I, 'sombre')); [I.bloc((.045*k, -.045*k, (.24+.02*i)*k), (.03*k, .012*k, .011*k), EM, .002, ton=C['creme']) for i in range(7)]; I.tube([(0, .01*k, 0), (0, .01*k, -.05*k), (.05*k, .01*k, -.06*k), (.05*k, .01*k, -.1*k)], .006*k, ME, nu(I, 'laiton'), 6, 0); I.boule((.05*k, .01*k, -.11*k), .013*k, B, 1, ton=nu(I, 'rouge')); I.bloc((0, 0, .43*k), (.05*k, .04*k, .12*k), B, .01, ton=nu(I, c)); [I.tube([(s*.025*k, 0, (.4+.03*i)*k), (s*.06*k, 0, (.4+.03*i)*k)], .006*k, B, nu(I, 'sombre'), 5) for s in (-1, 1) for i in range(3)]
def harpe(I, h=1.35, c='#b9803a', cassees=()):
    """une harpe debout : la caisse, la console en col de cygne, la colonne sculptée"""
    I.bloc((0, 0, .03), (.4, .34, .06), B, .02, ton=nu(I, c, .8, .9)); I.tube([(-.24, 0, .05), (-.24, 0, h*.5), (-.22, 0, h*.93)], [.04, .03, .035], B, nu(I, c), 10, 3); I.boule((-.22, 0, h*.98), (.06, .05, .07), B, 2, ton=nu(I, c)); I.tube([(.18, 0, .06), (.33, 0, h*.42), (.42, 0, h*.8)], [.11, .08, .045], B, nu(I, c, .9, 1), 12, 3); con = [(.42, 0, h*.8), (.28, 0, h*.74), (.1, 0, h*.82), (-.06, 0, h*.98), (-.22, 0, h*.93)]; I.tube(con, [.03, .035, .036, .034, .03], B, nu(I, c), 9, 4)
    for i in range(16):
        t = (i+.8)/17; x = -.18+.55*t; zh = h*(.95-.42*t+.38*t*t*.75) if t < 1 else 0; z0 = .1+(h*.62)*t**1.35
        if i in cassees: I.tube([(x, 0, z0), (x+.03, .03, z0+.12), (x+.02, .06, z0+.05)], .0018, ME, C['laiton'], 4, 2)
        elif zh > z0: I.tube([(x, 0, z0), (x, 0, zh)], .0018, ME, C['rouge_'] if i % 7 == 0 else C['creme'], 4)
    [I.tube([(-.24+math.cos(a*3)*.045, math.sin(a*3)*.045, .1+a*.42) for a in [j/16*2.4 for j in range(17)]], .006, ME, C['laiton'], 5, 1)]
def tambour(I, r=.18, h=.24, c='rouge_', c2='embleu'):
    I.rond((0, 0, .001), (0, 0, h), r, r, 24, B, ton=nu(I, c)); [I.tour([(r*1.0, z), (r*1.05, z), (r*1.05, z+.03), (r*1.0, z+.03)], 24, B, ton=nu(I, c2)) for z in (0, h-.03)]; I.tour([(r*1.0, h), (.003, h+.004)], 24, CU, ton=C['#efe4cc']); n = 9; [I.tube([(math.cos(i/n*tau)*r*1.04, math.sin(i/n*tau)*r*1.04, h-.02), (math.cos((i+.5)/n*tau)*r*1.03, math.sin((i+.5)/n*tau)*r*1.03, .02), (math.cos((i+1)/n*tau)*r*1.04, math.sin((i+1)/n*tau)*r*1.04, h-.02)], .0045, TI, C['creme'], 4) for i in range(n)]
def flutes(I, l=.7, n=7):
    """les flûtes et les pipeaux au mur, du grave à l'aigu"""
    I.bloc((0, -.014, 0), (l, .026, .07), B, .01, ton=nu(I, 'sombre'))
    for i in range(n): x = -l/2+l/n*(i+.5); L = .5-.045*i; r = .014-.001*i; I.rond((x, -.04, .05), (x, -.04, .05-L), r, r*.9, 10, B, ton=nu(I, ('miel', '#7a4426', 'clair', 'rouge', '#3a2a24')[i % 5])); [I.boule((x, -.04-r, .05-L*(.35+.09*j)), .0042, MA, 1, ton=C['noir']) for j in range(6)]; I.rond((x, -.04, .02), (x, -.04, .005), r*1.2, r*1.2, 10, ME, ton=C['laiton'])
def cor(I, k=1.0): I.tube([(math.cos(a)*.13*k*(1-.03*a), -.04, math.sin(a)*.13*k*(1-.03*a)) for a in [i*.35 for i in range(20)]], [(.011+.0008*i)*k for i in range(20)], ME, nu(I, 'laiton'), 9, 1); I.rond((math.cos(6.65)*.105*k, -.04, math.sin(6.65)*.105*k), (math.cos(6.65)*.105*k-.09*k, -.05, math.sin(6.65)*.105*k+.1*k), .027*k, .085*k, 20, ME, ton=nu(I, 'laiton'))
def orgue_bouteilles(I, l=1.35):
    """l'orgue à bouteilles : seize bouteilles accordées à l'eau, un soufflet, un petit clavier"""
    I.bloc((0, 0, .42), (l, .5, .1), B, .02, ton=nu(I, '#6a3f5a')); [I.poutre((s*(l/2-.07), y, 0), (s*(l/2-.07), y, .38), .07, .07, B, .016, ton=nu(I, '#6a3f5a')) for s in (-1, 1) for y in (-.18, .18)]; [I.poutre((s*(l/2-.03), .16, .46), (s*(l/2-.03), .16, 1.35), .055, .055, B, .014, ton=nu(I, '#6a3f5a')) for s in (-1, 1)]; I.poutre((-l/2, .16, 1.36), (l/2, .16, 1.36), .06, .06, B, .016, ton=nu(I, '#6a3f5a'))
    for i in range(16): x = -l/2+.09+(l-.18)*i/15; h = .3+.34*abs(math.sin((i-7.5)/7.5*1.35)); c = ('#6f9a6a', '#4f8a9a', '#a9703a', '#8a4f6a', '#c9b45a')[i % 5]; I.tour([(.03, 0), (.034, .01), (.034, h*.66), (.012, h*.8), (.012, h), (.015, h+.005)], 12, VE, (x, .08, .47), ton=C[c]); I.tour([(.03, .008), (.031, h*(.12+.035*i)), (.003, h*(.12+.035*i)+.001)], 10, LI, (x, .08, .47), ton=C[c]); I.tube([(x, .08, .47+h+.02), (x, .13, 1.2), (x*.9, .16, 1.33)], .006, ME, nu(I, 'cuivre'), 5, 2)
    I.bloc((0, -.17, .5), (l*.8, .16, .05), B, .01, ton=nu(I, 'sombre')); [I.bloc((-l*.37+l*.74*(i+.5)/15, -.19, .535), (l*.74/15-.004, .12, .02), EM, .003, ton=C['creme']) for i in range(15)]; [I.bloc((-l*.37+l*.74*(i+1)/15, -.16, .55), (.022, .07, .02), B, .003, ton=C['noir']) for i in range(14) if i % 7 not in (2, 6)]; pose(I, partition, 0, -.02, .78, .3, .26)
def notes_dessin(l, h, n=5, c='#2f2a2a', graine=0):
    """une page de musique, à plat"""
    L = [([(-l/2, -h/2), (l/2, -h/2), (l/2, h/2), (-l/2, h/2)], ('creme', '#e9dcc0', '#dfe0d4')[graine % 3])]
    for s in range(n):
        z = h*.4-s*h*.8/n; [L.extend(D.trait([(-l*.42, z-q*h*.022), (l*.42, z-q*h*.022)], .0016, '#8a8078', 1)) for q in range(5)]
        for i in range(7): x = -l*.33+l*.11*i; d = ((i*3+s*5+graine*7) % 6)*h*.016; L += D.rond(x, z-.09*h+d, h*.014, c, 7)+([([(x+h*.012, z-.09*h+d), (x+h*.017, z-.09*h+d), (x+h*.017, z-.02*h+d), (x+h*.012, z-.02*h+d)], c)])
    return L
def partition(I, l=.21, h=.28, k=0): V_.pose_dessin(I, notes_dessin(l, h, max(3, int(h/.06)), graine=k), -.003, None, .0005)
def corde_partitions(I, a, b, n=9, f=.12):
    P_ = D.chute(a, b, f, 24); I.tube(P_, .003, TI, C['lin_'], 4); L = Vector(b)-Vector(a); an = math.atan2(L.y, L.x)
    for i in range(n):
        p = P_[int((i+.5)*24/n)]
        for s in (0, math.pi):
            with I.dans(T((p[0], p[1], p[2]-.13)) @ R(an+s+u(I, .06), 4, 'Z')): partition(I, .17, .23, i)
        I.bloc((p[0], p[1], p[2]-.01), (.012, .012, .036), B, .002, ton=nu(I, 'miel'))
def pupitre_musique(I, h=1.25, k=0): I.tour([(.16, 0), (.17, .02), (.03, .06)], 14, B, ton=nu(I, 'sombre')); I.rond((0, 0, .05), (0, 0, h-.2), .018, .015, 8, B, ton=nu(I, 'miel')); m_ = T((0, -.02, h-.02)) @ R(-.38, 4, 'X'); 
def lutrin(I, h=1.3, k=0):
    pupitre_musique(I, h)
    with I.dans(T((0, -.02, h-.02)) @ R(.38, 4, 'X')): I.bloc((0, 0, 0), (.46, .02, .34), B, .01, ton=nu(I, '#6a3f5a')); I.bloc((0, -.03, -.16), (.46, .06, .02), B, .006, ton=nu(I, '#6a3f5a')); pose(I, partition, -.105, -.014, .0, .2, .28, k); pose(I, partition, .105, -.014, .0, .2, .28, k+3)
def notes_mur(k=0, c='#e0b04a', s=1.0):
    """des notes peintes au mur : noire, croches, clef"""
    if k == 0: return D.tr(D.rond(0, 0, .028*s, c, 12, .021*s)+[([(.02*s, 0), (.029*s, 0), (.029*s, .12*s), (.02*s, .12*s)], c)], 0, -.05*s)
    if k == 1: return D.tr(sum((D.rond(x*s, z*s, .026*s, c, 12, .02*s)+[([((x+.018)*s, z*s), ((x+.027)*s, z*s), ((x+.027)*s, (z+.11)*s), ((x+.018)*s, (z+.11)*s)], c)] for x, z in ((-.05, 0), (.05, .015))), [])+[([(-.032*s, .1*s), (.077*s, .115*s), (.077*s, .135*s), (-.032*s, .12*s)], c)], 0, -.05*s)
    return D.trait([(.01*s, -.12*s), (-.015*s, -.1*s), (.0, -.07*s), (.012*s, .0), (.012*s, .1*s), (-.01*s, .12*s), (-.02*s, .08*s), (.03*s, .03*s), (.045*s, -.02*s), (.01*s, -.045*s), (-.03*s, -.02*s), (-.015*s, .015*s), (.015*s, .005*s)], .013*s, c, 5)
