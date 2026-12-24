"""Ce qu'on laisse autour des maisons d'un village (Romain, 24 décembre) : du foin, des pelles, des tonneaux, des bûches, du linge… Origine au pied de l'objet, l'avant vers -y ; « contre le mur » = le mur est en y = 0."""
import math
from objets import *
import objets2 as O2, objets3 as O3
from salles import pose
from mathutils import noise
def fagot(I, L=.95, r=.16, c='#6f5640'):
    """du petit bois lié pour le four, couché selon x"""
    n = 26; [I.tube([(-L/2+u(I, .1), math.cos(a)*r*q, r+math.sin(a)*r*q), (0, math.cos(a)*r*q*.8, r*.92+math.sin(a)*r*q*.8), (L/2+u(I, .1), math.cos(a)*r*q*1.1, r+math.sin(a)*r*q*1.1)], [.014, .012, .007], B, nu(I, c, .7, 1.2), 5, 1) for a, q in [(i*2.4, math.sqrt((i+.5)/n)) for i in range(n)]]
    [I.tube([(x, math.cos(a)*r*.88, r*.95+math.sin(a)*r*.88) for a in [i/12*tau for i in range(12)]], .011, B, nu(I, '#94785a'), 5, 0, True) for x in (-L*.16, L*.2)]
def fagots(I, n=5):
    p = [(0, 0, 0), (.02, -.34, 0), (-.03, .02, .27), (0, -.32, .27), (.03, -.16, .54), (.02, -.68, 0), (-.02, -.6, .27)]; [pose(I, fagot, p[k][0], p[k][1]-.2, p[k][2], .95*I.r.uniform(.9, 1.1), rz=u(I, .05)) for k in range(n)]
def fagots_debout(I, n=3):
    """appuyés au mur, debout"""
    for k in range(n):
        with I.dans(T((-.36*(n-1)/2+.36*k, -.3, .02)) @ R(-.2, 4, 'X') @ R(-math.pi/2, 4, 'Y') @ T((.5, 0, -.15))): fagot(I, 1.05*I.r.uniform(.85, 1.1), .14)
def bucher(I, L=1.8, h=1.1, p=.42, toit=True):
    """le bûcher contre le mur, sous son petit toit de planches"""
    y0 = -.06; [I.poutre((s*(L/2+.06), y0-p+.04, 0), (s*(L/2+.06)+u(I, .02), y0-p+.04, h+.2), .07, .07, B, .015, ton=nu(I, '#7a6550')) for s in (-1, 1)]; [I.rond((-L/2, y0-p*q, .03), (L/2, y0-p*q, .03), .035, .03, 7, B, ton=nu(I, '#6a5644')) for q in (.25, .8)]; r0 = .07; z = .07+r0; k = 0
    while z < h:
        x = -L/2+r0*(1.05 if k % 2 == 0 else 1.9)
        while x < L/2-r0*.6:
            r = r0*I.r.uniform(.72, 1.18); q = nu(I, ('#7d644c', '#6b5340', '#8d7359', '#5c4838')[I.r.randrange(4)]); yy = y0-u(I, .025); zz = z+u(I, .012); I.rond((x, yy-p*.5+p*.47, zz), (x+u(I, .01), yy-p*.5-p*.47, zz), r, r*.96, 8, B, ton=q); I.rond((x, yy-p*.5-p*.47, zz), (x, yy-p*.5-p*.475, zz), r*.84, r*.82, 8, B, ton=nu(I, '#c2a071', .8, 1.1)); x += r+r0*.98
        z += r0*1.72; k += 1
    if toit:
        for i in range(max(3, round(L/.3))): n = max(3, round(L/.3)); x = -L/2-.14+(L+.28)*(i+.5)/n; I.bloc((x, y0-p*.5-.03, h+.27+u(I, .008)), ((L+.28)/n-.012, p+.3, .035), B, .01, (.28, 0, u(I, .02)), ton=nu(I, '#85735e', .75, 1.1))
        [I.boule((u(I, L*.5), y0-p*.5+u(I, .2), h+.29), (.09, .08, .03), MA, 1, .3, ton=nu(I, '#69703f')) for _ in range(5)]
