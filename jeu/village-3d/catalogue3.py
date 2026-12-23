"""Ce qu'on trouve sous le village : de la grosse pierre, du bois pourri, du fer rouillé, et deux ou trois choses qui luisent."""
import math
from mathutils import Matrix, Vector, noise
from catalogue import *
from catalogue import art, petit, sol, plateau, pieds, rayon, livres, fil, lanterne_p, bougie, tabouret
from catalogue2 import texte
T, R = Matrix.Translation, Matrix.Rotation
def crane(I, x, y, z, k=1, a=0):
    with I.dans(T((x, y, z)) @ R(a, 4, 'Z')): I.boule((0, 0, .075*k), (.07*k, .085*k, .07*k), 'Os', 2, ton=I.ton(.85, 1.05)); I.bloc((0, -.065*k, .03*k), (.075*k, .05*k, .05*k), 'Os', .01*k, ton=.95); [I.boule((q*.028*k, -.075*k, .078*k), .019*k, 'Creux', 1) for q in (-1, 1)]
def os_(I, a, b, r=.018): a, b = Vector(a), Vector(b); I.rond(a, b, r, r*.8, 6, 'Os', ton=I.ton(.8, 1.05)); [I.boule(p, r*1.5, 'Os', 1, ton=I.ton(.85, 1.05)) for p in (a, b)]
def eclat(I, x, y, z, s, m='Roche'): I.bloc((x, y, z+s*.38), (s*I.r.uniform(.8, 1.3), s*I.r.uniform(.7, 1.1), s*I.r.uniform(.7, 1)), m, s*.13, (I.j(.35), I.j(.35), I.r.uniform(0, 3)), ton=I.ton(.7, 1.1))
def runes(I, pts, k=.12, y=0):
    for x, z, s in pts: P = {0:[(0, -1, 0, 1), (0, .9, .6, .3)], 1:[(-.5, -1, -.5, 1), (-.5, .2, .5, 1), (-.5, .2, .5, -1)], 2:[(0, -1, 0, 1), (-.6, .2, 0, .9), (.6, .2, 0, .9)], 3:[(-.5, -1, .5, 1), (.5, -1, -.5, 1)], 4:[(0, -1, .6, 0), (.6, 0, 0, 1), (0, 1, -.6, 0), (-.6, 0, 0, -1)]}[s % 5]; [I.poutre((x+a*k, y, z+b*k), (x+c*k, y, z+d*k), .016, .012, 'Rune', .001) for a, b, c, d in P]
@art(LIBRE, 'pilier', 1.1, 1.1, 4.2)
def _(I, r): [I.tour([(.42+(.12 if k in (0, 6) else 0), 0), (.42+(.1 if k in (0, 6) else 0), .58)], 8, 'Roche', (I.us(.02), I.us(.02), .002+k*.6), ang=I.r.random(), ton=I.ton(.72, 1.05)) for k in range(7)]
@art(MUR, 'pilastre', 1.0, .55, 3.6)
def _(I, r): [I.bloc((I.us(.03), -.26, .31+k*.6), (.92 if k in (0, 5) else .72, .48, .58), 'Roche', .07, ton=I.ton(.72, 1.05)) for k in range(6)]
@art(LIBRE, 'brasero', .8, .8, 1.35)
def _(I, r): [I.poutre((math.cos(a)*.3, math.sin(a)*.3, .004), (math.cos(a)*.17, math.sin(a)*.17, .85), .045, .045, 'Rouille') for a in (0, 2.09, 4.19)]; I.tour([(.12, .8), (.32, .98), (.34, 1.06), (.29, 1.05)], 10, 'Rouille'); [I.boule((math.cos(a)*.13, math.sin(a)*.13, 1.03), .09, 'Creux', 1, .2, ton=2) for a in (0, 1.5, 3, 4.5)]; [I.tour([(.1-.02*i, 0), (.08, .1), (.01, .28-.05*i)], 6, 'Braise' if i else 'Lumiere', (-.08+i*.08, .04-i*.04, 1.05)) for i in range(3)]
@art(MURAL, 'torche', .3, .42, .8, 1.5)
def _(I, r): I.bloc((0, -.03, .22), (.12, .05, .22), 'Rouille', .01); I.poutre((0, -.04, .12), (0, -.3, .5), .055, .055, 'Bois'); I.tour([(.05, 0), (.065, .1)], 8, 'Rouille', (0, -.3, .48)); [I.tour([(.06-.015*i, 0), (.045, .09), (.005, .22-.05*i)], 6, 'Braise' if i else 'Lumiere', (-.02+.03*i, -.3, .57)) for i in range(2)]
@art(MURAL, 'chaines', .7, .2, 1.3, 1.0)
def _(I, r): [[I.poutre((x, -.06, 1.25-k*.075), (x, -.06, 1.19-k*.075), .03 if k % 2 else .012, .012 if k % 2 else .03, 'Rouille', .002) for k in range(int(n))] for x, n in ((-.22, 15), (.18, 10))]; [I.tour([(.07, 0), (.07, .03)], 9, 'Rouille', (x, -.08, 1.2-n*.075)) for x, n in ((-.22, 15), (.18, 10))]
@art(MURAL, 'racines au mur', 1.4, .3, 2.0, 1.1)
def _(I, r):
    for i in range(6):
        x = -.55+i*.22; p = [Vector((x, -.03, 1.95))]
        for k in range(6): p.append(p[-1]+Vector((I.us(.14), -.02+I.us(.03), -.3)))
        p = [Vector((min(.66, max(-.66, q.x)), max(-.26, min(-.03, q.y)), max(.02, q.z))) for q in p]; [I.rond(p[k], p[k+1], .032-.004*k, .028-.004*k, 5, 'Bois', ton=I.ton(.6, .9)) for k in range(6)]
