"""Le catalogue des meubles et des objets, chacun avec son encombrement vrai. Repère : contre un mur, le mur est en y = 0 et l'objet va vers -y ; ailleurs, l'objet est centré."""
import math
from formes import Forme
from mathutils import Matrix
T, R = Matrix.Translation, Matrix.Rotation
MUR, LIBRE, MURAL, PLAFOND, PETIT, SOL = {}, {}, {}, {}, {}, {}
def art(d, nom, *dim, **k):
    def f(g): d[nom] = dict(nom=nom, dim=dim, f=g, **k); return g
    return f
ETOFFES = ('Volet rouge', 'Volet bleu', 'Volet vert', 'Tissu', 'Lavande', 'Automne')
def pieds(I, l, p, h, y=0, e=.09): [I.poutre((a*(l/2-e*.8), y+c*(p/2-e*.8), .002), (a*(l/2-e*.8), y+c*(p/2-e*.8), h), e, e, 'Bois', .012) for a in (-1, 1) for c in (-1, 1)]
def plateau(I, l, p, z, y=0, n=None, mat='Bois clair', e=.06):
    n = n or max(2, round(p/.2)); xs = [0]+[(i+I.r.uniform(-.15, .15))/n for i in range(1, n)]+[1]
    for i in range(n): lo = l-I.r.uniform(0, .05); I.bloc(((l-lo)/2*I.r.choice((-1, 1)), y-p/2+(xs[i]+xs[i+1])/2*p, z-e/2-I.r.uniform(0, .004)), (lo, (xs[i+1]-xs[i])*p-.009, e), mat, .02, ton=I.ton(.7, .97))
def rayon(I, l, p, zs, h, dos=True, z0=0):
    [I.bloc((q*(l/2-.025), -p/2, z0+h/2), (.05, p, h), 'Bois', .01) for q in (-1, 1)]; [I.bloc((0, -p/2, z-.02), (l-.11, p-.03, .04), 'Bois clair', .006, ton=I.ton(.7, .9)) for z in zs]
    if dos: I.bloc((0, -.02, z0+h/2), (l-.11, .03, h-.07), 'Bois clair', .004, ton=.6)
def niv(l, p, zs, h=.34): return [(-l/2+.09, l/2-.09, -p+.05, -.06, z+.003, h) for z in zs]

# ------------------------------------------------ contre un mur
@art(MUR, 'lit', 1.06, 2.08, 1.15)
def _(I, r):
    m = r.choice(ETOFFES); l, L = .96, 1.94; y = -1.03
    for q in (-1, 1): I.bloc((q*(l/2-.03), y, .3), (.06, L-.2, .2), 'Bois', .012); [I.bloc((q*(l/2-.05), y+k*(L/2-.05), .56 if k > 0 else .42), (.1, .1, 1.1 if k > 0 else .82), 'Bois', .02) for k in (-1, 1)]
    I.bloc((0, y+L/2-.05, .74), (l-.22, .05, .62), 'Bois clair', .01, ton=.8); I.bloc((0, y-L/2+.05, .52), (l-.22, .05, .4), 'Bois clair', .01, ton=.8); I.bloc((0, y, .42), (l-.14, L-.24, .2), 'Tissu', .05, ton=.95); I.bloc((0, y-.25, .53), (l-.02, L*.6, .09), m, .035); I.bloc((.1, y-.62, .6), (l*.62, .5, .07), r.choice(ETOFFES), .03, (0, 0, .12)); I.bloc((.03, y+L/2-.33, .575), (l*.62, .34, .13), 'Tissu', .05, (0, 0, r.uniform(-.1, .1)), ton=1.15)
@art(MUR, 'grand lit', 1.6, 2.12, 1.4)
def _(I, r):
    m = r.choice(ETOFFES); l, L = 1.5, 1.98; y = -1.05
    for q in (-1, 1): I.bloc((q*(l/2-.03), y, .3), (.06, L-.2, .24), 'Bois', .012); [I.bloc((q*(l/2-.06), y+k*(L/2-.06), .68 if k > 0 else .46), (.12, .12, 1.36 if k > 0 else .9), 'Bois', .02) for k in (-1, 1)]
    I.bloc((0, y+L/2-.06, .86), (l-.26, .05, .8), 'Bois clair', .01, ton=.75); I.bloc((0, y-L/2+.06, .56), (l-.26, .05, .45), 'Bois clair', .01, ton=.75); I.bloc((0, y, .44), (l-.14, L-.26, .22), 'Tissu', .06, ton=.95); I.bloc((0, y-.22, .57), (l-.02, L*.62, .1), m, .04); [I.bloc((q*.34, y+L/2-.36, .62), (.58, .36, .15), 'Tissu', .06, (0, 0, r.uniform(-.12, .12)), ton=1.15) for q in (-1, 1)]
@art(MUR, 'lit d enfant', .86, 1.6, .95)
def _(I, r):
    l, L, y = .78, 1.5, -.79; [I.bloc((q*(l/2-.04), y+k*(L/2-.04), .4), (.08, .08, .78), 'Bois', .015) for q in (-1, 1) for k in (-1, 1)]; [I.bloc((q*(l/2-.03), y, .3), (.05, L-.18, .16), 'Bois clair', .01) for q in (-1, 1)]; I.bloc((0, y, .4), (l-.13, L-.2, .16), 'Tissu', .05); I.bloc((0, y-.2, .5), (l-.03, L*.58, .08), r.choice(ETOFFES), .03); I.bloc((0, y+L/2-.28, .53), (.46, .28, .11), 'Tissu', .04, ton=1.15); I.boule((.2, y-.1, .6), (.09, .07, .1), 'Automne', 2); I.boule((.2, y-.08, .73), .06, 'Automne', 2); [I.boule((.2+q*.045, y-.08, .785), .022, 'Automne', 1) for q in (-1, 1)]
@art(MUR, 'armoire', 1.3, .62, 2.1, dessus=lambda: [(-.58, .58, -.52, -.1, 2.083, .5)])
def _(I, r):
    m = r.choice(('Bois clair', 'Volet bleu', 'Volet vert', 'Volet rouge')); I.bloc((0, -.3, 1.02), (1.2, .54, 1.9), 'Bois', .02, ton=.9); I.bloc((0, -.31, 2.03), (1.3, .62, .1), 'Bois', .03); I.bloc((0, -.31, .05), (1.26, .6, .1), 'Bois', .02)
    for q in (-1, 1): I.bloc((q*.29, -.585, 1.02), (.54, .03, 1.74), m, .01, ton=.95); [I.bloc((q*.29, -.605, z), (.4, .02, .62), m, .008, ton=.8) for z in (.6, 1.45)]; I.boule((q*.06, -.6, 1.05), .02, 'Metal', 1)
@art(MUR, 'buffet', 1.52, .6, 2.02, dessus=lambda: [(-.68, .68, -.5, -.27, .935, .3)]+[(-.64, .64, -.255, -.065, z, .3) for z in (1.261, 1.631)])
def _(I, r):
    I.bloc((0, -.27, .44), (1.42, .5, .82), 'Bois clair', .02, ton=.72); plateau(I, 1.5, .55, .93, -.275, 2)
    for q in (-1, 1): I.bloc((q*.35, -.535, .4), (.62, .03, .62), 'Bois clair', .01, ton=.88); I.boule((q*.09, -.555, .5), .02, 'Metal', 1); I.bloc((q*.7, -.14, 1.46), (.05, .24, 1.04), 'Bois', .01)
    I.bloc((0, -.03, 1.46), (1.34, .03, 1.02), 'Bois clair', .004, ton=.6); [I.bloc((0, -.15, z), (1.34, .2, .035), 'Bois clair', .006, ton=.8) for z in (1.24, 1.61)]; I.bloc((0, -.15, 1.98), (1.5, .28, .04), 'Bois', .01)
@art(MUR, 'etagere', 1.25, .36, 1.95, dessus=lambda: niv(1.25, .36, (.32, .73, 1.14, 1.55)))
def _(I, r): rayon(I, 1.25, .35, (.32, .73, 1.14, 1.55, 1.93), 1.94)
@art(MUR, 'petite etagere', .85, .34, 1.55, dessus=lambda: niv(.85, .34, (.32, .73, 1.14)))
def _(I, r): rayon(I, .85, .33, (.32, .73, 1.14, 1.53), 1.54)
def livres(I, r, x0, x1, y, z, h=.3):
    x = x0
    while x < x1-.05:
        e = r.uniform(.035, .075)
        if r.random() < .12: x += r.uniform(.04, .12); continue
        if x+e > x1: break
        t = r.uniform(.2, h); I.bloc((x+e/2, y, z+t/2+.002), (e-.004, .19, t), r.choice(ETOFFES+('Bois', 'Bois')), .005, ton=I.ton(.75, 1.05)); I.bloc((x+e/2, y-.097, z+t*.75), (e*.6, .006, .02), 'Ble', .001) if e > .05 else None; x += e
@art(MUR, 'bibliotheque', 1.35, .36, 2.2, dessus=lambda: [(-.6, .6, -.3, -.05, 2.173, .4)])
def _(I, r): zs = (.12, .53, .94, 1.35, 1.76); rayon(I, 1.35, .34, zs+(2.17,), 2.19); [livres(I, r, -.61, .61-r.uniform(0, .3), -.2, z) for z in zs]
@art(MUR, 'etabli', 1.7, .72, .92, sous=[(-.62, .62, -.62, -.12, .005, .2)], dessus=lambda: [(-.8, .5, -.66, -.06, .923, .5)])
def _(I, r): plateau(I, 1.7, .7, .92, -.36, 3, e=.09); pieds(I, 1.6, .62, .83, -.36, .12); I.bloc((0, -.36, .26), (1.36, .5, .05), 'Bois clair', .008, ton=.7); I.bloc((.7, -.6, .72), (.14, .16, .2), 'Bois', .02); I.rond((.7, -.68, .7), (.7, -.715, .7), .03, n=8, mat='Metal'); [I.bloc((x, -.36, .37), (.3, .34, .16), 'Bois clair', .012, ton=I.ton(.55, .8)) for x in (-.45, .1)]
@art(MUR, 'table contre le mur', 1.35, .78, .78, sous=[(-.52, .52, -.62, -.12, .005, .5)], dessus=lambda: [(-.62, .62, -.72, -.05, .783, .5)])
def _(I, r): plateau(I, 1.35, .74, .78, -.38); pieds(I, 1.24, .64, .72, -.38)
@art(MUR, 'bureau', 1.6, 1.42, 1.0, dessus=lambda: [(-.74, .74, -.76, -.05, .803, .5)])
def _(I, r):
    plateau(I, 1.6, .8, .8, -.41); [I.bloc((q*.56, -.41, .37), (.4, .68, .73), 'Bois', .015, ton=.9) for q in (-1, 1)]; [I.bloc((q*.56, -.765, z), (.33, .03, .2), 'Bois clair', .008, ton=.8) for q in (-1, 1) for z in (.2, .44, .64)]
    with I.dans(T((.05, -1.1, 0)) @ R(math.pi+.25, 4, 'Z')): chaise(I)