def linge_corde(I, L=3.2, k=0, h=1.95):
    """la corde à linge : des chemises de lin, des draps bis, deux perches fourchues"""
    for s in (-1, 1): I.tube([(s*L/2, 0, -.25), (s*(L/2+.03), .02, h*.5), (s*L/2, 0, h)], [.04, .035, .03], B, nu(I, '#7a6249'), 7, 2); [I.tube([(s*L/2, 0, h), (s*L/2+q*.07, 0, h+.12)], [.025, .015], B, nu(I, '#7a6249'), 6) for q in (-1, 1)]
    zc = lambda x: h-.02-.16*(1-(2*x/L)**2); I.tube([(x, 0, zc(x)) for x in [-L/2+L*i/12 for i in range(13)]], .007, TI, nu(I, '#a99a7c'), 5); x = -L/2+.25; q = k; cs = ('#d6ccb4', '#c9bb9b', '#b9ab8e', '#d9d0bd', '#a8957a', '#97856c')
    while x < L/2-.35:
        t = ('drap', 'chemise', 'torchon', 'braies')[(q*7+3) % 4 if q % 3 else 1]; c = cs[(q*5+k) % 6]; l = {'drap':.95, 'chemise':.55, 'torchon':.36, 'braies':.42}[t]; H = {'drap':1.15, 'chemise':.7, 'torchon':.5, 'braies':.72}[t]; q += 1; f = I.r.uniform(0, 6)
        if x+l > L/2-.1: l = L/2-.12-x
        if l < .25: break
        xm = x+l/2; W = lambda a, b: .05*math.sin(a*9+f)*b+.06*b*math.sin(f+a*3)
        if t in ('drap', 'torchon'): I.nappe(lambda a, b: (x+a*l, W(a, b), zc(x+a*l)-b*H), 14, 9, TI, lambda a, b: nu(I, c, .94, 1.04))
        elif t == 'chemise': I.nappe(lambda a, b: (xm+(a-.5)*l*.62*(1+.2*b), W(a, b), zc(xm)-b*H), 10, 9, TI, nu(I, c)); [I.nappe(lambda a, b, s=s: (xm+s*(l*.3+a*l*.32), W(a, .4)+.01, zc(xm)-.02-a*.34-b*.17), 6, 4, TI, nu(I, c, .88, .98)) for s in (-1, 1)]
        else: [I.nappe(lambda a, b, s=s: (xm+s*l*.02+s*a*l*.42, W(a, b), zc(xm)-b*H), 6, 9, TI, nu(I, c)) for s in (-1, 1)]
        for a in (.12, .88): I.bloc((x+a*l, 0, zc(x+a*l)+.01), (.014, .03, .07), B, .004, ton=nu(I, '#b39468'))
        x += l+I.r.uniform(.06, .22)
def cage_poules(I, l=.95, p=.6, h=.62, dedans=2):
    """la cage d'osier et ses poules"""
    from ferme_betes import poule
    m = 13; [I.tube([(-l/2, -p/2+p*j, z), (l/2, -p/2+p*j, z)], .02, B, nu(I, '#7a6249'), 6) for j in (0, 1) for z in (.05, h)]; [I.tube([(s*l/2, -p/2, z), (s*l/2, p/2, z)], .02, B, nu(I, '#7a6249'), 6) for s in (-1, 1) for z in (.05, h)]; [I.rond((-l/2+l*i/m, y, .03), (-l/2+l*i/m, y, h+.02), .009, .008, 5, B, ton=nu(I, '#94785a')) for i in range(m+1) for y in (-p/2, p/2)]; [I.rond((s*l/2, -p/2+p*i/7, .03), (s*l/2, -p/2+p*i/7, h+.02), .009, .008, 5, B, ton=nu(I, '#94785a')) for i in range(1, 7) for s in (-1, 1)]
    I.bloc((0, 0, .03), (l, p, .03), B, .006, ton=nu(I, '#7a6249')); [I.rond((-l/2, -p/2+p*(i+.5)/9, h+.015), (l/2, -p/2+p*(i+.5)/9, h+.015), .01, .01, 5, B, ton=nu(I, '#94785a')) for i in range(9)]; O3.paille_sol(I, l*.8, p*.7, 40, .05); [pose(I, poule, -l*.22+l*.42*k, u(I, .08), .05, ('#a5673f', '#cbbfa8', '#5c4a3c')[k % 3], .85, rz=u(I, 1.5)) for k in range(dedans)]
