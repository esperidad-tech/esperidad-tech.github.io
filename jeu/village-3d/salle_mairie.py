"""La mairie. En bas, Monsieur Grosbec reçoit : tout est rouge, doré, aligné, étiqueté. En haut, chez lui, il est seul avec ses oiseaux."""
from salles import *
import objets as O, objets2 as M2, deco as D, visages as V_, mobilier_maire as Ma
from mobilier_maire import ROUGE, NUIT, OR
def semis_lanternes(S, pin, nom, z0, z1, pas=.62):
    """le pochoir des lanternes, compté à la règle : une rangée droite, une rangée décalée"""
    m = next(q for q in S.P.murs if q['nom'] == nom); L = m['L']; nz = max(1, round((z1-z0)/.42))
    for j in range(nz):
        for i in range(int(L/pas)+1): x = -L/2+pas*(i+.5*(j % 2))+.18; pin(m['M'] @ T((x, 0, S.P.z+z0+(j+.5)*(z1-z0)/nz)), D.tr(Ma.lanterne_dessin('#c9a25a')[4:8], 0, 0, 0, .42) if (i+j) % 2 else D.losange(.05, .09, '#c9a25a'), .1)
def rideau_rouge(I, l=.95, h=1.45):
    """les lourds rideaux rouges à franges d'or, tirés pareil des deux côtés"""
    I.tube([(-l/2-.18, -.085, 0), (l/2+.18, -.085, 0)], .018, ME, nu(I, OR), 9); [I.boule((s*(l/2+.2), -.085, 0), .035, ME, 2, ton=C[OR]) for s in (-1, 1)]
    for s in (-1, 1): ph = u(I, 5); W = lambda b: .34-.18*math.sin(min(1, b/.68)*math.pi/2)**2 if b < .68 else .16+.24*(b-.68); I.nappe(lambda a, b, s=s: (s*(l/2+.07-a*W(b)), -.085-.026*math.sin(a*tau*3+ph)*(.7+.3*b), .015-b*h), 24, 26, TI, lambda a, b: C[OR] if int(b*26) >= 25 or int(a*24) == 23 else nu(I, ROUGE, .88, 1.05), tu=.4, tv=h); I.tube([(s*(l/2+.09), -.07, -h*.68), (s*(l/2), -.15, -h*.67), (s*(l/2-.11), -.09, -h*.66)], .015, TI, C[OR], 7, 2); I.boule((s*(l/2+.03), -.16, -h*.72), (.022, .022, .04), TI, 2, ton=C[OR])
    I.nappe(lambda a, b: ((a-.5)*(l+.22), -.125-.014*math.sin(a*tau*9), .03-b*(.2+.06*abs(math.sin(a*math.pi*4)))), 54, 5, TI, lambda a, b: C[OR] if b > .78 else nu(I, ROUGE, .88, 1.02), tu=l, tv=.2)
def cadeaux(I):
    """les cadeaux du village pour chaque fête, étiquetés : une brioche vernie, une cloche, un sabot, un épi, une chope, un rouleau de tissu"""