def chaise(I):
    I.bloc((0, 0, .46), (.44, .42, .05), 'Bois clair', .012, ton=.8); [I.poutre((q*.18, -.17, .002), (q*.18, -.17, .435), .05, .05) for q in (-1, 1)]; [I.poutre((q*.18, .185, .002), (q*.18, .24, 1.0), .05, .05) for q in (-1, 1)]; [I.bloc((0, .215+.025*k, .64+k*.15), (.3, .025, .09), 'Bois clair', .008) for k in range(3)]
@art(MUR, 'coffre', .98, .56, .66, dessus=lambda: [(-.4, .4, -.46, -.12, .645, .4)])
def _(I, r): I.bloc((0, -.28, .24), (.94, .5, .46), 'Bois clair', .025, ton=.7); I.bloc((0, -.28, .55), (.96, .52, .16), 'Bois clair', .04, ton=.82, haut=(.98, .84)); [I.bloc((q*.32, -.28, .33), (.06, .54, .62), 'Metal', .012) for q in (-1, 1)]; I.bloc((0, -.545, .44), (.11, .03, .15), 'Metal', .008)
@art(MUR, 'commode', 1.05, .54, .95, dessus=lambda: [(-.48, .48, -.48, -.06, .933, .5)])
def _(I, r): I.bloc((0, -.26, .45), (1.0, .48, .84), 'Bois', .02, ton=.95); plateau(I, 1.05, .53, .93, -.265, 2); [(I.bloc((0, -.505, z), (.88, .02, .22), 'Bois clair', .008, ton=I.ton(.75, .9)), [I.boule((q*.24, -.52, z), .02, 'Metal', 1) for q in (-1, 1)]) for z in (.2, .46, .72)]
@art(MUR, 'four a pain', 2.0, 1.7, 2.3)
def _(I, r):
    I.bloc((0, -.8, .42), (1.96, 1.58, .84), 'Pierre', .05, ton=.85); [I.bloc((x, -1.6, z), (.42, .12, .24), 'Pierre', .04, ton=I.ton(.8, 1.1)) for z in (.14, .42, .7) for x in (-.72, -.27, .2, .66)]; I.boule((0, -.86, .86), (.92, .8, .82), 'Torchis', 3, ton=.92, lisse=True); I.bloc((0, -1.5, 1.16), (.84, .2, .66), 'Pierre', .05); I.bloc((0, -1.61, 1.1), (.56, .03, .42), 'Creux', .002); I.bloc((0, -1.63, .95), (.5, .02, .09), 'Braise', .004); [I.bloc((math.cos(a)*.36, -1.63, 1.12+math.sin(a)*.3), (.2, .1, .13), 'Pierre', .025, (0, math.pi/2-a, 0), ton=I.ton(.85, 1.1)) for a in [k/6*math.pi for k in range(7)]]; I.bloc((0, -.42, 1.95), (.56, .5, .7), 'Torchis', .03, ton=.9)
@art(MUR, 'petrin', 1.6, .72, 1.02)
def _(I, r): pieds(I, 1.4, .56, .62, -.36, .1); I.bloc((0, -.36, .75), (1.5, .62, .3), 'Bois clair', .03, haut=(1.05, 1.1), ton=.8); I.boule((-.25, -.36, .88), (.46, .24, .1), 'Tissu', 2, .06, ton=1.2); I.boule((.5, -.38, .88), (.2, .18, .09), 'Tissu', 2, .05, ton=1.2)
@art(MUR, 'tas de bois', 1.3, .5, 1.05)
def _(I, r): [I.rond((-.52+i*.21+(k % 2)*.1, -.44, .11+k*.18), (-.52+i*.21+(k % 2)*.1, -.05, .11+k*.18), r.uniform(.085, .1), n=7, mat='Bois clair', ton=I.ton(.6, .95)) for k in range(5) for i in range(6-(k % 2))]; [I.poutre((q*.625, -.25, .002), (q*.625, -.25, 1.05), .045, .3, 'Bois', .01) for q in (-1, 1)]
@art(MUR, 'tonneaux', 1.5, .78, .95)
def _(I, r): from batiments import tonneau; [tonneau(I, x, -.39, .002, .35, r.uniform(.82, .92)) for x in (-.37, .38)]
@art(MUR, 'tonneaux en perce', 1.7, .85, 1.55)
def _(I, r):
    for x, z in ((-.42, .47), (.42, .47), (0, 1.13)): I.rond((x, -.8, z), (x, -.06, z), .33, n=12, mat='Bois clair', ton=I.ton(.7, .9)); [I.rond((x, y, z), (x, y-.05, z), .345, n=12, mat='Metal') for y in (-.18, -.64)]; I.rond((x, -.8, z-.16), (x, -.845, z-.16), .025, n=6, mat='Bois')
    [I.bloc((0, y, .07), (1.6, .12, .14), 'Bois', .02) for y in (-.25, -.6)]
def sac(I, x, y, z, r, k=1, a=0, m='Tissu'): z += .02; I.boule((x, y, z+.25*k), (.24*k, .19*k, .25*k), m, 2, .06, ton=I.ton(.85, 1.05)); I.tour([(.07*k, 0), (.1*k, .1*k), (.13*k, .13*k)], 8, m, (x, y, z+.46*k), ton=.9)
@art(MUR, 'sacs', 1.5, .8, .95)
def _(I, r): [sac(I, x, -.52, .002, r) for x in (-.42, .02, .46)]; [I.boule((x, -.24, z), (.26, .2, .14), 'Tissu', 2, .06, ton=I.ton(.85, 1.05)) for x, z in ((-.35, .18), (.22, .18), (-.05, .44), (.3, .68), (-.3, .68))]
@art(MUR, 'banc', 1.5, .42, .5, sous=[(-.45, .45, -.38, -.04, .005, .08)], dessus=lambda: [(-.66, .66, -.34, -.08, .463, .4)])
def _(I, r): I.bloc((0, -.21, .43), (1.5, .36, .06), 'Bois clair', .02, ton=.8); [I.bloc((q*.55, -.21, .2), (.09, .3, .4), 'Bois', .02) for q in (-1, 1)]; I.bloc((0, -.21, .2), (1.0, .06, .1), 'Bois', .01)
@art(MUR, 'metier a tisser', 1.75, 1.5, 1.8)
def _(I, r):
    [I.poutre((q*.8, y, .002), (q*.8, y, 1.78 if y > -.8 else 1.1), .11, .11) for q in (-1, 1) for y in (-.1, -.62, -1.1)]; [I.poutre((q*.8, -.05, z), (q*.8, -1.15, z), .08, .09) for q in (-1, 1) for z in (.35, 1.02)]; [I.poutre((-.75, y, z), (.75, y, z), .09, .09) for y, z in ((-.1, 1.7), (-.62, 1.7), (-.1, .35))]; I.rond((-.74, -1.1, .9), (.74, -1.1, .9), .08, n=9, mat='Volet rouge'); I.rond((-.74, -.1, .95), (.74, -.1, .95), .07, n=9, mat='Tissu')
    I.bloc((0, -.86, .985), (1.25, .4, .014), 'Volet rouge', .002); [I.bloc((0, -.72-.09*k, .995), (1.25, .035, .014), m, .002) for k, m in enumerate(('Ble', 'Volet bleu', 'Ble'))]; [I.poutre((x*.105, -.16, .97), (x*.105, -.66, .985), .008, .008, 'Tissu', .001, ton=1.1) for x in range(-6, 7)]; I.bloc((0, -.62, 1.15), (1.4, .05, .3), 'Bois clair', .01); I.bloc((0, -1.36, .42), (.9, .22, .05), 'Bois clair', .015); [I.poutre((q*.35, -1.36, .002), (q*.35, -1.36, .4), .06, .06) for q in (-1, 1)]
@art(MUR, 'casiers a lettres', 1.7, .4, 1.95, dessus=lambda: [(-.75, .75, -.33, -.05, 1.953, .4)])
def _(I, r):
    rayon(I, 1.7, .36, [.45+k*.3 for k in range(6)], 1.94); [I.bloc((-.8+i*.32, -.18, 1.2), (.03, .3, 1.46), 'Bois clair', .004, ton=.75) for i in range(1, 5)]; I.bloc((0, -.2, .2), (1.56, .3, .36), 'Bois clair', .01, ton=.7)
    for k in range(5):
        for i in range(5):
            for n in range(r.randint(0, 4)): I.bloc((-.64+i*.32+r.uniform(-.03, .03), -.2, .468+k*.3+n*.017), (.2, .24, .013), 'Tissu', .001, (0, 0, r.uniform(-.12, .12)), ton=I.ton(.95, 1.2))
@art(MUR, 'ratelier', 1.3, .45, 1.85)
def _(I, r):
    I.bloc((0, -.24, .1), (1.26, .4, .18), 'Bois', .02); I.bloc((0, -.07, 1.2), (1.26, .1, .12), 'Bois', .02); [I.poutre((q*.58, -.07, .19), (q*.58, -.07, 1.26), .08, .08) for q in (-1, 1)]
    for i in range(5): x = -.44+i*.22; I.poutre((x, -.3, .19), (x, -.16, 1.55), .035, .035, 'Bois clair', .008); I.bloc((x, -.152, 1.68), (.13 if i % 2 else .05, .02, .3), 'Metal', .004, haut=(.15, 1))
