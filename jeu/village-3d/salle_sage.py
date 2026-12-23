"""La maison du Sage : en bas, la salle où il reçoit le village et apprend à lire aux enfants ; sous les toits, son bureau, avec le ciel peint au-dessus de sa tête."""
from salles import *
import objets as O, objets2 as M2, deco as D
NUIT, OR = '#27365c', '#e6bd55'
def constellation(P_, L_, r=.03): return sum((D.trait([P_[a], P_[b]], .006, '#8fa3c8', 1) for a, b in L_), [])+sum((D.tr(D.etoile(r*(1.25 if i % 3 == 0 else .85), OR, 5 if i % 2 else 4, .4), x, z) for i, (x, z) in enumerate(P_)), [])
CIELS = [([(-.42, .1), (-.2, .16), (0, .06), (.2, 0), (.24, -.2), (.52, -.22), (.5, .02)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)]), ([(-.4, .14), (-.18, -.08), (0, .1), (.2, -.1), (.42, .12)], [(0, 1), (1, 2), (2, 3), (3, 4)]), ([(-.1, .4), (.12, .34), (-.08, .02), (.02, 0), (.12, -.02), (-.14, -.36), (.16, -.38)], [(0, 2), (1, 4), (2, 3), (3, 4), (2, 5), (4, 6), (0, 1), (5, 6)]), ([(-.35, -.1), (-.1, .02), (.12, 0), (.3, .16), (.36, -.06), (.12, -.24)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 2)]), ([(0, .3), (.1, .06), (.32, .04), (.14, -.1), (.2, -.32), (0, -.18), (-.2, -.32), (-.14, -.1), (-.32, .04), (-.1, .06)], [(i, (i+1) % 10) for i in range(10)])]
def telescope(I, h=1.25):
    """la lunette de cuivre sur son trépied"""
    [I.tube([(0, 0, h*.72), (math.cos(a)*.34, math.sin(a)*.34, .005)], [.022, .015], B, nu(I, 'chene'), 8) for a in (.5, 2.6, 4.7)]; I.tour([(.05, 0), (.06, .02), (.045, .07), (.02, .1)], 14, ME, (0, 0, h*.7), ton=C['laiton'])
    d = Vector((0, -.82, .57)); o = Vector((0, 0, h*.72+.13)); L = [(-.42, .03), (-.3, .034), (-.28, .044), (0, .046), (.02, .058), (.42, .06), (.44, .072), (.5, .074)]; I.tube([o+d*s for s, r in L], [r for s, r in L], ME, nu(I, 'cuivre', .85, 1), 16); [I.tube([o+d*s, o+d*(s+.03)], .066 if s > 0 else .05, ME, C['laiton'], 16) for s in (-.29, .01, .43)]; I.tube([o+d*.499, o+d*.502], .062, VE, C['verre'], 16)
def globe(I, r=.2):
    """un globe des terres connues, peint à la main"""
    I.tour([(.13, .001), (.135, .015), (.05, .035), (.022, .06), (.03, .11), (.014, .14)], 18, B, ton=nu(I, 'chene')); c = Vector((0, 0, .15+r)); from mathutils import noise as ns; n, m = 28, 18; ph = u(I, 9)
    I.nappe(lambda a, b: c+Vector((math.cos(a*tau)*math.sin(b*math.pi), math.sin(a*tau)*math.sin(b*math.pi), math.cos(b*math.pi)))*r, n, m, EM, lambda a, b: mel('#6f8f5a', 'souci', .25) if ns.noise(Vector((math.cos(a*tau)*math.sin(b*math.pi)*1.6+ph, math.sin(a*tau)*math.sin(b*math.pi)*1.6, math.cos(b*math.pi)*1.6))) > .08 else mel('embleu', '#7fb0bd', .55)); I.tube([c+Vector((math.sin(t/20*math.pi)*.0+math.cos(-1.2+t/20*math.pi)*(r+.02), 0, math.sin(-1.2+t/20*math.pi)*(r+.02))) for t in range(21)], .009, ME, C['laiton'], 7)
def pupitre(I, c='miel'):
    """un petit pupitre d'écolier, son encrier, son ardoise"""
    [I.poutre((x, y, .001), (x*.95, y, .5 if y < 0 else .56), .045, .045, B, .01, ton=nu(I, c)) for x in (-.25, .25) for y in (-.16, .16)]
    with I.dans(T((0, 0, .555)) @ R(.18, 4, 'X')): I.bloc((0, 0, 0), (.62, .42, .03), B, .012, ton=nu(I, c)); I.bloc((-.08, -.01, .021), (.25, .18, .01), MA, .003, ton=nu(I, 'charbon')); D_ = I.r.choice((D.soleil(.05), D.etoile(.05, 'creme'), D.fleur(.05, 'creme', 'jaune'))); [I.ajoute([(x-.08, z-.01, .0275+.0003*k) for x, z in P_], [list(range(len(P_)))], MA, c_) for k, (P_, c_) in enumerate((q, C['creme']) for q, _ in D_)]; I.tour([(.018, 0), (.02, .02), (.014, .025)], 10, EM, (.24, .13, .015), ton=C['encre'])