@art(MURAL, 'mousse qui luit', 1.2, .16, .8, .5)
def _(I, r): [I.boule((r.uniform(-.48, .48), -.03, r.uniform(.12, .68)), (r.uniform(.06, .13), .035, r.uniform(.05, .1)), 'Mousse luisante' if i % 3 else 'Feuillage', 1, .2, ton=I.ton(.6, 1)) for i in range(15)]
@art(MURAL, 'signes graves', 1.3, .06, .7, 1.4)
def _(I, r): I.bloc((0, -.015, .35), (1.22, .03, .62), 'Roche', .012, ton=.75); runes(I, [(-.44+.22*i, .35, r.randrange(5)) for i in range(5)], .11, -.034)
@art(MURAL, 'niche aux cranes', 1.5, .4, .75, .9)
def _(I, r): I.bloc((0, -.02, .38), (1.36, .03, .6), 'Creux', .003); [I.bloc((0, -.18, z), (1.5, .34, .1), 'Roche', .03) for z in (.05, .71)]; [I.bloc((q*.7, -.18, .38), (.1, .34, .58), 'Roche', .03) for q in (-1, 1)]; [crane(I, -.5+i*.2, -.2, .101, 1.0, I.us(.4)) for i in range(6)]
@art(PLAFOND, 'stalactites', .5, 1.3)
def _(I, r): [I.rond((math.cos(a)*q, math.sin(a)*q, .15), (math.cos(a)*q, math.sin(a)*q, -l), .03+l*.09, .008, 7, 'Roche', ton=I.ton(.7, 1)) for a, q, l in ((0, 0, 1.25), (1, .26, .7), (2.4, .3, .9), (3.9, .24, .5), (5.2, .32, .65))]
@art(PLAFOND, 'toile pendue', .6, 1.0)
def _(I, r): [I.poutre((x, 0, .05), (x*.4+I.us(.1), I.us(.08), -.95+abs(x)*.6), .006, .006, 'Toile', .001) for x in (-.5, -.35, -.2, -.05, .1, .25, .4, .5)]; [I.poutre((-.48+.05*k, 0, -.12*k-.05), (.48-.05*k, 0, -.12*k-.1), .005, .005, 'Toile', .001) for k in range(5)]
@art(PLAFOND, 'chaine pendue', .15, 1.5)
def _(I, r): [I.poutre((0, 0, .04-k*.08), (0, 0, -.025-k*.08), .035 if k % 2 else .013, .013 if k % 2 else .035, 'Rouille', .002) for k in range(18)]; I.poutre((-.09, 0, -1.44), (.09, 0, -1.4), .03, .03, 'Rouille')
@art(PLAFOND, 'cocon', .24, 1.2)
def _(I, r): I.poutre((0, 0, .05), (0, 0, -.4), .012, .012, 'Toile', .001); I.boule((0, 0, -.76), (.17, .17, .38), 'Toile', 2, .06, ton=I.ton(.75, .95)); [I.poutre((math.cos(a)*.17, math.sin(a)*.17, -.95+.25*k), (math.cos(a+1.4)*.17, math.sin(a+1.4)*.17, -.85+.25*k), .01, .01, 'Toile', .001) for k in range(3) for a in (0, 2, 4)]
@sol('ossements', .4, .2)
def _(I, r): [os_(I, (I.us(.25), I.us(.25), .03), (I.us(.28), I.us(.28), .05)) for _ in range(7)]; crane(I, .05, .02, .02, .95, r.uniform(0, 6))
@sol('crane seul', .13, .17)
def _(I, r): crane(I, 0, 0, .005)
@sol('eboulis', .75, .8)
def _(I, r): [eclat(I, I.us(.42), I.us(.42), .02+.16*(i//5), r.uniform(.2, .42)) for i in range(11)]
@sol('petits cailloux', .3, .16)
def _(I, r): [eclat(I, I.us(.2), I.us(.2), .005, r.uniform(.05, .12)) for _ in range(8)]
@sol('champignons luisants', .28, .36)
def _(I, r): [(I.tour([(.018*k, .002), (.013*k, .17*k)], 6, 'Tissu', (x, y, 0), ton=1.1), I.tour([(.075*k, .15*k), (.06*k, .2*k), (.015*k, .235*k)], 9, 'Mousse luisante', (x, y, 0), ton=I.ton(.6, 1))) for x, y, k in ((0, 0, 1.4), (.13, .05, 1), (-.11, .09, .85), (.03, -.14, .7), (-.13, -.08, 1.1))]; I.boule((0, 0, .01), (.2, .18, .03), 'Feuillage', 1, .2, ton=.6)
@sol('cristaux', .4, .7)
def _(I, r): [I.poutre((math.cos(a)*.1, math.sin(a)*.1, -.0+.02), (math.cos(a)*(.1+l*.35), math.sin(a)*(.1+l*.35), l), w, w, 'Cristal', w*.3, ton=I.ton(.7, 1.15), haut=(.2, .2)) for a, l, w in ((0, .62, .13), (1.1, .4, .09), (2.3, .5, .11), (3.5, .3, .08), (4.4, .45, .1), (5.5, .28, .07))]
@sol('flaque', .7, .015)
def _(I, r): n = 14; I.ajoute([(math.cos(i/n*math.tau)*.6*r.uniform(.7, 1), math.sin(i/n*math.tau)*.45*r.uniform(.7, 1), .006) for i in range(n)], [list(range(n))], 'Eau sombre', 1.2)
@sol('stalagmites', .45, 1.0)
def _(I, r): [I.rond((x, y, -.02+.024), (x, y, l), .05+l*.13, .012, 8, 'Roche', ton=I.ton(.7, 1.05)) for x, y, l in ((0, 0, .95), (.22, .08, .5), (-.2, .13, .62), (.05, -.24, .38), (-.17, -.14, .28))]
@sol('caisse pourrie', .45, .5)
def _(I, r): [I.bloc((0, y, .1+k*.13), (.62, .04, .11), 'Bois', .01, (0, I.us(.05), I.us(.05)), ton=I.ton(.45, .75)) for y in (-.2, .2) for k in range(3) if r.random() < .85]; [I.bloc((x, 0, .1+k*.13), (.04, .38, .11), 'Bois', .01, ton=I.ton(.45, .75)) for x in (-.3, .3) for k in range(3) if r.random() < .85]; I.bloc((.1, .05, .43), (.55, .12, .03), 'Bois', .006, (.1, .12, .5), ton=.6)
@sol('tonneau creve', .42, .65)
def _(I, r): [I.bloc((math.cos(a)*.27, math.sin(a)*.27, .3), (.03, .15, .58-.25*r.random()), 'Bois', .008, (0, I.us(.08), a), ton=I.ton(.45, .8)) for a in [i/11*math.tau for i in range(11)] if r.random() < .82]; I.tour([(.3, .08), (.3, .12)], 11, 'Rouille'); [I.poutre((I.us(.3), -.34, .02), (I.us(.3), -.2, .03), .1, .02, 'Bois', .004, ton=.6) for _ in range(2)]
@sol('mousse au sol', .4, .06)
def _(I, r): [I.boule((I.us(.27), I.us(.27), .008), (r.uniform(.07, .14), r.uniform(.07, .13), .035), 'Feuillage' if i % 4 else 'Mousse luisante', 1, .2, ton=I.ton(.45, .75)) for i in range(9)]
@sol('fougere pale', .35, .4)
def _(I, r): [I.poutre((0, 0, .01), (math.cos(a)*.24, math.sin(a)*.24, r.uniform(.18, .34)), .012, .05, 'Feuillage', .001, ton=I.ton(.6, .9)) for a in [i/8*math.tau for i in range(8)]]
@sol('chaines au sol', .35, .07)
def _(I, r): [I.poutre((math.cos(i*.5)*(.05+i*.016), math.sin(i*.5)*(.05+i*.016), .02), (math.cos(i*.5+.4)*(.05+i*.016+.012), math.sin(i*.5+.4)*(.05+i*.016+.012), .022), .035 if i % 2 else .014, .014 if i % 2 else .035, 'Rouille', .002) for i in range(15)]
@sol('oeufs d araignee', .35, .4)
def _(I, r): [I.boule((x, y, k), (k*.8, k*.8, k), 'Toile', 2, .05, ton=I.ton(.75, 1)) for x, y, k in ((0, 0, .17), (.18, .05, .12), (-.15, .11, .13), (.04, -.18, .1), (-.14, -.12, .09))]
# ------------------------------------------------ les grosses pièces
@art(LIBRE, 'sarcophage', 2.75, 1.7, 1.15)
def _(I, r): I.bloc((0, 0, .16), (2.4, 1.2, .3), 'Roche', .05, ton=.8); [I.bloc((0, q*.46, .6), (2.15, .16, .62), 'Roche', .03) for q in (-1, 1)]; [I.bloc((q*1.0, 0, .6), (.16, .78, .62), 'Roche', .03) for q in (-1, 1)]; I.bloc((0, 0, .45), (1.85, .77, .3), 'Creux', .003); I.bloc((.12, .16, .98), (2.25, 1.02, .16), 'Roche', .05, (0, 0, .13), ton=.95); os_(I, (-.5, -.2, .63), (.1, -.25, .63)); crane(I, -.75, -.12, .6); runes(I, [(-.7+.35*i, .6, i) for i in range(5)], .1, -.548)
@art(LIBRE, 'gisant', 2.4, 1.15, 1.25)
def _(I, r): I.bloc((0, 0, .4), (2.3, 1.05, .8), 'Roche', .06, ton=.85); I.bloc((0, 0, .84), (2.4, 1.15, .1), 'Roche', .03); I.rond((-.55, 0, 1.0), (.95, 0, .97), .19, .11, 9, 'Roche', ton=1.05); I.boule((-.78, 0, 1.04), (.13, .115, .12), 'Roche', 2, ton=1.05); I.bloc((-.8, 0, .93), (.36, .46, .1), 'Roche', .04); [I.rond((-.5, q*.17, 1.06), (-.12, q*.02, 1.18), .055, .045, 7, 'Roche', ton=1.05) for q in (-1, 1)]; I.poutre((-.12, 0, 1.2), (.75, 0, 1.12), .05, .03, 'Roche', ton=1.1)
@art(LIBRE, 'roue des canaux', 1.3, 1.0, 1.9)
def _(I, r): I.bloc((0, .15, .3), (.9, .6, .6), 'Roche', .06); I.poutre((0, .1, .55), (0, .1, 1.15), .16, .16, 'Rouille'); I.rond((0, .12, 1.15), (0, -.35, 1.15), .06, n=8, mat='Rouille'); n = 14; p = [(math.cos(i/n*math.tau)*.52, -.3, 1.15+math.sin(i/n*math.tau)*.52) for i in range(n)]; [I.poutre(p[i], p[(i+1) % n], .07, .07, 'Rouille') for i in range(n)]; [I.poutre((-math.cos(a)*.52, -.3+.003*k, 1.15-math.sin(a)*.52), (math.cos(a)*.52, -.3+.003*k, 1.15+math.sin(a)*.52), .05, .04, 'Rouille') for k, a in enumerate((0, 1.05, 2.09))]; [I.rond((math.cos(a)*.52, -.3, 1.15+math.sin(a)*.52), (math.cos(a)*.52, -.46, 1.15+math.sin(a)*.52), .03, n=7, mat='Bois clair') for a in (.5, 2.6, 4.7)]
@art(MUR, 'etabli des fondateurs', 2.2, .95, 1.05, dessus=lambda: [(-1.0, 1.0, -.85, -.1, .983, .6)])
def _(I, r): [I.bloc((q*.75, -.48, .42), (.5, .8, .84), 'Roche', .06) for q in (-1, 1)]; I.bloc((0, -.48, .91), (2.15, .92, .14), 'Roche', .04, ton=1.05); runes(I, [(-.8+.4*i, .91, i+1) for i in range(5)], .045, -.946)
@art(MUR, 'engrenages', 2.2, .7, 2.5)
def _(I, r):
    for x, z, ra, y in ((-.45, .95, .62, -.25), (.5, 1.5, .48, -.25), (.62, .55, .36, -.42)):
        I.rond((x, y+.07, z), (x, y-.07, z), ra*.82, n=18, mat='Rouille', ton=I.ton(.7, 1.05)); [I.bloc((x+math.cos(a)*ra*.88, y, z+math.sin(a)*ra*.88), (ra*.2, .13, ra*.17), 'Rouille', .012, (0, -a, 0)) for a in [i/14*math.tau for i in range(14)]]; I.rond((x, -.02, z), (x, y-.16, z), .07, n=8, mat='Metal'); [I.rond((x+math.cos(a)*ra*.45, y-.072, z+math.sin(a)*ra*.45), (x+math.cos(a)*ra*.45, y-.078, z+math.sin(a)*ra*.45), ra*.15, n=9, mat='Creux') for a in (0, 1.57, 3.14, 4.71)]
    I.bloc((0, -.06, 1.2), (2.1, .08, 2.3), 'Roche', .03, ton=.65)
@art(LIBRE, 'golem en morceaux', 2.05, 1.55, 1.35)
def _(I, r): I.bloc((0, .1, .5), (.95, .7, .9), 'Roche', .12, (.1, .15, .2), ton=.85); I.bloc((-.65, -.25, .22), (.5, .42, .4), 'Roche', .09, (.2, 0, .6)); I.boule((.05, -.3, .55), .11, 'Rune', 1, ton=.35); [I.bloc((x, y, .16), (.55, .28, .28), 'Roche', .07, (0, .05, a), ton=I.ton(.75, 1)) for x, y, a in ((.68, -.35, .5), (.6, .5, -.4), (-.7, .45, 1.2))]; I.bloc((.1, .15, 1.1), (.42, .4, .34), 'Roche', .08, (.3, .2, .4)); [I.boule((.02+q*.09, -.06, 1.12), .03, 'Rune', 1, ton=.4) for q in (-1, 1)]
@art(LIBRE, 'cercle de runes', 2.6, 2.6, .05)
def _(I, r): n = 28; [[I.poutre((math.cos(i/n*math.tau)*q, math.sin(i/n*math.tau)*q, .006), (math.cos((i+1)/n*math.tau)*q, math.sin((i+1)/n*math.tau)*q, .006), .008, .03, 'Rune', .001, ton=.7) for i in range(n)] for q in (1.2, .82)]; [I.poutre((math.cos(a)*.88, math.sin(a)*.88, .007), (math.cos(a+.1)*1.12, math.sin(a+.1)*1.12, .007), .008, .028, 'Rune', .001) for a in [i/9*math.tau for i in range(9)]]; [I.poutre((math.cos(a)*.4, math.sin(a)*.4, .007), (math.cos(a+1.571)*.4, math.sin(a+1.571)*.4, .007), .008, .035, 'Rune', .001) for a in (0, 1.571, 3.142, 4.712)]
@art(MUR, 'rayonnages noyes', 1.9, .55, 2.9)
def _(I, r): zs = (.35, .85, 1.35, 1.85, 2.35); [I.bloc((q*.9, -.24, 1.42), (.09, .44, 2.82), 'Bois', .02, ton=.55) for q in (-1, 1)]; [I.bloc((0, -.24, z), (1.72, .42, .06), 'Bois', .015, (0, I.us(.012), 0), ton=I.ton(.5, .7)) for z in zs]; [livres(I, r, -.82, .8-r.uniform(0, .7), -.24, z+.032, .36) for z in zs]; I.bloc((0, -.03, 1.42), (1.7, .03, 2.7), 'Bois', .004, ton=.4)
@art(LIBRE, 'pupitre de pierre', .9, .8, 1.35)
def _(I, r): I.bloc((0, 0, .1), (.8, .7, .2), 'Roche', .05); I.bloc((0, 0, .6), (.38, .34, .84), 'Roche', .06, haut=(.85, .85)); I.bloc((0, 0, 1.09), (.78, .6, .09), 'Roche', .03, (.42, 0, 0)); [I.bloc((q*.15, -.02, 1.155), (.28, .36, .035), 'Tissu', .01, (.42, 0, 0), ton=1.15) for q in (-1, 1)]
@art(LIBRE, 'coffre du donjon', 1.3, .85, .95)
def _(I, r): I.bloc((0, 0, .27), (1.15, .7, .52), 'Bois', .03, ton=.7); I.rond((-.575, 0, .55), (.575, 0, .55), .34, n=12, mat='Bois', ton=.8); [I.bloc((q*.42, 0, .27), (.09, .74, .54), 'Rouille', .012) for q in (-1, 1)]; [I.rond((q*.42-.045, 0, .55), (q*.42+.045, 0, .55), .36, n=12, mat='Rouille') for q in (-1, 1)]; I.bloc((0, -.37, .5), (.2, .05, .24), 'Ble', .015, ton=.8)
@art(LIBRE, 'feu de camp', 1.5, 1.5, .85)
def _(I, r): [I.bloc((math.cos(a)*.58, math.sin(a)*.58, .11), (.22, .3, .22), 'Roche', .06, (0, 0, a), ton=I.ton(.7, 1.05)) for a in [i/11*math.tau for i in range(11)]]; [I.rond((math.cos(a)*.42, math.sin(a)*.42, .07), (-math.cos(a)*.08, -math.sin(a)*.08, .38), .055, .045, 7, 'Bois', ton=.5) for a in (0, 1.05, 2.1, 3.15, 4.2, 5.25)]; [I.tour([(.17-.03*i, 0), (.13, .16), (.015, .5-.1*i)], 7, 'Lumiere' if i == 0 else 'Braise', (-.06+.07*i, .05-.05*i, .2)) for i in range(3)]; I.tour([(.36, .01), (.36, .03)], 11, 'Creux', ton=2)
@art(LIBRE, 'rondins pour s asseoir', 1.5, .5, .5)
def _(I, r): I.rond((-.7, 0, .24), (.7, 0, .24), .21, .19, 10, 'Bois', ton=.85); [I.rond((q*.7, 0, .24), (q*.715, 0, .24), .17, n=10, mat='Bois clair') for q in (-1, 1)]; [I.bloc((q*.45, 0, .05), (.14, .48, .1), 'Roche', .025) for q in (-1, 1)]
@art(MUR, 'couche de paille', 1.12, 2.15, .35)
def _(I, r): I.boule((0, -1.05, .1), (.5, .98, .12), 'Ble', 2, .1, ton=.75); I.bloc((.02, -1.3, .235), (.85, 1.2, .05), 'Volet vert', .02, (0, 0, .06), ton=.7); I.bloc((0, -.32, .26), (.5, .3, .11), 'Tissu', .045)
@art(LIBRE, 'herse', 2.6, .4, 2.6)
def _(I, r): [I.bloc((q*1.18, 0, 1.3), (.24, .36, 2.58), 'Roche', .05) for q in (-1, 1)]; [I.poutre((-.95+i*.19, 0, .06), (-.95+i*.19, 0, 2.5), .045, .045, 'Rouille') for i in range(11)]; [I.poutre((-1.05, .03, z), (1.05, .03, z), .06, .035, 'Rouille') for z in (.4, 1.0, 1.6, 2.2)]
@art(MUR, 'tombe murale', 2.1, .7, 1.5)
def _(I, r): [I.bloc((0, -.34, z), (2.05, .64, .14), 'Roche', .035) for z in (.07, .75, 1.42)]; [I.bloc((q*.96, -.34, z), (.14, .62, .54), 'Roche', .03) for q in (-1, 1) for z in (.41, 1.08)]; I.bloc((0, -.03, .75), (1.8, .04, 1.3), 'Creux', .003); [(os_(I, (-.55, -.35, z), (.0, -.4, z)), os_(I, (.05, -.32, z), (.6, -.36, z)), os_(I, (-.5, -.22, z), (.4, -.2, z)), crane(I, -.72, -.32, z-.02)) for z in (.165, .845)]
@sol('gros rocher', .95, 1.6)
def _(I, r): k = r.uniform(.75, 1.05); I.boule((0, 0, .45*k), (.72*k, .6*k, .85*k), 'Roche', 2, .2, ton=[I.ton(.62, .98) for _ in range(320)], lisse=False); I.boule((.5*k, .32*k, .2*k), (.36*k, .32*k, .36*k), 'Roche', 1, .2, ton=I.ton(.7, .95), lisse=False); [I.boule((I.us(.3), I.us(.25), 1.15*k), (.2, .16, .06), 'Feuillage' if i else 'Mousse luisante', 1, .2, ton=.6) for i in range(3)]