@art(MUR, 'paillasse', 1.0, 2.0, .3)
def _(I, r): I.bloc((0, -1, .1), (.92, 1.9, .18), 'Ble', .05, ton=.85); I.bloc((.02, -1.2, .215), (.86, 1.3, .05), r.choice(ETOFFES), .02, (0, 0, .05)); I.bloc((0, -.3, .24), (.5, .3, .1), 'Tissu', .04)
@art(MUR, 'berceau', .95, .56, .75)
def _(I, r): I.bloc((0, -.28, .36), (.82, .42, .3), 'Bois clair', .03, haut=(1.06, 1.16), ton=.8); I.bloc((0, -.28, .5), (.74, .38, .1), 'Tissu', .04); I.bloc((-.08, -.28, .57), (.5, .4, .06), r.choice(ETOFFES), .025); [I.bloc((q*.3, -.28, .09), (.07, .5, .09), 'Bois', .03) for q in (-1, 1)]; I.bloc((.43, -.28, .6), (.04, .44, .28), 'Bois', .02)
@art(MUR, 'rouet', 1.16, .55, 1.12)
def _(I, r): n = 12; pts = [(-.2+math.cos(i/n*math.tau)*.34, -.28, .72+math.sin(i/n*math.tau)*.34) for i in range(n)]; [I.poutre([pts[i][0], pts[i][1]+.003*(i % 2), pts[i][2]], [pts[(i+1) % n][0], pts[(i+1) % n][1]+.003*(i % 2), pts[(i+1) % n][2]], .045, .06, 'Bois', .008) for i in range(n)]; [I.poutre((pts[i][0], pts[i][1]+.004*i, pts[i][2]), (pts[i+6][0], pts[i+6][1]+.004*i, pts[i+6][2]), .025, .03, 'Bois clair', .004) for i in range(3)]; I.bloc((.05, -.28, .36), (.86, .16, .06), 'Bois clair', .015, (0, -.1, 0)); [I.poutre((x, y, .002), (x*.8, -.28, .35), .045, .045) for x, y in ((-.3, -.44), (-.3, -.1), (.42, -.28))]; I.poutre((.36, -.28, .4), (.4, -.28, 1.02), .035, .035); I.boule((.4, -.28, .95), (.09, .09, .13), 'Tissu', 2, .15, ton=1.15)
@art(MUR, 'foin', 1.84, 1.34, .98)
def _(I, r): [I.boule((x, y, z), (.5, .42, .3), 'Ble', 2, .14, ton=I.ton(.8, 1.02)) for x, y, z in ((-.34, -.56, .38), (.34, -.56, .38), (0, -.82, .37), (0, -.56, .6))]
@art(MUR, 'mangeoire', 1.8, .7, 1.25)
def _(I, r): I.bloc((0, -.36, .55), (1.7, .5, .36), 'Bois clair', .02, haut=(1, 1.15), ton=.7); I.boule((0, -.36, .74), (.76, .22, .1), 'Ble', 2, .2); [I.bloc((q*.72, -.36, .19), (.1, .46, .36), 'Bois', .02) for q in (-1, 1)]; [I.poutre((-.7+i*.2, -.42, .82), (-.7+i*.2, -.08, 1.22), .035, .035) for i in range(8)]; I.poutre((-.78, -.08, 1.22), (.78, -.08, 1.22), .06, .06)
@art(MUR, 'cuve', 1.1, 1.1, .85)
def _(I, r): I.tour([(.47, .002), (.52, .8)], 14, 'Bois clair', (0, -.55, 0), ton=[I.ton(.65, .9) for _ in range(16)]); [I.tour([(.485+.05*z, 0), (.49+.05*z, .06)], 14, 'Metal', (0, -.55, z)) for z in (.12, .6)]; I.tour([(.47, 0), (.47, .02)], 14, r.choice(('Terre', 'Volet rouge', 'Eau')), (0, -.55, .785)); I.poutre((.1, -.5, .4), (.38, -.2, 1.0), .04, .04) if False else None
@art(MUR, 'jarres', 1.3, .62, .95)
def _(I, r): [I.tour([(.14*k, .002), (.25*k, .3*k), (.24*k, .5*k), (.12*k, .72*k), (.15*k, .8*k)], 11, m, (x, -.32, 0), ton=I.ton(.8, 1.1)) for x, k, m in ((-.38, 1.05, 'Tuile'), (.1, .85, 'Terre battue'), (.46, .65, 'Tuile'))]
@art(MUR, 'gradins de plantes', 1.6, .95, 1.15, dessus=lambda: [(-.72, .72, y0, y1, z, h) for y0, y1, z, h in ((-.3, -.06, 1.103, .7), (-.6, -.36, .733, .62), (-.9, -.66, .363, .6))])
def _(I, r): [(I.bloc((0, y, z), (1.6, .29, .05), 'Bois clair', .012, ton=.75), [I.poutre((q*.7, y, .002), (q*.7, y, z-.025), .07, .07) for q in (-1, 1)]) for y, z in ((-.16, 1.075), (-.47, .705), (-.78, .335))]
@art(MUR, 'lutrin', .7, .6, 1.3)
def _(I, r): I.bloc((0, -.3, .04), (.5, .44, .08), 'Bois', .02); I.poutre((0, -.3, .08), (0, -.3, 1.0), .1, .1); I.bloc((0, -.3, 1.08), (.62, .44, .04), 'Bois clair', .01, (.5, 0, 0)); [I.bloc((q*.14, -.32, 1.135), (.26, .36, .05), 'Tissu', .012, (.5, -q*.12, 0), ton=1.15) for q in (-1, 1)]
@art(MUR, 'horloge', .52, .4, 2.1)
def _(I, r): I.bloc((0, -.19, .2), (.46, .34, .4), 'Bois', .02); I.bloc((0, -.18, 1.0), (.32, .26, 1.2), 'Bois clair', .015, ton=.75); I.bloc((0, -.19, 1.8), (.48, .34, .42), 'Bois', .02); I.rond((0, -.355, 1.81), (0, -.375, 1.81), .155, n=16, mat='Tissu', ton=1.2); I.poutre((0, -.385, 1.81), (0, -.385, 1.93), .014, .012, 'Metal', .002); I.poutre((0, -.385, 1.81), (.08, -.385, 1.78), .014, .012, 'Metal', .002); I.bloc((0, -.19, 2.05), (.4, .28, .08), 'Bois', .02, haut=(.6, .8)); I.bloc((0, -.315, 1.0), (.2, .01, .8), 'Creux', .001); I.rond((0, -.325, .75), (0, -.34, .75), .055, n=12, mat='Ble')
@art(MUR, 'mannequin', .56, .56, 1.65)
def _(I, r): m = r.choice(ETOFFES); I.tour([(.2, .002), (.17, .05), (.03, .07), (.025, .75)], 9, 'Bois', (0, -.28, 0)); I.tour([(.24, 0), (.19, .2), (.13, .45), (.17, .68), (.13, .8), (.05, .86)], 12, m, (0, -.28, .75), lisse=True); I.boule((0, -.28, 1.625), .035, 'Bois', 1)
@art(MUR, 'ruche', .62, .6, .95)
def _(I, r): I.bloc((0, -.3, .2), (.56, .5, .06), 'Bois clair', .015); pieds(I, .5, .44, .17, -.3, .06); [I.tour([(a, 0), (b, .12)], 12, 'Ble', (0, -.3, .23+i*.11), ton=.85+.08*(i % 2)) for i, (a, b) in enumerate(((.24, .25), (.255, .24), (.245, .21), (.21, .16), (.165, .09), (.09, .02)))]; I.bloc((0, -.545, .3), (.08, .03, .05), 'Creux', .004)
@art(MUR, 'coin du chien', .95, .9, .36)
def _(I, r): I.tour([(.36, .002), (.42, .16), (.36, .18), (.33, .07)], 14, 'Ble', (0, -.45, 0), ton=.8); I.boule((0, -.45, .1), (.32, .28, .07), 'Volet rouge', 2); I.boule((.02, -.44, .2), (.24, .17, .11), 'Automne', 2, ton=.9); I.boule((.2, -.55, .22), .09, 'Automne', 2, ton=.95); [I.bloc((.2+q*.06, -.55, .3), (.04, .06, .06), 'Bois', .012) for q in (-1, 1)]
@art(MUR, 'tableau de cles', .9, .3, 1.7, dessus=lambda: [(-.38, .38, -.26, -.06, .863, .3)])
def _(I, r): I.bloc((0, -.15, .42), (.86, .28, .82), 'Bois', .015, ton=.9); I.bloc((0, -.15, .845), (.9, .3, .03), 'Bois clair', .008); I.bloc((0, -.03, 1.35), (.8, .04, .6), 'Bois clair', .008, ton=.7); [(I.poutre((-.3+i*.2, -.05, 1.52-k*.24), (-.3+i*.2, -.09, 1.52-k*.24), .015, .015, 'Metal', .002), I.bloc((-.3+i*.2, -.075, 1.44-k*.24), (.022, .012, .13), 'Metal', .002)) for i in range(4) for k in range(2)]
@art(MUR, 'presse a fromage', 1.0, .6, 1.4)
def _(I, r): I.bloc((0, -.3, .4), (.9, .5, .08), 'Bois', .02); pieds(I, .84, .46, .36, -.3); [I.poutre((q*.36, -.3, .44), (q*.36, -.3, 1.36), .09, .09) for q in (-1, 1)]; I.poutre((-.42, -.3, 1.3), (.42, -.3, 1.3), .12, .12); I.rond((0, -.3, .75), (0, -.3, 1.24), .05, n=8, mat='Bois clair'); I.rond((0, -.3, .45), (0, -.3, .65), .2, n=12, mat='Ble', ton=1.1); I.rond((0, -.3, .66), (0, -.3, .73), .19, n=12, mat='Bois')
@art(MUR, 'autel', 2.2, 1.0, 1.05, dessus=lambda: [(-1.0, 1.0, -.8, -.2, 1.003, .5)])
def _(I, r): I.bloc((0, -.5, .45), (1.9, .74, .9), 'Pierre', .05); I.bloc((0, -.5, .95), (2.2, .92, .1), 'Pierre', .03, ton=1.05); I.bloc((0, -.965, .7), (.9, .016, .56), 'Volet rouge', .003)
@art(MUR, 'peaux en pile', 1.2, .8, .6)
def _(I, r): [I.bloc((r.uniform(-.04, .04), -.42, .04+i*.065), (1.05-.03*i, .68, .055), r.choice(('Tissu', 'Bois clair', 'Automne')), .02, (0, 0, r.uniform(-.06, .06)), ton=I.ton(.6, .95)) for i in range(8)]
@art(MUR, 'evier', 1.1, .6, .95, dessus=lambda: [(-.5, -.1, -.5, -.08, .903, .4)])
def _(I, r): I.bloc((0, -.29, .4), (1.04, .52, .78), 'Pierre', .04, ton=.85); I.bloc((0, -.29, .85), (1.1, .58, .1), 'Pierre', .03); I.bloc((.24, -.29, .895), (.5, .4, .02), 'Eau', .004); [I.bloc((.24, y, .92), (.58, .05, .05), 'Pierre', .012) for y in (-.51, -.07)]
@art(MUR, 'roues de charrette', 1.38, .6, 1.3)
def _(I, r):
    from batiments import roue
    with I.dans(T((0, -.26, .035)) @ R(-.14, 4, 'X')): roue(I, -.06, 0, .57, .55)
    with I.dans(T((.1, -.46, .03)) @ R(-.14, 4, 'X')): roue(I, .1, 0, .44, .42)