def salle(b, I):
    A, U = pieces_de(b, I, 'mairie'); S = Salle(I, b, A); r = I.r; w, d, H = S.w, S.d, S.H; X, Y = w/2, d/2; c = '#5a3024'
    A.b = [q for q in A.b if q[3] not in ('atre', 'escalier')]; A.bloque(rect(-X, -2.6, Y-1.02, Y), .9, H, 'escalier'); A.zones = [rect(-.7, .7, -Y, -Y+1.6), rect(-2.25, -1.5, 3.6, Y)]; A.cibles = [(0, -Y+.9), (-1.8, 4.2), (5.2, .1), (0, 1.0), (-2.75, -1.75), (1.9, -3.0), (3.6, 1.9)]
    with I.obj('#sol'): Ma.damier(I, w, d)
    murs(S, '#6f6078', 0, True, (), {'v':'#6a4a5c', 'd':'#6a4a5c'}, None); boiserie(S, 1.02, c, (.24, .3)); plinthes(S, '#43241c', .2)
    plafond(S, [(-1.7, -X, X), (1.75, -X, X)], 1.0, solives=('#5a3024', '#6b3a2a'), lambris='#8a3f35')
    pin = D.Pinceau(I); ps = D.Pinceau(I, ('#solives',))
    for nom in 'avgd': semis_lanternes(S, pin, nom, 1.2, 2.6); D.frise(S, pin, nom, 2.66, D.filet, 0, .02, OR, partout=True)
    for y in (-1.7, 1.75): D.poutre_peinte(S, ps, y, -X+.1, X-.1, H-.41, lambda I, L: sum((D.tr(D.losange(.13, .13, OR)+D.losange(.075, .075, ROUGE) if k % 2 else D.tr(D.brin(.16, '#c9a25a', 3), -.08, 0, -math.pi/2), (k+.5)*.27, 0) for k in range(int(L/.27))), []))
    # ---- LE TAPIS ROUGE jusqu'à l'estrade, LE GRAND BUREAU, le fauteuil trop haut, le portrait doré, la Lanterne d'Or
    E_ = .15
    with I.obj('#estrade'): [I.bloc((-1.35+.42*(i+.5), 3.72, .07), (.418, 2.88, E_), B, .014, ton=nu(I, '#7a4a30', .82, 1.05)) for i in range(9)]; O.poutre_tordue(I, (-1.36, 2.27, .06), (2.45, 2.27, .06), .13, .17, c, .5, 7, False)
    S(Ma.tapis_rouge, 0, -1.4, .004, 0, 1.4, 6.95); S(Ma.tapis_rouge, .55, 3.6, E_, 0, 3.0, 2.3)
    S.sol(lambda I: pose(I, Ma.bureau_maire, 0, 0, E_, 2.3, 1.02, .82), .55, 3.2, 0, 2.35, 1.1, 1.0, nom='bureau du maire'); hb = E_+.826+.004; S.sol(lambda I: pose(I, Ma.trone, 0, 0, E_), .55, 4.32, 0, .85, .85, 1.9, nom='fauteuil du maire')
    for f, x, y, a, *k in ((M2.marbre_onguent if False else O.livre_ouvert, 0, .1, 0, .46, .32, 'papier', O.lignes), (O.encrier, .34, .3, 0), (O.plume, .42, .12, 20), (lampe_verte, -.82, .22, 0), (tampons, .72, .22, 0), (pile_droite, -.62, -.2, 0), (pile_droite, .95, -.05, 0), (cloche_de_table, .5, -.25, 0), (O.lunettes, .16, -.16, 10)): S(f, .55+x, 3.2+y, hb, 180+a if f in (O.livre_ouvert,) else a, *k)
    mural(S, 'v', 0, 2.42, rideau_rouge, 1.0, 1.38); mural(S, 'v', 1.62, 1.92, Ma.portrait, .82, 1.0); S.lum.append(((1.3, 3.7, 2.45), 5, (1, .8, .5))); S.sol(lambda I: pose(I, Ma.lanterne_or, 0, 0, E_), 2.12, 4.62, 0, .56, .56, 1.75, nom='Lanterne d Or'); S.lum += [((2.12, 4.3, 1.5), 5, (1, .75, .3)), ((.2, 2.7, 2.2), 18, (1, .78, .5))]
    # ---- LES ARCHIVES : un mur de casiers jusqu'à la cheminée, l'échelle, le grand coffre
    S.sol(Ma.archives, 4.72, Y-.05, 0, 3.2, .46, 2.5, 3.2, 2.5, .44, dy=-.23, nom='archives'); S.sol(M2.echelle, 5.55, Y-.66, 0, .5, .3, 2.3, 2.35, nom='echelle'); S.sol(Ma.coffre_fort, X-.05, 3.55, -90, 1.0, .64, .8, dy=-.32, nom='grand coffre'); S(pile_droite, X-.36, 3.4, .8, -90); S(pile_droite, X-.36, 3.78, .8, -90)
    S.sol(O.table_u, 3.9, 3.42, 0, 1.3, .6, .8, 1.25, .58, .78, nom='table de lecture'); [S(f, 3.9+x, 3.42+y, .786, a, *k) for f, x, y, a, *k in ((O.livre_ouvert, -.2, 0, 4, .44, .3, 'papier', O.lignes), (pile_droite, .3, .05, 0), (O.bougie, .52, .1, 0, .14, .02))]; S.sol(O.chaise_u, 3.8, 2.82, 0, .46, .46, .95, nom='chaise')
    # ---- LES ANCÊTRES : maires de père en fils, tous le même nez, autour de la cheminée
    S.sol(O.cheminee, X-.03, .1, -90, 2.3, .82, H, 2.3, H-.06, .8, (1.35, 1.0), 'pierre', H-.06, False, dy=-.41, nom='#cheminee'); S.lum.append(((X-1.25, .1, 1.0), 40, (1, .58, .26))); S(Ma.portrait, X-.86, .1, 2.27, -90, .56, .66, 5, '#3f3548'); S(O.serviteur, X-.05, -1.42, 1.35, -90)
    for y, k in ((1.72, 0), (2.42, 1), (-2.05, 2), (-2.55-.12, 3)): S(Ma.portrait, X-.075, y, 1.95, -90, .44, .56, k)
    # ---- LA TABLE DU CONSEIL, à gauche : le tapis vert, huit chaises au cordeau (toutes différentes quand même), les cartons de noms
    t = (-4.35, -.35, 90); hc = S.sol(O.table_u, *t, 3.5, 1.15, .8, 3.45, 1.12, .78, nom='table du conseil'); S(tapis_de_table, t[0], t[1], hc+.003, 90, 3.3, .86)
    for i in range(4):
        y = t[1]-1.2+.8*i
        for s in (-1, 1): S.sol(O.chaise_u, t[0]+s*.88, y, 90 if s > 0 else -90, .46, .46, .95, nom='chaise'); S(carton_nom, t[0]+s*.36, y, hc+.007, 90*s); S(feuilles_et_plume, t[0]+s*.27, y-.19, hc+.007, 90*s)
    for y in (-.8, .8): S(chandelier, t[0], t[1]+y, hc+.007, 0)
    S(cloche_de_table, t[0], t[1], hc+.007); S.lum.append(((t[0], t[1], 2.0), 30, (1, .76, .46)))
    # le mur de gauche : les bannières des métiers, toutes à la même hauteur, et le règlement
    for y, k in ((-4.3, 0), (-1.55, 1), (-.65, 2), (.25, 3), (1.15, 4), (2.05, 5), (2.95, 6)): S(Ma.banniere, -X+.03, y, 2.46, 90, k, .6, 1.3)
    S.sol(O.coffre, -X+.4, 1.95, 90, 1.1, .5, .5, 1.05, .46, .44, False, 'sombre', nom='coffre des votes'); S(Ma.urne, -X+.42, 1.95, .47, 90); S.sol(O.banc_u, -X+.3, -.65, 90, 1.7, .34, .46, 1.65, .45, nom='banc des visiteurs') if False else None
    S.sol(cadeaux_du_village, -X+.05, .25, 90, 1.7, .36, 1.0, dy=-.18, nom='cadeaux du village')
    # ---- LA MAQUETTE DU VILLAGE, devant à droite
    S.sol(Ma.maquette, 3.95, -2.55, 0, 2.65, 2.0, .95, 2.6, 1.95, .76, nom='maquette du village'); S.lum.append(((3.95, -2.55, 2.0), 30, (1, .8, .52))); S.sol(O.tabouret_u, 2.35, -3.7, 0, .36, .36, .46, nom='tabouret'); S(baguette, 5.35, -2.1, .8, 0) if False else None
    # ---- LE BUREAU DU SECRÉTAIRE, devant à gauche, sous les avis ; le banc où l'on attend son tour
    hs = S.sol(O.table_u, -4.35, -4.15, 0, 1.5, .7, .8, 1.45, .68, .78, nom='bureau du secretaire'); [S(f, -4.35+x, -4.15+y, hs+.004, a, *k) for f, x, y, a, *k in ((pile_droite, -.52, .1, 0), (pile_droite, -.24, .12, 0), (tampons, .5, .14, 0), (O.encrier, .22, .18, 0), (O.plume, .3, -.05, 40), (O.livre_ouvert, 0, -.08, 180, .36, .26, 'papier', O.lignes), (O.bougie, .66, -.15, 0, .13, .02))]; S.sol(O.chaise_u, -4.35, -4.78, 180, .46, .46, .95, nom='chaise') if False else S.sol(O.chaise_u, -4.35, -3.52, 180, .46, .46, .95, nom='chaise')
    mural(S, 'a', -4.3, 1.75, Ma.affiches, .98, .82) if False else None; mural(S, 'a', -1.75, 1.72, Ma.affiches, 1.25, .92); S.sol(O.banc_u, -1.75, -Y+.28, 0, 1.35, .34, .46, 1.3, .45, nom='banc'); mural(S, 'a', 1.75, 1.75, plan_de_fete, 1.05, .78); S.sol(O.banc_u, 1.75, -Y+.28, 0, 1.35, .34, .46, 1.3, .46, nom='banc')
    S(Ma.balais_alignes, X-.05, -4.35, 0, -90, 6, 1.35); mural(S, 'd', -4.35, 2.25, D.mur_menage, .8) if False else None; S.sol(D.lessive, X-.45, -4.85+.1, 0, .5, .5, .24, .2, .2, nom='baquet') if False else None
    for x in (-5.4, -3.2, 3.2, 5.4): mural(S, 'a', x, 2.42, rideau_rouge, .92, 1.36)
    mural(S, 'g', -2.86, 2.42, rideau_rouge, .84, 1.36); mural(S, 'd', -3.41, 2.42, rideau_rouge, .84, 1.36); mural(S, 'v', -2.9, 2.42, rideau_rouge, .9, 1.36) if False else None
    for x, y in ((-1.9, -1.7), (1.9, -1.7), (1.9, 1.75)): S(O.lustre, x, y, H-.57, 15*x, .46, 8, .28); S.lum.append(((x, y, H-1.15), 26, (1, .76, .44)))
    S(bouquet_officiel, -1.02, 2.75, E_, 0); A.bloque(rect(-1.25, -.8, 2.55, 2.95), 0, 1.0, 'bouquet'); S(bouquet_officiel, 2.12, 2.75, E_, 0); A.bloque(rect(1.9, 2.35, 2.55, 2.95), 0, 1.0, 'bouquet')
    # ---- LES BANCS DE L'ASSEMBLÉE, bien en rang, les bustes des anciens, les drapeaux ; et sous l'escalier, encore des dossiers
    for x, l_ in ((-1.85, 1.2), (2.05, 1.6)):
        for y in (.95, .05, -.85): S.sol(O.banc_u, x, y, 0, l_, .32, .46, l_-.04, .44, nom='banc')
    for x, y, k in ((-1.2, -2.35, 0), (1.2, -2.35, 1), (-1.2, -3.35+.0, 2), (1.2, -3.35, 3)): S.sol(Ma.buste, x, y, 0, .4, .4, 1.55, k, nom='buste')
    S.sol(Ma.porte_drapeaux, -X+.55, -4.62, 0, .5, .5, 2.0, nom='drapeaux'); S.sol(O.coffre, -5.35, Y-.42, 0, 1.0, .5, .5, .95, .46, .44, False, 'chene', nom='coffre'); [S(pile_droite, -5.6+.27*i, Y-.42, .47, 0) for i in range(3)]; S.sol(O.coffre, -4.25, Y-.42, 0, .9, .5, .5, .85, .46, .42, False, 'rouge', nom='coffre'); [S(pile_droite, -4.42+.3*i, Y-.42, .45, 0) for i in range(2)]; [S(pile_droite, -3.5+.28*i, Y-.45, .003, 0) for i in range(2)]
    S.lum += [((-3.8, 3.4, 2.2), 12, (1, .76, .46)), ((4.6, 3.4, 2.3), 18, (1, .77, .47)), ((-4.4, -3.9, 2.1), 16, (1, .76, .46))]; S.fini(); import chambre_maire; L2 = chambre_maire.chambre(U, b, I); return S.lum+[((x, y, z+U.z), e, c_) for (x, y, z), e, c_ in L2], [A, U]
