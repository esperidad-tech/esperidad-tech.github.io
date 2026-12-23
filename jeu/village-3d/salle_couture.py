"""L'atelier de Mélusine, d'après l'image de Romain (references/couture.jpg). Un désordre de tissus où elle retrouve tout ; elle peint ses murs comme elle brode, au point de croix.
Ce qu'on sait d'elle dans le jeu : elle coud toutes les banderoles de la fête et tricote des écharpes pour tout le village ; elle jure qu'elle tisse tout elle-même, mais elle achète des étoffes bon marché à Fortuné, et elles déteignent."""
from salles import *
import objets as O, objets2 as M2, deco as D, mobilier_couture as K
from mobilier_couture import GARANCE, GUEDE, ORTIE, IVOIRE, PRUNE, MIEL_, ROSE, NUIT, ETOFFES
def rideau_brode(I, l=.92, h=1.12, c='#e7d6c0', c2=GARANCE):
    """des rideaux de drap, un large ourlet et des cœurs au point de croix, retenus par un ruban"""
    I.tube([(-l/2-.1, -.075, 0), (l/2+.1, -.075, 0)], .012, B, nu(I, 'rouge'), 8); [I.boule((s*(l/2+.12), -.075, 0), .024, B, 1, ton=nu(I, 'miel')) for s in (-1, 1)]
    for s in (-1, 1): ph = u(I, 5); W = lambda b: .29-.15*math.sin(min(1, b/.66)*math.pi/2)**2 if b < .66 else .14+.3*(b-.66); I.nappe(lambda a, b: (s*(l/2+.04-a*W(b)), -.078-.02*math.sin(a*tau*2.6+ph)*(.6+.4*b), -.01-b*h), 26, 28, TI, lambda a, b: C[c2] if b > .93 or a > .95 or (int(b*28) in (22, 23) and int(a*26) % 4 < 2) else C[c], tu=.3, tv=h); I.tube([(s*(l/2+.06), -.055, -h*.66), (s*(l/2-.04), -.12, -h*.66), (s*(l/2-.13), -.07, -h*.65)], .012, TI, C[c2], 7, 2)
