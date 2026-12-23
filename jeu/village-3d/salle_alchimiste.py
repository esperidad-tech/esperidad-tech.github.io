"""L'Alchimiste. Curieuse de tout, brouillonne, des taches de toutes les couleurs sur les manches ; elle note ses recettes sur les murs quand elle n'a plus de papier.
Sa passion : les bonbons. Ce qui rate en potion finit en berlingot ; tout le village vient lui en mendier. Et Mimi, sa chatte rousse, règne sur la maison depuis son perchoir."""
from vie import *
from chats import chat, tete_dessin
from betes import papillon3d
import objets2 as M2, interieurs as N, catalogue_labo as L_
LUIT = 'Luit bleu'
VIOL, POTI, BONB, LAIT_O, CREME_, NUITA = '#5f4a7f', '#6fae5a', '#d96a8f', '#d2a24a', '#efe4d2', '#2f2844'
ARCB = ('#d94f5f', '#e8853f', '#e8c24a', '#7fb35a', '#4fa3b5', '#7a6ac0', '#d96aa0', '#efe4d2')
class Ronde(Vie):
    """une maison à huit pans : le mur se nomme par son numéro (0 = la porte, puis dans le sens inverse des aiguilles)"""
    noms = '1234567'
    def __init__(s, I, b, p, ap, H):
        L = 2*ap*math.tan(math.pi/8); s.par = {m['nom']:m for m in p.murs}; b.update(wi=2*ap, di=2*ap, H=H); Salle.__init__(s, I, b, p); s.w = s.d = L; s.H = H; s.X = s.Y = ap*.98; s.ap = ap; s.occ = []; s.r = I.r
        for m in p.murs:
            for t in m['trous']: e = .3 if t[2] > .4 else .14; s.occ.append((m['nom'], t[0]-e, t[1]+e, t[2]-.22 if t[2] > .4 else 0, t[3]+.3))
    def pos(s, nom, t, y=.03): v = s.par[nom]['M'] @ Vector((t, -y, 0)); return v.x, v.y, int(nom)*45+180
def bonbon(I, c='#d94f5f', s=1.0): I.boule((0, 0, .014*s), (.016*s, .013*s, .013*s), EM, 2, ton=nu(I, c)); [I.tour([(.003*s, 0), (.013*s, .012*s)], 7, PA, None, ton=nu(I, c, 1.05, 1.2)) if False else I.rond((q*.014*s, 0, .014*s), (q*.031*s, 0, .014*s), .004*s, .012*s, 7, PA, ton=nu(I, c, 1.05, 1.2)) for q in (-1, 1)]
def sucette(I, c='#d94f5f', c2='#efe4d2', r=.05, h=.2):
    """une sucette en spirale"""
    I.tube([(0, 0, 0), (0, 0, h)], .0045, B, C['creme'], 6); I.rond((0, -.007, h+r*.8), (0, .007, h+r*.8), r, r, 20, EM, ton=nu(I, c)); [I.tube([(math.cos(t+q)*r*.92*t/7.5, y, h+r*.8+math.sin(t+q)*r*.92*t/7.5) for t in [i*.5 for i in range(1, 16)]], r*.085, EM, nu(I, c2), 5, 1) for y in (-.0085,) for q in (0, 2.1, 4.2)]
def canne_sucre(I, h=.22, c='#d94f5f'): n = 12; P_ = [(0, 0, h*.75*i/7) for i in range(8)]+[(.03-.03*math.cos(a), 0, h*.75+.035*math.sin(a)) for a in (.6, 1.3, 2.0, 2.7)]; [I.tube([P_[i], P_[i+1]], .009, EM, nu(I, c if i % 2 else CREME_), 8) for i in range(len(P_)-1)]
def bocal_bonbons(I, k=0, r=.08, h=.22):
    """un bocal de bonbons, une sorte et deux couleurs"""
    I.tour([(r*.86, .001), (r, .012), (r, h*.76), (r*.8, h*.86), (r*.8, h*.92)], 18, VE, ton=C['verre']); I.tour([(r*.84, h*.9), (r*.86, h*.97), (r*.5, h*1.0), (.003, h*1.02)], 16, B, ton=nu(I, ('miel', 'rouge', 'sombre')[k % 3])); I.boule((0, 0, h*1.05), r*.16, B, 1, ton=nu(I, 'miel')); c, c2 = ARCB[k % 8], ARCB[(k*3+2) % 8]; n = int(150*(r/.08)**2*h/.22)
    for i in range(min(n, 130)):
        a = i*2.4; haut_ = i > n*.82; q = r*.84*(math.sqrt(I.r.random()) if haut_ else 1); z = h*.7 if haut_ else .02+h*.66*I.r.random(); p = (math.cos(a)*q, math.sin(a)*q, z); t = k % 4
        if t == 0: I.boule(p, .013, EM, 1, ton=nu(I, c if i % 2 else c2))
        elif t == 1: I.bloc(p, (.019, .019, .019), EM, .003, (u(I, 1), u(I, 1), u(I, 1)), ton=nu(I, c if i % 3 else CREME_))
        elif t == 2: I.boule(p, (.017, .012, .009), EM, 1, ton=nu(I, ARCB[i % 7]))
        else: I.tube([(p[0]-.012*math.sin(a), p[1]+.012*math.cos(a), p[2]-.006), (p[0]+.012*math.sin(a), p[1]-.012*math.cos(a), p[2]+.006)], .008, EM, nu(I, c if i % 2 else c2), 6)
def mur_bonbons(I, l=2.3, h=2.3, p=.3, nz=5):
    """LE MUR DE BONBONS : cinq rangs de bocaux, de toutes les couleurs, les sucettes piquées en haut"""
    c = '#7a3f5f'; I.bloc((0, -.012, h/2), (l, .022, h), B, .004, ton=C['#f0c9d0']); [I.bloc((s*l/2, -p/2, h/2), (.05, p, h), B, .012, ton=nu(I, c)) for s in (-1, 1)]; Z = [.45+(h-.6)*j/nz for j in range(nz)]; [I.bloc((0, -p/2, z-.014), (l, p, .03), B, .008, ton=nu(I, c, 1.1, 1.3)) for z in Z+[h-.12]]; I.bloc((0, -p/2, .21), (l, p, .42), B, .012, ton=nu(I, c)); [I.bloc(((i-1.5)*l/4, -p-.004, .22), (l/4-.05, .02, .3), B, .01, ton=nu(I, c, 1.2, 1.4)) or V_.pose_dessin(I, D.tr(D.spirale(.09, BONB if i % 2 else CREME_, 2.2, .02), (i-1.5)*l/4, .22), -p-.015) for i in range(4)]
    I.nappe(lambda a, b: ((a-.5)*(l+.1), -p-.03-.03*math.sin(a*34), h-.02-b*(.14+.05*abs(math.sin(a*math.pi*7)))), 60, 6, TI, lambda a, b: nu(I, BONB, .97, 1.03) if int(a*14) % 2 else C[CREME_]); I.bloc((0, -p/2-.02, h), (l+.12, p+.1, .06), B, .015, ton=nu(I, c)); k = 0
    for j, z in enumerate(Z):
        n = 9
        for i in range(n): x = -l/2+.14+(l-.28)*i/(n-1); k += 1; (pose(I, bocal_bonbons, x, -p*.52, z+.003, k*5+j, .085+.012*(i % 2), .2+.035*((i+j) % 3)) if (i+j*2) % 7 else [pose(I, sucette, x-.05+.035*q, -p*.55+.03*(q % 2), z+.0, ARCB[(k+q) % 7], CREME_, .034, .13) for q in range(4)])
    for i in range(9): pose(I, sucette, -l/2+.16+(l-.32)*i/8, -p*.5, h+.02, ARCB[i % 7], CREME_, .075, .1)