@art(MUR, 'marmites', 1.1, .55, .6)
def _(I, r): [(I.tour([(.13*k, .03), (.24*k, .12*k), (.25*k, .3*k), (.2*k, .4*k)], 11, 'Metal', (x, -.28, 0)), I.tour([(.18*k, 0), (.18*k, .01)], 11, m, (x, -.28, .385*k))) for x, k, m in ((-.28, 1, 'Creux'), (.28, .9, 'Feuillage'))]

# ------------------------------------------------ au milieu de la pièce
def tabouret(I, x, y, z=0): z += .004; I.tour([(.17, .42), (.175, .46)], 9, 'Bois clair', (x, y, z), ton=I.ton(.7, .95)); [I.poutre((x+math.cos(a)*.15, y+math.sin(a)*.15, z+.002), (x+math.cos(a)*.1, y+math.sin(a)*.1, z+.418), .04, .04) for a in (.5, 2.6, 4.7)]
@art(LIBRE, 'table et chaises', 1.75, 2.1, 1.0, sous=[(-.45, .45, -.2, .2, .005, .45)], dessus=lambda: [(-.66, .66, -.36, .36, .783, .5)])
def _(I, r):
    plateau(I, 1.45, .85, .78); pieds(I, 1.3, .72, .72)
    for x, y, a in ((-.32, -.66, math.pi), (.36, -.7, math.pi+.2), (-.3, .68, .1), (.38, .66, -.15)):
        with I.dans(T((x, y, 0)) @ R(a, 4, 'Z')): chaise(I)
@art(LIBRE, 'petite table', 1.5, 1.6, .8, dessus=lambda: [(-.4, .4, -.36, .36, .763, .5)])
def _(I, r): I.tour([(.5, .71), (.5, .76)], 14, 'Bois clair', ton=.85); I.poutre((0, 0, .05), (0, 0, .71), .12, .12); [I.poutre((0, 0, .06), (math.cos(a)*.32, math.sin(a)*.32, .04), .08, .06) for a in (.4, 1.97, 3.54, 5.11)]; [tabouret(I, math.cos(a)*.62, math.sin(a)*.62) for a in (.6+r.uniform(0, .4), 2.7, 4.6)]
@art(LIBRE, 'longue table', 2.2, 1.75, .8, sous=[(-.68, .68, -.36, .36, .005, .2)], dessus=lambda: [(-.95, .95, -.34, .34, .783, .5)])
def _(I, r): plateau(I, 2.1, .8, .78, n=4); [I.bloc((q*.8, 0, .36), (.1, .62, .71), 'Bois', .02) for q in (-1, 1)]; I.bloc((0, 0, .3), (1.5, .08, .12), 'Bois', .015); [(I.bloc((0, q*.68, .43), (2.0, .3, .06), 'Bois clair', .02, ton=.8), [I.bloc((k*.75, q*.68, .2), (.09, .26, .4), 'Bois', .015) for k in (-1, 1)]) for q in (-1, 1)]
@art(LIBRE, 'comptoir', 2.5, .75, 1.12, sous=[(-1.05, 1.05, -.2, .25, .523, .45)], dessus=lambda: [(-1.18, 1.18, -.27, .27, 1.103, .55)])
def _(I, r): n = 9; [I.bloc((-1.2+(i+.5)*2.4/n, -.29, .51), (2.4/n-.012, .05, 1.0), 'Bois clair', .01, ton=I.ton(.6, .88)) for i in range(n)]; I.bloc((0, 0, 1.06), (2.5, .72, .08), 'Bois', .025, ton=1.1); [I.bloc((q*1.16, .02, .51), (.08, .54, 1.0), 'Bois', .015) for q in (-1, 1)]; I.bloc((0, .04, .5), (2.22, .48, .04), 'Bois clair', .005, ton=.7)
@art(LIBRE, 'tour de potier', 1.15, 1.25, .95)
def _(I, r): I.rond((0, .1, .14), (0, .1, .24), .42, n=16, mat='Pierre'); I.rond((0, .1, .24), (0, .1, .74), .05, n=8, mat='Bois'); I.rond((0, .1, .74), (0, .1, .78), .2, n=14, mat='Bois clair'); I.tour([(.08, 0), (.13, .08), (.11, .16), (.09, .16), (.1, .09)], 12, 'Terre', (0, .1, .781), ton=1.2); [I.poutre((q*.5, .1, .002), (q*.5, .1, .66), .08, .08) for q in (-1, 1)]; [I.bloc((q*.38, .1, .63), (.3, .5, .05), 'Bois clair', .01) for q in (-1, 1)]; I.bloc((0, -.5, .46), (.6, .22, .05), 'Bois clair', .015); [I.poutre((q*.24, -.5, .002), (q*.24, -.5, .435), .06, .06) for q in (-1, 1)]
@art(LIBRE, 'billot', .8, .8, 1.2)
def _(I, r): I.rond((0, 0, .002), (0, 0, .82), .34, n=12, mat='Bois clair', ton=.8); I.bloc((.08, .02, .9), (.24, .03, .16), 'Metal', .004, (0, 0, .5)); I.poutre((.17, .08, .97), (.02, -.02, 1.12) if False else (.3, .15, 1.0), .035, .035); I.boule((-.13, -.08, .89), (.15, .1, .07), 'Volet rouge', 2, .08)
@art(LIBRE, 'alambic', 1.3, .8, 1.75)
def _(I, r): I.bloc((-.3, 0, .2), (.62, .62, .4), 'Pierre', .04); I.bloc((-.3, -.315, .2), (.28, .012, .22), 'Braise', .003); I.tour([(.2, 0), (.28, .16), (.26, .34), (.1, .48), (.08, .62)], 14, 'Tuile', (-.3, 0, .402), lisse=True, ton=1.1); I.boule((-.3, 0, 1.13), .17, 'Tuile', 2, ton=1.1); I.rond((-.3, 0, 1.25), (.02, 0, 1.42), .055, .04, 9, 'Tuile', ton=1.1); I.rond((.02, 0, 1.42), (.34, 0, .96), .04, .03, 9, 'Tuile', ton=1.1); I.tour([(.2, .002), (.23, .7)], 12, 'Bois clair', (.38, 0, 0), ton=.8); I.tour([(.2, 0), (.2, .01)], 12, 'Eau', (.38, 0, .685)); I.tour([(.05, 0), (.09, .06), (.08, .14), (.03, .2), (.03, .26)], 9, 'Volet vert', (.38, 0, .7), ton=1.3)
@art(LIBRE, 'metier et rouleaux', 1.6, .9, 1.06, dessus=lambda: [(-.7, .25, -.36, .36, .923, .4)])
def _(I, r): plateau(I, 1.6, .85, .92); pieds(I, 1.5, .74, .86); [I.rond((.42+i*.13, -.36, .985), (.42+i*.13, .36, .985), .06, n=10, mat=m) for i, m in enumerate(('Volet bleu', 'Volet rouge', 'Lavande'))]
@art(LIBRE, 'pupitres', 1.05, 1.0, .8)
def _(I, r): I.bloc((0, -.2, .68), (1.0, .42, .04), 'Bois clair', .01, (.18, 0, 0), ton=.8); [I.bloc((q*.44, -.2, .33), (.06, .34, .64), 'Bois', .012) for q in (-1, 1)]; I.bloc((0, .28, .4), (1.0, .26, .05), 'Bois clair', .015, ton=.8); [I.bloc((q*.4, .28, .185), (.06, .22, .37), 'Bois', .012) for q in (-1, 1)]; I.bloc((-.22, -.22, .73), (.26, .19, .018), r.choice(ETOFFES), .004, (.18, 0, r.uniform(-.2, .2))); I.bloc((.24, -.2, .728), (.24, .2, .01), 'Creux', .002, (.18, 0, r.uniform(-.2, .2)))
@art(LIBRE, 'fauteuil', .75, 1.05, 1.3)
def _(I, r): from mobilier import fauteuil; fauteuil(I, 0, -.05, 0)
@art(LIBRE, 'meules', 1.7, 1.7, 1.6)
def _(I, r): I.tour([(.72, .002), (.7, .5)], 16, 'Bois', ton=.85); I.rond((0, 0, .5), (0, 0, .68), .66, n=18, mat='Pierre'); I.rond((0, 0, .69), (0, 0, .87), .62, n=18, mat='Pierre', ton=1.05); I.tour([(.12, 0), (.36, .4)], 4, 'Bois clair', (0, 0, 1.02), ang=math.pi/4, ton=.8); [I.poutre((x, y, .5), (x*.55, y*.55, 1.25), .06, .06) for x, y in ((.55, .5), (-.55, .5), (.55, -.5), (-.55, -.5))]; I.tour([(.3, 0), (.3, .012)], 4, 'Ble', (0, 0, 1.4), ang=math.pi/4); I.bloc((0, -.76, .4), (.3, .16, .3), 'Bois clair', .02)
@art(LIBRE, 'bancs d eglise', 2.5, .75, .95)
def _(I, r): I.bloc((0, -.08, .44), (2.5, .36, .05), 'Bois clair', .015, ton=.75); I.bloc((0, .14, .74), (2.5, .05, .38), 'Bois clair', .01, (-.1, 0, 0), ton=.7); [I.bloc((q*1.18, .0, .46), (.07, .5, .9), 'Bois', .02) for q in (-1, 1)]
@art(LIBRE, 'globe', .7, .7, 1.2)
def _(I, r): [I.poutre((math.cos(a)*.22, math.sin(a)*.22, .002), (math.cos(a)*.1, math.sin(a)*.1, .55), .045, .045) for a in (0, 2.09, 4.19)]; I.tour([(.12, .54), (.12, .58)], 9, 'Bois'); I.boule((0, 0, .87), .26, 'Volet bleu', 3, ton=[(1, 1, 1) if (i*7) % 11 > 4 else (1.1, 1.05, .75) for i in range(1280)]); n = 14; [I.poutre((math.cos(i/n*math.tau)*.3, 0, .87+math.sin(i/n*math.tau)*.3), (math.cos((i+1)/n*math.tau)*.3, 0, .87+math.sin((i+1)/n*math.tau)*.3), .022, .03, 'Ble', .003) for i in range(n)]
@art(LIBRE, 'enclume', .95, .6, 1.0)
def _(I, r): I.bloc((0, 0, .27), (.5, .5, .54), 'Bois', .05); I.bloc((0, 0, .68), (.62, .26, .26), 'Metal', .04, haut=(1.15, 1)); I.poutre((.34, 0, .75), (.46, 0, .77), .14, .14, 'Metal', .03, haut=(.3, .3))

