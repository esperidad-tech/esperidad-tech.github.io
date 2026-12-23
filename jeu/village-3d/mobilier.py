"""Les meubles, à taille réelle, et les premières pièces meublées. Tout est posé dans l'objet « … - interieur »."""
import bpy, math
from mathutils import Matrix
from formes import Forme
from batiments import T, R, tonneau, caisse, banc
def en(I, x, y, a=0, z=0): return I.dans(T((x, y, z)) @ R(math.radians(a), 4, 'Z'))
def table(I, x, y, a=0, l=1.7, p=.85, z=0, garni=2):
    with en(I, x, y, a, z):
        for i in range(4): I.bloc((0, -p/2+(i+.5)*p/4, .75), (l, p/4-.012, .07), 'Bois clair', .012, ton=I.ton(.72, .95))
        for q in (-1, 1): [I.poutre((q*(l/2-.2), k*(p/2-.12), 0), (q*(l/2-.24), k*(p/2-.18), .72), .1, .1) for k in (-1, 1)]; I.poutre((q*(l/2-.22), -p/2+.1, .66), (q*(l/2-.22), p/2-.1, .66), .1, .09)
        for i in range(garni): chope(I, -l*.3+i*l*.6/max(1, garni-1)+I.j(.08), I.j(p*.22), .785)
        if garni: bougie(I, I.j(.1), I.j(.08), .785)
def chope(I, x, y, z): I.tour([(.05, 0), (.06, .13)], 8, 'Bois clair', (x, y, z), ton=.8); I.tour([(.052, .125), (.05, .14)], 8, 'Tissu', (x, y, z), ton=1.2); I.poutre((x+.055, y, z+.03), (x+.055, y, z+.11), .02, .05, 'Bois', .004)
def bougie(I, x, y, z): I.tour([(.06, 0), (.05, .02)], 8, 'Metal', (x, y, z)); I.tour([(.022, 0), (.02, .13)], 7, 'Tissu', (x, y, z+.02), ton=1.2); I.boule((x, y, z+.185), (.014, .014, .032), 'Lumiere', 1, ton=1)
def tabouret(I, x, y, z=0): I.tour([(.18, .43), (.18, .48)], 9, 'Bois clair', (x, y, z), ton=I.ton(.7, .95)); [I.poutre((x+math.cos(a)*.15, y+math.sin(a)*.15, z), (x+math.cos(a)*.1, y+math.sin(a)*.1, z+.44), .045, .045) for a in (.5, 2.6, 4.7)]
def chaise(I, x, y, a=0, z=0):       # le dossier est vers +y
    with en(I, x, y, a, z): I.bloc((0, 0, .46), (.44, .42, .05), 'Bois clair', .012, ton=.8); [I.poutre((q*.18, -.17, 0), (q*.18, -.17, .45), .05, .05) for q in (-1, 1)]; [I.poutre((q*.18, .18, 0), (q*.18, .24, 1.0), .05, .05) for q in (-1, 1)]; [I.bloc((0, .19+.03*k, .62+k*.15), (.38, .03, .09), 'Bois clair', .008) for k in range(3)]
def bancs(I, x, y, a=0, l=1.7, e=.68):
    for q in (-1, 1):
        with en(I, x, y, a): banc(I, 0, q*e, 0, l)
def lit(I, x, y, a=0, l=.95, L=1.95, drap='Volet bleu', z=0):      # la tête vers +y
    with en(I, x, y, a, z):
        for q in (-1, 1): I.bloc((q*l/2, 0, .3), (.07, L, .22), 'Bois', .015); [I.bloc((q*l/2, k*L/2, .45 if k < 0 else .6), (.1, .1, .9 if k < 0 else 1.2), 'Bois', .02) for k in (-1, 1)]
        I.bloc((0, L/2, .75), (l, .05, .7), 'Bois clair', .01, ton=.8); I.bloc((0, -L/2, .5), (l, .05, .4), 'Bois clair', .01, ton=.8); I.bloc((0, 0, .4), (l-.06, L-.08, .2), 'Tissu', .05, ton=.95); I.bloc((0, -.22, .47), (l+.04, L*.66, .16), drap, .05); I.bloc((0, L/2-.3, .55), (l*.7, .36, .14), 'Tissu', .05, ton=1.15)