def chevre_scie(I):
    """la chèvre à scier le bois, une bûche dessus, la scie posée"""
    for x in (-.32, .32): [I.poutre((x, s*.33, 0), (x, -s*.2, .92), .06, .06, B, .012, ton=nu(I, '#7a6249')) for s in (-1, 1)]
    I.rond((-.32, 0, .42), (.32, 0, .42), .03, .03, 7, B, ton=nu(I, '#7a6249')); I.rond((-.75, 0, .74), (.7, .01, .75), .1, .09, 10, B, ton=nu(I, '#6b5340')); [I.rond((x, 0, .745), (x+s*.006, 0, .745), .085, .085, 10, B, ton=nu(I, '#c2a071')) for x, s in ((-.75, -1), (.7, 1))]
    [I.boule((u(I, .4), -.3+u(I, .3), .006), (.05, .04, .012), B, 1, .3, ton=nu(I, '#cdae7d')) for _ in range(14)]
def banc_pierre(I, l=1.5):
    [I.bloc((s*l*.34, 0, .2), (.26, .34, .42), P, .05, (0, 0, u(I, .05)), ton=nu(I, '#a3957d')) for s in (-1, 1)]; I.bloc((0, 0, .46), (l, .42, .13), P, .05, (u(I, .012), u(I, .012), 0), ton=nu(I, '#b3a58c'))
def montoir(I): [I.bloc((-.26*k, 0, .14+.1*k-.05), (.42, .55, .2+.2*k), P, .05, ton=nu(I, '#a3957d', .85, 1.05)) for k in (0, 1, 2)]
def fumier(I, l=1.7, p=1.2, h=.7):
    O3.tas_foin(I, l, p, h, '#6b5539')
    with I.dans(T((.1, -.1, h*.55)) @ R(.25, 4, 'X')): O3.fourche(I, 1.35)
def baquet(I, r=.34, h=.34, eau=True):
    O2.tonneau_ouvert(I, r, h, (.16, .19, .17), 'gris') if eau else O2.tonneau_ouvert(I, r, h, (.3, .26, .2), 'gris')
def pierres_en_tas(I, n=16, c=('#a99a82', '#8c8375', '#b9ab92', '#7f776b')):
    for i in range(n): a = i*2.4; q = math.sqrt((i+.5)/n)*.55; k = I.r.uniform(.13, .24); I.bloc((math.cos(a)*q, math.sin(a)*q*.75, .07+.32*(1-q/.55)*I.r.uniform(.4, 1)), (k*1.3, k, k*.8), P, .04, (u(I, .4), u(I, .4), u(I, 1.5)), ton=nu(I, c[i % 4], .8, 1.1))
