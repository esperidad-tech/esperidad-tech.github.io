"""Les outils de métier : l'herboriste-apothicaire et le forgeron-maréchal. D'après les apothicaireries anciennes (athanor, presses, moulin à tiroir, pilulier, mortier sur souche) et l'outillage des maréchaux (boutoir, brochoir, mailloche, tricoises, rénette, râpes, cloutière, étampes)."""
import math
from mathutils import Matrix, Vector
from objets import *
def lettre(I, x, y, z, l=.07, h=.035):
    """une petite étiquette de papier, écrite à la main"""
    I.bloc((x, y, z), (l, .003, h), PA, .001, ton=nu(I, 'papier', .92, 1)); [I.bloc((x-l*.08*k, y-.0022, z+h*(.18-.26*k)), (l*(.62-.2*k), .001, h*.08), MA, .0002, ton=C['brun']) for k in (0, 1)]
# ------------------------------------------------------------------ l'herboriste
def albarelle(I, r=.062, h=.21, motif=None):
    """le pot d'apothicaire en faïence, pincé au milieu, avec son nom peint et son capuchon de parchemin"""
    m = motif or I.r.choice(('embleu', 'emvert', 'rouge_')); I.tour([(r*.8, .001), (r*.86, h*.05), (r*1.0, h*.12), (r*.86, h*.3), (r*.82, h*.5), (r*.88, h*.7), (r*1.0, h*.82), (r*.78, h*.88), (r*.8, h*.97)], 20, EM, ton=nu(I, 'creme', .95, 1.03)); [I.tour([(r*q-.004, 0), (r*q+.003, 0), (r*q+.003, .006), (r*q-.004, .006)], 20, EM, (0, 0, h*z), ton=C[m], anneau=True, irr=0) for z, q in ((.13, 1.0), (.8, .99), (.24, .905), (.7, .885))]
    q = [(math.cos(a)*r*.835, math.sin(a)*r*.835) for a in [-math.pi/2+(k-3)*.17 for k in range(7)]]; I.ajoute([(x*1.02, y*1.02, h*z) for z in (.36, .58) for x, y in q], [[k, k+1, 8+k, 7+k] for k in range(6)], EM, C['papier'], True); I.ajoute([(x*1.035, y*1.035, h*z) for z in (.45, .49) for x, y in q[1:-1]], [[k, k+1, 6+k, 5+k] for k in range(4)], EM, C[m], True)
    if I.r.random() < .55: I.tour([(r*.9, 0), (r*.88, .012), (r*.5, .022), (.003, .024)], 18, PA, (0, 0, h*.93), ton=nu(I, 'parchemin'), irr=.05); I.tube([(math.cos(i/14*tau)*r*.84, math.sin(i/14*tau)*r*.84, h*.915) for i in range(14)], .004, TI, C['rouge_'], 5, 0, True)
    else: I.tour([(r*.84, 0), (r*.86, .01), (r*.3, .03), (r*.16, .034), (r*.22, .05), (.002, .056)], 18, EM, (0, 0, h*.96), ton=nu(I, 'creme'))
def chevrette(I, r=.075, h=.2):
    """le pot à sirop : un bec et une anse"""
    m = I.r.choice(('embleu', 'emvert')); I.tour([(r*.6, .001), (r*.64, h*.06), (r*.4, h*.14), (r*.95, h*.42), (r*1.0, h*.6), (r*.66, h*.84), (r*.6, h*.9), (r*.72, h*.98), (r*.6, h)], 20, EM, ton=nu(I, 'creme', .95, 1.03)); [I.tour([(r*q-.004, 0), (r*q+.003, 0), (r*q+.003, .008), (r*q-.004, .008)], 20, EM, (0, 0, h*z), ton=C[m], anneau=True, irr=0) for z, q in ((.45, .98), (.68, .92))]; I.tube([(r*.85, 0, h*.6), (r*1.45, 0, h*.8), (r*1.6, 0, h*.95)], [r*.2, r*.14, r*.12], EM, nu(I, 'creme'), 10, 2); I.tube([(-r*.6, 0, h*.86), (-r*1.4, 0, h*.86), (-r*1.35, 0, h*.5), (-r*.92, 0, h*.44)], r*.12, EM, C[m], 8, 3)
def athanor(I, l=1.75, p=1.0, h=.82):
    """le fourneau de briques de la distillation : deux bouches à feu, une plaque, des carreaux"""
    lb, hb = .23, .1; n = round(h/hb)
    for k in range(n):
        x = -l/2-(lb/2 if k % 2 else 0)
        while x < l/2-.02:
            a, b = max(-l/2, x), min(l/2, x+lb); x += lb; cx = (a+b)/2; z = (k+.5)*hb
            if b-a > .04 and not any(abs(cx-q) < .17 and .16 < z < .5 for q in (-.42, .42)): I.bloc((cx, -p+.05, z), (b-a-.009, .1, hb-.009), P, .014, ton=nu(I, 'brique', .75, 1.15))
        for s in (-1, 1):
            y = -p+.1-(lb/2 if k % 2 else 0)
            while y < -.02: a, b = max(-p+.1, y), min(0, y+lb); y += lb; I.bloc((s*(l/2-.05), (a+b)/2, (k+.5)*hb), (.1, b-a-.009, hb-.009), P, .014, ton=nu(I, 'brique', .75, 1.15)) if b-a > .04 else None
    for q in (-.42, .42):
        I.bloc((q, -p+.16, .33), (.34, .04, .34), P, .003, ton=C['charbon']); I.boule((q, -p+.12, .2), (.13, .05, .05), FE, 2, .3, ton=mel('braise', 'flamme', .3), lisse=False); [I.bloc((q+math.cos(a)*.2, -p-.005, .4+math.sin(a)*.14), (.11, .12, .085), P, .018, (0, math.pi/2-a, 0), ton=nu(I, 'pierre', .8, 1.05)) for a in [math.pi*(i+.5)/6 for i in range(6)]]
        with I.dans(T((q-.16, -p-.02, .3)) @ R(-1.9, 4, 'Z')): I.bloc((.15, 0, 0), (.3, .016, .3), ME, .006, ton=nu(I, 'noir', 1, 1.2)); I.boule((.27, -.018, 0), .016, ME, 1, ton=nu(I, 'laiton'))
    m = 7; [I.bloc((-l/2+(i+.5)*l/m, -p/2-.01, h+.028), (l/m-.01, p+.05, .055), P, .014, ton=nu(I, I.r.choice(('tomette', 'terre', 'brun')), .8, 1.1)) for i in range(m)]
def alambic_grand(I, k=1.0):
    """la cucurbite, son chapiteau, et le bec de cygne qui part vers la droite ; posé sur le fourneau"""
    with I.gauchi(.008):
        I.tour([(.2*k, 0), (.27*k, .06*k), (.3*k, .2*k), (.27*k, .36*k), (.16*k, .47*k), (.14*k, .5*k)], 26, ME, ton=C['cuivre']); I.tour([(.155*k, .5*k), (.165*k, .52*k), (.155*k, .55*k), (.2*k, .64*k), (.21*k, .74*k), (.15*k, .86*k), (.06*k, .92*k), (.03*k, .96*k), (.045*k, .98*k), (.002, 1.01*k)], 26, ME, ton=nu(I, 'cuivre', .9, 1.1)); [I.tour([(q*k-.008, 0), (q*k+.01, 0), (q*k+.01, .022*k), (q*k-.008, .022*k)], 26, ME, (0, 0, z*k), ton=C['laiton'], anneau=True) for z, q in ((.49, .15), (.2, .302))]
    [I.tube([(s*.3*k, -.06*k, .27*k), (s*.39*k, -.05*k, .29*k), (s*.39*k, .05*k, .29*k), (s*.3*k, .06*k, .27*k)], .013*k, ME, C['laiton'], 8, 2) for s in (-1, 1)]