def fiole(I, k=0, c=POTI, s=1.0, luit=True):
    """une fiole de potion : six formes, un bouchon, une étiquette ; certaines luisent"""
    k %= 6; m = LUIT if luit else LI
    P_ = [[(.04, 0), (.05, .01), (.05, .03), (.015, .1), (.013, .15), (.018, .155)], [(.035, 0), (.036, .1), (.014, .125), (.013, .15), (.018, .155)], [(.02, 0), (.052, .03), (.055, .055), (.02, .1), (.013, .13), (.013, .16), (.018, .165)], [(.028, 0), (.03, .01), (.022, .05), (.034, .1), (.014, .15), (.018, .155)], [(.045, 0), (.046, .06), (.02, .08), (.018, .1), (.024, .105)], [(.018, 0), (.02, .16), (.024, .165)]][k]; I.tour([(r*s, z*s) for r, z in P_], 14, VE, ton=C['verre']); q = [(r*.86*s, max(.004, z)*s) for r, z in P_ if z < P_[-1][1]*.6]; I.tour(q+[(.002, q[-1][1]+.001)], 12, m, ton=C[c] if not luit else tuple(v*.6 for v in C[c])); r1, z1 = P_[-1]; I.rond((0, 0, (z1-.012)*s), (0, 0, (z1+.022)*s), r1*.7*s, r1*.85*s, 9, B, ton=nu(I, 'miel'))
def mur_fioles(I, l=2.4, h=2.5, p=.32):
    """le grand mur de fioles : une étagère tordue, des potions qui luisent, des grimoires, des bocaux de choses bizarres"""
    c = '#4a3550'; I.bloc((0, -.012, h/2), (l, .022, h), B, .004, ton=C[NUITA]); [I.bloc((x, -p/2, h/2), (.055, p, h), B, .014, (0, u(I, .012), 0), ton=nu(I, c)) for x in (-l/2, -l*.17, l*.17, l/2)]; Z = [.06, .5, .88, 1.24, 1.6, 1.95]; [I.bloc((0, -p/2, z-.012), (l, p, .032), B, .009, (0, u(I, .008), 0), ton=nu(I, c, 1.1, 1.3)) for z in Z+[h-.12]]; I.bloc((0, -p/2-.02, h-.0), (l+.12, p+.1, .09), B, .025, (0, .01, 0), ton=nu(I, c)); w = l/3
    for j, z in enumerate(Z):
        for i in range(3):
            x0 = -l/2+w*i+.05; x1 = x0+w-.1; q = (i*2+j) % 6
            if q in (0, 2, 4): n = 7; [pose(I, fiole, x0+.04+(x1-x0-.08)*t/(n-1), -p*(.45+.2*(t % 2)), z+.006, t+i+j, (POTI, '#5f7fd9', BONB, '#e8a03f', '#8a5fd0', '#4fc0b0', '#e05a4a')[(t+j*2+i) % 7], 1.15+.25*((t*3+j) % 3), (t+j) % 3 != 0) for t in range(n)]
            elif q == 1:
                x = x0
                while x < x1-.06: e = I.r.uniform(.03, .06); hh = I.r.uniform(.22, .3); pose(I, O.livre, x+e/2, -p*.5, z+.006, e, hh, .2, I.r.choice((VIOL, '#7a3a3a', '#3f6a5f', '#8a6a3a', '#35506a'))); x += e+.003
            elif q == 3: [pose(I, curiosite, x0+.08+(x1-x0-.16)*t/3, -p*.5, z+.006, t+i*2+j) for t in range(4)]
            else: [pose(I, O.pot, x0+.08+(x1-x0-.16)*t/3, -p*.5, z+.006, .07, .18+.04*(t % 2), ('gres', 'embleu', 'emvert', 'creme')[t], None, True) for t in range(4)]
def curiosite(I, k=0):
    """un bocal de chose bizarre : une étoile de mer, un cristal, un champignon qui luit, une plume, un œil de verre, une racine en forme de bonhomme"""
    k %= 6; I.tour([(.06, .001), (.066, .012), (.066, .16), (.055, .18), (.055, .19)], 16, VE, ton=C['verre']); I.tour([(.058, .188), (.06, .205), (.003, .21)], 14, B, ton=nu(I, 'sombre'))
    if k == 0: [I.tube([(0, 0, .07), (math.cos(a)*.04, 0, .07+math.sin(a)*.045)], [.014, .004], MA, nu(I, '#d9774a'), 7) for a in [1.57+i*tau/5 for i in range(5)]]
    if k == 1: [I.rond((x, y, .01), (x*1.8, y*1.8, .06+h), .013, .002, 5, LUIT, ton=tuple(v*.5 for v in C['#8f7fe0'])) for x, y, h in ((0, 0, .07), (.018, .01, .03), (-.02, .006, .04), (.004, -.02, .02))]
    if k == 2: [I.tube([(x, y, .005), (x*1.1, y, .05+h)], .006, MA, C[CREME_], 6) or I.tour([(.022, 0), (.014, .013), (.001, .018)], 10, LUIT, (x*1.1, y, .05+h), ton=tuple(v*.5 for v in C['#5fd0a0'])) for x, y, h in ((0, 0, .04), (.022, .01, .01), (-.02, -.01, .02))]
    if k == 3: I.nappe(lambda a, b: ((b-.5)*.035*math.sin(a*math.pi)**.5, 0, .02+.13*a), 10, 3, PA, C['#4f8fb0'])
    if k == 4: I.boule((0, 0, .06), .038, EM, 3, ton=C[CREME_]); I.boule((0, -.027, .062), (.02, .014, .02), EM, 2, ton=C['#5fa07a']); I.boule((0, -.036, .062), (.01, .008, .01), EM, 1, ton=C['noir'])
    if k == 5: I.tube([(0, 0, .02), (0, 0, .09)], [.02, .016], MA, nu(I, '#b5855a'), 8); I.boule((0, 0, .11), .02, MA, 2, .1, ton=nu(I, '#b5855a')); [I.tube([(0, 0, .08), (s*.035, 0, .06)], .006, MA, nu(I, '#b5855a'), 5) or I.tube([(0, 0, .03), (s*.02, 0, .003)], .008, MA, nu(I, '#b5855a'), 5) for s in (-1, 1)]; [O.feuille(I, (0, 0, .125), (math.cos(a), math.sin(a), 1), .035, .018, 'feuille') for a in (0, 2, 4)]
