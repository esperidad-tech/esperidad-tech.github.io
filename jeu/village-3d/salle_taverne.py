"""La taverne du Chaudron fêlé, chez Margot, d'après l'image de Romain du 23 décembre (15 h 36)."""
from salles import *
import objets as O, objets2 as M2, deco as D
def pommes(I, r=.1, h=.07): O.bol(I, r, h, 'embleu', 'creme'); [I.boule((math.cos(i*2.4)*r*.6*math.sqrt(i/7), math.sin(i*2.4)*r*.6*math.sqrt(i/7), h*.75+.035*(1-i/9)), .034, EM, 2, ton=nu(I, ('rouge_', 'jaune', 'baie')[i % 3])) for i in range(8)]
def soupe(S, x, y, h, a=0):
    """la soupe au milieu : le chaudron, quatre bols, les pommes"""
    S(O.marmite, x, y, h, a, .17, False, 'souci', True)
    for dx, dy in ((-.48, .2), (-.42, -.2), (.42, .22), (.35, -.24)): S(O.bol, x+dx, y+dy, h, 0, .08, .06, 'creme', ('embleu', 'emvert')[dx > 0], 'souci'); S(O.cuillere, x+dx+.02, y+dy, h+.045, 60*dx, .17)
    S(pommes, x+.75, y-.05, h); S(O.bougie, x-.82, y, h, 0, .13, .02)
def linge(I, l=.42, n=5): [I.nappe(lambda a, b, i=i: ((a-.5)*l, -.12+.24*b if i % 1 == 0 else 0, .028*i+.026*math.sin(min(1, max(0, b))*math.pi)**.3+.001), 6, 8, TI, nu(I, ('creme', 'rouge_', 'lin_', 'bleu', 'creme')[i % 5])) or I.bloc((0, 0, .013+.028*i), (l-.01, .23, .024), TI, .01, ton=nu(I, ('creme', 'rouge_', 'lin_', 'bleu', 'creme')[i % 5])) for i in range(n)]
def fruits_au_sirop(I, r=.075, h=.2, c='souci'):
    I.tour([(r*.9, .001), (r, .012), (r, h*.8), (r*.8, h*.9), (r*.8, h*.95)], 18, VE, ton=C['verre']); I.tour([(r*.84, .01), (r*.9, .02), (r*.9, h*.76), (.003, h*.77)], 16, LI, ton=C[c]); [I.boule((math.cos(i*2.4)*r*.62, math.sin(i*2.4)*r*.62, .04+(i % 4)*h*.19), r*.33, EM, 1, ton=nu(I, c, .9, 1.3)) for i in range(14)]; I.tour([(r*.9, 0), (r*.92, .03), (r*.2, .04), (.002, .042)], 16, TI, (0, 0, h*.92), ton=nu(I, I.r.choice(('rouge_', 'creme', 'embleu'))), irr=.08)
