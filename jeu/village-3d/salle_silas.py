"""Silas, l'homme du maire. Carré de partout : épaules, idées, moustache. Il fait ce qu'on lui dit, et le fait bien. Chaque outil a son contour peint au mur ; s'il en manque un, ça se voit.
Sa passion : les ponts. Il en construit des petits, au couteau, au fil et à la colle : de pierre, de corde, de bois. Un jour, il en fera un vrai, à lui."""
from vie import *
ARDO, BRIQ_, LAITO, SABL, FERC = '#4a5a68', '#9a4a38', '#c9a03c', '#dccdb0', '#7d868c'
def pierre_p(I, x, y, z, l, p, h, a=0): I.bloc((x, y, z), (l, p, h), P, min(l, h)*.16, (0, a, 0), ton=nu(I, ('#a59a8c', '#8f8a84', '#b5a894')[I.r.randint(0, 2)]))
def pont_pierre(I, L=1.3, n=3):
    """un pont de pierre à trois arches, taillé caillou par caillou"""
    w = L/n; r = w*.36; z0 = .02; H_ = r+.16; p = .2
    for i in range(n+1): x = -L/2+w*i; [pierre_p(I, x, 0, z0+.03+.05*j, w*.26, p+.02, .048) for j in range(int((H_-.1)/.05)) if j*.05 < H_-.12]
    for i in range(n): cx = -L/2+w*(i+.5); [pierre_p(I, cx+math.cos(t)*(r+.03), 0, z0+.03+math.sin(t)*(r+.03), .05, p, .058, -t) for t in [math.pi*(k+.5)/9 for k in range(9)]]
    [pierre_p(I, -L/2+L*(i+.5)/16, 0, z0+H_-.035, L/16-.004, p, .06) for i in range(16)]; [[pierre_p(I, -L/2+L*(i+.5)/16, s*(p/2-.015), z0+H_+.018, L/16-.012, .03, .045) for i in range(16)] for s in (-1, 1)]; I.nappe(lambda a, b: ((a-.5)*L*1.05, (b-.5)*.36, .012+.004*math.sin(a*22+b*4)), 30, 8, LI, C['#6fa0ac'])
def pont_corde(I, L=1.35, h=.42):
    """un pont de singe entre deux falaises de bois"""
    for s in (-1, 1): [I.bloc((s*(L/2+.02*q), 0, h*(q+.5)/3), (.2-.03*q, .26-.02*q, h/3+.01), B, .02, (0, 0, u(I, .2)), ton=nu(I, ('gris', 'brun', 'chene')[q])) for q in range(3)]; [I.rond((s*(L/2-.07), y, h), (s*(L/2-.07), y, h+.17), .012, .01, 7, B, ton=nu(I, 'miel')) for y in (-.07, .07)]
    f = lambda t: h+.01-.13*math.sin(t*math.pi); [I.bloc((-L/2+.1+(L-.2)*(i+.5)/24, 0, f((i+.5)/24)), (.026, .13, .008), B, .002, ton=nu(I, 'miel')) for i in range(24)]; [I.tube([(-L/2+.07+(L-.14)*i/16, y, f(i/16)+dz*(1-.25*math.sin(i/16*math.pi))) for i in range(17)], .0035, TI, nu(I, 'lin_'), 4) for y in (-.068, .068) for dz in (0, .15)]; [I.tube([(-L/2+.1+(L-.2)*i/12, y, f(i/12)), (-L/2+.1+(L-.2)*i/12, y, f(i/12)+.135)], .0018, TI, nu(I, 'lin_'), 3) for i in range(13) for y in (-.068, .068)]