def etagere(I, x, y, a=0, l=1.4, n=3, z0=.5, quoi='pots', z=0, p=.3):      # contre un mur en +y
    with en(I, x, y, a, z):
        for q in (-1, 1): I.bloc((q*l/2, -p/2, z0+n*.21), (.05, p, n*.42+.1), 'Bois', .01)
        for k in range(n):
            zz = z0+k*.42; I.bloc((0, -p/2, zz), (l, p, .045), 'Bois clair', .008, ton=.8); u = -l/2+.14
            while u < l/2-.12:
                t = I.r.random(); m = I.r.choice(('Tuile', 'Volet vert', 'Tissu', 'Volet bleu', 'Bois clair'))
                if quoi == 'livres':
                    e = I.r.uniform(.04, .08); I.bloc((u-.05, -p/2, zz+.15), (e, .2, I.r.uniform(.22, .3)), I.r.choice(('Volet rouge', 'Volet bleu', 'Volet vert', 'Bois', 'Tissu')), .006, (0, I.j(.05), 0)); u += e+.012; continue
                if quoi == 'chopes': chope(I, u, -p/2, zz+.02); u += .17; continue
                if t < .8: h = I.r.uniform(.14, .27); I.tour([(.05, 0), (.085, h*.4), (.07, h*.75), (.04, h*.9), (.055, h)], 8, m, (u, -p/2+I.j(.03), zz+.022), ton=I.ton(.8, 1.1))
                u += I.r.uniform(.19, .27)
def comptoir(I, x, y, a=0, l=4):
    with en(I, x, y, a): n = round(l/.3); [I.bloc((-l/2+(i+.5)*l/n, -.26, .5), (l/n-.012, .06, 1.0), 'Bois clair', .01, ton=I.ton(.6, .85)) for i in range(n)]; I.bloc((0, 0, 1.06), (l+.16, .7, .09), 'Bois', .025, ton=1.1); [I.bloc((q*(l/2-.05), 0, .5), (.12, .56, 1), 'Bois', .02) for q in (-1, 1)]; I.bloc((0, .05, .5), (l-.1, .4, .04), 'Bois clair', .005, ton=.7)
def coffre(I, x, y, a=0, l=.95):
    with en(I, x, y, a): I.bloc((0, 0, .24), (l, .5, .46), 'Bois clair', .025, ton=.7); I.bloc((0, 0, .54), (l+.03, .53, .18), 'Bois clair', .06, ton=.8, haut=(.97, .7)); [I.bloc((q*l*.32, 0, .36), (.07, .55, .6), 'Metal', .015) for q in (-1, 1)]; I.bloc((0, -.27, .42), (.12, .04, .16), 'Metal', .01)
def tapis(I, x, y, a=0, l=2, p=1.3, m='Volet rouge', z=0):
    with en(I, x, y, a, z): I.bloc((0, 0, .012), (l, p, .024), m, .006, ton=.9); I.bloc((0, 0, .02), (l-.24, p-.24, .02), 'Tissu', .004); I.bloc((0, 0, .026), (l-.36, p-.36, .02), m, .004, ton=.8)
def lustre(I, x, y, z, haut, r=.75):
    n = 12; pts = [(x+math.cos(i/n*math.tau)*r, y+math.sin(i/n*math.tau)*r, z) for i in range(n)]; [I.poutre(pts[i], pts[(i+1) % n], .09, .11, 'Bois', .015) for i in range(n)]; [I.poutre(pts[i], pts[i+6], .07, .07, 'Bois clair', .01) for i in (0, 3)]
    for i in range(0, n, 2): bougie(I, *pts[i][:2], z+.05)
    [I.poutre(pts[i], (x, y, z+.8), .015, .015, 'Metal', .002) for i in (0, 3, 6, 9)]; I.poutre((x, y, z+.8), (x, y, haut), .02, .02, 'Metal', .003)
