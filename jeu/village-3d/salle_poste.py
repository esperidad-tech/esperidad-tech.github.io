"""Victor, le postier. Tiré à quatre épingles, ponctuel à la seconde, tout est rangé, étiqueté, aligné. Il n'a jamais quitté Brumeval.
Sa passion : les timbres et les cartes postales des pays lointains. En haut, tout est prêt pour le grand voyage qu'il ne fait jamais."""
from vie import *
from betes import oiseau
BLEU, ROUGE, LIN_, OCRE, GRIS = '#4f6f8f', '#a9483a', '#eadfc8', '#c99a4a', '#7d8a92'
PAYS = [(('#9fd0d8', '#e8cf94', '#4f9a8a'), 'palmier'), (('#f0b98a', '#d99a52', '#b9683a'), 'dune'), (('#bcd6e6', '#eef2f4', '#6f8aa0'), 'montagne'), (('#f4d9a8', '#4f7fa0', '#35607f'), 'phare'), (('#c9a9c4', '#8a5f86', '#54405f'), 'ville'), (('#a8d0b0', '#5f9a5a', '#3a6a45'), 'foret'), (('#d9c3e0', '#e3a5a0', '#8f4f5a'), 'volcan'), (('#7fb6d6', '#2f6f96', '#e9e4d4'), 'bateau')]
def vue(k, l=.13, h=.09):
    """une vue d'un pays lointain, peinte : dessin plat l x h, coin en bas à gauche"""
    (ciel, sol_, f), q = PAYS[k % 8]; R_ = lambda x0, z0, x1, z1, c: ([(x0*l, z0*h), (x1*l, z0*h), (x1*l, z1*h), (x0*l, z1*h)], c); P_ = lambda pts, c: ([(x*l, z*h) for x, z in pts], c); L = [R_(-.05, -.06, 1.05, 1.06, 'creme'), R_(0, 0, 1, 1, ciel), R_(0, 0, 1, .36, sol_)]; rd = lambda x, z, r, c, n=12: ([(x*l+math.cos(i/n*tau)*r*h, z*h+math.sin(i/n*tau)*r*h) for i in range(n)], c)
    if q == 'palmier': L += [R_(0, .2, 1, .36, '#5fb0bf'), P_([(.6, .1), (.66, .1), (.72, .7), (.69, .7)], '#8a5f3a')]+[P_([(.7, .7), (.7+dx, .7+dz), (.7+dx*.6, .7+dz*.2)], f) for dx, dz in ((-.25, .1), (-.2, -.12), (.22, .1), (.2, -.12), (-.04, .22))]+[rd(.22, .78, .11, '#f2d45a')]
    if q == 'dune': L += [P_([(0, .36), (.3, .58), (.62, .36)], f), P_([(.4, .36), (.75, .52), (1, .36)], '#cf8a48'), rd(.75, .78, .12, '#fbe6b0'), P_([(.2, .2), (.28, .34), (.36, .2)], '#f0dcae'), P_([(.44, .16), (.49, .26), (.54, .16)], '#f0dcae')]
    if q == 'montagne': L += [P_([(0, .3), (.3, .86), (.58, .3)], f), P_([(.2, .68), (.3, .86), (.4, .68), (.3, .6)], 'creme'), P_([(.4, .3), (.72, .74), (1, .3)], '#8aa3b5'), P_([(.64, .62), (.72, .74), (.8, .62)], 'creme')]
    if q == 'phare': L += [P_([(.6, .3), (.78, .3), (.74, .8), (.64, .8)], 'creme'), R_(.61, .42, .77, .54, '#b5402e'), R_(.62, .64, .76, .72, '#b5402e'), R_(.65, .8, .73, .9, '#f2c84a'), P_([(.4, .3), (1, .3), (.9, .4), (.5, .4)], '#5a5348'), P_([(.12, .3), (.34, .3), (.3, .22), (.16, .22)], '#8a4f2f'), P_([(.22, .32), (.22, .62), (.34, .36)], 'creme')]
    if q == 'ville': L += [R_(.05+.18*i, .3, .19+.18*i, .52+.12*((i*7) % 3), f if i % 2 else '#6f5078') for i in range(5)]+[P_([(.05+.18*i-.02, .52+.12*((i*7) % 3)), (.12+.18*i, .68+.12*((i*7) % 3)), (.21+.18*i, .52+.12*((i*7) % 3))], '#c96f5a') for i in range(5)]+[rd(.8, .85, .08, '#f6ead0')]
    if q == 'foret': L += [P_([(x-.1, .2), (x, .2+hh), (x+.1, .2)], c) for x, hh, c in ((.15, .55, f), (.35, .68, '#4a8052'), (.55, .5, f), (.72, .7, '#4a8052'), (.9, .52, f))]
    if q == 'volcan': L += [P_([(.1, .3), (.42, .78), (.58, .78), (.92, .3)], f), P_([(.42, .78), (.46, .56), (.5, .68), (.55, .5), (.58, .78)], '#e2602e'), rd(.5, .9, .09, '#b9a5b5'), rd(.6, .97, .07, '#b9a5b5')]
    if q == 'bateau': L += [P_([(.25, .4), (.78, .4), (.68, .24), (.34, .24)], '#7a3f28'), P_([(.5, .42), (.5, .92), (.78, .48)], f), P_([(.47, .42), (.47, .82), (.26, .48)], '#c9483a')]
    return L
def carte_postale(I, k=0, l=.15, h=.105): V_.pose_dessin(I, D.tr(vue(k, l, h), -l/2, -h/2), -.004)
def corde_cartes(I, a, b, n=9, f=.1, k0=0):
    """les cartes postales, pincées sur une ficelle"""
    P_ = D.chute(a, b, f, 24); I.tube(P_, .0035, TI, nu(I, 'lin_'), 5); L = Vector(b)-Vector(a); an = math.atan2(L.y, L.x)
    for i in range(n):
        p = P_[int((i+.5)*24/n)]
        for s in (0, math.pi):
            with I.dans(T((p[0], p[1], p[2]-.062)) @ R(an+s+u(I, .12), 4, 'Z')): carte_postale(I, k0+i+(3 if s else 0))
        I.bloc((p[0], p[1], p[2]-.004), (.014, .014, .034), B, .002, ton=nu(I, 'miel'))