def marbre_confiseur(I, l=1.5, p=.62, h=.84):
    """le marbre du confiseur : la pâte rose qui refroidit, les berlingots coupés, les moules, le crochet à étirer la guimauve"""
    [I.poutre((sx*(l/2-.08), sy*(p/2-.07), 0), (sx*(l/2-.09), sy*(p/2-.09), h-.06), .07, .07, B, .016, ton=nu(I, '#7a3f5f')) for sx in (-1, 1) for sy in (-1, 1)]; I.bloc((0, 0, h-.03), (l, p, .06), P, .02, ton=nu(I, '#e9e2e4')); I.bloc((0, 0, .25), (l-.14, p-.12, .03), B, .008, ton=nu(I, '#7a3f5f')); I.nappe(lambda a, b: (-.4+math.cos(a*tau)*.2*b*(1+.1*math.sin(a*tau*3)), math.sin(a*tau)*.15*b*(1+.12*math.cos(a*tau*4)), h+.012*(1-b**4)), 26, 5, EM, C[BONB])
    [I.tube([(-.1+.085*j, -.2+.03*i, h+.012), (-.05+.085*j, -.2+.03*i, h+.012)], .011, EM, nu(I, ARCB[(i+j) % 7]), 7) for j in range(6) for i in range(5)]; [I.tour([(.09, 0), (.095, .03), (.1, .03), (.1, .035)], 18, ME, (.5, .14, h), ton=nu(I, 'cuivre'))]; I.tour([(.088, .02), (.003, .021)], 18, LUIT, (.5, .14, h), ton=tuple(v*.5 for v in C['#e8853f'])); I.tube([(-.62, .22, h), (-.62, .22, h+.5), (-.62, .08, h+.52), (-.62, .04, h+.46)], .014, ME, nu(I, 'fer'), 8, 2); [I.tube([(-.62, .05, h+.46), (-.6+.05*s, .03, h+.24), (-.58+.02*s, -.02, h+.03)], .017, EM, nu(I, c), 8, 3) for s, c in ((-1, '#f0b0c0'), (0, CREME_), (1, '#f0b0c0'))]; [pose(I, sucette, .28+.09*i, .2, h, ARCB[i], CREME_, .04, .12) for i in range(2)]; [pose(I, O.panier, x, 0, .27, .15, .14, False, 'miel') or [pose(I, bonbon, x+u(I, .1), u(I, .1), .4+u(I, .015), ARCB[q % 7], 1.6, rz=u(I, 3)) for q in range(12)] for x in (-.35, .3)]
def chaudron_atre(I):
    """le grand chaudron, dans la cheminée : ça mijote vert"""
    pose(I, O.marmite, 0, 0, 0, .26) if False else I.tour([(.12, 0), (.24, .05), (.29, .17), (.27, .3), (.24, .36), (.28, .39), (.27, .4), (.22, .37), (.24, .3)], 26, ME, ton=nu(I, '#4a4650')); I.tour([(.235, .32), (.003, .325)], 24, LUIT, ton=tuple(v*.45 for v in C[POTI])); [I.boule((math.cos(i*2.4)*.17*math.sqrt(i/9), math.sin(i*2.4)*.17*math.sqrt(i/9), .33), I.r.uniform(.02, .05), LUIT, 2, ton=tuple(v*.6 for v in C[POTI])) for i in range(10)]; [I.tube([(math.cos(a)*.18, math.sin(a)*.18, .03), (math.cos(a)*.22, math.sin(a)*.22, -.1)], .02, ME, nu(I, '#4a4650'), 7) for a in (.5, 2.6, 4.7)]
def bulles(I, n=16, L=1.2, c=POTI): [I.boule((u(I, .2)*(.4+t), u(I, .2)*(.4+t), L*t), .035*(1-.55*t)*I.r.uniform(.6, 1.2), LUIT, 2, ton=tuple(v*.45 for v in C[c])) for t in [i/n for i in range(n)]]
def table_experiences(I, r=.68):
    """sur la grande table ronde : l'expérience en cours, les taches, le grimoire ouvert, la brûlure"""
    pose(I, M2.matras, -.25, .2, 0, .08, .26, POTI); pose(I, M2.matras, .02, .3, 0, .06, .2, BONB); pose(I, M2.cornue, .28, .16, 0, .07, '#e8a03f', rz=.6); pose(I, O.livre_ouvert, -.2, -.22, 0, .42, .3, 'papier', O.lignes, rz=.15); [I.tour([(q, .001), (q*.7, .004), (.002, .004)], 14, LI, (x, y, 0), ton=C[c], irr=.2) for x, y, q, c in ((.15, -.05, .05, BONB), (.32, -.12, .035, '#4fa3b5'), (.05, .1, .03, POTI), (-.42, .02, .04, '#7a6ac0'))]; I.tour([(.09, .0015), (.002, .002)], 14, MA, (.4, .34, 0), ton=C['#2a201c'], irr=.25); [pose(I, fiole, x, y, .001, k, c, 1.2) for x, y, k, c in ((.42, -.02, 0, '#5f7fd9'), (.48, .1, 2, BONB), (-.5, .22, 1, '#e8a03f'), (.2, .44, 4, '#8a5fd0'))]; pose(I, O.bougie, -.45, -.08, .001, .13, .02); pose(I, O.plume, .02, -.36, .002, rz=.7); pose(I, O.encrier, .14, -.38, .001); [pose(I, bonbon, .3+u(I, .12), -.34+u(I, .08), .001, ARCB[i], 1.4, rz=u(I, 3)) for i in range(6)]; pose(I, O.mortier, -.02, -.02, .001, .07) if False else None
def mimi(I, pose_='assis', k=1.35): chat(I, pose_, '#d98a42', '#f6dcb2', '#a85a22', '#6fb05a', k, BONB)
def trone_mimi(I):
    """le perchoir de Mimi : une colonne, un coussin rose à pompons, une petite échelle, sa gamelle à son nom"""
    I.tour([(.27, 0), (.28, .05), (.1, .1), (.085, .8), (.16, .9), (.25, .94), (.26, .97), (.003, .97)], 22, B, ton=nu(I, VIOL)); I.tube([(math.cos(i*.9)*.095, math.sin(i*.9)*.095, .2+i*.0034) for i in range(140)], .011, TI, nu(I, 'lin_'), 5, 1); I.tour([(.2, .97), (.27, 1.0), (.27, 1.05), (.2, 1.08), (.003, 1.06)], 24, TI, ton=nu(I, BONB), irr=.02); [I.boule((math.cos(a)*.275, math.sin(a)*.275, 1.02), .026, TI, 1, .1, ton=C[LAIT_O]) for a in [i/9*tau for i in range(9)]]
