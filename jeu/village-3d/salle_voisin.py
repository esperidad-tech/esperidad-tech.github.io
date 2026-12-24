"""Anatole, le voisin d'Odette. Curieux comme une pie, il sait tout ce qui se passe rue des Lanternes ; il a l'œil collé au rideau « pour rendre service ».
Sa passion : les coucous. Quarante horloges, aucune à la même heure ; à midi, c'est la guerre. Et les chats d'Odette viennent tous mendier chez lui."""
from vie import *
from chats import le
from betes import oiseau
SAPIN, CRM, RGE, MOUT, BLE = '#3f6656', '#e9ddc4', '#a8433a', '#c9962f', '#52718a'
def feuille_bois(I, x, z, a, k=.1, c='chene', y=-.09): d = (math.cos(a), 0, math.sin(a)); O.feuille(I, (x, y, z), d, k, k*.55, c, B, haut=(0, -1, 0), courbe=.1)
def coucou(I, k=0, s=1.0, ouvert=True):
    """un coucou, jamais deux pareils : le chalet, l'arbre, le chat, le moulin, le château, la chouette… l'oiseau sort (ou boude)"""
    k0 = k; k %= 6; c = ('#7a4a2c', '#5a3424', '#8a5a34', '#6a3f2a', '#4a3a30', '#94643a')[(k0*5+1) % 6]; l, h = .2*s, .24*s; p = .1*s; B_ = lambda x, y, z, a, b_, e, col=c, r=.008, rot=(0, 0, 0): I.bloc((x*s, y*s, z*s), (a*s, b_*s, e*s), B, r*s, rot, ton=nu(I, col))
    B_(0, -.05, 0, .2, .1, .24)
    if k in (0, 3, 4): [B_(q*.062, -.065, .155, .16, .16, .018, (RGE, SAPIN, '#4a3428')[k % 3], .005, (0, q*.72, 0)) for q in (-1, 1)]
    if k == 0: [B_(-.075+.03*i, -.115, -.1, .012, .012, .04, 'clair', .002) for i in range(6)]; B_(0, -.115, -.078, .19, .014, .01, 'clair', .002)
    if k in (1, 5): [feuille_bois(I, x*s, z*s, a, .1*s, ('chene', 'feuillef', 'miel')[i % 3] if k == 5 else c, -.105*s) for i, (x, z, a) in enumerate(((-.1, .1, 2.2), (.1, .1, .9), (-.11, .02, 2.9), (.11, .02, .2), (-.1, -.08, 3.7), (.1, -.08, -.6), (-.05, .15, 1.9), (.05, .15, 1.2), (0, .17, 1.57), (-.04, -.13, 4.2), (.04, -.13, -1.1)))]
    if k == 2: [I.ajoute([((q*.09)*s, -.06*s, .11*s), ((q*.02)*s, -.06*s, .12*s), ((q*.08)*s, -.05*s, .21*s), ((q*.06)*s, -.02*s, .12*s)], [[0, 1, 2], [1, 3, 2], [3, 0, 2]], B, nu(I, c)) for q in (-1, 1)]; I.tube([(.1*s, -.05*s, -.1*s), (.17*s, -.05*s, -.13*s), (.19*s, -.05*s, -.04*s)], .014*s, B, nu(I, c), 7, 2)
    if k == 3: [B_(math.cos(a)*.08, -.13, .12+math.sin(a)*.08, .14, .006, .03, 'clair', .002, (0, -a, 0)) for a in [.4+i*math.pi/2 for i in range(4)]]; I.boule((0, -.135*s, .12*s), .014*s, ME, 1, ton=C['laiton'])
    if k == 4: [B_(x, -.055, .15, .035, .05, .1, 'gris', .005) or I.tour([(.03*s, 0), (0, .06*s)], 8, B, (x*s, -.055*s, .2*s), ton=nu(I, RGE)) for x in (-.085, .085)]
    zc = -.03 if k != 3 else -.035; I.rond((0, -.1*s, zc*s), (0, -.112*s, zc*s), .062*s, .062*s, 22, EM, ton=nu(I, (CRM, '#f1e8d2', '#e3d5b4')[k0 % 3])); [I.boule((math.sin(a)*.05*s, -.113*s, (zc*s+math.cos(a)*.05*s)), .0042*s, MA, 1, ton=C['noir']) for a in [i/12*tau for i in range(12)]]; hh = (k0*47) % 60, (k0*7+3) % 12; [I.tube([(0, -.115*s, zc*s), (math.sin(a)*L*s, -.115*s, zc*s+math.cos(a)*L*s)], .003*s, MA, C['noir'], 4) for a, L in ((hh[0]/60*tau, .046), ((hh[1]+hh[0]/60)/12*tau, .03))]
    if ouvert: zb = .068; I.bloc((0, -.1*s, zb*s), (.05*s, .006*s, .06*s), MA, .001, ton=C['noir']); [I.bloc((q*.038*s, -.118*s, zb*s), (.004*s, .034*s, .058*s), B, .001, (0, 0, q*.3), ton=nu(I, RGE)) for q in (-1, 1)]; I.tube([(0, -.09*s, (zb-.012)*s), (0, -.16*s, (zb-.012)*s)], .004*s, B, nu(I, 'miel'), 5); pose(I, oiseau, 0, -.165*s, (zb-.045)*s, (MOUT, BLE, RGE, SAPIN)[k0 % 4], CRM, 'souci', .3*s)
    for q in (-1, 1):
        L = (.2+.09*((k0*3+q) % 4))*s; I.tube([(q*.045*s, -.05*s, -.12*s), (q*.045*s, -.05*s, -.12*s-L)], .0026*s, ME, nu(I, 'laiton'), 4)
        for j in range(5): I.boule((q*.045*s, -.05*s, -.13*s-L-.017*s*j), (.017*s*(1-.08*j), .015*s, .014*s), ME, 1, ton=nu(I, 'cuivre'))
    I.tube([(0, -.04*s, -.12*s), (.012*s, -.04*s, -.28*s)], .003*s, B, nu(I, 'miel'), 4); I.rond((.013*s, -.045*s, -.3*s), (.013*s, -.05*s, -.3*s), .024*s, .024*s, 12, ME, ton=nu(I, 'laiton'))