# ------------------------------------------------------------------ les petites choses bien rangées
def pile_droite(I):
    """des dossiers empilés au carré, ficelés de rouge"""
    n = I.r.randint(3, 6); [I.bloc((u(I, .003), 0, .016+.03*i), (.24, .32, .027), PA, .004, ton=nu(I, ('papier', 'parchemin', 'kraft', '#7c2224', '#3a3560')[I.r.randint(0, 4)], .9, 1)) for i in range(n)]; z = .03*n+.004; I.bloc((0, 0, z), (.012, .326, .003), TI, .001, ton=C['rouge_']); I.bloc((0, 0, z), (.246, .012, .003), TI, .001, ton=C['rouge_']); I.boule((0, 0, z+.006), (.02, .014, .008), TI, 1, ton=C['rouge_'])
def tampons(I): I.bloc((0, 0, .01), (.26, .1, .018), B, .005, ton=nu(I, 'sombre')); [(I.tour([(.017, 0), (.017, .012), (.007, .024), (.009, .05), (.016, .066), (.003, .076)], 12, B, ((i-1.5)*.058, 0, .02), ton=nu(I, ('chene', 'rouge', 'miel', 'sombre')[i])), ) for i in range(4)]
def cloche_de_table(I): I.tour([(.055, 0), (.055, .006), (.05, .012), (.042, .035), (.02, .055), (.008, .06), (.008, .068), (.013, .076), (.003, .084)], 18, ME, ton=nu(I, OR))
def lampe_verte(I): I.tour([(.085, .001), (.09, .01), (.03, .03), (.016, .06), (.022, .13), (.014, .2), (.014, .3)], 18, ME, ton=nu(I, OR)); I.tour([(.14, .3), (.145, .31), (.1, .4), (.045, .43)], 20, FE, ton=(.16, .34, .14)); I.tour([(.05, .425), (.02, .45), (.004, .46)], 14, ME, ton=nu(I, OR))
def chandelier(I):
    """un chandelier à trois branches, astiqué"""
    I.tour([(.08, .001), (.085, .012), (.03, .03), (.015, .06), (.022, .14), (.013, .2), (.013, .3)], 16, ME, ton=nu(I, OR)); [I.tube([(0, 0, .2), (s*.07, 0, .17), (s*.12, 0, .21), (s*.12, 0, .25)], .008, ME, nu(I, OR), 7, 3) for s in (-1, 1)]; [pose(I, O.bougie, x, 0, z, .13, .014, False) for x, z in ((0, .3), (-.12, .25), (.12, .25))]
