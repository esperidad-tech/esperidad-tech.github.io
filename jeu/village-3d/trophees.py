"""Ce que les habitués ont offert à la taverne : la tête d'ours, le brochet, les bois de cerf, l'enseigne sculptée."""
import math
from mathutils import Matrix, Vector
import objets as O, deco as D
from objets import C, nu, mel, u, B, P, CU, TI, OS, ME, PA, MA, EM, FE
T, R, tau = Matrix.Translation, Matrix.Rotation, math.tau
def poils(I, c, r, n, col, L=(.03, .06), w=.009, flux=(0, 1, -.35), garde=None):
    """des mèches couchées sur une forme ronde"""
    c, r, F = Vector(c), Vector(r if not isinstance(r, (int, float)) else (r, r, r)), Vector(flux).normalized(); V, f, t = [], [], []
    for i in range(n):
        z = 1-2*(i+.5)/n; a = i*2.399963+u(I, .1); s = math.sqrt(1-z*z); d = Vector((math.cos(a)*s, math.sin(a)*s, z)); p = Vector((c.x+d.x*r.x, c.y+d.y*r.y, c.z+d.z*r.z)); m = Vector((d.x/r.x, d.y/r.y, d.z/r.z)).normalized()
        if garde and not garde(p): continue
        e = (F-m*F.dot(m)); e = e.normalized() if e.length > .05 else m.orthogonal().normalized(); e = (e+Vector((u(I, .35), u(I, .35), u(I, .35)))).normalized(); q = m.cross(e).normalized()*w*I.r.uniform(.7, 1.3); g = I.r.uniform(*L); k = len(V); V += [p+q-m*.004, p-q-m*.004, p+e*g+m*g*.33]; f.append([k, k+1, k+2]); t.append(nu(I, col, .72, 1.25))
    I.ajoute(V, f, TI, t, False)
def cadre_sculpte(I, l=.5, h=.6, c='sombre', titre=True):
    """un écusson de bois épais dans son gros cadre taillé au couteau"""
    n = 40; S = lambda a, k: (math.copysign(abs(math.cos(a))**.62, math.cos(a))*l*k, math.copysign(abs(math.sin(a))**.62, math.sin(a))*h*k*(1.0 if math.sin(a) > 0 else 1.08)); P0 = [S(i/n*tau, 1) for i in range(n)]
    I.ajoute([(x, y, z) for y in (-.0, -.045) for x, z in P0], [list(range(n)), [2*n-1-i for i in range(n)]]+[[i, n+i, n+(i+1) % n, (i+1) % n] for i in range(n)], B, nu(I, c, .9, 1)); o = I.r.uniform(0, 9)
    I.tube([(x*1.03, -.045, z*1.03) for x, z in P0], [.042+.008*math.sin(i*1.7+o) for i in range(n)], B, nu(I, 'rouge', .9, 1.1), 9, 0, True); [I.boule((S((i+.5)/20*tau, 1.03)[0], -.09, S((i+.5)/20*tau, 1.03)[1]), (.02, .012, .02), B, 1, ton=nu(I, 'miel', .8, 1)) for i in range(20)]
    if titre: I.bloc((0, -.1, -h*1.08), (.3, .012, .075), ME, .004, (0, u(I, .03), 0), ton=nu(I, 'laiton')); [I.bloc((-.1+.022*i, -.1075, -h*1.08), (.013, .003, .03 if i % 3 else .02), MA, .0005, ton=C['noir']) for i in range(10)]
