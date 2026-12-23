"""La halle du marché. C'est jour de marché tous les jours : sept étals, sept toiles, chacun crie plus fort que son voisin.
Au milieu, l'étal de Fortuné, le marchand : il vend de tout, surtout des choses dont personne n'a besoin. Sa passion : le marchandage. Il a un prix pour chacun, et un sourire pour chaque prix."""
from vie import *
import interieurs as N
from salle_basile import citrouille, carotte, chou, aubergine, poireau
from salle_boulangerie import miche_u, patisserie
from salle_ferme import fromage_coupe, grelot
from salle_eglise import bouquet_e
from salle_tim import cerf_volant
RG, BL, VR, JN, CR, VL = '#b5453c', '#4f7f9f', '#5f8a5a', '#e0ab45', '#f1e6cf', '#7a5a86'
def etal(I, l=2.0, p=.8, c1=RG, c2=CR, h=.86, H=2.25, gradin=True):
    """un étal : des tréteaux, des planches, une vieille toile de lin sur quatre perches de travers"""
    q = O.unique(I, 'etal', t=('#cdbb95', '#b9a47e', '#d8c9a8', '#a8916c'), n=(3, 4), d=(0, 1, 2)); n = q['n']; [I.bloc((u(I, .02), -p/2+p*(i+.5)/n, h-.03+u(I, .004)), (l, p/n-.006, .045), B, .012, ton=nu(I, ('#8f6d49', '#7a5a3d', '#9b7b55')[(i+q['d']) % 3])) for i in range(n)]; [I.poutre((sx*l*.4+u(I, .02), sy*p*.44, 0), (sx*l*.4, sy*p*.2, h-.05), .06, .06, B, .014, ton=nu(I, '#7a5a3d')) for sx in (-1, 1) for sy in (-1, 1)]; [I.bloc((sx*l*.4, 0, h*.42), (.05, p*.7, .05), B, .012, ton=nu(I, '#6a4d35')) for sx in (-1, 1)]
    I.nappe(lambda a, b: ((a-.5)*l*.86+.03, -p/2-.014-.012*math.sin(a*l*13), h-.0-(.3+.05*math.sin(a*7+q['d']))*b), int(l*14), 6, TI, nu(I, q['t'])); None if not gradin else I.bloc((0, p*.27, h+.09), (l*.94, p*.36, .16), B, .012, ton=nu(I, '#8f6d49'))
    for sx in (-1, 1): [O.poutre_tordue(I, (sx*l*.49, sy*p*.5, 0), (sx*l*.49+u(I, .04), sy*p*.5, H-.0 if sy > 0 else H-.32), .055, .055, '#7a5a3d', 1, 6, False) for sy in (-1, 1)]
    [O.poutre_tordue(I, (-l*.52, y, z), (l*.52, y, z+u(I, .03)), .05, .05, '#7a5a3d', 1, 6, False) for y, z in ((p*.5, H-.02), (-p*.5, H-.34))]; f = I.r.uniform(0, 9); rap = [(I.r.uniform(.1, .85), I.r.uniform(.15, .75), I.r.uniform(.07, .12), I.r.uniform(.12, .2)) for _ in range(3)]
    I.nappe(lambda a, b: ((a-.5)*l*1.12, p*.55-(p*1.32)*b, H+.03-.4*b-(.07+.03*math.sin(a*9+f))*math.sin(b*math.pi)+.012*ns(a*6, b*6)-(.1*abs(ns(a*4+f, 1)) if b > .97 else 0)), int(l*14), 16, TI, lambda a, b: nu(I, '#9c8560', .95, 1.03) if any(abs(a-x) < w and abs(b-y) < h_ for x, y, w, h_ in rap[:1+q['d']]) else nu(I, q['t'], .95, 1.03))