def salle(b, I):
    A, U = pieces_de(b, I, 'couture'); S = Salle(I, b, A); r = I.r; w, d, H = S.w, S.d, S.H; X, Y = w/2, d/2; ex = b['ex']; pr = (b['el']-b['pal'])/16; xs = X-b['el']; ze = lambda x: (x-xs)/pr*H/16      # la hauteur de l'escalier au-dessus de x
    A.b = [q for q in A.b if q[3] not in ('atre', 'escalier')]; A.bloque(rect(xs-.12, xs+1.3, Y-1.02, Y), .0, .9, 'escalier'); A.bloque(rect(xs+1.3, 2.49, Y-1.02, Y), 1.0, H, 'dessous')
    A.zones = [rect(.4, 2.2, -Y, -Y+1.2), rect(-2.05, -1.36, 2.35, Y)]; A.cibles = [(1.3, -Y+.8), (-1.75, 2.75), (-1.75, .1), (2.25, 1.35), (2.3, -1.2), (-1.55, -1.7), (1.0, 1.9)]
    with I.obj('#sol'): plancher(I, w, d, '#8d5c3a')
    bleu, rose = '#86a0a6', '#d7a78f'; murs(S, bleu, 1, True, (), {'g':rose, 'd':rose}, GARANCE, .93); plinthes(S, '#5c3226', .17); plafond(S, [(-1.25, -X, X), (1.12, -X, X)], .98, lambris='#a8774c')
    # ---- LA DÉCO : elle peint comme elle brode. Des points avant, des zigzags, des motifs au point de croix
    pin = D.Pinceau(I); ps = D.Pinceau(I, ('#solives',))
    for nom in 'avgd':
        D.frise(S, pin, nom, .93, lambda I, L: [([(0, -.03), (L, -.03), (L, .03), (0, .03)], '#7c1f30')] if False else D.filet(I, L, 0, .05, '#7c1f30'), partout=True); D.frise(S, pin, nom, .93, lambda I, L: K.pointille(I, L), partout=True)
        D.frise(S, pin, nom, .52, lambda I, L: sum((D.tr(K.croix(('sapin', 'coeur', 'oiseau', 'fleur')[k % 4], .032, IVOIRE, MIEL_), (k+.5)*.46, 0) for k in range(int(L/.46))), []), partout=True); D.frise(S, pin, nom, .27, lambda I, L: K.zigzag(I, L, 0, .05, .009, ROSE, .075), partout=True)
        D.frise(S, pin, nom, 2.33, lambda I, L: K.frise_croix(I, L, ('oiseau', 'fleur', 'sapin', 'coeur', 'etoile'), .024, (GARANCE, NUIT, ORTIE, GARANCE, IVOIRE), .3), partout=True); D.frise(S, pin, nom, 2.47, lambda I, L: K.pointille(I, L, 0, .012, GARANCE, .07), partout=True)
    for y in (-1.25, 1.12): D.poutre_peinte(S, ps, y, -X+.1, X-.1, H-.41, lambda I, L: K.zigzag(I, L, .03, .07, .013, IVOIRE, .11)+K.pointille(I, L, -.06, .013, MIEL_, .08))
    # ---- LA CHEMINÉE de plâtre, les fers qui chauffent
    S.sol(K.cheminee_platre, -X+.03, .1, 90, 1.95, .8, H, 1.75, H-.05, .72, dy=-.4, nom='#cheminee'); S.lum += [((-X+1.15, .1, .75), 34, (1, .55, .22)), ((-X+.45, .1, .5), 6, (1, .45, .16))]
    for y, k in ((-.45, 1.0), (-.18, .8), (.05, .66)): S(K.fer_plat, -X+.6, y, 1.232, 90+u(I, 20), k)
    S(O.bougie, -X+.55, .42, 1.232, 0, .13, .021); S(K.pelote_epingles, -X+.6, .66, 1.232, 0, .05, GUEDE); S(K.fer_plat, -X+.86, -.62, .118, 60, 1.15); S(K.fer_plat, -X+.88, .84, .118, 110, 1.05)
    ch = D.Pinceau(I, ('#cheminee',)); ch(T((-X+.62, .1, 1.95)) @ R(math.pi/2, 4, 'Z') @ T((0, -.25, 0)), K.croix('chat', .05, '#4a4a52', MIEL_)+D.tr(K.croix('coeur', .022, GARANCE), -.33, .04)+D.tr(K.croix('coeur', .022, GARANCE), .33, .04), .06, .6, .003, 'platre', .3)
    S(D.pelle if hasattr(D, 'pelle') else O.serviteur, -X+.04, 1.3, 1.3, 90); S.sol(O.panier, -X+.34, 1.36, 0, .46, .46, .3, .2, .26, False, 'racine', nom='panier a bois')
    with I.dans(T((-X+.34, 1.36, .08))), I.obj('petit bois'): [I.poutre((u(I, .1), u(I, .1), 0), (u(I, .17), u(I, .17), r.uniform(.32, .44)), .04, .032, B, .008, ton=nu(I, ('miel', 'chene', 'gris')[i % 3])) for i in range(12)]
    S(K.abecedaire, -X+.026, 2.02, 1.72, 90, .7, .96); S.sol(K.panier_chutes, -X+.3, 1.98, 0, .5, .5, .4, .2, .24, nom='panier aux chutes')
    # ---- le coin du repassage
    S.sol(K.planche_repasser, -X+.74, -1.56, 90, 1.3, .52, .9, 1.22, .82, nom='planche a repasser'); S(K.tablette_etoffes, -X+.026, -1.38, 1.42, 90, .7, .2, 'rien', 'rouge')
    for y, k in ((-1.62, .95), (-1.4, .78), (-1.2, .62)): S(K.fer_plat, -X+.13, y, 1.425, 90, k)
    S(O.potence, -X+.03, -1.1, 1.98, 90); S.lum.append(((-X+.38, -1.1, 1.95), 11, (1, .7, .38))); S.sol(O.panier, -X+.3, -1.62, 0, .42, .42, .3, .18, .22, False, 'miel', nom='panier de linge') if False else S(O.panier, -X+.3, -1.5, .003, 0, .19, .22, False, 'miel')
    with I.dans(T((-X+.3, -1.5, .2))), I.obj('linge a repasser'): K.tas_tissus(I, .3, .28, .16, (IVOIRE, '#d8c7a6', '#c9d2cc', IVOIRE), 5)
    # ---- L'ARMOIRE VERTE, au fond à gauche, et la fenêtre du fond
    S.sol(K.armoire_tissus, -2.7, Y-.05, 0, 1.1, .54, 2.2, 1.06, 2.0, .46, dy=-.27, nom='armoire aux etoffes', ok=('escalier', 'poteau')); S(K.tablette_etoffes, -1.68, Y-.026, 2.0, 0, .84, .26, 'rouleaux', 'rouge')
    for x, z, f, *k in ((-1.9, 1.5, K.tambour, .14, D.tr(D.fleur(.05, PRUNE, MIEL_, 7), 0, .01)+D.tr(D.brin(.1, 'feuillef', 3), -.06, -.09, .5)+D.tr(D.brin(.1, 'feuillef', 3), .06, -.09, -.5)), (-1.5, 1.4, K.patron, 'jupe', '#dcc08e', .85)): mural(S, 'v', x, z, f, *k, rz=u(I, .08))
    # ---- LE MUR DE L'ESCALIER : les patrons et les tambours qui montent avec les marches
    for x, z, f, *k in ((-1.12, 1.62, K.patron, 'devant', '#dcc08e', .95), (-.72, 1.98, K.tambour, .15, D.tr(D.brin(.16, 'feuillef', 5), 0, -.09)+D.tr(D.fleur(.034, GARANCE, MIEL_), -.03, .03)+D.tr(D.fleur(.028, ROSE, MIEL_), .045, .0)+D.tr(D.fleur(.024, GUEDE, MIEL_), .0, .075)), (-.52, 1.48, K.patron, 'carre', GARANCE, .85, False), (-.3, 2.1, K.patron, 'manche', '#e2cfa6', .95), (.05, 1.72, K.tambour, .1, D.oiseau(.075, GUEDE, MIEL_)), (.14, 2.14, K.patron, 'col', '#dcc08e', 1.0), (.55, 2.2, K.tambour, .13, K.croix('sapin', .026, ORTIE)), (-1.05, 2.12, K.patron, 'carre', ORTIE, .7, False), (.98, 2.58, K.patron, 'manche', '#d8b98a', .7)): mural(S, 'v', x, z, f, *k, rz=u(I, .08))
    # ---- SOUS L'ESCALIER : les chutes, les petits tiroirs, les plis, et le rideau qui cache les étoffes de Fortuné
    S(K.panier_chutes, -.32, Y-.62, .003, 0, .17, .17, ETOFFES, 7); S(K.panier_chutes, .06, Y-.55, .003, 40, .16, .2, ETOFFES[::-1], 7)
    yf = Y-.5; S.sol(O.tiroirs, .62, yf, 0, .76, .46, .86, .74, .82, .42, 4, 4, 'rouge', 'laiton', (1, 2), dy=-.21, nom='tiroirs a boutons')
    xd, yd = 1.76, Y-.56; S.sol(K.dessus_rideau, xd, yd, 0, 1.4, .92, .96, 1.36, .94, .88, .45, nom='planche au rideau'); S(K.balles_de_fortune, xd+.24, yd-.02, .003, 0); hd = .943; S(K.pile_plis, xd-.46, yd-.12, hd, 0, .34, .34, 6, None, .055); S(K.pile_plis, xd-.44, yd+.26, hd, 5, .3, .26, 4); S(K.pile_plis, xd+.46, yd-.2, hd, -4, .32, .3, 3, (IVOIRE, ROSE, IVOIRE), .05); S(K.bocal_boutons, xd-.12, yd+.3, hd, 0, .055, .16); S(K.bocal_boutons, xd+.02, yd+.32, hd, 0, .05, .13, (GUEDE, IVOIRE, GUEDE, NUIT, IVOIRE, GUEDE, NUIT)); S(O.pot_plante, xd+.42, yd+.27, hd, 0, .085, .13, 'terre', 'feuille', 'rouge_'); S(boite, xd+.02, yd-.18, hd, 8, .28, .2, .13, 'vert'); S(K.bobine, xd-.02, yd-.16, hd+.133, 0, GARANCE, .07, .028); S(K.bobine, xd+.08, yd-.2, hd+.133, 0, MIEL_, .06, .025)
    mural(S, 'v', 1.875, 2.1, rideau_brode, .82, 1.0)
    with I.obj('porte rubans'): 
        for i, (c, m) in enumerate(((GARANCE, None), (IVOIRE, GARANCE), (ORTIE, None), (MIEL_, None), (GUEDE, IVOIRE))):
            with I.dans(T((1.06+.09*i, Y-1.035, ze(1.06+.09*i)-.2))): K.ruban(I, c, .3+.09*((i*3) % 4), .03, .015, m)
    S(K.fut_rouleaux, 2.98, Y-.98+.0, .003, 0, .2, .46, 9) if False else None; S.sol(K.casier_laines, 2.94, Y-.06, 0, .9, .34, 2.2, .84, 2.15, .3, dy=-.17, nom='casier aux laines', ok=('escalier', 'poteau'))
    # ---- LE MÉTIER À TISSER, le mur d'étoffes et de bobines, à droite
    S.sol(K.metier, X-.4, 1.32, -90, 1.5, .6, 1.95, 1.22, 1.95, nom='metier a tisser')
    for z, l_, q, so in ((1.3, 1.72, .3, 'plis'), (1.74, 1.72, .26, 'bobines'), (2.12, 1.72, .28, 'rouleaux')): S(K.tablette_etoffes, X-.026, -.42, z, -90, l_, q, so, 'miel')
    for y, f, *k in ((.2, K.fut_rouleaux, .2, .46, 8), (-.3, K.fut_rouleaux, .18, .42, 7, ETOFFES[::-1])): S.sol(f, X-.28, y, 0, .44, .44, 1.2 if False else 1.1, *k, nom='rouleaux debout')
    S.sol(O.coffre, X-.27, -.95, -90, .72, .44, .45, .7, .42, .4, False, 'vert', nom='coffre aux galons'); S(K.pile_plis, X-.27, -1.1, .415, -90, .3, .3, 4); S(K.bocal_boutons, X-.2, -.78, .415, 0, .055, .16); S(K.bocal_boutons, X-.33, -.76, .415, 0, .048, .13, (MIEL_, 'brun', IVOIRE, 'brun', MIEL_, IVOIRE, 'brun'))
    # ---- LA TABLE À BRODER, à la fenêtre de droite
    tb = (X-.29, -1.97, -90); hb = .762; S.sol(K.table_a_broder, *tb, 1.08, .5, .78, 1.04, .48, .76, nom='table a broder'); S(K.tambour_sur_pied, X-.3, -1.84, hb, -80, .16); S(boite, X-.22, -2.3, hb, -90, .2, .16, .1, 'rouge')
    for i, (x, y) in enumerate(((-.42, -1.55), (-.36, -1.62), (-.2, -1.52), (-.27, -1.56))): S(K.bobine, X+x, y, hb, 0, (GARANCE, MIEL_, ORTIE, GUEDE)[i], .06, .024)
    with I.dans(T((X-.42, -2.18, hb+.002)) @ R(-1.4, 4, 'Z')), I.obj('chiffon brode'): I.nappe(lambda a, c_: ((a-.5)*.3, (c_-.5)*.22, .003+.012*abs(math.sin(a*7)*math.sin(c_*5))), 10, 8, TI, lambda a, c_: C[GARANCE] if min(a, 1-a, c_, 1-c_) < .12 else C[IVOIRE])
    mural(S, 'd', -1.95, 2.1, rideau_brode, .78, 1.04); S.sol(O.tabouret_u, 2.72, -1.95, 0, .36, .36, .5, .17, .46, nom='tabouret'); S(O.coussin, 2.72, -1.95, .462, 30, .3, .3, .08, ROSE)
    # ---- près de la porte : les habits qui attendent leur essayage, les écharpes de tout le village, les banderoles de la fête
    S(K.patere_habits, 2.84, -Y+.03, 2.02, 180, (('manteau', NUIT, MIEL_), ('robe', ROSE, IVOIRE), ('veste', '#7c5a3a', 'brun'), ('chemise', IVOIRE, GUEDE)), .245)
    S.sol(O.panier, 3.02, -Y+.42, 0, .5, .5, .4, .2, .26, True, 'jaune', nom='panier d echarpes')
    with I.dans(T((3.02, -Y+.42, .2))), I.obj('echarpes'): K.tas_tissus(I, .3, .3, .2, (GARANCE, MIEL_, GUEDE, ORTIE, ROSE), 5); [I.nappe(lambda a, c_: (math.cos(t0+(a-.5)*.55)*(.2+.035*math.sin(c_*2.4)), math.sin(t0+(a-.5)*.55)*(.2+.035*math.sin(c_*2.4)), .1-c_*.24), 5, 12, TI, lambda a, c_: C[(q1, q2)[int(c_*8) % 2]]) for t0, q1, q2 in ((-1.9, GARANCE, IVOIRE), (2.5, GUEDE, MIEL_), (-.4, ORTIE, IVOIRE))]
    S.sol(K.charrette_banderoles, -.32, -Y+.36, 180, .78, .5, .55, .74, .42, .42, nom='caisse des banderoles')
    for i, (x, z) in enumerate(((-.72, 1.75), (-.5, 1.48), (-.22, 1.8), (-.02, 1.45), (.1, 1.82), (-.68, 1.24))): mural(S, 'a', x, z, K.modele, i, y=-.05, rz=u(I, .07))
    # ---- le coin du fil, à la fenêtre de devant : le rouet, le dévidoir, la laine brute
    S.sol(K.rouet, -1.75, -Y+.62, 8, 1.0, .5, 1.15, nom='rouet'); S.sol(K.devidoir, -2.62, -Y+.5, 0, .5, .5, 1.0, 1.02, nom='devidoir'); S.sol(O.tabouret_u, -1.35, -Y+1.12, 0, .34, .34, .46, .165, .44, nom='tabouret'); mural(S, 'a', -1.4, 2.14, rideau_brode, .84, 1.08)
    S.sol(D.balais, -X+.36, -Y+.4, 0, .4, .4, 1.5, .155, .33, 5, nom='seau a balais'); mural(S, 'g', -3.02, 1.72, D.mur_menage, .52) if False else None; mural(S, 'g', -2.33, 2.1, rideau_brode, .78, 1.04)
    S(O.panier, -X+.35, -2.52, .003, 0, .2, .2, False, 'racine'); 
    with I.dans(T((-X+.35, -2.52, .16))), I.obj('laine brute'): [I.boule((math.cos(i*2.4)*.11*math.sqrt(i/9), math.sin(i*2.4)*.11*math.sqrt(i/9), .05+.05*(1-i/9)), .075, TI, 2, .35, ton=nu(I, ('#efe6d4', '#d9cbb0', '#8b7a68')[i % 3])) for i in range(10)]
    # ---- LA GRANDE TABLE DE COUPE, au milieu : la veste rouge en cours, le drap tracé à la craie
    t = (-.12, .25, 0); ht = .86; S.sol(K.table_de_coupe, *t, 2.22, 1.16, .9, 2.2, 1.12, ht, nom='table de coupe'); q = lambda f, x, y, a=0, *k, **kk: S(f, t[0]+x, t[1]+y, ht+.003, a, *k, **kk)
    with I.dans(T((t[0]+.3, t[1]-.56, ht+.002))), I.obj('drap de coupe'): K.drap_de_coupe(I, .98, .82, GARANCE, .42)
    with I.dans(T((t[0]+.12, t[1]+.06, ht+.012)) @ R(.12, 4, 'Z')), I.obj('veste rouge'): K.veste_a_plat(I, '#9a2420')
    q(K.grands_ciseaux, -.5, -.3, -62, .34); q(K.pelote_epingles, -.72, -.12, 0, .062, ORTIE); q(K.de, .02, -.43, 0) if False else q(K.de, -.32, -.42, 0); q(K.craie, .33, -.44, 20) if False else None; q(K.metre_ruban, -.62, .3, 15, .7); q(K.bobine, .92, -.32, 0, IVOIRE, .11, .042); q(K.pile_plis, .9, .22, 4, .34, .3, 4, (GARANCE, IVOIRE, ORTIE, IVOIRE), .055); q(K.bobine, -.86, .1, 0, ORTIE, .075, .03); q(K.bobine, -.93, .02, 0, MIEL_, .065, .027); q(K.rouleau_ruban, -.8, -.4, 0, IVOIRE, .045, .035, GARANCE); q(O.lampe, -.92, .4, 0); q(K.bocal_boutons, .72, .44, 0, .05, .13); q(O.chope, .52, .46, 30, 'creme', 'embleu', .036, .08)
    S(K.bouts_de_fil, t[0]-.2, t[1]-.95, .004, 0, 18, .45); S.sol(O.chaise_u, -.75, .25+.92, 0, .46, .46, .95, nom='chaise') if False else S.sol(O.tabouret_u, -.75, 1.18, 30, .36, .36, .6, .17, .52, nom='tabouret')
    S.sol(K.mannequin, 1.62, 1.1, -25, .44, .44, 1.6, .9, .6, 'corsage', ORTIE, MIEL_, nom='mannequin au corsage'); S.sol(K.mannequin, 1.78, -.62, 35, .86, .86, 1.6, .9, .6, 'robe', PRUNE, ROSE, nom='mannequin a la robe')
    # ---- ce qui pend : les écheveaux tordus, la lanterne, les fanions de la fête en travers
    S(K.rampe_echeveaux, -1.75, -1.25-.15, H-.4, 0, (GARANCE, IVOIRE, ORTIE, MIEL_, PRUNE)); S(K.rampe_echeveaux, 2.35, -1.25-.15, H-.4, 0, (GUEDE, MIEL_, IVOIRE, ROSE)); S(K.rampe_echeveaux, .2, 1.12-.15, H-.4, 0, (NUIT, '#c4602f', IVOIRE, GUEDE))
    S(O.lanterne, -.15, -.35, H-.27, 0, .36, .115, .2); S.lum.append(((-.15, -.35, H-.95), 40, (1, .7, .38)))
    for a, c_, n in (((-X+.1, -2.45, H-.3), (.2, -2.3, H-.32), 11), ((.2, -2.3, H-.32), (X-.1, -2.5, H-.3), 11)):
        with I.obj('fanions'): D.fanions(I, a, c_, n, .16, (GARANCE, IVOIRE, GUEDE, MIEL_, ORTIE, ROSE), .15, .18)
    with I.obj('fanions'): D.fanions(I, (xs+.05, Y-1.03, 1.0), (2.45, Y-1.03, ze(2.45)+.62), 14, .05, (GARANCE, MIEL_, IVOIRE, GUEDE), .13, .15) if False else None
    S(K.tapis_patchwork, 1.35, -1.75, .004, 88, 1.35, 1.9); S(D.tapis_rond, -1.72, .12, .004, 0, .62, (PRUNE, ROSE, IVOIRE, GARANCE, IVOIRE, ORTIE))
    S.lum += [((2.5, .6, 2.15), 20, (1, .76, .46)), ((-1.6, 2.2, 2.2), 16, (1, .76, .46)), ((1.3, -2.5, 2.2), 16, (1, .76, .46)), ((-2.0, -2.2, 2.2), 14, (1, .76, .46)), ((1.6, 2.0, 1.4), 9, (1, .74, .44))]
    S.lum = [(p, e*.62, c_) for p, e, c_ in S.lum]; S.fini(); import chambre_melusine; L2 = chambre_melusine.chambre(U, b, I); return S.lum+[((x, y, z+U.z), e, c_) for (x, y, z), e, c_ in L2], [A, U]