def serpentin(I, r=.36, h=.92):
    """le tonneau d'eau froide où plonge le serpentin ; l'essence coule en bas dans une fiole"""
    tonneau_ouvert(I, r, h); n = 40; I.tube([(math.cos(i/9*tau)*r*.6, math.sin(i/9*tau)*r*.6, h+.1-i*.012) for i in range(14)], .021, ME, C['cuivre'], 9); I.rond((0, -r*.96, .3), (0, -r*1.45, .27), .017, .015, 9, ME, ton=C['cuivre'])
def tonneau_ouvert(I, r=.36, h=.9, eau=(.1, .2, .2), c='chene'):
    n = 20
    with I.gauchi(.012, 2.4): I.tour([(r*.9, .002), (r*1.0, h*.5), (r*.95, h), (r*.87, h), (r*.8, .05), (.003, .05)], n, B, ton=[k for _ in range(5) for k in DOUVES(I, n, c)]+[C[c]]*2, lisse=True); [I.tour([(r*q-.006, 0), (r*q+.008, 0), (r*q+.008, .035), (r*q-.006, .035)], n, ME, (0, 0, h*z), ton=nu(I, 'fer'), anneau=True) for z, q in ((.08, .925), (.32, .99), (.68, .99), (.9, .965))]; I.tour([(r*.88, 0), (.003, .003)], n, LI, (0, 0, h*.9), ton=eau)
def matras(I, r=.07, h=.24, c='emvert', support=True):
    """le ballon de verre à long col, sur son valet de paille"""
    if support: I.tube([(math.cos(i/16*tau)*r*.62, math.sin(i/16*tau)*r*.62, .017) for i in range(16)], .017, OS, nu(I, 'miel'), 8, 0, True)
    z = .02 if support else 0; I.boule((0, 0, z+r*1.0), r, VE, 3, ton=C['verre']); I.tour([(r*.26, 0), (r*.2, h*.3), (r*.2, h-r*1.9), (r*.3, h-r*1.86)], 12, VE, (0, 0, z+r*1.9), ton=C['verre']); I.boule((0, 0, z+r*.84), (r*.9, r*.9, r*.66), LI, 2, ton=C[c])
def cornue(I, r=.075, c='ambre'):
    I.tube([(math.cos(i/16*tau)*r*.6, math.sin(i/16*tau)*r*.6, .017) for i in range(16)], .017, OS, nu(I, 'miel'), 8, 0, True); I.boule((0, 0, r+.02), r, VE, 3, ton=C['verre']); I.tube([(0, 0, r*1.8), (r*.6, 0, r*2.5), (r*2.0, 0, r*2.1), (r*3.4, 0, r*1.0)], [r*.5, r*.4, r*.24, r*.12], VE, C['verre'], 12, 3); I.boule((0, 0, r*.86+.01), (r*.9, r*.9, r*.6), LI, 2, ton=C[c])
def presse(I, h=1.3, l=.8):
    """la presse à vis en bois : on y serre les plantes pour en tirer le suc"""
    c = 'chene'; I.bloc((0, 0, .32), (l, .42, .14), B, .03, ton=nu(I, c)); [I.poutre((s*(l/2-.1), y, .002), (s*(l/2-.1), y*.9, .27), .11, .1, B, .02, ton=nu(I, c)) for s in (-1, 1) for y in (-.13, .13)]; [I.bloc((s*(l/2-.11), 0, .39+(h-.5)/2), (.12, .15, h-.5), B, .025, ton=nu(I, c)) for s in (-1, 1)]; I.bloc((0, 0, h-.06), (l+.08, .22, .19), B, .035, ton=nu(I, c))
    n = 46; z0, z1 = .7, h+.26; I.rond((0, 0, z0), (0, 0, z1), .042, .042, 12, B, ton=nu(I, 'clair')); I.tube([(math.cos(i/8*tau)*.046, math.sin(i/8*tau)*.046, z0+(z1-z0)*i/(n*1.6)) for i in range(int(n*1.6))], .012, B, nu(I, 'miel'), 6); I.rond((-.36, 0, h+.18), (.36, .03, h+.2), .021, .021, 9, B, ton=nu(I, 'miel')); I.boule((0, 0, h+.2), .065, B, 2, ton=nu(I, c))
    I.tour([(.15, .39), (.15, .41)], 16, B, ton=nu(I, 'miel')); n = 16; [I.bloc((math.cos(a)*.16, math.sin(a)*.16, .52), (.05, .018, .24), B, .006, (0, 0, a+math.pi/2), ton=nu(I, 'clair')) for a in [i/n*tau for i in range(n)]]; [I.tour([(.168, 0), (.176, 0), (.176, .022), (.168, .022)], 20, ME, (0, 0, z), ton=nu(I, 'fer'), anneau=True) for z in (.44, .58)]; I.tour([(.145, 0), (.14, .05)], 16, MA, (0, 0, .57), ton=nu(I, 'feuillef')); I.tour([(.14, 0), (.14, .05)], 16, B, (0, 0, .63), ton=nu(I, c)); I.bloc((0, -.24, .38), (.09, .1, .022), B, .008, (.25, 0, 0), ton=nu(I, c)); bol_ = [0]
    with I.dans(T((0, -.36, .0))): I.tour([(.1, .001), (.15, .16), (.14, .16), (.09, .02), (.002, .02)], 18, EM, ton=nu(I, 'gres')); I.tour([(.13, 0), (.002, .002)], 16, LI, (0, 0, .1), ton=C['emvert'])
def grand_mortier(I, r=.24):
    """le gros mortier sur sa souche, avec le long pilon pendu à une perche qui le relève"""
    with I.gauchi(.02, 2.2): I.tour([(r*1.35, .001), (r*1.3, .1), (r*1.12, .3), (r*1.1, .5), (r*1.04, .52)], 18, B, ton=nu(I, 'brun'))
    I.tour([(r*1.0, 0), (r*.98, .004)], 18, B, (0, 0, .52), ton=nu(I, 'miel'))
    with I.gauchi(.008): I.tour([(r*.66, .525), (r*.7, .56), (r*.62, .6), (r*.94, .78), (r*1.04, .92), (r*.98, .93), (r*.84, .92), (r*.7, .74), (r*.3, .66), (.003, .65)], 24, ME, ton=nu(I, 'laiton', .55, .7)); [I.tour([(r*q-.006, 0), (r*q+.008, .008), (r*q-.006, .016)], 24, ME, (0, 0, z), ton=nu(I, 'laiton', .7, .85), anneau=True) for z, q in ((.7, .86), (.84, 1.0))]
    [I.tube([(s*r*.98, 0, .86), (s*r*1.25, 0, .84), (s*r*1.2, 0, .74), (s*r*.86, 0, .7)], .016, ME, nu(I, 'laiton', .6, .75), 8, 2) for s in (-1, 1)]; I.tour([(.05, 0), (.055, .06), (.03, .12), (.022, .4), (.024, .9), (.03, .94)], 12, B, (.03, 0, .7), ton=nu(I, 'clair'), dx=.06); feuilles_eparses(I, .13, 14, .69)