def cagette(I, l=.42, p=.3, quoi='pommes', c='miel'):
    [I.bloc((0, s*p/2, .06+.05*0), (l, .014, .1), B, .003, ton=nu(I, c)) for s in (-1, 1)]; [I.bloc((s*l/2, 0, .06), (.014, p, .1), B, .003, ton=nu(I, c)) for s in (-1, 1)]; I.bloc((0, 0, .015), (l, p, .012), B, .002, ton=nu(I, c)); r = I.r
    cols = {'pommes':('#b8392f', '#c94a3a', '#d9b04a'), 'tomates':('#c93a2c', '#d9503a', '#c93a2c'), 'poires':('#a9b04a', '#c9b85a', '#9aa03f'), 'poires':('#e08a2f', '#d97a2a', '#e59a3f'), 'prunes':('#6a4a7a', '#5a3f6a', '#7f5a8a'), 'oignons':('#c98a4a', '#e0c9a0', '#a5603a'), 'patates':('#b08a5a', '#a07a4a', '#c09a6a'), 'oeufs':('#efdcc0', '#d9b48f', '#f3ead8'), 'champignons':('#e9dcc0', '#c9a37a', '#efe6d2')}[quoi]; q = .032 if quoi != 'oeufs' else .026; nx, ny = int((l-.03)/(q*2)), int((p-.03)/(q*2))
    for e in range(2): [I.boule((-l/2+q+.02+(l-.04-2*q)*i/max(1, nx-1)*(1-e*.12)+e*.02+u(I, .004), -p/2+q+.02+(p-.04-2*q)*j/max(1, ny-1)*(1-e*.12)+e*.015, .05+q*.7+e*q*1.35), (q, q, q*(1.25 if quoi in ('poires', 'oeufs') else .95)), EM, 2, ton=nu(I, r.choice(cols))) for i in range(nx-e) for j in range(ny-e)]
def ardoise_prix(I, k=0): return
def ardoise_ancienne(I, k=0): I.bloc((0, 0, .11), (.13, .01, .09), B, .005, (-.2, 0, 0), ton=nu(I, 'miel')); I.bloc((0, -.006, .11), (.115, .004, .075), MA, .002, (-.2, 0, 0), ton=C['#2c3536']); [I.rond((-.03+.03*i, -.012, .11), (-.03+.03*i, -.0145, .11), .011, .011, 10, ME, ton=C['laiton']) for i in range(1+k % 3)]; I.tube([(0, 0, 0), (0, 0, .07)], .004, ME, C['fer'], 4)
def e_legumes(I): etal(I, 2.1, .85, VR); [pose(I, cagette, -.78+.5*i, -.2, .86, .44, .32, q) for i, q in enumerate(('tomates', 'oignons', 'patates', 'pommes'))]; [pose(I, f, x, .22, 1.03, *k) for f, x, *k in ((citrouille, -.75, .17), (chou, -.4, .13), (chou, -.12, .12, '#8a5a86'), (citrouille, .2, .13, '#c9693a'), (chou, .5, .13))]; [pose(I, poireau_c, .82, .1+.06*i, 1.03) for i in range(4)]; [pose(I, ardoise_prix, x, -.38, .86, k) for k, x in enumerate((-.55, .0, .5))]
def poireau_c(I):
    with I.dans(T((-.2, 0, .04)) @ R(math.pi/2, 4, 'Y')): poireau(I, .5, .026)
