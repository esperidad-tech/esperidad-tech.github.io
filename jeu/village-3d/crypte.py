"""La crypte sous l'église, composée à la main d'après l'image de Romain (references/crypte.jpg).
Le domaine d'Anselme, le vieux sonneur un peu sourd : au milieu, la nef aux voûtes à nervures ; à gauche la niche à la croix et le banc de pierre ; à droite son coin (cierges, cordes, cloche fêlée, champignons) et le vieux tombeau ; au fond, trois marches et la source.
Repère : celui de l'église ; z = 0 est le sol de la crypte. On entre par la gauche (la grille de l'escalier), on ressort au sud (vers la longue galerie)."""
import math, random
from mathutils import Matrix, Vector, noise
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely.affinity import rotate as tourne
import peinture, objets as O, objets2 as M2, deco as D
from objets import C, nu, mel, u, B, P, EN, CU, TI, OS, ME, PA, MA, EM, CI, VE, FE, LI
from pierres import *
from formes import Forme
from remplir import Piece, rect
import salles
from salles import Salle
XN, XA = 2.4, 4.42; YP = (-1.65, 1.85, 5.35); ZS, HV = 2.05, 1.95; YB = {'A':.1, 'B':3.6}; ZA, HA, LA = 1.5, 1.2, 1.5; YC, RC, ZC = 8.2, 2.15, .51
NICHES = ((-.98, 1.22), (-.33, 1.5), (.33, 1.5), (.98, 1.22)); OCRE, OS_ = '#a5673c', '#dccfae'
peinture.SURF['Luit bleu'] = (None, 1, 0, 0, (1, 1)); peinture.SURF['Rayon'] = (None, 1, 0, 0, (1, 1))
# ------------------------------------------------------------------ les objets de la crypte, chacun fait pour elle
def cierge(I, h=.2, r=.03, coule=5, allume=True, penche=0):
    """un gros cierge qui a coulé"""
    with I.dans(R(penche, 4, 'X')):
        I.tour([(r*1.25, 0), (r*1.06, h*.12), (r, h*.4), (r*.97, h*.9), (r*.86, h), (r*.4, h*.975)], 14, CI, ton=nu(I, 'cire', .88, .98), irr=.09)
        for _ in range(coule): a = I.r.uniform(0, tau); l = h*I.r.uniform(.35, .98); I.tube([(math.cos(a)*r*.93, math.sin(a)*r*.93, h*.985), (math.cos(a)*r*1.08, math.sin(a)*r*1.08, h*.88), (math.cos(a+.1)*r*1.1, math.sin(a+.1)*r*1.1, h-l)], [r*.16, r*.2, r*.3], CI, nu(I, 'cire', .9, 1), 6)
        if coule: I.tour([(r*1.7, 0), (r*1.5, r*.16), (r*1.1, r*.3), (r*.9, r*.3)], 14, CI, ton=nu(I, 'cire', .86, .95), irr=.2)
        I.rond((0, 0, h*.97), (.002, 0, h+.014), .0022, .0018, 5, MA, ton=C['noir'])
        if allume: O.flamme(I, (0, 0, h+.008), .042)
def coulures(I, l=.3, n=5, h=.22):
    """la cire qui a débordé du bord d'une pierre et qui pend ; l'arête est à l'origine, on regarde de -y"""
    I.boule((0, .05, .004), (l*.5, .07, .012), CI, 2, .25, ton=nu(I, 'cire', .88, .96))
    for i in range(n): x = (i/(n-1)-.5)*l*.8 if n > 1 else 0; L = h*I.r.uniform(.3, 1); I.tube([(x, .03, .01), (x, -.008, .004), (x+u(I, .006), -.016, -.03), (x+u(I, .01), -.014, -L*.6), (x+u(I, .01), -.012, -L)], [.012, .013, .01, .008, .012], CI, nu(I, 'cire', .9, 1), 7, 2)
def croix(I, h=.34):
    c = '#4a2c1e'; I.bloc((0, -.014, h*.02), (.042, .026, h), B, .008, ton=nu(I, c)); I.bloc((0, -.016, h*.17), (h*.62, .028, .042), B, .008, ton=nu(I, c)); O.clou(I, 0, -.034, h*.17, .008)
