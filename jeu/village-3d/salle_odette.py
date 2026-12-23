"""Odette Ronron, la grand-mère aux sept chats. Elle ne dort presque jamais, sait tout, note tout. Un cocon où chaque chose a son napperon, et chaque chat son coin.
Sa passion : le tricot (elle a tricoté des housses jusqu'aux pieds des chaises) ; et ses carnets, un par saison, où elle écrit ce qu'elle voit par la fenêtre."""
from vie import *
from chats import chat
ROSE, PRUNE, EAU = '#c98f86', '#6b4560', '#8fb0a2'
def patte(r=.05, c=PRUNE, six=False): return D.rond(0, -.2*r, .55*r, c, 12)+sum((D.rond(math.cos(a)*r, math.sin(a)*r*.95, .24*r, c, 8) for a in ([.35+.485*i for i in range(6)] if six else [.45+.75*i for i in range(4)])), [])
def napperon(I, r=.16, c='creme'):
    n = 48; I.nappe(lambda a, b: (math.cos(a*tau)*r*b*(1+.09*abs(math.sin(a*tau*6))*(b > .9)), math.sin(a*tau)*r*b*(1+.09*abs(math.sin(a*tau*6))*(b > .9)), .003), n, 6, TI, lambda a, b: mel(c, ROSE, .45) if int(b*6) == 3 or (int(b*6) == 5 and int(a*n) % 4 == 0) else C[c])
def panier_chat(I, r=.24, c=ROSE):
    """un lit de chat : l'osier, le coussin tricoté"""
    I.tour([(r*.8, .001), (r*.98, .03), (r*1.02, .14), (r*.93, .15), (r*.86, .05), (.003, .04)], 26, OS, ton=nu(I, ('miel', 'racine')[I.r.randint(0, 1)])); I.nappe(lambda a, b: (math.cos(a*tau)*r*.86*b, math.sin(a*tau)*r*.86*b, .07+.03*math.sin(b*2.6)), 28, 7, TI, lambda a, b: mel(c, 'creme', .5) if (int(a*28)+int(b*7)) % 4 == 0 else C[c])
def gamelles(I, n=7):
    """sept gamelles en rang, un nom sur chacune, sur leur tapis tricoté"""
    l = n*.17+.06; I.nappe(lambda a, b: ((a-.5)*l, (b-.5)*.26, .006), 40, 8, TI, lambda a, b: C[PRUNE] if min(b, 1-b) < .13 or (int(a*40) % 6 == 0) else C['creme'])
    for i in range(n): x = (i-(n-1)/2)*.17; c = (ROSE, EAU, 'creme', 'embleu', 'souci', PRUNE, 'emvert')[i % 7]; I.tour([(.048, .008), (.066, .012), (.058, .045), (.05, .046), (.04, .022), (.003, .02)], 16, EM, (x, .0, 0), ton=nu(I, c)); I.tour([(.042, 0), (.003, .004)], 12, LI if i % 3 else MA, (x, 0, .032), ton=C['creme'] if i % 3 else nu(I, 'racine')); I.bloc((x, -.062, .028), (.05, .003, .014), PA, .001, (.2, 0, 0), ton=C['papier'])
def canne(I):
    """la canne aux sept chats, offerte par Mélusine : un pommeau en tête de chat, sept petites bagues"""
    I.tube([(0, -.22, .001), (.0, -.12, .5), (0, -.05, .98)], [.012, .014, .017], B, nu(I, 'sombre'), 9, 2); [I.tour([(.018, 0), (.023, .008), (.018, .018)], 10, ME, (0, -.2+.017*i*1.05, .3+.085*i), ton=nu(I, ('laiton', 'cuivre')[i % 2])) for i in range(7)]; I.boule((0, -.045, 1.02), (.036, .034, .032), ME, 2, ton=C['laiton']); [I.rond((s*.02, -.045, 1.04), (s*.026, -.045, 1.07), .011, .001, 5, ME, ton=C['laiton']) for s in (-1, 1)]