def feuilles_eparses(I, r, n, z=.002, c='feuille', l=.045): [feuille(I, (math.cos(i*2.4)*r*math.sqrt(i/n), math.sin(i*2.4)*r*math.sqrt(i/n), z+.004), (u(I, 1), u(I, 1), .1), l*I.r.uniform(.7, 1.2), l*.5, c) for i in range(n)]
def hachoir(I):
    """la planche à hacher et la berceuse à deux manches, les herbes coupées à côté"""
    I.bloc((0, 0, .02), (.46, .3, .038), B, .012, ton=nu(I, 'miel')); n = 14; V = [(math.sin((i/n-.5)*1.5)*.17, y, .05+(1-math.cos((i/n-.5)*1.5))*.16+zz) for y in (-.003, .003) for zz in (0, .05) for i in range(n+1)]; w = n+1; I.ajoute(V, [[i, i+1, w+i+1, w+i] for i in range(n)]+[[2*w+i, 3*w+i, 3*w+i+1, 2*w+i+1] for i in range(n)]+[[w+i, w+i+1, 3*w+i+1, 3*w+i] for i in range(n)]+[[i, 2*w+i, 2*w+i+1, i+1] for i in range(n)], ME, nu(I, 'fer', 1.1, 1.4), True); [I.tour([(.014, 0), (.019, .03), (.014, .07), (.018, .1), (.004, .11)], 10, B, (s*.13, 0, .125), ton=nu(I, 'rouge')) for s in (-1, 1)]
    [I.boule((-.1+u(I, .1), -.09+u(I, .04), .043+I.r.random()*.014), (.007, .005, .003), MA, 1, ton=nu(I, 'feuille', .7, 1.2)) for _ in range(60)]; [feuille(I, (.14+u(I, .06), .09+u(I, .03), .045), (u(I, 1), u(I, 1), .2), .07, .03, 'feuille') for _ in range(12)]
def coupe_racines(I):
    """un couperet articulé sur une planche, pour les racines et les écorces"""
    I.bloc((0, 0, .02), (.44, .2, .04), B, .012, ton=nu(I, 'chene')); [I.bloc((-.18, s*.03, .08), (.03, .016, .1), ME, .004, ton=nu(I, 'fer')) for s in (-1, 1)]; I.rond((-.18, -.05, .11), (-.18, .05, .11), .008, .008, 8, ME, ton=nu(I, 'fer', 1.1, 1.3)); I.ajoute([(x, y, z) for y in (-.004, .004) for x, z in ((-.19, .1), (.16, .22), (.17, .27), (-.18, .14))], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], ME, nu(I, 'fer', 1.1, 1.4)); I.tube([(.15, 0, .24), (.22, 0, .27), (.3, 0, .29)], [.012, .018, .015], B, nu(I, 'rouge'), 9, 1); [I.rond((-.02+.03*i, -.03+u(I, .02), .048), (.04+.03*i, .05+u(I, .02), .05), .012, .008, 8, MA, ton=nu(I, 'racine', .7, 1.1)) for i in range(5)]
def tamis(I, r=.17, h=.09, debout=False):
    """un tamis de crin ; debout, il est accroché au mur"""
    with I.dans(T((0, -h, 0)) @ R(math.pi/2, 4, 'X') @ T((0, 0, -h)) if debout else Matrix.Identity(4)): I.tour([(r*.97, .002), (r, .002), (r, h), (r*.97, h)], 26, B, ton=nu(I, I.r.choice(('miel', 'clair', 'chene'))), anneau=True); I.tour([(r*.96, 0), (.002, .0015)], 26, OS, (0, 0, .012), ton=nu(I, 'lin_', .75, .95)); I.tour([(r*1.0, 0), (r*1.03, 0), (r*1.03, .022), (r*1.0, .022)], 26, B, (0, 0, .004), ton=nu(I, 'chene'), anneau=True)
def moulin(I):
    """le petit moulin à main et son tiroir"""
    c = I.r.choice(('rouge', 'chene')); I.bloc((0, 0, .09), (.2, .2, .17), B, .012, ton=nu(I, c)); I.bloc((0, 0, .008), (.23, .23, .018), B, .006, ton=nu(I, c, .8, .95)); I.bloc((0, 0, .18), (.22, .22, .018), B, .006, ton=nu(I, c, .8, .95)); I.bloc((0, -.103, .06), (.13, .012, .07), B, .006, ton=nu(I, 'clair')); I.boule((0, -.118, .06), .011, ME, 1, ton=C['laiton']); I.tour([(.03, 0), (.05, .02), (.085, .07), (.08, .07), (.02, .02)], 18, ME, (0, 0, .19), ton=C['cuivre']); I.rond((0, 0, .2), (0, 0, .3), .008, .008, 8, ME, ton=nu(I, 'fer')); I.tube([(0, 0, .3), (.1, .03, .31), (.15, .045, .3)], .008, ME, nu(I, 'fer'), 8, 1); I.tour([(.012, 0), (.018, .02), (.013, .05)], 10, B, (.15, .045, .305), ton=nu(I, 'sombre'))
def entonnoir(I, r=.08, c='cuivre', pendu=False):
    with I.dans(T((0, -r*.9, -.02)) @ R(-math.pi/2, 4, 'X') if pendu else T((0, 0, r*1.9)) @ R(math.pi, 4, 'X')): I.tour([(r*.12, 0), (r*.16, r*.8), (r*.9, r*1.75), (r, r*1.8), (r*.96, r*1.86), (r*.14, r*.86)], 20, ME, ton=nu(I, c), anneau=True)
def dame_jeanne(I, r=.17, h=.42, c='bouteille', osier=True):
    """la grosse bouteille dans son panier"""
    I.tour([(r*.8, .002), (r*.97, h*.1), (r, h*.36), (r*.82, h*.62), (r*.3, h*.78), (r*.22, h*.94), (r*.3, h*.95), (r*.28, h)], 20, EM, ton=nu(I, c)); I.rond((0, 0, h*.97), (0, 0, h*1.08), r*.2, r*.23, 10, MA, ton=nu(I, 'liege'))
    if osier: I.tour([(r*.9, 0), (r*1.06, h*.12), (r*1.08, h*.38), (r*.98, h*.5), (r*.96, h*.5), (r*.99, h*.36)], 22, OS, ton=nu(I, 'miel')); I.tube([(math.cos(i/30*tau)*r*1.0, math.sin(i/30*tau)*r*1.0, h*.5+.005*math.sin(i*2.6)) for i in range(30)], .011, OS, nu(I, 'racine'), 6, 0, True); [I.tube([(s*r*.98, -.05, h*.46), (s*r*1.18, -.03, h*.56), (s*r*1.18, .03, h*.56), (s*r*.98, .05, h*.46)], .01, OS, nu(I, 'racine'), 6, 2) for s in (-1, 1)]