def lanterne_carree(I, w=.2, h=.32):
    """la lanterne carrée de l'image : quatre vitres, des croisillons, un toit à quatre pans, un gros anneau"""
    k = nu(I, '#6b3f26', .75, .85); q = w/2; I.bloc((0, 0, .015), (w*1.16, w*1.16, .03), ME, .006, ton=k); I.bloc((0, 0, .038), (w*1.02, w*1.02, .02), ME, .004, ton=k); z0, z1 = .045, h*.72
    [I.bloc((sx*q*.9, sy*q*.9, (z0+z1)/2), (.017, .017, z1-z0), ME, .003, ton=k) for sx in (-1, 1) for sy in (-1, 1)]; I.bloc((0, 0, z1+.008), (w*1.06, w*1.06, .022), ME, .004, ton=k)
    for a in range(4):
        with I.dans(R(a*math.pi/2, 4, 'Z')): I.bloc((0, -q*.86, (z0+z1)/2), (w*.84, .004, z1-z0), VE, .001, ton=(1, .72, .35)); [I.rond((-q*.86, -q*.91, z0+(0 if s else z1-z0)), (q*.86, -q*.91, z0+(z1-z0 if s else 0)), .0045, .0045, 5, ME, ton=k) for s in (0, 1)]
    z = z1+.018; I.ajoute([(sx*q*1.22, sy*q*1.22, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]+[(sx*q*.42, sy*q*.42, z+.075) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[3, 2, 1, 0], [4, 5, 6, 7]]+[[i, (i+1) % 4, 4+(i+1) % 4, 4+i] for i in range(4)], ME, k); I.bloc((0, 0, z+.095), (w*.42, w*.42, .035), ME, .008, ton=k); I.bloc((0, 0, z+.12), (w*.54, w*.54, .014), ME, .004, ton=k)
    I.tube([(math.cos(i/18*tau)*.062, 0, z+.185+math.sin(i/18*tau)*.062) for i in range(18)], .0075, ME, k, 8, 0, True)
    with I.dans(T((0, 0, .05))): cierge(I, .12, .03, 4)
    I.boule((0, 0, .19), (.018, .018, .035), FE, 2, ton=(1, .55, .14))
def champignon(I, p, k=1.0, c='#e6d8bd'):
    x, y, z = p; h = .06*k*I.r.uniform(.7, 1.3); r = .034*k*I.r.uniform(.75, 1.25); dx, dy = u(I, .014*k), u(I, .014*k); q = nu(I, c, .82, 1.08)
    I.tube([(x, y, z-.01), (x+dx*.4, y+dy*.4, z+h*.5), (x+dx, y+dy, z+h)], [r*.36, r*.27, r*.3], MA, nu(I, '#efe5cf', .88, 1), 7, 1); I.tour([(r*.3, -.004), (r*.92, -.003), (r*1.02, .004), (r*.93, r*.36), (r*.62, r*.66), (r*.24, r*.8), (.001, r*.82)], 12, MA, (x+dx, y+dy, z+h), ton=q)
def bac_champignons(I, l=.95, p=.42, h=.15, dens=44, sortes=('#e6d8bd', '#c99b6a', '#efe6d2')):
    """un bac de paille et de terre, et les champignons d'Anselme"""
    for s in (-1, 1): I.bloc((0, s*(p/2-.011), h/2), (l, .022, h), B, .006, ton=nu(I, 'gris', .7, 1)); I.bloc((s*(l/2-.011), 0, h/2), (.022, p-.045, h*.96), B, .006, ton=nu(I, 'gris', .7, 1))
    I.nappe(lambda a, b: ((a-.5)*(l-.05), (b-.5)*(p-.05), h*.74+.02*ns(a*6, b*4, l*9)), 14, 6, MA, lambda a, b: nu(I, '#5a4330' if I.r.random() < .7 else '#a98f55', .7, 1.05)); [I.tube([(X, Y, h*.78), (X+u(I, .05), Y+u(I, .05), h*.86)], .0022, OS, nu(I, 'jaune', .5, .8), 4) for X, Y in [(u(I, l*.44), u(I, p*.4)) for _ in range(50)]]
    foy = [(u(I, l*.4), u(I, p*.32), I.r.choice(sortes)) for _ in range(max(3, dens//8))]
    for i in range(dens): X, Y, c = foy[i % len(foy)]; X, Y = max(-l*.45, min(l*.45, X+u(I, .075))), max(-p*.4, min(p*.4, Y+u(I, .075))); champignon(I, (X, Y, h*.8), I.r.uniform(.85, 1.75), c)
def champignonniere(I, l=1.35, h=1.72, p=.46):
    """les étagères à champignons : quatre bacs, un arrosoir de poche, une étiquette par sorte"""
    for x in (-l/2, l/2): [I.poutre((x+u(I, .012), y, .002), (x+u(I, .02), y, h+u(I, .04)), .07, .06, B, .016, ton=nu(I, 'gris', .75, 1)) for y in (-p+.04, -.04)]; [I.bloc((x, -p/2, z), (.05, p, .05), B, .012, ton=nu(I, 'gris', .75, 1)) for z in (.2, .64, 1.08, 1.5)]
    for i, z in enumerate((.225, .665, 1.105, 1.525)):
        with I.dans(T((u(I, .015), -p/2, z))): bac_champignons(I, l-.1, p-.05, .14, (64, 70, 60, 48)[i], (('#e6d8bd', '#efe6d2'), ('#b9793f', '#cf9a5e'), ('#efe6d2', '#d9c7a6'), ('#8d6a52', '#a98468'))[i]); I.bloc((-l*.28+i*.17, -p/2+.01, .07), (.11, .006, .06), PA, .001, (0, u(I, .08), 0), ton=C['parchemin']); [I.bloc((-l*.28+i*.17+u(I, .004), -p/2+.0055, .083-.013*k), (.07, .001, .003), MA, .0003, ton=C['encre']) for k in range(3)]
def baton_champignons(I, L=.8):
    """une bûche moussue percée, où poussent des pleurotes ; appuyée debout"""
    I.tube([(0, -.02, 0), (.02, -.04, L*.5), (-.01, 0, L)], [.085, .08, .074], B, nu(I, '#5b4433'), 12, 3)
    for i in range(11):
        a, z = -math.pi/2+u(I, 1.2), I.r.uniform(.1, .92)*L; c = nu(I, '#d8c3a0', .8, 1.1); M = T((math.cos(a)*.075, -.03+math.sin(a)*.075, z)) @ R(a+math.pi/2, 4, 'Z')
        with I.dans(M): [I.tour([(.004, -.012), (.03*k, .0), (.048*k, .014), (.042*k, .022), (.004, .016)], 11, MA, (u(I, .03), -.03*k, .018*j), ton=c) for j, k in enumerate((1.1, .85, .6))]
def cloche(I, r=.36, felure=True, c='#8f7440'):
    """une vieille cloche fêlée : la gorge en haut, l'ouverture en bas, à z = 0"""
    pr = [(.98, .0), (1.0, .03), (.93, .12), (.8, .3), (.68, .55), (.6, .85), (.57, 1.05), (.5, 1.18), (.3, 1.25), (.02, 1.27)]; k = nu(I, c, .82, .95); I.tour([(r*a, r*z) for a, z in pr], 30, ME, ton=k, irr=.012); I.tour([(r*.9, 0), (r*.72, r*.3), (r*.5, r*.95), (.01, r*1.05)], 24, ME, (0, 0, .004), ton=mel(k, 'noir', .6))
    for z, q in ((.17, .905), (.24, .85), (.98, .59), (1.06, .575)): I.tour([(r*q-.006, 0), (r*q+.012, .004), (r*q+.012, .014), (r*q-.006, .018)], 30, ME, (0, 0, r*z), ton=nu(I, c, .95, 1.1), anneau=True)
    for i in range(12): a = i/12*tau; I.bloc((math.cos(a)*r*.602, math.sin(a)*r*.602, r*.8), (.02, .035, .055), ME, .004, (0, 0, a), ton=nu(I, c, 1, 1.15))       # une frise de petites feuilles
    if felure: q = [(-1.5, .0), (-1.42, .2), (-1.55, .38), (-1.45, .56), (-1.52, .74)]; rr = lambda z: r*(1.0-.37*min(1, z/.8)**.75)*1.01; I.tube([(math.cos(a)*rr(z), math.sin(a)*rr(z), r*z) for a, z in q], [.014, .011, .009, .006, .002], MA, C['noir'], 5, 2)
    [I.tube([(s*r*.08, 0, r*1.24), (s*r*.14, 0, r*1.42), (s*r*.04, 0, r*1.52)], .022, ME, nu(I, c, .8, .95), 8, 3) for s in (-1, 1)]; I.tube([(-r*.12, 0, r*1.5), (0, 0, r*1.56), (r*.12, 0, r*1.5)], .026, ME, nu(I, c, .8, .95), 8, 2)
def chevalet_cloche(I, r=.36):
    """la cloche fêlée de son père, pendue dans son berceau de bois ; Anselme n'a jamais voulu la fondre"""
    w = r*1.45; H = r*1.56+.24
    for s in (-1, 1): [I.poutre((s*w, y*r*1.15, .002), (s*w*.96, y*.05, H+.05), .1, .09, B, .02, ton=nu(I, 'sombre', .8, 1.1)) for y in (-1, 1)]; I.bloc((s*w, 0, .12), (.09, r*2.1, .1), B, .02, ton=nu(I, 'sombre', .8, 1.1))
    O.poutre_tordue(I, (-w-.16, 0, H+.06), (w+.16, 0, H+.05), .15, .15, 'brun', .5); [I.tube([(s*.05, -.085, H+.13), (s*.05, -.085, H-.02), (s*.05, 0, H-.06), (s*.05, .085, H-.02), (s*.05, .085, H+.13)], .012, ME, nu(I, 'fer', .7, .9), 7, 1) for s in (-1, 1)]
    with I.dans(T((0, 0, .19))): cloche(I, r)
def battants(I, l=1.0):
    """au mur : les vieux battants de cloche, pendus par la tête, et deux clochettes"""
    I.bloc((0, -.02, 0), (l, .04, .1), B, .012, ton=nu(I, 'sombre')); L = (.62, .5, .42, .3)
    for i, h in enumerate(L): x = -l/2+.12+i*.22; I.rond((x, -.03, .0), (x, -.1, .015), .012, .012, 7, ME, ton=nu(I, 'fer', .7, .9)); I.tube([(x+math.cos(q/10*tau)*.026, -.085, -.02+math.sin(q/10*tau)*.026) for q in range(10)], .007, ME, nu(I, 'fer', .7, .9), 6, 0, True); I.tube([(x, -.085, -.045), (x+u(I, .006), -.08, -h*.72)], [.011, .015], ME, nu(I, 'fer', .7, .95), 9); I.boule((x, -.08, -h*.8), (.036+.01*(i == 0), .036, .05), ME, 2, .06, ton=nu(I, 'fer', .7, .95)); I.rond((x, -.08, -h*.86), (x, -.08, -h), .017, .013, 9, ME, ton=nu(I, 'fer', .7, .95))
    x = l/2-.1; I.tour([(.052, 0), (.05, .012), (.036, .05), (.028, .075), (.004, .085)], 16, ME, (x, -.075, -.16), ton=C['laiton']); I.tube([(x, -.075, -.07), (x, -.07, .02)], .004, CU, C['cuirf'], 6); I.boule((x, -.075, -.165), .012, ME, 1, ton=nu(I, 'fer'))
def sechoir_cierges(I, l=1.0, h=1.45, p=.5):
    """le cadre où sèchent les cierges trempés, la mèche sur une baguette, et la bassine de cire au-dessous"""
    for x in (-l/2, l/2): [I.poutre((x, y*p/2, .002), (x+u(I, .015), y*p/2*.8, h), .06, .055, B, .014, ton=nu(I, 'chene')) for y in (-1, 1)]; I.bloc((x, 0, h), (.055, p*.95, .055), B, .014, ton=nu(I, 'chene')); I.bloc((x, 0, h*.42), (.045, p*.9, .045), B, .012, ton=nu(I, 'chene'))
    for j in range(5):
        y = (j-2)*p*.19; z = h+.04; I.rond((-l/2-.05, y, z), (l/2+.05, y+u(I, .01), z), .009, .009, 7, B, ton=nu(I, 'clair')); L = (.34, .3, .26, .38, .22)[j]; r = (.016, .013, .019, .012, .017)[j]
        for i in range(8): x = -l/2+.09+i*(l-.18)/7+u(I, .008); I.tube([(x, y, z+.01), (x, y-.006, z-.04), (x, y-.004, z-.07)], .0016, TI, C['lin_'], 4); I.tour([(r*.55, 0), (r*1.08, .012), (r, L*.5), (r*.86, L*.94), (r*.3, L)], 10, CI, (x, y-.004, z-.065-L), ton=nu(I, 'cire' if j % 2 else '#e8c98c', .85, 1), irr=.05)
    with I.dans(T((0, 0, .02))):
        I.tour([(.2, 0), (.24, .05), (.235, .1), (.2, .1)], 16, ME, (0, 0, .12), ton=nu(I, 'fer', .6, .75)); [I.rond((math.cos(a)*.18, math.sin(a)*.18, 0), (math.cos(a)*.2, math.sin(a)*.2, .14), .015, .015, 7, ME, ton=nu(I, 'fer', .6, .75)) for a in (.5, 2.6, 4.7)]
        with I.dans(T((0, 0, .2))): O.braises(I, .26, .26, 26, .04)
        I.tour([(.12, 0), (.2, .05), (.215, .17), (.225, .175), (.205, .17), (.19, .06), (.11, .02)], 20, ME, (0, 0, .26), ton=nu(I, 'cuivre', .6, .8)); I.tour([(.19, 0), (.003, .003)], 18, CI, (0, 0, .39), ton=C['#e8c98c'])
def cordes_au_mur(I, n=3):
    """les grosses cordes des cloches, lovées et pendues, le bout tressé de rouge"""
    I.bloc((0, -.02, .02), (n*.3, .04, .09), B, .012, ton=nu(I, 'sombre'))
    for i in range(n):
        x = (i-(n-1)/2)*.29; I.rond((x, -.03, .02), (x, -.15, .05), .016, .018, 8, B, ton=nu(I, 'clair')); c = ('lin_', '#b89a68', '#cbb48c')[i % 3]
        for k in range(5): a = .115-.006*k; b = .3+.02*(k % 3)-.03*i; I.tube([(x+math.sin(q/16*tau)*a*(1+.25*(math.cos(q/16*tau) < 0)), -.045-.021*k, .055-b+math.cos(q/16*tau)*b) for q in range(16)], .0135, TI, nu(I, c, .82, 1), 7, 1, True)
        I.tour([(.03, 0), (.036, .03), (.03, .06)], 10, TI, (x, -.09, .02), ton=nu(I, c, .7, .8)) if False else I.tube([(x+.03, -.12, -.52), (x+.035, -.125, -.72)], [.02, .017], TI, C[('rouge_', 'embleu', 'souci')[i % 3]], 9, 1)
def tableau_cles(I, l=.75):
    """les clés de l'église, chacune à son clou, et une place vide avec son nom"""
    I.bloc((0, -.018, 0), (l, .032, .46), B, .012, ton=nu(I, 'rouge')); n = 0
    for j in range(2):
        for i in range(5):
            x, z = -l/2+.09+i*(l-.18)/4, .16-.21*j; I.rond((x, -.03, z), (x, -.065, z+.006), .005, .006, 6, ME, ton=nu(I, 'fer')); I.bloc((x, -.036, z+.045), (.085, .003, .024), PA, .0005, ton=C['parchemin']); I.bloc((x, -.038, z+.045), (.05, .001, .005), MA, .0003, ton=C['encre']); n += 1
            if n == 4: continue
            k = I.r.uniform(.75, 1.2); c = nu(I, ('fer', 'laiton', 'cuivre')[n % 3], .7, .95); I.tube([(x+math.cos(q/10*tau)*.018*k, -.05, z-.012*k+math.sin(q/10*tau)*.018*k) for q in range(10)], .0042*k, ME, c, 6, 0, True); I.rond((x, -.05, z-.03*k), (x+u(I, .006), -.048, z-.115*k), .0045*k, .0045*k, 7, ME, ton=c); I.bloc((x+.013*k, -.048, z-.1*k), (.024*k, .006, .024*k), ME, .001, ton=c)
def gisant(I, L=2.15, l=.92):
    """le tombeau du premier sonneur : la cuve sculptée d'arcades, l'homme couché en habit de pierre, une clochette dans les mains, son chat aux pieds"""
    k = lambda a=.85, b=1.02: nu(I, '#b5a78d', a, b); pierre(I, T((0, 0, .09)), l*1.12, L*1.06, .18, .05, k()); I.bloc((0, 0, .44), (l*.92, L*.93, .56), P, .02, ton=k(.7, .75)); pierre(I, T((0, 0, .76)), l*1.08, L*1.03, .13, .045, k())
    for s in (-1, 1):
        for i in range(6): y = (i-2.5)*L*.152; I.tour([(.035, 0), (.026, .04), (.024, .32), (.036, .36)], 9, P, (s*l*.505, y-L*.076, .2), ton=k()); I.tube([(s*l*.505, y+math.cos(q/8*math.pi)*L*.066, .55+math.sin(q/8*math.pi)*.09) for q in range(9)], .024, P, k(), 7); I.boule((s*l*.505, y, .435), (.036, .042, .05), P, 2, .1, ton=k()); I.tour([(.07, 0), (.075, .02), (.048, .16), (.03, .2)], 9, P, (s*l*.5, y, .2), ton=k())
        I.tour([(.035, 0), (.026, .04), (.024, .32), (.036, .36)], 9, P, (s*l*.505, 3.5*L*.152-L*.076, .2), ton=k())
    z = .83; pc = k(.92, 1.02); I.bloc((0, L*.38, z+.05), (.42, .3, .1), P, .04, ton=k()); I.boule((0, L*.375, z+.19), (.105, .125, .12), P, 3, .03, ton=pc); I.boule((0, L*.36, z+.305), (.019, .034, .03), P, 2, ton=pc)     # le coussin, la tête, le nez
    [I.boule((s*.036, L*.385, z+.283), (.02, .012, .008), P, 2, ton=k(.7, .75)) for s in (-1, 1)]; I.tube([(-.04, L*.325, z+.265), (0, L*.318, z+.285), (.04, L*.325, z+.265)], .007, P, k(.7, .75), 6, 2); I.tour([(.11, -.02), (.135, .0), (.125, .06), (.1, .09)], 16, P, (0, L*.375, z+.1), ton=k()) if False else [I.boule((math.cos(a)*.085, L*.31+math.sin(a)*.03, z+.2), (.04, .05, .05), P, 2, .2, ton=k()) for a in (3.6, 4.2, 4.7, 5.2, 5.8)]     # la barbe
    def robe(a, b):           # le corps sous la robe : plus large aux épaules, des plis qui descendent
        y = L*.28-b*L*.62; w = .27-.05*b+.04*math.sin(b*3); t = (a-.5)*math.pi; h = .2-.05*b+.02*math.sin(b*8); f = .016*math.sin(a*22+b*2)*min(1, b*2.5); return (math.sin(t)*w, y, z+math.cos(t)*(h+f)+.002)
    I.nappe(robe, 40, 26, P, lambda a, b: pc); [I.tube([(s*.25, L*.25, z+.12), (s*.29, L*.12, z+.15), (s*.17, L*.06, z+.24), (s*.03, L*.1, z+.27)], [.07, .068, .06, .042], P, k(.9, 1), 11, 3) for s in (-1, 1)]; [I.boule((s*.028, L*.115, z+.285), (.032, .06, .028), P, 2, .05, ton=pc) for s in (-1, 1)]; I.tour([(.05, 0), (.045, .02), (.03, .055), (.006, .07)], 14, P, (0, L*.085, z+.3), ton=k()); [I.boule((s*.08, -L*.36, z+.11), (.055, .1, .085), P, 2, .05, ton=pc) for s in (-1, 1)]
    I.boule((0, -L*.44, z+.075), (.17, .1, .085), P, 3, .06, ton=k()); I.boule((.12, -L*.445, z+.12), (.062, .058, .056), P, 2, ton=k()); [I.tour([(.02, 0), (.002, .035)], 6, P, (.12+s*.032, -L*.445, z+.16), ton=k()) for s in (-1, 1)]; I.tube([(-.15, -L*.44, z+.06), (-.1, -L*.5+.02, z+.05), (.06, -L*.49, z+.05)], [.024, .022, .014], P, k(), 8, 3)
def loculus(I, l=.62, h=.5, p=.3, quoi=0):
    """une petite niche funéraire creusée dans le mur, vue de -y ; le bord est à l'origine"""
    n = 12; ar = [(math.cos(i/n*math.pi)*l/2, h*.45+math.sin(i/n*math.pi)*h*.5) for i in range(n+1)]; pr = [(l/2, 0)]+ar+[(-l/2, 0)]; m = len(pr); I.ajoute([(x, y, z) for y in (.0, p) for x, z in pr], [[i, i+1, m+i+1, m+i] for i in range(m-1)]+[[m-1, 0, m, 2*m-1], [m+i for i in range(m)][::-1]], P, nu(I, '#6d5d49', .5, .62), False)
    for i in range(5): a, b = pr[1+i*n//5], pr[1+(i+1)*n//5]; c = Vector(((a[0]+b[0])/2, 0, (a[1]+b[1])/2)); pierre(I, T((c.x*1.13, -.03, h*.45+(c.z-h*.45)*1.13)) @ R(-math.atan2(c.z-h*.45, c.x), 4, 'Y'), .11, .16, math.dist(a, b)*1.12, .025, teinte(I))
    pierre(I, T((0, -.03, -.05)), l*1.22, .2, .1, .03, teinte(I)); [pierre(I, T((s*l*.56, -.02, h*.2)), .1, .14, h*.44, .025, teinte(I)) for s in (-1, 1)]
    with I.dans(T((0, .1, .004))):
        if quoi == 0: [crane(I, x, y, z, k, a) for x, y, z, k, a in ((-.15, .02, 0, 1, .2), (.05, .06, 0, .95, -.3), (.2, .0, 0, .9, .4), (-.05, .06, .15, .9, .1))]
        if quoi == 1: O.pot(I, .1, .2, 'gres', 'embleu'); [crane(I, .2, .03, 0, .95, -.4)]; I.dans
        if quoi == 2:
            [I.rond((-.22+u(I, .02), .02+.05*(i % 3), .025+.045*(i//3)), (.22+u(I, .02), .02+.05*(i % 3), .025+.045*(i//3)), .017, .014, 7, OS, ton=nu(I, OS_, .75, 1)) for i in range(7)]; crane(I, 0, .05, .15, 1, 0)
        if quoi == 3:
            for x, q in ((-.17, 1), (.0, 1.2), (.17, .9)): I.dans; I.tour([(.045*q, 0), (.075*q, .05*q), (.07*q, .13*q), (.035*q, .17*q), (.048*q, .19*q), (.03*q, .2*q)], 14, P, (x, .04, 0), ton=nu(I, ('terre', 'gres', 'brun')[int(q*10) % 3], .6, .9))
def crane(I, x, y, z, k=1, a=0):
    with I.dans(T((x, y, z)) @ R(a, 4, 'Z')): c = nu(I, OS_, .8, 1); I.boule((0, .01, .098*k), (.07*k, .085*k, .07*k), OS, 2, .04, ton=c); I.bloc((0, -.045*k, .045*k), (.075*k, .06*k, .055*k), OS, .015, ton=c); [I.boule((s*.027*k, -.062*k, .09*k), (.018*k, .016*k, .02*k), MA, 1, ton=C['noir']) for s in (-1, 1)]; I.boule((0, -.074*k, .062*k), (.008*k, .008*k, .012*k), MA, 1, ton=C['noir'])
def statue(I):
    """la vieille statue de la source : une femme en capuche qui penche sa cruche"""
    k = lambda a=.84, b=1.02: nu(I, '#a9a18e', a, b); pierre(I, T((0, 0, .2)), .86, .72, .42, .07, k()); pierre(I, T((0, 0, .46)), .68, .56, .12, .035, k()); z = .52
    def corps(a, b):        # la robe, de bas en haut, avec ses plis
        t = a*tau; h = b*1.02; w = .27-.13*b**.8+.03*math.sin(b*4); f = .024*math.sin(a*tau*9+math.sin(b*3)*1.2)*(1-b)**.6; return (math.sin(t)*(w+f)*1.05, math.cos(t)*(w+f)*.82+.05*b*b, z+h)
    I.nappe(corps, 54, 22, P, lambda a, b: mel(k(.9, .97), '#5c6a3c', max(0, .3-b)*ns(a*9, b*5, 1)*1.6)); I.boule((0, .04, z+1.02), (.17, .125, .1), P, 2, .03, ton=k())
    I.boule((0, -.0, z+1.23), (.078, .085, .1), P, 3, .02, ton=k(.95, 1.02)); I.boule((0, -.083, z+1.22), (.014, .02, .022), P, 2, ton=k()); [I.boule((s*.03, -.074, z+1.245), (.017, .01, .006), P, 1, ton=k(.55, .6)) for s in (-1, 1)]; I.boule((0, -.077, z+1.18), (.02, .008, .005), P, 1, ton=k(.55, .6))
    def capuche(a, b): t = (a-.5)*math.pi*1.62+math.pi/2; q = .135-.035*b**3*2; return (math.cos(t)*q*(1-.25*b*b), .025+math.sin(t)*q*1.05, z+1.0+.36*b-.05*math.sin(b*3)*(1-math.sin(t))*.5) if b < .97 else (0, .05, z+1.37)
    I.nappe(capuche, 26, 14, P, lambda a, b: k(.88, .94))
    for s in (-1, 1): I.tube([(s*.16, .03, z+.98), (s*.24, -.06, z+.78), (s*.15, -.24, z+.72), (s*.05, -.31, z+.77)], [.062, .066, .05, .034], P, k(.86, .96), 12, 3); I.boule((s*.045, -.32, z+.775), (.03, .036, .03), P, 2, .1, ton=k())
    with I.dans(T((0, -.33, z+.8)) @ R(1.95, 4, 'X')): I.tour([(.05, -.14), (.1, -.09), (.115, .0), (.085, .09), (.048, .15), (.062, .19), (.05, .19), (.036, .14)], 18, P, ton=k(.75, .85))
    I.tube([(0, -.5, z+.735), (0, -.545, z+.66), (0, -.56, z+.4), (0, -.565, z-.19)], [.018, .016, .017, .024], VE, (.7, .85, .95), 9, 3)
def bassin(I, W, r=.72):
    """le bassin en demi-lune où tombe la source ; le dos en y = 0"""
    n = 9
    for i in range(n):
        a = math.pi+(i+.5)/n*math.pi; q = r; [pierre(I, T((math.cos(a)*q, math.sin(a)*q, .13+.24*k)) @ R(a+math.pi/2, 4, 'Z'), math.pi*r/n*1.05, .19, .25-.014*k, .05, teinte(I, .1, .4, .9)) for k in range(2) if not (k and i == 1)]
    with W.obj('eau du bassin'): W.nappe(lambda a, b: (math.cos(math.pi*(1+a))*(r-.02)*b, math.sin(math.pi*(1+a))*(r-.02)*b, .335+.009*math.sin(b*30)*math.exp(-3*abs(b-.75))), 26, 14, LI, (.03, .075, .09))
def ex_voto(I, l=.3, h=.22, k=0):
    """une petite plaque de pierre gravée, merci pour un vœu : une cloche, une main, un cœur, un bateau"""
    pierre(I, T((0, -.02, 0)), l, .05, h, .016, nu(I, '#cbbfa6', .82, 1.02)); q = C['#4a3d2e']; y = -.0505
    L = {0:[[(-.05, -.04), (-.035, .0), (-.025, .04), (0, .055), (.025, .04), (.035, 0), (.05, -.04), (-.05, -.04)]], 1:[[(0, -.05), (-.045, 0), (-.035, .035), (0, .02), (.035, .035), (.045, 0), (0, -.05)]], 2:[[(-.06, -.01), (-.03, -.045), (.03, -.045), (.06, -.01), (-.06, -.01)], [(0, -.01), (0, .055), (.035, .01), (0, .01)]], 3:[[(-.03, -.05), (-.03, .0), (-.03, .045)], [(-.01, .0), (-.01, .055)], [(.012, .0), (.012, .05)], [(.034, .0), (.034, .035)], [(-.03, -.05), (.034, -.05), (.034, 0)]]}[k % 4]
    [I.tube([(x-l*.12, y-.004, z+.01) for x, z in p], .0035, MA, q, 5) for p in L]; [I.bloc((l*.2, y-.003, .045-.026*i), (l*.36-.03*(i % 2), .003, .006), MA, .0005, ton=q) for i in range(4)]
def prie_dieu(I):
    c = 'rouge'; [I.poutre((s*.24, y, .002), (s*.24, y, h), .05, .05, B, .012, ton=nu(I, c)) for s in (-1, 1) for y, h in ((.17, .82), (-.24, .24))]; I.bloc((0, -.06, .23), (.54, .4, .04), B, .012, ton=nu(I, c)); O.coussin(I, .46, .3, .09, 'rouge_') if False else None
    with I.dans(T((0, -.08, .255))): O.coussin(I, .46, .3, .08, 'rouge_')
    with I.dans(T((0, .13, .84)) @ R(.42, 4, 'X')): I.bloc((0, 0, 0), (.58, .3, .03), B, .01, ton=nu(I, c)); I.bloc((0, -.145, .02), (.56, .02, .03), B, .006, ton=nu(I, c)); I.dans; O.livre_ouvert(I, .36, .24, 'parchemin', O.lignes)
    I.bloc((0, .17, .5), (.46, .03, .3), B, .01, ton=nu(I, c, .7, .9)); I.bloc((0, .15, .5), (.03, .01, .2), ME, .002, ton=C['laiton']); I.bloc((0, .15, .54), (.11, .01, .03), ME, .002, ton=C['laiton'])
def candelabre(I, h=1.5, n=5):
    """un grand chandelier de fer à picots, un cierge par branche"""
    k = nu(I, 'fer', .5, .65); [I.tube([(0, 0, .16), (math.cos(a)*.14, math.sin(a)*.14, .14), (math.cos(a)*.25, math.sin(a)*.25, .02), (math.cos(a)*.29, math.sin(a)*.29, .035)], .013, ME, k, 8, 3) for a in (.4, 2.5, 4.6)]; I.tube([(0, 0, .1), (.006, 0, h*.5), (0, 0, h-.12)], .015, ME, k, 9, 2); [I.tour([(.015, 0), (.034, .015), (.015, .035)], 12, ME, (0, 0, z), ton=k) for z in (h*.3, h*.62)]
    for i in range(n): x = (i-(n-1)/2)*.15; z = h-.05*abs(i-(n-1)/2); I.tube([(0, 0, h-.3-.03*abs(i-2)), (x*.6, 0, h-.28-.04*abs(i-2)), (x, 0, z-.1), (x, 0, z)], .009, ME, k, 7, 3) if i != (n-1)/2 else I.rond((0, 0, h-.15), (0, 0, z), .01, .01, 7, ME, ton=k); I.tour([(.012, 0), (.046, .008), (.05, .02), (.03, .012)], 14, ME, (x, 0, z), ton=k); I.dans; pose_(I, cierge, x, 0, z+.012, I.r.uniform(.1, .24), .018, 3, i != 1)
def pose_(I, f, x, y, z, *a, rz=0, **k):
    with I.dans(T((x, y, z)) @ R(rz, 4, 'Z')): f(I, *a, **k)
def couronne(I, r=.5, n=8, ch=.7):
    """la couronne de fer suspendue sous la voûte ; l'origine est au crochet"""
    k = nu(I, 'fer', .5, .65); z = -ch-.42; O.chaine(I, (0, 0, 0), (0, 0, -ch), .016); [O.chaine(I, (0, 0, -ch), (math.cos(a)*r, math.sin(a)*r, z+.04), .011) for a in (.3, 2.4, 4.5)]; I.tube([(math.cos(i/40*tau)*r, math.sin(i/40*tau)*r, z) for i in range(40)], 1, ME, k, sect=[(-.008, -.045), (.008, -.045), (.008, .045), (-.008, .045)], ferme=True, plat=(0, 0, 1))
    for i in range(n):
        a = i/n*tau; x, y = math.cos(a)*r, math.sin(a)*r; I.tour([(.012, 0), (.045, .01), (.05, .024), (.03, .014)], 13, ME, (x, y, z+.045), ton=k); pose_(I, cierge, x, y, z+.058, I.r.uniform(.07, .17), .019, 4, i not in (2, 5))
def benitier(I):
    """la vasque de pierre accrochée au pilier, le mur en y = 0"""
    c = nu(I, '#b5a78d'); pierre(I, T((0, -.03, -.08)), .3, .14, .34, .05, c); I.tour([(.02, -.26), (.07, -.2), (.13, -.12), (.23, -.03), (.25, .03), (.22, .035), (.17, -.02), (.02, -.05)], 20, P, (0, -.23, 0), ton=c, irr=.05); I.tour([(.2, 0), (.003, .002)], 18, LI, (0, -.23, .012), ton=(.04, .08, .09))
def grenouille(I):
    c = nu(I, '#6f8f3a', .9, 1.05); I.boule((0, 0, .03), (.035, .045, .028), EM, 2, .05, ton=c); I.boule((0, -.036, .043), (.027, .024, .02), EM, 2, ton=c); [I.boule((s*.016, -.04, .064), .0085, EM, 1, ton=c) or I.boule((s*.017, -.047, .066), .0045, MA, 1, ton=C['noir']) for s in (-1, 1)]; [I.tube([(s*.028, .02, .025), (s*.055, .0, .03), (s*.045, -.03, .006), (s*.06, -.042, .003)], [.014, .01, .007, .008], EM, c, 7, 2) for s in (-1, 1)]
def souris(I): c = nu(I, '#8a7a6c'); I.boule((0, 0, .026), (.024, .042, .024), TI, 2, .05, ton=c); I.boule((0, -.04, .025), (.016, .025, .016), TI, 2, ton=c); [I.boule((s*.014, -.032, .044), (.011, .004, .012), TI, 1, ton=nu(I, '#c89a8c')) for s in (-1, 1)]; [I.boule((s*.009, -.055, .031), .0032, MA, 1, ton=C['noir']) for s in (-1, 1)]; I.tube([(0, .038, .018), (.02, .07, .008), (-.01, .11, .005), (.015, .145, .005)], [.004, .003, .0022, .0012], CU, nu(I, '#c89a8c'), 5, 3)
def toile(I, r=.5):
    """une toile d'araignée dans un coin : les fils partent de l'origine, vers +x et -z"""
    n = 6; A = [(-i/(n-1))*math.pi/2 for i in range(n)]; c = (.62, .62, .6); [I.tube([(0, 0, 0), (math.cos(a)*r*.6, -.02, math.sin(a)*r*.6), (math.cos(a)*r, 0, math.sin(a)*r)], .0014, TI, c, 3) for a in A]
    for k in range(1, 6): q = k/6*r; [I.tube([(math.cos(a)*q, -.012, math.sin(a)*q), (math.cos((a+b)/2)*q*.88, -.012, math.sin((a+b)/2)*q*.88), (math.cos(b)*q, -.012, math.sin(b)*q)], .001, TI, c, 3) for a, b in zip(A, A[1:])]
def torche_murale(I):
    """une torche dans son anneau de fer"""
    I.bloc((0, -.012, 0), (.09, .024, .26), ME, .006, ton=nu(I, 'fer', .6, .8)); I.tube([(0, -.02, .06), (0, -.1, .05), (0, -.15, .1)], .011, ME, nu(I, 'fer', .6, .8), 7, 2); I.tour([(.035, 0), (.04, .02), (.035, .035)], 12, ME, (0, -.16, .1), ton=nu(I, 'fer', .6, .8), anneau=True); I.tube([(0, -.1, -.24), (0, -.155, .05), (0, -.19, .3)], [.018, .022, .026], B, nu(I, 'brun'), 9, 1); I.tour([(.03, 0), (.045, .03), (.048, .1), (.036, .14)], 12, TI, (0, -.19, .26), ton=nu(I, '#4a3a2c')); [O.flamme(I, (u(I, .02), -.19+u(I, .02), .36), h) for h in (.16, .12, .1)]
def grille_battant(l=1.1, h=lambda x: 2.4, sens=1):
    """un vantail de la grande grille rouillée ; les gonds à l'origine, il s'étend vers +x (ou -x) ; h(x) suit l'arc"""
    F = Forme('grille'); F.peint = True; c = lambda a=.72, b=1.0: nu(F, OCRE, a, b); n = round(l/.155)
    for i in range(n+1): x = .02+(l-.05)*i/n; F.bloc((sens*x, 0, h(x)/2+.03), (.042, .042, h(x)-.04), ME, .008, (u(F, .006), u(F, .004), 0), ton=c())
    for z in (.26, 1.12, 1.78): F.bloc((sens*l/2, -.0, z), (l+.02, .062, .07), ME, .01, (0, u(F, .004), 0), ton=c()); [F.boule((sens*(.02+(l-.05)*i/n), s*.034, z), .013, ME, 1, ton=c(.9, 1.1)) for i in range(n+1) for s in (-1, 1)]
    [F.tube([(sens*(.02+(l-.05)*i/n+.0), 0, h(.02+(l-.05)*i/n)+.0), (sens*(.02+(l-.05)*i/n), 0, h(.02+(l-.05)*i/n)+.05)], [.024, .004], ME, c(), 6) for i in range(n+1)]
    if sens > 0: F.bloc((l-.1, 0, 1.12), (.2, .1, .3), ME, .018, ton=c(.7, .8)); [F.boule((l-.1+a*.075, -.05, 1.12+b*.12), .011, ME, 1, ton=c(1, 1.2)) for a in (-1, 1) for b in (-1, 1)]; [F.rond((l-.1, s*.049, 1.145), (l-.1, s*.0535, 1.145), .02, .02, 12, MA, ton=C['noir']) or F.bloc((l-.1, s*.0515, 1.105), (.014, .004, .06), MA, .001, ton=C['noir']) for s in (-1, 1)]
    return F
RUNES = {'fleche':[[(0, -.5), (0, .5)], [(-.3, .2), (0, .5), (.3, .2)]], 'eclair':[[(.25, .5), (-.25, .1), (.25, -.1), (-.25, -.5)]], 'pres':[[(-.25, -.5), (-.25, .5)], [(-.25, .45), (.25, .15), (-.25, -.12)]], 'croisee':[[(-.3, -.5), (.3, .5)], [(-.3, .5), (.3, -.5)]], 'losange':[[(0, .5), (.3, .1), (0, -.3), (-.3, .1), (0, .5)], [(0, -.3), (0, -.5)]], 'porte':[[(-.28, -.5), (-.28, .5), (.28, .2), (.28, -.5)]], 'deux':[[(-.25, .5), (.2, .2), (-.25, -.05), (.25, -.5)], [(-.25, .5), (-.25, -.05)]], 'arbre':[[(0, -.5), (0, .5)], [(-.3, .45), (0, .1), (.3, .45)]], 'triangle':[[(0, .5), (.42, -.35), (-.42, -.35), (0, .5)], [(0, .5), (0, -.35)]]}
def rune(n, k=.2):
    """un signe gravé : un creux sombre, et son bord bas qui prend la lumière"""
    o = []
    for dx, dz, w, c in ((.06, -.07, .1, '#d8d2c0'), (0, 0, .12, '#2f2b28')):
        for p in RUNES[n]:
            for (x0, z0), (x1, z1) in zip(p, p[1:]):
                d = Vector((x1-x0, z1-z0)); m = max(1, round(d.length/.25)); q = Vector((-d.y, d.x)).normalized()*w/2; e = d.normalized()*w*.3
                for i in range(m): a = Vector((x0, z0))+d*i/m-(e if i == 0 else e*0); b = Vector((x0, z0))+d*(i+1)/m+(e if i == m-1 else e*0); o.append(([((v.x+dx*w*3)*k, (v.y+dz*w*3)*k) for v in (a-q, b-q, b+q, a+q)], c))
    return o
# ------------------------------------------------------------------ la crypte
def faire():
    """rend (murs, plafond, objets, eau, grilles, rayons), les lumières et la pièce"""
    F, G, I, W = Forme('crypte', 5), Forme('crypte plafond', 6), Forme('crypte objets', 7), Forme('crypte eau', 8)
    for q in (F, G, I, W): q.peint = True
    r = I.r; AR = lambda yc: (1.2, 1.32, 1.2)
    hv = lambda t: ZS+HV*math.sqrt(max(0, 1-((t-1.75)/1.75)**2))+.05 if 0 <= t <= 3.5 else 0; hb = lambda t: ZA+HA*math.sqrt(max(0, 1-(t/LA-1)**2))+.06
    # ---- le sol : des dalles usées, la rigole qui vient de la source, les trois marches
    lig = LineString([(-.62, 8.75), (-.98, 8.2), (-1.02, 7.2), (-1.02, 6.2), (-1.03, 5.3), (-1.2, 4.85), (-1.46, 4.3), (-1.5, 3.2), (-1.46, 1.9), (-1.5, .6), (-1.46, -.9), (-1.2, -1.5), (-1.0, -2.0), (-.98, -3.6)]).segmentize(.3); lig = Polygon([(0, 0), (1, 0), (1, 1)]) and lig
    lis = [Vector(p) for p in lig.coords]; [lis.__setitem__(i, (lis[i-1]+lis[i]*2+lis[i+1])/4) for _ in range(5) for i in range(1, len(lis)-1)]; lig = LineString([tuple(p) for p in lis]); y_ = lambda t: lig.interpolate(t).y; zf = lambda t: ZC*max(0, min(1, (y_(t)-5.36)/.86))
    eau = lig.buffer(.29, cap_style=2); nef = box(-XN+.05, -3.5, XN-.05, 5.5).difference(unary_union([box(-3, -3.6, -1.27, -1.75), box(1.27, -3.6, 3, -1.75)])); alc = unary_union([box(XN-.1, YB[k]-LA, XA+.05, YB[k]+LA) for k in 'AB']+[box(-XA-.05, YB['B']-LA, -XN+.1, YB['B']+LA), box(-5.95, 2.66, -4.3, 4.54)]); pavage(F, unary_union([nef, alc]).difference(eau), .82, 0, lig, .15)
    ap = Point(0, YC).buffer(RC+.05).union(box(-1.3, 6.15, 1.3, 7)).intersection(box(-3, 6.12, 3, 12)); pavage(F, ap.difference(eau), .7, ZC, lig, .5); F.ajoute([(-5.9, -3.6, -.2), (5, -3.6, -.2), (5, 5.6, -.2), (-5.9, 5.6, -.2)], [[0, 1, 2, 3]], P, (.03, .025, .02)); F.ajoute([(-5.9, -3.6, -.075), (-1.8, -3.6, -.075), (-1.8, 5.6, -.075), (-5.9, 5.6, -.075), (-1.1, -3.6, -.075), (5, -3.6, -.075), (5, 5.6, -.075), (-1.1, 5.6, -.075)], [[0, 1, 2, 3], [4, 5, 6, 7]], P, nu(F, '#4c3f31', .5, .6)); F.ajoute([(-.72, 6.1, ZC-.08), (2.3, 6.1, ZC-.08), (2.3, 10.5, ZC-.08), (-.72, 10.5, ZC-.08), (-2.3, 6.1, ZC-.08), (-1.3, 6.1, ZC-.08), (-1.3, 10.5, ZC-.08), (-2.3, 10.5, ZC-.08)], [[0, 1, 2, 3], [4, 5, 6, 7]], P, nu(F, '#4c3f31', .5, .6))
    with F.obj('#marches'):
        for k in range(3):
            y0 = 5.36+k*.36; xs = [-.72]; 
            while xs[-1] < 1.3: xs.append(min(1.32, xs[-1]+F.r.uniform(.55, .95))); xs[-1] = 1.32 if 1.32-xs[-1] < .3 else xs[-1]
            [pierre(F, T(((a+b)/2, y0+.21+u(F, .012), (k+1)*.17-.2)), b-a-.012, .46, .4, .045, teinte(F, .3+k*.2, .4, .4), dos=False) for a, b in zip(xs, xs[1:])]
        [pierre(F, T((-1.31, 5.4+.36*k+.15, .17*(k+1)-.18)), .12, .36, .36, .03, teinte(F, .2, .4, .6)) for k in range(3)]
    rigole(F, W, lig, .3, zf, [(lig.project(Point(-1.48, 4.12)), lig.project(Point(-1.48, 3.05)))])
    with I.obj('pont de pierre'): [pierre(I, T((-1.48, 3.1+.37*i+.12, .012)) @ R(u(I, .04), 4, 'Z'), .82, .355, .085, .035, teinte(I, .5, .2, .4)) for i in range(3)]
    # ---- les gros piliers, les arcs, les deux voûtes à nervures
    for y in YP: [pilier(F, s*2.15, y, ZS) for s in (-1, 1)]; arche(F, T((0, y, 0)), 1.72, ZS-.02, 1.62, .4, -.33, .66, jambes=False, n=13)
    for y in (YP[0]+1.75, YP[1]+1.75): voute_nervures(F, G, 0, y, XN+.02, 1.76, ZS-.05, HV+.02)
    for s in (-1, 1):
        for k, yc in YB.items():            # les murs de la nef : quatre pans, percés d'un grand arc (sauf celui de la niche)
            p, q = ((s*XN, yc-1.75), (s*XN, yc+1.75)) if s < 0 else ((XN, yc+1.75), (XN, yc-1.75)); M = droit(p, q)
            if s < 0 and k == 'A': assises(F, M, 3.5, 0, 4.1, hv, [(1.75, .42, 1.18, 1.55, .42, .2)], 1.1)
            else: assises(F, M, 3.5, 0, 4.1, hv, [(1.75, *(lambda a, z, h: (a, -1, z, h))(*AR(yc)), .3)]+([(1.75, .3, 3.02, 3.55, .001, .12)] if s < 0 else []), 1.0); arche(F, M(1.75), *AR(yc), .34, -.17, .56)
    enduit_use(F, droit((-XN, YP[0]), (-XN, YP[1])), 3.5, .5, 3.9, hv, [(1.75, .42, 1.05, 1.55, .42, .2)], -.06, 0, 1); enduit_use(F, droit((-XN, YP[1]), (-XN, YP[2])), 3.5, 1.2, 3.9, hv, [(1.75, 1.2, -1, 1.32, 1.2, .34), (1.75, .3, 2.95, 3.5, .1, .16)], -.05, .3, 2)
    for yc in YB.values(): enduit_use(F, droit((XN, yc+1.75), (XN, yc-1.75)), 3.5, 1.4, 3.9, hv, [(1.75, 1.2, -1, 1.32, 1.2, .34)], 0, .1, 3)
    # ---- les trois alcôves : le coin d'Anselme, le tombeau, l'entrée
    for s, k in ((1, 'A'), (1, 'B'), (-1, 'B')):
        yc = YB[k]; x0, x1 = s*(XN+.35), s*XA; ent = s < 0
        fo = ((XA, yc+LA), (XA, yc-LA)) if s > 0 else ((-XA, yc-LA), (-XA, yc+LA)); assises(F, droit(*fo), 2*LA, 0, 2.85, hb, [(LA, .88, -1, 1.42, .88, .24)] if ent else [(LA-dy, .27, z_-.03, z_+.19, .22, .04) for dy, z_ in NICHES] if k == 'B' else (), .85, .1)
        for t in (-1, 1): a, b = (x0, yc+t*LA), (x1, yc+t*LA); a, b = (a, b) if (t > 0) == (s > 0) else (b, a); assises(F, droit(a, b), abs(x1-x0), 0, ZA+.12, None, (), .85, .1)
        voute_berceau(G, s*(XN+.2), s*(XA+.15), yc, LA, ZA, HA)
    arche(F, droit((-XA, 0), (-XA, 7.2))(3.6), .88, 1.42, .88, .28, -.12, .5)
    for y, a, b in ((2.7, (-4.45, 2.7), (-5.95, 2.7)), (4.5, (-5.95, 4.5), (-4.45, 4.5))): assises(F, droit(a, b), 1.5, 0, 1.55, None, (), .8, .2)
    voute_berceau(G, -4.4, -5.98, 3.6, .9, 1.45, .9)
    # ---- le passage du sud, vers la longue galerie
    M = droit((XN, YP[0]), (-XN, YP[0])); assises(F, M, 2*XN, 0, 4.1, lambda t: ZS+HV*math.sqrt(max(0, 1-(t/XN-1)**2))+.05, [(XN, 1.14, -1, 1.5, 1.05, .32)], 1.0); arche(F, M(XN), 1.14, 1.5, 1.05, .36, -.17, .62)
    for a, b in (((-1.27, -3.5), (-1.27, -1.9)), ((1.27, -1.9), (1.27, -3.5))): assises(F, droit(a, b), 1.6, 0, 1.75, None, (), .85, .1)
    voute_berceau(G, -3.6, -1.7, 0, 1.27, 1.55, 1.2, .1, 'y')
    # ---- le fond : un double arc, trois marches, la salle ronde de la source
    M = droit((-XN, YP[2]), (XN, YP[2])); assises(F, M, 2*XN, 0, 4.1, lambda t: ZS+HV*math.sqrt(max(0, 1-(t/XN-1)**2))+.05, [(XN, 1.34, -1, 1.5, 1.28, .34)], 1.0, .2); arche(F, M(XN), 1.34, 1.5, 1.28, .36, -.2, .5, froid=.2); arche(F, M(XN) @ T((0, .5, 0)), 1.34, 1.5, 1.2, .3, -.05, .5, z0=.2, froid=.5)
    a0 = -math.pi/2-math.asin(1.36/RC); a1 = -math.pi/2+math.asin(1.36/RC); LR = RC*(tau-(a1-a0)); rd = rondeur(0, YC, RC, a0, a1-tau); t_f = RC*(a0-math.radians(118-360)) 
    ZD = 2.35; HD = 1.45; PR = assises(F, rd, LR, ZC-.02, ZD+.15, None, [(t_f, .3, 1.9, 2.3, .22, .14)], .8, .75, .5, seuil=ZC); assises(F, rondeur(0, YC, RC, a1, a0), RC*(a1-a0), 2.55, ZD+.6, None, (), .7, .6) if False else None; coupole(G, 0, YC, RC, ZD, HD); arche(F, droit((-2, 6.38), (2, 6.38))(2), 1.36, 1.5, 1.05, .3, -.2, .4, z0=.45, froid=.6)
    # ---- les signes gravés : dans la salle ronde, et un seul dans la nef, comme sur l'image
    pin = D.Pinceau(F, ('#pierres',)); noms = list(RUNES); n = 0
    for t, z, l_, h_ in PR:        # une pierre sur deux, à droite de la source
        if LR-3.1 < t < LR-.35 and .85 < z < 2.25 and l_ > .26 and h_ > .2 and n < 11:
            k = min(l_, h_)*.62; pin(rd(t) @ T((0, -.03, z)), rune(noms[(n*3+1) % 8], min(.2, k)), .05, .3, .003, 'pierre', .3); n += 1
    pin(droit((-XN, 1.85), (-XN, 5.35))(3.1) @ T((0, 0, 1.6)), rune('triangle', .2), .05, .3, .003, 'pierre', .3); pin(droit((-XN, -1.65), (-XN, 1.85))(2.95) @ T((0, 0, 1.05)), rune('triangle', .24), .05, .3, .003, 'pierre', .3)
    # ---- la pièce : où l'on marche, ce qui bloque
    libre = unary_union([box(-XN+.12, YP[0]+.1, XN-.12, YP[2]+.1), box(-1.1, -3.5, 1.1, YP[0]+.2), alc.buffer(-.06)]).union(box(-1.25, 5.2, 1.25, 6.5)).union(Point(0, YC).buffer(RC-.12)); lib2 = libre.union(unary_union([box(XN-.3, YB[k]-1.18, XN+.5, YB[k]+1.18) for k in 'AB'])).union(box(-XN-.5, YB['B']-1.18, -XN+.3, YB['B']+1.18)); A = Piece(I, 'La crypte', lib2, [], 0, 4, [], 'crypte'); A.muet = True; S = Salle(I, dict(wi=8.8, di=14, H=4), A)
    [A.bloque(Point(s*2.15, y).buffer(.5), 0, 2.4, 'pilier') for s in (-1, 1) for y in YP]; [A.bloque(box(*sorted((s*(XN-.1), s*(XN+.4))), *sorted((yc+t*1.2, yc+t*1.75)))if False else box(min(s*(XN-.12), s*(XN+.4)), min(yc+t*1.2, yc+t*1.75), max(s*(XN-.12), s*(XN+.4)), max(yc+t*1.2, yc+t*1.75)), 0, 2.4, 'jambage') for s, yc in ((1, .1), (1, 3.6), (-1, 3.6)) for t in (-1, 1)]
    A.zones = [box(-1.2, -1.6, 1.2, 5.3), box(-4.4, 2.95, -1.2, 4.25), box(-.9, 5.3, 1.1, 7.6)]; A.cibles = [(-4.0, 3.6), (0, -3.0), (0, 0), (0, 4.5), (2.9, .1), (2.5, 3.6), (0, 7.5)]
    # ---- la niche à la croix, le grand banc de pierre, la lanterne carrée et sa cire (l'image de Romain)
    yn = YP[0]+1.75; N = droit((-XN, YP[0]), (-XN, YP[1]))(1.75)
    with F.dans(N), F.obj('#niche'):
        a, zs, hr, p = .43, 1.55, .43, .36; F.nappe(lambda s, t: (math.cos(math.pi*(1-s))*a*1.03, .0+math.sin(math.pi*s)*p, 1.17+t*(zs-1.17)), 20, 5, EN, lambda s, t: nu(F, '#c4a67c', .9, 1.03)); F.nappe(lambda s, t: (math.cos(math.pi*(1-s))*a*1.03*math.cos(t*math.pi/2), math.sin(math.pi*s)*p*math.cos(t*math.pi/2), zs+math.sin(t*math.pi/2)*hr*1.03), 20, 9, EN, lambda s, t: nu(F, '#c4a67c', .88, 1.0)); F.ajoute([(-a*1.05, -.06, 1.185), (a*1.05, -.06, 1.185), (a*1.05, p, 1.185), (-a*1.05, p, 1.185)], [[0, 1, 2, 3]], P, nu(F, SABLE[0]))
    arche(F, N, .43, 1.55, .43, .2, -.17, .3, z0=1.2, n=9); [pierre(F, N @ T((x, -.06, 1.13)), w, .32, .13, .04, teinte(F)) for x, w in ((-.36, .56), (.23, .6))]
    with I.dans(N):
        with I.obj('croix'): 
            with I.dans(T((.03, .345, 1.62))): croix(I, .36)
        for x, y, h, q, al in ((-.24, .06, .24, .042, True), (-.11, .0, .1, .026, True), (.1, .02, .075, .035, True), (.27, .04, .12, .032, True), (.0, .16, .16, .03, False)):
            with I.obj('cierge'): pose_(I, cierge, x, y, 1.187, h, q, 6, al)
        with I.obj('coulures'): pose_(I, coulures, .12, -.215, 1.187, .26, 5, .3); pose_(I, coulures, -.22, -.215, 1.187, .2, 3, .16)
        for i, (x, z) in enumerate(((-.98, 1.42), (-1.0, 1.72), (.98, 1.62), (1.02, 1.9), (.95, 1.33))):
            with I.obj('ex-voto'): pose_(I, ex_voto, x, -.125, z, .27+.03*(i % 3), .2+.02*(i % 2), i)
    with I.obj('banc de pierre'):
        y = YP[0]+.5; xb = -XN+.36
        for l in (.86, .72, .95): pierre(I, T((xb, y+l/2, .4)), .62, l-.014, .2, .07, teinte(I, .6, 0, .2)); y += l
        y = YP[0]+.5
        for l in (.6, .75, .55, .63): pierre(I, T((xb-.03, y+l/2, .15)), .54, l-.014, .31, .07, teinte(I, .2, 0, .6)); y += l
    A.bloque(box(-XN, YP[0]+.45, -XN+.68, YP[0]+3.05), 0, .5, 'banc de pierre'); zb = .505
    S(lanterne_carree, xb+.03, -.42, zb, 14); S(coulures, xb+.3, .02, zb, 90, .3, 5, .26); S(cierge, xb-.05, .08, zb, 0, .07, .045, 7); S(cierge, xb-.12, .2, zb, 0, .15, .03, 5); S(O.livre_couche, xb-.02, .62, zb, 70, .24, .17, .045, 'rouge'); S(O.livre_couche, xb-.03, .63, zb+.047, 95, .2, .14, .03, 'vert'); S(O.bouquet_pendu, xb+.05, 1.02, zb+.06, 0, 'lavande', .3) if False else None
    with I.dans(T((xb, .98, zb))), I.obj('bouquet de la niche'): O.pot(I, .06, .14, 'gres', None, False) if False else O.cruche(I, .06, .17, 'gres', 'feuillef'); I.dans; pose_(I, O.bouquet, 0, 0, .15, 'lavande', .22, 12, .07)
    S(O.coussin, xb+.02, -.86, zb, 86, .42, .36, .1, 'rouge_'); S.lum += [((xb+.42, -.42, .95), 34, (1, .58, .27)), ((-XN+.3, yn, 1.6), 8, (1, .6, .3))]
    # ---- le coin d'Anselme : ses champignons, ses cierges, ses cordes, la cloche fêlée de son père
    ya = YB['A']; xf = XA-.12; S.sol(champignonniere, xf, ya-.62, -90, 1.45, .5, 1.75, 1.35, 1.72, .46, dy=-.24, nom='champignonniere'); S.sol(sechoir_cierges, xf-.32, ya+.83, -90, 1.1, .56, 1.5, .98, 1.42, .48, nom='sechoir a cierges')
    S.sol(chevalet_cloche, 3.29, ya-.96, 4, .96, .6, 1.0, .24, nom='cloche felee'); mu = lambda f, x, z, *k, **q: S(f, x, ya-LA+.12, z, 180, *k, **q); mu(cordes_au_mur, 3.28, 1.5, 3); mv = lambda f, x, z, *k, **q: S(f, x, ya+LA-.12, z, 0, *k, **q); mv(battants, 3.3, 1.38, .95)
    S.sol(O.tabouret_u, 2.98, ya+.98, 20, .36, .36, .46, .17, .46, nom='tabouret'); S(M2.dame_jeanne, 3.05, ya+1.28, .0, 0, .1, .26) if False else None
    with I.dans(T((2.98, ya+.98, .462))), I.obj('gouter'): O.planche_a_pain(I) if False else O.assiette(I, .13, 'creme', 'embleu'); pose_(I, O.fromage, -.03, .02, .012); pose_(I, O.tranche, .06, -.03, .014, .045); pose_(I, O.couteau, .0, -.09, .016, rz=1.4)
    S.sol(O.panier, 2.72, ya-.58, 0, .34, .34, .3, .15, .16, True, 'miel', nom='panier de champignons') if False else None
    with I.dans(T((3.55, ya-.38, 0))), I.obj('panier de champignons'): O.panier(I, .15, .14, True, 'miel'); [champignon(I, (math.cos(i*2.4)*.13*math.sqrt(i/26), math.sin(i*2.4)*.13*math.sqrt(i/26), .1+.03*(1-i/26)), 1.0, ('#e6d8bd', '#c99b6a')[i % 2]) for i in range(26)]
    S(baton_champignons, -1.72, YC-.9, ZC, 60, .85); S(baton_champignons, -1.86, YC-.5, ZC, 80, .66); S(baton_champignons, 1.55, YC-1.12, ZC, -50, .75); S(M2.arrosoir, 3.62, ya+.02, 0, 200) if False else None
    S.sol(D.caisse_bocaux, 2.98, ya+1.33, 0, .6, .3, .3, 4, 2, .05, .15, 1, nom='bocaux vides') if False else None
    S(O.lanterne, 3.35, ya+.05, ZA+HA-.03, 0, .3, .09, .22); S.lum += [((3.35, ya+.05, 1.95), 24, (1, .6, .3)), ((xf-.5, ya+.83, .75), 5, (1, .45, .16))]
    with I.dans(T((XA-.13, ya, 0)) @ R(-math.pi/2, 4, 'Z')):        # une corniche de pierre : les clochettes de la plus grosse à la plus petite, et des bocaux vides
        with I.obj('corniche'): [pierre(I, T(((i-1.5)*.5+.04, -.02, 1.93)), .485, .36, .1, .03, teinte(I)) for i in range(4)]
        for i in range(7):
            with I.obj('clochette'), I.dans(T((-.82+i*.155-.006*i*i*.5, -.1, 1.985))): q = .066-.0058*i; I.tour([(q, 0), (q*.96, q*.25), (q*.7, q*.8), (q*.6, q*1.35), (q*.3, q*1.6), (.004, q*1.65)], 18, ME, ton=nu(I, ('laiton', 'cuivre', 'laiton', '#9a8a5a')[i % 4], .75, 1)); I.tour([(.009, 0), (.014, .02), (.012, .06), (.016, .075), (.004, .085)], 10, B, (0, 0, q*1.6), ton=nu(I, ('rouge', 'sombre', 'miel')[i % 3]))
        for i, (h, q) in enumerate(((.2, .06), (.16, .05), (.23, .065), (.14, .045))):
            with I.obj('bocal vide'), I.dans(T((.3+i*.145, -.1, 1.985))): D.bocal_vide(I, q, h, i == 1, (None, None, 'creme', None)[i])
    with I.dans(T((2.86, ya+.62, 0)) @ R(.3, 4, 'Z')), I.obj('caisse de bouts de cierges'): salles.caissette(I, .36, .26, .17, False); [I.tube([(u(I, .13), u(I, .08), .04+.02*(i % 5)), (u(I, .13), u(I, .08), .1+.02*(i % 5))], .016, CI, nu(I, 'cire', .8, 1), 8) for i in range(26)]
    A.bloque(box(2.66, ya+.46, 3.06, ya+.78), 0, .2, 'caisse')
    # ---- le vieux tombeau : le premier sonneur, les niches des anciens, les bannières de procession
    yt = YB['B']; S.sol(gisant, 3.59, yt+.13, 0, 1.06, 2.32, 1.1, 2.15, .92, nom='gisant')
    for i, (dy, z_) in enumerate(NICHES):
        with I.dans(T((XA-.13, yt+dy, z_)) @ R(-math.pi/2, 4, 'Z')), I.obj('niche des anciens'): loculus(I, .5, .42, .26, i)
    import mobilier_maire as MM
    S.sol(candelabre, 3.5, yt-1.22, 0, .76, .26, 1.7, 1.42, 5, nom='candelabre'); S.sol(prie_dieu, 2.72, yt+1.02, 180 if False else 90, .6, .6, 1.0, nom='prie-dieu') if False else None
    S(ex_voto, 3.1, yt+LA-.15, 1.25, 0, .42, .3, 0); S(ex_voto, 3.65, yt+LA-.15, 1.2, 0, .34, .26, 2); S(ex_voto, 4.0, yt-LA+.14, 1.55, 180, .3, .24, 1)
    for x, y, k in ((3.4, yt+.55, 0), (3.72, yt-.2, 1)):
        with I.dans(T((x, y, 1.115))), I.obj('fleurs du tombeau'): [O.fleur(I, (math.cos(i*2.4)*.05*math.sqrt(i), math.sin(i*2.4)*.035*math.sqrt(i), .01+.004*(i % 3)), .024, ('camo', 'lavande', 'souci')[(i+k) % 3], 6, (u(I, .5), u(I, .5), 1)) for i in range(9)] if False else None
    with I.dans(T((3.22, yt-.1, .872))), I.obj('fleurs du tombeau'): D.guirlande(I, Vector((.02, -.45, .012)), Vector((.02, .6, .012)), .001, ('camo', 'lavande', 'jaune'), 'sauge', .035)
    S.lum += [((2.95, yt-1.0, 1.55), 20, (1, .6, .3)), ((3.55, yt-1.05, 1.7), 14, (1, .58, .27))]
    for x, y, a, k in ((2.86, yt+LA-.17, 0, 2), (2.87, yt-LA+.17, 180, 5)):
        with I.dans(T((x, y, 1.95)) @ R(math.radians(a), 4, 'Z')), I.obj('banniere'): I.dans
    with I.dans(T((2.9, yt+1.12, 0)) @ Matrix.Scale(.88, 4)), I.obj('urne de pierre'): I.tour([(.1, 0), (.11, .04), (.06, .08), (.15, .22), (.17, .34), (.13, .42), (.09, .45), (.12, .48), (.08, .53), (.02, .56)], 18, P, ton=nu(I, '#b5a78d', .8, 1), irr=.03)
    with I.dans(T((4.2, yt+.98, 0))), I.obj('vase et branches'): O.cruche(I, .1, .28, 'embrun', None); pose_(I, O.bouquet, 0, 0, .25, 'souci', .34, 14, .1)
    # ---- l'entrée : ce qu'on prend et ce qu'on repose en passant
    ye = YB['B']; S.sol(O.banc_u, -3.42, ye-1.18, 0, 1.15, .34, .46, 1.1, .44, nom='banc'); S(tableau_cles, -3.75, ye-LA+.12, 1.24, 180, .72); S(torche_murale, -3.02, ye-LA+.12, 1.24, 180); S(O.sabots, -3.7, ye-1.22, .0, 170) if False else None
    with I.dans(T((-3.12, ye-1.18, .463))), I.obj('chapeau et echarpe'): I.tour([(.17, .0), (.175, .008), (.1, .018), (.09, .09), (.06, .12), (.003, .125)], 18, TI, ton=nu(I, '#4a4038'), irr=.09); I.tour([(.104, 0), (.106, .02), (.095, .02)], 18, CU, (0, 0, .02), ton=C['cuirf'], anneau=True)
    with I.dans(T((-3.72, ye-1.18, .463))), I.obj('pain et lanterne'): O.panier(I, .13, .1, True, 'racine'); pose_(I, O.miche, .02, .0, .05, .07); pose_(I, O.bouteille_couchee, -.03, .05, .1, .2) if False else None
    S.sol(D.balais, -3.9, ye+1.02, 0, .42, .42, 1.5, .17, .34, 5, nom='seau a balais'); S.sol(M2.tonneau_ouvert, -3.42, ye+1.17, 0, .5, .5, .7, .22, .6, nom='tonneau aux torches')
    with I.dans(T((-3.42, ye+1.17, .1))), I.obj('torches neuves'): [(I.tube([(math.cos(a)*.05, math.sin(a)*.05, .05), (math.cos(a)*.13, math.sin(a)*.13, .86+.05*(i % 3))], .016, B, nu(I, 'chene'), 8), I.tube([(math.cos(a)*.125, math.sin(a)*.125, .8+.05*(i % 3)), (math.cos(a)*.142, math.sin(a)*.142, .98+.05*(i % 3))], [.03, .034], TI, nu(I, '#6b5138'), 10)) for i, a in enumerate((.3, 1.4, 2.5, 3.6, 4.8, 5.8))]
    S.sol(O.seau, -2.985, ye+1.18, 0, .32, .32, .3, .13, .24, True, nom='seau d eau'); S(D.mur_menage, -3.55, ye+LA-.12, 1.36, 0, .8) if False else None
    S.lum += [((-3.02, ye-1.1, 1.75), 20, (1, .57, .26))]
    # ---- la source : la dame à la cruche, le bassin, les offrandes
    S.sol(statue, 0, YC+1.62, 0, .9, .74, 2, nom='statue') if False else S(statue, 0, YC+1.62, ZC, 0); A.bloque(box(-.5, YC+1.2, .5, YC+2.1), 0, 2, 'statue')
    with I.dans(T((0, YC+1.3, ZC))), I.obj('bassin'):
        with W.dans(I.T): bassin(I, W, .74)
    A.bloque(Point(0, YC+1.3).buffer(.86), 0, .9, 'bassin')
    for x, y, h, q in ((.5, .77, .11, .03), (.62, .95, .18, .026), (.28, .62, .07, .034), (-.05, .57, .09, .024)): S(cierge, x, YC+y-.0, ZC+.49, 0, h, q, 5, True)
    S(O.bol, .84, YC+.78, ZC+.0, 0, .09, .06, 'gres', 'embleu', 'jaune'); S(O.pot_plante, 1.38, YC+1.05, ZC, 0, .1, .15, 'terre', 'feuille', 'camo'); S(prie_dieu, 1.15, YC-.05, ZC, -140); A.bloque(Point(1.15, YC-.05).buffer(.36), .3, 1.4, 'prie-dieu'); S(candelabre, -1.32, YC+1.0, ZC, -35, 1.62, 5) if False else None
    # ---- ce que le temps a mis là : la mousse, les fougères près de l'eau, une grenouille, une souris, des toiles
    def mousse(x, y, z, q): I.boule((x, y, z), (q, q*.8, q*.24), MA, 2, .5, ton=nu(I, '#66793a', .7, 1.1))
    with I.obj('mousse'):
        for i in range(120):
            t = r.uniform(.4, lig.length-.4); p = lig.interpolate(t); g = lig.interpolate(t+.05); n_ = Vector((-(g.y-p.y), g.x-p.x)).normalized(); s = r.choice((-1, 1)); o_ = r.uniform(.13, .32); z = zf(t)
            if 5.2 < p.y < 6.4: continue
            mousse(p.x+n_.x*o_*s, p.y+n_.y*o_*s, z+.012+(.02 if o_ < .27 else -.012), r.uniform(.025, .07))
    def fougere(I, k=1.0):
        for i in range(8):
            a = i/8*tau+u(I, .3); L = k*r.uniform(.16, .3); q = [(math.cos(a)*L*t, math.sin(a)*L*t, L*(1.15*t-.95*t*t)) for t in (0, .35, .7, 1)]; I.tube(q, [.004, .003, .002, .001], MA, nu(I, 'feuillef', .8, 1), 5, 2)
            for j in range(1, 8): t = j/8; p = Vector((math.cos(a)*L*t, math.sin(a)*L*t, L*(1.15*t-.95*t*t))); [O.feuille(I, p, (math.cos(a+s*1.15), math.sin(a+s*1.15), .05), L*.34*(1-t*.75), L*.1, 'feuille') for s in (-1, 1)]
    for x, y, z, k in ((-1.2, 5.02, .0, .9), (-1.83, 2.5, 0, .7) if False else (-1.35, 7.6, ZC, 1.1), (-.95, 9.35, ZC, 1.3), (1.0, 9.6, ZC, 1.1), (-1.78, 5.0, 0, 1.0) if False else (-1.52, 8.6, ZC, 1.2)): S(fougere, x, y, z, 0, k)
    S(grenouille, -1.72, 1.55, .055, 60); S(souris, 3.05, ya+.4, .002, 200); S(couronne, 0, YP[1]+1.75, ZS+HV-.25, 10, .52, 8, .55); S.lum.append(((0, YP[1]+1.75, ZS+HV-1.35), 9, (1, .62, .32)))
    for x, y, z, a, q in ((XA-.14, ya-LA+.13, 1.98, -90 if False else 180, .45), (-XA+.14, ye+LA-.13, 1.95, 0, .5), (2.2, YP[1]+.45, 2.0, 0, .3) if False else (-1.8, YC+.9, ZD+.4, 30, .5)): S(toile, x, y, z, a, q)
    # ---- les deux soupiraux et leur lumière de lune
    J = Forme('rayons'); J.peint = True; ciel = (.32, .55, .95); K = Forme('ciel de lune'); K.peint = True
    m = droit((-XN, YP[1]), (-XN, YP[2]))(1.75); t0 = rd(t_f)
    for M_, w, zb, zh, d, but in ((m, .3, 3.02, 3.55, .55, Vector((1.35, 2.75, .0))), (t0, .3, 1.9, 2.5, .6, Vector((1.45, 7.05, ZC+.35)))):
        with F.dans(M_), F.obj('#soupirail'): [F.bloc((s*(w+.09), d/2-.12, (zb+zh)/2), (.2, d+.1, zh-zb+.16), P, .04, ton=teinte(F, 9, .5)) for s in (-1, 1)]; F.bloc((0, d/2-.12, zb-.08), (2*w+.36, d+.12, .16), P, .04, ton=teinte(F, 9, .5)); F.bloc((0, d/2-.12, zh+.08), (2*w+.36, d+.1, .16), P, .04, ton=teinte(F, 9, .5))
        with I.dans(M_), I.obj('barreaux'): [I.rond((x, .1, zb), (x, .1, zh), .014, .014, 7, ME, ton=nu(I, 'fer', .5, .6)) for x in (-w*.45, w*.45)]
        with K.dans(M_): K.bloc((0, d-.08, (zb+zh)/2), (2*w+.02, .02, zh-zb+.02), 'Luit bleu', .001, ton=ciel)
        c0 = M_ @ Vector((0, .02, (zb+zh)/2)); D_ = but-c0; X_ = (M_.to_3x3() @ Vector((1, 0, 0))); Z_ = D_.cross(X_).normalized()
        for q in (.4, .52, .64, .76, .88, 1.0): J.ajoute([c0+X_*sx*w*q+Vector((0, 0, sz*(zh-zb)/2*q)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]+[but+X_*sx*w*q*1.9+Z_*sz*.42*q*1.4 for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))], [[i, (i+1) % 4, 4+(i+1) % 4, 4+i] for i in range(4)], 'Rayon', (.45, .65, 1.0), False)
        S.lum.append((tuple(c0+D_.normalized()*.12), ('spot', tuple(D_.normalized())), (.42, .62, 1)))
    S.lum.append(((.3, YC-.2, ZC+1.9), 14, (.4, .6, 1))); S.lum.append(((.35, YC+.35, ZC+.75), 6, (1, .58, .27)))
    # ---- la grande grille du passage sud : deux vantaux séparés, on les fait tourner dans Unreal
    hg = lambda x: (lambda q: 1.5+1.05*math.sqrt(max(0, 1-(q/1.14)**2)))(1.12-x)-.06; gr = [('Grille de la crypte - gauche', grille_battant(1.1, hg, 1), T((-1.12, YP[0]-.02, .03)) @ R(math.radians(8), 4, 'Z')), ('Grille de la crypte - droite', grille_battant(1.1, hg, -1), T((1.12, YP[0]-.02, .03)) @ R(math.radians(-104), 4, 'Z'))]
    salles.CONFLITS += [('La crypte', 'le héros ne passe pas partout')] if not A.passe(Point(99, 99).buffer(.1), 0, 1) else []
    return dict(murs=F, plafond=G, objets=I, eau=W, rayons=J, ciel=K, grilles=gr, lum=S.lum, piece=A)
def lumieres(L, coll, k=1.0, M=Matrix.Identity(4)):
    """les lampes : des points chauds, et deux projecteurs bleus pour la lune"""
    import bpy; o = []
    for i, (p, e, c) in enumerate(L):
        sp = isinstance(e, tuple); d = bpy.data.lights.new('Lumiere crypte %d' % i, 'SPOT' if sp else 'POINT'); q = bpy.data.objects.new(d.name, d); coll.objects.link(q); d.color = c; d.energy = (900 if sp else e*2.0)*k; d.shadow_soft_size = .1
        if sp: d.spot_size = math.radians(34); d.spot_blend = .6; q.matrix_world = M @ T(p) @ Vector(e[1]).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
        else: q.matrix_world = M @ T(p)
        o.append(q)
    return o