def carton_nom(I): I.ajoute([(-.06, -.02, 0), (.06, -.02, 0), (.06, 0, .05), (-.06, 0, .05), (.06, .02, 0), (-.06, .02, 0)], [[0, 1, 2, 3], [3, 2, 4, 5]], PA, C['papier']); [I.bloc((-.03+.012*i, -.0125, .024), (.007, .002, .016 if i % 3 else .01), MA, .0003, (-.38, 0, 0), ton=C['encre']) for i in range(6)]
def feuilles_et_plume(I): [I.bloc((0, 0, .002+.0025*i), (.15, .2, .002), PA, .0004, ton=nu(I, 'papier', .95, 1)) for i in range(3)]; [I.bloc((-.005, .07-.02*i, .0085), (.11, .003, .0006), MA, .0001, ton=nu(I, 'gris')) for i in range(6)]; pose(I, O.plume, .11, 0, .002, .2)
def tapis_de_table(I, l, p): I.nappe(lambda a, b: ((a-.5)*l, (b-.5)*p, .003+.001*math.sin(a*40)), 60, 18, TI, lambda a, b: C[OR] if min(int(a*60), 59-int(a*60), int(b*18), 17-int(b*18)) == 1 else nu(I, '#2f5a48', .95, 1.05), tu=l, tv=p)
def bouquet_officiel(I): I.tour([(.13, .001), (.14, .02), (.09, .05), (.12, .2), (.17, .34), (.15, .42), (.17, .45), (.14, .45)], 18, EM, ton=nu(I, NUIT)); [I.tour([(.15, 0), (.158, .01), (.15, .02)], 20, ME, (0, 0, z), ton=C[OR], anneau=True) for z in (.4,)]; [(I.tube([(math.cos(i*2.4)*.05, math.sin(i*2.4)*.05, .4), (math.cos(i*2.4)*.2*math.sqrt(i/26), math.sin(i*2.4)*.2*math.sqrt(i/26), .82-.2*i/26)], .004, MA, nu(I, 'feuillef'), 4), O.fleur(I, (math.cos(i*2.4)*.2*math.sqrt(i/26), math.sin(i*2.4)*.2*math.sqrt(i/26), .83-.2*i/26), .05, ('rouge_', 'creme')[i % 2], 9, (math.cos(i*2.4)*.6*math.sqrt(i/26), math.sin(i*2.4)*.6*math.sqrt(i/26), 1)), [O.feuille(I, (math.cos(i*2.4)*.13*math.sqrt(i/26), math.sin(i*2.4)*.13*math.sqrt(i/26), .55), (math.cos(i*2.4+k), math.sin(i*2.4+k), .4), .11, .04, 'feuillef') for k in (-.6, .6)]) for i in range(26)]
def plan_de_fete(I, l=1.05, h=.78):
    """le plan de la prochaine fête, au propre : la place, les tables, les lampions, tout est compté"""
    G = [([(-.5, -.37), (.5, -.37), (.5, .37), (-.5, .37)], 'parchemin')]+D.rond(0, -.02, .16, '#d8c090', 24)+D.rond(0, -.02, .05, '#7fa8b8', 14)+sum((D.tr([([(-.035, -.02), (.035, -.02), (.035, .02), (-.035, .02)], '#8a5a30')], math.cos(a)*.25, -.02+math.sin(a)*.2, a+1.57) for a in [i/10*tau for i in range(10)]), [])+sum((D.rond(-.42+.84*i/12, .27-.05*math.sin(i/12*math.pi)*1.2, .018, (ROUGE, OR, '#35506a')[i % 3], 8) for i in range(13)), [])+D.trait([(-.44, .285), (0, .225), (.44, .285)], .005, 'brun', 8)+D.trait([(-.3, .33), (.3, .33)], .028, ROUGE, 1)+sum((D.trait([(-.44, -.27-.03*i), (-.2, -.27-.03*i)], .007, 'gris', 1) for i in range(3)), [])+D.tr(D.etoile(.05, OR, 5), .4, -.28)
    [I.bloc((0, -.035, s*(h/2)), (l+.08, .055, .07), B, .016, ton=nu(I, '#4d2a22')) for s in (-1, 1)]; [I.bloc((s*l/2, -.035, 0), (.07, .055, h), B, .016, ton=nu(I, '#4d2a22')) for s in (-1, 1)]; V_.pose_dessin(I, G, -.012)