def cadre_timbres(I, l=.62, h=.5, k0=0):
    """un cadre de timbres : cinq rangs, chacun dentelé, chacun d'un pays"""
    I.bloc((0, -.012, 0), (l, .02, h), B, .008, ton=nu(I, 'sombre')); I.bloc((0, -.024, 0), (l-.05, .006, h-.05), PA, .002, ton=C[LIN_]); nx, nz = int((l-.08)/.075), int((h-.08)/.085); [V_.pose_dessin(I, [([(-.03, -.034), (.03, -.034), (.03, .034), (-.03, .034)], 'creme')]+D.tr(vue(k0+i*3+j*5, .046, .054), -.023, -.027)[1:], -.029, T(((i-(nx-1)/2)*.075, 0, (j-(nz-1)/2)*.085))) for i in range(nx) for j in range(nz)]; I.bloc((0, -.032, -h/2+.018), (.12, .004, .02), ME, .001, ton=C['laiton'])
def enveloppe(I, l=.15, h=.095, c='creme', cachet=ROUGE):
    I.bloc((0, 0, .003), (l, h, .005), PA, .001, ton=nu(I, c, .95, 1.05)); [I.ajoute([(s*l/2, h/2, .0062), (0, -.004, .0064), (0, h/2, .0062)], [[0, 1, 2] if s < 0 else [0, 2, 1]], PA, nu(I, c, .85, .92)) for s in (-1, 1)]; I.boule((0, 0, .007), (.011, .011, .003), CI, 1, ton=nu(I, cachet))
def casier_lettres(I, l=2.3, h=1.95, nx=9, nz=8):
    """le grand casier : une case par maison du village, une étiquette sous chaque case, les lettres du jour debout"""
    p = .3; I.bloc((0, -p/2, .24), (l, p, .46), B, .012, ton=nu(I, BLEU)); [I.bloc(((i-1)*l/3, -p-.006, .25), (l/3-.05, .016, .36), B, .008, ton=nu(I, BLEU, 1.05, 1.15)) or I.boule(((i-1)*l/3, -p-.022, .28), .016, ME, 1, ton=C['laiton']) for i in range(3)]; I.bloc((0, -.012, (h+.47)/2), (l, .02, h-.47), B, .004, ton=C['sombre']); hz = (h-.5)/nz; lx = l/nx
    [I.bloc((-l/2+lx*i, -p/2, (h+.47)/2), (.022, p, h-.47), B, .005, ton=nu(I, 'miel')) for i in range(nx+1)]; [I.bloc((0, -p/2, .48+hz*j), (l, p, .02), B, .005, ton=nu(I, 'miel')) for j in range(nz+1)]; I.bloc((0, -p/2-.01, h+.03), (l+.1, p+.08, .06), B, .015, ton=nu(I, BLEU)); V_.pose_dessin(I, [([(-.22, 0), (.22, 0), (.22, .16), (-.22, .16)], 'creme'), ([(-.22, .16), (0, .05), (.22, .16)], LIN_)]+D.trait([(-.22, .16), (0, .05), (.22, .16)], .012, ROUGE, 1)+D.rond(0, .05, .03, ROUGE, 12), -p-.05, T((0, 0, h+.06)))
    for i in range(nx):
        for j in range(nz):
            x, z = -l/2+lx*(i+.5), .49+hz*j; I.bloc((x, -p-.004, z-.01), (.07, .004, .017), PA, .0005, ton=C['creme'])
            for k in range(I.r.choice((0, 1, 2, 3, 4))): I.bloc((x-lx*.32+k*.024, -p*.55+u(I, .03), z+hz*.36), (.006, .15, hz*I.r.uniform(.55, .72)), PA, .001, (0, .16+u(I, .05), 0), ton=nu(I, ('creme', LIN_, '#c9b48f', '#c4d2da', '#dcb9ab')[I.r.randint(0, 4)]))
def guichet(I, l=2.1, p=.62, h=1.02):
    """le guichet : un comptoir à panneaux, la vitre à barreaux, la petite cloche, la balance à lettres"""
    I.bloc((0, 0, h/2-.02), (l-.08, p-.12, h-.1), B, .015, ton=nu(I, BLEU)); [I.bloc(((i-1.5)*(l-.14)/4, -p/2+.055, h/2-.03), ((l-.14)/4-.06, .02, h-.32), B, .012, ton=nu(I, BLEU, 1.08, 1.18)) for i in range(4)]; I.bloc((0, 0, h-.03), (l, p, .06), B, .018, ton=nu(I, 'miel')); I.bloc((0, 0, .04), (l-.02, p-.06, .08), B, .01, ton=nu(I, 'sombre'))
    with I.dans(T((-.42, .0, h))):
        [I.poutre((s*.48, 0, 0), (s*.48, 0, .92), .06, .06, B, .012, ton=nu(I, 'chene')) for s in (-1, 1)]; I.bloc((0, 0, .94), (1.06, .09, .07), B, .015, ton=nu(I, 'chene')); [I.tube([(-.4+.1*i, 0, .3), (-.4+.1*i, 0, .92)], .007, ME, nu(I, 'laiton'), 7) for i in range(9)]; I.tube([(-.48, 0, .3), (.48, 0, .3)], .01, ME, nu(I, 'laiton'), 7); V_.pose_dessin(I, [([(-.3, 0), (.3, 0), (.3, .1), (-.3, .1)], 'creme')]+D.tr(vue(7, .1, .07), -.24, .015)+D.filet(I, .22, .06, .012, ROUGE)+D.tr(vue(3, .1, .07), .14, .015), -.05, T((0, 0, .89)))
    with I.dans(T((.35, -.12, h))): I.tour([(.05, .001), (.055, .012), (.045, .02), (.04, .045), (.012, .062), (.003, .064)], 16, ME, ton=nu(I, 'laiton')); I.boule((0, 0, .068), .009, ME, 1, ton=nu(I, 'fer'))
    with I.dans(T((.75, .05, h))): I.bloc((0, 0, .015), (.26, .15, .03), B, .008, ton=nu(I, 'rouge')); I.rond((0, 0, .03), (0, 0, .2), .012, .009, 8, ME, ton=nu(I, 'laiton')); I.tube([(-.12, 0, .2), (.12, 0, .22)], .006, ME, nu(I, 'laiton'), 6); I.tour([(.06, 0), (.065, .006), (.003, .004)], 16, ME, (-.12, 0, .205), ton=nu(I, 'laiton')); I.tour([(.02, 0), (.022, .03), (.006, .036)], 10, ME, (.12, 0, .2), ton=nu(I, 'fer')); pose(I, enveloppe, -.12, 0, .212, .12, .08, 'creme')