def pont_treillis(I, L=1.5, h=.26, p=.2):
    """un pont de bois couvert : ses croix, son petit toit"""
    e = .016; [I.bloc((0, 0, .1), (L, p, .02), B, .004, ton=nu(I, 'miel'))]; [I.poutre((-L/2, s*p/2, z), (L/2, s*p/2, z), e, e, B, .003, ton=nu(I, 'chene')) for s in (-1, 1) for z in (.1, .1+h)]; n = 9
    for i in range(n+1): x = -L/2+L*i/n; [I.poutre((x, s*p/2, .1), (x, s*p/2, .1+h), e, e, B, .003, ton=nu(I, 'chene')) for s in (-1, 1)]
    for i in range(n): x0, x1 = -L/2+L*i/n, -L/2+L*(i+1)/n; [I.poutre((x0, s*p/2, .1 if q else .1+h), (x1, s*p/2, .1+h if q else .1), e*.7, e*.7, B, .002, ton=nu(I, 'miel')) for s in (-1, 1) for q in (0, 1)]
    [I.bloc((0, s*p*.3, .1+h+.055), (L+.06, p*.72, .012), B, .003, (s*-.55, 0, 0), ton=nu(I, BRIQ_)) for s in (-1, 1)]; [I.bloc((s*(L/2-.08), 0, .045), (.1, p+.04, .09), P, .012, ton=nu(I, '#8f8a84')) for s in (-1, 1)]; I.bloc((0, 0, .045), (.08, p+.03, .09), P, .012, ton=nu(I, '#8f8a84'))
def pont_levis(I, h=.5):
    """un pont-levis avec ses chaînes et sa petite manivelle : il marche"""
    [I.bloc((s*.15, .05, h/2), (.12, .16, h), P, .012, ton=nu(I, '#9a9188')) or [I.bloc((s*.15+q*.04, .05, h+.02), (.03, .15, .05), P, .005, ton=nu(I, '#9a9188')) for q in (-1, 1)] for s in (-1, 1)]; I.bloc((0, .05, h-.06), (.2, .14, .1), P, .01, ton=nu(I, '#8f867c'))
    with I.dans(T((0, -.03, .04)) @ R(.42, 4, 'X')): [I.bloc((-.066+.033*i, -.17, 0), (.03, .34, .016), B, .003, ton=nu(I, 'chene')) for i in range(5)]
    [I.tube([(s*.07, -.02, h-.1), (s*.075, -.33, .19)], .004, ME, nu(I, 'fer'), 5) for s in (-1, 1)]; I.tube([(.21, .05, .2), (.27, .05, .2), (.27, .05, .26)], .006, ME, nu(I, 'laiton'), 5); I.nappe(lambda a, b: ((a-.5)*.6, -.42+b*.36, .008+.004*math.sin(a*14)), 14, 6, LI, C['#6fa0ac'])
def pont_suspendu(I, L=2.2, h=.5):
    """LE GRAND PONT : deux tours de bois, des centaines de fils ; il traverse la pièce d'une étagère à l'autre"""
    q = L*.3; [[I.poutre((s*q, y, -.12), (s*q, y*.8, h), .04, .04, B, .008, ton=nu(I, BRIQ_)) for y in (-.1, .1)] and [I.poutre((s*q, -.1, z), (s*q, .1, z), .03, .03, B, .006, ton=nu(I, BRIQ_)) for z in (.1, .3, h-.03)] for s in (-1, 1)]; [I.bloc((-L/2+L*(i+.5)/50, 0, 0), (L/50-.004, .2, .014), B, .003, ton=nu(I, ('miel', 'clair')[i % 2])) for i in range(50)]; [I.poutre((-L/2, y, -.018), (L/2, y, -.018), .018, .024, B, .004, ton=nu(I, 'chene')) for y in (-.09, .09)]
    cz = lambda x: h-.02-(h-.08)*(1-(abs(x)/q)**2) if abs(x) <= q else h-.02-(h-.04)*((abs(x)-q)/(L/2-q))**.9
    for y in (-.095, .095): I.tube([(-L/2+L*i/40, y, cz(-L/2+L*i/40)) for i in range(41)], .0055, TI, nu(I, 'lin_'), 5); [I.tube([(x, y, 0), (x, y, cz(x))], .0014, TI, C['creme'], 3) for x in [-L/2+L*i/38 for i in range(1, 38)] if cz(x) > .03]
