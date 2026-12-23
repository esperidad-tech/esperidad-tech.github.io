"""Les outils des métiers (pour montrer comment on faisait) et tout ce qui remplit une maison habitée."""
import bpy, math
from catalogue import *
from catalogue import art, petit, sol, pieds, plateau, rayon, niv, sac, tabouret, fil, lanterne_p, bougie, livres, luth, ETOFFES
_txt = {}
def texte(I, s, x, y, z, h, mat='Creux', ton=1.0):
    """un mot gravé, posé sur une face qui regarde -y"""
    if s not in _txt:
        c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 1; o = bpy.data.objects.new('t', c); me = o.to_mesh(); _txt[s] = ([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    V, F = _txt[s]; I.ajoute([(x+v[0]*h, y, z+v[1]*h) for v in V], F, mat, ton)
def planchette(I, s, x, y, z, h=.055, pend=True):
    l = max(.2, len(s)*h*.66+.1); I.bloc((x, y, z), (l, .024, h+.075), 'Bois clair', .008, (0, I.us(.05), 0), ton=.95); texte(I, s, x, y-.0135, z, h)
def etape(nom, *mots):
    """ajoute une planchette au-dessus d'un meuble de métier"""
    def f(I, r): MUR[nom]['g'](I, r)
    return f
# ------------------------------------------------ la bière, de l'orge au tonneau
@art(MUR, 'orge et malt', 1.5, .85, 1.45)
def _(I, r):
    for x, m in ((-.45, 'Ble'), (.1, 'Chaume')): I.tour([(.2, .002), (.25, .16), (.23, .36), (.26, .46), (.2, .44)], 10, 'Tissu', (x, -.4, 0), ton=.95); I.boule((x, -.4, .43), (.19, .19, .06), m, 2, .2)
    I.bloc((.55, -.42, .3), (.34, .5, .6), 'Bois', .03); I.tour([(.08, 0), (.2, .22)], 4, 'Bois clair', (.55, -.42, .6), ang=math.pi/4); I.rond((.72, -.42, .4), (.735, -.42, .4), .16, n=12, mat='Metal'); I.poutre((.74, -.42, .4), (.74, -.42, .54), .03, .03)      # le moulin à grain
    planchette(I, '1. LE GRAIN GERMÉ', 0, -.03, 1.32)
@art(MUR, 'cuve de brassage', 1.25, 1.2, 1.75)
def _(I, r): I.tour([(.5, .1), (.55, .85)], 16, 'Bois clair', (0, -.6, 0), ton=[I.ton(.65, .92) for _ in range(18)]); [I.tour([(.525+.045*z, 0), (.53+.045*z, .055)], 16, 'Metal', (0, -.6, z)) for z in (.18, .62)]; I.tour([(.5, 0), (.5, .02)], 16, 'Ble', (0, -.6, .76), ton=.75); [I.bloc((q*.3, -.6, .05), (.12, .8, .1), 'Bois', .02) for q in (-1, 1)]; I.poutre((.1, -.55, .5), (.32, -.32, 1.45), .045, .045, 'Bois clair'); I.bloc((.09, -.56, .8), (.2, .03, .1), 'Bois', .008); planchette(I, '2. L’EAU CHAUDE ET LE MALT', 0, -.03, 1.6, .05)
@art(MUR, 'chaudiere en cuivre', 1.4, 1.35, 2.05)
def _(I, r):
    [I.bloc((math.cos(a)*.52, -.68+math.sin(a)*.52, z), (.2, .36, .2), 'Pierre', .045, (0, 0, a), ton=I.ton(.75, 1.1)) for k, z in enumerate((.105, .31, .515)) for a in [(i+k*.5)/9*math.tau for i in range(9)] if not (k < 2 and abs((a % math.tau)-4.712) < .42)]
    I.tour([(.4, 0), (.4, .02)], 12, 'Braise', (0, -.68, .02)); [I.rond((x, -1.15, .1), (x*.4, -.6, .14), .05, n=6, mat='Bois', ton=.6) for x in (-.14, .02, .16)]; I.tour([(.2, .55), (.5, .68), (.55, .95), (.5, 1.1), (.52, 1.13)], 18, 'Tuile', (0, -.68, 0), lisse=True, ton=1.15); I.tour([(.49, 0), (.49, .015)], 18, 'Ble', (0, -.68, 1.02), ton=1.1); [I.boule((math.cos(a)*.3, -.68+math.sin(a)*.3, 1.045), (.09, .08, .025), 'Tissu', 1, ton=1.25) for a in (0, 1.3, 2.4, 3.9, 5.2)]; planchette(I, '3. ON FAIT BOUILLIR AVEC LE HOUBLON', 0, -.03, 1.9, .042)
@art(MUR, 'bac a refroidir', 1.6, .85, 1.65)
def _(I, r): pieds(I, 1.4, .62, .62, -.42, .09); I.bloc((0, -.42, .65), (1.5, .74, .05), 'Bois clair', .012); [I.bloc((q*.73, -.42, .75), (.05, .74, .2), 'Bois clair', .012) for q in (-1, 1)]; [I.bloc((0, y, .75), (1.41, .05, .2), 'Bois clair', .012) for y in (-.07, -.77)]; I.bloc((0, -.42, .755), (1.4, .64, .02), 'Ble', .002, ton=.95); planchette(I, '4. ON LAISSE REFROIDIR', 0, -.03, 1.5)
@art(MUR, 'fermentation', 1.6, .85, 1.75)
def _(I, r):
    for x in (-.4, .4): I.tour([(.3, .002), (.36, .4), (.33, .8)], 12, 'Bois clair', (x, -.44, 0), ton=[I.ton(.65, .92) for _ in range(26)]); [I.tour([(k, 0), (k+.004, .055)], 12, 'Metal', (x, -.44, z)) for z, k in ((.12, .325), (.62, .352))]; [I.boule((x+math.cos(a)*q, -.44+math.sin(a)*q, .82), (.1, .1, .06), 'Tissu', 1, ton=1.3) for a, q in ((0, .17), (1.25, .17), (2.5, .17), (3.75, .17), (5, .17), (0, 0))]
    planchette(I, '5. LA LEVURE TRAVAILLE', 0, -.03, 1.6)
@art(PLAFOND, 'houblon', .24, .8)
def _(I, r): fil(I, -.1, .02); [(I.poutre((0, 0, -.08), (math.cos(a)*.1, math.sin(a)*.1, -.62), .012, .012, 'Feuillage', .001), [I.boule((math.cos(a)*(.05+.02*k), math.sin(a)*(.05+.02*k), -.2-k*.11), (.045, .045, .06), 'Feuillage', 1, .1, ton=I.ton(1.05, 1.4), lisse=False) for k in range(5)]) for a in (0, 1.57, 3.14, 4.71)]
# ------------------------------------------------ les plantes, du jardin au remède
@art(MUR, 'claies de sechage', 1.35, .75, 2.1)
def _(I, r):
    [I.poutre((q*.62, y, .002), (q*.62, y, 1.8), .06, .06) for q in (-1, 1) for y in (-.08, -.66)]
    for i, m in enumerate(('Lavande', 'Feuillage', 'Ble', 'Volet rouge', 'Feuillage')): z = .3+i*.34; [I.bloc((0, y, z), (1.18, .03, .03), 'Bois clair', .004) for y in (-.08, -.66)]; [I.bloc((-.5+k*.2, -.37, z+.022), (.022, .6, .012), 'Bois clair', .002) for k in range(6)]; [I.boule((r.uniform(-.5, .5), r.uniform(-.56, -.18), z+.055), (.07, .055, .025), m, 1, .3, ton=I.ton(.75, 1.15), lisse=False) for _ in range(9)]
    planchette(I, '1. SÉCHER À L’OMBRE', 0, -.05, 1.98)
@art(MUR, 'meuble a tiroirs', 1.5, .5, 2.2, dessus=lambda: [(-.7, .7, -.42, -.08, 1.823, .3)])
def _(I, r):
    I.bloc((0, -.24, .92), (1.44, .44, 1.76), 'Bois', .02, ton=.9); plateau(I, 1.5, .48, 1.82, -.24, 2)
    for i in range(6):
        for k in range(7): x, z = -.59+i*.236, .16+k*.235; I.bloc((x, -.468, z), (.21, .03, .2), 'Bois clair', .008, ton=I.ton(.75, 1)); I.boule((x, -.49, z-.035), .013, 'Ble', 1); I.bloc((x, -.485, z+.045), (.11, .006, .04), 'Tissu', .001, ton=1.2)
    planchette(I, '4. RANGER ET NOMMER', 0, -.03, 2.1)
@art(LIBRE, 'table de pilage', 1.7, .95, 1.2)
def _(I, r):
    plateau(I, 1.6, .85, .82); pieds(I, 1.45, .7, .76, 0, .1); I.tour([(.11, 0), (.13, .03), (.2, .24), (.17, .24), (.1, .1)], 12, 'Pierre', (-.42, 0, .823)); I.poutre((-.42, 0, .95), (-.33, .06, 1.17), .05, .05, 'Bois clair'); I.bloc((.35, -.18, .845), (.4, .26, .035), 'Bois clair', .01); [I.boule((.25+i*.09, -.18, .88), (.05, .05, .025), m, 1, .3, lisse=False) for i, m in enumerate(('Lavande', 'Feuillage', 'Volet rouge'))]; [I.tour([(.05, 0), (.05, .12), (.04, .15)], 9, m, (x, .25, .823), ton=1.1) for x, m in ((.05, 'Feuillage'), (.2, 'Ble'), (.35, 'Lavande'), (.5, 'Automne'), (.65, 'Volet rouge'))]; planchette(I, '2. PILER', -.42, -.44, .74, .05)
# ------------------------------------------------ le fer, le pain, la laine, le cuir, le lait
@art(MUR, 'soufflet de forge', 1.0, 1.7, 1.5)
def _(I, r): [I.poutre((q*.4, y, .002), (q*.4, y, 1.02), .11, .11) for q in (-1, 1) for y in (-.2, -1.2)]; [I.poutre((q*.4, -.12, .72), (q*.4, -1.3, .72), .09, .1) for q in (-1, 1)]; I.bloc((0, -.68, .84), (.6, 1.05, .05), 'Bois clair', .015); [I.bloc((0, -.66, .93+k*.07), (.54-.02*k, 1.0-.03*k, .055), 'Bois', .02, (.03*k, 0, 0), ton=.7) for k in range(4)]; I.bloc((0, -.62, 1.22), (.6, 1.05, .05), 'Bois clair', .015, (.13, 0, 0)); I.rond((0, -1.2, .86), (0, -1.66, .74), .07, .035, 9, 'Metal'); I.poutre((0, -.1, 1.36), (0, -1.0, 1.47), .05, .05)
@art(MUR, 'echelle a pains', 1.1, .65, 1.95)
def _(I, r): [I.poutre((q*.5, y, .002), (q*.5, y, 1.93), .055, .055) for q in (-1, 1) for y in (-.07, -.57)]; [(I.bloc((0, -.32, .28+i*.36), (.98, .5, .03), 'Bois clair', .006, ton=.8), [I.boule((-.34+k*.23, -.32+I.us(.05), .365+i*.36), (.1, .17, .07), 'Chaume', 2, ton=I.ton(.75, 1.02)) for k in range(4)]) for i in range(5)]
@art(LIBRE, 'roue a chandelles', 1.3, 1.3, 1.7)
def _(I, r): I.tour([(.3, .002), (.24, .06)], 10, 'Bois'); I.poutre((0, 0, .06), (0, 0, 1.62), .1, .1); [I.poutre((-math.cos(a)*.6, -math.sin(a)*.6, 1.4+.012*i), (math.cos(a)*.6, math.sin(a)*.6, 1.4+.012*i), .05, .05, 'Bois clair') for i, a in enumerate((0, .785, 1.571, 2.356))]; [[(I.poutre((math.cos(a)*q, math.sin(a)*q, 1.22), (math.cos(a)*q, math.sin(a)*q, 1.385), .006, .006, 'Tissu', .001), I.tour([(.02, 0), (.013, .26)], 7, 'Tissu', (math.cos(a)*q, math.sin(a)*q, .965), ton=I.ton(1.05, 1.28))) for q in (.3, .42, .54)] for a in [i*.7854 for i in range(8)]]
@art(MUR, 'laine et cardes', 1.3, .7, .95, dessus=lambda: [(.05, .6, -.5, -.1, .003, .3)])
def _(I, r): [I.boule((x, -.32, z), (.24, .22, .19), 'Tissu', 2, .18, ton=I.ton(1, 1.25)) for x, z in ((-.38, .24), (-.18, .25), (-.3, .53))]; I.bloc((-.3, -.34, .74), (.3, .14, .03), 'Bois clair', .008, (.2, 0, .3))
@art(LIBRE, 'chevalet du tanneur', .8, 1.7, 1.2)
def _(I, r): I.rond((0, .66, .22), (0, -.62, .92), .24, .24, 12, 'Bois clair', ton=.8); [I.poutre((q*.3, -.62, .002), (q*.12, -.42, .72), .09, .09) for q in (-1, 1)]; vs = [(math.sin(a)*.262, .45-1.0*t, .16+.76*(.25+1.0*t)/1.32+math.cos(a)*.25+.03) for t in (0, .33, .66, 1) for a in (-1.9, -1.2, -.6, 0, .6, 1.2, 1.9)]; I.ajoute(vs+[(x*.97, y, z-.012) for x, y, z in vs], [[7*i+j, 7*i+j+1, 7*i+8+j, 7*i+7+j] for i in range(3) for j in range(6)]+[[28+7*i+7+j, 28+7*i+8+j, 28+7*i+j+1, 28+7*i+j] for i in range(3) for j in range(6)], 'Tissu', .82, True); I.poutre((-.32, -.35, 1.12), (.32, -.35, 1.12), .03, .03, 'Metal')
@art(MUR, 'baratte et lait', 1.2, .6, 1.35)
def _(I, r): I.tour([(.2, .002), (.17, .62), (.19, .7)], 11, 'Bois clair', (-.3, -.3, 0), ton=[I.ton(.7, .95) for _ in range(24)]); [I.tour([(k, 0), (k-.003, .05)], 11, 'Metal', (-.3, -.3, z)) for z, k in ((.1, .2), (.48, .183))]; I.poutre((-.3, -.3, .6), (-.3, -.3, 1.3), .035, .035); [I.tour([(.1, .002), (.16, .16), (.14, .34), (.09, .42), (.11, .48)], 10, 'Metal', (x, y, 0), ton=1.4) for x, y in ((.12, -.3), (.42, -.24))]; I.tour([(.12, .002), (.2, .12), (.18, .12), (.1, .04)], 11, 'Tuile', (.36, -.48, 0)) if False else None
@art(LIBRE, 'grand sac a farine', .9, .9, 1.5)
def _(I, r): I.bloc((0, 0, .08), (.8, .8, .14), 'Bois', .02); [sac(I, x, y, .152, r, 1.0) for x, y in ((-.2, -.18), (.2, -.16), (0, .2))]; sac(I, .02, -.02, .62, r, .95)
# ------------------------------------------------ la maison qui vit
@art(MUR, 'coin de toilette', .95, .55, 1.6)
def _(I, r): plateau(I, .9, .5, .8, -.26); pieds(I, .8, .42, .74, -.26, .06); I.tour([(.09, 0), (.18, .09), (.165, .09), (.08, .02)], 12, 'Tissu', (-.15, -.27, .802), ton=1.15); I.tour([(.155, 0), (.155, .005)], 12, 'Eau', (-.15, -.27, .865)); I.tour([(.05, 0), (.09, .1), (.05, .2), (.065, .25)], 10, 'Volet bleu', (.24, -.24, .802), ton=1.2); I.bloc((.3, -.5, .66), (.2, .03, .42), 'Tissu', .008, ton=1.2); I.boule((0, -.03, 1.25), (.17, .012, .22), 'Vitre', 2); p = [(math.cos(i/12*math.tau)*.19, -.035, 1.25+math.sin(i/12*math.tau)*.24) for i in range(12)]; [I.poutre(p[i], p[(i+1) % 12], .04, .03, 'Bois', .006) for i in range(12)]; I.bloc((-.1, -.27, .33), (.55, .32, .03), 'Bois clair', .006)
@art(MUR, 'paravent', 1.5, .5, 1.75)
def _(I, r):
    m = r.choice(ETOFFES)
    for i in range(3):
        with I.dans(T((-.48+i*.48, -.25, 0)) @ R(.5*(1 if i % 2 else -1), 4, 'Z')): [I.poutre((q*.22, 0, .002), (q*.22, 0, 1.72), .04, .04) for q in (-1, 1)]; [I.poutre((-.2, 0, z), (.2, 0, z), .035, .035) for z in (.12, 1.66)]; I.bloc((0, 0, .89), (.39, .014, 1.48), m, .003, ton=.95)
@art(MUR, 'pile de coffres', 1.0, .6, 1.4)
def _(I, r):
    for z, k, m in ((0, 1, .7), (.655, .82, .85)): I.bloc((0, -.3, z+.24*k+.002), (.94*k, .5*k, .46*k), 'Bois clair', .025, ton=m); I.bloc((0, -.3, z+.55*k), (.96*k, .52*k, .16*k), 'Bois clair', .04, ton=m+.1, haut=(.98, .84)); [I.bloc((q*.32*k, -.3, z+.32*k), (.05, .54*k, .6*k), 'Metal', .008) for q in (-1, 1)]
    I.bloc((.02, -.3, 1.25), (.5, .32, .07), r.choice(ETOFFES), .025); I.bloc((-.03, -.29, 1.325), (.44, .3, .07), r.choice(ETOFFES), .025)
@art(MUR, 'chaises et manteau', .7, .75, 1.15)
def _(I, r):
    with I.dans(T((0, -.4, 0)) @ R(.12, 4, 'Z')): chaise(I); I.bloc((0, .2, .84), (.4, .1, .34), r.choice(ETOFFES), .04, haut=(.8, 1)); I.bloc((.04, -.02, .5), (.3, .26, .06), r.choice(ETOFFES), .025, (0, 0, .3))
@art(MUR, 'porte bouteilles', 1.05, .42, 1.15, dessus=lambda: [(-.46, .46, -.36, -.08, 1.103, .5)])
def _(I, r): [I.bloc((q*.5, -.21, .54), (.05, .4, 1.08), 'Bois', .012) for q in (-1, 1)]; [I.bloc((0, -.21, z), (.94, .38, .035), 'Bois clair', .006) for z in (.06, .4, .74, 1.085)]; [I.rond((-.36+i*.18, -.05, .135+k*.34+.06), (-.36+i*.18, -.36, .135+k*.34+.06), .055, .02, 8, r.choice(('Volet vert', 'Bois', 'Tuile'))) for k in range(3) for i in range(5) if r.random() < .85]
@art(MUR, 'echelle a linge', .75, .55, 1.95)
def _(I, r): [I.poutre((q*.28, -.5, .002), (q*.28, -.06, 1.92), .05, .05) for q in (-1, 1)]; [(I.poutre((-.28, -.44+.09*k, .3+k*.38), (.28, -.44+.09*k, .3+k*.38), .04, .04, 'Bois clair'), I.bloc((I.us(.04), -.475+.09*k, .19+k*.38), (.42, .025, .26), r.choice(ETOFFES), .008) if k else None) for k in range(5)]
@art(LIBRE, 'tonneau table', 1.42, 1.42, 1.0, dessus=lambda: [(-.24, .24, -.24, .24, .953, .5)])
def _(I, r):
    from batiments import _tonneau; _tonneau(I, 0, 0, .002, .37, .94); [tabouret(I, math.cos(a)*.52, math.sin(a)*.52) for a in (.5, 2.6, 4.7)]
@art(LIBRE, 'coussins et tapis', 1.5, 1.5, .28)
def _(I, r): I.tour([(.7, .002), (.7, .018)], 18, r.choice(ETOFFES), ton=.9); I.tour([(.5, 0), (.5, .008)], 18, 'Tissu', (0, 0, .0185)); I.tour([(.34, 0), (.34, .007)], 18, r.choice(ETOFFES), (0, 0, .027), ton=.9); [I.bloc((math.cos(a)*.45, math.sin(a)*.45, .1), (.34, .3, .13), r.choice(ETOFFES), .05, (0, 0, a+.4)) for a in (.4, 2.4, 4.5)]
@art(MURAL, 'tenture', 1.7, .1, 1.75, .8)
def _(I, r):
    m, n2 = r.sample(ETOFFES, 2); I.rond((-.83, -.045, 1.7), (.83, -.045, 1.7), .02, n=7, mat='Bois'); n = 14; vs = [(-.78+1.56*i/n, -.045-.022*math.sin(i*1.7)-.012*(i % 2), z+(.02*math.sin(i*2.1) if z < 1 else 0)) for z in (1.69, 1.15, .6, .04) for i in range(n+1)]; k = n+1
    I.ajoute(vs+[(x, y+.012, z) for x, y, z in vs], [[j*k+i, (j+1)*k+i, (j+1)*k+i+1, j*k+i+1] for j in range(3) for i in range(n)]+[[4*k+j*k+i+1, 4*k+(j+1)*k+i+1, 4*k+(j+1)*k+i, 4*k+j*k+i] for j in range(3) for i in range(n)], m, [.95 if j != 1 else 1.12 for j in range(3) for i in range(n)]*2, True); [I.bloc((-.7+i*.2, -.05, .0), (.05, .03, .1), n2, .008) for i in range(8)]
@art(MURAL, 'etagere haute', 1.3, .3, .5, 2.0, dessus=lambda: [(-.6, .6, -.26, -.04, .053, .34)])
def _(I, r): I.bloc((0, -.15, .03), (1.3, .28, .04), 'Bois clair', .012, ton=.8); [I.poutre((q*.48, -.02, -.1), (q*.48, -.23, .008), .045, .045) for q in (-1, 1)]
@art(MURAL, 'paniers au mur', 1.2, .22, .75, 1.35)
def _(I, r): [I.rond((x, -.03, z), (x, -.17, z), k*.7, k, 11, 'Ble', ton=I.ton(.7, .95)) for x, z, k in ((-.38, .45, .19), (.02, .22, .15), (.36, .48, .21))]
@art(MURAL, 'fagots de fleurs', 1.3, .16, .6, 1.45)
def _(I, r): I.poutre((-.62, -.05, .54), (.62, -.05, .54), .03, .03); [[I.boule((-.5+i*.2+I.us(.03), -.075, .3-k*.09), (.05, .045, .07), m, 1, .2, ton=I.ton(.8, 1.15), lisse=False) for k in range(3)] and I.poutre((-.5+i*.2, -.06, .36), (-.5+i*.2, -.05, .53), .015, .015, 'Feuillage', .002) for i, m in enumerate(('Lavande', 'Ble', 'Volet rouge', 'Feuillage', 'Lavande', 'Automne'))]
@art(MURAL, 'assiettes au mur', 1.2, .1, .7, 1.4)
def _(I, r): [I.tour([(k, 0), (k*.97, .012), (k*.5, .02)], 14, m) if False else I.rond((x, -.03, z), (x, -.05, z), k, k*.9, 14, m, ton=1.1) for x, z, k, m in ((-.42, .42, .13, 'Tissu'), (-.12, .24, .11, 'Volet bleu'), (.15, .5, .14, 'Tissu'), (.43, .28, .13, 'Tuile'))]; [I.rond((x, -.052, z), (x, -.056, z), k*.5, k*.5, 10, m) for x, z, k, m in ((-.42, .42, .13, 'Volet bleu'), (.15, .5, .14, 'Volet rouge'))]
@art(PLAFOND, 'roue lustre', .5, .7)
def _(I, r): n = 10; p = [(math.cos(i/n*math.tau)*.42, math.sin(i/n*math.tau)*.42, -.58+.003*(i % 2)) for i in range(n)]; [I.poutre(p[i], (p[(i+1) % n][0], p[(i+1) % n][1], p[i][2]), .06, .07, 'Bois') for i in range(n)]; [I.poutre((p[i][0], p[i][1], -.585-.004*i), (p[i+5][0], p[i+5][1], -.585-.004*i), .04, .04, 'Bois clair') for i in (0, 2, 4)]; [bougie(I, p[i][0], p[i][1], -.54) for i in (1, 3, 5, 7, 9)]; [I.poutre(p[i], (0, 0, -.12), .012, .012, 'Tissu', .002, ton=.7) for i in (0, 3, 7)]; I.poutre((0, 0, -.13), (0, 0, .02), .02, .02, 'Tissu', .002, ton=.7)
@art(PLAFOND, 'draperie', .5, .75)
def _(I, r):      # une grande étoffe jetée sur une perche
    m, n2 = r.sample(ETOFFES, 2); I.rond((-.46, 0, -.1), (.46, 0, -.1), .018, n=7, mat='Bois'); [I.poutre((q*.38, 0, -.1), (q*.38, 0, .02), .01, .01, 'Tissu', .001, ton=.7) for q in (-1, 1)]; n = 11; k = n+1
    p = lambda i, j: (-.4+.8*i/n, (-.028 if j < 2 else .028)*(1 if j in (1, 2) else 1.7)+.014*math.sin(i*1.9+(j > 1)*2), (-.1+.022 if j in (1, 2) else -.62+.03*math.sin(i*1.3) if j == 0 else -.5+.03*math.cos(i*1.1)))
    vs = [p(i, j) for j in range(4) for i in range(n+1)]; I.ajoute(vs, [[j*k+i, j*k+i+1, (j+1)*k+i+1, (j+1)*k+i] for j in range(3) for i in range(n)], m, [I.ton(.88, 1.05) for _ in range(3*n)], True); I.ajoute([(x*.995, y*.72, z+(.008 if j in (0, 3) else -.004)) for j in range(4) for x, y, z in [p(i, j) for i in range(n+1)]], [[(j+1)*k+i, (j+1)*k+i+1, j*k+i+1, j*k+i] for j in range(3) for i in range(n)], n2, .8, True)
@art(PLAFOND, 'mais et piments', .13, .7)
def _(I, r): fil(I, -.1, .02); m = r.choice(('Volet rouge', 'Automne')); [I.boule((math.cos(k*2.1)*.045, math.sin(k*2.1)*.045, -.16-k*.055), (.026, .026, .055), m, 1, ton=I.ton(.85, 1.15)) for k in range(9)]
@petit('petit pot fleuri', .07, .24)
def _(I, r): I.tour([(.035, 0), (.055, .08), (.048, .08)], 9, 'Tuile', ton=I.ton(.8, 1.1)); I.boule((0, 0, .115), (.052, .052, .045), 'Feuillage', 1, .15, ton=I.ton(.9, 1.2), lisse=False); m = r.choice(('Volet rouge', 'Lavande', 'Ble', 'Tissu')); [I.boule((math.cos(a)*.033, math.sin(a)*.033, .175+.02*(k % 2)), (.02, .02, .018), m, 1, ton=1.2) for k, a in enumerate((0, 1.6, 3.1, 4.7))]
@petit('peigne et brosse', .12, .04)
def _(I, r): I.bloc((-.03, -.03, .015), (.16, .035, .022), 'Bois', .006); I.bloc((.02, .05, .006), (.12, .04, .008), 'Ble', .002)
@petit('des et pieces', .1, .05)
def _(I, r): [I.bloc((x, y, .016), (.026, .026, .026), 'Tissu', .004, (0, 0, x*20), ton=1.25) for x, y in ((-.05, 0), (.0, .045))]; [I.tour([(.018, .002+.006*k), (.018, .007+.006*k)], 8, 'Ble', (.045+.004*k, -.025, 0), ton=1.1) for k in range(4)]
@petit('cartes a jouer', .13, .02)
def _(I, r): [I.bloc((-.06+.03*k, .01*k, .004+.003*k), (.05, .075, .0025), 'Tissu', .0005, (0, 0, -.4+.2*k), ton=1.2) for k in range(5)]
@petit('grosse cle', .1, .02)
def _(I, r): I.poutre((-.05, 0, .008), (.08, 0, .008), .01, .01, 'Metal', .002, ton=1.3); I.tour([(.028, .002), (.028, .012)], 9, 'Metal', (-.065, 0, 0), ton=1.3); I.bloc((.07, .015, .008), (.02, .03, .008), 'Metal', .001, ton=1.3)
@petit('theiere', .1, .18)
def _(I, r): I.tour([(.04, 0), (.075, .04), (.07, .09), (.03, .12)], 10, r.choice(('Tuile', 'Volet bleu', 'Metal')), lisse=True, ton=1.1); I.boule((0, 0, .135), .015, 'Bois', 1); I.rond((.06, 0, .05), (.095, 0, .11), .014, .01, 6, 'Tuile')
@petit('petit coffret', .11, .12)
def _(I, r): I.bloc((0, 0, .04), (.17, .11, .076), 'Bois', .01); I.bloc((0, 0, .092), (.175, .115, .024), 'Bois clair', .01, haut=(.96, .85)); I.boule((0, -.06, .07), .01, 'Ble', 1)
@petit('pile de linge', .17, .2)
def _(I, r): [I.bloc((I.us(.008), I.us(.008), .022+k*.044), (.24, .18, .04), r.choice(ETOFFES), .014, (0, 0, I.us(.08)), ton=I.ton(.9, 1.15)) for k in range(r.randint(2, 4))]
@petit('petit tonnelet', .12, .2)
def _(I, r): I.rond((-.1, 0, .085), (.1, 0, .085), .075, n=10, mat='Bois clair', ton=.85); [I.rond((x, 0, .085), (x+.015, 0, .085), .079, n=10, mat='Metal') for x in (-.07, .055)]; [I.bloc((x, 0, .006), (.02, .11, .012), 'Bois', .002) for x in (-.05, .05)]
@sol('petit tapis', .42, .03)
def _(I, r): m, n = r.sample(ETOFFES, 2); I.bloc((0, 0, .008), (.7, .44, .012), m, .004); I.bloc((0, 0, .0165), (.56, .3, .005), n, .001); I.bloc((0, 0, .021), (.42, .16, .004), m, .001); [I.bloc((q*.37, -.18+k*.09, .006), (.05, .02, .006), 'Tissu', .001, ton=1.2) for q in (-1, 1) for k in range(5)]
@sol('peau de bete', .5, .04)
def _(I, r): ray = [1, .72, .95, .7, .9, .7, 1, .72, .92, .7, .95, .74]; n = 12; m = r.choice(('Tissu', 'Automne', 'Bois clair', 'Chaume')); I.ajoute([(math.cos(i/n*math.tau)*.48*ray[i], math.sin(i/n*math.tau)*.36*ray[i], .003) for i in range(n)]+[(math.cos(i/n*math.tau)*.4*ray[i], math.sin(i/n*math.tau)*.3*ray[i], .028) for i in range(n)], [[i, (i+1) % n, n+(i+1) % n, n+i] for i in range(n)]+[[n+i for i in range(n)]], m, .9, True)
@sol('balai et pelle', .28, .12)
def _(I, r): I.bloc((.1, .06, .03), (.2, .2, .012), 'Metal', .003); I.bloc((.1, .16, .055), (.2, .012, .05), 'Metal', .003); I.poutre((.1, .17, .06), (.1, .25, .09), .025, .025, 'Bois clair'); I.boule((-.12, -.02, .055), (.09, .05, .05), 'Ble', 1, .2, lisse=False)
@sol('panier de pain', .28, .34)
def _(I, r): I.tour([(.17, .002), (.25, .18), (.22, .18), (.15, .06)], 12, 'Ble', ton=.75); [I.boule((math.cos(a)*.1, math.sin(a)*.1, .2), (.13, .06, .06), 'Chaume', 1, ton=I.ton(.75, 1)) for a in (0, 1.5, 3, 4.5)]
@sol('cruchon et bol', .2, .3)
def _(I, r): I.tour([(.06, .002), (.1, .09), (.05, .2), (.065, .24)], 9, 'Tuile', (-.07, 0, 0)); I.tour([(.03, .002), (.07, .05), (.06, .05), (.04, .02)], 9, 'Bois clair', (.11, .03, 0))
@sol('chaussons', .15, .1)
def _(I, r): c = r.choice(ETOFFES); [I.boule((x, y, .036), (.042, .1, .034), c, 1, ton=.95) for x, y in ((-.055, 0), (.055, .03))]
@sol('cagette vide', .34, .25)
def _(I, r): [I.bloc((0, y, z), (.5, .02, .07), 'Bois clair', .004, ton=I.ton(.7, 1)) for y in (-.17, .17) for z in (.05, .15)]; [I.bloc((x, 0, z), (.02, .32, .07), 'Bois clair', .004, ton=I.ton(.7, 1)) for x in (-.24, .24) for z in (.055, .155)]; [I.bloc((0, -.12+k*.08, .011), (.46, .06, .015), 'Bois clair', .003, ton=I.ton(.7, 1)) for k in range(4)]; [I.poutre((x, y, .002), (x, y, .21), .03, .03) for x in (-.215, .215) for y in (-.145, .145)]
@sol('gros coussin', .33, .2)
def _(I, r): I.bloc((0, 0, .09), (.52, .42, .17), r.choice(ETOFFES), .075, (0, 0, r.uniform(0, 3)))

# ------------------------------------------------ l'église
@art(LIBRE, 'fonts baptismaux', 1.1, 1.1, 1.15)
def _(I, r): I.tour([(.5, .002), (.5, .12), (.4, .13), (.4, .24), (.17, .3), (.15, .62), (.42, .85), (.45, 1.08), (.36, 1.08), (.33, .96)], 8, 'Pierre', ang=math.pi/8); I.tour([(.335, 0), (.335, .008)], 8, 'Eau', (0, 0, .985), ang=math.pi/8)
@art(LIBRE, 'chaire', 1.5, 1.9, 2.55)
def _(I, r): I.tour([(.3, .002), (.2, .2), (.18, .8), (.5, 1.12), (.55, 1.2)], 8, 'Bois', (0, .25, 0), ang=math.pi/8); [I.bloc((math.cos(a)*.52, .25+math.sin(a)*.52, 1.62), (.04, .4, .84), 'Bois clair', .01, (0, 0, a), ton=I.ton(.75, .95)) for a in [i/8*math.tau for i in range(8)] if abs(a-4.712) > .1]; [I.bloc((math.cos(a)*.53, .25+math.sin(a)*.53, 2.07), (.1, .47, .07), 'Bois', .015, (0, 0, a)) for a in [i/8*math.tau for i in range(8)] if abs(a-4.712) > .1]; [I.bloc((0, -.4-.13*i, 1.1-.22*i), (.62, .2, .05), 'Bois clair', .01) for i in range(5)] and None; [I.poutre((q*.3, -.92, .05), (q*.3, -.3, 1.15), .06, .14) for q in (-1, 1)]; I.bloc((0, .55, 2.2), (.42, .3, .03), 'Bois clair', .008, (.4, 0, 0)); I.bloc((0, .53, 2.235), (.34, .24, .04), 'Tissu', .01, (.4, 0, 0), ton=1.2)
@art(MUR, 'orgue', 2.5, 1.0, 3.3)
def _(I, r): I.bloc((0, -.42, .65), (2.4, .8, 1.3), 'Bois', .03); I.bloc((0, -.9, .78), (1.1, .22, .08), 'Bois clair', .015); [I.bloc((-.5+i*.05, -.92, .83), (.04, .14, .02), 'Tissu', .003, ton=1.25) for i in range(21)]; [(lambda x, h, k: (I.tour([(.02, 0), (k, .16), (k, h)], 9, 'Metal', (x, -.3, 1.3), ton=1.9), I.bloc((x, -.3-k, 1.55), (k*1.2, .02, .06), 'Creux', .002)))(-1.05+i*.15, 1.7-abs(i-7)*.13+(.25 if i in (0, 14) else 0), .06) for i in range(15)]; [I.bloc((q*1.18, -.3, 2.0), (.09, .36, 1.45), 'Bois', .02) for q in (-1, 1)]; I.bloc((0, -.3, 3.22), (2.5, .42, .12), 'Bois', .03)
@art(LIBRE, 'porte cierges', 1.0, .5, 1.5)
def _(I, r): [I.poutre((q*.35, 0, .02), (q*.35, 0, 1.12), .035, .035, 'Metal') for q in (-1, 1)]; [I.poutre((q*.35, -.2, .02), (q*.35, .2, .02), .035, .035, 'Metal') for q in (-1, 1)]; [I.poutre((-.45, y, z), (.45, y, z), .035, .05, 'Metal') for y, z in ((-.13, 1.02), (0, 1.12), (.13, 1.22))]; [bougie(I, -.4+i*.133, y, z+.026) for y, z in ((-.13, 1.02), (0, 1.12), (.13, 1.22)) for i in range(7) if r.random() < .85]
@art(MUR, 'stalles', 2.14, .75, 1.8)
def _(I, r): I.bloc((0, -.06, .9), (2.05, .09, 1.7), 'Bois', .015, ton=.85); I.bloc((0, -.36, .44), (1.98, .45, .06), 'Bois clair', .015); [I.bloc((-1.0+i*.5, -.36, .55), (.06, .56, 1.08), 'Bois', .015) for i in range(5)]; [I.bloc((-.75+i*.5, -.12, 1.2), (.38, .03, .6), 'Bois clair', .008) for i in range(4)]; I.bloc((0, -.2, 1.74), (2.1, .36, .07), 'Bois', .02); [I.tour([(.06, 0), (.02, .1)], 6, 'Bois', (-1.0+i*.5, -.62, 1.09)) for i in range(5)]
@art(LIBRE, 'statue', .75, .75, 2.35)
def _(I, r): I.bloc((0, 0, .3), (.62, .62, .6), 'Pierre', .04); I.bloc((0, 0, .63), (.7, .7, .08), 'Pierre', .025); I.tour([(.25, 0), (.27, .25), (.2, .75), (.24, 1.08), (.12, 1.27), (.075, 1.32)], 11, 'Pierre', (0, 0, .67), lisse=True, ton=1.08, etoile=.05); I.boule((0, -.01, 2.1), (.11, .12, .145), 'Pierre', 2, ton=1.1); I.boule((0, .03, 2.13), (.135, .13, .15), 'Pierre', 1, ton=1.0); [I.rond((q*.22, 0, 1.72), (q*.06, -.24, 1.45), .065, .05, 8, 'Pierre', ton=1.08) for q in (-1, 1)]; lanterne_p(I, 0, -.26, 1.48, .8)
@art(MURAL, 'banniere', .8, .1, 2.0, 1.4)
def _(I, r): m, n2 = r.sample(ETOFFES, 2); I.rond((-.4, -.045, 1.95), (.4, -.045, 1.95), .018, n=7, mat='Bois'); I.ajoute([(-.34, -.04, 1.94), (.34, -.04, 1.94), (.34, -.05, .3), (0, -.052, .02), (-.34, -.05, .3)], [[4, 3, 2, 1, 0]], m, .95); I.ajoute([(-.34, -.03, 1.94), (.34, -.03, 1.94), (.34, -.04, .3), (0, -.042, .02), (-.34, -.04, .3)], [[0, 1, 2, 3, 4]], m, .7); I.ajoute([(0, -.062, 1.5), (.17, -.062, 1.2), (0, -.063, .8), (-.17, -.062, 1.2)], [[3, 2, 1, 0]], 'Ble', 1); I.ajoute([(-.3, -.058, 1.84), (.3, -.058, 1.84), (.3, -.058, 1.76), (-.3, -.058, 1.76)], [[3, 2, 1, 0]], n2, 1)
@art(LIBRE, 'separation de box', .3, 2.7, 1.55)
def _(I, r): [I.poutre((0, y, .002), (0, y, 1.5), .15, .15) for y in (-1.2, 1.2)]; [I.bloc((I.us(.006), 0, .24+k*.24), (.055, 2.3, .225), 'Bois clair', .015, ton=I.ton(.6, .92)) for k in range(5)]; I.poutre((0, -1.28, 1.44), (0, 1.28, 1.42), .13, .11)
@art(LIBRE, 'bottes de foin', 1.7, 1.25, 1.35)
def _(I, r): [(I.bloc((x+I.us(.02), I.us(.03), z), (.78, 1.05, .42), 'Ble', .05, (0, 0, I.us(.05)), ton=I.ton(.75, 1.02)), [I.bloc((x+q*.2, 0, z), (.03, 1.075, .445), 'Tissu', .006, ton=.6) for q in (-1, 1)]) for x, z in ((-.42, .222), (.42, .222), (-.42, .66), (.42, .66), (0, 1.1))]; [I.boule((I.us(.7), I.us(.5), .03), (.1, .08, .025), 'Ble', 1, .3, lisse=False) for _ in range(5)]
@art(LIBRE, 'souche a outils', .8, .8, .95)
def _(I, r): I.tour([(.36, .002), (.31, .1), (.29, .5), (.3, .58)], 12, 'Bois', ton=.85); I.tour([(.27, 0), (.27, .012)], 12, 'Bois clair', (0, 0, .578)); I.rond((-.14, -.1, .622), (.16, .1, .622), .017, .015, 7, 'Bois clair'); I.bloc((.18, .115, .64), (.1, .17, .09), 'Metal', .014, (0, 0, .58)); [I.rond((I.us(.2), -.17+I.us(.04), .592+k*.001), (I.us(.2), -.14, .595), .005, .004, 5, 'Metal') for k in range(4)]
@art(LIBRE, 'roue a reparer', 1.15, 1.15, .75)
def _(I, r):
    [I.poutre((x, y*1.0, .002), (x*.8, y*.8, .5), .07, .07) for x in (-.36, .36) for y in (-.36, .36)]; [I.poutre((-.42, y, .53), (.42, y, .53), .08, .06) for y in (-.27, .27)]; n = 14
    [I.poutre((math.cos(i/n*math.tau)*.44, math.sin(i/n*math.tau)*.44, .6), (math.cos((i+1)/n*math.tau)*.44, math.sin((i+1)/n*math.tau)*.44, .6), .07, .06, 'Bois clair', .01) for i in range(n)]; [I.poutre((math.cos(i/n*math.tau)*.487, math.sin(i/n*math.tau)*.487, .6), (math.cos((i+1)/n*math.tau)*.487, math.sin((i+1)/n*math.tau)*.487, .6), .02, .075, 'Metal', .003) for i in range(n-2)]
    [I.rond((math.cos(a)*.08, math.sin(a)*.08, .6), (math.cos(a)*.41, math.sin(a)*.41, .6), .02, .017, 7, 'Bois clair') for a in (i/7*math.tau for i in range(7))]; I.rond((0, 0, .54), (0, 0, .7), .09, .075, 12, 'Bois', ton=.8)
@art(LIBRE, 'caisse de ferraille', .85, .65, .8)
def _(I, r): [I.bloc((0, y, .2), (.74, .04, .36), 'Bois', .008, ton=I.ton(.75, .95)) for y in (-.25, .25)]; [I.bloc((x, 0, .2), (.04, .46, .36), 'Bois', .008, ton=I.ton(.75, .95)) for x in (-.35, .35)]; I.bloc((0, 0, .06), (.66, .46, .04), 'Bois', .005); [I.rond((I.us(.22), I.us(.15), .1), (I.us(.28), I.us(.17), I.r.uniform(.42, .72)), .014, .014, 6, 'Metal', ton=I.ton(.7, 1.2)) for _ in range(8)]; [I.bloc((I.us(.2), I.us(.12), .16+k*.05), (.22, .07, .035), 'Metal', .006, (I.us(.3), I.us(.3), I.us(1.5)), ton=I.ton(.7, 1.1)) for k in range(5)]
@art(LIBRE, 'bac de trempe', 1.15, .6, .6)
def _(I, r): I.bloc((0, 0, .06), (1.0, .46, .1), 'Pierre', .02); [I.bloc((0, y, .28), (1.02, .09, .5), 'Pierre', .025, ton=I.ton(.85, 1)) for y in (-.205, .205)]; [I.bloc((x, 0, .28), (.09, .3, .49), 'Pierre', .02, ton=I.ton(.85, 1)) for x in (-.46, .46)]; I.bloc((0, 0, .4), (.82, .315, .012), 'Eau', .001); I.rond((-.2, -.02, .3), (-.32, -.3, .85) if False else (-.26, -.09, .58), .012, .012, 6, 'Metal')
@art(LIBRE, 'meule a aiguiser', 1.0, .7, 1.05)
def _(I, r): [I.poutre((x, y, .002), (x*.75, y, .7), .07, .07) for x in (-.36, .36) for y in (-.17, .17)]; [I.poutre((-.44, y, .66), (.44, y, .66), .07, .08) for y in (-.17, .17)]; I.rond((0, -.055, .7), (0, .055, .7), .3, .3, 18, 'Pierre', ton=1.05); I.rond((0, -.24, .7), (0, .27, .7), .022, .022, 7, 'Metal'); I.poutre((0, .275, .7), (.13, .275, .8), .03, .025, 'Metal'); I.rond((.13, .26, .8), (.13, .34, .8), .018, .02, 7, 'Bois clair')
@art(LIBRE, 'balance et mesures', 1.0, .75, 1.35)
def _(I, r): I.bloc((0, 0, .06), (.5, .42, .11), 'Bois', .02); I.poutre((0, 0, .1), (0, 0, 1.25), .07, .07); I.poutre((-.42, 0, 1.2), (.42, 0, 1.16), .045, .05, 'Bois clair'); [([I.poutre((x+math.cos(a)*.13, math.sin(a)*.13, .72+d), (x, 0, 1.17+d*.3), .006, .006, 'Tissu', .001) for a in (.5, 2.6, 4.7)], I.tour([(.08, 0), (.16, .04), (.15, .045), (.07, .015)], 14, 'Metal', (x, 0, .69+d))) for x, d in ((-.4, .03), (.4, -.03))]; I.boule((-.4, 0, .78), (.09, .09, .06), 'Ble', 2, .1); I.rond((.4, 0, .69), (.4, 0, .75), .05, .045, 12, 'Metal', ton=.7)