def fauteuil(I, x, y, a=0):
    with en(I, x, y, a): I.bloc((0, 0, .42), (.56, .52, .1), 'Volet rouge', .04); I.bloc((0, .27, .85), (.56, .08, .85), 'Bois clair', .03, (-.16, 0, 0), ton=.8); I.bloc((0, .21, .8), (.46, .08, .6), 'Volet rouge', .03, (-.16, 0, 0)); [I.bloc((q*.29, 0, .64), (.06, .52, .06), 'Bois', .015) for q in (-1, 1)]; [I.poutre((q*.28, k*.2, .1), (q*.28, k*.2, .64), .05, .05) for q in (-1, 1) for k in (-1, 1)]; [I.poutre((q*.28, -.42, .1), (q*.28, 0, .04), .05, .06) for q in (-1, 1)]; [I.poutre((q*.28, 0, .04), (q*.28, .48, .12), .05, .06) for q in (-1, 1)]
def chat(I, x, y, z=0, a=0, c=(.55, .55, .58), couche=False):
    with en(I, x, y, a, z):
        if couche: I.boule((0, 0, .1), (.21, .17, .11), 'Tissu', 2, ton=c); I.boule((.15, -.1, .13), .09, 'Tissu', 2, ton=c); [I.bloc((.15+q*.05, -.1, .23), (.05, .03, .06), 'Tissu', .01, ton=c, haut=(.2, 1)) for q in (-1, 1)]; I.poutre((-.17, .05, .06), (.05, .2, .05), .05, .05, 'Tissu', .02, ton=c)
        else: I.boule((0, 0, .16), (.12, .19, .16), 'Tissu', 2, ton=c); I.boule((0, -.13, .34), .1, 'Tissu', 2, ton=c); [I.bloc((q*.055, -.13, .45), (.05, .035, .075), 'Tissu', .01, ton=c, haut=(.2, 1)) for q in (-1, 1)]; I.poutre((0, .17, .08), (.14, .26, .36), .045, .045, 'Tissu', .018, ton=c)
def panier(I, x, y): I.tour([(.24, 0), (.3, .13), (.27, .15), (.22, .05)], 11, 'Chaume', (x, y, 0), ton=.85); I.boule((x, y, .07), (.22, .22, .05), 'Volet rouge', 1)

def taverne(b, I):
    wi, di = b['wi'], b['di']; H = b['H']
    comptoir(I, -1.9, 2.35, 0, 4.4); [chope(I, x, 2.3+I.j(.1), 1.11) for x in (-3.6, -3.3, -1.5, -.4)]; bougie(I, -2.4, 2.4, 1.11)
    etagere(I, -3.25, di/2, 0, 1.9, 3, .95, 'pots'); etagere(I, .0, di/2, 0, 1.7, 3, .95, 'chopes'); [tonneau(I, x, di/2-.42, 0, .36, .95) for x in (-3.9, -3.1, -2.3)]; tonneau(I, .1, di/2-.42)
    [tabouret(I, x, 1.65) for x in (-3.5, -2.5, -1.4, -.4)]
    for x, y, a, l in ((-3.6, -2.9, 0, 1.9), (3.5, -3.0, 0, 1.9), (3.9, -.2, 0, 2.1), (-3.0, -.55, 90, 1.7)): table(I, x, y, a, l, garni=3); bancs(I, x, y, a, l)
    lustre(I, .5, -.9, H-.75, H-.2); lustre(I, 3.8, -1.6, H-.75, H-.2, .6); caisse(I, 5.6, 2.2, 0, .7, 'Tuile'); tonneau(I, 5.7, 1.4)
    for i, x in enumerate((-4.6, -2.4, -.2, 2.0)): lit(I, x, -2.7, 180, drap=('Volet bleu', 'Volet vert', 'Volet rouge')[i % 3], z=H); 
    for x in (-3.5, -1.3, .9): I.bloc((x, -2.6, H+1.1), (.08, 2.6, 2.2), 'Bois clair', .01, ton=.8)     # les chambres de l'étage
    coffre_h(I, 4.6, -3.6, H); table(I, 4.4, -1.6, 0, 1.2, .7, H, 1)
    return [((-5.2, .1, 1.0), 55, (1, .5, .2)), ((.5, -.9, H-1.0), 70, (1, .72, .4)), ((3.8, -1.6, H-1.0), 45, (1, .72, .4)), ((0, 0, H+1.8), 30, (1, .8, .6))]
def coffre_h(I, x, y, z):
    with I.dans(T((0, 0, z))): coffre(I, x, y)