def e_pain(I): etal(I, 1.9, .8, '#c98a5a'); [pose(I, miche_u, -.75+.3*i, -.2+.02*(i % 2), .86, .11, i, rz=.4*i) for i in range(6)]; [pose(I, patisserie, -.75+.25*i, .2, 1.03, i % 5, .9) for i in range(7)]; [pose(I, ardoise_prix, x, -.36, .86, k) for k, x in enumerate((-.6, .3))]
def e_fromage(I): 
    etal(I, 1.7, .8, JN); cs = ('#e8c25a', '#d9883a', '#efe2c0', '#a5603a', '#c9b26a', '#e3a04a'); [I.tour([(r*.94, 0), (r, .012), (r, t-.012), (r*.94, t), (.003, t)], 20, EM, (x, y, z), ton=nu(I, c)) for x, y, z, r, t, c in ((-.6, .2, 1.03, .16, .1, cs[0]), (-.6, .2, 1.135, .13, .08, cs[3]), (-.2, .22, 1.03, .13, .12, cs[1]), (.15, .2, 1.03, .15, .09, cs[4]), (.15, .2, 1.125, .11, .07, cs[2]), (.55, .2, 1.03, .16, .11, cs[5]))]; pose(I, fromage_coupe, -.5, -.18, .87); pose(I, cagette, .05, -.18, .86, .4, .3, 'oeufs'); pose(I, O.pot, .42, -.18, .86, .07, .15, CR, BL); pose(I, O.pot, .6, -.15, .86, .07, .17, CR, RG); [pose(I, ardoise_prix, x, -.36, .86, k+1) for k, x in enumerate((-.25, .3))]
def e_fleurs(I): etal(I, 1.8, .8, '#c9788a'); [pose(I, bouquet_e, -.7+.28*i, -.2+.05*(i % 2), .86) for i in range(6)]; [pose(I, O.pot_plante, -.7+.35*i, .2, 1.03, .08, .1, 'terre', 'feuille', c) for i, c in enumerate(('rouge_', 'lavande', 'souci', 'camo', 'embleu'))]; [(O.seau(I, .001, .001, False) if False else None, pose(I, grand_seau, x, -.7, 0, k)) for k, x in enumerate((-.62, -.1, .45))]
def grand_seau(I, k=0): O.seau(I, .13, .26, True); [I.tube([(0, 0, .2), (x, y, z)], .005, MA, nu(I, 'feuillef'), 4) or V_.pose_dessin(I, D.tr((D.tulipe(.05, RG), D.fleur(.055, JN, 'brun'), D.lavande(.2, 'lavande', 'sauge'))[k % 3], 0, 0), 0, T((x, y-.02, z))) for x, y, z in [(u(I, .16), u(I, .1), .46+u(I, .1)) for _ in range(11)]]
def e_poisson(I): 
    etal(I, 1.7, .8, BL); I.bloc((0, -.15, .875), (1.55, .42, .03), MA, .01, ton=C['#cfe2e8']); [I.boule((u(I, .72), -.15+u(I, .18), .9), .02, VE, 1, ton=C['#dfeef2']) for _ in range(40)]; [pose(I, poisson_e, -.6+.2*i, -.15, .905, i, rz=.15*((i % 3)-1)) for i in range(7)]; pose(I, O.panier, -.5, .22, 1.03, .16, .12, False, 'miel'); [I.boule((-.5+u(I, .1), .22+u(I, .1), 1.13), (.04, .03, .02), EM, 1, ton=nu(I, '#4a4a5a')) for _ in range(16)]; [I.tube([(.1+.28*i, .22, 1.05), (.1+.28*i, .22, 1.3)], .006, B, C['miel'], 5) or [pose(I, poisson_e, .1+.28*i, .2, 1.12+.0*j, 1) for j in range(1)] for i in range(2)]