def maceration(I, r=.075, h=.24, huile='souci', fl='jaune'):
    """un bocal d'huile rouge ou dorée où trempent des fleurs, un linge ficelé dessus : il reste quarante jours au soleil"""
    I.tour([(r*.9, .001), (r, .012), (r, h*.8), (r*.8, h*.9), (r*.82, h)], 20, VE, ton=C['verre']); I.tour([(r*.86, .008), (r*.93, .018), (r*.93, h*.72), (.003, h*.73)], 18, LI, ton=mel(huile, 'ambre', .35)); [fleur(I, (math.cos(i*2.4)*r*.94, math.sin(i*2.4)*r*.94, h*(.12+.6*I.r.random())), .017, fl, 5, (math.cos(i*2.4), math.sin(i*2.4), .3)) for i in range(16)]; I.tour([(r*1.05, -.03), (r*1.0, -.008), (r*.9, .006), (.003, .012)], 18, TI, (0, 0, h), ton=nu(I, I.r.choice(('creme', 'lin_', 'bleu'))), irr=.12); I.tube([(math.cos(i/14*tau)*r*.9, math.sin(i/14*tau)*r*.9, h*.95) for i in range(14)], .004, TI, C['lin_'], 5, 0, True)
def herbier(I, q, f):
    """une page de l'herbier : une plante séchée, collée, et trois lignes d'écriture"""
    a0, b0 = .5, .16; I.tube([f(a0+.05*math.sin(k*.6), b0+.09*k) for k in range(8)], .0018, MA, nu(I, 'feuillef'), 5); c = I.r.choice(('lavande', 'souci', 'rouge_', 'jaune', 'embleu'))
    for k in range(1, 7):
        for s in (-1, 1): p = Vector(f(a0+.05*math.sin(k*.6), b0+.09*k)); feuille(I, p, (s*.9, .55, 0), .05*(1-.07*k), .017, 'sauge', PA, courbe=0)
    fleur(I, Vector(f(a0+.05*math.sin(4.2), b0+.64))+Vector((0, 0, .003)), .024, c, 7); [I.tube([f(.14+.1*k, .1-.03*j) for k in range(6-j)], .001, MA, C['brun'], 4) for j in range(3)]
def cadre_plante(I, l=.3, h=.4):
    """une plante séchée sous cadre"""
    c = I.r.choice(('chene', 'sombre', 'miel', 'rouge', 'vert')); [I.bloc((0, -.016, q*h/2), (l+.04, .03, .035), B, .009, ton=nu(I, c)) for q in (-1, 1)]; [I.bloc((q*l/2, -.016, 0), (.035, .03, h), B, .009, ton=nu(I, c)) for q in (-1, 1)]; I.bloc((0, -.007, 0), (l, .008, h), PA, .001, ton=nu(I, 'papier', .93, 1)); g = I.r.randint(0, 3); n = 7; at = lambda k: Vector((.02*math.sin(k*.7+g), -.0135, -h*.36+h*.1*k)); I.tube([at(k) for k in range(n+1)], .0025, MA, nu(I, 'feuillef'), 5); fl = I.r.choice(('lavande', 'souci', 'rouge_', 'jaune', 'embleu', 'camo'))
    for k in range(1, n): 
        for s in (-1, 1): feuille(I, at(k), (s*(.9 if g % 2 else .5), 0, .6), (.09 if g < 2 else .06)*(1-.08*k), .03 if g < 2 else .012, 'sauge' if g % 2 else 'feuille', PA, (0, -1, 0), 0)
    [fleur(I, at(n)+Vector((u(I, .03)*j, -.004, u(I, .02)*j)), .026, fl, 7, (0, -1, 0)) for j in range(1 if g else 4)]; lettre(I, 0, -.013, -h*.42, .1, .03)
def presse_plantes(I): [I.bloc((0, 0, z), (.36, .26, .018), B, .006, ton=nu(I, 'miel')) for z in (.012, .11)]; [I.bloc((u(I, .004), u(I, .004), .027+.012*i), (.33+u(I, .01), .23, .009), PA, .001, ton=nu(I, 'papier' if i % 2 else 'kraft', .85, 1)) for i in range(6)]; [(I.rond((x, y, .0), (x, y, .16), .008, .008, 8, ME, ton=nu(I, 'fer')), I.bloc((x, y, .14), (.055, .014, .016), ME, .005, (0, 0, .6*x*9), ton=C['laiton'])) for x in (-.15, .15) for y in (-.1, .1)]; [feuille(I, (x, -.135, .05), (.3, -1, .1), .06, .025, 'sauge') for x in (-.08, .05)]
def serpette(I, L=.28): I.tube([(0, 0, 0), (0, -.03, -L*.5)], [.013, .015], B, nu(I, 'clair'), 9, 1); I.tube([(0, -.03, -L*.48), (.0, -.03, -L*.75), (.05, -.03, -L*.98), (.12, -.03, -L*.92)], [.012, .013, .011, .002], ME, nu(I, 'fer', 1.1, 1.4), 7, 3, plat=(0, -1, 0), sect=[(-1, -.2), (1, -.2), (1, .2), (-1, .2)]); I.rond((0, 0, .0), (0, .03, .0), .004, .004, 5, ME, ton=C['fer'])
def chapeau_paille(I): I.tour([(.24, -.02), (.245, -.012), (.12, .0), (.112, .09), (.07, .125), (.003, .13)], 26, OS, ton=nu(I, 'miel', 1, 1.15), irr=.05); I.tour([(.118, 0), (.123, .012), (.119, .034), (.11, .034)], 26, TI, (0, 0, .004), ton=C['lavande'], anneau=True)
def arrosoir(I): I.tour([(.1, .001), (.11, .01), (.105, .17), (.09, .2), (.082, .2), (.09, .03)], 20, ME, ton=nu(I, 'cuivre', .8, 1)); I.tube([(.1, 0, .05), (.2, 0, .14), (.3, 0, .25)], [.022, .015, .013], ME, nu(I, 'cuivre', .8, 1), 9, 2); I.tour([(.012, 0), (.045, .035), (.045, .042), (.003, .05)], 14, ME, (.3, 0, .25), ton=C['laiton'], dx=.03); I.tube([(-.1, 0, .06), (-.18, 0, .16), (-.08, 0, .27), (.06, 0, .21)], .01, ME, nu(I, 'cuivre', .8, 1), 8, 3)
def pots_empiles(I, n=5, r=.07): [I.tour([(r*.66, 0), (r*.92, .1), (r*1.05, .1), (r*1.05, .13), (r*.92, .13), (r*.62, .02)], 16, P, (u(I, .004), 0, i*.045+.001), ton=nu(I, 'terre', .8, 1.1)) for i in range(n)]
def semis(I, l=.5, p=.3):
    """une caissette de terre et ses jeunes pousses en rangs, avec leurs étiquettes"""
    [I.bloc((0, s*(p/2-.01), .05), (l, .018, .1), B, .006, ton=nu(I, 'gris')) for s in (-1, 1)]; [I.bloc((s*(l/2-.01), 0, .05), (.018, p-.04, .1), B, .006, ton=nu(I, 'gris')) for s in (-1, 1)]; I.bloc((0, 0, .045), (l-.03, p-.03, .07), MA, .004, ton=nu(I, 'charbon', 1.2, 1.5))
    for j in range(3):
        for i in range(7): x, y = -l*.38+i*l*.127, (j-1)*p*.27; [feuille(I, (x, y, .08), (math.cos(a), math.sin(a), 1.1), .04+.012*j, .017, ('feuille', 'sauge', 'feuillef')[j]) for a in (.4, 2.5, 4.6)]
    [I.bloc((l*.42, (j-1)*p*.27, .11), (.022, .003, .06), B, .001, (0, 0, .2), ton=nu(I, 'creme')) for j in range(3)]