def odette(b, I):
    wi, di = b['wi'], b['di']; lit(I, wi/2-.6, di/2-1.1, 0, drap='Lavande'); coffre(I, wi/2-.6, -.1, 90); tapis(I, -1.3, .1, 0, 1.9, 1.6)
    fauteuil(I, -1.35, .45, -75); table(I, .75, -.35, 0, 1.25, .8, garni=1); chaise(I, .75, .4, 0); chaise(I, 1.6, -.4, -90); etagere(I, -.45, di/2, 0, 1.3, 4, .55, 'pots'); etagere(I, .75, di/2, 0, .9, 2, 1.45, 'livres', p=.26)
    I.bloc((.45, -.45, .8), (.3, .22, .035), 'Volet rouge', .008, (0, 0, .2)); I.bloc((.45, -.45, .822), (.27, .2, .02), 'Tissu', .004, (0, 0, .2), ton=1.2)       # le carnet
    gris = [(.55, .55, .58), (.95, .62, .32), (.2, .19, .2), (1.15, 1.12, 1.05), (.75, .6, .45), (.42, .4, .42), (1.05, .85, .6)]
    chat(I, -1.35, .4, .47, 0, gris[2], True); chat(I, 1.05, -.2, .785, 200, gris[1]); chat(I, wi/2-.6, di/2-1.5, .55, 40, gris[3], True); chat(I, -2.0, -.7, .02, 60, gris[4], True); chat(I, 2.2, -2.2, 0, 150, gris[5]); panier(I, -2.6, 1.6); chat(I, -2.6, 1.6, .07, 0, gris[6], True)
    for i in range(7): I.tour([(.1, 0), (.14, .06), (.11, .06), (.09, .025)], 9, 'Tuile', (.2+i*.31, -di/2+.35, 0), ton=I.ton(.85, 1.15))      # sept gamelles
    return [((-2.35, .1, .9), 32, (1, .5, .2)), ((.75, -.35, 1.35), 14, (1, .75, .45)), ((0, .5, 2.6), 22, (1, .85, .68))]
def forge(b, I):
    wi, di = b['wi'], b['di']; q = 1 if b['cc'] == 'd' else -1; x = -q*(wi/2-.4)
    table(I, x, 1.0, 90, 2.0, .7, garni=0); [I.poutre((x+I.j(.2), .4+i*.3, .8), (x+I.j(.2), .55+i*.3, .84), .05, .05, 'Metal', .01) for i in range(5)]
    for i in range(5):                 # les outils au mur, entre deux fenêtres
        u = -2.32+i*.4; I.poutre((u, di/2-.05, 1.35), (u, di/2-.05, 1.95), .05, .05, 'Bois clair', .01); I.bloc((u, di/2-.07, 1.98), (.2, .1, .12), 'Metal', .02)
    I.poutre((-2.5, di/2-.03, 2.1), (-.56, di/2-.03, 2.1), .1, .06)
    with en(I, q*(wi/2-1.15), 1.55, 0): I.bloc((0, 0, .75), (.6, 1.0, .12), 'Bois clair', .02); I.bloc((0, 0, .93), (.5, .85, .22), 'Bois', .06, (.16, 0, 0)); I.bloc((0, 0, 1.12), (.6, 1.0, .08), 'Bois clair', .02, (.3, 0, 0)); [I.poutre((k*.25, .35, 0), (k*.25, .35, .75), .1, .1) for k in (-1, 1)]; I.rond((0, -.5, .8), (-.0, -.95, .7), .07, .04, mat='Metal')
    I.boule((q*(wi/2-.6), -1.5, .1), (.6, .5, .4), 'Creux', 1, .2, lisse=False); I.tour([(.36, 0), (.4, .6)], 10, 'Bois', (q*1.2, -1.3, 0)); I.tour([(.34, .5), (.34, .52)], 10, 'Eau', (q*1.2, -1.3, 0))
    [I.bloc((x+.1, -1.6+i*.02, .08+i*.13), (1.4, .16, .1), 'Metal', .012, (0, 0, .03*i)) for i in range(4)]
    return [((q*(wi/2-1.1), .1, 1.0), 60, (1, .45, .15)), ((0, 0, 2.6), 25, (1, .8, .6))]
MEUBLER = {'taverne':taverne, 'odette':odette, 'forge':forge}