def arbre_a_chats(I, h=1.9):
    """l'arbre à chats : un vrai tronc avec ses branches, des plateaux tricotés, une cabane, un hamac"""
    I.bloc((0, 0, .03), (.75, .6, .06), B, .02, ton=nu(I, 'chene')); I.tube([(0, .03, .05), (.03, .02, h*.4), (-.03, .03, h*.8), (0, .03, h)], [.1, .085, .07, .05], B, nu(I, 'gris'), 12, 3); [I.tube([(math.cos(i*1.1)*.1, .03+math.sin(i*1.1)*.1, .3+.02*i) for i in range(18)], .013, TI, nu(I, 'lin_'), 6, 2)]
    for x, y, z, r_, c in ((-.27, -.05, .62, .2, ROSE), (.28, -.02, 1.02, .19, EAU), (-.22, 0, 1.42, .19, PRUNE), (.05, .0, h+.02, .2, 'creme')): I.tube([(x*.1, .02, z-.14), (x*.7, y, z-.03)], [.045, .035], B, nu(I, 'gris'), 9, 2) if z < h else None; I.rond((x, y, z-.02), (x, y, z+.02), r_, r_, 22, B, ton=nu(I, 'clair')); I.nappe(lambda a, b: (x+math.cos(a*tau)*r_*.93*b, y+math.sin(a*tau)*r_*.93*b, z+.024+.012*math.sin(b*2.8)), 24, 5, TI, lambda a, b: mel(c, 'creme', .4) if int(b*5) % 2 else C[c])
    [I.tube([(.3, -.2, .98), (.3, -.22, .78)], .003, TI, C['rouge_'], 4), I.boule((.3, -.22, .75), .032, TI, 2, .05, ton=C['rouge_'])]
def tricot_geant(I, l=1.1, L=1.75, cols=(ROSE, 'creme', PRUNE, EAU)):
    """la couverture en cours, qui descend du fauteuil jusqu'au milieu de la pièce"""
    I.nappe(lambda a, b: ((a-.5)*l*(1+.03*ns(b*4)), (b-.5)*L, .012+.012*abs(ns(a*4, b*6))), 26, 60, TI, lambda a, b: mel(cols[int(b*12) % 4], 'creme', .22*((int(a*26)+int(b*60)) % 2)))
def carnets(I, l=1.0, n=26):
    """ses carnets, un par saison, tous étiquetés, rubans qui dépassent"""
    x = -l/2
    for i in range(n):
        e = I.r.uniform(.022, .042)
        if x+e > l/2: break
        h = I.r.choice((.2, .22, .24)); c = nu(I, (ROSE, PRUNE, EAU, 'kraft', '#7a5a4a', 'marine')[i % 6], .85, 1.1); I.bloc((x+e/2, -.09, h/2+.001), (e-.003, .16, h), PA, .004, ton=c); I.bloc((x+e/2, -.171, h*.62), (e*.7, .002, .045), PA, .0005, ton=C['papier']); I.tube([(x+e/2, -.165, .01), (x+e/2+u(I, .01), -.18, -.05)], .0025, TI, C[('rouge_', 'embleu', 'souci')[i % 3]], 4) if i % 3 == 0 else None; x += e
def observatoire(I):
    """son poste d'observation, sous la fenêtre : la longue-vue, le carnet ouvert, la tasse"""
    [I.tube([(0, 0, .16), (math.cos(a)*.07, math.sin(a)*.07, .001)], .006, ME, nu(I, 'laiton'), 6) for a in (.5, 2.6, 4.7)]; I.rond((0, .1, .13), (0, -.02, .165), .02, .024, 14, ME, ton=nu(I, 'cuivre')); I.rond((0, -.02, .165), (0, -.13, .2), .026, .032, 14, ME, ton=nu(I, 'laiton'))