def tableau_noir(I, l=1.25, h=.85):
    """le tableau où il apprend à lire aux enfants : des lettres, un soleil, un compte de pommes"""
    [I.bloc((0, -.03, s*h/2), (l+.08, .05, .07), B, .014, ton=nu(I, 'chene')) for s in (-1, 1)]; [I.bloc((s*l/2, -.03, 0), (.07, .05, h), B, .014, ton=nu(I, 'chene')) for s in (-1, 1)]; I.bloc((0, -.018, 0), (l, .02, h), MA, .001, ton=C['#2e3a38']); I.bloc((0, -.075, -h/2-.02), (l*.6, .07, .02), B, .006, ton=nu(I, 'chene')); [I.rond((-.2+.09*i, -.085, -h/2-.0), (-.14+.09*i, -.08, -h/2-.0), .008, .008, 6, MA, ton=C[q]) for i, q in enumerate(('creme', 'souci', 'embleu', 'creme'))]
    w = .017; t = lambda P_, n=1: D.trait(P_, w, 'creme', n); A_ = t([(0, 0), (.07, .2), (.14, 0)])+t([(.03, .07), (.11, .07)]); B_ = t([(0, 0), (0, .2)])+t([(0, .2), (.1, .16), (.0, .1)], 4)+t([(0, .1), (.12, .05), (0, 0)], 4); C_ = t([(.12, .17), (.03, .19), (.0, .1), (.03, .01), (.12, .03)], 4); G = D.tr(A_, -.52, .1)+D.tr(B_, -.28, .1)+D.tr(C_, -.07, .1)+D.tr(D.soleil(.12, 'souci', 'creme'), .4, .2)+D.tr(t([(0, 0), (.05, .05), (.1, 0), (.15, .05), (.2, 0), (.25, .05), (.3, 0)], 3), -.5, -.08)+sum((D.rond(-.46+.13*i, -.26, .038, 'rouge_', 10) for i in range(3)), [])+t([(-.02, -.26), (.08, -.26)])+t([(.03, -.21), (.03, -.31)])+sum((D.rond(.17+.13*i, -.26, .038, 'souci', 10) for i in range(2)), []); [I.ajoute([(x, -.0285-.0002*(k % 5), z) for x, z in P_], [list(range(len(P_)))], MA, nu(I, c, .85, 1)) for k, (P_, c) in enumerate(G)]
def rouleaux_debout(I, r=.2, h=.36, n=13): O.panier(I, r, h, True, 'miel'); [(I.rond((math.cos(i*2.4)*r*.7*math.sqrt(i/n), math.sin(i*2.4)*r*.7*math.sqrt(i/n), .05), (math.cos(i*2.4)*r*1.05*math.sqrt(i/n), math.sin(i*2.4)*r*1.05*math.sqrt(i/n), h+I.r.uniform(.16, .42)), .036, .036, 12, PA, ton=nu(I, ('parchemin', 'papier', 'kraft')[i % 3], .9, 1.05))) for i in range(n)]
def echiquier(I): I.bloc((0, 0, .012), (.36, .36, .022), B, .006, ton=nu(I, 'sombre')); [I.bloc((-.14+.04*i, -.14+.04*j, .0245), (.039, .039, .003), B, .0005, ton=C['creme'] if (i+j) % 2 else nu(I, 'rouge')) for i in range(8) for j in range(8)]; [I.tour([(.013, 0), (.009, .012), (.006, .03+.012*(k % 3)), (.01, .038+.012*(k % 3)), (.002, .048+.012*(k % 3))], 8, B, (-.14+.04*i, -.14+.04*j, .026), ton=C['creme'] if j < 4 else C['noir']) for k, (i, j) in enumerate(((0, 0), (1, 0), (3, 1), (4, 2), (6, 0), (2, 3), (5, 5), (3, 6), (1, 7), (6, 7), (4, 7), (0, 5), (7, 6)))]
def grand_bureau(I, l=1.9, p=.86, h=.8):
    """le bureau du Sage : deux caissons à tiroirs, un plateau épais taillé d'une pièce"""
    O.planche(I, -l/2, l/2, -p/2, p/2, h, .07, 'rouge', 3, .02)
    for s in (-1, 1): x = s*(l/2-.3); I.bloc((x, .02, .36), (.5, p-.14, .7), B, .018, ton=nu(I, 'brun', .9, 1.05)); [(I.bloc((x, -p/2+.075, .13+.225*k), (.42, .03, .195), B, .012, ton=nu(I, 'rouge', .95, 1.15)), I.boule((x, -p/2+.045, .13+.225*k), .022, B, 2, ton=nu(I, 'miel'))) for k in range(3)]
    I.bloc((0, p/2-.1, .42), (l-1.05, .03, .5), B, .01, ton=nu(I, 'brun', .8, .9)); I.bloc((0, -p/2+.075, h-.13), (l-1.12, .03, .11), B, .01, ton=nu(I, 'rouge')); I.boule((0, -p/2+.045, h-.13), .018, B, 2, ton=nu(I, 'miel'))