def cadeaux_du_village(I, l=1.7, p=.34, h=.92):
    """les cadeaux que chacun lui offre à la fête, chacun son étiquette : la brioche vernie, la cloche, le sabot, le blé, la chope, la bobine, le miel"""
    c = '#5e3226'; [I.bloc((s*(l/2-.02), -p/2, h/2), (.04, p, h), B, .012, ton=nu(I, c)) for s in (-1, 1)]; [I.bloc((0, -p/2, z), (l, p, .035), B, .01, ton=nu(I, c)) for z in (.12, .5, h)]; I.bloc((0, -.01, h/2), (l, .02, h), B, .004, ton=nu(I, c, .6, .7)); f = [lambda I: O.miche(I, .1), lambda I: I.tour([(.085, 0), (.085, .01), (.065, .04), (.05, .11), (.02, .15), (.01, .19)], 18, ME, ton=nu(I, OR)), O.sabots, lambda I: (O.bouquet(I, 'souci', .26, 14, .07)), lambda I: O.chope(I, 'embrun', 'creme', .05, .13), lambda I: O.bobine(I), lambda I: D.bocal_vide(I, .055, .15, False, 'souci'), lambda I: pose(I, Ma.oiseau, 0, 0, .0, 0, 1.3), lambda I: O.fer(I, 1.2), lambda I: O.theiere(I, 'cuivre', .07)]
    for i, g in enumerate(f): x, z = -l*.4+l*.8*(i % 5)/4, (.94 if i < 5 else .52); pose(I, g, x, -p*.5, z); I.bloc((x, -p-.004, z-.03), (.12, .005, .028), ME, .002, ton=nu(I, OR, .8, 1))
    [pose(I, boite, x, -p/2, .14, .34, .26, .22, 'rouge') for x in (-.55, 0, .55)]