# ------------------------------------------------ accroché au mur (largeur, épaisseur, hauteur, hauteur du bas)
@art(MURAL, 'tableau', .72, .07, .58, 1.45)
def _(I, r): m = r.choice(('Volet bleu', 'Volet vert', 'Automne', 'Lavande')); I.bloc((0, -.02, .29), (.62, .03, .48), m, .004, ton=.9); I.bloc((0, -.037, .2), (.6, .006, .16), 'Feuillage', .001); I.boule((.14, -.036, .38), (.06, .008, .06), 'Ble', 1); [I.bloc((q*.33, -.035, .29), (.06, .05, .58), 'Bois', .012) for q in (-1, 1)]; [I.bloc((0, -.035, .29+q*.26), (.6, .05, .06), 'Bois', .012) for q in (-1, 1)]
@art(MURAL, 'portrait', .56, .07, .72, 1.4)
def _(I, r): I.bloc((0, -.02, .36), (.46, .03, .62), 'Volet vert', .004, ton=.6); I.boule((0, -.038, .42), (.09, .012, .11), 'Tissu', 2, ton=.95); I.bloc((0, -.038, .19), (.28, .01, .2), r.choice(('Volet rouge', 'Volet bleu', 'Bois')), .003, haut=(.6, 1)); I.bloc((0, -.041, .53), (.2, .012, .07), 'Bois', .004); [I.bloc((q*.25, -.035, .36), (.06, .05, .72), 'Ble', .012, ton=.8) for q in (-1, 1)]; [I.bloc((0, -.035, .36+q*.33), (.44, .05, .06), 'Ble', .012, ton=.8) for q in (-1, 1)]
@art(MURAL, 'etagere murale', 1.0, .26, .5, 1.5, dessus=lambda: [(-.46, .46, -.23, -.03, .053, .32)])
def _(I, r): I.bloc((0, -.13, .03), (1.0, .25, .04), 'Bois clair', .008, ton=.8); [I.poutre((q*.38, -.02, -.1), (q*.38, -.2, .008), .04, .04) for q in (-1, 1)]
@art(MURAL, 'pateres et manteaux', 1.15, .2, 1.15, .75)
def _(I, r): I.bloc((0, -.02, 1.08), (1.1, .035, .12), 'Bois', .01); [I.poutre((x, -.04, 1.06), (x, -.11, 1.1), .03, .03) for x in (-.4, 0, .4)]; [(I.tour([(.13, 0), (.12, .4), (.09, .72), (.03, .84)], 8, m, (x, -.12 if False else -.115, 1.04-.86), ton=I.ton(.8, 1)) if False else I.bloc((x, -.1, 1.04-h/2), (.26, .13, h), m, .05, haut=(.55, .8), ton=I.ton(.8, 1))) for x, m, h in ((-.4, r.choice(ETOFFES), .9), (0, r.choice(ETOFFES), .62), (.4, 'Bois clair', .98))]
@art(MURAL, 'casseroles', 1.2, .16, .6, 1.4)
def _(I, r): I.poutre((-.58, -.05, .54), (.58, -.05, .54), .04, .04, 'Metal', .006); [(I.poutre((x, -.07, .52), (x, -.075, .3), .025, .015, 'Metal', .003), I.rond((x, -.04, .3-k), (x, -.14, .3-k), k, n=11, mat=m, ton=1.1)) for x, k, m in ((-.44, .1, 'Metal'), (-.17, .13, 'Tuile'), (.13, .1, 'Tuile'), (.42, .13, 'Metal'))]
@art(MURAL, 'outils', 1.25, .12, .75, 1.3)
def _(I, r): I.bloc((0, -.02, .68), (1.22, .035, .1), 'Bois', .01); [(I.poutre((-.5+i*.2, -.065, .12), (-.5+i*.2, -.065, .7), .035, .035, 'Bois clair', .006), I.bloc((-.5+i*.2, -.065, .1), ((.16, .09, .12, .05, .14, .1)[i], .05, (.08, .16, .05, .2, .06, .12)[i]), 'Metal', .008)) for i in range(6)]
@art(MURAL, 'carte', 1.15, .06, .8, 1.25)
def _(I, r): I.bloc((0, -.018, .4), (1.05, .02, .7), 'Tissu', .003, ton=1.02); [I.rond((-.56, -.025, z), (.56, -.025, z), .024, n=7, mat='Bois') for z in (.05, .76)]; [I.boule((r.uniform(-.38, .38), -.03, r.uniform(.2, .6)), (r.uniform(.05, .13), .005, r.uniform(.04, .09)), r.choice(('Feuillage', 'Volet vert', 'Automne')), 1) for _ in range(4)]; I.poutre((-.45, -.031, .25), (.1, -.031, .45), .02, .004, 'Volet bleu', .001); I.poutre((.1, -.031, .45), (.46, -.031, .3), .02, .004, 'Volet bleu', .001)
@art(MURAL, 'miroir', .5, .06, .66, 1.35)
def _(I, r): I.boule((0, -.02, .33), (.2, .012, .28), 'Vitre', 2); n = 14; p = [(math.cos(i/n*math.tau)*.22, -.03, .33+math.sin(i/n*math.tau)*.3) for i in range(n)]; [I.poutre(p[i], p[(i+1) % n], .045, .035, 'Bois', .006) for i in range(n)]
@art(MURAL, 'tapisserie', 1.2, .06, 1.35, .95)
def _(I, r): m, n = r.sample(ETOFFES[:3]+ETOFFES[4:], 2); I.rond((-.6, -.03, 1.3), (.6, -.03, 1.3), .025, n=7, mat='Bois'); I.bloc((0, -.02, .66), (1.08, .018, 1.24), m, .003); I.bloc((0, -.032, .66), (.9, .006, 1.06), n, .001); I.bloc((0, -.037, .66), (.4, .004, .4), 'Ble', .001, (0, math.pi/4, 0)); [I.bloc((-.5+i*.1, -.02, .0), (.05, .014, .09), 'Ble', .002) for i in range(11)]
@art(MURAL, 'tableau noir', 2.2, .08, 1.2, .95)
def _(I, r): I.bloc((0, -.028, .6), (2.06, .03, 1.06), 'Creux', .003, ton=1.6); [I.bloc((q*1.06, -.035, .6), (.07, .05, 1.2), 'Bois', .01) for q in (-1, 1)]; [I.bloc((0, -.035, .6+q*.565), (2.05, .05, .07), 'Bois', .01) for q in (-1, 1)]; [I.bloc((-.6+.02*k, -.043, .95-k*.2), (r.uniform(.5, .8), .005, .022), 'Tissu', .001, ton=1.2) for k in range(4)]; [I.poutre((.3+math.cos(a)*.22, -.043, .6+math.sin(a)*.22), (.3+math.cos(a+.52)*.22, -.043, .6+math.sin(a+.52)*.22), .018, .005, 'Tissu', .001, ton=1.2) for a in [i*.5236 for i in range(12)]]
def luth(I, x, y, z, k=1, a=0, m='Bois clair'):
    with I.dans(T((x, y, z)) @ R(a, 4, 'Y')): I.boule((0, 0, 0), (.17*k, .06*k, .22*k), m, 2, ton=1.05); I.bloc((0, -.03*k, .39*k), (.055*k, .03*k, .4*k), 'Bois', .008); I.bloc((0, -.02*k, .63*k), (.09*k, .04*k, .12*k), 'Bois', .01); I.boule((0, -.056*k, .02*k), (.05*k, .012*k, .05*k), 'Creux', 1)
@art(MURAL, 'instruments', 1.3, .2, .95, 1.15)
def _(I, r): I.bloc((0, -.02, .88), (1.26, .035, .1), 'Bois', .01); luth(I, -.42, -.1, .3, .85, .08); luth(I, .02, -.1, .28, .72, -.1, 'Automne'); I.rond((.42, -.04, .55), (.42, -.15, .55), .16, n=14, mat='Tissu'); I.rond((.42, -.035, .55), (.42, -.14, .55), .175, n=14, mat='Volet rouge', ton=.9) if False else None; I.poutre((.42, -.08, .7), (.42, -.045, .86), .012, .012, 'Bois', .002); I.poutre((.22, -.08, .12), (.62, -.08, .2), .035, .035, 'Bois', .008); I.poutre((.24, -.08, .02), (.6, -.08, .02), .03, .03, 'Metal', .006)
@art(MURAL, 'harnais', 1.02, .18, 1.1, .85)
def _(I, r): [I.poutre((x, -.02, .95), (x, -.13, 1.0), .05, .05) for x in (-.26, .26)]; [(lambda n, x, ra: [I.poutre((x+math.cos(i/n*math.tau)*ra*.75, -.1, .68+math.sin(i/n*math.tau)*ra), (x+math.cos((i+1)/n*math.tau)*ra*.75, -.1, .68+math.sin((i+1)/n*math.tau)*ra), .06 if x < 0 else .03, .06 if x < 0 else .03, 'Bois' if x < 0 else 'Metal', .01) for i in range(n)])(12, x, ra) for x, ra in ((-.26, .27), (.26, .24))]; I.poutre((.26, -.1, .44), (.3, -.08, .05), .035, .02, 'Bois', .005)
@art(MURAL, 'peau tendue', 1.15, .08, 1.3, .8)
def _(I, r): [I.poutre((q*.54, -.03, .02), (q*.54, -.03, 1.28), .05, .05) for q in (-1, 1)]; [I.poutre((-.5, -.03, z), (.5, -.03, z), .05, .04) for z in (.05, 1.25)]; n = 12; ray = [1, .82, .95, .8, .98, .84]*2; I.ajoute([(math.cos(i/n*math.tau)*.4*ray[i], y, .65+math.sin(i/n*math.tau)*.5*ray[i]) for y in (-.05, -.035) for i in range(n)], [list(range(n)), list(range(n, 2*n))[::-1]]+[[i, (i+1) % n, n+(i+1) % n, n+i] for i in range(n)], r.choice(('Tissu', 'Automne', 'Bois clair')), .85)
@art(MURAL, 'trophee', .8, .4, .8, 1.4)
def _(I, r): I.bloc((0, -.025, .28), (.34, .05, .46), 'Bois', .02, haut=(.7, 1)); I.boule((0, -.14, .3), (.09, .12, .13), 'Bois clair', 2, ton=.85); I.boule((0, -.27, .23), (.06, .09, .06), 'Bois clair', 2, ton=.9); I.boule((0, -.35, .24), .025, 'Creux', 1); [(I.poutre((q*.05, -.12, .41), (q*.2, -.1, .58), .03, .03, 'Tissu', .006, ton=.8), I.poutre((q*.2, -.1, .58), (q*.32, -.12, .74), .025, .025, 'Tissu', .005, ton=.8), I.poutre((q*.2, -.1, .58), (q*.12, -.12, .74), .02, .02, 'Tissu', .004, ton=.8), I.bloc((q*.11, -.13, .37), (.09, .03, .05), 'Bois clair', .008)) for q in (-1, 1)]
@art(MURAL, 'filet et flotteurs', 1.5, .12, .95, 1.1)
def _(I, r): I.poutre((-.68, -.04, .9), (.68, -.04, .9), .04, .04); [I.poutre((-.6+i*.2, -.05, .88), (-.6+i*.2+.12*(1 if i % 2 else -1), -.05, .1+.05*(i % 3)), .012, .012, 'Tissu', .002) for i in range(7)]; [I.poutre((-.56, -.055, .72-k*.17), (.56, -.055, .7-k*.17), .012, .012, 'Tissu', .002) for k in range(4)]; [I.boule((-.5+i*.33, -.075, .1), .04, m, 1) for i, m in enumerate(('Volet rouge', 'Tissu', 'Volet rouge', 'Tissu'))]
@art(MURAL, 'arcs et fleches', 1.35, .16, 1.0, 1.05)
def _(I, r):
    for x in (-.42, -.1): p = [(x+.17*math.sin(k/6*math.pi), -.05, .05+k*.15) for k in range(7)]; [I.poutre(p[k], p[k+1], .03, .03, 'Bois clair', .006) for k in range(6)]; I.poutre(p[0], p[6], .006, .006, 'Tissu', .001)
    I.rond((.42, -.08, .2), (.46, -.08, .68), .07, .08, 9, 'Bois'); [I.poutre((.44+q*.03, -.08+w*.03, .68), (.45+q*.035, -.08+w*.03, .88), .012, .012, 'Bois clair', .002) for q in (-1, 1) for w in (-1, 1)]; [I.bloc((.45+q*.035, -.08+w*.03, .9), (.03, .012, .08), 'Volet rouge' if q > 0 else 'Tissu', .002) for q in (-1, 1) for w in (-1, 1)]