def lit_du_sage(I): O.lit(I, .95, 1.9, 'rouge', 'marine', 'souci')
def lutrin(I):
    """le grand livre du village sur son pied sculpté"""
    I.tour([(.22, .001), (.23, .03), (.12, .06), (.05, .1), (.065, .2), (.04, .3), (.06, .55), (.035, .7), (.05, .95), (.08, 1.0)], 16, B, ton=nu(I, 'rouge'))
    with I.dans(T((0, 0, 1.04)) @ R(.5, 4, 'X')): I.bloc((0, 0, 0), (.6, .44, .035), B, .012, ton=nu(I, 'rouge')); I.bloc((0, -.21, .035), (.6, .03, .05), B, .01, ton=nu(I, 'rouge')); pose(I, O.livre_ouvert, 0, .01, .02, .52, .36, 'papier', O.montagnes)
def pierres_a_runes(I):
    """trois pierres gravées, trouvées dans la forêt, posées sur leur tablette"""
    I.bloc((0, -.13, 0), (.95, .24, .045), B, .014, ton=nu(I, 'sombre')); [I.poutre((x, -.03, -.2), (x, -.2, -.03), .045, .045, B, .012, ton=nu(I, 'sombre')) for x in (-.36, .36)]
    for k, (x, h) in enumerate(((-.3, .3), (0, .36), (.3, .27))): I.bloc((x, -.12, .024+h/2), (.2, .1, h), P, .04, (0, u(I, .06), 0), haut=(.7, .8), ton=nu(I, '#7d8896')); w = .012; [I.tube([(x+a*.05, -.175, .03+h*(.2+b_*.6)) for a, b_ in q], .0055, EM, C['#8fd0e0'], 5) for q in (((0, 0), (0, 1)), ((0, 1), (1, .7), (0, .45)) if k != 1 else ((-1, .8), (0, .5), (1, .8)), ((0, .45), (1, 0)) if k == 0 else ((-1, .2), (1, .2)))]
def rose_des_vents(r=.95):
    L = D.rond(0, 0, r, NUIT, 40)+D.rond(0, 0, r*.93, '#d9b56a', 40)+D.rond(0, 0, r*.9, NUIT, 40)+D.rond(0, 0, r*.62, '#d9b56a', 36)+D.rond(0, 0, r*.6, '#35477a', 36)
    for k, (R_, w, c, c2) in enumerate(((.86, .1, '#b8453a', '#e8dcc0'), (.66, .085, '#e8dcc0', '#c98a3c'))):
        for i in range(4): a = i*math.pi/2+(math.pi/4 if k == 0 else 0); t = (math.cos(a)*r*R_*(.75 if k == 0 else 1.25), math.sin(a)*r*R_*(.75 if k == 0 else 1.25)); g = [(math.cos(a+s*.785)*r*w*1.6, math.sin(a+s*.785)*r*w*1.6) for s in (-1, 1)]; L += [([(0, 0), g[0], t], c), ([(0, 0), t, g[1]], c2)]
    L += D.tr(D.soleil(r*.2, 'souci', 'jaune', 12), 0, 0); L += sum((D.tr(D.etoile(.05, OR, 4 if i % 2 else 6, .4), math.cos((i+.5)/16*tau)*r*.76, math.sin((i+.5)/16*tau)*r*.76) for i in range(16)), []); return L