def sous_escalier(S, y0, y1):
    """le rangement taillé dans le triangle de l'escalier : chaque case à sa mesure"""
    I, b = S.I, S.b; H = b['H']; xs = b['wi']/2-b['el']; L = b['el']-b['pal']; zz = lambda x: H*(x-xs)/L-.2; X = [2.42, 2.98, 3.62, 4.36, 5.2, 6.13]; p = y1-y0; c = 'brun'
    with I.obj('sous l escalier'):
        I.bloc(((X[0]+X[-1])/2, y0+.02, .035), (X[-1]-X[0], .045, .07), B, .012, ton=nu(I, c)); hs = [min(2.6, zz(x)) for x in X[:-1]]
        for i, x in enumerate(X): h = hs[max(0, min(i, len(hs)-1))] if i < len(hs) else hs[-1]; I.bloc((x, (y0+y1)/2, h/2), (.045, p, h), B, .01, ton=nu(I, c))
        for i in range(5): I.bloc(((X[i]+X[i+1])/2, (y0+y1)/2, hs[i]), (X[i+1]-X[i]+.03, p, .04), B, .01, ton=nu(I, c)); I.bloc(((X[i]+X[i+1])/2, y1-.01, hs[i]/2), (X[i+1]-X[i], .016, hs[i]), B, .002, ton=nu(I, c, .5, .65)); I.bloc(((X[i]+X[i+1])/2, (y0+y1)/2, .06), (X[i+1]-X[i], p-.02, .03), B, .006, ton=nu(I, c, .8, .95))
        def tab(i, z): I.bloc(((X[i]+X[i+1])/2, (y0+y1)/2, z), (X[i+1]-X[i]-.03, p-.02, .032), B, .008, ton=nu(I, c, .9, 1.1))
        [tab(i, z) for i, zs in ((1, (.46,)), (2, (.56, .8, 1.04, 1.26)), (3, (.5, 1.04, 1.42, 1.76)), (4, (.56, 1.12, 1.5, 1.88, 2.22))) for z in zs]
    q = lambda i, k=.5: X[i]+(X[i+1]-X[i])*k; yf = y0+.17
    def pt(f, x, z, *a, y=yf, rz=0, **k): S(f, x, y, z, rz, *a, **k)
    for i, z0, z1, n in ((0, .08, hs[0]-.03, 2), (1, .08, .44, 2)):
        for k in range(n): zc = z0+(k+.5)*(z1-z0)/n; w_ = X[i+1]-X[i]-.07; I.bloc((q(i), y0+.015, zc), (w_, .03, (z1-z0)/n-.02), B, .009, ton=nu(I, c, 1, 1.3)); I.boule((q(i), y0-.012, zc), .017, ME, 2, ton=C['laiton'])
    pt(linge, q(1), .48, .46, 5, y=y0+.2); pt(sac, q(2, .5), .08, .2, .44, 'racine', False)
    for z in (.578, .818, 1.058):
        n = 6; [pt(O.bouteille_couchee, X[2]+.075+k*(X[3]-X[2]-.15)/(n-1), z, .3, ('bouteille', 'embrun', 'bouteille', 'emvert')[(k+int(z*9)) % 4], y=y0+.2) for k in range(n)]
    pt(O.rang_livres, q(3), 1.776, .74, min(.26, hs[3]-1.8), .2, y=y0+.18) if hs[3] > 2.0 else None
    pt(caissette, q(3, .3), .08, .36, .3, .22, False); [pt(O.boule_ if False else pommes, q(3, .3), .2, .11, .06)]; pt(O.pot, q(3, .78), .08, .13, .3, 'gres', 'embleu')
    for k in (.27, .74): S(O.tonneau, q(3, k), y0+.42, .52, 0, .195, .42, ('chene', 'rouge')[k > .5], True, True); S(O.tonneau, q(4, k), y0+.42, .58, 0, .21, .42, ('miel', 'chene')[k > .5], True, True)
    [pt(fruits_au_sirop, q(3, (i+.5)/4), 1.06, .082, .27, cc) for i, cc in enumerate(('souci', 'baie', 'jaune', 'rouge_'))]; [pt(fruits_au_sirop, q(3, (i+.5)/4), 1.44, .08, .24, cc) for i, cc in enumerate(('emvert', 'souci', 'baie', 'racine'))]
    pt(M2.dame_jeanne, q(4, .27), .08, .18, .42, 'bouteille', y=y0+.23); pt(O.panier, q(4, .74), .08, .19, .26, False, 'racine', y=y0+.22)
    with I.dans(T((q(4, .74), y0+.22, .3))), I.obj('oignons'): [I.boule((math.cos(i*2.4)*.13*math.sqrt(i/14), math.sin(i*2.4)*.13*math.sqrt(i/14), .05*(1-i/14)), (.042, .042, .038), EM, 2, ton=nu(I, ('miel', 'embrun')[i % 2])) for i in range(14)]
    [pt(O.pot, q(4, (i+.5)/4), 1.14, .09, .24, cc, bb) for i, (cc, bb) in enumerate((('gres', 'embleu'), ('embrun', None), ('creme', 'emvert'), ('emvert', None)))]; pt(O.rang_livres, q(4), 1.518, .86, .32, .2, y=y0+.18); [pt(O.cruche, q(4, (i+.5)/3), 1.9, .08, .22, cc) for i, cc in enumerate(('emvert', 'gres', 'embrun'))]; [pt(O.panier, q(4, k), 2.24, .15, .14, False, cc) for k, cc in ((.28, 'miel'), (.74, 'racine'))]
    S.P.bloque(rect(X[0], X[-1], y0, y1), 0, 2.6, 'sous l escalier')