def poisson_e(I, k=0): c = ('#8fa6b0', '#c98a7a', '#7f98a5')[k % 3]; I.boule((0, 0, .02), (.032, .13, .024), EM, 2, ton=nu(I, c)); I.ajoute([(0, .12, .02), (-.04, .18, .022), (.04, .18, .022)], [[0, 1, 2], [2, 1, 0]], EM, nu(I, c)); I.boule((.02, -.09, .03), .007, EM, 1, ton=C['noir'])
def tapis_roule(I, L=1.2, r=.08, cs=(RG, CR, BL)): [I.rond((-L/2+L*i/14, 0, r), (-L/2+L*(i+1)/14, 0, r), r, r, 14, TI, ton=nu(I, cs[(i*5) % 3])) for i in range(14)]; [I.tube([(s*(L/2+.004), math.cos(t)*r*t/11, r+math.sin(t)*r*t/11) for t in [i*.7 for i in range(16)]], .006, TI, C[CR], 5) for s in (-1, 1)]
def fortune(I):
    """L'ÉTAL DE FORTUNÉ : la roulotte dépliée ; du plus utile (peu) au plus étrange (beaucoup)"""
    l = 3.1; I.bloc((0, .35, .72), (l, .95, .06), B, .02, ton=nu(I, VL)); [I.poutre((s*l*.42, .35, .2), (s*l*.42, .35, .7), .1, .7, B, .02, ton=nu(I, VL)) for s in (-1, 1)]
    from salle_ecurie import roue
    for s in (-1, 1):
        with I.dans(T((s*l*.33, -.16, .4))): roue(I, .39, JN, RG, 8)
    [I.bloc((s*l/2, .35, 1.6), (.07, .95, 1.75), B, .02, ton=nu(I, RG)) for s in (-1, 1)]; I.bloc((0, .8, 1.6), (l, .05, 1.75), B, .012, ton=nu(I, BL)); n = 18; I.nappe(lambda a, b: ((a-.5)*(l+.2), .9-1.15*b-.35*b*b*0, 2.5+.32*math.sin(b*2.4)-.1*b), n*2, 12, TI, lambda a, b: nu(I, (RG, JN, VL, CR)[int(a*n) % 4], .97, 1.03)); [I.nappe(lambda a, b, i=i: (-(l+.2)/2+(l+.2)*(i+a)/n, -.255, 2.62-.2*b*(math.sqrt(max(0, 1-(2*a-1)**2))*.9+.1)), 6, 3, TI, nu(I, (RG, JN, VL, CR)[(i+1) % 4])) for i in range(n)]
    [I.bloc((0, .62, z), (l-.12, .32, .035), B, .01, ton=nu(I, 'miel')) for z in (1.22, 1.68, 2.1)]; I.bloc((0, .02, .79), (l-.1, .34, .05), B, .012, ton=nu(I, 'miel')); I.nappe(lambda a, b: ((a-.5)*(l-.1), -.17-.01*math.sin(a*60), .81-.34*b), 60, 5, TI, lambda a, b: C[JN] if b > .85 else nu(I, VL)); V_.pose_dessin(I, sum((D.tr(D.etoile(.05, JN, 5), -1.2+.4*i, .62) for i in range(7)), []), -.19)
    # ce qu'il vend
    for i, x in enumerate((-1.3, -1.02, -.75, -.5)): I.rond((x, .58, 1.24), (x, .58, 1.52), .055, .055, 12, TI, ton=nu(I, (RG, BL, JN, VR)[i])); I.rond((x, .68, 1.24), (x, .68, 1.5), .05, .05, 12, TI, ton=nu(I, (VL, CR, '#c9788a', BL)[i]))
    pose(I, O.lampe, -.15, .6, 1.24); pose(I, O.sabliers if False else O.compas, .1, .58, 1.245, .18); [pose(I, O.flacon, .32+.1*i, .6+.05*(i % 2), 1.24, .032, .12+.03*(i % 3), c) for i, c in enumerate((RG, 'ambre', VR, BL, VL))]; pose(I, O.theiere, .98, .6, 1.24, 'cuivre', .085); pose(I, O.boite if hasattr(O, 'boite') else O.coffre, 1.28, .6, 1.24, .22, .16, .12) if not hasattr(O, 'boite') else None
    [pose(I, masque_b, -1.3+.33*i, .77, 1.86, i) for i in range(3)]; pose(I, O.pile_livres, -.28, .6, 1.7, 5); pose(I, M2.chapeau_paille, .05, .6, 1.7); [pose(I, chapeau_f, .38+.3*i, .6, 1.7, i) for i in range(2)]; pose(I, O.sphere, 1.1, .6, 1.7, .13) if True else None
    [pose(I, O.panier, x, .62, 2.12, .13, .11, True, q) for x, q in ((-1.25, 'miel'), (-.9, 'racine'))]; pose(I, O.coffre, -.35, .62, 2.12, .5, .28, .24, False, RG); pose(I, tapis_roule, .55, .62, 2.12, 1.0, .07); [pose(I, grelot_p, 1.2+.12*i, .6, 2.12, .05) for i in range(2)]
    [pose(I, chose, -1.35+.27*i, .02+.05*(i % 2), .82, i) for i in range(11)]; [I.tube([(s*l*.44, -.2, 2.5), (s*l*.44, -.2, 2.3)], .003, TI, C['lin_'], 3) or pose(I, O.lanterne, s*l*.44, -.2, 2.32, .24, .07, .02) for s in (-1, 1)]
    [I.bloc((l*.5+.32, .3+.12*i, .08+.15*(i % 2)), (.5, .4, .15), B, .012, ton=nu(I, ('chene', 'miel')[i % 2])) for i in range(2)]; [pose(I, tapis_debout, -l*.5-.18, .15+.2*i, 0, i) for i in range(3)]