def tete_ours(I, k=1.0):
    """la tête d'ours empaillée, dans son cadre ; l'air plutôt gentil. L'origine est au mur"""
    cadre_sculpte(I, .4*k, .46*k, 'miel'); k *= 1.22; f, m = '#74503a', '#a97c56'; g = lambda *q: tuple(v*k for v in q); b = lambda c, r, col, n, L=(.035, .07), **q: (I.boule(g(*c), g(*r), TI, 3, .03, ton=nu(I, col, .7, .8)), poils(I, g(*c), g(*r), n, col, tuple(x*k for x in L), .011*k, **q))
    b((0, -.14, -.05), (.27, .17, .3), f, 900, (.05, .1)); b((0, -.34, .05), (.225, .215, .205), f, 1100, (.035, .065)); b((0, -.55, -.025), (.105, .15, .092), m, 420, (.018, .034)); b((0, -.5, -.115), (.082, .12, .045), m, 220, (.016, .03))
    for s in (-1, 1):
        b((s*.175, -.3, .215), (.07, .04, .075), f, 170, (.02, .04)); I.boule(g(s*.175, -.335, .213), g(.042, .014, .046), TI, 2, ton=nu(I, m, 1.1, 1.3)); I.boule(g(s*.092, -.535, .083), g(.024, .017, .024), EM, 2, ton=C['noir']); I.boule(g(s*.098, -.552, .092), g(.006, .004, .006), EM, 1, ton=C['blanc']); I.tube([g(s*.045, -.55, .128), g(s*.095, -.545, .128), g(s*.145, -.505, .1)], .013*k, TI, nu(I, f, .6, .7), 7, 2); b((s*.12, -.42, -.05), (.085, .1, .08), f, 260, (.03, .05))
    I.boule(g(0, -.7, .012), g(.05, .032, .036), EM, 3, ton=nu(I, 'charbon')); I.tube([g(0, -.703, -.02), g(0, -.692, -.062)], .006*k, MA, C['noir'], 6); I.tube([g(-.085, -.6, -.075), g(-.045, -.665, -.092), g(0, -.692, -.07), g(.045, -.665, -.092), g(.085, -.6, -.075)], .007*k, MA, C['noir'], 6, 3)
def griffes(I, L, l, c='creme'):
    """les griffes du grand tapis d'ours, au bout des quatre pattes"""
    for a in (.42, 1.67):
        for s in (-1, 1): an = s*a*math.pi/2; r = 1.06 if a < 1 else 1.13; p = Vector((math.sin(an)*r*l*.62, math.cos(an)*r*L*.52, .02)); d = Vector((p.x, p.y, 0)).normalized(); w = Vector((-d.y, d.x, 0)); [I.tube([p+w*(j-2)*.045-d*.04+Vector((0, 0, .012)), p+w*(j-2)*.05+d*.03+Vector((0, 0, .016)), p+w*(j-2)*.052+d*.085-Vector((0, 0, .012))], [.013, .011, .002], EM, nu(I, c, .75, .95), 7, 2) for j in range(5)]
def grand_ours(I, L=3.6, l=2.7): D.peau(I, L, l, '#7a5238', '#4f3323', None, 1.9); griffes(I, L, l)
def brochet(I, L=.95):
    """le plus gros brochet jamais pêché sous le pont (d'après celui qui l'a pêché)"""
    I.tour([(1, 0), (1.02, .02), (.94, .035), (.003, .036)], 30, B, ton=nu(I, 'chene')) if False else None; n = 30; Q = [(math.cos(i/n*tau)*L*.62, math.sin(i/n*tau)*L*.24) for i in range(n)]; I.ajoute([(x, y, z) for y in (0, -.035) for x, z in Q], [list(range(n)), [2*n-1-i for i in range(n)]]+[[i, n+i, n+(i+1) % n, (i+1) % n] for i in range(n)], B, nu(I, 'chene')); I.tube([(x, -.035, z) for x, z in Q], .018, B, nu(I, 'sombre'), 7, 0, True)
    P_ = [(-.5, .012), (-.46, .03), (-.36, .05), (-.25, .075), (-.05, .088), (.15, .085), (.3, .06), (.4, .035), (.44, .03)]; I.tube([(x*L, -.085, .02*math.sin(x*4)*L) for x, r in P_], [r*L for x, r in P_], EM, nu(I, '#5f7350', .9, 1), 14, 2); [I.boule((x*L, -.085-r_*L*.86, z*L), (.012*L, .004, .008*L), EM, 1, ton=nu(I, 'creme')) for x, r_, z in [(u(I, .28), .085, u(I, .03)) for _ in range(26)]]
    for x, z, a, h in ((.47, 0, .6, .17), (.47, 0, -.6, .17), (.3, .07, 1.9, .13), (.3, -.07, -1.9, .12), (-.12, -.09, -1.9, .1), (-.2, -.04, -2.6, .1)): O.feuille(I, (x*L, -.08, z*L), (math.cos(a), 0, math.sin(a)), h*L, .07*L, '#8a6a3f', EM, (0, -1, 0), 0)
    I.boule((-.36*L, -.13*1.0, .022*L), (.016, .01, .016), EM, 2, ton=C['jaune']); I.boule((-.36*L, -.139, .022*L), (.007, .004, .007), EM, 1, ton=C['noir']); I.tube([(-.5*L, -.1, -.0), (-.4*L, -.13, -.012), (-.34*L, -.135, -.03)], .003, MA, C['noir'], 5, 2)