def pilulier(I): I.bloc((0, 0, .012), (.3, .18, .022), B, .007, ton=nu(I, 'rouge')); I.bloc((0, .03, .026), (.22, .08, .008), ME, .002, ton=C['laiton']); [I.rond((-.1+i*.0145, -.008, .031), (-.1+i*.0145, .068, .031), .005, .005, 6, ME, ton=nu(I, 'laiton', .8, 1)) for i in range(15)]; [I.boule((-.1+u(I, .04), -.06+u(I, .015), .029), .007, MA, 1, ton=nu(I, 'racine')) for _ in range(12)]; I.bloc((.09, -.05, .034), (.1, .05, .024), B, .008, (0, 0, .3), ton=nu(I, 'chene'))
def marbre_onguent(I):
    """la plaque de pierre où l'on monte l'onguent à la spatule, et les petits pots"""
    I.bloc((0, 0, .012), (.34, .26, .022), P, .006, ton=nu(I, 'creme', .85, .95)); I.boule((-.02, .0, .026), (.075, .055, .014), CI, 2, .2, ton=nu(I, 'emvert', 1.3, 1.6)); I.bloc((.06, -.02, .034), (.14, .02, .003), ME, .001, (0, 0, .5), ton=nu(I, 'fer', 1.3, 1.6)); I.rond((.115, .012, .036), (.2, .06, .037), .009, .01, 8, B, ton=nu(I, 'sombre')); [(I.tour([(.026, .001), (.03, .006), (.03, .036), (.026, .042), (.02, .04)], 14, EM, (x, y, .0), ton=nu(I, 'creme')), I.tour([(.024, 0), (.003, .003)], 12, CI, (x, y, .037), ton=nu(I, c, .9, 1.2))) for x, y, c in ((.22, -.09, 'sauge'), (.24, -.02, 'souci'), (.21, .12, 'rouge_'))]
def bassine(I, r=.2, quoi='feuille'):
    I.tour([(r*.6, .001), (r*.95, r*.34), (r*1.08, r*.42), (r*1.05, r*.45), (r*.9, r*.36), (r*.56, .014), (.003, .012)], 24, ME, ton=C['cuivre']); [I.tube([(s*r*1.0, -.045, r*.38), (s*r*1.2, -.03, r*.42), (s*r*1.2, .03, r*.42), (s*r*1.0, .045, r*.38)], .009, ME, C['laiton'], 7, 2) for s in (-1, 1)]; I.tour([(r*.84, 0), (.003, .002)], 18, LI, (0, 0, r*.27), ton=mel(quoi, 'ambre', .4)); feuilles_eparses(I, r*.7, 16, r*.28, quoi)