def tapis_debout(I, k=0): h = 1.2+.12*k; I.tour([(.08, 0), (.095, .02), (.09, h*.5), (.095, h-.02), (.05, h), (.045, h-.03), (.003, h-.03)], 14, TI, ton=nu(I, ('#8a6a4a', '#a88f6c', '#7a4a3a')[k % 3]), irr=.03); [I.tube([(math.cos(a)*.096, math.sin(a)*.096, h*z) for a in [i/12*tau for i in range(12)]], .007, TI, nu(I, '#b9a47e'), 5, 0, True) for z in (.25, .75)]
def grelot_p(I, r=.05):
    with I.dans(T((0, 0, r*3.6))): grelot(I, r, 'laiton', 0, RG)
def masque_b(I, k=0): c = (JN, BL, RG)[k % 3]; I.nappe(lambda a, b: ((a-.5)*.2*math.sin(.35+b*2.4), -.05*math.sin(a*math.pi), .13-.26*b), 12, 12, B, nu(I, c)); V_.pose_dessin(I, D.rond(-.04, .03, .02, 'noir', 10)+D.rond(.04, .03, .02, 'noir', 10)+D.trait([(-.05, -.05), (0, -.08 if k % 2 else -.04), (.05, -.05)], .014, CR, 3)+D.trait([(-.065, .07), (-.02, .06)], .01, CR, 1)+D.trait([(.065, .07), (.02, .06)], .01, CR, 1), -.056)
def chapeau_f(I, k=0): c = ((VL, JN), ('#3f3a3c', RG))[k % 2]; I.tour([(.15, .01), (.155, .02), (.09, .03), (.085, .16 if k else .1), (.05, .17 if k else .13), (.003, .172 if k else .132)], 20, TI, ton=nu(I, c[0])); I.tube([(math.cos(a)*.091, math.sin(a)*.091, .045) for a in [i/18*tau for i in range(18)]], .009, TI, nu(I, c[1]), 6, 0, True)
def chose(I, k=0):
    """une trouvaille : on ne sait pas toujours à quoi ça sert"""
    k %= 11
    if k == 0: [I.tube([(math.cos(a)*.05, math.sin(a)*.05, .02+.018*i) for a in [q/14*tau for q in range(14)]], .008, ME, nu(I, 'laiton' if i % 2 else 'cuivre'), 5, 0, True) for i in range(4)]
    if k == 1: pose(I, O.lunettes, 0, 0, 0); pose(I, O.lunettes, .02, -.08, 0, rz=.4)
    if k == 2: pose(I, O.sphere, 0, 0, 0, .07) if False else I.boule((0, 0, .07), .055, VE, 3, ton=C['#b9c9e0']); I.tour([(.05, 0), (.055, .015), (.035, .03)], 14, B, ton=nu(I, 'sombre')) if k == 2 else None
    if k == 3: [I.boule((-.06+.03*i, u(I, .03), .015), .014, EM, 1, ton=nu(I, (RG, BL, JN, VR, VL)[i])) for i in range(5)]
    if k == 4: I.tube([(-.05, 0, .012), (.03, 0, .012)], .007, ME, nu(I, 'laiton'), 6); I.tube([(.05+math.cos(a)*.022, math.sin(a)*.022, .012) for a in [i/12*tau for i in range(12)]], .006, ME, nu(I, 'laiton'), 5, 0, True); [I.bloc((-.045+.02*i, -.018, .012), (.01, .025, .01), ME, .002, ton=C['laiton']) for i in range(2)]
    if k == 5: pose(I, O.boite_poids if False else O.des, 0, 0, 0)
    if k == 6: I.tour([(.04, 0), (.045, .01), (.012, .02), (.012, .07), (.05, .1), (.055, .16), (.05, .16), (.003, .1)], 16, ME, ton=nu(I, 'cuivre'))
    if k == 7: pose(I, D.miroir, 0, 0, .1, .07)
    if k == 8: [I.bloc((0, u(I, .01), .012+.02*i), (.12, .09, .018), PA, .002, (0, 0, u(I, .3)), ton=nu(I, (CR, RG, BL)[i % 3])) for i in range(4)]
    if k == 9: I.boule((0, 0, .06), (.04, .06, .055), B, 2, ton=nu(I, VR)); I.boule((0, -.06, .1), .03, B, 2, ton=nu(I, VR)); I.tour([(.03, 0), (.03, .012)], 12, B, ton=nu(I, JN)); [I.boule((s*.014, -.085, .108), .005, EM, 1, ton=C['noir']) for s in (-1, 1)]
    if k == 10: I.tour([(.035, 0), (.04, .06), (.03, .09), (.003, .1)], 14, ME, ton=nu(I, 'laiton')); I.tube([(0, 0, .1), (0, 0, .15)], .008, B, nu(I, 'chene'), 6)