def berceau_lune(I, L=1.95, l=1.1):
    """son lit : un croissant de lune de bois, sous son couvre-lit d'étoiles"""
    I.nappe(lambda a, b: ((b-.5)*l*(.75+.25*abs(b-.5)*2), (a-.5)*L, .12+.32*(2*(a-.5))**2*.8+.05), 26, 6, B, nu(I, LAIT_O, .9, 1.05)); [I.tube([(s*l*.5, (t-.5)*L*1.04, .2+.5*(2*(t-.5))**2) for t in [i/14 for i in range(15)]], .05, B, nu(I, LAIT_O), 9, 1) for s in (-1, 1)]; I.tour([(.0, 0), (.0, 0)], 3, B, ton=C['noir']) if False else None; I.bloc((0, L/2+.02, .72), (l*.96, .07, .7), B, .06, ton=nu(I, LAIT_O)); V_.pose_dessin(I, D.tr(D.lune(.2, CREME_), .08, .82)+sum((D.tr(D.etoile(.035, CREME_, 5), x, z) for x, z in ((-.25, .9), (-.1, .68), (.3, .62), (.35, .95), (-.38, .7))), []), L/2-.02); [I.bloc((0, y, .08), (l*.8, .1, .16), B, .02, ton=nu(I, '#4a3550')) for y in (-L*.25, L*.25)]
    I.nappe(lambda a, b: ((b-.5)*l*.9, (a-.5)*L*.9, .3+.13*(2*(a-.5))**2+.07*(math.sin(b*math.pi))**.4), 24, 12, TI, C[CREME_]); et = lambda a, b: math.hypot((a*6) % 1-.5, (b*4) % 1-.5) < .16
    I.nappe(lambda a, b: ((b-.5)*l*.97, -L*.45+a*L*.62, .33+.11*(2*(a*.69-.5))**2+.09*(math.sin(b*math.pi))**.4+.012*ns(a*6, b*5)), 40, 26, TI, lambda a, b: C[LAIT_O] if et(a, b) or a > .95 else nu(I, VIOL, .97, 1.03)); pose(I, O.coussin, .02, L*.34, .43, .62, .36, .15, BONB)
def toit_dedans(I, ap, z0=2.9, h=3.55):
    """le dedans du chapeau : huit pans de planches qui montent vers la lanterne, peints en ciel de nuit, avec des étoiles de laiton"""
    n = 8; q = 1/math.cos(math.pi/8); f = lambda t: (ap*1.02*(1-t)+1.12*t, z0+h*t, .32*t)
    for i in range(n):
        a0, a1 = (i-.5)/n*tau-math.pi/2, (i+.5)/n*tau-math.pi/2; m = 9
        for j in range(m):
            (r0, zz0, d0), (r1, zz1, d1) = f(j/m), f((j+1)/m-.006); P_ = [(math.cos(a)*r*q+d, math.sin(a)*r*q, z) for a, r, z, d in ((a0, r0, zz0, d0), (a1, r0, zz0, d0), (a1, r1, zz1, d1), (a0, r1, zz1, d1))]; I.ajoute(P_, [[3, 2, 1, 0]], B, nu(I, mel('#3f3a63', '#2a2748', j/m), .9, 1.12))
        I.poutre(tuple(math.cos(a0)*f(0)[0]*q*.985+0 if k == 0 else math.sin(a0)*f(0)[0]*q*.985 if k == 1 else z0+.02 for k in range(3)), (math.cos(a0)*f(1)[0]*q+.32, math.sin(a0)*f(1)[0]*q, f(1)[1]), .1, .12, B, .02, ton=nu(I, '#5a4034'))
    for i in range(90):
        a = I.r.uniform(0, tau); t = I.r.uniform(.06, .9); k = math.cos(((a+math.pi/2+math.pi/8) % (tau/8))-math.pi/8); r, z, d = f(t); r = r/k*.985
        with I.dans(T((math.cos(a)*r+d, math.sin(a)*r, z)) @ R(a+math.pi/2, 4, 'Z') @ R(-.58, 4, 'X') @ R(math.pi, 4, 'Z')): V_.pose_dessin(I, D.etoile(I.r.uniform(.03, .08), LAIT_O, 5), -.02)
def poser(S, id_, x, y, a, style=0, teinte='naturel', z=0, **k):
    """pose un meuble du jeu : un objet à part, avec son nom, sa place et son angle notés (on pourra le déplacer, le changer, le remplacer)"""
    f, l, p, h, place, piece = L_.LABO[id_]; n = S.nb.get(id_, 0)+1; S.nb[id_] = n; g = lambda I, *q: f(I, style, teinte); g.__name__ = 'labo:%s:%d' % (id_, n); dos_ = id_ in L_.AU_MUR
    S.registre.append(dict(id=id_, n=n, forme=style, teinte=teinte, x=round(x, 3), y=round(y, 3), z=round(S.P.z+z, 3), angle=round(a, 1), l=l, p=p, h=h, place=place, piece=piece))
    if place in ('petit', 'tapis', 'plafond', 'mur') or z > 0: S(g, x, y, z+(.012 if place == 'tapis' else 0), a)
    else: S.sol(g, x, y, a, l, p, h, dy=-p/2 if dos_ else 0, nom=g.__name__, **k)
def contre_mur(S, id_, mur, t, style=0, teinte='naturel', jeu=.05):
    f, l, p, h, place, piece = L_.LABO[id_]; x, y, a = S.pos(mur, t, jeu+(0 if id_ in L_.AU_MUR else p/2)); S.occ.append((mur, t-l/2, t+l/2, 0, h)); poser(S, id_, x, y, a, style, teinte)
def au_mur(S, id_, mur, t, z, style=0, teinte='naturel', bas=None, haut=None):
    f, l, p, h, place, piece = L_.LABO[id_]
    for dt in [q*.12*s for q in range(0, 16) for s in (1, -1)]:
        if S.libre_mur(mur, t+dt, l, z-(h*.6 if bas is None else bas), z+(h*.5 if haut is None else haut), .02): t += dt; break
    else: return None
    x, y, a = S.pos(mur, t, .03); S.occ.append((mur, t-l/2, t+l/2, z-(h*.6 if bas is None else bas), z+(h*.5 if haut is None else haut))); poser(S, id_, x, y, a, style, teinte, z); return t
def carre_magique(I, r=.95):
    """le cercle de craie tracé au sol, avec ses signes, à moitié effacé par les pas"""
    c = '#e9e2f2'; L = sum((D.trait([(math.cos(a)*q, math.sin(a)*q) for a in [a0+k/6*(tau/12*.93) for k in range(7)]], .018, c, 1) for q in (r, r*.86) for a0 in [i/12*tau for i in range(12)] if I.r.random() < .93), [])+sum((D.trait([(math.cos(a)*r*.86, math.sin(a)*r*.86), (math.cos(b)*r*.86, math.sin(b)*r*.86)], .016, c, 1) for a, b in ((.52, 2.62), (2.62, 4.71), (4.71, .52), (1.57, 3.66), (3.66, 5.76), (5.76, 1.57))), [])+D.trait([(math.cos(a)*r*.3, math.sin(a)*r*.3) for a in [i/20*tau for i in range(21)]], .016, c, 1)
    for i, d in enumerate((D.lune(.06, c), D.etoile(.05, c, 5), D.spirale(.05, c, 1.8, .014), D.losange(.08, .1, c), D.rond(0, 0, .03, c, 10), D.etoile(.05, c, 8, .4))): a = i/6*tau+.52+.52; L += D.tr(d, math.cos(a)*r*.62, math.sin(a)*r*.62)
    with I.dans(R(-math.pi/2, 4, 'X')): V_.pose_dessin(I, L, 0, None, .0004)