def sechoir_dehors(I, l=2.2, h=1.75, n=7, quoi=('lavande', 'sauge', 'camomille')):
    """une perche entre deux fourches, des bouquets la tête en bas"""
    [I.tube([(s*l/2, 0, -.2), (s*(l/2+.02), .02, h*.5), (s*l/2, 0, h)], [.035, .03, .025], B, nu(I, '#7a6249'), 7, 2) for s in (-1, 1)]; [I.rond((-l/2-.1, y, z), (l/2+.1, y, z), .018, .016, 7, B, ton=nu(I, '#94785a')) for y, z in ((0, h-.03), (0, h*.55))]
    for z, m in ((h-.04, n), (h*.55-.01, n-1)):
        for i in range(m): x = -l/2+.14+(l-.28)*(i+.5*(m < n))/max(1, n-1); pose(I, bouquet_pendu, x, -.01, z, I.r.choice(('lavande', 'lavande', 'souci')), I.r.uniform(.3, .44), rz=u(I, .5))
def ligne_pots(I, n=4, c='terre'):
    x = 0
    for i in range(n): r = I.r.uniform(.09, .17); x += r+.02; k = I.r.random(); h = r*I.r.uniform(1.5, 2.4); I.tour([(r*.62, 0), (r*.95, h*.35), (r, h*.55), (r*.72, h*.82), (r*.6, h*.88), (r*.74, h)], 13, P, (x-.4, u(I, .05), 0), ton=nu(I, ('#a5684a', '#94593f', '#b57a58', '#8a6a52')[i % 4], .85, 1.1)); x += r
def niche(I):
    [I.bloc((s*.33, 0, .3), (.04, .75, .58), B, .012, ton=nu(I, '#85735e')) for s in (-1, 1)]; I.bloc((0, .35, .32), (.66, .04, .64), B, .012, ton=nu(I, '#85735e')); I.bloc((0, 0, .03), (.66, .75, .04), B, .01, ton=nu(I, '#6a5644')); [I.bloc((s*.24, -.03, .72), (.58, .95, .04), B, .012, (0, s*.62, 0), ton=nu(I, '#7a6249')) for s in (-1, 1)]; I.bloc((0, -.36, .7), (.5, .03, .2), B, .01, haut=(.1, 1), ton=nu(I, '#85735e')); O3.paille_sol(I, .5, .6, 40, .08)
def panneau_poste(I, h=2.3):
    """le poteau aux directions, au carrefour de la poste : des bras de bois taillés en pointe"""
    I.tube([(0, 0, -.3), (.03, .02, h*.5), (0, 0, h)], [.075, .065, .06], B, nu(I, '#7a6249'), 9, 3); I.tour([(.13, 0), (.1, .05), (.004, .14)], 9, B, (0, 0, h), ton=nu(I, '#5c4838'))
    for z, a, l in ((h-.2, .3, .62), (h-.46, 2.6, .7), (h-.72, -1.1, .55)):
        with I.dans(T((0, 0, z)) @ R(a, 4, 'Z')): q = [(-.1, -.085), (l, -.08), (l+.13, .0), (l, .08), (-.1, .085)]; I.ajoute([(x, y, w) for y in (-.085, -.05) for x, w in q], [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]]+[[i, 5+i, 5+(i+1) % 5, (i+1) % 5] for i in range(5)], B, nu(I, '#94785a')); [I.bloc((.1+.1*k, -.088, .01+u(I, .012)), (I.r.uniform(.03, .07), .004, .035), B, .001, ton=C['#4a3a2c']) for k in range(int(l/.1)-1)]