def herse_seche(I, l=1.5, p=.8, n=4):
    """le cadre de bois qu'on descend du plafond avec une corde : les bouquets y sèchent serrés"""
    [I.tube([(s*l/2, -p/2, 0), (s*l/2, p/2, .0)], .02, B, nu(I, 'chene'), 8, 2) for s in (-1, 1)]; [I.tube([(-l/2-.06, -p/2+(i+.5)*p/n, .02), (0, -p/2+(i+.5)*p/n, .012), (l/2+.06, -p/2+(i+.5)*p/n, .02)], .013, B, nu(I, 'miel'), 8, 2) for i in range(n)]; [I.tube([(sx*l/2, sy*p/2, 0), (sx*l*.2, sy*p*.12, .3)], .006, TI, C['lin_'], 6) for sx in (-1, 1) for sy in (-1, 1)]
    Q = ('lavande', 'sauge', 'souci', 'thym', 'baies', 'olivier'); k = 0
    for i in range(n):
        m = int(l/.23)
        for j in range(m):
            with I.dans(T((-l/2+(j+.5+(.25 if i % 2 else -.1))*l/m, -p/2+(i+.5)*p/n, .0)) @ R(u(I, 3), 4, 'Z')): bouquet_pendu(I, Q[(i*2+j//2) % 6], I.r.uniform(.3, .42))
def ardoise(I, l=.6, h=.8):
    """l'ardoise des saisons : ce qui se cueille ce mois-ci"""
    I.bloc((0, -.012, 0), (l, .018, h), MA, .004, ton=nu(I, 'charbon', 1.2, 1.4)); [I.bloc((0, -.018, s*h/2), (l+.05, .03, .045), B, .01, ton=nu(I, 'miel')) for s in (-1, 1)]; [I.bloc((s*l/2, -.018, 0), (.045, .03, h), B, .01, ton=nu(I, 'miel')) for s in (-1, 1)]
    for k in range(6): y = h*.36-k*h*.135; I.tube([(-l*.36+i*l*.055, -.0225, y+.006*math.sin(i*2.2+k)) for i in range(5+(k*3) % 5)], .0025, MA, C['creme'], 4); [I.tube([(l*.3+math.cos(a)*.022, -.0225, y+math.sin(a)*.022) for a in [j/7*tau for j in range(7)]], .0022, MA, C[('jaune', 'camo', 'rouge_')[k % 3]], 4, 0, True)]
def echelle(I, h=2.3, l=.42): [I.poutre((s*l/2, 0, .001), (s*l*.42, 0, h), .045, .06, B, .014, ton=nu(I, 'miel')) for s in (-1, 1)]; [I.rond((-l*.48, 0, .28+i*.3), (l*.48, 0, .28+i*.3), .017, .017, 8, B, ton=nu(I, 'clair')) for i in range(int((h-.3)/.3))]
def sabliers(I, h=.2): [I.tour([(.05, 0), (.052, .012)], 14, B, (0, 0, z), ton=nu(I, 'chene')) for z in (.001, h-.012)]; [I.rond((math.cos(a)*.042, math.sin(a)*.042, .012), (math.cos(a)*.042, math.sin(a)*.042, h-.012), .005, .005, 6, B, ton=nu(I, 'chene')) for a in (.5, 2.6, 4.7)]; I.tour([(.034, 0), (.036, h*.22), (.006, h*.42), (.036, h*.62), (.034, h*.84)], 16, VE, (0, 0, .014), ton=C['verre']); I.tour([(.03, 0), (.028, h*.12), (.003, h*.16)], 14, MA, (0, 0, .016), ton=nu(I, 'jaune'))
# ------------------------------------------------------------------ le forgeron et le maréchal
def ferrures(I, L=.4, quoi='tranche'):
    """un outil de forge emmanché : tranche, dégorgeoir, étampe, chasse carrée ; le manche pend, la tête en haut"""
    I.tube([(0, 0, 0), (0, 0, -L)], [.013, .016], B, nu(I, I.r.choice(('clair', 'miel', 'chene'))), 9); f = lambda a=1, b=1.25: nu(I, 'fer', a, b)
    if quoi == 'tranche': I.bloc((0, 0, .01), (.045, .05, .05), ME, .008, ton=f()); I.bloc((.045, 0, .01), (.06, .05, .034), ME, .004, haut=(1, 1), ton=f()); I.bloc((.085, 0, .01), (.03, .06, .012), ME, .002, ton=f(1.2, 1.5))
    elif quoi == 'chasse': I.bloc((0, 0, .01), (.13, .05, .05), ME, .008, ton=f()); I.bloc((.07, 0, .01), (.02, .07, .07), ME, .006, ton=f())
    elif quoi == 'etampe': I.bloc((0, 0, .01), (.12, .055, .05), ME, .008, ton=f()); I.rond((.065, -.045, .01), (.065, .045, .01), .024, .024, 10, ME, ton=f())
    else: I.bloc((0, 0, .01), (.11, .045, .045), ME, .008, ton=f()); I.rond((.06, -.03, .01), (.06, .03, .01), .014, .014, 8, ME, ton=f()); I.boule((-.055, 0, .01), .025, ME, 1, ton=f())
def rang_outils(I, l, quoi=('tranche', 'chasse', 'etampe', 'degorgeoir'), pas=.13, L=.36):
    """deux lattes, et les outils emmanchés glissés entre les deux, la tête en haut"""
    [I.bloc((0, y, 0), (l, .02, .05), B, .007, ton=nu(I, 'chene')) for y in (-.012, -.075)]; [I.bloc((s*(l/2-.02), -.045, 0), (.03, .06, .045), B, .006, ton=nu(I, 'chene')) for s in (-1, 1)]; n = int((l-.08)/pas)
    for i in range(n):
        with I.dans(T((-l/2+.04+(i+.5)*(l-.08)/n, -.044, .03)) @ R(math.pi/2, 4, 'Z')): ferrures(I, L*I.r.uniform(.8, 1.15), quoi[i*len(quoi)//n if len(quoi) > 1 else 0])
def rang_petits(I, l, n=10, h=.22):
    """une latte percée : burins, poinçons, limes, tournevis, rangés par taille"""
    I.bloc((0, -.03, 0), (l, .055, .028), B, .007, ton=nu(I, 'miel'))
    for i in range(n):
        x = -l/2+.04+i*(l-.08)/(n-1); k = .6+.5*i/n; q = i % 3; z = -h*k*.55
        if q == 0: I.rond((x, -.034, .05*k), (x, -.034, -h*k*.6), .009, .006, 8, ME, ton=nu(I, 'fer', 1, 1.3)); I.tour([(.011, 0), (.013, .01), (.008, .02)], 9, ME, (x, -.034, .05*k), ton=nu(I, 'fer'))
        elif q == 1: I.tour([(.009, 0), (.016, .03), (.013, .08), (.009, .1)], 10, B, (x, -.034, .01), ton=nu(I, ('rouge', 'chene', 'clair')[i % 3 if i % 3 else i % 2])); I.bloc((x, -.034, -h*k*.4), (.014, .006, h*k*.8), ME, .001, ton=nu(I, 'fer', 1.1, 1.4))
        else: I.bloc((x, -.034, .02), (.016, .016, .09*k), ME, .003, ton=nu(I, 'fer')); I.bloc((x, -.034, -h*k*.35), (.022, .01, h*k*.6), ME, .002, haut=(.6, 1), ton=nu(I, 'fer', 1, 1.3))
def outils_marechal(I, l=1.0):
    """la rangée du maréchal : brochoir, mailloche, tricoises, boutoir, rogne-pied, rénette, râpe"""
    rateau(I, l); X = lambda i: -l/2+.08+i*(l-.16)/6; f = lambda: nu(I, 'fer', 1, 1.3); y = -.06; [I.rond((X(i), -.03, .01), (X(i), -.085, .02), .005, .005, 6, ME, ton=C['fer']) for i in range(7)]
    I.tube([(X(0), y, .0), (X(0), y, -.3)], [.01, .014], B, nu(I, 'clair'), 9); I.bloc((X(0)+.01, y, .0), (.11, .024, .024), ME, .006, ton=f()); I.tube([(X(1), y, .0), (X(1), y, -.26)], [.012, .016], B, nu(I, 'clair'), 9); I.rond((X(1)-.05, y, .0), (X(1)+.05, y, .0), .036, .036, 14, B, ton=nu(I, 'chene'))
    with I.dans(T((X(2), y, -.13)) @ R(math.pi/2, 4, 'X')): tenaille(I, .36, ouv=.03)
    I.tour([(.016, 0), (.02, .03), (.014, .09)], 10, B, (X(3), y, -.09), ton=nu(I, 'rouge')); I.rond((X(3), y, -.08), (X(3), y-.0, -.24), .009, .008, 8, ME, ton=f()); I.bloc((X(3), y, -.28), (.07, .008, .09), ME, .003, ton=f()); I.bloc((X(4), y, -.14), (.034, .007, .3), ME, .002, ton=f()); I.bloc((X(4), y, -.02), (.038, .018, .1), CU, .006, ton=nu(I, 'cuir')); I.tour([(.013, 0), (.016, .03), (.01, .08)], 9, B, (X(5), y, -.08), ton=nu(I, 'clair')); I.tube([(X(5), y, -.08), (X(5), y, -.2), (X(5)+.02, y, -.23), (X(5)+.025, y, -.2)], .005, ME, f(), 7, 2); I.bloc((X(6), y, -.17), (.036, .01, .36), ME, .002, ton=nu(I, 'fer', .85, 1)); I.tour([(.012, 0), (.016, .03), (.01, .1)], 9, B, (X(6), y, .0), ton=nu(I, 'clair'))
def etau_a_pied(I, h=.98):
    """le gros étau à pied, planté dans le sol, contre l'établi"""
    f = lambda a=.9, b=1.1: nu(I, 'fer', a, b); I.poutre((0, .03, .001), (0, .03, h-.1), .05, .05, ME, .01, ton=f()); I.poutre((0, -.05, .3), (0, -.03, h-.1), .05, .045, ME, .01, ton=f()); [I.bloc((0, y, h-.05), (.2, .05, .12), ME, .014, ton=f()) for y in (-.045, .03)]; I.rond((0, -.3, h-.2), (0, .08, h-.2), .023, .023, 12, ME, ton=f(1, 1.2)); I.boule((0, -.3, h-.2), .036, ME, 2, ton=f()); I.rond((-.15, -.3, h-.26), (.13, -.3, h-.12), .01, .01, 8, ME, ton=f(1.1, 1.3)); [I.boule(p, .016, ME, 1, ton=f()) for p in ((-.15, -.3, h-.26), (.13, -.3, h-.12))]
def bloc_etampes(I):
    """le tas-étampe : un gros bloc de fonte percé de trous et bordé de creux, sur son socle"""
    [I.poutre((x, y, .001), (x*.85, y*.85, .5), .08, .08, B, .016, ton=nu(I, 'chene')) for x in (-.19, .19) for y in (-.15, .15)]; I.bloc((0, 0, .52), (.48, .42, .07), B, .016, ton=nu(I, 'chene')); k = nu(I, 'fer', .8, .95); I.bloc((0, 0, .66), (.4, .34, .2), ME, .014, ton=k); [I.rond((x, y, .756), (x, y, .763), q, q, 14, MA, ton=C['noir']) for x, y, q in ((-.12, -.09, .03), (-.02, -.09, .024), (.07, -.09, .019), (.14, -.09, .013), (-.12, .0, .026), (.13, .0, .016), (-.12, .09, .02))]; [I.bloc((x, y, .76), (q, q, .008), MA, .001, (0, 0, .1), ton=C['noir']) for x, y, q in ((-.02, .02, .05), (.07, .06, .036))]; [I.rond((-.14+.07*i, -.171, .57), (-.14+.07*i, -.171, .75), .012+.004*i, None, 10, MA, ton=nu(I, 'noir', .8, .9)) for i in range(5)]
def cone(I, h=1.0): I.tour([(.17, .001), (.18, .03), (.15, .05), (.02, h*.97), (.004, h)], 22, ME, ton=nu(I, 'fer', .85, 1)); [I.tour([(r_-.006, 0), (r_+.011, 0), (r_+.011, .02), (r_-.006, .02)], 22, ME, (0, 0, z), ton=nu(I, 'fer', 1.1, 1.3), anneau=True) for r_, z in ((.118, .28), (.094, .43))]
def tonnelet(I, r=.13, h=.24, quoi='clous'):
    """un tonnelet ouvert, plein de clous, de rivets ou d'anneaux"""
    n = 14
    with I.gauchi(.005, 4): I.tour([(r*.88, .002), (r*1.02, h*.5), (r*.92, h), (r*.82, h), (r*.84, h*.8), (.003, h*.78)], n, B, ton=[k for _ in range(5) for k in DOUVES(I, n, I.r.choice(('chene', 'clair', 'rouge')))]+[C['chene']]*2, lisse=True); [I.tour([(r*q-.004, 0), (r*q+.005, 0), (r*q+.005, .02), (r*q-.004, .02)], n, ME, (0, 0, h*z), ton=nu(I, 'fer'), anneau=True) for z, q in ((.1, .93), (.76, .98))]
    for i in range(34):
        a = i*2.4; q = r*.74*math.sqrt(i/34); x, y, z = math.cos(a)*q, math.sin(a)*q, h*(.8+.16*(1-i/34)); t = nu(I, 'fer', .9, 1.4)
        if quoi == 'clous': d = Vector((u(I, 1), u(I, 1), u(I, .7))).normalized()*.028; I.rond(Vector((x, y, z))-d, Vector((x, y, z))+d, .0024, .0034, 5, ME, ton=t); I.boule(Vector((x, y, z))+d, .0065, ME, 1, ton=t)
        elif quoi == 'anneaux' and i < 14: M = T((x, y, z+.005)) @ R(u(I, 1), 4, 'X') @ R(u(I, 1), 4, 'Y'); I.tube([M @ Vector((math.cos(j/10*tau)*.026, math.sin(j/10*tau)*.026, 0)) for j in range(10)], .005, ME, t, 6, 0, True)
        elif quoi == 'rivets': I.boule((x, y, z), (.012, .012, .008), ME, 1, ton=t)
        elif quoi == 'charbon' and i < 20: I.boule((x, y, z), .026, MA, 1, .3, ton=nu(I, 'charbon'), lisse=False)
def girouette(I, h=1.15):
    """un coq de fer découpé, prêt à livrer ; posé debout, contre le mur"""
    f = lambda: nu(I, 'fer', .7, .85); I.rond((0, 0, .001), (0, 0, h), .012, .009, 8, ME, ton=f()); I.bloc((0, 0, .015), (.2, .2, .03), ME, .008, ton=f()); [I.tube([(-.3, 0, h*.5), (0, 0, h*.5), (.3, 0, h*.5)], .008, ME, f(), 7)]; I.ajoute([(.3, s, h*.5+z) for s in (-.004, .004) for z in (-.05, .05)]+[(.4, 0, h*.5)], [[0, 1, 4], [3, 2, 4], [0, 2, 3, 1]], ME, f()); [I.tube([(-.3+.02*j, 0, h*.5+z*j) for j in range(-3, 1)], .007, ME, f(), 6) for z in (-.022, .022)]
    q = [(-.02, 0), (.05, .0), (.1, .06), (.13, .15), (.12, .22), (.15, .235), (.17, .22), (.155, .26), (.13, .29), (.1, .285), (.085, .23), (.06, .15), (-.02, .13), (-.1, .17), (-.17, .29), (-.24, .28), (-.25, .2), (-.2, .23), (-.21, .13), (-.15, .15), (-.13, .06), (-.08, .01)]; m = len(q); I.ajoute([(x, y, h*.62+z) for y in (-.006, .006) for x, z in q], [list(range(m)), [2*m-1-i for i in range(m)]]+[[i, m+i, m+(i+1) % m, (i+1) % m] for i in range(m)], ME, f()); I.boule((.128, -.008, h*.62+.262), .008, ME, 1, ton=C['laiton'])
def grille(I, l=.75, h=1.2):
    """une petite grille à volutes, appuyée au mur"""
    f = lambda: nu(I, 'fer', .7, .9); [I.rond((x, 0, .001), (x, 0, h*(1 if abs(x) > l*.4 else .9+.08*math.cos(x*4))), .012, .012, 8, ME, ton=f()) for x in [-l/2+i*l/6 for i in range(7)]]; [I.bloc((0, 0, z), (l+.03, .016, .035), ME, .005, ton=f()) for z in (.12, h*.55, h*.82)]; [I.tour([(.012, 0), (.022, .02), (.0, .08)], 8, ME, (x, 0, h*.9), ton=f()) for x in [-l/2+i*l/6 for i in range(1, 6)]]
    for s in (-1, 1): I.tube([(s*(l*.25+math.cos(t*.5)*(.13-.0085*t)), -.016, h*.33+math.sin(t*.5)*(.13-.0085*t)) for t in range(15)], .007, ME, f(), 7); I.tube([(s*(l*.25-math.cos(t*.5)*(.1-.007*t)), -.016, h*.69+math.sin(t*.5)*(.09-.006*t)) for t in range(13)], .006, ME, f(), 7)
def serrures(I, l=1.0):
    """la planche des commandes : serrures, clés, pentures, loquets et charnières"""
    I.bloc((0, -.012, 0), (l, .022, .52), B, .008, ton=nu(I, 'miel')); f = lambda a=.9, b=1.2: nu(I, 'fer', a, b); y = -.03
    for x, z, k in ((-l*.36, .1, 1), (-l*.36, -.13, .8)): I.bloc((x, y, z), (.15*k, .02, .13*k), ME, .006, ton=f()); [I.boule((x+a*.06*k, y-.012, z+b*.05*k), .006, ME, 1, ton=C['laiton']) for a in (-1, 1) for b in (-1, 1)]; I.boule((x, y-.011, z+.012*k), (.012, .003, .012), MA, 1, ton=C['noir']); I.bloc((x, y-.011, z-.012*k), (.008, .004, .03), MA, .001, ton=C['noir'])
    for i in range(5): x = -l*.16+i*.065; k = .8+.12*i; I.tube([(x+math.cos(j/10*tau)*.018*k, y, .17+math.sin(j/10*tau)*.022*k) for j in range(10)], .004*k, ME, f(1, 1.4), 6, 0, True); I.rond((x, y, .15), (x, y, .15-.11*k), .005*k, None, 7, ME, ton=f(1, 1.4)); [I.bloc((x+.012*k, y, .15-.11*k+q), (.022*k, .006, .01), ME, .001, ton=f(1, 1.4)) for q in (.008, .028)]
    for i, z in enumerate((-.05, -.15)): I.tube([(-l*.14, y, z), (l*.12, y, z), (l*.2, y, z+.035)], [.018, .014, .003], ME, f(), 6, 2, plat=(0, -1, 0), sect=[(-1, -.3), (1, -.3), (1, .3), (-1, .3)]); I.tube([(l*.12, y, z), (l*.2, y, z-.035)], [.012, .003], ME, f(), 6, 1, plat=(0, -1, 0), sect=[(-1, -.3), (1, -.3), (1, .3), (-1, .3)]); [I.boule((-l*.1+j*.08, y-.008, z), .006, ME, 1, ton=f(1.2, 1.4)) for j in range(3)]
    for i in range(3): z = .15-.15*i; [I.bloc((l*.36+s*.035, y, z), (.06, .008, .09), ME, .002, ton=f()) for s in (-1, 1)]; I.rond((l*.36, y-.004, z-.05), (l*.36, y-.004, z+.05), .009, None, 8, ME, ton=f(1.1, 1.3))
def chaine_pendue(I, L=1.1, crochet=True):
    chaine(I, (0, 0, 0), (0, 0, -L), .022)
    if crochet: I.tube([(0, 0, -L), (0, 0, -L-.06), (.04, 0, -L-.11), (.075, 0, -L-.07), (.07, 0, -L-.035)], [.011, .012, .013, .01, .004], ME, nu(I, 'fer'), 8, 3)
def seau_pinces(I):
    """le seau où trempent les longues pinces"""
    seau(I, .17, .3, False); [I.tube([(math.cos(a)*.07, math.sin(a)*.07, .05), (math.cos(a)*.17, math.sin(a)*.17, .62+.05*(i % 3))], [.009, .008], ME, nu(I, 'fer', .9, 1.2), 7) for i, a in enumerate([k/8*tau for k in range(8)])]
def trepied(I): [I.tube([(0, 0, .55), (math.cos(a)*.26, math.sin(a)*.26, .001)], [.017, .014], ME, nu(I, 'fer'), 8) for a in (.4, 2.5, 4.6)]; I.tour([(.03, 0), (.09, .04), (.1, .06), (.003, .07)], 16, ME, (0, 0, .53), ton=nu(I, 'fer'))
def caisse_marechal(I):
    """la caisse à poignée du maréchal, avec ses compartiments"""
    I.bloc((0, 0, .02), (.52, .3, .03), B, .008, ton=nu(I, 'chene')); [I.bloc((0, s*.14, .1), (.52, .02, .15), B, .007, ton=nu(I, 'chene')) for s in (-1, 1)]; [I.bloc((s*.25, 0, .16), (.022, .26, .28), B, .007, haut=(1, .5), ton=nu(I, 'chene')) for s in (-1, 1)]; I.rond((-.25, 0, .27), (.25, 0, .27), .015, .015, 9, B, ton=nu(I, 'clair')); I.bloc((.02, 0, .08), (.012, .26, .11), B, .003, ton=nu(I, 'chene'))
    with I.dans(T((-.12, 0, .05)) @ R(.3, 4, 'Z')): marteau(I, .3, .05); 
    for i in range(3):
        with I.dans(T((.13, -.03, .04+.016*i)) @ R(.5*i, 4, 'Z')): fer(I, 1.05)
def pelle_charbon(I): I.tube([(0, 0, .22), (0, -.02, 1.15)], .016, B, nu(I, 'clair'), 9, 1); I.rond((-.06, -.02, 1.16), (.06, -.02, 1.16), .014, .014, 8, B, ton=nu(I, 'clair')); I.nappe(lambda a, b: ((a-.5)*.27, -.02+.05*(2*a-1)**2*b, .28-.28*b), 6, 6, ME, nu(I, 'fer')); I.nappe(lambda a, b: ((a-.5)*.268, -.012+.05*(2*a-1)**2*b, .279-.278*b), 6, 6, ME, nu(I, 'fer', .7, .8))
def balai(I): I.tube([(0, 0, .3), (.01, -.02, 1.3)], .014, B, nu(I, 'miel'), 8, 1); [I.tube([(u(I, .02), u(I, .02), .36), (math.cos(i)*.09*math.sqrt(i/40), math.sin(i)*.06*math.sqrt(i/40), .002)], .004, OS, nu(I, 'racine', .7, 1.1), 4) for i in range(40)]; [I.tour([(.028, 0), (.033, .008), (.028, .016)], 10, TI, (0, 0, z), ton=C['lin_']) for z in (.29, .33)]
def soc(I): I.ajoute([(-.3, 0, 0), (.25, -.1, 0), (.3, .02, .02), (-.05, .06, .22), (.2, .03, .2)], [[0, 1, 3], [1, 4, 3], [1, 2, 4], [0, 3, 2], [3, 4, 2], [0, 2, 1]], ME, nu(I, 'fer', .8, 1)); I.poutre((.1, .03, .15), (.75, .1, .55), .06, .07, B, .014, ton=nu(I, 'chene'))
def cloutiere(I):
    """le poste du cloutier : une petite souche, son enclumette, la tranche et la plaque percée où l'on frappe les têtes"""
    with I.gauchi(.014, 2.6): I.tour([(.2, .001), (.19, .3), (.185, .56), (.175, .58)], 16, B, ton=nu(I, 'brun'))
    I.tour([(.165, 0), (.163, .003)], 16, B, (0, 0, .58), ton=nu(I, 'miel')); I.bloc((-.06, 0, .65), (.07, .07, .14), ME, .008, haut=(1.25, 1.25), ton=nu(I, 'fer')); I.bloc((.06, .02, .63), (.016, .07, .1), ME, .002, haut=(.4, 1), ton=nu(I, 'fer', 1.2, 1.4)); I.bloc((.02, -.1, .592), (.2, .04, .018), ME, .004, (0, 0, .2), ton=nu(I, 'fer')); [I.boule((-.04+.03*i, -.112+.006*i, .602), (.005, .005, .001), MA, 1, ton=C['noir']) for i in range(5)]; [I.rond((u(I, .12), -.02+u(I, .1), .588), (u(I, .12), u(I, .12), .592), .002, .003, 5, ME, ton=nu(I, 'fer', 1.2, 1.4)) for _ in range(8)]
def lingots(I, n=7): [I.bloc((((i % 4)-1.5)*.085+(.04 if i > 3 else 0), 0, .027+.05*(i//4)), (.075, .34, .046), ME, .012, haut=(.8, .96), ton=nu(I, 'fer', .8, 1.05)) for i in range(n)]
def rouleau_fil(I, r=.13): [I.tube([(math.cos(i/24*tau)*(r-.004*k), math.sin(i/24*tau)*(r-.004*k), .012+.011*k) for i in range(24)], .006, ME, nu(I, 'fer', .9, 1.2), 6, 0, True) for k in range(5)]