def mezzanine(I, ap, y0, z):
    """le plancher du haut, sa grosse poutre, ses poteaux tordus, la balustrade à étoiles, l'échelle de meunier"""
    P_ = N.poly((0, 0), ap*1.0, 8).intersection(box(-9, y0, 9, 9)); y = y0; q = 0
    while y < ap:
        w = I.r.uniform(.17, .25); c = P_.intersection(box(-9, y, 9, y+w-.006))
        for g in getattr(c, 'geoms', [c]):
            if g.is_empty or g.geom_type != 'Polygon': continue
            E = list(g.exterior.coords)[:-1]; k = len(E); I.ajoute([(px, py, z+.0) for px, py in E]+[(px, py, z-.05) for px, py in E], [list(range(k)) if g.exterior.is_ccw else list(range(k-1, -1, -1)), list(range(2*k-1, k-1, -1)) if g.exterior.is_ccw else list(range(k, 2*k))]+[[i, i+k, (i+1) % k+k, (i+1) % k] for i in range(k)], B, nu(I, '#94705c', .82, 1.12))
        y += w
def salle(b, I):
    n, ap, H = 8, 5.0, 2.95; I.T = Matrix.Identity(4); tr = {i:[(-.68, .68, 1.0, 2.45)] for i in range(1, n, 2)}; tr[0] = [(-.65, .65, -.1, 2.4)]; YM, ZM = 1.75, 2.72
    A = N.Piece(I, 'Chez l Alchimiste', N.poly((0, 0), ap, n), N.murs_ronds((0, 0), ap, n, 0, tr), .002, H, [], 'alchi'); A.zones = [rect(-.8, .8, -ap, -ap+1.3)]; A.cibles = [(0, -ap+.8), (0, -2.2), (-2.6, -.2), (2.6, -1.0), (.2, 1.6), (-1.5, 2.6)]; S = Ronde(I, b, A, ap, H); S.nb, S.registre = {}, []; r = I.r; TS = [str(i) for i in range(8)]
    with I.obj('#sol'):
        y = -ap
        while y < ap:
            w = I.r.uniform(.17, .27); c = A.c.intersection(box(-9, y, 9, y+w-.006))
            for g in getattr(c, 'geoms', [c]):
                if g.is_empty or g.geom_type != 'Polygon': continue
                P_ = list(g.exterior.coords)[:-1]; k = len(P_); I.ajoute([(px, py, .008) for px, py in P_]+[(px, py, -.01) for px, py in P_], [list(range(k)) if g.exterior.is_ccw else list(range(k-1, -1, -1))]+[[i, i+k, (i+1) % k+k, (i+1) % k] for i in range(k)], B, nu(I, '#7f5f58', .82, 1.12))
            y += w
    murs(S, '#5f4f80', 1, False, (), {'4':'#3f7a78', '3':'#5f4f80', '5':'#5f4f80', '2':'#b5708a', '6':'#3f7a78'}, NUITA, .85); plinthes(S, '#3a2836', .16)
    with I.obj('#toit dedans'): toit_dedans(I, ap+.06, 2.98, 4.9)
    for m in A.murs:
        if int(m['nom']) % 2:
            with I.dans(m['M']), I.obj('#hublot'): hublot(I, C['#5f4f80'])
    demi = lambda y: math.sqrt(max(0, (ap*1.03)**2-y*y))*.985
    with I.obj('#solives'): [O.poutre_tordue(I, (-demi(y), y, 2.86), (demi(y), y, 2.86), .22, .24, c, .9) for y, c in ((-2.7, '#5a4034'), (-.45, '#6a4a6a'))]; O.poutre_tordue(I, (-demi(YM), YM+.04, ZM-.18), (demi(YM), YM+.04, ZM-.18), .24, .26, '#5a4034', .8); [O.poutre_tordue(I, (x, YM+.1, ZM-.1), (x, math.sqrt(max(.1, 5.05**2-x*x))*.97, ZM-.1), .13, .14, '#6a4a3a', .6) for x in (-4.0, -3.1, -2.2, -1.3, -.4, .5, 1.4, 2.3, 3.2, 4.0)]
    with I.obj('#mezzanine'): mezzanine(I, ap*1.0, YM, ZM)
    with I.obj('#poteaux'): [O.poutre_tordue(I, (x, YM+.06, 0), (x, YM+.06, ZM-.28), .2, .2, '#5a4034', .9) for x in (-2.75, .55, 3.35)]
    for x in (-2.75, .55, 3.35): A.bloque(rect(x-.13, x+.13, YM-.08, YM+.2), 0, 2.6, 'poteau')
    XE = 1.95
    with I.obj('#echelle'): [I.poutre((XE+s*.36, YM-1.42, 0), (XE+s*.36, YM+.02, ZM+.02), .06, .17, B, .016, ton=nu(I, '#6a4a6a')) for s in (-1, 1)]; [I.bloc((XE, YM-1.42+1.44*(i+.6)/11, ZM*(i+.6)/11), (.7, .19, .04), B, .01, (0, u(I, .01), 0), ton=nu(I, 'miel')) for i in range(11)]; [I.tube([(XE+s*.4, YM-1.3, .95), (XE+s*.4, YM+.0, ZM+.85)], .022, B, nu(I, 'miel'), 8, 2) or [I.tube([(XE+s*.4, YM-1.3+1.3*t, .23+t*2.5), (XE+s*.4, YM-1.3+1.3*t, .95+t*2.62)], .014, B, nu(I, 'miel'), 6) for t in (0, .33, .66, 1)] for s in (-1, 1)]
    A.bloque(rect(XE-.45, XE+.45, YM-1.45, YM+.1), 0, 2.2, 'echelle')
    with I.obj('#balustrade'):
        for xa, xb in ((-4.55, XE-.45), (XE+.45, 4.55)):
            m = max(2, int((xb-xa)/.16)); [I.poutre((xa, YM+.05, ZM+z), (xb, YM+.05, ZM+z), .06, .055, B, .015, ton=nu(I, '#6a4a6a')) for z in (.08, .86)]; [I.tour([(.02, 0), (.028, .1), (.016, .2), (.03, .38), (.016, .56), (.026, .68), (.02, .76)], 8, B, (xa+(xb-xa)*(i+.5)/m, YM+.05, ZM+.09), ton=nu(I, ('miel', '#c9688a', 'miel', '#5f9a9a')[i % 4])) for i in range(m)]
    al = lambda: D.tr(D.rond(0, 0, .035, LAIT_O, 14)+D.rond(0, 0, .024, VIOL, 12)+D.trait([(0, -.035), (0, -.085)], .009, LAIT_O, 1)+D.trait([(-.022, -.062), (.022, -.062)], .009, LAIT_O, 1), 0, .02); frises(S, TS, .85, lambda I, L: D.filet(I, L, 0, .035, BONB)); frises(S, TS, .46, suite((D.spirale(.07, BONB, 2, .016), D.rond(0, 0, .02, LAIT_O, 8), D.spirale(.07, '#4fa3b5', 2, .016), D.rond(0, 0, .02, CREME_, 8)), .2)); frises(S, TS, 2.66, suite((al(), D.etoile(.04, LAIT_O, 5), D.lune(.045, CREME_), D.etoile(.03, CREME_, 5)), .24)); pin = D.Pinceau(I, ('#solives',)); [D.poutre_peinte(S, pin, y, -4.0, 4.0, 2.86, suite((D.etoile(.05, LAIT_O, 5), D.spirale(.045, BONB, 2, .012), D.fleur(.045, CREME_, LAIT_O, 6), D.spirale(.045, '#7fc0b8', 2, .012)), .3)) for y in (-2.7, -.45)]
    # 6 : la grande cheminée et LE CHAUDRON (scellé)
    S.contre('6', 0, cheminee_u, 2.0, .9, 2.7, 1.9, 2.85, .8, '#8f7f9a', '#4a3040', n='#cheminee'); x, y, a = S.pos('6', 0, 1.12); poser(S, 'chaudron', x, y, a, 0, ok=('#cheminee',)); S.lum += [((x+.5, y, 1.1), 15, (.62, 1, .5)), ((x+.15, y, .55), 16, (1, .5, .2))]
    contre_mur(S, 'athanor', '6', 1.55, 0); x, y, a = S.pos('6', -1.35, 1.35); poser(S, 'lutrin', x+.35, y-.1, a+25, 0, 'violet')
    # 4 : sous la mezzanine, le mur de fioles, le casier, l'apothicaire
    S.contre('4', -.55, mur_fioles, 2.45, .4, 2.5, 2.4, 2.4, .32); contre_mur(S, 'casier', '3', 1.52, 0, 'rouge'); contre_mur(S, 'commode', '4', 1.3, 0, 'vert'); au_mur(S, 'apothicaire', '4', 1.3, 1.75, 0, 'naturel', .45, .45); au_mur(S, 'epices', '3', 1.5, 1.45, 0, 'orange', .1, .4)
    # 2 : le mur de bonbons, l'étal ; 1 : le marbre du confiseur sous la fenêtre
    S.contre('2', -.35, mur_bonbons, 2.4, .4, 2.45, 2.3, 2.3); contre_mur(S, 'etal', '2', 1.45, 0, 'violet'); S.contre('1', 0, marbre_confiseur, 1.6, .68, .95, 1.55, .64, centre=True); contre_mur(S, 'vitrine', '1', 1.48, 1, 'rose')
    # 3 : la paillasse d'analyse ; 5 : l'établi des plantes et la serre ; 7 : le monde de Mimi
    contre_mur(S, 'paillasse', '3', 0, 0, 'violet', .08); contre_mur(S, 'etabli', '5', .05, 0, 'vert', .08); contre_mur(S, 'serre', '5', 1.42, 0, 'naturel'); contre_mur(S, 'arbre_chat', '7', -1.4, 0, 'violet', .08)
    x, y, a = S.pos('7', .25, .45); S.sol(trone_mimi, x, y, a, .56, .56, 1.1, nom='perchoir de Mimi'); S(lambda I: L_.mimi(I, 'assis'), x, y, 1.065, a+15); x, y, a = S.pos('7', 1.35, .5); poser(S, 'coussin', x, y, a, 1, 'rose'); [S(O.bol, *S.pos('7', .95+.25*i, .95)[:2], .012, 0, .08, .045, BONB, CREME_, q) for i, q in ((-1, '#c9a58a'), (0, '#dfe8ec'))]; S.acc('7', 1.42, 1.5, portrait_mimi, .4, .26, .26)
    # au milieu : la table des expériences, les tabourets, le carton, le cercle de craie, les tapis
    S.sol(table_ronde, -1.35, -.7 if False else .35, 0, 1.55, 1.55, .8, .74, .76, nom='table des experiences'); S(table_experiences, -1.35, .35, .772, 20); S.lum.append(((-1.35, .35, 1.8), 24, W_)); poser(S, 'tabouret', -.35, .15, 0, 1, 'violet'); poser(S, 'tabouret', -1.75, -.75, 40, 2, 'naturel'); poser(S, 'carton', 1.35, -3.7, 25); S(carre_magique, 1.05, -1.55, .0105, 0, 1.05); poser(S, 'tapis', -.1, -3.05, 0, 0, 'violet'); poser(S, 'table', 2.75, -.35, 80, 0, 'rouge')
    x0, y0 = 2.75, -.35; [poser(S, i_, x0+dx, y0+dy, a_, s_, 'naturel', .765) for i_, dx, dy, a_, s_ in (('alambic', .05, .2, 60, 0), ('balance_or', .02, -.24, 80, 0), ('mortier', -.2, .0, 0, 0))]
    # ce qui est posé sur les meubles
    for mur, t, prof, z, i_, s_ in (('4', 1.0, .25, .86, 'oeil_cristal', 0), ('4', 1.3, .25, .86, 'livre', 2), ('4', 1.6, .25, .86, 'bougies', 0), ('3', 1.4, .2, .835, 'socle', 0), ('3', 1.65, .2, .835, 'lampe', 0)): 
        if i_: x, y, a = S.pos(mur, t, prof); poser(S, i_, x, y, a, s_, 'naturel', z)
    # aux murs : tout ce que le jeu permet d'accrocher
    for i_, mur, t, z, s_, c_ in (('etagere', '5', 1.5, 1.35, 0, 'naturel'), ('fioles_ingr', '3', 1.5, 1.45, 0, 'violet'), ('placard', '3', -1.5, 1.85, 1, 'vert'), ('suspendus', '5', -1.45, 1.95, 0, 'naturel'), ('horloge', '1', -1.35, 1.95, 1, 'rouge'), ('thermometre', '6', -1.25, 1.5, 0, 'naturel'), ('tableau', '1', -1.4, 1.35, 0, 'naturel'), ('herbes', '6', 1.5, 2.4, 0, 'naturel'), ('lanterne', '7', -.95, 1.9, 0, 'naturel'), ('lanterne', '2', 1.05, 2.0, 0, 'naturel'), ('guirlande', '7', 1.2, 2.5, 0, 'naturel'), ('fanions', '2', 1.35, 2.5, 0, 'rose'), ('fanions', '1', 1.2, 2.55, 0, 'vert'), ('fioles_ingr', '7', 1.4, 2.05, 2, 'rouge')): au_mur(S, i_, mur, t, z, s_, c_)
    S.garnir([(recette, .32, .19, .19, (1.15, 1.5, 1.85, 2.2), k) for k in range(16)]+[(planche_pleine, .5, .2, .34, (1.3, 1.7, 2.05), .5, .18, ('bocaux', 'gres', 'vides', 'livres')) for _ in range(9)]+[(crochet_u, .28, .62, .06, (1.7, 2.0, 1.45)) for _ in range(14)]+[(cadre_u, .42, .18, .18, (1.4, 1.8, 2.1), .3, .26) for _ in range(6)], 900, noms=TS, maxi=44)
    S.coins([(caisse_fioles, .5, .4, .4), (pile_grimoires, .42, .42, .75), (sac_sucre, .46, .46, .6), (O.panier, .42, .42, .3, .18, .22, True, 'racine'), (O.tonneau, .5, .5, .7, .21, .58, VIOL), (pile_grimoires, .42, .42, .75), (D.caisse_bocaux, .56, .36, .3, 4, 2, .055, .17), (O.seau, .34, .34, .3, .13, .24, True), (caisse_fioles, .5, .4, .4, 3), (sac_sucre, .46, .46, .6)]); menage_u(S, '0', 1.6) if S.libre_mur('0', 1.6, .4, 0, 1.4) else None
    S.milieu([(pile_grimoires, .5, .5, .8), (plante_u, .5, .5, 1.3, BONB), (sac_sucre, .5, .5, .6), (gueridon_u, .76, .76, .95, (CREME_, BONB)), (caisse_fioles, .5, .4, .4, 5), (coussins_u, 1.1, 1.1, .16, (VIOL, BONB, LAIT_O), .52), (O.tonneau, .5, .5, .7, .21, .58, BONB)], .55)
    # ce qui pend du chapeau, à toutes les hauteurs
    for i in range(46):
        a = i*2.4+.4; rr = .5+3.7*math.sqrt((i+.5)/46); x, y = math.cos(a)*rr, math.sin(a)*rr
        if y > YM-.3 or any(abs(y-q) < .2 for q in (-2.7, -.45)) or math.hypot(x-XE, y-YM+.7) < 1: continue
        zt = min(7.6, 2.98+(5.06-rr)/3.95*4.9); z = 2.12+.36*((i*7) % 5)
        with I.obj('pendus'):
            I.tube([(x, y, zt-.05), (x, y, z+.1)], .003, TI, C['lin_'], 3); k = i % 7
            if k == 0: pose(I, fiole, x, y, z-.1, i, ARCB[i % 7], 1.5)
            if k in (1, 6): pose(I, O.bouquet_pendu, x, y, z+.1, ('lavande', 'thym', 'souci', 'sauge')[i % 4], .36)
            if k == 2: I.rond((x, y, z+.05), (x, y, z-.09), .034, .001, 6, LUIT, ton=tuple(v*.5 for v in C[ARCB[(i+2) % 7]])); I.rond((x, y, z+.1), (x, y, z+.05), .001, .034, 6, LUIT, ton=tuple(v*.5 for v in C[ARCB[(i+2) % 7]]))
            if k == 3: [pose(I, bonbon, x, y, z+.06-.07*q, ARCB[(i+q) % 7], 2.0, rz=q) for q in range(6)]; I.tube([(x, y, z+.1), (x, y, z-.28)], .002, TI, C['creme'], 3)
            if k == 4: [V_.pose_dessin(I, D.etoile(.1, LAIT_O, 5), 0, T((x, y, z)) @ R(a+q, 4, 'Z')) for q in (0, math.pi)]
            if k == 5: pose(I, O.lanterne, x, y, z+.1, .26, .075, .0); S.lum.append(((x, y, z-.26), 13, W_))
    with I.obj('fanions'): D.fanions(I, (-4.3, YM-.12, ZM-.34), (.45, YM-.12, ZM-.34), 18, .1, (VIOL, BONB, LAIT_O, '#4fa3b5', CREME_), .19, .2)
    with I.obj('guirlandes'): D.guirlande(I, (-3.9, -2.85, 2.72), (3.9, -2.85, 2.72), .16)
    with I.obj('taches'): [I.tour([(q, .0095), (q*.6, .0105), (.002, .0105)], 12, LI, (x, y, 0), ton=C[c], irr=.35) for x, y, q, c in [(u(I, 3.2), u(I, 2.6)-.6, I.r.uniform(.03, .1), ARCB[i % 7]) for i in range(24)]]
    with I.obj('papiers tombes'): [V_.pose_dessin(I, [([(-.1, -.14), (.1, -.14), (.1, .14), (-.1, .14)], ('parchemin', 'papier', 'creme')[i % 3])]+sum((D.trait([(-.08, z_), (.06, z_)], .005, '#6a5a50', 1) for z_ in (.09, .06, .03, 0, -.03)), []), 0, T((x, y, .0115+.0006*i)) @ R(a, 4, 'Z') @ R(-math.pi/2, 4, 'X'), .0004) for i, (x, y, a) in enumerate([(u(I, 2.8), u(I, 2.2)-.8, u(I, 3)) for _ in range(13)])]
    S(lambda I: L_.mimi(I, 'couche', 1.25, None), *S.pos('5', .1, .95)[:2], .012, 60) if False else None; S.monte(0, -3.6, 2.4, 13, W_); S.monte(2.6, -1.6, 2.3, 15, W_); S.monte(-.8, 3.3, 2.2, 16, W_); S.monte(2.7, 3.0, 2.1, 10, W_); S.monte(0, -1.2, 5.2, 26, (.62, .6, 1)); S.jour(9); S.fini(); L1 = [(p, e*.75, c) for p, e, c in S.lum]
    L2, U = chambre(I, b, ap, YM, ZM, S.registre); import json; json.dump(S.registre, open('sortie/alchimiste-meubles.json', 'w'), ensure_ascii=False, indent=0); return L1+L2, [A, U]