def planche_annonces(I, l=1.25, h=.95):
    """contre le mur de la mairie : un petit toit, des parchemins cloués, le sceau de cire"""
    for i in range(5): I.bloc((0, -.05, .9+(i+.5)*h/5), (l+u(I, .03), .035, h/5-.008), B, .008, (0, u(I, .005), 0), ton=nu(I, '#8a7558'))
    [I.poutre((s*(l/2-.04), -.09, .1), (s*(l/2-.04)+u(I, .02), -.09, .98+h), .08, .07, B, .015, ton=nu(I, '#6a5644')) for s in (-1, 1)]; [I.bloc((s*0, -.17+.0*s, 1.06+h), (l+.3, .4, .04), B, .01, (.35, 0, 0), ton=nu(I, '#6a5644')) for s in (1,)]
    for x, z, w, q, a in ((-.36, 1.45, .27, .36, .04), (-.02, 1.52, .3, .4, -.03), (.36, 1.42, .24, .3, .06), (-.3, 1.08, .22, .2, -.05), (.16, 1.08, .32, .2, .03)):
        with I.dans(T((x, -.075, z)) @ R(a, 4, 'Y')): I.nappe(lambda s, t: ((s-.5)*w, -.004-.02*max(0, .25-t)*4*(s > .6)-.006*math.sin(s*5), (t-.5)*q), 6, 6, PA, nu(I, '#d8c294', .92, 1.05)); [I.bloc((-w*.06, -.014, q*.34-j*q*.14), (w*I.r.uniform(.5, .74), .001, q*.035), MA, .0003, ton=C['#4a3a2c']) for j in range(5)]; I.boule((w*.26, -.018, -q*.33), (.022, .008, .022), CI, 1, ton=nu(I, '#7a3a2c')); I.boule((0, -.014, q*.46), (.011, .01, .011), ME, 1, ton=C['fer'])
def charrette_a_bras(I, c='#8a7055', plein=None):
    """une charrette à bras : deux roues, deux brancards, des planches fendues"""
    from salle_bastien import roue
    L, l = 1.35, .8; [I.poutre((-L*.55, s*l*.42, .6), (L*1.05, s*l*.34, .5), .065, .07, B, .015, ton=nu(I, c)) for s in (-1, 1)]; [I.bloc((-L*.05, -l*.43+l*.86*(i+.5)/5, .66), (L*.96, l*.86/5-.01, .03), B, .008, ton=nu(I, c, .75, 1.1)) for i in range(5)]
    for s in (-1, 1): [I.bloc((-L*.05, s*(l*.46+.035*j), .76+.14*j), (L*.96, .028, .12), B, .01, (s*-.16, 0, u(I, .006)), ton=nu(I, c, .72, 1.12)) for j in range(2)]; [I.poutre((x, s*l*.44, .62), (x, s*(l*.47+.06), 1.0), .045, .045, B, .01, ton=nu(I, '#6a5644')) for x in (-L*.48, L*.38)]
    I.bloc((-L*.52, 0, .8), (.028, l*.9, .28), B, .01, ton=nu(I, c)); I.rond((-.08, -l*.5-.18, .46), (-.08, l*.5+.18, .46), .035, .035, 8, B, ton=nu(I, '#5c4838')); I.poutre((L*.95, 0, 0), (L*.9, 0, .5), .05, .05, B, .01, ton=nu(I, '#6a5644')); I.rond((L*1.02, -l*.36, .5), (L*1.02, l*.36, .5), .022, .022, 7, B, ton=nu(I, '#6a5644'))
    for s in (-1, 1):
        with I.dans(T((-.08, s*(l*.5+.13), .46))): roue(I, .46, '#7a6249', 9, .055)
    if plein:
        with I.dans(T((-.08, 0, .68))): plein(I)