def bois_de_cerf(I, L=.62):
    n = 5; Q = [(-.11, .13), (.11, .13), (.13, -.02), (0, -.17), (-.13, -.02)]; I.ajoute([(x, y, z) for y in (0, -.035) for x, z in Q], [list(range(n)), [2*n-1-i for i in range(n)]]+[[i, n+i, n+(i+1) % n, (i+1) % n] for i in range(n)], B, nu(I, 'chene')); I.boule((0, -.06, .06), (.05, .035, .04), OS, 2, ton=nu(I, 'creme'))
    for s in (-1, 1):
        A = [Vector((s*.03, -.07, .08)), Vector((s*.16, -.14, .2)), Vector((s*.3, -.16, .36)), Vector((s*.27, -.13, .56)), Vector((s*.17, -.1, .72))]; A = [p*L/.62 for p in A]; I.tube(A, [.024, .021, .018, .013, .004], OS, nu(I, '#b89a72'), 9, 3)
        for i, t, d in ((0, .5, (-.0, -.16, .13)), (1, .4, (.1, -.12, .15)), (2, .5, (.16, -.05, .13)), (3, .3, (.13, -.02, .12))): p = A[i].lerp(A[i+1], t); q = p+Vector((s*d[0], d[1], d[2]))*L/.62; I.tube([p, p.lerp(q, .55)+Vector((s*.02, -.01, -.01)), q], [.016, .011, .003], OS, nu(I, '#b89a72'), 8, 2)
def enseigne_chaudron(I, l=1.25, h=.46):
    """l'enseigne de la maison, sculptée dans une planche : le chaudron de fer et sa fêlure de cuivre"""
    n = 3; [I.bloc((0, 0, (i-1)*h/n), (l+u(I, .06), .05, h/n+.002), B, .012, ton=nu(I, 'sombre', .85, 1.1)) for i in range(n)]
    for s in (-1, 1):
        with I.dans(R(0 if s < 0 else math.pi, 4, 'Z')):
            I.boule((0, -.03, -.01), (.17, .06, .135), ME, 3, ton=nu(I, 'noir', 1.2, 1.5)); I.tube([(-.18, -.05, .09), (0, -.088, .085), (.18, -.05, .09)], .017, ME, nu(I, 'noir', 1.5, 1.9), 8, 3); I.tube([(-.17, -.04, .09), (-.1, -.04, .2), (.1, -.04, .2), (.17, -.04, .09)], .011, ME, nu(I, 'noir', 1.4, 1.8), 7, 4); I.tube([(.03, -.09, .07), (.0, -.1, .03), (.045, -.098, -.015), (.01, -.09, -.07), (.03, -.075, -.1)], .0075, ME, nu(I, 'cuivre', 1.1, 1.3), 6)
            for q in (-1, 1): D.grimpante(I, [(q*.27, -.035, -.17), (q*.36, -.035, -.05), (q*.46, -.035, .06), (q*.55, -.035, .16)], ('#a9b57e',), .9, (0, -1, 0), gf=.024); I.boule((q*.4, -.04, -.13), (.05, .025, .035), B, 2, ton=nu(I, 'miel'))
    [O.chaine(I, (s*l*.4, 0, h/2), (s*l*.4, 0, h/2+.2), .014) for s in (-1, 1)]