def salle(b, I):
    A, U = pieces_de(b, I, 'taverne'); S = Salle(I, b, A); r = I.r; w, d, H = S.w, S.d, S.H; X, Y = w/2, d/2
    A.b = [q for q in A.b if q[3] not in ('atre', 'escalier')]; A.bloque(rect(1.5, X, Y-1.02, Y), 1.0, H, 'escalier'); A.zones = [rect(.05, 1.25, -Y, -Y+1.5), rect(.25, 1.4, 3.6, Y)]; A.cibles = [(.6, -Y+.9), (.95, 4.05), (-X+1.75, .1), (-1.0, 3.72), (3.6, 3.1), (4.9, -1.9)]
    with I.obj('#sol'): plancher(I, w, d, '#7a4527')
    murs(S, '#e4bd80', 1, True, (), {'v':'#d9a566'}, '#8c4632', .9); poteaux(S, [('a', 6.05), ('a', -.12), ('a', -6.05), ('g', -4.5), ('d', -4.5), ('d', 1.75), ('v', .32)]); plafond(S, [(-1.75, -X, X), (1.95, -X, X)], 1.05); plinthes(S, 'brun', .2)
    # ---- LA DÉCO de Margot : le houblon peint qui court, les chopes, le Chaudron fêlé en grand, les guirlandes
    pin = D.Pinceau(I); ps = D.Pinceau(I, ('#solives',)); chopes = lambda I, L: sum((D.tr(D.chope(.17, ('miel', 'souci')[k % 2]), (k+.5)*.42, 0, 0, 1, 1 if k % 2 else -1) if k % 3 < 2 else D.tr(D.epi(.24, 'creme'), (k+.5)*.42, -.02) for k in range(int(L/.42))), [])
    for nom in 'avgd': D.frise(S, pin, nom, H-.42, D.rinceau, .2, ('#8d9c6b', 'souci', '#8d9c6b'), 'feuillef', partout=True, bout=lambda r_, *a: D.houblon(r_*1.25)); D.frise(S, pin, nom, .9, D.filet, 0, .035, 'creme', partout=True); D.frise(S, pin, nom, .85, D.filet, 0, .013, 'souci', partout=True); D.frise(S, pin, nom, .38, chopes, partout=True)
    D.peint(S, pin, 'd', .85, 1.3, D.chaudron(.72)); D.peint(S, pin, 'd', .85, 1.12, D.trait([(-.62, .14), (-.3, 0), (0, -.05), (.3, 0), (.62, .14)], .02, 'feuillef', 6)+sum((D.tr(D.houblon(.075), x, z) for x, z in ((-.58, .1), (-.3, -.04), (.3, -.04), (.58, .1))), [])); D.peint(S, pin, 'd', -.75, 1.62, D.soleil(.26)); D.peint(S, pin, 'g', -4.05, 1.25, D.grand_bouquet(1.0, .62, ('rouge_', 'creme'), ('souci', 'jaune', 'rouge_', 'camo', 'souci')))
    for y in (-1.75, 1.95): D.poutre_peinte(S, ps, y, -X+.1, X-.1, H-.41, D.rinceau, .2, ('#a9b57e', 'souci', 'rouge_'), 'sauge', pas=.5, bout=lambda r_, *a: D.houblon(r_*1.3, '#a9b57e'))
    x, y = 2.35, -1.75
    with I.obj('#poteau du milieu'): O.poutre_tordue(I, (x, y, 0), (x+.03, y, H-.5), .25, .25, 'brun', .9); [I.poutre((x+q*.02, y, H-1.05), (x+q*.55, y, H-.56), .12, .12, B, .02, ton=nu(I, 'brun')) for q in (-1, 1)]; I.bloc((x, y, .05), (.38, .38, .1), P, .03, ton=nu(I, 'pierre'))
    A.bloque(rect(x-.14, x+.14, y-.14, y+.14), 0, H, 'poteau')
    # ---- la cheminée et son coin
    S.sol(O.cheminee, -X+.03, .1, 90, 2.2, .8, H, 2.2, H-.03, .8, (1.3, 1.0), 'pierre', H-.03, dy=-.4, nom='#cheminee'); A.bloque(rect(-X, -X+1.1, -1.15, 1.35), 0, .3, 'marche'); S.lum += [((-X+1.2, .1, 1.0), 40, (1, .56, .24))]
    for y_, f, *k in ((-.72, O.cruche, .08, .22, 'gres'), (-.5, O.bougie, .14, .02), (.55, O.cruche, .075, .2, 'embrun'), (.85, O.pot, .08, .2, 'gres', 'embleu')): S(f, -X+.98, y_+.1, .3+1.0+.42+.065, 200, *k)
    S(O.serviteur, -X+.03, -1.36, 1.35, 90); S.sol(O.panier, -X+.95, -1.38, 0, .36, .36, .3, .17, .2, False, 'racine', nom='petit bois') if False else None
    # les bûches, les crochets et la tablette, entre la fenêtre et la cheminée
    with I.dans(T((-X+.03, -2.08, 0)) @ R(math.pi/2, 4, 'Z')), I.obj('niche a bois'): O.rayonnage(I, 1.0, .86, .42, (.05,), 'brun', 'noir', 1, True); pose(I, O.tas_buches, 0, -.02, .055, .9, .78, .38)
    A.bloque(rect(-X, -X+.46, -2.6, -1.56), 0, .9, 'niche a bois'); patere(S, 'g', -1.95, 1.8, 3); console(S, 'g', -2.36, -1.5, 2.16, .26, 'brun'); etal(S, 'g', -2.34, -1.52, 2.16, [(O.pot, .09, .22, 'gres', 'embleu'), (boite, .24, .18, .18, 'rouge'), (O.pot, .075, .2, 'embrun', None), (O.cruche, .065, .19, 'emvert')]); S(O.theiere, -X+.26, -2.3, .9, 30, 'cuivre', .1)
    # le mur aux casseroles, entre la cheminée et le comptoir
    with I.obj('#panneau'): [I.bloc((-X+.036, 1.42+.29*(i+.5), 1.45), (.022, .282, 2.0), B, .006, ton=nu(I, 'brun', .8, 1.05)) for i in range(8)]
    for i, (y_, q, c) in enumerate(((1.6, .15, 'cuivre'), (1.95, .13, 'cuivre'), (2.28, .115, 'laiton'), (2.6, .14, 'cuivre'), (2.92, .1, 'cuivre'), (3.2, .12, 'laiton'), (3.48, .09, 'cuivre'))): S(O.casserole, -X+.05, y_, 1.98, 90, q, c)
    with I.obj('tringle'): I.tube([(-X+.09, 1.5, 1.98), (-X+.09, 3.62, 1.98)], .01, ME, C['laiton'], 8)
    console(S, 'g', 1.42, 3.72, 2.22, .28, 'brun'); etal(S, 'g', 1.45, 3.7, 2.22, [(boite, .2, .17, .15, 'chene'), (boite, .17, .17, .12, 'rouge'), (O.pot, .085, .2, 'embrun', None), (O.pot, .085, .22, 'gres', 'emvert'), (boite, .22, .17, .16, 'miel'), (O.cruche, .08, .22, 'emvert'), (O.pot, .08, .2, 'creme', 'embleu'), (O.panier, .11, .12, False)])
    hd = S.sol(O.table_u, -X+.36, 2.1, 90, 1.35, .6, .84, 1.3, .56, .84, nom='desserte'); S(O.theiere, -X+.36, 1.75, hd+.004, -60, 'cuivre', .11); S(O.marmite, -X+.36, 2.2, hd+.004, 0, .12, False, 'souci', True); S(O.panier, -X+.38, 2.12, .003, 0, .19, .2, False, 'miel'); S(O.planche_a_pain, -X+.36, 2.52, hd+.004, 90)
    # ---- le comptoir et le mur de vaisselle
    L1 = ['futs', 'futs', 'gres'], ['futs', 'gres', 'assiettes'], ['assiettes', 'bols', 'chopes', 'futs'], ['verres', 'bols', 'couverts', 'assiettes'], ['assiettes', 'verres', 'bouteilles', 'cruches'], ['gres', 'cruches', 'bouteilles', 'paniers']
    etageres(S, -4.47, Y-.03, 0, 2.9, 2.62, .42, L1, [.08, .56, 1.0, 1.36, 1.72, 2.12], 'brun', 'sombre', montants=3); etageres(S, -1.56, Y-.03, 0, 2.85, 2.62, .42, L1, [.08, .52, .98, 1.38, 1.76, 2.16], 'brun', 'rouge', montants=2)
    S(O.louches, .06, Y-.03, 2.2, 0, 5, .6) if False else None
    h = .99; cx, cy, cl = -2.45, 3.02, 5.0; S.sol(O.comptoir, cx, cy, 0, cl+.1, .74, 1, cl, .64, h, 'brun', 'chene', nom='comptoir')
    for f, x, y_, a, *k in ((O.cruche, -4.6, .12, 200, .12, .32, 'emvert'), (O.cruche, -4.25, .02, 160, .09, .24, 'emvert'), (O.panier, -3.65, .1, 20, .2, .11, True, 'racine'), (O.pile, -3.2, .1, 0, 9, .12), (O.chope, -2.85, -.08, 40), (O.chope, -2.68, .03, 100, 'embrun', 'creme'), (O.planche_a_pain, -2.25, .02, 20), (O.couteau, -1.95, -.12, 60), (O.fromage, -1.72, .1, 0), (O.bougie, -1.42, .08, 0, .13, .02), (O.flacon, -1.12, .1, 0, .045, .27, 'bouteille'), (O.verre, -.9, .0, 0, .036, .1, 'ambre'), (O.verre, -.78, .12, 0), (O.couverts, -.45, .1, 0), (O.bol, -.2, -.05, 0, .1, .08, 'gres', 'embleu', 'souci')): S(f, x, cy+y_, h+.004, a, *k)
    for i in range(4):
        with I.dans(T((-3.76+i*.05, cy+.1, h+.135)) @ R(math.radians(74), 4, 'Y')), I.obj('assiettes'): O.assiette(I, .11, 'creme', 'emvert')
    with I.dans(T((-1.2, cy-.39, h+.001))), I.obj('torchon'): O.torchon(I, .34, .46, .24)
    for x in (-4.3, -3.1, -1.95): S.sol(O.tabouret_u, x, cy-.64, r.uniform(0, 90), .34, .34, .6, .17, .64, nom='tabouret')
    S(O.louches, .69, Y-.03, 1.5, 0, 4, .42)
    # ---- le mur de l'escalier : la fenêtre aux rideaux à carreaux, les tableaux et les assiettes peintes qui montent avec les marches
    mural(S, 'v', 1.625, 2.18, O.rideau, .95, 1.13, y=-.08)
    for x, z, f, *k in ((.69, 2.42, O.cadre, .3, .22), (.62, 2.0, O.cadre, .3, .3, 'portrait'), (2.5, 1.95, O.assiette_murale, .2, 'coq'), (2.42, 2.5, O.cadre, .3, .24), (2.92, 2.42, O.assiette_murale, .19, 'lapin'), (3.35, 2.6, O.cadre, .28, .36, 'portrait'), (3.75, 2.75, O.assiette_murale, .15, 'fleur'), (1.02, 2.48, O.assiette_murale, .13, 'poisson')): mural(S, 'v', x, z, f, *k, rz=u(I, .03))
    sous_escalier(S, Y-1.0, Y-.45)
    # ---- le mur de la porte : le portemanteau, la tablette aux boîtes, la lanterne
    with I.obj('#panneau'): [I.bloc((-1.62+.29*(i+.5)-.05, -Y+.036, 1.33), (.282, .022, 1.66), B, .006, ton=nu(I, 'brun', .8, 1.05)) for i in range(5)]
    patere(S, 'a', -.9, 1.9, 6); console(S, 'a', -1.64, -.14, 2.2, .28, 'brun'); etal(S, 'a', -1.62, -.16, 2.2, [(O.pot, .1, .25, 'gres', 'embleu'), (O.pot, .08, .2, 'embrun', None), (boite, .3, .2, .2, 'chene'), (O.pot, .085, .22, 'creme', 'emvert'), (O.cruche, .075, .2, 'gres'), (boite, .2, .18, .14, 'rouge')]); S.sol(O.banc_u, -1.3, -Y+.24, 0, 1.1, .32, .46, 1.05, .44, nom='banc'); S(O.sabots, -1.05, -Y+.3, .003, 170)
    for x in (-4.8, -2.4, 3.2, 5.2): mural(S, 'a', x, 2.18, O.rideau, .95, 1.13, y=-.08)
    mural(S, 'g', -3.1, 2.12, O.rideau, .86, 1.07, y=-.08); mural(S, 'd', -2.6, 2.12, O.rideau, .86, 1.07, y=-.08)
    for x, z, f, *k in ((-3.6, 1.95, O.assiette_murale, .19, 'lapin'), (-3.6, 1.45, O.cadre, .4, .28), (-3.6, 2.3, O.cadre, .3, .2), (4.2, 1.9, O.cadre, .42, .3), (4.2, 1.45, O.assiette_murale, .16, 'fleur'), (4.2, 2.3, O.assiette_murale, .14, 'coq'), (2.16, 1.75, O.cadre, .3, .38, 'portrait')): mural(S, 'a', x, z, f, *k, rz=u(I, .03))
    console(S, 'a', 1.5, 2.3, 2.3, .24, 'brun', 2) if False else None; S(O.potence, 1.55, -Y+.12, 1.75, 180); S.lum.append(((1.55, -Y+.45, 1.85), 9, (1, .7, .38)))
    # ---- les tables, toutes différentes
    tablee(S, 3.4, -3.05, 6, 1.9, .95, 'B cc'); T2 = (-.95, -.5, 2); h2 = S.sol(O.table_u, *T2, 2.35, .92, .78, 2.3, .9, .78, nom='table'); soupe(S, T2[0], T2[1], h2+.004); [S.sol(O.banc_u, T2[0], T2[1]+q*.78, 2, 2.1, .34, .46, 2.05, nom='banc') for q in (-1, 1)]
    tablee(S, -3.75, -3.2, -3, 1.75, .88, 'cc c'); tablee(S, 1.55, 1.75, 0, 1.25, .92, 'c c'); tablee(S, -3.45, .95, 0, 1.0, 1.0, 'c t', rond=True) if False else None; tablee(S, 3.75, .45, 90, 1.7, .88, 'c B')
    # les traces de vie de la table de devant : le pain entamé, les dés, un torchon
    M = T((3.4, -3.05, 0)) @ R(math.radians(6), 4, 'Z'); z = .8
    S(O.tonneau, 5.55, -4.1, .003, 0, .3, .82, 'chene'); S(O.des, 5.5, -4.15, .84, 20); S(O.cartes, 5.52, -3.98, .84, 40); S(O.chope, 5.7, -4.08, .84, 0); A.bloque(rect(5.25, 5.85, -4.4, -3.8), 0, .85, 'tonneau'); S.sol(O.tabouret_u, 5.55, -3.5, 0, .36, .36, .46, nom='tabouret')
    # ---- le coin du brasseur, contre le mur de droite
    S.sol(chaudiere, 5.32, 2.32, -90, 1.2, 1.2, 1.7, .5, nom='chaudiere'); S.sol(cuve, 5.45, 1.05, 0, .98, .98, .9, .45, .85, nom='cuve de brassage'); S.lum += [((4.55, 2.32, .35), 7, (1, .5, .16))]
    for y_, z, q in ((.0, .3, 'chene'), (-.64, .3, 'rouge'), (-1.28, .3, 'miel'), (-.32, .84, 'brun'), (-.96, .84, 'chene')):
        with I.dans(T((X-.06, y_, z)) @ R(math.radians(-90), 4, 'Z')), I.obj('fut couche'): O.tonneau(I, .29, .85, q, True, True)
    with I.obj('chantier a futs'): [I.poutre((x_, -1.6, .19), (x_, .3, .19), .11, .2, B, .02, ton=nu(I, 'brun')) for x_ in (X-.2, X-.75)]; [I.bloc((X-.48, y_, .06), (.78, .14, .11), B, .02, ton=nu(I, 'brun')) for y_ in (-1.45, .15)]
    A.bloque(rect(X-.95, X, -1.62, .32), 0, 1.45, 'futs'); console(S, 'd', -1.6, 1.5, 2.2, .26, 'brun'); etal(S, 'd', -1.55, 1.45, 2.2, [(O.cruche, .1, .26, 'emvert'), (O.pot, .1, .24, 'gres', 'embleu'), (O.cruche, .09, .24, 'gres'), (O.panier, .14, .13, False), (O.pot, .09, .22, 'embrun', None), (O.flacon, .05, .28, 'bouteille'), (O.flacon, .05, .27, 'ambre'), (O.cruche, .085, .22, 'embrun')])
    # ---- les tapis, le houblon autour du poteau, les fanions, le coin du ménage, la réserve de bocaux vides
    S(D.peau, -X+1.85, .15, .004, 92, 1.7, 1.2, '#6a4632'); S(D.tapis_tisse, .6, -Y+1.35, .004, 0, 1.0, 1.7, 'rayures', ('rouge_', 'creme', 'vertfonce', 'souci')); S(D.tapis_tisse, .95, 3.0, .004, 90, .8, 1.3, 'losanges', ('vertfonce', 'creme', 'rouge_', 'souci')); S(D.peau, 4.75, -.75, .004, 200, 1.25, .8, '#e8dcc2', '#b58a5a')
    with I.obj('houblon du poteau'): D.grimpante(I, [(2.35+.185*math.cos(k*1.15), -1.75+.185*math.sin(k*1.15), .25+.105*k) for k in range(19)], ('#a9b57e', '#c3cc97'), .8, (0, -1, 0), gf=.03)
    S.sol(D.balais, -X+.46, -Y+.46, 0, .42, .42, 1.5, .185, .36, 6, nom='seau a balais'); S.sol(D.lessive, -X+.45, -Y+1.05, 0, .5, .5, .24, .22, .19, nom='baquet'); mural(S, 'a', -5.62+.0, 1.5, D.mur_menage, .5) if False else None
    S.sol(D.caisse_bocaux, X-.24, 3.22, 90, .6, .3, .2, 4, 2, .058, .2, nom='bocaux vides')
    for (xa, ya), (xb, yb), n in (((-X+.3, -1.95), (-1.6, -1.95), 13), ((-1.6, -1.95), (2.1, -1.95), 11), ((2.6, -1.95), (X-.3, -1.95), 10)):
        with I.obj('fanions'): D.fanions(I, (xa, ya, H-.52), (xb, yb, H-.52), n, .13, ('rouge_', 'creme', 'souci', 'vertfonce'), .17, .2)
    for (xa, ya), (xb, yb) in (((-4.4, 2.32), (-2.4, 2.32)), ((-2.4, 2.32), (-.3, 2.32))):
        with I.obj('guirlande'): D.guirlande(I, (xa, ya, H-.45), (xb, yb, H-.45), .12, ('souci', 'rouge_', 'camo'), 'sauge')
    # ---- ce qui pend
    for x, y_ in ((-3.6, -1.75), (.1, -1.75), (4.2, -1.75), (-1.2, 1.95), (3.4, 1.95)): S(O.lustre, x, y_, H-.56, r.uniform(0, 60), .4, 6, .3); S.lum += [((x, y_, H-1.12), 17, (1, .66, .33))]
    for x, f in zip((-4.6, -4.35, -4.1, -3.8, -3.5, -3.25, -2.95, -2.6, -2.3, -2.0, -.5, -.2), (jambon, jambon, ail, saucisses, saucisses, jambon, ail, jambon, saucisses, ail, jambon, ail)): S(f, x, 2.66+u(I, .02), H-.27, r.uniform(0, 360))
    for nom, y_ in (('g', -1.38),): S(O.potence, -X+.12, -3.72, 1.8, 90); S.lum.append(((-X+.45, -3.72, 1.9), 9, (1, .7, .38)))
    S.lum.append(((-2.5, 3.8, 2.3), 16, (1, .74, .45))); S.lum.append(((4.4, 3.0, 2.3), 18, (1, .74, .45))); S.fini(); etage(U, b, I, 'taverne'); return S.lum, [A, U]