def balance_halle(I): O.tonneau(I, .27, .66, 'clair'); pose(I, O.balance, 0, 0, .67, .5, .5, 'souci')
def salle(b, I):
    w, d = b['wi'], b['di']; H = 3.3; A = N.Piece(I, 'Halle du marche', rect(-w/2, w/2, -d/2, d/2), [], .06, H, [], 'halle'); S = Vie(I, b, A); S.noms = ''; r = I.r; X, Y = S.X, S.Y; A.zones = [rect(.45, 2.45, -Y, Y)]; A.cibles = [(1.45, -Y+.6), (1.45, 0), (1.45, Y-.6), (-3.2, .1), (4.2, .2)]
    for i in range(5):
        x = -b['w']/2+.4+(b['w']-.8)*i/4; [A.bloque(rect(x-.24, x+.24, s*(b['d']/2-.35)-.24, s*(b['d']/2-.35)+.24), 0, 3.3, 'pilier') for s in (-1, 1)]
    with I.obj('#sol'): 
        with I.dans(T((0, 0, .06))): salles.dalles(I, b['w']-.1, b['d']-.1, '#a89a84', .62)
    S.sol(fortune, -2.0, 2.55, 0, 3.9, 1.5, 2.8, nom='etal de Fortune', dy=.15); S.sol(e_legumes, -4.55, -2.75, 0, 2.3, 1.25, 2.3, nom='etal de Basile'); S.sol(e_pain, -1.45, -2.75, 0, 2.05, 1.2, 2.3, nom='etal de Gaspard'); S.sol(e_fromage, 4.1, -2.75, 0, 1.9, 1.2, 2.3, nom='etal de Perrine'); S.sol(e_poisson, 5.1, .45, -90, 1.85, 1.2, 2.3, nom='etal du poisson'); S.sol(e_fleurs, 4.0, 2.75, 180 if False else 0, 1.95, 1.3, 2.3, nom='etal d Iris'); S.sol(e_miel, -5.35, .35, 90, 1.75, 1.15, 2.3, nom='etal du miel')
    S.sol(balance_halle, -.35, -.35, 20, .62, .62, 1.3, nom='balance du marche'); [S.sol(O.tonneau, x, y, 0, .52, .52, .7, .23, .6, c, nom='tonneau') for x, y, c in ((-5.75, 2.9, 'chene'), (-5.25, 3.25, 'clair'), (5.75, 3.35, 'rouge'))]; [S.sol(cagette_sol, x, y, a, .62, .45, .5, q, nom='cagettes') for x, y, a, q in ((-3.1, -1.9 if False else -.55, 10, 'pommes'), (2.95, -.75, -12, 'poires'), (-5.7, -1.35, 0, 'prunes'), (5.75, -1.35, 0, 'poires'), (2.9, 1.5, 15, 'champignons'))]; [S.sol(O.banc_u, x, y, a, 1.25, .36, .5, 1.2, .45, nom='banc') for x, y, a in ((-3.3, .75, 0),)]
    for x, y, z in ((-4.4, .2, 3.05), (-1.6, .1, 3.05), (1.4, -1.6, 3.05), (1.4, 1.9, 3.05), (4.2, .3, 3.05)): S(O.lanterne, x, y, z, 0, .34, .1, .25); S.lum.append(((x, y, z-.72), 22, W_))
    with I.obj('fanions'): [D.fanions(I, (-X, y0, 3.2), (X, y1, 3.2), 34, .28, (RG, JN, BL, CR, VR, VL), .19, .22) for y0, y1 in ((-1.5, -1.2), (1.3, 1.0))]; D.guirlande(I, (-X, 0, 3.12), (X, 0, 3.12), .3)
    from salle_moulin import sac, sac_ouvert; from salle_tim import tresors
    S.milieu([(pyramide, 1.25, 1.0, 1.3), (sacs_epices, 1.3, .6, .6), (O.tonneau, .52, .52, .7, .23, .6, 'miel'), (O.tonneau, .5, .5, .7, .22, .6, 'gris'), (sac, .5, .45, .7, 1, .6), (cagette_sol, .62, .45, .4, 'tomates'), (cagette_sol, .62, .45, .4, 'oeufs'), (panier_plein_h, .55, .55, .5), (O.banc_u, 1.25, .4, .5, 1.2, .45), (brouette_h, 1.3, .65, .75), (plante_u, .5, .5, 1.3), (cagette_sol, .62, .45, .4, 'patates'), (sac_ouvert, .48, .48, .5, 0, '#c9a36a')], .34)
    S.pend([(panier_pendu, .5, .19, .17), (O.bouquet_pendu, .42, 'lavande', .36), (ailh, .55), (panier_pendu, .5, .16, .14), (O.bouquet_pendu, .42, 'thym', .36), (jambh, .6)], 16, 3.1, .5, 2.25)
    with I.obj('feuilles et paille'): [I.tube([(x, y, .072), (x+u(I, .1), y+u(I, .1), .076)], .0035, B, nu(I, '#dcb458', .75, 1.1), 4) for x, y in [(u(I, X-.2), u(I, Y-.2)) for _ in range(130)]]
    S.fini(); return [(p, e, c) for p, e, c in S.lum], [A]