def tri(I, l=1.7, p=.8):
    """ce qu'il y a sur la table de tri : des piles parfaites, les tampons en rang, l'encreur, le carnet"""
    for i in range(6): [pose(I, enveloppe, -l*.38+.19*i, .16, .006*k, .15, .1, ('creme', LIN_, '#c4d2da', '#dcb9ab', 'kraft', 'creme')[i]) for k in range(3+2*(i*3 % 4))]
    for i in range(6): x = -l*.36+.1*i; I.rond((x, -.12, 0), (x, -.12, .022), .02, .02, 12, MA, ton=nu(I, ROUGE if i % 2 else BLEU)); I.tour([(.014, .02), (.009, .035), (.02, .07), (.017, .09), (.003, .098)], 12, B, (x, -.12, 0), ton=nu(I, ('miel', 'rouge', 'sombre')[i % 3]))
    I.bloc((-l*.36+.68, -.12, .012), (.13, .09, .022), ME, .004, ton=nu(I, 'fer')); I.bloc((-l*.36+.68, -.12, .025), (.11, .07, .006), TI, .002, ton=C[ROUGE]); pose(I, O.livre_ouvert, l*.36, -.08, .002, .34, .24, 'papier', O.lignes); pose(I, O.encrier, l*.36-.24, .02, .002)
def colis(I, n=6, l=.9):
    """les colis du jour, ficelés, du plus grand au plus petit"""
    z = [0]*3
    for i in range(n): k = i % 3; w, p, h = (I.r.uniform(.24, .32) for _ in range(3)); h *= .75; w *= 1-.09*(i//3); pose(I, O.paquet, -l/2+l/3*(k+.5), -.18, z[k]+.002, w, p, h, ('kraft', '#c9b08a', '#b9956a', '#a9b7bd')[i % 4], (ROUGE, 'lin_', BLEU)[k], rz=u(I, .06)); z[k] += h+.005
def sacoche(I, k=1.0, c='cuir'):
    """la sacoche de tournée, pendue à sa patère"""
    I.nappe(lambda a, b: ((a-.5)*.4*k*(1-.12*b), -.05-.09*math.sin(a*math.pi)**.5*(1-.2*b), -.42*k-.3*k*b), 14, 8, TI, nu(I, c)); I.nappe(lambda a, b: ((a-.5)*.42*k, -.055-.1*math.sin(a*math.pi)**.5-.006, -.4*k-.19*k*b*(1-1.2*(a-.5)**2)), 14, 5, TI, nu(I, c, .75, .85)); I.boule((0, -.17, -.57*k), (.022, .01, .022), ME, 1, ton=C['laiton']); [I.tube([(s*.19*k, -.05, -.42*k), (s*.1*k, -.04, -.15*k), (0, -.03, -.01)], .012, TI, nu(I, c, .75, .85), 6, 2) for s in (-1, 1)]; [I.bloc((x*k, -.07, -.38*k), (.012, .13, .09), PA, .001, (0, u(I, .2), 0), ton=C['creme']) for x in (-.09, -.02, .06)]
def pigeonnier(I, l=1.5, h=1.5, nx=3, nz=3):
    """le pigeonnier du courrier pressé : neuf niches blanchies, la paille, les pigeons et leur petit rouleau à la patte"""
    p = .36; z0 = .55; [I.poutre((s*(l/2-.05), -p/2, 0), (s*(l/2-.05), -p/2, z0), .08, .08, B, .015, ton=nu(I, 'chene')) for s in (-1, 1)]; I.bloc((0, -.015, z0+h/2), (l, .02, h), B, .005, ton=nu(I, 'sombre')); w, q = l/nx, h/nz; [I.bloc((-l/2+w*i, -p/2, z0+h/2), (.03, p, h), B, .008, ton=nu(I, LIN_)) for i in range(nx+1)]; [I.bloc((0, -p/2-.02, z0+q*j), (l+.02, p+.06, .03), B, .008, ton=nu(I, LIN_)) for j in range(nz+1)]; [I.bloc((s*l*.27, -p/2, z0+h+.12), (l*.6, p+.14, .035), B, .01, (0, s*.36, 0), ton=nu(I, ROUGE)) for s in (-1, 1)]
    for i in range(nx):
        for j in range(nz):
            x, z = -l/2+w*(i+.5), z0+q*j+.016; I.bloc((x, -p-.0, z+.03), (w-.04, .02, .06), B, .005, ton=nu(I, LIN_)); [I.tube([(x+u(I, w*.35), -p*.5+u(I, .1), z+.012), (x+u(I, w*.4), -p*.6+u(I, .12), z+.03+u(I, .012))], .003, OS, nu(I, 'jaune'), 3) for _ in range(16)]
            if (i*2+j) % 5 != 1: c = ('#8f97a3', '#e6e2da', '#a78a78', '#6f7a8a', '#c9c3ba')[(i+j*2) % 5]; pose(I, oiseau, x+u(I, .05), -p*.6, z+.03, c, 'creme' if i % 2 else '#7f8f8a', OCRE, 1.05, rz=u(I, .7)); I.rond((x-.03, -p*.6-.0, z+.06), (x-.0, -p*.6, z+.06), .007, .007, 7, PA, ton=C[ROUGE])
def pendule(I, k=1.0, c='sombre', hh=(10, 10)):
    """une pendule de mur, à l'heure d'un pays (une petite plaque dessous)"""
    r = .13*k; I.rond((0, -.002, 0), (0, -.045, 0), r*1.18, r*1.12, 26, B, ton=nu(I, c)); I.rond((0, -.045, 0), (0, -.049, 0), r, r, 26, EM, ton=C['creme']); [I.boule((math.sin(a)*r*.82, -.05, math.cos(a)*r*.82), (.006*k, .002, .006*k), MA, 1, ton=C['noir']) for a in [i/12*tau for i in range(12)]]; [I.tube([(0, -.053, 0), (math.sin(a)*L*r, -.053, math.cos(a)*L*r)], .004*k, MA, C['noir'], 4) for a, L in ((hh[0]/12*tau, .5), (hh[1]/60*tau, .75))]; I.bloc((0, -.012, -r*1.18-.045), (.16*k, .01, .04), ME, .003, ton=C['laiton'])
def pendules(I, l=1.5, n=5): [pose(I, pendule, -l/2+l/n*(i+.5), 0, 0, (1.0, .85, 1.1, .9, 1.0)[i % 5], ('sombre', 'rouge', 'miel', 'chene', 'brun')[i % 5], ((2, 10), (5, 40), (8, 20), (11, 55), (7, 5))[i % 5]) for i in range(n)]
def monde_plat(I, l=1.9, h=1.05):
    """la carte du monde, deux ronds, les fils rouges de tous les voyages qu'il a préparés"""
    I.bloc((0, -.01, 0), (l+.06, .018, h+.06), B, .006, ton=nu(I, 'sombre')); I.bloc((0, -.022, 0), (l, .006, h), PA, .002, ton=C['parchemin']); r = h*.44; V_.pose_dessin(I, sum((D.rond(s*l*.25, 0, r+.012, 'brun', 36)+D.rond(s*l*.25, 0, r, '#8fb3bd', 36) for s in (-1, 1)), []), -.027)
    ter = lambda x, z, s: ns(x*3.1+s*7, z*3.4+s*3.3, 1.7) > .04
    for s in (-1, 1):
        n = 26
        for i in range(n):
            for j in range(n):
                x, z = (i-n/2+.5)*2*r/n, (j-n/2+.5)*2*r/n
                if math.hypot(x, z) < r*.95 and ter(x/r, z/r, s): I.ajoute([(s*l*.25+x+a*r/n*1.02, -.031, z+b_*r/n*1.02) for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 2, 3]], MA, C[('#8aa66a', '#d9b46a', '#b9835a', 'creme')[int((ns(x/r*1.4, z/r*1.4, s*5)+.5)*4) % 4]])
        [I.tube([(s*l*.25+math.sin(t)*r*k, -.033, math.cos(t)*r) for t in [i/16*math.pi for i in range(17)]], .0016, MA, C['brun'], 3) for k in (-.6, 0, .6)]
    P_ = [(-l*.25+.05, .05)]+[(s*l*.25+I.r.uniform(-.7, .7)*r, I.r.uniform(-.65, .65)*r) for s in (-1, 1) for _ in range(5)]; [I.boule((x, -.045, z), .009, EM, 1, ton=C[ROUGE if i else 'souci']) or (I.tube([(P_[0][0], -.043, P_[0][1]), ((x+P_[0][0])/2, -.05, (z+P_[0][1])/2-.03), (x, -.043, z)], .0022, TI, C[ROUGE], 4, 2) if i else None) for i, (x, z) in enumerate(P_)]