def tableau_outils(I, l=1.7, h=1.15):
    """le tableau : chaque outil à sa place, son contour peint derrière ; un seul manque"""
    I.bloc((0, -.012, 0), (l, .024, h), B, .01, ton=nu(I, ARDO)); [I.bloc((0, -.026, s*(h/2-.02)), (l+.03, .03, .05), B, .008, ton=nu(I, 'chene')) for s in (-1, 1)]; V = lambda dx, dz, D_: V_.pose_dessin(I, D.tr(D_, dx, dz), -.025)
    r_ = lambda x0, z0, x1, z1: ([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], SABL)
    for i, dx in enumerate((-.7, -.53, -.36)): k = 1.15-.15*i; V(dx, .2, [r_(-.02*k, -.3*k, .02*k, .1*k), r_(-.085*k, .05*k, .085*k, .15*k)]); I.rond((dx, -.055, .2-.28*k), (dx, -.055, .2+.12*k), .011*k, .012*k, 8, B, ton=nu(I, 'miel')); I.bloc((dx, -.055, .2+.1*k), (.14*k, .045*k, .06*k), ME, .008, ton=nu(I, FERC))
    V(-.02, .22, [([(-.2, .1), (.3, .02), (.3, -.02), (-.2, -.06)], SABL)]); q_ = ((-.2, .3), (.27, .235), (.27, .215), (-.2, .18)); I.ajoute([(x_, y_, z_) for y_ in (-.044, -.036) for x_, z_ in q_], [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], ME, nu(I, '#aab2b6')); I.bloc((-.26, -.045, .24), (.11, .03, .13), B, .02, ton=nu(I, 'rouge'))
    for i in range(6): dx = .4+.075*i; V(dx, .3, [r_(-.017, -.22, .017, .12)]); I.rond((dx, -.045, .3), (dx, -.045, .4), .013, .011, 8, B, ton=nu(I, ('rouge', 'miel')[i % 2])); I.rond((dx, -.045, .3), (dx, -.045, .1), .005+.001*i, .004+.001*i, 6, ME, ton=nu(I, FERC)) if i != 3 else None
    for i in range(5): dx = -.72+.13*i; k = 1-.09*i; V(dx, -.3, [r_(-.02, -.2*k, .02, .16*k)]); I.tube([(dx, -.045, -.17), (dx, -.045, -.17+.15*k)], .014, B, nu(I, ('#8f6d49', '#a98a62')[i % 2]), 7); I.tube([(dx, -.045, -.17), (dx, -.05, -.17-.2*k)], [.008, .011], ME, nu(I, FERC), 6)
    V(.22, -.28, [([(-.2, -.18), (.2, -.18), (-.2, .2)], SABL)]); I.tube([(.05, -.04, -.1), (.05, -.04, -.43), (.39, -.04, -.43)], .012, B, nu(I, 'miel'), 6); I.tube([(.05, -.04, -.13), (.36, -.04, -.43)], .009, B, nu(I, 'miel'), 6); V(.62, -.25, D.rond(0, 0, .13, SABL, 18)); pose(I, corde_roulee, .62, -.03, -.13, .1)
def rang_casques(I, l=1.3):
    """les casques et les lanternes de chantier, tous à la même hauteur, au millimètre"""
    I.bloc((0, -.13, 0), (l, .26, .035), B, .008, ton=nu(I, 'chene')); [I.poutre((s*l*.4, 0, -.2), (s*l*.4, -.2, -.02), .04, .04, B, .008, ton=nu(I, 'chene')) for s in (-1, 1)]
    for i in range(3): x = -l/2+l/3*(i+.5); I.tour([(.13, .018), (.135, .026), (.1, .035), (.095, .1), (.06, .15), (.002, .165)], 20, ME, (x, -.14, 0), ton=nu(I, FERC)); I.tube([(x, -.24, .06), (x, -.2, .13), (x, -.14, .172), (x, -.06, .12)], .012, ME, C[LAITO], 6, 2)
    for i in range(4): x = -l/2+l/4*(i+.5); I.tube([(x, -.02, -.1), (x, -.13, -.1), (x, -.14, -.12)], .007, ME, nu(I, 'fer'), 5); pose(I, O.lanterne, x, -.14, -.11, .2, .06, .02)