def ailh(I, n=7): [I.boule((math.cos(i*2.1)*.035, math.sin(i*2.1)*.035, -.14-.045*i), (.027, .027, .025), TI, 2, ton=nu(I, 'creme')) for i in range(n)]; I.tube([(0, 0, 0), (0, 0, -.14-.045*n)], .006, TI, nu(I, 'lin_'), 5)
def jambh(I): I.tube([(0, 0, 0), (0, 0, -.2)], .005, TI, nu(I, 'lin_'), 4); I.tube([(0, 0, -.2), (0, 0, -.28), (.01, 0, -.4), (.02, 0, -.52)], [.02, .035, .085, .05], CU, nu(I, '#9a4a38'), 12, 3)
def cagette_sol(I, q='pommes'): pose(I, cagette, 0, 0, 0, .58, .4, q, 'chene'); pose(I, cagette, .02, .01, .16, .58, .4, q, 'miel', rz=.06)
def e_miel(I): 
    etal(I, 1.6, .75, '#d9a03a', CR); [I.tour([(.05, 0), (.055, .02), (.055, .1), (.045, .12)], 14, EM, (-.62+.16*i, -.18+.05*(i % 2), .86), ton=nu(I, '#a8794a')) or I.tour([(.052, .12), (.055, .135), (.003, .15)], 14, TI, (-.62+.16*i, -.18+.05*(i % 2), .86), ton=nu(I, (RG, CR, VR)[i % 3])) for i in range(9)]; [pose(I, O.bougie, -.6+.17*i, .2, 1.03, .1+.03*(i % 3), .022) for i in range(5)]; I.tour([(.12, 0), (.15, .06), (.15, .12), (.12, .2), (.06, .26), (.003, .28)], 18, B, (.5, .2, 1.03), ton=nu(I, 'jaune')); [I.tube([(.5+math.cos(a)*q, .2+math.sin(a)*q, 1.03+z) for a in [i/18*tau for i in range(18)]], .014, B, nu(I, 'jaune', .8, .95), 5, 0, True) for q, z in ((.14, .03), (.155, .09), (.14, .16), (.09, .23))]