def chambre(I, b, ap, y0, z0, reg):
    """LA CHAMBRE, sous le chapeau : le lit de lune, l'armoire, le miroir, l'arbre, le tapis, tout le ciel au-dessus"""
    P_ = N.poly((0, 0), ap*.97, 8).intersection(box(-9, y0+.12, 9, 9)); U = N.Piece(I, 'Chez l Alchimiste (chambre)', P_, [], z0, 2.6, [], 'alchi2'); U.zones = [rect(1.5, 2.4, y0, y0+.9)]; U.cibles = [(1.95, y0+.55), (0, 2.6)]; S = Ronde.__new__(Ronde); S.par = {}; b.update(wi=2*ap, di=2*ap, H=2.6); Salle.__init__(S, I, b, U); S.w = S.d = 4; S.H = 2.6; S.X = S.Y = ap*.8; S.occ = []; S.r = I.r; S.nb, S.registre = {}, reg; S.ap = ap
    poser(S, 'lit', -1.55, 3.05, 25, 0); poser(S, 'chevet', -.62, 3.95, 15, 0, 'rose'); poser(S, 'lampe_chevet', -.62, 3.95, 0, 0, 'naturel', .525); S.lum.append(((-.62, 3.9, 1.1), 12, (1, .72, .4))); poser(S, 'armoire_ch', .55, 4.05, 0, 0, 'violet') if False else poser(S, 'bibliotheque', .62, 4.12, -4, 0, 'violet'); poser(S, 'commode', -3.75, 2.62, 67.5, 1, 'rose'); poser(S, 'miroir', 3.05, 2.75, -62, 0, 'violet'); poser(S, 'tapis_grand', .25, 2.95, 0, 0); poser(S, 'pouf', .95, 2.75, 20, 0); poser(S, 'pouf', .15, 2.2, 0, 1); poser(S, 'mobile', -1.35, 2.75, 0, 0, 'naturel', 2.25)
    for i_, x, y, a, s_, z in (('vase', .4, 3.95, 0, 0, 1.27), ('cadre', .85, 3.98, 10, 0, 1.27), ('plante', 1.95, 3.55, 0, 2, 0), ('livre', .15, 2.6, 30, 2, 0), ('bougies', -3.45, 2.4, 0, 0, .86), ('oeil_cristal', -3.62, 2.75, 40, 2, .86)): poser(S, i_, x, y, a, s_, 'naturel', z)
    S(lambda I: L_.mimi(I, 'boule', 1.2, None) if False else chat(I, 'boule', '#d98a42', '#f6dcb2', '#a85a22', '#6fb05a', 1.05), .95, 2.75, .46, 30) if False else None; [S(pile_grimoires, x, y, .0, u(I, 90)) for x, y in ((1.3, 4.0), (-2.75, 3.6))]; S(D.caisse_bocaux, 2.6, 3.4, 0, -40, 3, 2, .055, .16); S(O.panier, -.2, 4.35, 0, 0, .17, .2, True, 'racine'); S(tas_linge, 2.35, 2.75, .0, 30, .22, (VIOL, BONB, CREME_)); S(O.sabots, -.9, 2.35, 0, 60)
    with I.obj('pendus du haut'):
        for i, (x, y) in enumerate(((-2.6, 2.3), (-.6, 3.2), (.6, 3.4), (1.6, 3.0), (2.6, 2.2), (-3.4, 2.2), (0, 2.3), (-.2, 3.8), (3.3, 2.1))):
            rr = math.hypot(x, y); zt = 2.98+(5.06-rr)/3.95*4.9; z = min(zt-.25, z0+1.75+.12*(i % 3)); I.tube([(x, y, zt-.05), (x, y, z)], .003, TI, C['lin_'], 3); (pose(I, O.bouquet_pendu, x, y, z, ('lavande', 'camo' if False else 'souci')[i % 2], .3) if i % 3 == 0 else [V_.pose_dessin(I, D.etoile(.08, LAIT_O, 5), 0, T((x, y, z-.06)) @ R(q+i, 4, 'Z')) for q in (0, math.pi)] if i % 3 == 1 else pose(I, sucette, x, y, z-.2, ARCB[i % 7], CREME_, .05, .12))
    S.lum += [((1.2, 2.6, 2.2), 14, W_), ((-2.6, 2.6, 1.8), 10, W_)]; return [((x, y, z+z0), e*.75, c) for (x, y, z), e, c in S.lum], U