def cles(I, l=.75, h=.5):
    """le tableau des clés du village : une ligne par rue, une étiquette par clé"""
    I.bloc((0, -.012, 0), (l, .024, h), B, .01, ton=nu(I, 'sombre')); n, m = 7, 3
    for i in range(n):
        for j in range(m): x, z = -l/2+l/n*(i+.5), h/2-.06-j*h/m; I.rond((x, -.02, z), (x, -.05, z), .005, .005, 5, ME, ton=C[LAITO]); I.tube([(x+math.cos(a)*.016, -.045, z-.016+math.sin(a)*.016) for a in [q/9*tau for q in range(9)]], .003, ME, nu(I, ('laiton', 'fer', 'cuivre')[(i+j) % 3]), 4, 0, True); I.tube([(x, -.045, z-.03), (x, -.045, z-.09)], .0035, ME, nu(I, ('laiton', 'fer', 'cuivre')[(i+j) % 3]), 5); I.bloc((x+.008, -.045, z-.085), (.016, .004, .014), ME, .001, ton=nu(I, ('laiton', 'fer', 'cuivre')[(i+j) % 3])); I.bloc((x, -.0255, z+.035), (.04, .002, .014), PA, .0004, ton=C['creme'])
def plan_pont(I, l=.95, h=.6):
    """le plan de son pont à lui : celui de la rivière"""
    I.bloc((0, -.006, 0), (l, .008, h), PA, .002, ton=C['#3f5f7a']); w = '#e6eef2'; a = [(-.4, -.05), (-.25, .1), (0, .15), (.25, .1), (.4, -.05)]; V_.pose_dessin(I, D.trait([(-l*.46, -.02), (l*.46, -.02)], .008, w, 1)+D.trait(a, .009, w, 5)+sum((D.trait([(x, -.02), (x, .14-.5*x*x*1.6)], .004, w, 1) for x in [q*.05 for q in range(-6, 7)]), [])+D.trait([(-l*.46, -.16), (-.2, -.18), (0, -.15), (.2, -.18), (l*.46, -.16)], .006, w, 4)+D.trait([(-.4, .23), (.4, .23)], .004, w, 1)+D.trait([(-.4, .215), (-.4, .245)], .004, w, 1)+D.trait([(.4, .215), (.4, .245)], .004, w, 1)+D.tr(D.etoile(.02, w, 5), .4, -.24), -.0105); [I.boule((sx*(l/2-.03), -.012, sz*(h/2-.03)), .009, EM, 1, ton=C['rouge_']) for sx in (-1, 1) for sz in (-1, 1)]
import objets3 as O3
def pont_chevalets(I, L=1.5, h=.3):
    """un pont de bois : des chevalets de rondins croisés, un tablier de planches de travers"""
    n = 6
    for i in range(n):
        x = -L/2+.1+(L-.2)*i/(n-1); hh = h*(.72+.28*math.sin(i/(n-1)*math.pi)); [I.tube([(x+u(I, .006), s*.15, 0), (x, s*.06, hh)], .0115, B, nu(I, '#8f6d49'), 7) for s in (-1, 1)]; I.tube([(x, -.1, hh*.5), (x+.004, .1, hh*.5)], .008, B, nu(I, '#7a5a3d'), 6); I.tube([(x, -.12, .03), (x, .1, hh*.9)], .007, B, nu(I, '#7a5a3d'), 6); I.tube([(x, -.11, hh), (x, .11, hh+.003)], .012, B, nu(I, '#6a4d35'), 7)
    z = lambda t: h*(.72+.28*math.sin(t*math.pi))+.024; [I.tube([(-L/2+L*i/10, s*.07, z(i/10)-.008) for i in range(11)], .009, B, nu(I, '#7a5a3d'), 6, 0) for s in (-1, 1)]; m = 34; [I.bloc((-L/2+L*(i+.5)/m, u(I, .004), z((i+.5)/m)+.004), (L/m-.004, .23+u(I, .012), .011), B, .003, (0, u(I, .03), u(I, .03)), ton=nu(I, ('#a98a62', '#9b7b55', '#b39568')[i % 3])) for i in range(m) if i not in (25, 26)]