def salle(b, I):
    A, = pieces_de(b, I, 'odette'); S = Vie(I, b, A); r = I.r; X, Y, H = S.X, S.Y, S.H; A.b = [q for q in A.b if q[3] != 'atre']; A.zones = [rect(-2.4, -.7, -Y, -Y+1.2)]; A.cibles = [(-1.5, -Y+.8), (1.6, .1), (-.4, .6), (-2.0, .5), (1.2, -1.9)]
    coque(S, ('dalles', '#a59a92', .55), '#5b3c4c', '#dcb9ab', {'v':'#a9bfb3', 'a':'#e2d3c0'}, PRUNE, .9, '#7a4a38', '#d2b08c', (-1.25, 1.35), 1.0, 2, .17)
    frises(S, 'avgd', .9, lambda I, L: D.filet(I, L, 0, .04, 'creme')); frises(S, 'avgd', .5, suite((patte(.075, '#e2c6bd'), D.tr(patte(.075, '#e2c6bd'), 0, .1), D.rond(0, .05, .02, ROSE, 8)), .28)); frises(S, 'avgd', 2.28, suite((D.tr(D.chat_dessin(), 0, 0, 0, .42) if hasattr(D, 'chat_dessin') else D.tr(V_.chat_dessin(), 0, 0, 0, .36), D.coeur(.06, PRUNE), patte(.07, PRUNE), D.tr(D.fleur(.06, ROSE, 'souci', 7), 0, 0)), .42))
    # la cheminée, le fauteuil de Moustache, le sien, la couverture en cours
    S.contre('d', .1, cheminee_u, 1.8, .85, H, 1.7, H-.06, .74, '#efe3d2', '#7a4a38', n='#cheminee'); S.monte(X-1.2, .1, .8, 30, (1, .58, .26))
    S.sol(fauteuil_u, .95, 1.35, -48, .85, .85, 1.3, PRUNE, ROSE, nom='fauteuil'); S(chat, .95, 1.33, .5, -50, 'couche', '#8b8c8f', '#ded8cf', '#55565a', '#c9a93f', 1.35, None, True); S.sol(fauteuil_u, 1.0, -1.0, -132, .85, .85, 1.3, EAU, 'creme', nom='fauteuil'); S(tricot_geant, .25, -.05, .006, 78, 1.05, 1.6); S(O.panier, .35, -1.35, .003, 0, .2, .22, True, 'miel')
    import mobilier_couture as K
    with I.dans(T((.35, -1.35, .22))), I.obj('pelotes'): [K.pelote(I, .06, (ROSE, PRUNE, EAU, 'creme', 'souci')[i % 5]) if False else pose(I, K.pelote, math.cos(i*2.4)*.11*math.sqrt(i/8), math.sin(i*2.4)*.11*math.sqrt(i/8), .03+.05*(1-i/8), .06, (ROSE, PRUNE, EAU, 'creme', 'souci')[i % 5]) for i in range(9)]
    A.bloque(rect(.12, .58, -1.58, -1.12), 0, .3, 'panier'); S(chat, -.35, .45, .02, 120, 'etire', '#c9793a', '#f0dcc0', '#94501f', '#6f9a4a', 1.2); S(K.pelote, -.72, .15, .06, 0, .055, 'rouge_')
    # le lit clos au fond à gauche, l'arbre à chats, l'armoire
    S.contre('v', -2.35, lit_u, 1.3, 2.05, 1.2, 1.2, 1.95, (ROSE, 'creme', PRUNE), centre=True, n='lit'); S(chat, -2.35, Y-1.35, .6, 30, 'boule', '#3b3836', '#3b3836', None, '#d8b84a', 1.25); S.contre('v', -1.28, commode_u, .62, .46, .66, .58, .62, .42, '#8a5a44'); S(napperon, -1.28, Y-.25, .648, 0, .17); S(O.lampe, -1.28, Y-.25, .652, 0); S.monte(-1.3, Y-.55, 1.2, 8)
    S.contre('v', .1, arbre_a_chats, .95, .75, 2.3, centre=True, n='arbre a chats'); S(chat, .37, Y-.42, 1.05, 160, 'assis', '#efe6d8', '#f7f0e4', None, '#6fa0c0', 1.1, 'rouge_'); S(chat, -.12, Y-.4, 1.445, 200, 'boule', '#d8b98a', '#efe0c4', '#b08a52', '#8fae3f', 1.1)
    # le poste d'observation à la fenêtre de devant : la longue-vue, le carnet ouvert
    S.contre('a', 1.55, O.table_u, 1.15, .62, .82, 1.1, .58, .78, centre=True, n='table d observation'); S(observatoire, 1.85, -Y+.3, .79, 180); S(O.livre_ouvert, 1.45, -Y+.36, .79, 180, .34, .24, 'papier', O.lignes); S(O.plume, 1.22, -Y+.4, .79, 30); S(O.encrier, 1.15, -Y+.25, .79, 0); S(O.chope, 1.68, -Y+.5, .79, 200, 'creme', EAU, .036, .07); S.sol(O.chaise_u, 1.5, -Y+1.05, 180, .46, .46, .95, nom='chaise')
    S.acc('a', .35, 1.95, planche_pleine, .01, .2, .3, .5, .2, ('vides',)) if False else None
    for z in (1.25, 1.62, 1.99): console(S, 'g', -1.9, -.45, z, .22, '#7a4a38'); S(carnets, -X+.03, -1.17, z+.003, 90, 1.38, 40)
    S.occ.append(('g', -1.95, -.4, 1.0, 2.3)); S.contre('g', -1.17, O.coffre, 1.3, .52, .52, 1.25, .48, .46, False, '#8a5a44', centre=True); S(napperon, -X+.3, -1.4, .5, 0, .18); S(chat, -X+.3, -1.4, .505, 70, 'assis', '#a5a19b', '#eee8dd', '#77736d', '#9ab04a', 1.1, 'embleu'); S(O.pile_livres, -X+.28, -.85, .5, 80, 4, PRUNE)
    # la cuisine : l'évier, le vaisselier aux tasses, les sept gamelles, la canne près de la porte
    S.contre('g', .55, evier_u, 1.05, .6, .95, 1.0, .56, .84); S.contre('d', -1.85, vaisselier_u, 1.35, .5, 2.25, 1.3, 2.1, .44, '#8a5a44', (('assiettes', 'bols', 'chopes'), ('chopes', 'assiettes'), ('gres', 'cruches', 'bols'))); S.contre('d', 2.2, etageres_u if False else armoire_u, 1.1, .54, 2.15, 1.05, 1.95, .5, EAU, D.tr(V_.chat_dessin(), 0, 0, 0, .5))
    S(gamelles, -.35, -Y+.24, .003, 180); A.bloque(rect(-.62, .3, -Y, -Y+.4), 0, .1, 'gamelles') if False else None; S.occ.append(('a', -.95, .28, 0, .4)); S(chat, -.62, -Y+.62, .003, 185, 'debout', '#6e4a33', '#c9a27c', None, '#c9a93f', 1.15); S(canne, -.62, -Y+.05, .003, 180) if False else S(canne, -2.42, -Y+.06, .003, 180); S.acc('a', -.35, 1.75, pateres_u, .8, 1.0, .1, 3)
    for x, y, c in ((-1.22, 2.15, EAU),): S.sol(panier_chat, x, y, 0, .5, .5, .16, .22, c, nom='panier de chat')
    S.rideaux(('#f0e4d4', ROSE)); PT = [(napperon, .13, .12), (O.cruche, .1, .07, .18, 'creme', 'feuillef'), (O.theiere, .14, 'laiton', .08), (O.pot_plante, .13, .07, .1, 'terre', 'feuille', 'rouge_'), (K.pelote, .07, .055, ROSE) if False else (O.livre_couche, .14, .2, .15, .03, 'rouge'), (O.chope, .08, 'creme', EAU, .036, .07), (O.bougie, .07, .12, .018), (K.tricot, .28), (O.pile_bols, .1, 3, .06)]
    S.bords(('livres', 'gres', 'bobines', 'boites', 'chopes', 'plantes', 'vides'), PT, ('etagere', 'vaisselier'), ('coffre', 'commode', 'banc', 'table'), '#8a5a44', cols=(ROSE, EAU, PRUNE)); S.garnir([(cadre_u, .5, .22, .22, (1.4, 1.75)), (planche_pleine, .75, .24, .36, (1.35, 1.6), .75, .2, ('livres', 'chopes', 'plantes', 'gres')), (O.assiette_murale, .4, .2, .2, (1.5, 1.9), .16, 'lapin'), (O.assiette_murale, .34, .17, .17, (1.6, 1.9), .13, 'fleur')], maxi=22)
    S.pend([(O.bouquet_pendu, .4, 'thym', .34), (O.bouquet_pendu, .4, 'sauge', .34), (ail, .6, 8), (panier_pendu, .5, .14, .12), (O.casserole, .4, .11)], 13); menage_u(S, 'a', 2.32); S.coins([(O.panier, .42, .42, .3, .18, .22, True, 'racine'), (O.sabots, .3, .3, .12), (D.caisse_bocaux, .56, .36, .3, 4, 2, .055, .17), (O.seau, .34, .34, .3, .13, .24, True)])
    S(tapis_u, -1.55, -1.75, .004, 0, .9, 1.35, (PRUNE, 'creme', ROSE, EAU)); S(tapis_u, -2.3, .35 if False else .1, .004, 90, .7, 1.1, (EAU, 'creme', PRUNE, ROSE)); S.lampe(-.4, -.9, H-.29, 30); S.lampe(-1.5, 1.35, H-.55, 22, .3, .09); S.lampe(1.6, 1.9, H-.29, 18, .3, .09); S.monte(1.6, -2.3, 2.1, 12); S.monte(-2.4, -1.6, 2.1, 12); S.fini(); return [(p, e*.75, c) for p, e, c in S.lum], [A]