def tas_navets(I): [I.boule((u(I, .45), u(I, .26), .05+.1*I.r.random()), (.065, .065, .06), MA, 2, .06, ton=nu(I, ('#d2c4a4', '#b99a92', '#c9b78f')[i % 3])) for i in range(34)]
def tas_choux(I):
    from salle_basile import chou
    [pose(I, chou, -.38+.25*(i % 4), -.2+.2*(i//4)+.03*(i % 2), .02+.1*(i % 3 == 1), .13) for i in range(11)]
def tas_sacs_c(I):
    from salle_moulin import sac_couche
    [pose(I, sac_couche, -.3+.3*(i % 3), -.02+.05*(i % 2), .02+.19*(i//3), i, rz=1.57+u(I, .1)) for i in range(5)]
def foin_charge(I): O3.tas_foin(I, 1.2, .78, .62)
def toise_betes(I, L=2.2):
    """la barre où l'on attache les chevaux"""
    [I.tube([(s*L*.42, 0, -.3), (s*L*.42+u(I, .03), 0, .95)], [.055, .05], B, nu(I, '#7a6249'), 8, 2) for s in (-1, 1)]; I.tube([(-L/2, 0, .93), (0, .01, .9), (L/2, 0, .94)], .05, B, nu(I, '#8a7055'), 9, 3); I.tube([(.2+math.cos(a)*.0, math.cos(a)*.08, .9+math.sin(a)*.08) for a in [i/12*tau for i in range(12)]], .01, ME, C['fer'], 5, 0, True)
def cruche_pierre(I): cruche(I, .13, .34, 'terre')
def tuteurs(I, n=5): [I.tube([(u(I, .1)-.25+.12*i, -.32+u(I, .05), 0), (u(I, .06)-.22+.11*i, -.1, 1.7+u(I, .25))], [.014, .01], B, nu(I, '#94785a'), 5, 1) for i in range(n)]
def filet_seche(I, l=1.9, h=1.55):
    """un filet étendu sur trois perches, ses flotteurs de liège"""
    [I.tube([(x, 0, -.2), (x+u(I, .03), u(I, .03), h)], [.032, .024], B, nu(I, '#7a6249'), 7, 2) for x in (-l/2, 0, l/2)]; n, m = 13, 9; zc = lambda x: h-.05-.12*abs(math.sin(math.pi*x/(l/2))); f = lambda i, j: (-l/2+l*i/n, .05*math.sin(i*1.3+j), zc(-l/2+l*i/n)-(h*.72)*j/m*(1-.1*math.sin(i)))
    [I.tube([f(i, j) for i in range(n+1)], .0045 if j else .01, TI, nu(I, '#9c8a68'), 4) for j in range(m+1)]; [I.tube([f(i, j) for j in range(m+1)], .0045, TI, nu(I, '#9c8a68'), 4) for i in range(n+1)]; [I.boule(f(i, 0), (.035, .03, .03), B, 1, ton=nu(I, '#b89a6c')) for i in range(0, n+1, 2)]
def ardoise_ecole(I, l=.62, h=.8):
    """posée contre le mur : un compte et une lettre, à la craie"""
    with I.dans(T((0, -.16, .02)) @ R(-.17, 4, 'X')):
        I.bloc((0, 0, h/2+.03), (l, .03, h), B, .012, ton=nu(I, '#7a5b3f')); I.bloc((0, -.012, h/2+.03), (l-.1, .02, h-.1), P, .006, ton=C['#4a4a46'])
        for i, y in enumerate((.72, .55, .38, .22)): [I.bloc((-.19+.055*j, -.0235, h*y+.03), (.009, .002, .075), MA, .0005, (0, .12, 0), ton=C['#dcd6c8']) for j in range(i+2)]
def cerceaux(I): [I.tube([(math.cos(a)*r, -.1-.07*k-(.1 if False else 0)-.12*(1-(r+math.sin(a)*r)/(2*r))*.6, r+.01+math.sin(a)*r) for a in [i/22*tau for i in range(22)]], .012, B, nu(I, '#94785a'), 6, 0, True) for k, r in enumerate((.36, .31))]
def cuve_pied(I, r=.42, h=.7): O2.tonneau_ouvert(I, r, h, (.22, .15, .1), 'gris')
def ecorces(I, l=1.1): [I.nappe(lambda a, b, k=k: ((a-.5)*l*(1-.05*(k % 3)), -.22+.08*math.cos((b-.5)*3.4)+.02*k, .06+.085*(k//2)+.07*math.sin((b-.5)*3.4+.5)), 8, 6, B, nu(I, '#6a4f38', .7, 1.15)) for k in range(9)]
def lanterne_bois(I, h=.34, r=.1): lanterne(I, h, r, .1)