def comtoise(I, h=2.15):
    """la grande horloge de parquet, ventrue, peinte de fleurs ; un chat dort dans sa vitre"""
    c = SAPIN; I.nappe(lambda a, b: ((.2+.09*math.sin(min(1, b*1.35)*math.pi)**2)*(1 if a > .5 else -1)*(1 if .25 <= a <= .75 else 1)*(1 if a in (0, 1) else 1)*(abs(a-.5)*2)**0*(-1 if a < .5 else 1)*(-1 if a < .5 else 1), 0, b), 1, 1, B, C['noir']) if False else None
    n = 16; w = lambda t: .19+.1*math.sin(max(0, min(1, (t-.05)/.7))*math.pi)**1.5; V = []; P_ = [i/n for i in range(n+1)]; z1 = h*.78
    for t in P_: V += [(-w(t), -.02, t*z1), (w(t), -.02, t*z1), (w(t), -.24, t*z1), (-w(t), -.24, t*z1)]
    I.ajoute(V, [[4*i+q, 4*i+(q+1) % 4, 4*i+4+(q+1) % 4, 4*i+4+q] for i in range(n) for q in range(4)], B, nu(I, c)); I.bloc((0, -.13, .06), (.5, .3, .12), B, .02, ton=nu(I, c, .8, .9)); I.bloc((0, -.13, z1+.2), (.44, .27, .42), B, .025, ton=nu(I, c)); I.nappe(lambda a, b: ((a-.5)*.56, -.13+(b-.5)*.34, z1+.42+.09*math.sin(a*math.pi)), 14, 4, B, nu(I, c, .8, .9)); I.boule((0, -.13, z1+.55), .035, ME, 2, ton=C['laiton'])
    I.rond((0, -.265, z1+.2), (0, -.28, z1+.2), .16, .16, 30, EM, ton=C[CRM]); I.tube([(math.cos(a)*.165, -.275, z1+.2+math.sin(a)*.165) for a in [i/30*tau for i in range(30)]], .012, ME, C['laiton'], 6, 0, True); [I.bloc((math.sin(a)*.132, -.281, z1+.2+math.cos(a)*.132), (.01, .003, .03), MA, .001, (0, a, 0), ton=C['noir']) for a in [i/12*tau for i in range(12)]]; [I.tube([(0, -.285, z1+.2), (math.sin(a)*L, -.285, z1+.2+math.cos(a)*L)], .005, MA, C['noir'], 5) for a, L in ((1.1, .12), (3.9, .08))]
    V_.pose_dessin(I, D.tr(D.fleur(.08, RGE, MOUT, 7), 0, z1*.86)+D.tr(D.brin(.3, '#8aa67a'), 0, z1*.62)+D.tr(D.oiseau(.06, MOUT, RGE), .08, z1*.72)+D.tr(D.oiseau(.06, MOUT, RGE), -.08, z1*.72, 0, 1, -1)+D.tr(D.fleur(.07, CRM, MOUT, 6), 0, z1*.13), -.243); I.tube([(math.cos(a)*.13, -.245, z1*.42+math.sin(a)*.17) for a in [i/24*tau for i in range(24)]], .014, ME, C['laiton'], 6, 0, True); I.ajoute([(math.cos(a)*.125, -.243, z1*.42+math.sin(a)*.165) for a in [i/24*tau for i in range(24)]], [list(range(24))], MA, C['#1f1a18']); I.tube([(0, -.247, z1*.58), (.03, -.25, z1*.36)], .005, ME, C['laiton'], 5); I.rond((.032, -.247, z1*.34), (.032, -.257, z1*.34), .045, .045, 18, ME, ton=C['laiton'])