def salle(b, I):
    A, = pieces_de(b, I, 'sage'); S = Salle(I, b, A); r = I.r; w, d, H = S.w, S.d, S.H; X, Y = w/2, d/2
    A.b = [q for q in A.b if q[3] != 'atre']; A.zones = [rect(.4, 2.0, -Y, -Y+1.2), rect(-X, -X+.8, 1.05, 2.15)]; A.cibles = [(1.2, -Y+.9), (-X+.6, 1.6), (X-1.6, .1), (0, .2)]
    with I.obj('#sol'): tomettes(I, w, d, .15, '#8f5a4a')
    murs(S, '#c9cfd6', 2, True, (), {'v':'#8fa1b8', 'g':'#d8cba8'}, NUIT, .95); poteaux(S, [('a', .1), ('g', -.35), ('d', 1.6)]); plinthes(S, 'sombre', .18)
    plafond(S, [(-1.25, -X, X), (1.55, -X, X)], .9, solives=('#6b3a22', '#46587c', '#6b3a22', '#7d8a9c'), lambris='#7f8fae', escalier=False)
    # ---- LA DÉCO : le zodiaque en frise, la carte de la vallée peinte au mur, des étoiles au pochoir
    pin = D.Pinceau(I); ps = D.Pinceau(I, ('#solives',)); lunes = lambda I, L: sum(((D.tr(D.lune(.075, OR), (k+.5)*.34, 0, 0, 1, 1 if k % 4 else -1) if k % 2 == 0 else D.tr(D.etoile(.07, OR, 5 if k % 4 == 1 else 8), (k+.5)*.34, 0)) for k in range(int(L/.34))), [])
    for nom in 'avgd': D.frise(S, pin, nom, H-.42, lunes, partout=True); D.frise(S, pin, nom, H-.54, D.filet, 0, .016, NUIT, partout=True); D.frise(S, pin, nom, .95, D.filet, 0, .036, OR, partout=True); D.frise(S, pin, nom, .52, lambda I, L: sum((D.tr(D.etoile(.05 if k % 2 else .035, OR, 4 if k % 2 else 6, .38), (k+.5)*.27, 0 if k % 2 else .06) for k in range(int(L/.27))), []), partout=True)
    vallee = [([(-1.0, 0), (1.0, 0), (1.0, 1.15), (-1.0, 1.15)], '#e9d7a8')]+sum((D.trait(q, .03, '#8a5a34', 1) for q in ([(-1, 0), (1, 0)], [(1, 0), (1, 1.15)], [(1, 1.15), (-1, 1.15)], [(-1, 1.15), (-1, 0)])), [])+D.trait([(-.95, .3), (-.5, .42), (-.1, .3), (.3, .45), (.95, .35)], .06, '#6f9fb5', 7)+sum((D.petale(x, .72+z, .17, .1, math.pi/2, '#5f7f4a') for x, z in [(-.85+.13*i, .05*((i*3) % 4)) for i in range(6)]+[(-.8+.14*i, .17+.04*(i % 2)) for i in range(5)]), [])+sum(([([(x-.05, z), (x+.05, z), (x+.05, z+.07), (x-.05, z+.07)], '#f0e2c0'), ([(x-.07, z+.07), (x+.07, z+.07), (x, z+.14)], '#b8553a')] for x, z in ((.05, .56), (.22, .62), (.38, .57), (.16, .74), (.34, .76), (.52, .7), (-.06, .7))), [])+[([(.24, .86), (.31, .86), (.31, 1.0), (.24, 1.0)], '#c9b896'), ([(.22, 1.0), (.33, 1.0), (.275, 1.1)], '#46587c')]+D.trait([(-.6, .1), (-.2, .2), (.1, .5), (.5, .66), (.9, .95)], .014, '#a8703c', 6)+sum(([([(x-.13, .9), (x+.13, .9), (x, 1.09)], '#8d97a3'), ([(x-.045, 1.025), (x+.045, 1.025), (x, 1.09)], 'creme')] for x in (.62, .8)), [])+D.tr(D.etoile(.1, '#b8453a', 4, .3), -.8, .2)+D.tr(D.rond(0, 0, .03, OR), -.8, .2)
    D.peint(S, pin, 'g', -1.85, 1.12, vallee, 0, .98)
    for y in (-1.25, 1.55): D.poutre_peinte(S, ps, y, -X+.1, X-.1, H-.41, lunes)
    # ---- la cheminée, le fauteuil, la bouilloire
    S.sol(O.cheminee, X-.03, .1, -90, 1.9, .78, H, 1.9, H-.08, .78, (1.05, .92), 'pierre', H-.08, dy=-.39, nom='#cheminee'); S.lum.append(((X-1.15, .1, .9), 34, (1, .56, .24))); S(O.serviteur, X-.03, -1.12, 1.3, -90)
    S.sol(O.chaise_u, 1.35, 1.15, 60, .46, .46, 1.0, nom='chaise'); S(D.peau, 1.55, .1, .004, 90, 1.35, .95, '#d9d2c2', '#8f8a80')
    # ---- la classe : le tableau noir, trois pupitres et leurs tabourets, tous différents
    mural(S, 'v', -1.0+.0, 1.72, tableau_noir, 1.1, .76) if False else mural(S, 'v', 0, 1.62, tableau_noir, 1.25, .85)
    for (x, y, a), c in zip(((-1.35, 1.75, 6), (-.45, 1.55, -4), (.45, 1.85, 9)), ('miel', 'chene', 'gris')): S.sol(pupitre, x, y, a, .66, .46, .62, c, nom='pupitre'); S.sol(O.tabouret_u, x+.02, y-.5, 0, .32, .32, .4, .15, .36, nom='tabouret')
    # ---- la bibliothèque du village, au fond à gauche, et les bocaux de curiosités à droite
    etageres(S, -X+.62, Y-.03, 0, 1.1, 2.4, .34, (['livres'], ['livres'], ['rouleaux', 'boites'], ['livres'], ['livres'], ['boites', 'cruches']), None, 'sombre', 'vertfonce', 1) if False else etageres(S, -2.95, Y-.03, 0, .6, 2.42, .34, (['livres'], ['rouleaux', 'boites'], ['livres'], ['livres'], ['livres'], ['boites', 'vides']), None, 'sombre', 'marine', 1)
    etageres(S, 2.95, Y-.03, 0, .6, 2.42, .34, (['paniers'], ['gres'], ['bols', 'assiettes'], ['chopes', 'verres'], ['cruches', 'bouteilles'], ['boites']), None, 'gris', 'bleu', 1)
    # ---- la grande table : le registre des habitants, le jeu d'échecs, la soupe
    t = (-.55, -1.3, 0); ht = S.sol(O.table_u, *t, 1.75, .9, .8, 1.7, .86, .78, nom='table')
    for f, x, y, a, *k in ((O.livre_ouvert, -.45, .02, 4, .5, .35, 'papier', O.lignes), (echiquier, .38, .08, 18), (O.encrier, -.1, .26, 0), (O.plume, -.02, .12, 50), (O.bougie, .02, -.24, 0, .14, .02), (O.chope, .66, -.22, 30, 'creme', 'embleu'), (O.pile_livres, -.68, .26, 20, 3)): S(f, t[0]+x, t[1]+y, ht+.004, a, *k)
    S.sol(O.chaise_u, -1.0, -.62, 180, .46, .46, .95, nom='chaise'); S.sol(O.chaise_u, -.1, -2.0, 0, .46, .46, .95, nom='chaise'); S.sol(O.banc_u, -.2, -.6, 0, .8, .32, .46, .78, nom='banc'); S(D.tapis_rond, -.55, -1.3, .004, 0, 1.25, ('marine', 'creme', '#46587c', 'souci', 'creme', 'marine'))
    # ---- le mur de gauche et la porte : le globe, les plantes, le ménage, les capes
    S.sol(O.coffre, -X+.33, -2.2, 90, .95, .5, .48, .9, .46, .44, False, 'rouge', nom='coffre'); S(globe, -X+.33, -2.35, .5, 0, .17); S(O.sphere, -X+.33, -1.95, .5, 30, .13); S.sol(rouleaux_debout, -X+.36, -1.35, 0, .48, .48, .7, .19, .34, nom='rouleaux'); S.sol(D.balais, -X+.42, -Y+.42, 0, .4, .4, 1.5, .17, .34, 5, nom='seau a balais')
    patere(S, 'a', 2.62, 1.85, 5); console(S, 'a', 2.05, 3.2, 2.2, .26, 'sombre'); etal(S, 'a', 2.08, 3.17, 2.2, [(D.bocal_vide, .06, .18), (O.pot, .08, .2, 'gres', 'embleu'), (boite, .24, .18, .15, 'vert'), (D.bocal_vide, .055, .2, False, 'marine'), (O.cruche, .07, .2, 'creme')]); S.sol(O.banc_u, 2.62, -Y+.25, 0, 1.0, .32, .46, .95, nom='banc'); S(O.sabots, 2.85, -Y+.28, .003, 170)
    S.sol(O.table_u, X-.36, -2.25, 90, 1.0, .56, .8, .95, .54, .8, nom='desserte'); [S(f, X-.36+x, -2.25+y, .806, a, *k) for f, x, y, a, *k in ((O.cruche, .08, -.3, 200, .09, .24, 'embleu'), (O.miche, -.02, .02, 20, .085), (O.panier, .02, .3, 0, .13, .1, False, 'miel'), (O.theiere, -.12, -.2, 60, 'cuivre', .07))]
    for nom, x, z, f, *k in (('a', -.34, 1.75, M2.cadre_plante, .26, .36), ('a', -.34, 1.3, O.cadre, .26, .22), ('a', -2.5, 1.7, O.assiette_murale, .17, 'poisson'), ('a', -2.5, 1.25, O.cadre, .3, .24), ('d', -1.2, 2.1, O.assiette_murale, .15, 'fleur')): mural(S, nom, x, z, f, *k, rz=u(I, .03))
    for x, y in ((-.6, -1.25), (.2, 1.0), (2.2, -1.9)): S(O.lanterne, x, y, H-(.55 if y == -1.25 else .3), 0, .34, .11, .12); S.lum.append(((x, y, H-(1.0 if y == -1.25 else .8)), 24, (1, .74, .44)))
    S(D.mobile, -.45, 1.7-.75+.3, H-.3, 20, .5, 'astres') if False else None; 
    # ---- le coin des contes devant le feu, le lutrin au grand livre, les pierres à runes, les herbes, le ciel qui tourne
    for x, y, a, c, l_ in ((1.05, -.35, 20, 'marine', .5), (1.1, .5, -30, 'souci', .46), (1.75, .72, 70, 'rouge_', .48), (.62, .1, 10, '#7fa0b0', .5)): S(O.coussin, x, y, .02, a, l_, l_-.04, .2, mel(c, 'creme', .12))
    S.sol(lutrin, 1.62, 2.45, -18, .62, .5, 1.25, nom='lutrin'); S(pierres_a_runes, -X+.03, 2.66, 1.5, 90)
    S(D.mobile, -.45, .55, H-.32, 20, .5, 'astres'); [S(O.bouquet_pendu, x, 1.33, H-.32, r.uniform(0, 360), q_, .36) for x, q_ in ((1.3, 'sauge'), (1.62, 'lavande'), (1.95, 'thym'), (2.3, 'olivier'))]
    S(O.pot_plante, 1.875, Y-.13, 1.03, 0, .085, .13, 'embleu', 'feuille', 'camo'); S(O.pot_plante, -1.875, Y-.13, 1.03, 0, .08, .12, 'terre', 'sauge', 'souci'); S(O.pile_livres, -1.6, Y-.13, 1.02, 10, 3)
    S.lum.append(((.3, 2.3, 2.1), 14, (1, .78, .5))); S.fini()
    L2, U = bureau(b, I); return S.lum+L2, [A, U]
