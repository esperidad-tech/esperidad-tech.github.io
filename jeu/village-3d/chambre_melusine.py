"""L'étage de Mélusine : sous un chapiteau de toile rayée qu'elle a cousu, sa vraie passion, les costumes de la fête. Un dragon vole au-dessus de tout, et quatre tenues attendent quatre héros."""
from salles import *
import objets as O, objets2 as M2, deco as D, mobilier_couture as K
from mobilier_couture import GARANCE, GUEDE, ORTIE, IVOIRE, PRUNE, MIEL_, ROSE, NUIT, ETOFFES
def chapiteau(I, X, Y, z0, zc, raies=24, c=GARANCE, c2='#ead9b8'):
    """la grande toile tendue du faîte jusqu'en haut des murs, qui ploie sous son poids, avec sa frise festonnée"""
    n = raies*4; m = 14; o = 5.0
    def bord(t): a = t*tau; ca, sa = math.cos(a), math.sin(a); k = 1/max(abs(ca)/X, abs(sa)/Y); return ca*k, sa*k
    def g(a, b): x, y = bord(a); q = b; pl = math.sin(a*tau*raies)*.028*math.sin(b*math.pi); z = zc-(zc-z0)*q**.72-.22*math.sin(q*math.pi)*(.7+.3*math.cos(a*tau*4)); return (x*(.03+.97*q), y*(.03+.97*q), z+pl)
    I.nappe(g, n, m, TI, lambda a, b: C[c] if int(a*raies*2) % 2 else C[c2], tu=6, tv=4)
    I.nappe(lambda a, b: (lambda x, y: (x*(.992-.004*b), y*(.992-.004*b), z0+.02-b*(.16+.11*abs(math.sin(a*tau*raies)))))(*bord(a)), n*2, 4, TI, lambda a, b: C[MIEL_] if b > .74 else C[c2] if int(a*raies*2) % 2 else C[c], tu=20, tv=.3)
    I.tour([(.14, 0), (.17, .02), (.15, .05), (.1, .06)], 16, B, (0, 0, zc-.09), ton=nu(I, 'miel')); I.tube([(0, 0, zc-.05), (0, 0, zc+.9)], .014, TI, C['lin_'], 7)