@art(MURAL, 'affiche', .56, .03, .72, 1.3)
def _(I, r): I.bloc((0, -.01, .36), (.5, .012, .66), 'Tissu', .002, (0, r.uniform(-.05, .05), 0), ton=1.1); I.bloc((0, -.019, .52), (.32, .004, .06), 'Bois', .001); [I.bloc((0, -.019, .36-k*.07), (r.uniform(.2, .38), .004, .018), 'Creux', .001) for k in range(4)]; I.boule((0, -.02, .665), .012, 'Metal', 1)
@art(MURAL, 'fers a cheval', .9, .06, .6, 1.4)
def _(I, r): I.bloc((0, -.015, .5), (.86, .028, .1), 'Bois', .008); [[I.poutre((-.3+i*.2+math.cos(a)*.07, -.04, .34-k*.22+math.sin(a)*.08), (-.3+i*.2+math.cos(a+.7)*.07, -.04, .34-k*.22+math.sin(a+.7)*.08), .026, .018, 'Metal', .004) for a in (-.7, 0, .7, 1.4, 2.1, 2.8, 3.5)][:6] for i in range(4) for k in range(2)]
@art(MURAL, 'couronnes sechees', 1.0, .14, .5, 1.45)
def _(I, r): [[I.boule((x+math.cos(a)*.17, -.06, .25+math.sin(a)*.17), (.055, .045, .055), m if k % 3 else 'Lavande', 1, .2, ton=I.ton(.8, 1.1)) for k, a in enumerate([i/11*math.tau for i in range(11)])] for x, m in ((-.25, 'Feuillage'), (.25, 'Automne'))]
@art(MURAL, 'lanterne murale', .3, .42, .55, 1.6)
def _(I, r): from batiments import lanterne; I.bloc((0, -.015, .4), (.1, .03, .2), 'Metal', .006); I.poutre((0, -.03, .46), (0, -.26, .46), .03, .03, 'Metal', .004); lanterne_p(I, 0, -.24, .42)
def lanterne_p(I, x, y, z, k=.62): I.poutre((x, y, z-.02), (x, y, z+.03), .015, .015, 'Metal', .002); I.bloc((x, y, z-.04), (.26*k, .26*k, .05), 'Metal', .012, haut=(.7, .7)); I.bloc((x, y, z-.16), (.18*k, .18*k, .2), 'Lumiere', .012, ton=1); I.bloc((x, y, z-.28), (.26*k, .26*k, .03), 'Metal', .008); [I.poutre((x+a*.1*k, y+c*.1*k, z-.265), (x+a*.1*k, y+c*.1*k, z-.065), .014, .014, 'Metal', .002) for a in (-1, 1) for c in (-1, 1)]

# ------------------------------------------------ pendu aux poutres (rayon, longueur)
def fil(I, z0, z1): I.poutre((0, 0, z0), (0, 0, z1), .01, .01, 'Tissu', .001, ton=.7)
@art(PLAFOND, 'herbes', .19, .62)
def _(I, r): fil(I, -.12, .02); m = r.choice(('Lavande', 'Feuillage', 'Feuillage', 'Ble', 'Automne', 'Volet rouge')); I.tour([(.02, 0), (.025, .12)], 6, 'Bois clair', (0, 0, -.24)); [I.boule((math.cos(a)*.065, math.sin(a)*.065, -.4+r.uniform(-.06, .06)), (.06, .06, .13), m, 1, .2, ton=I.ton(.75, 1.1), lisse=False) for a in (0, 1.05, 2.1, 3.15, 4.2, 5.25)]
@art(PLAFOND, 'tresse d ail', .12, .75)
def _(I, r): fil(I, -.1, .02); [I.boule((.04*(1 if k % 2 else -1), 0, -.16-k*.08), (.045, .045, .042), 'Tissu', 1, ton=I.ton(1, 1.25)) for k in range(7)]
@art(PLAFOND, 'jambon', .16, .6)
def _(I, r): fil(I, -.12, .02); I.rond((0, 0, -.24), (0, 0, -.12), .03, .022, 7, 'Tissu', ton=1.1); I.boule((0, 0, -.38), (.12, .1, .17), 'Volet rouge', 2, .05, ton=I.ton(.8, 1))
@art(PLAFOND, 'saucisses', .14, .6)
def _(I, r): fil(I, -.08, .02); [I.boule((q*.05, 0, -.14-k*.12), (.026, .026, .062), 'Tuile', 1, ton=I.ton(.7, .95)) for k in range(4) for q in (-1, 1)]
@art(PLAFOND, 'chandelles', .32, .5)
def _(I, r): [I.poutre((x, 0, -.14), (x, 0, .02), .01, .01, 'Tissu', .001) for x in (-.24, .24)]; I.poutre((-.28, 0, -.15), (.28, 0, -.15), .03, .03, 'Bois clair', .006); [(I.poutre((-.24+i*.08, 0, -.21), (-.24+i*.08, 0, -.165), .006, .006, 'Tissu', .001), I.tour([(.018, 0), (.013, .2)], 7, 'Tissu', (-.24+i*.08, 0, -.41), ton=I.ton(1.05, 1.25))) for i in range(7)]
@art(PLAFOND, 'lampion', .2, .6)
def _(I, r): fil(I, -.2, .02); m = r.choice(('Volet rouge', 'Automne', 'Volet bleu', 'Lumiere')); I.tour([(.06, 0), (.15, .08), (.16, .16), (.13, .25), (.05, .31)], 10, m, (0, 0, -.52)); [I.tour([(.065, 0), (.065, .02)], 10, 'Bois', (0, 0, z)) for z in (-.54, -.21)]
@art(PLAFOND, 'panier pendu', .22, .6)
def _(I, r): [I.poutre((a*.15, c*.15, -.3), (0, 0, -.05), .008, .008, 'Tissu', .001) for a in (-1, 1) for c in (-1, 1)]; fil(I, -.05, .02); I.tour([(.14, 0), (.2, .17), (.17, .17), (.12, .06)], 11, 'Ble', (0, 0, -.48), ton=.8); [I.boule((math.cos(a)*.07, math.sin(a)*.07, -.33+.012*a), .05, r.choice(('Volet rouge', 'Automne', 'Feuillage')), 1) for a in (0, 1.6, 3.1, 4.7)]
@art(PLAFOND, 'lustre', .62, .75)
def _(I, r): n = 10; p = [(math.cos(i/n*math.tau)*.5, math.sin(i/n*math.tau)*.5, -.62) for i in range(n)]; [I.poutre([p[i][0], p[i][1], p[i][2]+.003*(i % 2)], [p[(i+1) % n][0], p[(i+1) % n][1], p[i][2]+.003*(i % 2)], .07, .08, 'Bois', .012) for i in range(n)]; [I.poutre((p[i][0], p[i][1], p[i][2]-.004*i-.004), (p[i+5][0], p[i+5][1], p[i][2]-.004*i-.004), .05, .05, 'Bois clair', .008) for i in (0, 2)]; [bougie(I, p[i][0], p[i][1], -.58) for i in range(0, n, 2)]; [I.poutre(p[i], (0, 0, -.12), .012, .012, 'Metal', .002) for i in (0, 3, 6)]; I.poutre((0, 0, -.13), (0, 0, .02), .018, .018, 'Metal', .002)
@art(PLAFOND, 'fioles pendues', .2, .6)
def _(I, r): [(I.poutre((x, y, -.2-k), (x, y, .02), .008, .008, 'Tissu', .001), I.tour([(.02, 0), (.055, .04), (.05, .1), (.018, .14), (.02, .17)], 8, m, (x, y, -.36-k), ton=1.2)) for x, y, k, m in ((-.1, 0, 0, 'Volet vert'), (.09, .06, .12, 'Lavande'), (.05, -.1, .05, 'Lumiere'))]
@art(PLAFOND, 'echarpes', .3, .7)
def _(I, r): I.poutre((-.27, 0, -.06), (.27, 0, -.06), .03, .03, 'Bois clair', .006); [I.poutre((x, 0, -.05), (x, 0, .02), .01, .01, 'Tissu', .001) for x in (-.24, .24)]; [I.bloc((-.18+i*.12, 0, -.34-.03*(i % 2)), (.1, .05, .52), r.choice(ETOFFES), .02) for i in range(4)]