# ================================================================== sous les toits
def carte_pendue(I, l=.5, h=.62):
    """une vieille carte du ciel, déroulée au mur entre deux baguettes"""
    [I.rond((-l/2-.03, -.03, s*h/2), (l/2+.03, -.03, s*h/2), .014, .014, 10, B, ton=nu(I, 'rouge')) for s in (-1, 1)]; I.nappe(lambda a, b: ((a-.5)*l, -.026-.008*math.sin(b*math.pi*3), (b-.5)*h), 8, 12, PA, C['parchemin']); G = D.tr(D.rond(0, 0, .2, NUIT, 28)+D.rond(0, 0, .185, '#46587c', 28), 0, .04)+D.tr(constellation(*CIELS[4], r=.022), 0, .04, 0, .45)+D.tr(D.soleil(.05), -.17, -.23)+D.tr(D.lune(.045, NUIT), .17, -.23); [I.ajoute([(x, -.0365-.0004*(k % 9), z) for x, z in P_], [list(range(len(P_)))], MA, C[c]) for k, (P_, c) in enumerate(G)]
def bureau(b, I):
    I.T = Matrix.Identity(4); w, d, H = b['wi'], b['di'], b['H']; X, Y = w/2, d/2; z0 = H+.02; r = I.r; rise = b['rise']*(b['di']/b['ds']); YP = 2.78
    U = Piece(I, b['nom']+' (bureau)', rect(-X, X, -YP, YP), murs_rect(w, 2*YP, {}), z0, 2.3, [(0, -.5, .5, 2.2)], 'bureau'); U.zones = [rect(-X, -X+.8, 1.1, 2.1)]; U.cibles = [(-X+.6, 1.55), (0, .2), (-.75, -1.0), (1.4, .3)]; S = Salle(I, b, U); S.w, S.d, S.H = w, 2*YP, 2.3
    U.bloque(rect(X-.75, X, -.35, .55), 0, 9, 'conduit')
    with I.obj('#plancher du bureau'):          # le plancher repose sur les solives du bas
        y = -Y
        while y < Y-.01:
            h = min(r.uniform(.16, .27), Y-y); x = -X
            while x < X-.01: l = min(r.uniform(1.3, 2.8), X-x); I.bloc((x+l/2, y+h/2, z0-.02), (l, h+.004, .04), B, .007, ton=nu(I, '#6b4030', .8, 1.1), main=.45); x += l
            y += h
        I.bloc((-X-.36, 1.6, z0-.05), (.95, .92, .1), B, .015, ton=nu(I, 'brun'))          # le seuil, vers l'escalier de la tour
    # la pente du toit : des planches bleu nuit, le ciel peint dessus
    ph = math.atan2(rise-.34, Y); s_, c_ = math.sin(ph), math.cos(ph); L = math.hypot(Y, rise-.34); zb = H+.2; pt = lambda s, t: Vector((0, s*(Y-c_*L*t), zb+s_*L*t)); n = 17
    with I.obj('#ciel'):
        for s in (-1, 1):
            for i in range(n):
                x = -X
                while x < X-.01: l = min(r.uniform(1.4, 3.0), X-x); l = X-x if X-x-l < .4 else l; I.bloc((0, 0, 0), (l, L/n+.004, .024), B, .005, ton=nu(I, NUIT, .8, 1.15), main=.3) if False else dans_bloc(I, T(pt(s, (i+.5)/n)+Vector((x+l/2, 0, 0))) @ R(-s*ph, 4, 'X'), (l, L/n+.004, .024), nu(I, NUIT, .82, 1.15)); x += l
    ciel = D.Pinceau(I, ('#ciel',))
    def M(s, x, t): return T(pt(s, t)+Vector((x, 0, 0))) @ (R(math.pi, 4, 'Z') if s < 0 else Matrix.Identity(4)) @ R(math.pi/2-ph, 4, 'X')
    for s in (-1, 1):
        for i in range(240): ciel(M(s, u(I, X-.1), r.uniform(.12, .97)), D.etoile(r.choice((.018, .022, .03, .045)), r.choice((OR, OR, '#f2e6c4', '#b9c6e2')), r.choice((4, 5, 6)), .4, r.random()*3), .08, .2, fond=NUIT)
        for k, x in enumerate((-2.25, 0, 2.2)): ciel(M(s, x, .5+.12*(k % 2)), D.tr(constellation(*CIELS[(k+(s > 0)*2) % 5]), 0, 0, u(I, .4), 1.15), .06, .2, fond=NUIT)
    ciel(M(1, -1.1, .68), D.tr(D.lune(.26, '#f2e6c4'), 0, 0, .3), .05, .2, fond=NUIT); ciel(M(-1, 1.15, .72), D.tr(D.soleil(.3, 'souci', OR, 18), 0, 0), .05, .2, fond=NUIT)
    # les pignons : un enduit bleu-gris, avec un soubassement de bois
    zf = lambda y: zb+(Y-abs(y))*math.tan(ph)
    with I.obj('#enduit'):
        for sx in (-1, 1):
            ys = sorted({-Y+.01, 0, Y-.01}|({-1.8, -.8, 1.1, 2.1} if sx < 0 else set()))
            for p, q in zip(ys, ys[1:]):
                tr_ = [(3.72, 4.87)] if sx < 0 and -1.8 <= p < -.85 else [(z0-.1, 4.72)] if sx < 0 and 1.1 <= p < 2.0 else []; z = z0-.03
                for a_, b_ in tr_+[(None, None)]:
                    za, zc = (zf(p), zf(q)) if a_ is None else (a_, a_)
                    if max(za, zc)-z > .01: k = [(p, z), (q, z), (q, max(z, zc)), (p, max(z, za))]; I.ajoute([(sx*(X-e), y, w_) for e in (0, .024) for y, w_ in k], [[0, 1, 2, 3], [7, 6, 5, 4]]+[[i, 4+i, 4+(i+1) % 4, (i+1) % 4] for i in range(4)], EN, nu(I, '#aab4c4', .97, 1.02))
                    z = b_ or z
    with I.obj('#encadrements'):
        for y in (-1.86, -.74): I.bloc((-X+.05, y, 4.3), (.1, .12, 1.4), B, .02, ton=nu(I, 'brun'))
        for z in (3.66, 4.94): I.bloc((-X+.06, -1.3, z), (.12 if z > 4 else .24, 1.3, .11), B, .02, ton=nu(I, 'brun'))
        for y in (1.04, 2.16): I.bloc((-X+.05, y, z0+.88), (.1, .12, 1.78), B, .02, ton=nu(I, 'brun'))
        I.bloc((-X+.05, 1.6, z0+1.83), (.12, 1.3, .14), B, .02, ton=nu(I, 'brun'))
    plinthe_bureau(I, X, YP, z0)
    # le sol : la rose des vents, et une frise d'étoiles le long des murs
    sol = D.Pinceau(I, ('#plancher du bureau',)); sol(T((.25, .15, z0+.02)) @ R(-math.pi/2, 4, 'X'), rose_des_vents(.98), .1, .12, fond='chene')
    # ---- LE BUREAU devant la fenêtre
    xb, yb = -2.3, -1.3; S.sol(grand_bureau, xb, yb, 90, 1.95, .9, .82, 1.9, .86, .8, nom='grand bureau'); hb = .802
    for f, x, y, a, *k in ((O.livre_ouvert, -.12, .08, 96, .6, .42, 'marine', O.ciel), (O.carte, .22, -.12, 84, .74, .46), (O.compas, .2, -.05, 60), (O.sphere, -.2, .7, 20, .17), (O.lampe, -.22, -.62, 0), (O.lunes, -.24, -.3+.68-.72, 60), (O.encrier, .1, .42, 0), (O.plume, .22, .44, 30), (O.lunettes, .3, .22, 80), (O.chope, .28, -.6, 40, 'gres', 'embleu'), (O.bougie, .05, -.74, 0, .1, .02), (O.livre_ouvert, .12, .72, 100, .36, .26, 'papier', O.montagnes)):
        if f is O.lunes: continue
        S(f, xb+x, yb+y, hb+(.012 if f is O.compas else .004), a, *k)
    hc = S.sol(O.chaise_u, -1.38, -1.25, -90, .48, .48, 1.0, nom='chaise du Sage')
    with I.dans(T((-1.16, -1.25, z0+.95)) @ R(-math.pi/2, 4, 'Z')), I.obj('cape'): O.manteau(I, .44, .84, 'marine', 'laiton')
    S(O.bouquet, -X+.2, -2.25+.3, hb, 0, 'camo', .3, 16, .12) if False else None
    S.lum += [((xb-.2, yb-.6, 1.3), 13, (1, .68, .34)), ((-X+.5, -1.3, 1.7), 9, (.55, .6, 1))]
    # ---- LES LIVRES : partout sous la pente, et de chaque côté du conduit
    etageres(S, .95, -YP+.12, 180, 2.9, .8, .34, (['livres'], ['livres', 'livres', 'boites']), [.06, .42], 'rouge', 'sombre', montants=3)
    with I.dans(T((.95, -YP+.16, z0)) @ R(math.pi, 4, 'Z')), I.obj('livres du dessus'): [pose(I, O.rang_livres, x, -.17, .81, l_, .21, .18) for x, l_ in ((-1.05, .62), (.2, .36), (.78, .66))]; pose(I, O.pile_livres, -.55, -.17, .81, 4); pose(I, O.pot, 1.25, -.17, .81, .07, .16, 'terre', None, False)
    lierre_sur(S, -.42, -YP+.3, .81, 180, .5, 2)
    for y, l_, h_ in ((1.28, 1.4, 1.75), (-1.1, 1.4, 1.75)): etageres(S, X-.03, y, -90, l_, h_, .32, (['livres'], ['livres'], ['rouleaux', 'livres'], ['livres', 'boites']), None, ('sombre', 'brun')[y > 0], 'marine', montants=1)
    S.sol(O.escabeau, 2.45, -1.75, 30, .44, .6, .76, 'miel', nom='escabeau'); S(O.pile_livres, 2.42, -1.62, .765, 40, 3); S.sol(rouleaux_debout, -1.5, -2.35, 0, .5, .5, .75, .2, .36, 14, nom='rouleaux'); S.sol(globe, -.95+.0, -2.38, 0, .42, .42, .6, .2, nom='globe') if False else None
    # ---- LE LIT sous la pente du fond, la malle, les sabots, la lunette de cuivre
    S.sol(lit_du_sage, .45, 2.18, 90, 1.05, 2.0, 1.05, nom='lit'); S.sol(O.coffre, 1.95, 2.0, -90 if False else 200, .9, .5, .85, .85, .46, .42, True, 'rouge', nom='malle'); S(O.sabots, 1.3, 1.32, .003, 30); S(D.tapis_tisse, .35, 1.32, .004, 90, .55, 1.7, 'etoiles', ('marine', OR, 'creme', OR))
    hn = S.sol(O.tabouret_u, -.95, 2.3, 0, .36, .36, .46, .18, .46, nom='chevet'); S(O.bougie, -.95, 2.3, .475, 0, .1, .02); S.lum.append(((-.95, 2.15, .8), 5, (1, .7, .4)))
    S.sol(telescope, -2.35, .28, 60, .75, .75, 1.6, 1.2, nom='telescope')
    # ---- encore : le globe, les cartes pendues, les coussins de lecture et leurs piles de livres près du conduit tiède
    S.sol(globe, -1.62, 2.35, 0, .44, .44, .6, .2, nom='globe'); S.sol(O.tabouret_u, 2.35, .1, 0, .4, .4, .5, .2, .46, nom='tabouret'); S(O.livre_ouvert, 2.35, .1, .475, 100, .3, .22, 'papier', O.lignes); S(O.pile_livres, -.75, -2.5, .003, 15, 7); S(O.coussin, 1.75, .95, .02, 40, .56, .52, .22, mel('souci', 'creme', .1)); S(O.coussin, 1.75, -.75, .02, -20, .5, .48, .2, mel('rouge_', 'creme', .1))
    S(carte_pendue, -X+.03, .42, 1.02, 90, .5, .62)
    # ---- les pignons : la lanterne, le tableau des lunes, la lavande ; et le ciel qui tourne au faîte
    for y, z, f, *k in ((.42, 1.62, O.cadre, .3, .22), (-2.12, 1.05, O.assiette_murale, .13, 'fleur')): S(f, -X+.03, y, z, 90, *k)
    S(O.potence, -X+.03, .8, 1.62, 90); S.lum.append(((-X+.4, .8, 1.7), 9, (1, .7, .38))); S(D.mobile, .3, 0, 2.95, 25, .62, 'astres'); S(D.mobile, -1.6, -.1, 2.95, 70, .45, 'astres'); S(O.bouquet_pendu, -2.6, -.55, 2.35, 0, 'lavande', .4)
    with I.obj('fil des etoiles'): D.fanions(I, (-X+.15, -.55, z0+2.62), (X-.9, -.55, z0+2.62), 13, .22, ('marine', '#d9b56a', '#46587c', 'creme'), .13, .15)
    S(O.lanterne, 1.2, .05, 2.6, 0, .32, .1, .35); S.lum += [((1.2, .05, 1.55), 26, (1, .74, .44)), ((-.6, .1, 2.0), 12, (1, .76, .48))]
    S.fini(); return [((x, y, z+z0), e, c) for (x, y, z), e, c in S.lum], U
def dans_bloc(I, M, t, k):
    with I.dans(M): I.bloc((0, 0, 0), t, B, .005, ton=k, main=.3)
def plinthe_bureau(I, X, YP, z0):
    with I.obj('#plinthe'):
        for s in (-1, 1): I.bloc((0, s*(YP+.03), z0+.42), (2*X-.05, .03, .84), B, .006, ton=nu(I, '#46587c', .9, 1.05)); I.bloc((0, s*(YP+.0), z0+.07), (2*X-.05, .035, .15), B, .01, ton=nu(I, 'sombre')); I.bloc((0, s*(YP+.0), z0+.85), (2*X-.05, .06, .04), B, .012, ton=nu(I, 'sombre'))
        for y0, y1 in ((-YP, 1.0), (2.2, YP)): I.bloc((-X+.045, (y0+y1)/2, z0+.07), (.035, y1-y0, .15), B, .01, ton=nu(I, 'sombre'))
        I.bloc((X-.045, 0, z0+.07), (.035, 2*YP, .15), B, .01, ton=nu(I, 'sombre'))