def cailloux(I):
    """des cailloux triés par taille, dans leur caisse : les pierres de ses ponts"""
    I.bloc((0, 0, .03), (.3, .2, .05), B, .01, ton=nu(I, '#7a5a3d')); [I.boule((-.12+.048*(i % 6), -.07+.05*(i//6), .07), (.02+.002*(i//6), .018, .015), P, 1, .12, ton=nu(I, ('#a59a8c', '#8f8a84', '#b5a894')[i % 3])) for i in range(24)]
def chapeaux(I, l=1.2):
    """ses chapeaux de feutre et ses lanternes, tous à la même hauteur"""
    I.bloc((0, -.018, 0), (l, .034, .09), B, .014, ton=nu(I, '#6a4d35'))
    for i in range(6): x = -l/2+l*(i+.5)/6; I.tube([(x, -.03, 0), (x, -.09, .015)], .011, B, nu(I, '#8f6d49'), 7); pose(I, O.lanterne, x, -.1, .0, .22, .06, .03) if i % 3 == 1 else pose(I, lambda I: vie_crochet(I, i), x, -.02, -.02)
def vie_crochet(I, i): crochet_u(I, ('chapeau', 'gourde', 'sac')[i % 3])
def tas_pierres(I):
    """des pierres à tailler empilées, un maillet dessus"""
    for x, y, z, l, p, h in ((-.17, .05, 0, .3, .26, .17), (.16, .03, 0, .32, .28, .15), (-.03, -.13, 0, .24, .15, .12), (-.02, .06, .165, .34, .24, .15)): I.bloc((x+u(I, .01), y, z+h/2), (l, p, h), P, .03, (0, 0, u(I, .12)), ton=nu(I, I.r.choice(('#b3a68c', '#a39880', '#8f8a7c', '#bfae8c'))))
    I.rond((.08, .0, .33), (.2, -.02, .345), .05, .052, 12, B, ton=nu(I, '#8f6d49')); I.tube([(.14, -.02, .34), (.1, -.24, .33)], .013, B, nu(I, '#a98a62'), 7)
def salle(b, I):
    S, A, X, Y, H = debut(b, I, 'silas', -1.2, [(-.4, -.2), (-1.7, .8), (.9, 1.35)]); r = I.r
    coque(S, ('planches', '#7f6a54'), '#2f363c', '#7d929e', {'v':'#7d929e', 'g':'#7d929e', 'd':'#9a5444', 'a':'#7d929e'}, '#3a4650', 1.0, '#4a3a2e', '#8f7450', (-1.2, 1.2), .9, 1, .17, solives=('#5a4838', '#5a4838'))
    frises(S, 'avgd', 1.0, lambda I, L: D.filet(I, L, 0, .035, LAITO, v=0)); frises(S, 'avgd', .5, suite((arche_dessin(.2, SABL),), .24)); frises(S, 'avgd', 2.26, suite((D.losange(.09, .09, SABL), D.losange(.05, .05, BRIQ_)), .15))
    S.contre('d', .1, cheminee_u, 1.6, .82, H, 1.5, H-.06, .74, '#b9ac9a', '#3f3028', n='#cheminee'); S.monte(X-1.15, .1, .8, 28, (1, .5, .2))
    # l'atelier des ponts : la grande table, le pont en cours ; les autres sur les étagères, le grand pont dans les airs
    S.contre('v', .0, O.table_u, 2.1, .72, .84, 2.05, .7, .8, centre=True, n='table des ponts'); S(pont_chevalets, -.1, Y-.34, .81, 0, 1.4, .3); S(O.bougie, .95, Y-.2, .81, 0, .14, .02); S(O.couteau, .82, Y-.5, .81, 50); [S(lambda I, i=i: I.poutre((-.13, 0, .008), (.13, 0, .008), .014, .014, B, .002, ton=nu(I, 'miel')), -.75+.1*i, Y-.6, .81, 85+u(I, 8)) for i in range(5)]; S(M_colle, .7, Y-.25, .81, 0); S.sol(O.tabouret_u, .1, Y-1.05, 0, .36, .36, .5, nom='tabouret'); S.monte(0, Y-.9, 1.7, 9, W_)
    S.contre('g', -1.45, O.table_u, 1.5, .55, .82, 1.45, .52, .78, centre=True, n='table du pont de pierre'); S(pont_pierre, -X+.3, -1.45, .79, 90, 1.25); console(S, 'a', -.35, .75, 1.55, .3, 'chene') if S.libre_mur('a', .2, 1.1, 1.3, 2.1) else None; S(pont_levis, .2, -Y+.12, 1.553, 180, .42) if S.libre_mur('a', .2, 1.1, 1.3, 2.1) else None; S.occ.append(('a', -.4, .8, 1.2, 2.2))
    S.contre('v', -2.35, lit_u, 1.2, 2.05, 1.1, 1.1, 1.95, ('#3f5264', SABL, BRIQ_), centre=True, n='lit'); S.contre('v', 2.2, commode_u, 1.2, .5, .9, 1.15, .86, .46, '#5a4838'); S(pont_corde, 2.2, Y-.27, .865, 0, .95, .28)
    S.contre('d', -1.3, evier_u, .95, .58, .95, .9, .52, .82); tablee(S, 1.15, -1.45, 90, 1.1, .7, 'c t', .1)
    S.place([('g', 1.35), ('v', 0), ('a', -2.3)], (1.6, 1.65, 1.7), tableau_outils, 1.76, .6, .6, 1.68, 1.1); S.place([('d', 1.9), ('v', .0), ('d', -1.2)], (1.75, 1.7), chapeaux, 1.3, .5, .12, 1.25); S.place([('a', 2.4), ('v', .0), ('a', -2.5)], (1.65, 1.75), cles, .8, .28, .28); None
    menage_u(S, 'a', 2.6); S.rideaux((SABL, '#3f5264')); PT = [(cailloux, .18), (O3.gourde, .11), (O3.bete_bois, .1, 1.1, 1), (O.pot, .09, .07, .16, 'gres', 'embleu'), (O.chope, .08, 'gres', 'embleu', .04, .09), (O.bougie, .07, .12, .02), (O3.bougie_heures, .1, .2), (O.sachet, .07, .05, .11)]
    S.bords(('boites', 'boites', 'livres', 'gres', 'vides'), PT, ('etagere', 'armoire'), ('coffre', 'commode', 'coffre'), cols=(ARDO, BRIQ_, SABL)); S.comble(('boites', 'livres', 'gres', 'vides'), maxi=34); S.coins([(cordes_rangees, .7, .4, .4), (O.panier, .4, .4, .35, .17, .24, True, 'racine'), (O.tas_buches, .65, .42, .4, .6, .36), (tas_pierres, .7, .45, .5), (O3.outils_appuyes, .8, .35, 1.6), (O.tonneau, .5, .5, .7, .2, .55, 'gris'), (tas_pierres, .7, .45, .5)]); S.milieu([(O.escabeau, .5, .5, .6), (gueridon_u, .76, .76, .95, (SABL, ARDO)), (tas_pierres, .7, .5, .5), (O3.sac_avoine, .46, .46, .52), (O.tonneau, .5, .5, .7, .21, .58, 'miel'), (O3.souche, .46, .46, .46), (O.tabouret_u, .36, .36, .48), (O.panier, .45, .45, .4, .19, .24, True, 'miel')], .32)
    S.pend([(O.casserole, .4, .11), (ail, .5, 7), (panier_pendu, .4), (O.bouquet_pendu, .34, 'thym', .28), (panier_pendu, .4, .13, .12, 'racine')], 10); S(tapis_u, -.35, -1.3, .004, 90, .95, 1.4, ('#3f5264', SABL, BRIQ_, LAITO)); S(tapis_u, -1.45, 1.3, .004, 0, .7, 1.1, (BRIQ_, SABL, '#3f5264', LAITO)); lampes(S, ((-1.7, -1.0, 22), (1.2, -.9, 24), (.7, .95, 22), (-1.6, 1.7, 14)), .085, .28); S.jour(7); return rends(S, A)
def arche_dessin(l, c): return [([(math.cos(math.pi*i/8)*l*.5, math.sin(math.pi*i/8)*l*.42-.03) for i in range(9)]+[(math.cos(math.pi*i/8)*l*.36, math.sin(math.pi*i/8)*l*.3-.03) for i in range(8, -1, -1)], c)]+D.trait([(-l*.6, l*.46-.03), (l*.6, l*.46-.03)], l*.09, c, 1)
def M_colle(I): I.tour([(.04, 0), (.045, .05), (.04, .055), (.003, .045)], 14, EM, ton=nu(I, 'gres')); I.tube([(0, 0, .04), (.03, .01, .14)], .005, B, nu(I, 'miel'), 5)
def cordes_rangees(I): I.bloc((0, 0, .03), (.66, .36, .05), B, .01, ton=nu(I, 'chene')); [I.tube([(x+math.cos(a)*r_, math.sin(a)*r_, .07+.028*j) for a in [i/18*tau for i in range(18)]], .016, TI, nu(I, c), 6, 0, True) for x, r_, n, c in ((-.17, .13, 7, 'lin_'), (.17, .12, 5, 'cuir')) for j in range(n)]