def globe(I, r=.3, h=1.15):
    """un globe de plancher, dans son berceau de laiton"""
    [I.tube([(math.cos(a)*r*.4, math.sin(a)*r*.4, h-r-.35), (math.cos(a)*r*.9, math.sin(a)*r*.9, .03)], [.03, .022], B, nu(I, 'rouge'), 9, 2) for a in (.4, 2.5, 4.6)]; I.rond((0, 0, h-r-.36), (0, 0, h-r-.02), .05, .03, 14, B, ton=nu(I, 'rouge')); I.nappe(lambda a, b: (math.cos(a*tau)*math.sin(b*math.pi)*r, math.sin(a*tau)*math.sin(b*math.pi)*r, h-r*0-.0+math.cos(b*math.pi)*r-.0), 48, 28, EM, lambda a, b: C['#7aa7b8'] if ns(math.cos(a*tau)*math.sin(b*math.pi)*1.6+4, math.sin(a*tau)*math.sin(b*math.pi)*1.6, math.cos(b*math.pi)*1.8) < .02 else nu(I, ('#93ad6c', '#dcbb74', '#c08a5c')[int(b*7) % 3], .97, 1.03), True); I.tube([(0, math.sin(t)*r*1.08, h+math.cos(t)*r*1.08) for t in [i/24*math.pi*1.0 for i in range(25)]], .012, ME, nu(I, 'laiton'), 7)