def chambre(U, b, I):
    I.T = Matrix.Identity(4); r = I.r; S = Salle(I, b, U); w, d, H = b['wi'], b['dsi'], b['H2']; S.w, S.d, S.H = w, d, H; X, Y = w/2, d/2; z0 = U.z
    U.zones = [rect(2.55, X, 2.1, Y)]; U.cibles = [(2.95, 2.5), (.3, -.3), (-1.5, .9), (.2, -2.2), (1.9, .6), (-1.35, -1.6)]
    creme = '#e3d0b4'; murs(S, creme, 0, True, (), {'v':'#b9808a', 'a':'#93a9a2'}, NUIT, .8); plinthes(S, '#5c3226', .15)
    with I.dans(T((0, 0, z0))), I.obj('#chapiteau'): chapiteau(I, X-.02, Y-.02, H-.04, H+2.1)
    # ---- les murs : des étoiles sur la nuit, des points de couture, un défilé de la fête peint au point de croix
    pin = D.Pinceau(I); sol = D.Pinceau(I, None)
    for nom in 'avgd':
        D.frise(S, pin, nom, .8, D.filet, 0, .04, MIEL_, partout=True); D.frise(S, pin, nom, .8, lambda I, L: K.pointille(I, L, 0, .011, GARANCE, .07), partout=True); D.frise(S, pin, nom, .44, lambda I, L: sum((D.tr(D.etoile(.045 if k % 3 else .075, MIEL_ if k % 2 else IVOIRE, 5), (k+.5)*.27, .12*math.sin(k*2.1)) for k in range(int(L/.27))), []), partout=True)
        D.frise(S, pin, nom, 2.02, lambda I, L: K.frise_croix(I, L, ('lanterne', 'cloche', 'chat', 'coeur', 'sapin'), .022, (GARANCE, NUIT, '#5a5458', GARANCE, ORTIE), .34), partout=True)
    # ---- SON LIT de théâtre, au fond à gauche
    bx = -2.6; S.sol(K.lit_theatre, bx, Y-1.08, 0, 1.36, 2.1, 2.2, 1.24, 1.98, 2.06, nom='lit de theatre'); S.lum.append(((bx, Y-1.2, 1.7), 5, (1, .7, .42)))
    ht = S.sol(O.table_u, -1.68, Y-.34, 0, .44, .44, .58, .42, .42, .56, rond=True, nom='table de nuit'); [S(f, -1.68+x, Y-.34+y, ht+.004, a, *k) for f, x, y, a, *k in ((O.bougie, -.08, .05, 0, .12, .02), (O.livre_couche, .07, -.03, 30, .16, .12, .03, 'rouge'), (K.de, .1, .1, 0))]; S.lum.append(((-1.68, Y-.45, .95), 6, (1, .66, .34)))
    # ---- LA COIFFEUSE aux trois glaces, sous la fenêtre du fond
    S.sol(K.coiffeuse, -.94, Y-.29, 0, 1.0, .5, .8, .94, .44, .74, nom='coiffeuse') if False else S.sol(K.coiffeuse, -.9, Y-.29, 0, .98, .5, .8, .94, .44, .74, nom='coiffeuse'); S.sol(O.tabouret_u, -.92, Y-.82, 0, .36, .36, .5, .17, .46, nom='tabouret'); S(O.coussin, -.92, Y-.82, .462, 10, .3, .3, .08, GUEDE); S.lum.append(((-.92, Y-.75, 1.35), 9, (1, .76, .5)))
    # ---- LE COIN TIÈDE, contre le conduit : le fauteuil, l'écharpe en cours
    from chambre_iris import fauteuil
    S.sol(fauteuil, -2.18, .12, 90, .8, .8, 1.1, GUEDE, MIEL_, nom='fauteuil'); S(K.tricot, -2.2, .12, .51, 70); S.sol(O.panier, -2.62, -.72, 0, .44, .44, .35, .19, .22, True, 'racine', nom='panier de pelotes')
    with I.dans(T((-2.62, -.72, z0+.2))), I.obj('pelotes'): [K.pose(I, K.pelote, math.cos(i*2.4)*.1*math.sqrt(i/8), math.sin(i*2.4)*.1*math.sqrt(i/8), .03+.05*(1-i/8), .055, ETOFFES[(i*5) % 12]) for i in range(9)]
    hg = S.sol(O.table_u, -2.85, .98, 0, .5, .5, .56, .48, .48, .55, rond=True, nom='gueridon'); [S(f, -2.85+x, .98+y, hg+.004, a, *k) for f, x, y, a, *k in ((O.theiere, -.06, .05, 40, 'cuivre', .075), (O.chope, .12, -.07, 20, 'creme', 'embleu', .036, .07), (O.fromage, .1, .12, 0))]
    # ---- LES COSTUMES de la fête : la longue tringle, l'ours, la malle qui déborde
    S.sol(K.portant, -X+.42, -2.05, 90, 1.95, .6, 1.75, (('robe', GARANCE, MIEL_), ('manteau', NUIT, IVOIRE), ('gilet', MIEL_, 'brun'), ('robe', ORTIE, IVOIRE), ('veste', PRUNE, MIEL_), ('manteau', '#c4602f', NUIT), ('chemise', IVOIRE, GARANCE), ('robe', GUEDE, ROSE), ('veste', '#8aa39a', 'brun')), 1.7, 1.66, nom='tringle aux costumes')
    S.sol(K.costume_ours, -1.98, -3.14, 190, .7, .6, 1.7, nom='costume d ours'); S.sol(K.malle_costumes, -1.32, .95-.0, 25, .98, .6, .62, .92, .54, .46, nom='malle aux costumes') if False else S.sol(K.malle_costumes, -.35, 1.72, 8, 1.0, .62, .62, .92, .54, .46, nom='malle aux costumes')
    # ---- LA TABLE AUX COSTUMES, sous les fenêtres de devant : la lune en papier, la colle, les plumes ; les modèles punaisés
    tc = (-.35, -Y+.45, 0); hc = S.sol(O.table_u, *tc, 2.0, .7, .8, 1.95, .68, .78, nom='table aux costumes'); q = lambda f, x, y, a=0, *k: S(f, tc[0]+x, tc[1]+y, hc+.004, a, *k)
    with I.dans(T((tc[0]-.55, tc[1]-.02, z0+hc+.1)) @ R(math.radians(180), 4, 'Z') @ R(-.95, 4, 'X')), I.obj('masque en cours'): K.masque(I, 2, 1.25)
    q(K.chapeau, .1, .1, 0, 3); q(K.grands_ciseaux, -.12, -.16, 140, .28); q(K.bocal_boutons, .42, .2, 0, .055, .15); q(K.bocal_boutons, .55, .22, 0, .045, .12, (MIEL_, 'laiton', MIEL_, IVOIRE, MIEL_, 'laiton', MIEL_)); q(K.rouleau_ruban, .4, -.12, 0, GARANCE, .045, .035, MIEL_); q(K.rouleau_ruban, .52, -.16, 0, GUEDE, .04, .03); q(O.lampe, .82, .16, 0); q(K.pile_plis, .72, -.14, 6, .3, .26, 3); q(K.bobine, -.86, .22, 0, MIEL_, .1, .036); q(K.bobine, -.8, .12, 0, NUIT, .08, .03); q(O.bol, .22, -.2, 0, .06, .045, 'creme', 'embleu', 'camo'); S.sol(O.chaise_u, -.45, -Y+1.02, 180, .46, .46, .95, nom='chaise'); S(K.panier_chutes, .3, -Y+.38, .003, 0, .18, .2); S(K.panier_chutes, -.95, -Y+.4, .003, 30, .17, .18, ETOFFES[::-1])
    for i, x in enumerate((-.38, -.18, .02, .24)): mural(S, 'a', x, 1.62-.27*(i % 2), K.modele, i+1, y=-.05, rz=u(I, .08)); mural(S, 'a', x+.02, 1.12+.0*(i % 2), K.modele, i+3, y=-.05, rz=u(I, .08)) if i in (0, 3) else None
    for i, (x, k) in enumerate(((-1.2, 3), (-.9, 1), (-.6, 4))): I.dans; 
    with I.dans(T((0, 0, z0))): pass
    # ---- LES MASQUES : au mur du fond et de chaque côté des fenêtres
    for nom, x, z, k, q_ in (('v', -1.88, 1.6, 0, .9), ('v', -1.88, 1.2, 6, .8), ('v', -.12, 1.62, 1, .9), ('v', -.12, 1.2, 5, .82), ('a', -1.72, 1.66, 7, .85), ('a', -1.72, 1.2, 4, .85), ('a', 1.72, 1.66, 3, .95), ('a', 1.72, 1.2, 0, .8), ('g', -1.05, 1.62, 2, .95)): mural(S, nom, x, z, K.masque, k, q_, y=-.05)
    S(K.ailes, -X+.03, 1.12, 1.5, 90, .78); S(K.ailes, -.9, Y-.03, 1.78, 0, .62, ROSE, GARANCE)
    # ---- L'ESTRADE où l'on essaie, la psyché, le paravent
    S.sol(K.estrade, 2.5, -2.75, 0, 1.5, 1.2, .18, 1.45, 1.15, .17, nom='estrade'); S.sol(K.psyche, 1.42, -3.12, 160, .84, .56, 1.75, .56, 1.66, nom='psyche') if False else S.sol(lambda I: pose(I, K.psyche, 0, 0, .172, .56, 1.62), 2.72, -3.05, 200, .8, .5, 1.9, nom='psyche', ok=('escalier', 'estrade')); S.sol(K.paravent_patchwork, 1.38, -2.78, 82, 1.62, .3, 1.8, nom='paravent')
    S.lum.append(((2.4, -2.4, 1.0), 9, (1, .7, .38)))
    # ---- QUATRE TENUES POUR QUATRE HÉROS, alignées contre le mur de droite
    for y, c, c2, at in ((-1.3, ORTIE, '#7a5230', 'dague'), (-.56, PRUNE, '#6a4a30', 'fioles'), (.18, NUIT, '#5a4030', 'grimoire'), (.92, '#b5472e', '#7a5230', 'luth')): S.sol(K.tenue, X-.42, y, -90, .56, .5, 1.75, c, c2, at, .84, .6, nom='tenue de heros')
    S.lum += [((2.3, -.8, 1.95), 13, (1, .76, .46)), ((2.3, .9, 1.95), 13, (1, .76, .46))]
    # ---- les chapeaux, sur une étagère en haut du mur de droite et sur leurs champignons
    S(K.tablette_etoffes, X-.026, .0, 1.86+.12, -90, 3.0, .3, 'rien', 'miel') if False else None
    for x, y, k in ((-1.75, -1.35, 0), (-1.45, -.85, 1)): pass
    S.sol(O.table_u, .72, 1.62, 0, 1.0, .46, .72, .96, .44, .7, nom='table aux chapeaux'); [S(K.porte_chapeau, .72+x, 1.62+y, .706, 40*k, .26+.06*(k % 2), k) for x, y, k in ((-.34, .04, 0), (.0, -.06, 2), (.35, .05, 5))]
    # ---- LE BAZAR DU DÉFILÉ : la lune à moitié peinte, la grosse caisse, le cheval, les échasses, les boîtes à chapeaux
    S.sol(K.lune_geante, 1.62, 1.68, -20, .62, .46, 1.4, nom='lune du defile'); S.sol(K.grosse_caisse, -1.28, 1.72, 60, .7, .5, .85, nom='grosse caisse'); S(K.cheval_baton, -.3, Y-.08, .003, 0, 1.05); S(K.echasses, X-.03, 2.35 if False else -.0, .003, -90, 1.9) if False else S(K.echasses, -X+.62, 1.42, .003, 90, 1.8) if False else None
    S.sol(K.boites_chapeaux, .0, 2.02 if False else 1.62, 0, .01, .01, .01, 1, nom='rien') if False else None
    S.sol(K.boites_chapeaux, .32, 1.02, 0, .44, .44, .8, 4, nom='boites a chapeaux') if False else S.sol(K.boites_chapeaux, 1.92, 2.0+.0, 0, .01, .01, .01, 1, nom='x') if False else None
    S.sol(K.boites_chapeaux, X-.3, -1.95, 0, .44, .44, .8, 4, nom='boites a chapeaux'); S.sol(K.boites_chapeaux, -X+.3, -3.33, 0, .42, .42, .7, 3, nom='boites a chapeaux'); S(K.ombrelle, .78, 1.98, .003, 180, .36) if False else S(K.ombrelle, .35, -Y+1.35, .003, 200, .36) if False else None
    # ---- LE DRAGON DE LA FÊTE, qui tourne sous la toile
    with I.dans(T((0, 0, z0))), I.obj('dragon'): K.dragon(I, [(.75, -1.35, 2.42), (.1, -1.75, 2.55), (-.95, -1.75, 2.68), (-1.7, -1.0, 2.6), (-1.75, .1, 2.6), (-1.3, 1.15, 2.7), (-.2, 1.6, 2.8), (.9, 1.35, 2.82), (1.6, .6, 2.86), (1.5, -.3, 2.9), (.8, -.6, 2.96)], .19)
    with I.dans(T((0, 0, z0))), I.obj('cordes du dragon'): [I.tube([(x, y, z), (x*.93, y*.93, H+2.1-2.14*max(abs(x)/X, abs(y)/Y)**.72-.2)], .005, TI, C['lin_'], 5) for x, y, z in ((-.95, -1.72, 2.84), (-1.75, .1, 2.79), (-.2, 1.6, 2.96), (1.6, .6, 3.0))]
    for x, y, L_, k in ((-.9, .0, 3.35, MIEL_), (.55, .35, 3.3, ROSE), (.2, -.55, 3.4, MIEL_)): S(K.lampion_etoile, x, y, L_-.45, 40*x, .16, k); S.lum.append(((x, y, L_-.95), 11, (1, .68, .34)))
    for a, c_ in (((-X+.1, -Y+.1, H-.2), (0, -.05, H+1.6)), ((X-.1, -Y+.1, H-.2), (0, -.05, H+1.6))):
        with I.dans(T((0, 0, z0))), I.obj('fanions'): D.fanions(I, a, c_, 15, .3, (ORTIE, MIEL_, GUEDE, ROSE, IVOIRE), .14, .17) if False else None
    # ---- les rideaux, le tapis, le seau à elle
    from salle_couture import rideau_brode
    for nom, x in (('a', -2.81), ('a', -.94), ('a', .94), ('a', 2.81), ('v', .94), ('v', 2.81), ('g', -2.33), ('d', -1.95), ('d', 1.95)): mural(S, nom, x, 1.93, rideau_brode, .76, 1.02, ('#e7d6c0', '#dcc7d0', '#cfd8d2')[int(abs(x)*7) % 3], (GARANCE, PRUNE, GUEDE)[int(abs(x)*5) % 3])
    S(K.tapis_patchwork, .15, -.45, .024, 86, 1.7, 2.3, (GARANCE, ROSE, NUIT, MIEL_, IVOIRE, GUEDE, PRUNE)); S(D.tapis_rond, -1.45, 1.2, .024, 0, .5, (MIEL_, IVOIRE, GUEDE, IVOIRE, ROSE, PRUNE))
    S(D.balai_seul, -X+.16, -.62, 0, 90, 1.3); S(K.bouts_de_fil, -.3, -1.9, .024, 0, 14, .4)
    S.lum += [((0, 0, 1.9), 26, (1, .78, .5)), ((-2.2, -2.2, 1.95), 12, (1, .76, .46)), ((-.4, -2.6, 1.9), 12, (1, .76, .46))]; S.fini(); return [(p, e*.6, c_) for p, e, c_ in S.lum]