def caisse_fioles(I, k=0): I.bloc((0, 0, .14), (.46, .34, .28), B, .014, ton=nu(I, 'clair')); I.bloc((0, 0, .27), (.4, .28, .02), OS, .004, ton=nu(I, 'jaune')); [pose(I, fiole, -.15+.1*(i % 4), -.08+.15*(i//4), .24, i+k, ARCB[(i+k) % 7], 1.15) for i in range(8)]
def hublot(I, c, r=.56, zc=1.74, l=.68, z0=1.0, z1=2.45):
    """la fenêtre ronde : l'enduit jusqu'au cercle, et un gros anneau de bois tourné"""
    n = 48; V = []
    for i in range(n): a = i/n*tau; dx, dz = math.cos(a), math.sin(a); k = min(l/max(1e-6, abs(dx)), ((z1-zc) if dz > 0 else (zc-z0))/max(1e-6, abs(dz))); V += [(dx*r, -.03, zc+dz*r), (dx*k, -.026, zc+dz*k)]
    I.ajoute(V, [[2*i, 2*((i+1) % n), 2*((i+1) % n)+1, 2*i+1][::-1] for i in range(n)], EN, c); [I.tube([(math.cos(a)*(r+.06), -.05, zc+math.sin(a)*(r+.06)) for a in [(i+j/5*.96)/9*tau for j in range(6)]], .062, B, nu(I, '#6a4a3a', .85, 1.15), 9) for i in range(9)]; [I.boule((math.cos(a)*(r+.06), -.115, zc+math.sin(a)*(r+.06)), .014, ME, 1, ton=C['laiton']) for a in [i/9*tau for i in range(9)]]; I.bloc((0, -.13, zc-r-.12), (1.25, .24, .06), B, .02, ton=nu(I, '#6a4a3a'))
def table_ronde(I, r=.7, h=.76): I.tour([(.3, 0), (.32, .05), (.12, .12), (.09, h*.55), (.2, h-.07)], 20, B, ton=nu(I, '#4a3550')); I.tour([(r*.97, h-.06), (r, h-.035), (r*.99, h), (.003, h+.001)], 34, B, ton=nu(I, '#8a6048'), irr=.02); [I.tube([(math.cos(a)*r*.2, math.sin(a)*r*.2, .16), (math.cos(a)*r*.6, math.sin(a)*r*.6, .05), (math.cos(a)*r*.72, math.sin(a)*r*.72, .02)], [.05, .04, .045], B, nu(I, '#4a3550'), 9, 2) for a in (.3, 2.4, 4.5)]
def tapis_etoile(I, r=.7): D.tapis_rond(I, r, (VIOL, CREME_, BONB, VIOL, LAIT_O, NUITA)); 
def recette(I, k=0):
    """une recette griffonnée, avec son dessin et ses ratures"""
    with I.dans(R(u(I, .15), 4, 'Y')): V_.pose_dessin(I, [([(-.13, -.17), (.13, -.16), (.125, .17), (-.13, .165)], ('parchemin', 'papier', '#e9d9c0')[k % 3])]+D.tr({0:D.chaudron(.13), 1:D.tr(D.spirale(.05, BONB, 2, .012), 0, .05), 2:D.tr(D.etoile(.05, LAIT_O, 5), 0, .05), 3:D.tr(D.fleur(.05, VIOL, LAIT_O, 6), 0, .05)}[k % 4], 0, .02)+sum((D.trait([(-.1, z), (.02+.07*((q*3+k) % 2), z)], .007, '#5a4a48', 1) for q, z in enumerate((-.02, -.05, -.08, -.11))), [])+(D.trait([(-.1, -.055), (.08, -.045)], .006, '#b5302a', 1) if k % 2 else []), -.006); I.boule((0, -.01, .15), .007, EM, 1, ton=C[ARCB[k % 7]])
def portrait_mimi(I): V_.pose_dessin(I, V_.ov(0, 0, .17, .21, '#3f5a6a', 24)+D.tr(tete_dessin('caramel', .75), 0, .0), -.012); I.tube([(math.cos(a)*.175, -.018, math.sin(a)*.215) for a in [i/26*tau for i in range(26)]], .022, B, nu(I, LAIT_O), 8, 0, True)
def pile_grimoires(I): z = 0; [(pose(I, O.livre_couche, u(I, .03), u(I, .03), sum((.05+.012*(q % 3)) for q in range(i)), .32-.01*i, .24, .05+.012*(i % 3)-.002, (VIOL, '#7a3a3a', '#3f6a5f', '#8a6a3a', '#35506a')[i % 5], rz=u(I, .5))) for i in range(9)]
def sac_sucre(I): salles.sac(I, .2, .46, '#efe6dc', True, '#ffffff'); V_.pose_dessin(I, D.tr(D.spirale(.05, BONB, 2, .012), 0, .24), -.207)