def valise(I, l=.62, h=.42, p=.2, c='cuir', k0=0, couche=False):
    """une valise prête, ses courroies, ses étiquettes de pays où il n'est jamais allé"""
    with I.dans(T((0, 0, p/2)) @ R(math.pi/2, 4, 'X') @ T((0, 0, -h/2+.0)) if couche else Matrix.Identity(4)):
        I.bloc((0, 0, h/2), (l, p, h), TI, .035, ton=nu(I, c)); [I.bloc((x*l, 0, h/2), (.035, p+.012, h+.012), TI, .01, ton=nu(I, c, .6, .7)) for x in (-.28, .28)]; [I.boule((sx*(l/2-.02), sy*(p/2-.02), sz*(h/2-.02)+h/2), .035, ME, 1, ton=nu(I, 'laiton')) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; I.tube([(-.07, 0, h), (-.06, 0, h+.045), (.06, 0, h+.045), (.07, 0, h)], .011, TI, nu(I, c, .6, .7), 7, 2); [V_.pose_dessin(I, D.tr(vue(k0+i, .1, .07), -.05, -.035), -p/2-.003, T((x*l, 0, h*z)) @ R(a, 4, 'Y')) for i, (x, z, a) in enumerate(((0, .62, .1), (-.0, .3, -.15), (.4, .5, .2)))]
def souvenir(I, k=0):
    """les souvenirs commandés par la poste : une pyramide, un éléphant, un masque, une boule de neige, un moulin, un coquillage, un phare, une poupée"""
    k %= 8
    if k == 0: [I.bloc((0, 0, .012+.022*i), (.15-.026*i, .15-.026*i, .023), PI if 'PI' in globals() else MA, .003, ton=nu(I, '#d9b878')) for i in range(6)]
    if k == 1: c = nu(I, '#8a9298'); I.boule((0, 0, .085), (.05, .07, .05), EM, 2, ton=c); I.boule((0, -.075, .1), (.034, .034, .038), EM, 2, ton=c); [I.tube([(sx*.028, y, .06), (sx*.028, y, .003)], .016, EM, c, 9) for sx in (-1, 1) for y in (-.04, .04)]; I.tube([(0, -.1, .1), (0, -.125, .05), (0, -.145, .055), (0, -.155, .08)], [.014, .01, .008, .006], EM, c, 7, 2); [I.boule((sx*.04, -.06, .11), (.028, .006, .034), EM, 2, ton=c) for sx in (-1, 1)]; I.bloc((0, .0, .135), (.07, .08, .012), TI, .004, ton=C[ROUGE])
    if k == 2: I.boule((0, 0, .13), (.062, .03, .1), B, 3, ton=nu(I, '#7a4a2c')); I.bloc((0, 0, .015), (.1, .06, .03), B, .006, ton=nu(I, 'sombre')); [I.boule((s*.024, -.027, .15), (.013, .008, .007), EM, 1, ton=C['creme']) for s in (-1, 1)]; I.boule((0, -.032, .12), (.009, .014, .026), B, 1, ton=nu(I, '#7a4a2c')); I.boule((0, -.027, .075), (.02, .007, .01), EM, 1, ton=C[ROUGE]); [I.tube([(s*.05, -.012, .18-.02*i), (s*.03, -.027, .19-.02*i)], .004, EM, C[OCRE], 4) for s in (-1, 1) for i in range(3)]
    if k == 3: I.tour([(.05, 0), (.052, .03), (.04, .036)], 18, B, ton=nu(I, 'rouge')); I.boule((0, 0, .085), .055, VE if 'VE' in globals() else EM, 3, ton=C['#dfeaf0']) if False else I.boule((0, 0, .08), .054, EM, 3, ton=C['#c9dfea']); I.ajoute([(-.02, -.05, .06), (.02, -.05, .06), (0, -.055, .1)], [[0, 1, 2]], MA, C['#3a6a45'])
    if k == 4: I.tour([(.045, 0), (.03, .13), (.032, .135), (.003, .17)], 14, EM, ton=C['creme']); [I.bloc((math.cos(a)*.05, -.045, .13+math.sin(a)*.05), (.1, .004, .022), B, .001, (0, -a, 0), ton=nu(I, ROUGE)) for a in (.4, .4+math.pi/2, .4+math.pi, .4+math.pi*1.5)]
    if k == 5: I.tube([(math.cos(i*.55)*.05*(1-i/22), math.sin(i*.55)*.05*(1-i/22), .035+i*.0045) for i in range(21)], [.034*(1-i/23) for i in range(21)], EM, nu(I, '#e9c3a5'), 10, 1)
    if k == 6: I.tour([(.045, 0), (.03, .16), (.036, .165), (.036, .172), (.022, .174), (.022, .205), (.028, .208), (.002, .235)], 16, EM, ton=C['creme']); [I.tour([(.0425-.0095*i, 0), (.04-.0095*i, .028)], 16, EM, (0, 0, .025+.05*i), ton=C[ROUGE]) for i in range(3)]
    if k == 7: [I.tour([(.001, 0), (.04*q, .01*q), (.045*q, .05*q), (.03*q, .09*q), (.032*q, .115*q), (.02*q, .145*q), (.001, .15*q)], 18, EM, (x, 0, 0), ton=nu(I, c)) or I.boule((x, -.028*q, .112*q), (.018*q, .008*q, .018*q), EM, 2, ton=C['#f0d2b0']) for x, q, c in ((-.05, 1.1, ROUGE), (.03, .8, OCRE), (.085, .55, BLEU))]
def charrette(I):
    """la charrette de la tournée, chargée au carré"""
    I.bloc((0, 0, .42), (.6, .95, .05), B, .012, ton=nu(I, BLEU)); [I.bloc((s*.3, 0, .55), (.03, .95, .24), B, .01, ton=nu(I, BLEU)) or I.poutre((s*.27, -.45, .42), (s*.24, -1.0, .62), .045, .045, B, .014, ton=nu(I, 'miel')) or I.poutre((s*.27, -.4, 0), (s*.27, -.4, .42), .05, .05, B, .012, ton=nu(I, 'miel')) for s in (-1, 1)]; I.bloc((0, .47, .55), (.6, .03, .24), B, .01, ton=nu(I, BLEU))
    for s in (-1, 1): [I.tube([(s*.37, .15+math.cos(a)*.3, .3+math.sin(a)*.3) for a in [i/22*tau for i in range(22)]], .024, B, nu(I, 'miel'), 7, 0, True)]; [I.tube([(s*.37, .15, .3), (s*.37, .15+math.cos(a)*.3, .3+math.sin(a)*.3)], .013, B, nu(I, 'miel'), 6) for a in [i/8*tau for i in range(8)]]; I.rond((s*.33, .15, .3), (s*.42, .15, .3), .045, .04, 10, B, ton=nu(I, 'sombre'))
    for i, (x, y, z, w, p_, h) in enumerate(((-.14, .22, .445, .26, .34, .24), (.15, .24, .445, .26, .3, .2), (-.13, -.18, .445, .28, .32, .18), (.15, -.16, .445, .24, .34, .26), (-.12, .2, .69, .22, .26, .15), (.14, .2, .65, .2, .24, .16), (-.12, -.18, .63, .2, .22, .14))): pose(I, O.paquet, x, y, z, w, p_, h, ('kraft', '#c9b08a', '#a9b7bd', '#b9956a')[i % 4], (ROUGE, 'lin_', BLEU)[i % 3])
def tourniquet(I, h=1.65):
    """le tourniquet à cartes postales : il tourne, bien sûr"""
    [I.poutre((math.cos(a)*.3, math.sin(a)*.3, .02), (0, 0, .1), .06, .05, B, .014, ton=nu(I, 'sombre')) for a in [i/4*tau for i in range(4)]]; I.rond((0, 0, .05), (0, 0, h), .025, .02, 10, B, ton=nu(I, 'chene')); I.boule((0, 0, h+.03), .045, ME, 2, ton=nu(I, 'laiton')); k = 0
    for f in range(4):
        with I.dans(R(f*math.pi/2+.3, 4, 'Z')):
            I.bloc((0, -.13, (h+.3)/2), (.27, .012, h-.42), B, .004, ton=nu(I, BLEU))
            for j in range(9): z = .42+.135*j; [pose(I, carte_postale, x, -.15, z, k+i*3, .115, .085) for i, x in enumerate((-.065, .065))]; I.tube([(-.13, -.165, z-.05), (.13, -.165, z-.05)], .004, ME, nu(I, 'laiton'), 5); k += 5
def sacs_courrier(I, n=3):
    """les sacs de courrier, bouche nouée, un tampon dessus"""
    for i in range(n): x, y, r_ = ((-.2, .04, .2), (.22, .06, .18), (.02, -.24, .17))[i]; I.tour([(r_*.8, .001), (r_*1.05, .1), (r_*.95, .32), (r_*.5, .46), (r_*.22, .5), (r_*.36, .58), (.003, .55)], 16, TI, (x, y, 0), ton=nu(I, LIN_, .9, 1.0), irr=.06); I.tube([(x+math.cos(a)*r_*.25, y+math.sin(a)*r_*.25, .5) for a in range(7)], .009, TI, nu(I, ROUGE), 5, 0, True); V_.pose_dessin(I, D.trait([(-.05, .035), (0, -.01), (.05, .035), (.05, -.035), (-.05, -.035), (-.05, .035)], .009, BLEU, 1), y-r_*1.03, T((x, 0, .2)))
def ecritoire(I):
    """le pupitre du public : on y écrit debout, plume attachée, papier à lettres et pot de colle"""
    [I.poutre((sx*.38, sy*.22, 0), (sx*.36, sy*.2, .95), .06, .06, B, .014, ton=nu(I, 'chene')) for sx in (-1, 1) for sy in (-1, 1)]; [I.poutre((sx*.37, -.2, .2), (sx*.37, .2, .2), .045, .045, B, .01, ton=nu(I, 'chene')) for sx in (-1, 1)]; I.bloc((0, 0, .84), (.84, .5, .1), B, .012, ton=nu(I, BLEU))
    with I.dans(T((0, 0, .98)) @ R(.2, 4, 'X')): I.bloc((0, 0, 0), (.92, .6, .035), B, .012, ton=nu(I, 'chene')); [pose(I, enveloppe, x, y, .02, .15, .1, c, rz=a) for x, y, c, a in ((-.28, .05, 'creme', .1), (-.24, .08, LIN_, -.2), (.3, -.1, '#dcb9ab', .3))]; I.bloc((.03, -.03, .021), (.21, .27, .003), PA, .001, (0, 0, .08), ton=C['papier']); [I.bloc((.03, .06-.03*i, .0235), (.15-.02*(i % 3), .004, .001), MA, .0004, (0, 0, .08), ton=C['encre'] if 'encre' in C else C['noir']) for i in range(5)]
    pose(I, O.encrier, .33, .2, 1.04); pose(I, O.plume, .3, .1, 1.04, rz=1.2)
def rang_souvenirs(I, l=1.4, n=8, k0=0): [pose(I, souvenir, -l/2+l/n*(i+.5), -.12, .001, k0+i, rz=u(I, .3)) for i in range(n)]
def maquette_bateau(I, k=1.0):
    """le bateau du grand départ : coque, trois mâts, toutes voiles dehors"""
    I.nappe(lambda a, b: ((a-.5)*.8*k*(.8+.2*b), math.sin(b*math.pi-math.pi/2)*0+(-1 if b < .5 else 1)*.0+math.cos(b*math.pi)*-.1*k*math.sin(a*math.pi)**.6, .1*k+(.1*k)*(1-math.sin(b*math.pi))+.05*k*abs(a-.5)**2*4), 22, 12, B, lambda a, b: nu(I, '#7a4526') if .2 < b < .8 else C['creme']); I.bloc((0, 0, .175*k), (.62*k, .15*k, .012*k), B, .003, ton=nu(I, 'miel')); [I.bloc((x*k, 0, .04*k), (.03*k, .14*k, .08*k), B, .006, ton=nu(I, 'sombre')) for x in (-.18, .18)]
    for x, h in ((-.22, .46), (0, .58), (.22, .42)): I.tube([(x*k, 0, .17*k), (x*k, 0, (.17+h)*k)], .007*k, B, nu(I, 'chene'), 7); [I.nappe(lambda a, b: ((x+.04*math.sin(a*math.pi)*math.sin(b*math.pi)+.006)*k, (a-.5)*w*k, z*k+b*hh*k), 10, 6, TI, lambda a, b: C['creme'] if int(b*6) % 3 else C[ROUGE]) for z, w, hh in ((.23, .3, .17), (.42, .22, h*.26))]; I.nappe(lambda a, b: ((x-.09*a)*k, 0, (.17+h+.005-.05*b*(1-a))*k), 5, 3, TI, C[ROUGE])
def salle(b, I):
    A, U = pieces_de(b, I, 'poste'); S = Vie(I, b, A); r = I.r; X, Y, H = S.X, S.Y, S.H; xs = -(X-b['el'])
    A.b = [q for q in A.b if q[3] != 'atre']; A.zones = [rect(-2.4, -.6, -Y, -Y+1.4), rect(xs-.1, xs+.8, Y-1.05, Y)]; A.cibles = [(-1.5, -Y+.8), (xs+.6, Y-.5), (-1.4, -.4), (.2, -.6), (1.7, -1.9)]; S.occ += [('v', -X, xs+.1, 0, H)]
    coque(S, ('planches', '#b59a78'), '#3f5870', '#7391a3', {'v':'#7391a3', 'g':'#7391a3', 'd':'#93493f', 'a':'#93493f'}, '#2c4358', .95, '#5a4030', '#a88460', (-1.5, 1.3), .9, 2, .17, solives=('#6a4a34', '#3f5f78', '#6a4a34', '#8f4a3c'))
    frises(S, 'avgd', .95, lambda I, L: D.filet(I, L, 0, .035, ROUGE)); frises(S, 'avgd', .5, suite((D.tr([([(-.09, -.055), (.09, -.055), (.09, .055), (-.09, .055)], LIN_)]+D.trait([(-.09, .055), (0, -.01), (.09, .055)], .01, BLEU, 1), 0, 0), D.losange(.05, .08, LIN_)), .26)); frises(S, 'avgd', 2.24, suite((D.oiseau(.075, BLEU, ROUGE), D.rond(0, 0, .022, OCRE, 8), D.tr(D.oiseau(.075, GRIS, BLEU), 0, 0), D.rond(0, 0, .022, ROUGE, 8)), .27))
    S.contre('d', .1, cheminee_u, 1.6, .8, H, 1.5, H-.06, .7, '#dcd2bd', 'chene', n='#cheminee'); S.monte(X-1.1, .1, .8, 24, (1, .58, .26))
    S.sol(casier_lettres, -2.05, .3, 0, 2.7, .36, 2.35, 2.65, 2.0, 11, 8, dy=-.18, nom='casier'); S(dos, -2.05, .31, .003, 180, 2.6, 1.95, '#5a4030', ('boites', 'paquets', 'livres'), 5); S.occ += [('g', -.15, .35, 0, 2.3), ('g', -1.45, -.7, 0, 1.0)]; S.contre('v', 2.62, pigeonnier, 1.4, .42, 2.3, 1.24, 1.42, jeu=.12); S.sol(guichet, -1.95, -1.08, 0, 2.95, .66, 1.98, 2.9, nom='guichet')
    ht = S.sol(O.table_u, -1.6, 1.5, 0, 1.8, .85, .8, 1.75, .84, .78, nom='table de tri'); S(tri, -1.6, 1.5, ht+.004, 180, 1.7, .8); S.sol(O.tabouret_u, -.35, 1.5, 0, .36, .36, .5, nom='tabouret')
    S.contre('a', 2.95, colis, .95, .4, 1.2, 9, .92); S.contre('d', -1.42, O.banc_u, 1.05, .38, .5, 1.0, .45, centre=True, n='banc'); S.sol(ecritoire, 1.15, -2.55, 0, 1.0, .7, 1.2, nom='ecritoire'); pass
    S.place([('d', -2.0), ('v', .2)], (1.72, 1.62, 1.55), monde_plat, 1.85, .55, .55, 1.7, .95); S.place([('v', 2.75), ('a', -.35)], (1.8,), sacoche, .5, .85, .05); S.place([('a', -.35), ('a', -2.9)], (1.8,), sacoche, .5, .85, .05, .9, 'rouge')
    for x, f, *k in ((-2.75, colis, 6, .8), (-1.75, O.tonneau, .22, .56, 'embleu'), (-1.2, O.panier, .19, .2, True, 'racine')): S(f, x, Y-(.12 if f is colis else .5), .003, 0, *k)
    A.bloque(rect(-3.2, -.95, Y-.9, Y), 0, .7, 'reserve'); menage_u(S, 'd', 2.95); S.rideaux((LIN_, BLEU)); PT = [(enveloppe, .1, .15, .1), (O.paquet, .13, .2, .14, .1), (O.paquet, .11, .16, .12, .12, '#c9b08a', ROUGE), (O.pile_livres, .14, 4), (O.bougie, .07, .12, .018), (O.encrier, .05), (souvenir, .1, 6), (souvenir, .1, 4), (D.bocal_vide, .08, .055, .16), (O.rouleau, .2, .34, .028, ROUGE)]
    S.bords(('boites', 'livres', 'paquets', 'gres', 'vides', 'boites'), PT, ('etagere', 'etagere', 'armoire'), ('commode', 'coffre', 'commode'), BLEU if False else None, motif=D.tr(D.oiseau(.12, ROUGE, OCRE), 0, 0), cols=(BLEU, ROUGE, LIN_)); etal_ = None
    S.garnir([(cadre_timbres, .72, .32, .3, (1.45, 1.75), .62, .5, 1), (pendules, 1.6, .26, .2, (1.95,), 1.5, 5), (cadre_timbres, .6, .3, .28, (1.45, 1.75), .5, .42, 4), (planche_pleine, .75, .24, .36, (1.45, 1.7), .75, .2, ('boites', 'paquets', 'vides')), (cadre_u, .5, .22, .22, (1.5, 1.8))], maxi=20); S.comble(('boites', 'livres', 'paquets', 'gres', 'vides'), [(cadre_timbres, .42, .22, .2, (1.5, 1.8), .34, .3, 3), (cadre_timbres, .42, .22, .2, (1.5, 1.8), .34, .34, 5), (pendule, .32, .22, .18, (1.6, 1.95), .9, 'miel', (1, 35))], 24)
    S.milieu([(charrette, .8, 1.3, .85), (tourniquet, .62, .62, 1.7), (sacs_courrier, .75, .7, .6), (gueridon_u, .76, .76, .95, (LIN_, BLEU)), (plante_u, .5, .5, 1.3)])
    with I.obj('cartes postales'): corde_cartes(I, (-X+.3, -2.2, H-.36), (X-.3, -2.2, H-.36), 17, .06, 0); corde_cartes(I, (.8, -Y+.4, H-.42), (.9, 1.2, H-.42), 10, .1, 3)
    S(tapis_u, -1.5, -2.35, .004, 0, .95, 1.4, (BLEU, LIN_, ROUGE, OCRE)); S(tapis_u, 1.6, .75, .004, 90, 1.1, 1.7, (ROUGE, LIN_, BLEU, OCRE)); S.coins([(O.panier, .42, .42, .35, .18, .24, True, 'racine'), (O.seau, .34, .34, .3, .13, .24, False), (D.caisse_bocaux, .56, .36, .3, 4, 2, .055, .17)]); S.pend([(panier_pendu, .5, .14, .12), (O.bouquet_pendu, .36, 'lavande', .3)], 5)
    for x, y in ((-2.9, -.35), (-.9, -.45), (1.3, -2.6), (-1.6, 2.1), (1.2, .7)): S.lampe(x, y, H-.29, 25, .32, .1, c=(1, .74, .44))
    S.monte(-1.4, -2.8, 2.2, 11, (1, .74, .44)); S.monte(2.5, 1.9, 2.1, 9, (1, .74, .44)); S.jour(7); S.fini(); L2 = chambre(U, b, I); return [(p, e*.75, c) for p, e, c in S.lum]+[((x, y, z+U.z), e*.75, c) for (x, y, z), e, c in L2], [A, U]
def chambre(U, b, I):
    I.T = Matrix.Identity(4); S = Vie(I, b, U, b['wi'], b['dsi'], b['H2']); r = I.r; X, Y, H = S.X, S.Y, S.H; U.zones = [rect(-X, -X+.95, Y-1.2, Y)]; U.cibles = [(-X+.55, Y-.9), (-.5, -.6), (1.8, -1.6), (-1.9, -1.2)]
    murs(S, '#5f8597', 1, True, (), {'v':'#5f8597', 'g':'#b5654f', 'd':'#c4a97e', 'a':'#5f8597'}, '#2c4358', .85); plinthes(S, '#4a3424', .15); plafond_haut(S, '#9db0b6', '#5a4030'); frises(S, 'avgd', .85, lambda I, L: D.filet(I, L, 0, .03, OCRE)); frises(S, 'avgd', .42, suite((D.trait([(-.13, 0), (-.06, .035), (0, 0), (.06, .035), (.13, 0)], .016, '#a9c3cc', 4), D.tr(D.trait([(-.13, 0), (-.06, .035), (0, 0), (.06, .035), (.13, 0)], .016, '#6f95a5', 4), 0, .07)), .16)); frises(S, 'avgd', 2.06, suite((D.etoile(.045, OCRE, 8, .4), D.rond(0, 0, .014, BLEU, 7), D.lune(.05, BLEU), D.rond(0, 0, .014, ROUGE, 7)), .24))
    # le lit fait au carré, la table des timbres, le globe, les valises prêtes depuis dix ans
    S.contre('v', X-.8, lit_u, 1.15, 2.05, 1.2, 1.05, 1.95, (BLEU, 'creme', ROUGE), centre=True, n='lit'); S.contre('v', X-1.75, commode_u, .5, .42, .62, .46, .58, .38); S(pendule, X-1.75, Y-.3, .8, 0, .9, 'rouge', (6, 0)) if False else S(O.lampe, X-1.75, Y-.25, .605, 0); S.monte(X-1.75, Y-.6, 1.2, 7)
    S.contre('a', .0, O.table_u, 1.74, .84, .82, 1.6, .7, .78, centre=True, n='table aux timbres'); y = -Y+.4
    for f, dx, dy, a, *k in ((O.livre_ouvert, 0, .06, 180, .5, .34, 'papier'), (O.lampe, -.6, -.12, 0), (O.lunettes, .4, .1, 160), (O.pinceaux if False else D.pinceaux, .62, -.12, 0, 5), (enveloppe, .42, -.1, 20, .15, .1), (souvenir, -.42, -.15, 180, 3)): S(f, dx, y+dy, .79, a, *k)
    [S(lambda I, k=k: V_.pose_dessin(I, D.tr(vue(k, .05, .058), -.025, -.03), 0, R(-math.pi/2, 4, 'X')), -.16+.075*(k % 5)+(.05 if k % 5 > 1 else 0), y+.0+.09*(k//5), .808, 180) for k in range(10)]; S.sol(O.chaise_u, .05, -Y+1.12, 180, .46, .46, .95, nom='chaise'); S.sol(globe, 1.35, -1.55, 0, .68, .68, 1.5, .29, 1.12); S.monte(0, -Y+.9, 1.5, 9)
    for z in (1.2, 1.6): console(S, 'g', -2.2, .2, z, .25, 'chene'); S(rang_souvenirs, -X+.03, -1.0, z+.004, 90, 2.2, 11, int(z*10) % 8)
    S.occ.append(('g', -2.3, .3, .95, 1.95)); S.contre('g', -1.0, O.coffre, 1.3, .52, .52, 1.25, .48, .46, False, 'sombre', centre=True); S(valise, -X+.3, -1.3, .5, 90, .55, .36, .18, 'rouge', 2, False) if False else None
    S.contre('a', 2.4, lambda I: (pose(I, valise, -.25, -.2, 0, .7, .46, .22, 'cuir', 0), pose(I, valise, .45, -.2, 0, .5, .38, .2, BLEU, 3), pose(I, valise, -.25, -.2, .465, .58, .34, .2, 'rouge', 5)), 1.45, .45, .95, n='valises', jeu=.09); S.contre('d', -1.65, commode_u, 1.0, .5, .82, .95, .78, .46); S(maquette_bateau, X-.28, -1.65, .785, 90, .95)
    S.place([('d', 1.3), ('d', -1.65), ('g', 1.6)], (1.65, 1.6), monde_plat, 1.62, .46, .44, 1.5, .8); S.rideaux(('creme', ROUGE)); PT = [(souvenir, .12, k) for k in range(8)]+[(O.pile_livres, .14, 4), (valise, .3, .5, .3, .16, 'cuir', 1), (O.bougie, .07, .12, .018), (O.livre_couche, .14)]
    S.bords(('livres', 'boites', 'livres', 'gres'), PT, ('etagere', 'armoire'), ('commode', 'coffre'), motif=D.etoile(.1, OCRE, 8, .4)); S.garnir([(cadre_timbres, .72, .32, .3, (1.35, 1.5), .62, .5, 2), (cadre_timbres, .5, .26, .24, (1.35, 1.55), .4, .36, 6), (cadre_timbres, .5, .26, .24, (1.35, 1.55), .4, .36, 0), (pateres_u, .75, 1.0, .1, (1.7,), 3), (pendule, .36, .26, .2, (1.5, 1.7), 1.1, 'sombre', (3, 25))], maxi=20); S.comble(('livres', 'boites', 'gres'), [(cadre_timbres, .4, .2, .2, (1.4, 1.65), .32, .3, k) for k in (1, 4, 7)], 18, (1.45, 1.75), (1.3, 1.5, 1.7))
    S.milieu([(fauteuil_u, .85, .85, 1.3, ROUGE, 'creme'), (gueridon_u, .76, .76, .95, ('creme', ROUGE)), (tourniquet, .62, .62, 1.6, 1.5), (plante_u, .5, .5, 1.3), (coussins_u, 1.2, 1.2, .16, (BLEU, 'creme', OCRE))])
    with I.dans(T((0, 0, U.z))), I.obj('cartes postales'): corde_cartes(I, (-1.4, -Y+.3, H-.4), (-1.3, 1.6, H-.4), 13, .1, 2); corde_cartes(I, (1.9, -Y+.3, H-.4), (1.8, .9, H-.4), 11, .1, 5)
    S(tapis_u, -.3, -.75, .024, 90, 1.4, 2.1, ('#35506a', 'creme', OCRE, ROUGE)); S.coins([(O.sabots, .3, .3, .12), (O.panier, .4, .4, .3, .17, .2, False, 'miel')])
    for x, y in ((-.6, -.2), (2.2, .2), (-2.3, .4)): S.lampe(x, y, H-.3, 22, .3, .09, .12)
    S.monte(-2.6, -2.4, 1.9, 8, (1, .74, .44)); S.jour(5); S.fini(); return S.lum