def pyramide(I):
    """la pyramide du jour : des cageots en escalier, le plus beau tout en haut"""
    [I.bloc((0, 0, z), (l, p, .26), B, .015, ton=nu(I, c)) for z, l, p, c in ((.13, 1.2, .95, 'chene'), (.39, .82, .64, 'miel'), (.65, .44, .34, 'chene'))]; [pose(I, cagette, x, y, .26, .36, .15, q) for x, y, q in ((-.4, -.4, 'pommes'), (0, -.4, 'poires'), (.4, -.4, 'poires'), (-.4, .4, 'prunes'), (0, .4, 'tomates'), (.4, .4, 'oignons'))]; [pose(I, f, x, y, .52, *k) for f, x, y, *k in ((chou, -.3, 0, .1), (chou, .31, 0, .1, '#8a5a86'), (aubergine_c, -.12, -.25), (aubergine_c, .14, -.25))]; pose(I, citrouille, 0, 0, .78, .17)
def aubergine_c(I):
    with I.dans(T((-.12, 0, .06)) @ R(math.pi/2, 4, 'Y')): aubergine(I, .24, .05)
def sacs_epices(I):
    """les épices et les graines, en sacs ouverts, une montagne de couleur dans chacun"""
    for i, c in enumerate(('#d9952f', '#a8432f', '#8f9f4a', '#e3cf9a', '#6a4430')): x, y = -.48+.24*i, .1*(-1)**i; r = .125; I.nappe(lambda a, b: (x+math.cos(b*tau)*r*(.92+.2*math.sin(a*2.4)), y+math.sin(b*tau)*r*(.92+.2*math.sin(a*2.4)), .34*a), 8, 18, TI, nu(I, '#cdb48c')); I.tube([(x+math.cos(a)*r*1.1, y+math.sin(a)*r*1.1, .34) for a in [q/18*tau for q in range(18)]], .022, TI, nu(I, '#cdb48c'), 7, 0, True); I.tour([(r*1.05, .32), (r*.5, .43), (.003, .48)], 16, MA, (x, y, 0), ton=nu(I, c)); pose(I, ardoise_prix, x, y, .4, i)
def panier_plein_h(I): O.panier(I, .22, .24, True, 'miel'); [pose(I, miche_u, math.cos(i*2.1)*.09, math.sin(i*2.1)*.09, .2+.04*(i//3), .085, i, rz=i) for i in range(5)]
def brouette_h(I):
    from salle_grange import brouette
    brouette(I)