def periscope(I, h=1.75):
    """son tuyau à voir dehors sans être vu : deux coudes, un miroir, une chaise devant"""
    [I.tube([(0, 0, .35), (math.cos(a)*.3, math.sin(a)*.3, .001)], .018, B, nu(I, 'miel'), 7) for a in (.5, 2.6, 4.7)]; I.tube([(0, .0, .35), (0, 0, h-.1), (0, .03, h), (0, .16, h)], .055, ME, nu(I, 'cuivre'), 14, 2); I.tube([(0, 0, 1.2), (0, -.05, 1.17), (0, -.2, 1.17)], .05, ME, nu(I, 'cuivre'), 13, 2); I.rond((0, -.2, 1.17), (0, -.24, 1.17), .05, .065, 14, CU, ton=nu(I, 'sombre')); [I.tour([(.056, 0), (.063, .005), (.063, .025), (.056, .03)], 14, ME, (0, 0, z), ton=C['laiton']) for z in (.6, .95, 1.45)]; I.tube([(.055, 0, .8), (.13, 0, .8), (.13, 0, .86)], .008, ME, C['laiton'], 6)
def cornet_acoustique(I): I.tube([(0, 0, .0), (.02, 0, .1), (.0, 0, .22)], [.012, .02, .05], ME, nu(I, 'laiton'), 12, 3); I.tour([(.05, .22), (.085, .28), (.08, .28), (.045, .225)], 16, ME, ton=nu(I, 'laiton'))
def etabli_horloger(I, l=1.4, p=.62):
    """l'établi : un coucou ouvert, les rouages triés, la loupe, le petit oiseau qui attend sa peinture"""
    with I.dans(T((-.35, .02, .085)) @ R(-math.pi/2+.25, 4, 'X')): coucou(I, 9, 1.1, False)
    for i in range(14): x, y, r = -.02+.085*(i % 6)+u(I, .01), .15-.11*(i//6), I.r.uniform(.018, .042); m = int(r*500); I.tour([(r, .001), (r, .008), (.003, .008)], 16, ME, (x, y, 0), ton=nu(I, ('laiton', 'cuivre', 'fer')[i % 3])); [I.bloc((x+math.cos(a)*r*1.06, y+math.sin(a)*r*1.06, .0045), (r*.22, r*.2, .007), ME, .001, (0, 0, a), ton=nu(I, ('laiton', 'cuivre', 'fer')[i % 3])) for a in [q/10*tau for q in range(10)]]
    [pose(I, oiseau, .45+.09*i, -.12, .001, c, CRM, 'souci', .4, rz=u(I, .8)) for i, c in enumerate(('miel', 'miel', RGE))]; pose(I, D.pinceaux, .6, .18, .001, 5); pose(I, O.lampe, -.6, .2, .001) if l > 1.3 else None; [I.tube([(-.05+.03*i, -.22, .006), (-.04+.03*i, -.1, .006)], .004, ME, nu(I, 'fer'), 5) for i in range(5)]
import objets3 as O3
def compte_heures(I, k=0, s=1.0, ouvert=True):
    """il compte les heures : des bâtons à encoches, des bougies marquées, un sablier sur sa console"""
    q = k % 4
    if q == 0: pose(I, O3.planche_heures, 0, 0, -.2, 2)
    elif q == 2:
        I.bloc((0, -.085, -.22), (.2, .16, .03), B, .011, ton=nu(I, '#6f5238')); I.poutre((0, -.02, -.36), (0, -.13, -.235), .034, .034, B, .009, ton=nu(I, '#6f5238')); pose(I, O3.sablier, 0, -.09, -.204, .26)
    else: pose(I, O3.batons, 0, 0, -.08, .24, .46)
def etabli_heures(I):
    """l'établi : le moule à bougies, le couteau, les encoches en cours, le bol de sable"""
    pose(I, O3.bougie_heures, -.5, .1, 0, .3); pose(I, O3.bougie_heures, -.3, .15, 0, .2); pose(I, O3.sablier, .5, .1, 0, .27); pose(I, O.bol, .2, .08, 0, .1, .06, 'gres', None, '#cbb07a'); [I.rond((x, -.12, .035), (x+.24, -.1, .035), .033, .032, 12, CI, ton=nu(I, '#d8c08a')) for x in (-.45,)]; pose(I, O.couteau, -.05, -.14, 0, rz=1.3); [I.tube([(.1+.05*i, -.2, .012), (.14+.05*i, .0-.02*i, .012)], .009, B, nu(I, '#a98a62'), 6) for i in range(5)]; pose(I, O3.corne, .42, -.16, 0)
def salle(b, I):
    S, A, X, Y, H = debut(b, I, 'voisin', 1.3, [(.0, -.6), (.3, 1.0), (-1.0, 1.35)]); r = I.r
    coque(S, ('planches', '#94704c'), '#33261c', '#a65a48', {'v':'#4d7566', 'g':'#a65a48', 'd':'#4d7566', 'a':'#a65a48'}, '#3a2a28', .85, '#4a3426', '#a07a4c', (-1.2, 1.2), .9, 2, .16, solives=('#5f4432', '#5f4432', SAPIN, '#5f4432', RGE))
    frises(S, 'avgd', .85, lambda I, L: D.filet(I, L, 0, .035, CRM)); frises(S, 'avgd', .45, suite((D.losange(.1, .16, MOUT), D.rond(0, 0, .022, CRM, 8)), .2)); frises(S, 'avgd', 2.32, suite((D.tr(oeil(.1), 0, 0), D.oiseau(.055, MOUT, CRM), D.tr(oeil(.08, BLE), 0, 0), D.tr(D.oiseau(.055, CRM, MOUT), 0, 0, 0, 1, -1)), .28))
    S.contre('g', .1, cheminee_u, 1.6, .8, H, 1.5, H-.06, .72, '#dac7a4', '#33261c', n='#cheminee'); S.monte(-X+1.15, .1, .8, 28, (1, .5, .2))
    # LE MUR DES COUCOUS, au fond, entre les fenêtres ; la grande horloge ; l'établi dessous
    with I.obj('planche des coucous'): pass
    pos = [('v', -.72, 1.95), ('v', -.36, 1.5), ('v', 0, 2.0), ('v', .36, 1.55), ('v', .72, 1.95), ('v', 0, 1.42)]
    for i, (n_, t, z) in enumerate(pos): mural(S, n_, t, z, compte_heures, i, .92+.12*(i % 3))
    S.occ.append(('v', -.95, .95, .88, 2.4)); S.contre('v', 0, O.table_u, 1.6, .66, .82, 1.55, .62, .78, centre=True, n='etabli d horloger'); S(etabli_heures, 0, Y-.36, .792, 0); S.sol(O.tabouret_u, .1, Y-.98, 0, .36, .36, .5, nom='tabouret'); S.monte(0, Y-.9, 1.7, 11, W_)
    S.contre('d', -.82, O3.clepsydre, .6, .4, 1.8); S.sol(O3.perchoir, 2.55, -1.75, 0, .5, .4, 1.4, nom='perchoir du coq'); S.contre('v', X-.7, lit_u, 1.15, 2.05, 1.1, 1.05, 1.95, (SAPIN, CRM, RGE), centre=True, n='lit', ok=('escalier', 'poteau'))
    # son poste : la fenêtre sur la rue, la longue-vue coudée, le carnet, la chaise usée
    S.contre('a', -1.85, O.table_u, 1.05, .5, .78, 1.0, .46, .74, centre=True, n='table du guet'); S(O3.sablier, -1.72, -Y+.24, .75, 0, .22); S(O.pain, -1.95, -Y+.34, .75, 30, .18, .05); S(O3.corne, -2.2, -Y+.28, .75, 0); S(O.chope, -1.52, -Y+.42, .75, 0, 'creme', RGE, .036, .07); S.sol(O.chaise_u, -1.75, -Y+.98, 180, .46, .46, .95, nom='chaise'); S.sol(fauteuil_u, -.75, .45, -60, .85, .85, 1.3, RGE, CRM, nom='fauteuil') if False else None
    # les chats d'Odette, venus dîner
    for n_, x, y, a, ps, k in (('caramel', .55, .15, 200, 'assis', .95), ('grisette', .15, .45, 240, 'debout', .95), ('biscotte', .9, .5, 160, 'couche', .95)): S(le, x, y, .02, a, n_, ps, k, 'laiton')
    I_ = [(.45, -.2), (.72, -.12), (.2, .08)]; [S(O.bol, x, y, .02, 0, .07, .04, CRM, RGE, '#c9a58a') for x, y in I_]
    n0 = 10
    for t, z in ((('d', 1.15), 1.6), (('d', .75), 1.95), (('g', 1.45), 1.6), (('g', 1.9), 1.9), (('g', -1.2), 1.75), (('a', .15), 1.6), (('a', .5), 1.95), (('d', -2.0), 1.6), (('d', -2.4), 1.95), (('a', -2.45), 1.8), (('g', 2.4), 1.55), (('d', -1.6), 1.9), (('g', -2.75), 1.7)): S.place([t], (z, 1.55, 1.75, 1.95), compte_heures, .3, .5, .3, n0, .9+.1*(n0 % 4), n0 % 3 != 0); n0 += 1
    menage_u(S, 'd', -2.62); S.rideaux((CRM, SAPIN)); PT = [(O3.bougie_heures, .1, .24), (O3.gourde, .11), (O.chope, .08, 'creme', RGE, .036, .07), (O.pot_plante, .13, .07, .1, 'terre', 'feuille', 'rouge_'), (O.bougie, .07, .12, .02), (O3.sablier, .08, .2), (O.assiette, .13, .11, 'creme', 'emvert'), (O.pot, .09, .07, .16, 'gres', 'embleu'), (O3.bete_bois, .1, 1.1, 2), (O.miche, .11, .09)]
    S.bords(('livres', 'boites', 'gres', 'assiettes', 'vides'), PT, ('vaisselier', 'armoire', 'etagere'), ('commode', 'coffre', 'banc'), motif=D.tr(D.oiseau(.1, MOUT, RGE), 0, 0), cols=(RGE, SAPIN, CRM)); S.comble(('livres', 'boites', 'gres', 'vides', 'assiettes'), maxi=34); S.milieu([(gueridon_u, .76, .76, .95, (CRM, RGE)), (O.tabouret_u, .36, .36, .48), (O.panier, .45, .45, .4, .19, .24, True, 'miel'), (O.tonneau, .5, .5, .7, .21, .58, 'gris'), (O3.souche, .46, .46, .46), (O3.sac_avoine, .46, .46, .52), (O3.tas_baluchons, 1.0, .6, .75), (O.tabouret_u, .36, .36, .48)], .32); S.coins([(O.sabots, .3, .3, .12), (O.panier, .4, .4, .3, .17, .2, True, 'racine'), (O.tas_buches, .6, .42, .4, .55, .36), (O3.outils_appuyes, .8, .35, 1.6), (O3.souche, .46, .46, .46), (O.tonneau, .5, .5, .7, .2, .55, 'miel'), (O.panier, .4, .4, .3, .17, .2, True, 'miel')])
    S.pend([(O.bouquet_pendu, .36, 'thym', .3), (ail, .4, 6), (panier_pendu, .4), (O.bouquet_pendu, .34, 'lavande', .28), (ail, .34, 5), (panier_pendu, .4, .13, .12, 'racine')], 12); S(tapis_u, .35, .35, .004, 0, 1.0, 1.5, (RGE, CRM, SAPIN, MOUT)); S(tapis_u, 1.3, -2.3, .004, 0, .75, .95, (SAPIN, CRM, RGE, MOUT)); lampes(S, ((-1.2, -1.75, 20), (1.2, -.9, 24), (-.9, 1.55, 20), (1.6, 1.3, 16)), .085, .28); S.jour(7); return rends(S, A)
def oeil(r, c=SAPIN): return [([(-r, 0), (-r*.5, r*.42), (0, r*.55), (r*.5, r*.42), (r, 0), (r*.5, -r*.42), (0, -r*.55), (-r*.5, -r*.42)], CRM)]+D.rond(0, 0, r*.38, c, 12)+D.rond(0, 0, r*.17, 'noir', 9)
def reveil(I): I.rond((0, .03, .07), (0, -.03, .07), .06, .06, 18, ME, ton=nu(I, 'cuivre')); I.rond((0, -.031, .07), (0, -.035, .07), .05, .05, 18, EM, ton=C[CRM]); [I.boule((s*.035, 0, .135), (.022, .018, .018), ME, 1, ton=C['laiton']) or I.tube([(s*.03, 0, .02), (s*.045, 0, 0)], .007, ME, nu(I, 'fer'), 5) for s in (-1, 1)]; [I.tube([(0, -.038, .07), (math.sin(a)*L, -.038, .07+math.cos(a)*L)], .0026, MA, C['noir'], 4) for a, L in ((.8, .035), (4.2, .025))]