# ------------------------------------------------ petites choses, sur les meubles (rayon, hauteur)
def bougie(I, x, y, z): I.tour([(.055, 0), (.045, .018)], 8, 'Metal', (x, y, z)); I.tour([(.02, 0), (.018, .12)], 7, 'Tissu', (x, y, z+.018), ton=1.2); I.boule((x, y, z+.165), (.012, .012, .03), 'Lumiere', 1, ton=1)
def petit(nom, r, h): return art(PETIT, nom, r, h)
@petit('chope', .085, .15)
def _(I, r): I.tour([(.05, 0), (.058, .13)], 8, 'Bois clair', ton=I.ton(.7, .95)); I.tour([(.046, 0), (.044, .012)], 8, 'Tissu', (0, 0, .13), ton=1.2); I.poutre((.066, 0, .03), (.066, 0, .1), .016, .04, 'Bois', .003)
@petit('bougie', .06, .2)
def _(I, r): bougie(I, 0, 0, 0)
@petit('bol', .085, .07)
def _(I, r): I.tour([(.035, 0), (.075, .055), (.066, .055), (.05, .035)], 10, r.choice(('Bois clair', 'Tuile', 'Volet bleu')))
@petit('assiette garnie', .13, .09)
def _(I, r): I.tour([(.07, 0), (.12, .018)], 12, 'Tissu', ton=1.1); I.boule((-.03, .01, .05), (.055, .04, .032), 'Chaume', 1); I.boule((.05, -.03, .042), .026, 'Volet rouge', 1); I.boule((.04, .045, .042), .025, 'Feuillage', 1)
@petit('pain', .17, .12)
def _(I, r): I.boule((0, 0, .055), (.155, .075, .055), 'Chaume', 2, ton=I.ton(.75, 1)); [I.bloc((x, 0, .108), (.016, .07, .01), 'Terre', .002, (0, 0, .5)) for x in (-.06, 0, .06)]
@petit('miche', .12, .13)
def _(I, r): I.boule((0, 0, .06), (.11, .11, .062), 'Chaume', 2, ton=I.ton(.75, 1)); [I.bloc((0, 0, .122), (.12, .014, .008), 'Terre', .002, (0, 0, a)) for a in (0, 1.57)]
@petit('fromage', .12, .1)
def _(I, r): I.tour([(.105, 0), (.11, .04), (.1, .085)], 12, 'Ble', ton=I.ton(.95, 1.15))
@petit('pommes', .1, .13)
def _(I, r): [I.boule((x, y, z), .038, r.choice(('Volet rouge', 'Feuillage', 'Automne')), 1) for x, y, z in ((-.045, -.03, .038), (.045, -.03, .038), (0, .05, .038), (0, 0, .1))]
@petit('bouteille', .05, .3)
def _(I, r): I.tour([(.042, 0), (.045, .15), (.016, .21), (.017, .27)], 9, r.choice(('Volet vert', 'Bois', 'Tuile')), ton=.9); I.tour([(.013, 0), (.013, .02)], 6, 'Bois clair', (0, 0, .271))
@petit('fiole', .06, .2)
def _(I, r): I.tour([(.03, 0), (.055, .035), (.048, .09), (.015, .13), (.02, .16)], 9, r.choice(('Volet vert', 'Volet bleu', 'Lavande', 'Volet rouge', 'Lumiere', 'Automne')), ton=1.15); I.tour([(.013, 0), (.013, .025)], 6, 'Bois clair', (0, 0, .161))
@petit('bocal', .07, .22)
def _(I, r): I.tour([(.06, 0), (.06, .13), (.05, .16)], 9, r.choice(('Feuillage', 'Lavande', 'Ble', 'Volet rouge', 'Automne', 'Tissu')), ton=I.ton(.8, 1.1)); I.tour([(.055, 0), (.052, .03)], 9, 'Bois clair', (0, 0, .161), ton=.8)
@petit('pot', .1, .25)
def _(I, r): k = r.uniform(.75, 1); I.tour([(.05*k, 0), (.09*k, .09*k), (.08*k, .16*k), (.045*k, .2*k), (.06*k, .24*k)], 9, r.choice(('Tuile', 'Terre battue', 'Volet bleu', 'Tuile')), ton=I.ton(.8, 1.1))
@petit('livres', .17, .17)
def _(I, r): z = 0; [(I.bloc((0, 0, z+k*.045+.02), (.24, .17, .038), r.choice(ETOFFES), .006, (0, 0, r.uniform(-.3, .3)), ton=I.ton(.75, 1.05))) for k in range(r.randint(1, 4))]
@petit('livre ouvert', .2, .05)
def _(I, r): I.bloc((0, 0, .008), (.34, .22, .014), 'Volet rouge', .003); [I.bloc((q*.08, 0, .027), (.155, .2, .02), 'Tissu', .006, (0, q*.09, 0), ton=1.2) for q in (-1, 1)]
@petit('papiers', .17, .025)
def _(I, r): [I.bloc((r.uniform(-.03, .03), r.uniform(-.03, .03), .004+k*.006), (.2, .15, .004), 'Tissu', .0005, (0, 0, r.uniform(-.6, .6)), ton=I.ton(1.02, 1.25)) for k in range(3)]
@petit('encrier et plume', .07, .24)
def _(I, r): I.tour([(.035, 0), (.04, .03), (.02, .055)], 8, 'Creux', ton=2); I.poutre((.004, 0, .05), (.045, .02, .22), .012, .003, 'Tissu', .001, ton=1.25)
@petit('parchemin', .16, .06)
def _(I, r): I.rond((-.13, 0, .026), (.13, 0, .026), .024, n=8, mat='Tissu', ton=1.1); I.rond((-.015, 0, .026), (.015, 0, .026), .028, n=8, mat='Volet rouge')
@petit('plante en pot', .14, .42)
def _(I, r): I.tour([(.055, 0), (.085, .12), (.075, .12)], 9, 'Tuile', ton=I.ton(.8, 1.1)); I.tour([(.074, 0), (.074, .008)], 9, 'Terre', (0, 0, .108), ton=.7); [I.poutre((0, 0, .11), (math.cos(a)*.07, math.sin(a)*.07, r.uniform(.24, .34)), .012, .012, 'Feuillage', .002) for a in (0, 2, 4)]; [I.boule((math.cos(a)*.07, math.sin(a)*.07, r.uniform(.25, .34)), (.055, .055, .045), m, 1, .15, lisse=False) for a, m in ((0, 'Feuillage'), (2, r.choice(('Lavande', 'Volet rouge', 'Ble', 'Feuillage'))), (4, 'Feuillage'))]
@petit('mortier', .1, .2)
def _(I, r): I.tour([(.05, 0), (.055, .02), (.085, .1), (.07, .1), (.04, .05)], 10, 'Pierre'); I.poutre((0, 0, .06), (.06, .02, .19), .028, .028, 'Bois clair', .006)
@petit('pelotes', .13, .12)
def _(I, r): [I.boule((x, y, .055), .054, r.choice(ETOFFES), 1, ton=I.ton(.9, 1.1)) for x, y in ((-.06, -.03), (.06, -.03), (0, .065))]
@petit('panier', .17, .2)
def _(I, r): I.tour([(.11, 0), (.15, .11), (.13, .11), (.09, .04)], 11, 'Ble', ton=.8); [I.boule((math.cos(a)*.06, math.sin(a)*.06, .1), .042, r.choice(('Volet rouge', 'Automne', 'Tissu', 'Feuillage')), 1) for a in (0, 1.6, 3.2, 4.8)]
@petit('bobines', .1, .09)
def _(I, r): [(I.tour([(.028, 0), (.028, .01)], 8, 'Bois clair', (x, y, 0)), I.tour([(.022, 0), (.022, .05)], 8, r.choice(ETOFFES), (x, y, .0105)), I.tour([(.028, 0), (.028, .01)], 8, 'Bois clair', (x, y, .061))) for x, y in ((-.045, -.03), (.045, -.03), (0, .045))]
@petit('cristal', .09, .24)
def _(I, r): [I.tour([(.025*k, 0), (.032*k, .12*k), (.002, .2*k)], 6, m, (x, y, 0), dx=x*.5, ton=1.3) for x, y, k, m in ((0, 0, 1.1, 'Volet bleu'), (.045, .02, .7, 'Lavande'), (-.04, -.02, .6, 'Volet bleu'))]
@petit('sablier', .06, .22)
def _(I, r): [I.tour([(.05, 0), (.05, .014)], 8, 'Bois', (0, 0, z)) for z in (0, .19)]; I.tour([(.035, 0), (.008, .085), (.035, .17)], 9, 'Ble', (0, 0, .0145), ton=1.1); [I.poutre((math.cos(a)*.042, math.sin(a)*.042, .014), (math.cos(a)*.042, math.sin(a)*.042, .19), .008, .008, 'Bois', .001) for a in (0, 2.1, 4.2)]
@petit('balance', .18, .36)
def _(I, r): I.bloc((0, 0, .015), (.16, .1, .03), 'Bois', .006); I.poutre((0, 0, .03), (0, 0, .33), .018, .018, 'Ble', .003); I.poutre((-.13, 0, .32), (.13, 0, .3), .014, .014, 'Ble', .002); [(I.poutre((q*.12, 0, .12), (q*.12, 0, .3), .004, .004, 'Metal', .001), I.tour([(.02, 0), (.045, .015)], 9, 'Ble', (q*.12, 0, .1))) for q in (-1, 1)]
@petit('courge', .15, .2)
def _(I, r): I.boule((0, 0, .088), (.13, .13, .085), 'Automne', 2, ton=I.ton(.9, 1.15)); I.poutre((0, 0, .15), (.02, 0, .2), .025, .025, 'Bois', .005)
@petit('legumes', .15, .12)
def _(I, r): [(I.rond((-.1, y, .03), (.06, y+.01, .03), .008, .028, 7, 'Automne'), I.boule((.1, y+.01, .035), (.045, .02, .02), 'Feuillage', 1)) for y in (-.06, 0, .06)]
@petit('lanterne', .1, .34)
def _(I, r): lanterne_p(I, 0, 0, .296)
@petit('outils poses', .19, .08)
def _(I, r): I.poutre((-.16, -.05, .02), (.1, -.05, .02), .026, .026, 'Bois clair', .005); I.bloc((.13, -.05, .032), (.05, .11, .06), 'Metal', .008); I.poutre((-.12, .06, .014), (.14, .08, .014), .03, .014, 'Metal', .003)
@petit('jouet', .13, .23)
def _(I, r): I.bloc((0, 0, .1), (.15, .06, .07), 'Bois clair', .015); I.bloc((.08, 0, .16), (.05, .05, .1), 'Bois clair', .012, (0, .4, 0)); [I.rond((x, y, .03), (x, y+.012*(1 if y > 0 else -1), .03), .029, n=9, mat='Volet rouge') for x in (-.05, .05) for y in (-.04, .04)]; I.bloc((-.09, 0, .12), (.03, .02, .07), 'Volet bleu', .005)
@petit('boite', .14, .15)
def _(I, r): I.bloc((0, 0, .055), (.22, .15, .11), r.choice(('Bois', 'Volet bleu', 'Volet rouge', 'Bois clair')), .01); I.bloc((0, 0, .125), (.23, .16, .028), 'Bois', .008); I.bloc((0, -.082, .1), (.03, .01, .04), 'Metal', .002)
@petit('gateau', .15, .2)
def _(I, r): I.tour([(.14, 0), (.14, .012)], 12, 'Bois clair'); I.tour([(.11, 0), (.11, .07)], 12, 'Tissu', (0, 0, .0125), ton=1.2); I.tour([(.08, 0), (.08, .06)], 12, 'Volet rouge', (0, 0, .083), ton=1.2); I.boule((0, 0, .16), .02, 'Volet rouge', 1)
@petit('bottes', .16, .3)
def _(I, r): [(I.rond((x, .05, .05), (x, .05, .28), .05, .056, 8, 'Bois', ton=.8), I.bloc((x, -.01, .035), (.09, .2, .07), 'Bois', .02, ton=.75)) for x in (-.07, .07)]
@petit('forme a chaussure', .14, .13)
def _(I, r): [(I.boule((x, -.03, .035), (.035, .1, .034), 'Bois clair', 2), I.bloc((x, .05, .07), (.045, .05, .08), 'Bois clair', .012)) for x in (-.05, .05)]
@petit('rune', .09, .11)
def _(I, r): I.boule((0, 0, .05), (.08, .06, .042), 'Pierre', 1, .1, lisse=False); I.bloc((0, -.01, .095), (.012, .05, .006), 'Volet bleu', .001, ton=1.5); I.bloc((.016, .005, .096), (.03, .01, .006), 'Volet bleu', .001, (0, 0, .7), ton=1.5)
@petit('cloche', .07, .16)
def _(I, r): I.tour([(.06, 0), (.05, .02), (.035, .08), (.012, .105)], 10, 'Ble', lisse=True); I.poutre((0, 0, .1), (0, 0, .155), .018, .018, 'Bois', .003)
@petit('oeufs', .12, .1)
def _(I, r): I.tour([(.07, 0), (.11, .05), (.09, .05), (.06, .02)], 10, 'Ble', ton=.8); [I.boule((math.cos(a)*.045, math.sin(a)*.045, .06), (.024, .024, .032), 'Tissu', 1, ton=1.2) for a in (0, 1.25, 2.5, 3.75, 5)]
@petit('partition', .19, .02)
def _(I, r): I.bloc((0, 0, .005), (.2, .26, .006), 'Tissu', .0005, (0, 0, r.uniform(-.4, .4)), ton=1.2); I.bloc((.03, .02, .012), (.2, .26, .005), 'Tissu', .0005, (0, 0, r.uniform(-.4, .4)), ton=1.1)
@petit('flute', .2, .04)
def _(I, r): I.rond((-.17, 0, .017), (.17, .03, .017), .015, n=7, mat='Bois clair')
@petit('lettres', .13, .06)
def _(I, r): [I.bloc((0, 0, .005+k*.011), (.17, .11, .009), 'Tissu', .001, (0, 0, r.uniform(-.25, .25)), ton=I.ton(1, 1.25)) for k in range(4)]; I.boule((0, 0, .047), (.014, .014, .005), 'Volet rouge', 1)

# ------------------------------------------------ posé par terre (rayon, hauteur)
def sol(nom, r, h, **k): return art(SOL, nom, r, h, **k)
@sol('seau', .18, .34)
def _(I, r): I.tour([(.12, .002), (.16, .28)], 10, 'Bois clair', ton=[I.ton(.65, .9) for _ in range(12)]); I.tour([(.148, 0), (.15, .04)], 10, 'Metal', (0, 0, .16)); I.tour([(.14, 0), (.14, .01)], 10, r.choice(('Eau', 'Creux')), (0, 0, .273))
@sol('sac', .27, .62)
def _(I, r): sac(I, 0, 0, .002, r, r.uniform(.8, 1.05))
@sol('sac ouvert', .28, .5)
def _(I, r): I.tour([(.2, .002), (.25, .16), (.23, .34), (.25, .42), (.2, .4)], 10, 'Tissu', ton=.95); I.boule((0, 0, .37), (.19, .19, .07), r.choice(('Ble', 'Automne', 'Tissu', 'Volet rouge', 'Feuillage')), 2, .15)
@sol('buches', .3, .28)
def _(I, r): [I.rond((-.22, y, z), (.22, y+r.uniform(-.03, .03), z), .062, n=7, mat='Bois clair', ton=I.ton(.6, .95)) for y, z in ((-.13, .064), (0, .064), (.13, .064), (-.065, .175), (.07, .175))]
@sol('corbeille', .3, .34)
def _(I, r): I.tour([(.2, .002), (.27, .24), (.24, .24), (.18, .1)], 12, 'Ble', ton=.75); [I.boule((math.cos(a)*.11, math.sin(a)*.11, .23), .08, r.choice(ETOFFES), 1, .1) for a in (0, 1.3, 2.6, 3.9, 5.2)]
@sol('grande plante', .3, .95)
def _(I, r): I.tour([(.13, .002), (.19, .26), (.17, .26)], 10, 'Tuile'); I.tour([(.168, 0), (.168, .01)], 10, 'Terre', (0, 0, .236), ton=.7); [I.poutre((0, 0, .24), (math.cos(a)*.13, math.sin(a)*.13, .6), .02, .02, 'Feuillage', .003) for a in (0, 1.5, 3, 4.5)]; [I.boule((math.cos(a)*.13, math.sin(a)*.13, .6+q), (.13, .13, .12), 'Feuillage' if k else r.choice(('Volet rouge', 'Lavande', 'Ble')), 2, .16, ton=I.ton(.85, 1.15)) for k, (a, q) in enumerate(((0, .1), (1.5, .02), (3, .14), (4.5, 0)))]
@sol('pile de livres', .2, .5)
def _(I, r): [I.bloc((r.uniform(-.015, .015), r.uniform(-.015, .015), .026+k*.05), (.27, .2, .046), r.choice(ETOFFES+('Bois',)), .006, (0, 0, r.uniform(-.25, .25)), ton=I.ton(.7, 1.05)) for k in range(r.randint(4, 9))]
@sol('caisse', .455, .5, a=True)
def _(I, r): from batiments import caisse; caisse(I, 0, 0, .002, .66, r.choice(('Automne', 'Volet rouge', 'Feuillage', 'Tuile', None)))
@sol('tonnelet', .25, .55)
def _(I, r): from batiments import tonneau; tonneau(I, 0, 0, .002, .23, .52)
@sol('cruche', .17, .45)
def _(I, r): I.tour([(.08, .002), (.15, .13), (.14, .25), (.065, .34), (.08, .41)], 10, r.choice(('Tuile', 'Terre battue', 'Volet bleu')), ton=I.ton(.8, 1.1))
@sol('bottes au sol', .17, .3)
def _(I, r): PETIT['bottes']['f'](I, r)
@sol('coussin', .27, .16)
def _(I, r): I.bloc((0, 0, .072), (.42, .34, .14), r.choice(ETOFFES), .06, (0, 0, r.uniform(0, 3)))
@sol('boulette de papier', .06, .1)
def _(I, r): I.boule((0, 0, .046), .035, 'Tissu', 1, .2, ton=1.2, lisse=False)
@sol('gamelle', .13, .07)
def _(I, r): I.tour([(.08, .002), (.12, .055), (.1, .055), (.08, .02)], 10, 'Tuile', ton=I.ton(.85, 1.15))
@sol('pelote', .08, .13)
def _(I, r): I.boule((0, 0, .058), .056, r.choice(ETOFFES), 1)
@sol('jouet au sol', .14, .23)
def _(I, r): PETIT['jouet']['f'](I, r)
@sol('tabouret', .22, .5)
def _(I, r): tabouret(I, 0, 0)
@sol('arrosoir', .27, .36)
def _(I, r): I.tour([(.12, .002), (.13, .22), (.1, .26)], 10, 'Metal', ton=1.2); I.rond((.1, 0, .08), (.24, 0, .26), .02, n=7, mat='Metal', ton=1.2); I.tour([(.02, 0), (.035, .03)], 7, 'Metal', (.235, 0, .262)); I.poutre((-.12, 0, .1), (-.2, 0, .18), .02, .02, 'Metal', .003); I.poutre((-.2, 0, .18), (-.09, 0, .27), .02, .02, 'Metal', .003)
@sol('tas de linge', .33, .36)
def _(I, r): [I.boule((r.uniform(-.1, .1), r.uniform(-.1, .1), .105+k*.05), (.2-.02*k, .17-.02*k, .075), r.choice(ETOFFES), 2, .22, ton=I.ton(.85, 1.1)) for k in range(4)]
@sol('paille', .3, .06)
def _(I, r): [I.poutre((r.uniform(-.2, .2), r.uniform(-.2, .2), .008+k*.004), (r.uniform(-.2, .2), r.uniform(-.2, .2), .012+k*.004), .014, .01, 'Ble', .001, ton=I.ton(.8, 1.1)) for k in range(9)]
@sol('chat', .24, .3)
def _(I, r): from mobilier import chat; chat(I, 0, 0, .022, 0, r.choice(((.55, .55, .58), (.95, .62, .32), (.25, .24, .25), (1.15, 1.12, 1.05), (.75, .6, .45), (.42, .4, .42), (1.05, .85, .6))), True)
@sol('pot casse', .17, .12)
def _(I, r): I.tour([(.07, .002), (.12, .08), (.1, .08), (.06, .03)], 9, 'Tuile'); I.bloc((.14, .03, .016), (.05, .04, .02), 'Tuile', .004, (0, .1, .6)); I.bloc((-.12, -.09, .016), (.04, .05, .02), 'Tuile', .004, (.1, 0, .3))
@sol('citrouille', .24, .36)
def _(I, r): I.boule((0, 0, .15), (.21, .21, .15), 'Automne', 2, ton=I.ton(.9, 1.15)); I.poutre((0, 0, .28), (.03, .01, .35), .04, .04, 'Feuillage', .008)
@sol('lingots', .24, .16)
def _(I, r): [I.bloc((0, y, z), (.36, .07, .055), 'Metal', .01, ton=I.ton(.9, 1.3)) for y, z in ((-.08, .03), (0, .03), (.08, .03), (-.04, .088), (.04, .088))]
@sol('charbon', .32, .3)
def _(I, r): [I.boule((r.uniform(-.18, .18), r.uniform(-.18, .18), .1+k*.009), r.uniform(.05, .09), 'Creux', 1, .2, ton=I.ton(1, 1.8), lisse=False) for k in range(12)]
