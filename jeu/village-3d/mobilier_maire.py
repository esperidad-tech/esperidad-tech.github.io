"""Ce qu'il y a chez Monsieur Grosbec, le maire : du sérieux, de l'aligné, du rouge et de l'or ; et ses oiseaux."""
import math, json, subprocess
from mathutils import Matrix, Vector
import objets as O, deco as D, visages as V_
from objets import C, nu, mel, u, B, P, EN, CU, TI, OS, ME, PA, MA, EM, CI, VE, FE, LI
T, R, tau = Matrix.Translation, Matrix.Rotation, math.tau
ROUGE, NUIT, OR = '#9c2b2a', '#3a3560', '#d9a93f'
def damier(I, w, d, c1='#d8c7a4', c2='#6a4a44', g=.46):
    """un dallage en damier, posé bien droit par un maçon qui n'avait pas de règle"""
    I.bloc((0, 0, -.05), (w, d, .05), P, .001, ton=nu(I, 'pierre', .4, .45)); nx, ny = round(w/g), round(d/g); a, b = w/nx, d/ny
    N = {(i, j):(-w/2+i*a+(u(I, .013) if 0 < i < nx else 0), -d/2+j*b+(u(I, .013) if 0 < j < ny else 0)) for i in range(nx+1) for j in range(ny+1)}
    for i in range(nx):
        for j in range(ny): q = [N[i, j], N[i+1, j], N[i+1, j+1], N[i, j+1]]; m = (sum(x for x, y in q)/4, sum(y for x, y in q)/4); z = I.us(.0025); f = lambda k, zz: [(m[0]+(x-m[0])*k, m[1]+(y-m[1])*k, zz) for x, y in q]; I.ajoute(f(.985, -.02)+f(.975, z-.007)+f(.92, z), [[k, (k+1) % 4, 4+(k+1) % 4, 4+k] for k in range(4)]+[[4+k, 4+(k+1) % 4, 8+(k+1) % 4, 8+k] for k in range(4)]+[[8, 9, 10, 11]], P, nu(I, c1 if (i+j) % 2 else c2, .84, 1.1), True)
def tapis_rouge(I, l=1.3, L=6.8):
    """le long tapis rouge, bien droit, bordé d'or"""
    nx, ny = round(l/.04), round(L/.05); f = lambda i: min(i, nx-1-i)
    I.nappe(lambda a, b: ((a-.5)*l+.006*math.sin(b*23), (b-.5)*L, .012+.004*math.sin(b*31)*math.sin(a*4)), nx, ny, TI, lambda a, b: C[OR] if f(int(a*nx)) in (2, 4) else nu(I, '#6f1d20', .95, 1.05) if f(int(a*nx)) < 5 else C[OR] if abs(int(a*nx)-(nx-1)/2)*.8+abs(int(b*ny) % 22-10.5) in (2.9, 3.7, 4.5, 2.1) or 3.2 < abs(int(a*nx)-(nx-1)/2)+abs(int(b*ny) % 22-10.5) < 5.2 else nu(I, ROUGE, .92, 1.06), tu=l, tv=L)
    for q in (-1, 1): [I.tube([(-l/2+.02+k*.035, q*L/2*.999, .012), (-l/2+.02+k*.035+u(I, .006), q*(L/2+.07), .005)], .004, TI, C[OR], 4) for k in range(int(l/.035))]
def cadre_or(I, l, h, e=.09, c=OR):
    """un gros cadre doré, chaque fois sculpté autrement"""
    q = O.unique(I, 'cadre dore', bord=('perles', 'feuilles', 'godrons', 'torsade'), coin=('rose', 'pointe', 'volute', 'coquille'), haut=('fronton', 'couronne', 'rien', 'lanterne'), e=(.8, 1.0, 1.2)); e *= q['e']; g = lambda a=.85, b=1.1: nu(I, c, a, b)
    [I.bloc((0, -.03, s*(h/2+e/2)), (l+2*e, .055, e), ME, .016, ton=g()) for s in (-1, 1)]; [I.bloc((s*(l/2+e/2), -.03, 0), (e, .055, h), ME, .016, ton=g()) for s in (-1, 1)]; per = [(x, s*(h/2+e/2)) for s in (-1, 1) for x in [(-.5+(i+.5)/round(l/.07))*l for i in range(round(l/.07))]]+[(s*(l/2+e/2), z) for s in (-1, 1) for z in [(-.5+(i+.5)/round(h/.07))*h for i in range(round(h/.07))]]
    for i, (x, z) in enumerate(per): I.boule((x, -.06, z), {'perles':(.017,)*3, 'feuilles':(.03, .012, .017) if abs(z) > h/2 else (.017, .012, .03), 'godrons':(.013, .018, e*.42) if abs(z) > h/2 else (e*.42, .018, .013), 'torsade':(.026, .016, .02)}[q['bord']], ME, 1, ton=g(.95, 1.25))
    for sx in (-1, 1):
        for sz in (-1, 1): x, z = sx*(l/2+e/2), sz*(h/2+e/2); I.boule((x, -.055, z), {'rose':(e*.62, .03, e*.62), 'pointe':(e*.5, .035, e*.8), 'volute':(e*.75, .025, e*.5), 'coquille':(e*.7, .03, e*.7)}[q['coin']], ME, 2, .06, ton=g())
    zt = h/2+e
    if q['haut'] == 'fronton': [I.boule((x, -.045, zt+.03*(1-abs(x)/(l*.25))), (.05, .025, .04), ME, 1, ton=g()) for x in (-l*.2, -l*.1, 0, l*.1, l*.2)]
    elif q['haut'] == 'couronne': [I.rond((x, -.045, zt), (x*1.25, -.05, zt+.09-abs(x)*.25), .016, .004, 7, ME, ton=g()) for x in (-.09, -.045, 0, .045, .09)]
    elif q['haut'] == 'lanterne': I.boule((0, -.05, zt+.05), (.04, .03, .055), ME, 2, ton=g()); I.tube([(-.025, -.05, zt+.1), (0, -.05, zt+.13), (.025, -.05, zt+.1)], .006, ME, g(), 6, 2)
ANCETRES = [dict(c='blanc', coif='boucles', b='favoris', cou='#4a2a3a'), dict(c='noir', coif='degarni', b='moustache', cou='#2f3f5a'), dict(c='gris', coif='chignon', cou='#5a2a4a', f=1), dict(c='brun', coif='', b='courte', ch='plume', cou='#6a2a22'), dict(c='roux', coif='degarni', b='frisee', cou='#2a4a42'), dict(c='blanc', coif='degarni', b='favoris', lun=1, cou='#3a3560')]
def portrait(I, l=.5, h=.62, k=None, fond='#4a4038'):
    """un portrait peint dans son cadre doré ; k = un ancêtre (ils ont tous le même nez), rien = le maire en personne"""
    I.bloc((0, -.012, 0), (l, .01, h), TI, .001, ton=nu(I, fond, .95, 1.05)); n = '_a%s' % k; V_.QUI[n] = dict(V_.QUI['grosbec']) if k is None else dict(p=1, nez='bec', ride=1, **ANCETRES[k]); s = min(l/.72, h/1.02); G = D.rond(0, .06*h, l*.44, mel(fond, 'creme', .22), 26, h*.44)+D.tr(V_.tete(n), 0, -.01, 0, s)
    if k is None: G += D.tr([([(-.34, -.42), (-.24, -.36), (.2, -.5), (.06, -.5)], OR)]+D.trait([(-.3, -.4), (.12, -.5)], .022, '#b8352c', 1)+D.rond(.02, -.44, .035, OR), 0, -.01, 0, s)
    V_.pose_dessin(I, G, -.0185, None, .0005); cadre_or(I, l, h, .06+.03*l); I.bloc((0, -.066, -h/2-.045), (l*.5, .01, .045), ME, .003, ton=nu(I, 'laiton', .6, .75))
def banniere(I, k=0, l=.62, h=1.5):
    """la bannière d'un métier du village : la lanterne, le moulin, la cloche, le blé, l'enclume, le houblon, le fil, la fleur"""
    F, c1, c2 = [(D.tr(lanterne_dessin(), 0, 0), ROUGE, OR), (D.tr(moulin_dessin(), 0, 0), '#35506a', '#e8dcc0'), (D.tr(cloche_dessin(), 0, 0), '#5a3f6a', OR), (sum((D.tr(D.epi(.42, OR), 0, -.2, a) for a in (-.45, 0, .45)), [])+D.trait([(-.08, -.08), (.08, -.08)], .035, ROUGE, 1), '#5a6a3a', '#e8dcc0'), (D.tr(D.marteaux(.34, '#d8d4cc'), 0, -.16), '#6a3a2a', '#d8d4cc'), (sum((D.tr(D.houblon(.08), x, z) for x, z in ((-.1, .06), (.1, .06), (0, -.1))), []), '#7a4a26', '#e8dcc0'), (D.tr(D.fleur(.15, 'camo', 'souci', 8), 0, .02)+D.tr(D.brin(.3), 0, -.28), '#4a6a5a', OR), (D.tr(D.fer_cheval(.13, '#d8d4cc'), 0, 0), '#44384a', '#d8d4cc')][k % 8]
    I.tube([(-l/2-.08, -.06, 0), (l/2+.08, -.06, 0)], .016, B, nu(I, 'sombre'), 8); [I.boule((s*(l/2+.1), -.06, 0), .03, ME, 2, ton=C[OR]) for s in (-1, 1)]; f = lambda a, b: ((a-.5)*l, -.06-.008*math.sin(a*9+k)*b, .01-b*h+(.2*abs(a-.5)*2*0 if b < .99 else 0)-(0 if b < .8 else (.5-abs(a-.5))*.34*(b-.8)/.2))
    I.nappe(f, 18, 22, TI, lambda a, b: C[c2] if a < .07 or a > .93 or b > .94 else mel(c1, 'noir', .1*((int(a*18)+int(b*22)) % 2)), tu=l, tv=h); V_.pose_dessin(I, D.tr(F, 0, -h*.45, 0, 1.12*l/.62), -.074); [I.boule((x*l*.5, -.06, -h-(1-abs(x))*.17-.03), (.014, .014, .03), TI, 1, ton=C[OR]) for x in (-.8, -.4, 0, .4, .8)]
def lanterne_dessin(c=OR): return D.trait([(-.05, .17), (0, .23), (.05, .17)], .018, c, 5)+[([(-.09, .12), (.09, .12), (.03, .19), (-.03, .19)], c), ([(-.1, -.14), (.1, -.14), (.08, .1), (-.08, .1)], c), ([(-.07, -.11), (.07, -.11), (.055, .08), (-.055, .08)], '#fff0b8'), ([(-.12, -.18), (.12, -.18), (.12, -.14), (-.12, -.14)], c)]+D.tr(D.flamme(.13), 0, -.09)+D.trait([(-.24, -.24), (-.12, -.21), (0, -.24), (.12, -.21), (.24, -.24)], .022, 'creme', 5)
def moulin_dessin(): n = 8; return D.rond(0, .03, .2, 'creme', 26)+D.rond(0, .03, .155, '#35506a', 26)+sum((D.trait([(0, .03), (math.cos(i/n*tau)*.2, .03+math.sin(i/n*tau)*.2)], .022, 'creme', 1) for i in range(n)), [])+sum(([([(math.cos(a-.09)*.19, .03+math.sin(a-.09)*.19), (math.cos(a-.09)*.245, .03+math.sin(a-.09)*.245), (math.cos(a+.09)*.245, .03+math.sin(a+.09)*.245), (math.cos(a+.09)*.19, .03+math.sin(a+.09)*.19)], OR)] for a in [i/12*tau for i in range(12)]), [])+D.rond(0, .03, .04, OR)+D.trait([(-.26, -.21), (-.13, -.17), (0, -.21), (.13, -.17), (.26, -.21)], .024, '#7fb0bd', 5)
def cloche_dessin(): return [([(-.15, -.12), (.15, -.12), (.1, -.02), (.085, .1), (.03, .16), (-.03, .16), (-.085, .1), (-.1, -.02)], OR)]+D.rond(0, -.15, .035, 'brun')+D.trait([(-.13, -.07), (.13, -.07)], .016, '#8a5a1e', 1)+D.trait([(-.04, .17), (0, .22), (.04, .17)], .016, OR, 4)
def bureau_maire(I, l=2.3, p=1.05, h=.82):
    """le grand bureau : du chêne presque noir, des panneaux sculptés, un sous-main rouge ; on le voit de -y"""
    c = '#4d2a22'; O.planche(I, -l/2, l/2, -p/2, p/2, h, .07, '#5e3226', 3, .02); [I.bloc((s*(l/2-.3), 0, h/2-.04), (.5, p-.12, h-.1), B, .02, ton=nu(I, c)) for s in (-1, 1)]; I.bloc((0, -p/2+.1, h/2-.04), (l-1.05, .05, h-.1), B, .014, ton=nu(I, c, .85, 1)); I.bloc((0, 0, .05), (l-.02, p-.04, .1), B, .02, ton=nu(I, c, .7, .85))
    for x, w, G in ((-l/2+.3, .4, D.tr(D.epi(.36, OR), 0, -.17)), (0, l-1.2, D.tr(lanterne_dessin(), 0, .02, 0, 1.15)+sum((D.tr(D.brin(.3, OR), s*.26, -.18, -s*.5) for s in (-1, 1)), [])), (l/2-.3, .4, D.tr(D.epi(.36, OR), 0, -.17))):
        y = -p/2+(.06 if x else .075); [I.bloc((x, y-.012, h/2-.03+s*.27), (w, .03, .05), B, .012, ton=nu(I, '#7a4a30')) for s in (-1, 1)]; [I.bloc((x+s*w/2, y-.012, h/2-.03), (.05, .03, .58), B, .012, ton=nu(I, '#7a4a30')) for s in (-1, 1)]; V_.pose_dessin(I, D.tr(G, x, h/2-.03), y-.008)
    I.bloc((0, .1, h+.004), (.95, .55, .008), CU, .003, ton=nu(I, '#7c2224')); [I.bloc((x, y, h+.009), (.05, .05, .003), ME, .001, ton=C[OR]) for x in (-.45, .45) for y in (-.15, .35)]
def trone(I):
    """son fauteuil : trop haut, trop doré ; l'assise vers -y"""
    c = '#4d2a22'; [O.poutre_tordue(I, (s*.33, .28, 0), (s*.33, .34, 1.62), .08, .08, c, .5, 7, False) for s in (-1, 1)]; [I.poutre((s*.33, -.28, 0), (s*.33, -.28, .74), .075, .075, B, .016, ton=nu(I, c)) for s in (-1, 1)]; I.bloc((0, 0, .46), (.72, .66, .07), B, .018, ton=nu(I, c)); [I.bloc((s*.33, .0, .75), (.09, .68, .05), B, .02, ton=nu(I, c)) for s in (-1, 1)]; [I.boule((s*.33, -.35, .76), .05, B, 2, ton=C[OR]) for s in (-1, 1)]
    with I.dans(T((0, 0, .49))): O.coussin(I, .62, .58, .13, ROUGE)
    I.nappe(lambda a, b: ((a-.5)*.58, .27+.06*b-.05*math.sin(a*math.pi)*math.sin(b*math.pi)-.012*abs(math.sin(a*math.pi*3)*math.sin(b*math.pi*4)), .6+b*.88), 18, 20, TI, lambda a, b: nu(I, ROUGE, .92, 1.05)); I.bloc((0, .36, 1.05), (.6, .03, .95), B, .01, ton=nu(I, c)); n = 9; [I.bloc((-.36+.08*(i+.5), .34, 1.58+.13*math.sin((i+.5)/n*math.pi)), (.083, .06, .12+.16*math.sin((i+.5)/n*math.pi)), B, .012, ton=nu(I, c)) for i in range(n)]; V_.pose_dessin(I, D.tr(lanterne_dessin(), 0, 1.66, 0, .55), .3); [I.boule((s*.33, .34, 1.68), .05, ME, 2, ton=C[OR]) for s in (-1, 1)]
def lanterne_or(I):
    """la Lanterne d'Or sur son coussin, sous sa cloche de verre, sur une colonne"""
    I.tour([(.27, .001), (.27, .06), (.2, .1), (.16, .16), (.15, .82), (.2, .88), (.26, .93), (.26, .97), (.003, .972)], 14, P, ton=nu(I, 'creme', .85, 1))
    with I.dans(T((0, 0, .97))): O.coussin(I, .36, .36, .1, ROUGE); [I.boule((sx*.17, sy*.17, .05), (.02, .02, .03), TI, 1, ton=C[OR]) for sx in (-1, 1) for sy in (-1, 1)]
    with I.dans(T((0, 0, 1.055))):
        g = nu(I, OR, 1, 1.15); n = 6; I.tour([(.085, 0), (.095, .012), (.085, .03)], n, ME, ton=g, lisse=False); I.tour([(.066, .03), (.078, .17)], n, FE, ton=(.75, .5, .16), lisse=False); [I.tube([(math.cos(i/n*tau)*.075, math.sin(i/n*tau)*.075, .02), (math.cos(i/n*tau)*.088, math.sin(i/n*tau)*.088, .18)], .007, ME, g, 6) for i in range(n)]; I.tour([(.1, .175), (.1, .19), (.055, .23), (.03, .26), (.04, .275), (.01, .3)], n*2, ME, ton=g); I.tube([(math.cos(i/12*tau)*.032, 0, .33+math.sin(i/12*tau)*.032) for i in range(12)], .006, ME, g, 6, 0, True)
    I.tour([(.225, .975), (.225, 1.3), (.2, 1.42), (.12, 1.5), (.003, 1.53)], 22, VE, ton=C['verre']); I.boule((0, 0, 1.55), .02, ME, 1, ton=C[OR]); I.tour([(.225, 0), (.24, .005), (.24, .02), (.225, .025)], 22, ME, (0, 0, .97), ton=C[OR], anneau=True)
def maquette(I, l=2.5, p=2.0, h=.78):
    """le village en miniature, d'après le vrai plan : chaque maison est à sa place"""
    L = json.loads(subprocess.run(['node', 'hauteurs.js'], input='{"plan":1}', capture_output=True, text=True).stdout)['lieux']; xs, ys = [b['x'] for b in L], [b['y'] for b in L]; cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2; k = min((l-.42)/(max(xs)-min(xs)), (p-.42)/(max(ys)-min(ys))); from mathutils import noise as ns
    [I.poutre((sx*(l/2-.1), sy*(p/2-.1), .001), (sx*(l/2-.13), sy*(p/2-.13), h-.08), .12, .12, B, .025, ton=nu(I, '#4d2a22')) for sx in (-1, 1) for sy in (-1, 1)]; I.bloc((0, 0, h-.05), (l, p, .09), B, .02, ton=nu(I, '#5e3226')); [I.bloc((0, s*p/2, h+.02), (l+.05, .06, .1), B, .018, ton=nu(I, '#7a4a30')) for s in (-1, 1)]; [I.bloc((s*l/2, 0, h+.02), (.06, p, .1), B, .018, ton=nu(I, '#7a4a30')) for s in (-1, 1)]
    W, G = l-.06, p-.06; riv = lambda x: -.3*G+.1*G*math.sin(x*2.2/l*2); al = lambda x, y: .05+.05*ns.noise(Vector((x*1.6, y*1.6, 4)))+.05*max(0, y/G+.2); z = lambda x, y: h+al(x, y)-.055*math.exp(-((y-riv(x))/.05)**2)
    I.nappe(lambda a, b: ((a-.5)*W, (b-.5)*G, z((a-.5)*W, (b-.5)*G)), 46, 38, MA, lambda a, b: nu(I, '#7fa8b8', .95, 1.05) if abs((b-.5)*G-riv((a-.5)*W)) < .032 else nu(I, ('#7d9156', '#8b9b5e', '#6d8450')[int(ns.noise(Vector((a*7, b*7, 1)))*3+1.5) % 3], .92, 1.06))
    for i, b in enumerate(L):
        x, y = (b['x']-cx)*k, (b['y']-cy)*k; a, e, t = b['w']*k*.92, b['d']*k*.92, .035 if b['id'] not in ('eglise', 'mairie', 'moulin') else .055; r_ = ('#b8553a', '#c9a25a', '#8a5a40', '#a8462f')[i % 4]
        with I.dans(T((x, y, z(x, y)-.006)) @ R(math.radians(b['a']), 4, 'Z')):
            I.bloc((0, 0, t/2), (a, e, t), B, .003, ton=nu(I, ('#ead9b6', '#d8cdb8', '#e2c9a0')[i % 3])); I.ajoute([(-a*.55, -e*.58, t), (a*.55, -e*.58, t), (a*.55, e*.58, t), (-a*.55, e*.58, t), (-a*.55, 0, t+e*.55), (a*.55, 0, t+e*.55)], [[0, 1, 5, 4], [2, 3, 4, 5], [0, 4, 3], [1, 2, 5], [3, 2, 1, 0]], B, nu(I, r_, .9, 1.1)); 
            if b['id'] == 'eglise': I.bloc((0, -e*.42, .07), (.045, .045, .14), B, .003, ton=nu(I, 'creme', .8, .9)); I.tour([(.034, 0), (.002, .075)], 6, B, (0, -e*.42, .14), ton=nu(I, '#46587c'), lisse=False)
            if b['id'] in ('sage',): I.rond((-a*.7, 0, 0), (-a*.7, 0, .1), .022, .02, 9, B, ton=nu(I, '#cfc4b0')); I.tour([(.028, 0), (.002, .06)], 8, B, (-a*.7, 0, .1), ton=nu(I, '#46587c'), lisse=False)
            if b['id'] == 'moulin': I.rond((0, -e*.62, .03), (0, -e*.72, .03), .04, .04, 12, B, ton=nu(I, 'brun'))
    r = I.r; n = 0
    while n < 150:
        x, y = u(I, W*.48), u(I, G*.48)
        if any(abs(x-(b['x']-cx)*k) < .075 and abs(y-(b['y']-cy)*k) < .075 for b in L) or abs(y-riv(x)) < .05 or abs(x) < W*.33 and abs(y) < G*.3 and n % 5: n += .15; continue
        t = r.uniform(.03, .062); I.tour([(t*.42, 0), (t*.24, t*.7), (.001, t*1.5)], 6, MA, (x, y, z(x, y)), ton=nu(I, r.choice(('#4f7434', '#5f7f3a', '#6f9440', '#8a7a35'))), lisse=False) if n % 1 == 0 and r.random() < .6 else I.boule((x, y, z(x, y)+t*.4), t*.42, MA, 1, .2, ton=nu(I, r.choice(('#5f7f3a', '#6f9440', '#a87a2f')))); n = int(n)+1
    [I.rond((x, y, z(x, y)), (x+.01, y, z(x, y)+.09), .002, .002, 4, B, ton=C['creme']) or I.ajoute([(x+.01, y, z(x, y)+.09), (x+.045, y, z(x, y)+.078), (x+.01, y, z(x, y)+.066)], [[0, 1, 2]], TI, C[ROUGE]) for x, y in (((-.75-cx)*k+.05, (20.5-cy)*k), )]
def archives(I, l=2.2, h=2.45, p=.42):
    """le mur d'archives : des casiers tous de la même taille, étiquetés, rien qui dépasse ; un seul fermé à clé"""
    c = '#5e3226'; nx, nz = round(l/.27), 8; a, b = (l-.08)/nx, (h-.26)/nz; I.bloc((0, -.015, h/2), (l, .03, h), B, .006, ton=nu(I, c, .5, .6)); [I.bloc((-l/2+.02+(l-.04)*i/nx, -p/2, h/2), (.028, p, h), B, .008, ton=nu(I, c)) for i in range(nx+1)]; [I.bloc((0, -p/2, .12+b*j), (l, p, .028), B, .008, ton=nu(I, c)) for j in range(nz+1)]; I.bloc((0, -p/2-.02, h-.03), (l+.1, p+.1, .1), B, .02, ton=nu(I, '#7a4a30')); I.bloc((0, -p/2, .05), (l+.02, p+.02, .1), B, .014, ton=nu(I, '#7a4a30')); r = I.r
    for i in range(nx):
        for j in range(nz):
            x, z = -l/2+.04+a*(i+.5), .134+b*j; k = r.random()
            if j < 3 or (i, j) == (nx//2, 5): I.bloc((x, -p+.012, z+b/2-.014), (a-.036, .03, b-.04), B, .008, ton=nu(I, ROUGE if j >= 3 else '#7a4a30', .9, 1.1)); I.boule((x, -p-.012, z+b*.36), .013, ME, 1, ton=C[OR]); I.bloc((x, -p-.004, z+b*.62), (.09, .004, .035), PA, .001, ton=C['papier']); (I.boule((x+.04, -p-.012, z+b*.36), (.016, .01, .022), ME, 1, ton=nu(I, 'fer')) if j >= 3 else None)
            elif k < .5: [I.rond((x-a*.27+a*.18*q, -p+.05, z+.028+.05*w), (x-a*.27+a*.18*q, -.05, z+.028+.05*w), .023, .023, 9, PA, ton=nu(I, ('papier', 'parchemin', 'kraft')[(q+w) % 3], .9, 1)) for q in range(4) for w in range(2)]; [I.boule((x-a*.27+a*.18*q, -p+.048, z+.028), (.008, .004, .008), CI, 1, ton=C['rouge_']) for q in range(4)]
            elif k < .8: [I.bloc((x+u(I, .003), -p*.52, z+.012+.021*q), (a-.06, p*.8, .017), PA, .002, ton=nu(I, ('papier', 'parchemin')[q % 2], .88, 1)) for q in range(6)]; I.bloc((x, -p*.52, z+.07), (.02, p*.82, .128), TI, .002, ton=C['rouge_'])
            else: O_ = (a-.05)/4; [I.bloc((x-(a-.05)/2+O_*(q+.5), -p*.5, z+b*.42), (O_-.005, p*.72, b*.78), CU, .006, ton=nu(I, ('#7c2224', '#3a3560', '#4a5a3a', '#6a4526')[q % 4])) for q in range(4)]
def affiches(I, l=1.3, h=.95):
    """le tableau des avis : tout est droit, daté, tamponné"""
    [I.bloc((0, -.04, s*h/2), (l+.1, .06, .08), B, .018, ton=nu(I, '#4d2a22')) for s in (-1, 1)]; [I.bloc((s*l/2, -.04, 0), (.08, .06, h), B, .018, ton=nu(I, '#4d2a22')) for s in (-1, 1)]; I.bloc((0, -.015, 0), (l, .02, h), B, .002, ton=nu(I, '#8a5a3a')); I.bloc((0, -.045, h/2+.12), (l*.6, .05, .16), B, .02, ton=nu(I, ROUGE)); [I.bloc((-l*.22+l*.44*i/9, -.073, h/2+.12), (.028, .004, .05 if i % 3 else .065), MA, .001, ton=C[OR]) for i in range(10)]
    for i in range(4):
        for j in range(2):
            x, z = -l*.36+l*.72*i/3, h*.22-h*.45*j; I.bloc((x, -.028, z), (.24, .003, .34), PA, .001, ton=nu(I, ('papier', 'parchemin')[(i+j) % 2], .94, 1)); I.bloc((x, -.0305, z+.12), (.15, .002, .028), MA, .0004, ton=C['encre']); [I.bloc((x-.01*(q == 5)*2, -.0305, z+.07-.026*q), (.18-.05*(q % 4 == 3), .002, .007), MA, .0004, ton=nu(I, 'gris')) for q in range(7)]; I.boule((x+.07, -.031, z-.13), (.022, .004, .022), CI, 1, ton=C['rouge_']); [I.boule((x+s*.105, -.031, z+.155), (.007, .005, .007), ME, 1, ton=C[OR]) for s in (-1, 1)]
def urne(I): I.bloc((0, 0, .17), (.34, .26, .32), B, .016, ton=nu(I, '#5e3226')); I.bloc((0, 0, .345), (.38, .3, .04), B, .012, ton=nu(I, '#7a4a30')); I.bloc((0, 0, .367), (.2, .02, .004), MA, .001, ton=C['noir']); V_.pose_dessin(I, D.tr(lanterne_dessin(), 0, .18, 0, .5), -.136); [I.bloc((s*.14, 0, .17), (.03, .275, .33), ME, .004, ton=nu(I, 'fer')) for s in (-1, 1)]
def coffre_fort(I, l=.95, p=.6, h=.78):
    """son grand coffre bardé de fer ; « il déteste prêter ses papiers »"""
    I.bloc((0, -p/2, h/2), (l, p, h), B, .025, ton=nu(I, '#4a2a22')); [I.bloc((x, -p/2, h/2), (.07, p+.03, h+.02), ME, .008, ton=nu(I, 'fer', .7, .9)) for x in (-l*.36, 0, l*.36)]; [I.bloc((0, -p/2, z), (l+.03, p+.03, .06), ME, .008, ton=nu(I, 'fer', .7, .9)) for z in (.05, h*.62, h-.02)]; [I.boule((x, -p-.018, z), .012, ME, 1, ton=nu(I, 'fer')) for x in (-l*.36, 0, l*.36) for z in (.18, .3, h*.72, h*.84)]; I.bloc((0, -p-.03, h*.62), (.17, .05, .2), ME, .012, ton=nu(I, OR, .8, 1)); I.boule((0, -p-.058, h*.63), (.013, .006, .018), MA, 1, ton=C['noir']); [I.tour([(.05, 0), (.062, .01), (.05, .02)], 14, ME, (s*.27, -p-.03, h*.3), ton=nu(I, 'fer'), anneau=True) for s in ()]
def balais_alignes(I, n=6, l=1.5):
    """chez lui même les balais sont au garde-à-vous, du plus petit au plus grand"""
    [I.bloc((0, -.025, z), (l, .045, .09), B, .014, ton=nu(I, '#5e3226')) for z in (1.15, .55)]
    for i in range(n): x = -l*.42+l*.84*i/(n-1); L_ = 1.0+.08*i; D.balai_u(I, (x, -.12, .12), (x, -.12, .12+L_)); [I.tube([(x-.03, -.05, z), (x-.03, -.14, z), (x+.03, -.14, z), (x+.03, -.05, z)], .006, ME, nu(I, 'laiton'), 5) for z in (.58, )]
def oiseau(I, k=0, ch=1.0):
    """un petit oiseau perché ; la tête vers -y"""
    a, v, q, g = ((('#b8763f', '#d9a06a', '#4a3a36', '#8a8f96'), ('#c9a23a', '#ecd06a', '#5a5a3a', '#c9a23a'), ('#3f6a9a', '#e8d8b8', '#2f4a70', '#3f6a9a'), ('#a8402f', '#d98a6a', '#4a3a36', '#5a4a46'), ('#5a7a4a', '#c9c98a', '#3a5a3a', '#6f8f5a'), ('#6a5a7a', '#d8c8d8', '#4a3f5a', '#6a5a7a'), ('#d8d0c0', '#f0ead8', '#b8a890', '#d8d0c0')))[k % 7]; s = .055*ch
    I.boule((0, 0, s*1.25), (s*.92, s*1.25, s), TI, 3, .03, ton=nu(I, v)); I.boule((0, s*.15, s*1.5), (s*.86, s*1.15, s*.85), TI, 3, .03, ton=nu(I, a)); I.boule((0, -s*.95, s*2.25), (s*.66, s*.68, s*.64), TI, 3, ton=nu(I, a if k else '#c98a4a')); I.rond((0, -s*1.5, s*2.2), (0, -s*2.15, s*2.08), s*(.32 if k == 0 else .16), .001, 8, EM, ton=nu(I, 'souci' if k % 2 else '#cfc8b8')); [I.boule((e*s*.42, -s*1.32, s*2.4), s*.11, EM, 1, ton=C['noir']) for e in (-1, 1)]; [O.feuille(I, (e*s*.8, -s*.3, s*1.75), (e*.12, 1, -.18), s*2.2, s*1.0, q, TI, (e, 0, .3)) for e in (-1, 1)]; [O.feuille(I, (j*s*.2, s*1.0, s*1.35), (j*.12, 1, -.25), s*1.9, s*.55, g if j else q, TI) for j in (-1, 0, 1)]; [I.tube([(e*s*.3, 0, s*.4), (e*s*.3, -s*.05, 0)], s*.06, ME, C['souci'], 4) for e in (-1, 1)]
def cage(I, h=.62, r=.2, k=None, pendue=0):
    """une cage : jamais deux pareilles ; la porte est ouverte, les oiseaux vont et viennent"""
    q = O.unique(I, 'cage', plan=('ronde', 'carree', 'six'), toit=('dome', 'pagode', 'pointu', 'maison'), metal=('laiton', 'fer', 'miel', 'creme', 'cuivre', '#7a2a2a'), bas=('plateau', 'tiroir', 'pieds')); n = {'ronde':18, 'carree':4, 'six':6}[q['plan']]; m = B if q['metal'] in ('miel', 'creme', '#7a2a2a') else ME; c = nu(I, q['metal']); N = 24; o = T((0, 0, -pendue-h-.12)) if pendue else Matrix.Identity(4)
    def pt(i, z, k_=1): a = i/N*tau; rr = r*k_/max(1e-3, math.cos(((a+math.pi/n) % (tau/n))-math.pi/n))*math.cos(math.pi/n) if n < 10 else r*k_; return Vector((math.cos(a)*rr, math.sin(a)*rr, z))
    with I.dans(o):
        I.tour([(r*1.08, 0), (r*1.12, .015), (r*1.06, .05)], n if n > 4 else 4, B, ton=nu(I, 'sombre'), ang=0, lisse=n > 6); hz = h*.6; T_ = {'dome':[(1, hz), (.93, hz+h*.16), (.66, hz+h*.3), (.1, hz+h*.38)], 'pagode':[(1, hz), (.62, hz+h*.1), (.5, hz+h*.24), (.08, hz+h*.38)], 'pointu':[(1, hz), (.55, hz+h*.2), (.06, hz+h*.4)], 'maison':[(1, hz), (.75, hz+h*.17), (.1, hz+h*.32)]}[q['toit']]
        for i in range(N): I.tube([pt(i, .04)]+[pt(i, z, k_) for k_, z in T_], .0036, m, c, 4) if not (N*.7 < i < N*.8) else None
        [I.tube([pt(i, z, k_) for i in range(N)], .0055, m, c, 5, 0, True) for z, k_ in ((hz*.55, 1), (hz, 1), (T_[1][1], T_[1][0]))]; I.tube([(math.cos(i/12*tau)*.03, 0, T_[-1][1]+.03+math.sin(i/12*tau)*.03) for i in range(12)], .005, ME, C['laiton'], 5, 0, True); I.rond((-r*.85, 0, h*.26), (r*.85, 0, h*.26), .008, .008, 7, B, ton=nu(I, 'miel'))
        for j in range(I.r.randint(1, 2)): 
            with I.dans(T(((j-.5)*r*.7, 0, h*.26+.006)) @ R(u(I, .7), 4, 'Z')): oiseau(I, (k or 0)+j*3+I.r.randint(0, 6), .72)
        I.tour([(.03, 0), (.035, .02), (.028, .02)], 10, EM, (r*.5, r*.3, .05), ton=nu(I, 'embleu'))
    if pendue: O.chaine(I, (0, 0, 0), (0, 0, -pendue-.02), .011)
def buste(I, k=0):
    """le buste d'un ancien maire, en plâtre peint, sur sa colonne ; le nez ne trompe pas"""
    I.tour([(.2, .001), (.2, .07), (.15, .11), (.13, .2), (.125, .86), (.16, .92), (.19, .96), (.19, 1.0), (.003, 1.002)], (4, 8, 6, 14)[k % 4], P, ton=nu(I, ('#cfc4b0', '#8a5a4a', '#b8b0a4', '#7a6a72')[k % 4], .85, 1), ang=math.pi/4, lisse=False); c = ('creme', '#d8cdb8', '#c9b08a', '#b8b8b4')[k % 4]; t = nu(I, c, .95, 1.03)
    I.boule((0, .0, 1.1), (.19, .11, .13), P, 3, .02, ton=t); I.rond((0, 0, 1.15), (0, -.01, 1.3), .062, .058, 12, P, ton=t); I.boule((0, -.015, 1.38), (.096, .11, .125), P, 3, .02, ton=t); I.ajoute([(-.014, -.11, 1.41), (.014, -.11, 1.41), (.024, -.12, 1.35), (-.024, -.12, 1.35), (0, -.185, 1.35)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], P, t); [I.boule((s*.038, -.108, 1.405), (.015, .008, .009), P, 1, ton=nu(I, c, .6, .7)) for s in (-1, 1)]; I.tube([(-.03, -.112, 1.305), (0, -.12, 1.3), (.03, -.112, 1.305)], .006, P, nu(I, c, .6, .7), 5, 2)
    if k % 4 == 0: [I.boule((s*.095, .0, 1.36), (.03, .05, .075), P, 2, .2, ton=t) for s in (-1, 1)]
    elif k % 4 == 1: [I.boule((math.cos(a)*.1, .02+math.sin(a)*.09, 1.46), .04, P, 1, .2, ton=t) for a in [i/9*tau for i in range(9)]]; [I.boule((s*.025, -.122, 1.322), (.03, .012, .012), P, 1, ton=t) for s in (-1, 1)]
    elif k % 4 == 2: I.tour([(.17, 0), (.175, .01), (.1, .02), (.09, .09), (.003, .1)], 16, P, (0, 0, 1.45), ton=t); I.boule((0, -.07, 1.28), (.07, .06, .07), P, 2, .1, ton=t)
    else: I.boule((0, .03, 1.44), (.105, .1, .09), P, 2, .12, ton=t); I.boule((0, .08, 1.52), .045, P, 2, ton=t)
def porte_drapeaux(I):
    I.tour([(.2, .001), (.21, .02), (.16, .06), (.17, .4), (.2, .44), (.17, .44), (.15, .1)], 8, B, ton=nu(I, '#5e3226'), lisse=False)
    for i, (c, c2) in enumerate(((ROUGE, OR), (NUIT, 'creme'), ('#4a6a5a', OR), ('#7a4a26', 'creme'))): a = i*tau/4+.5; p, e = Vector((math.cos(a)*.07, math.sin(a)*.07, .08)), Vector((math.cos(a)*.34, math.sin(a)*.34, 2.05)); I.tube([p, e], .013, B, nu(I, 'miel'), 7); I.boule(e+Vector((0, 0, .04)), (.022, .022, .045), ME, 2, ton=C[OR]); ph = u(I, 4); I.nappe(lambda s, t, a=a: e+Vector((math.cos(a+.9)*s*.1*(1+.6*t)+.03*math.sin(t*6+ph), math.sin(a+.9)*s*.1*(1+.6*t)+.03*math.cos(t*5+ph), -.06-t*.85-.12*s)), 6, 14, TI, lambda s, t: C[c2] if s > .8 or int(t*14) in (3, 4) else C[c])
NIDS = [('#ead9b6', '#b8553a'), ('#a8563c', '#5a4030'), ('#8d9c6b', '#c9a25a'), ('#6f92a0', '#8a4a3a'), ('#d8cdb8', '#46587c'), ('#c98a5a', '#5f6c52'), ('#9585b0', '#6a4a30'), ('#cfc4b0', '#a8462f')]
def nichoir(I, k=0, s=1.0):
    """un nichoir en forme de maison du village ; il les fait lui-même, un par habitant"""
    m, t = NIDS[k % 8]; a, e, h = .16*s, .15*s, (.17+.02*(k % 3))*s; I.bloc((0, 0, h/2), (a, e, h), B, .008, ton=nu(I, m)); f = .12*s; [I.ajoute([(q*0, -e*.72, h+f), (q*0, e*.72, h+f), (q*a*.72, e*.72, h-.02*s), (q*a*.72, -e*.72, h-.02*s), (q*0, -e*.72, h+f-.018), (q*0, e*.72, h+f-.018), (q*a*.72, e*.72, h-.02*s-.018), (q*a*.72, -e*.72, h-.02*s-.018)], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 3, 7, 4], [1, 5, 6, 2], [2, 6, 7, 3]], B, nu(I, t, .85, 1.1)) for q in (-1, 1)]; I.ajoute([(-a/2, -e/2, h), (a/2, -e/2, h), (0, -e/2, h+f*.8), (-a/2, e/2, h), (a/2, e/2, h), (0, e/2, h+f*.8)], [[0, 1, 2], [3, 5, 4]], B, nu(I, m, .9, 1)); I.boule((0, -e/2-.001, h*.62), (.026*s, .004, .026*s), MA, 2, ton=C['noir']); I.rond((0, -e/2, h*.38), (0, -e/2-.05*s, h*.38), .006*s, .006*s, 6, B, ton=nu(I, 'miel')); [I.bloc((x*a*.36, -e/2-.004, h*.3), (.028*s, .006, .04*s), B, .002, ton=nu(I, t)) for x in (-1, 1)] if k % 2 else I.bloc((a*.3, 0, h+f*.7), (.035*s, .035*s, .09*s), P, .004, ton=nu(I, 'pierre'))
def arbre_a_nichoirs(I, n=6):
    """un tronc coupé, ses branches, et une maison d'oiseau au bout de chacune"""
    O.poutre_tordue(I, (0, 0, 0), (.04, 0, 1.75), .15, .15, 'chene', 1.6); I.tour([(.32, .001), (.34, .04), (.2, .1), (.08, .16)], 14, B, ton=nu(I, 'brun'))
    for i in range(n): a = i*2.2; z = .72+.2*i; e = Vector((math.cos(a)*.36, math.sin(a)*.36, z+.12)); I.tube([(0, 0, z-.05), (math.cos(a)*.2, math.sin(a)*.2, z), e], [.045, .034, .026], B, nu(I, 'chene'), 8, 2); I.T, sv = I.T @ T(e) @ R(a+math.pi/2, 4, 'Z'), I.T; nichoir(I, i, 1.05); (I.T, sv)[0]; I.T = sv
def etabli_nichoirs(I, l=1.7, p=.65, h=.8):
    """la table où il fabrique ses nichoirs : des planchettes, un petit marteau, de la peinture, trois maisons en cours"""
    O.planche(I, -l/2, l/2, -p/2, p/2, h, .05, 'chene', 3); [I.poutre((sx*(l/2-.08), sy*(p/2-.07), 0), (sx*(l/2-.08), sy*(p/2-.07), h-.05), .08, .08, B, .016, ton=nu(I, 'sombre')) for sx in (-1, 1) for sy in (-1, 1)]; I.bloc((0, 0, .2), (l-.14, p-.12, .03), B, .01, ton=nu(I, 'sombre'))
    for x, k, s in ((-.62, 2, 1.15), (-.25, 5, 1.0), (.62, 7, 1.2)): I.T, sv = I.T @ T((x, .1, h+.003)) @ R(u(I, .3), 4, 'Z'), I.T; nichoir(I, k, s); I.T = sv
    [I.bloc((.18+u(I, .02), -.05+u(I, .02), h+.012+.016*i), (.26, .13, .013), B, .003, (0, 0, u(I, .15)), ton=nu(I, ('miel', 'clair')[i % 2])) for i in range(5)]; I.T, sv = I.T @ T((-.1, -.2, h+.003)) @ R(1.2, 4, 'Z'), I.T; O.marteau(I, .24, .04); I.T = sv
    for x, c in ((.4, ROUGE), (.48, '#6f92a0'), (.4, OR)): I.T, sv = I.T @ T((x, -.2 if c != OR else -.1, h+.003)), I.T; O.bol(I, .035, .035, 'creme', None, c); I.T = sv
    [I.bloc((x, 0, .235+.03*j), (.4, .3, .026), B, .004, ton=nu(I, 'miel', .8, 1.1)) for x in (-.5, .05) for j in range(4)]; I.T, sv = I.T @ T((.55, 0, .22)), I.T; O.panier(I, .15, .18, False, 'miel'); I.T = sv
def perchoir(I, h=1.45, n=4):
    """un perchoir en T, doré, avec ses habitués"""
    I.tour([(.2, .001), (.21, .02), (.06, .05), (.022, .09), (.022, h)], 14, ME, ton=nu(I, OR, .8, 1)); I.tube([(-.42, 0, h-.02), (0, 0, h), (.42, 0, h-.02)], .018, B, nu(I, 'miel'), 8, 3)
    for i in range(n): I.T, sv = I.T @ T((-.33+.66*i/(n-1), 0, h+.012-.02*abs(-1+2*i/(n-1)))) @ R(u(I, .6), 4, 'Z'), I.T; oiseau(I, i*2+1, .95); I.T = sv
def echarpe_sur_mannequin(I):
    """son écharpe de maire, sur un buste de couturière, prête pour demain"""
    I.tour([(.2, .001), (.2, .03), (.04, .06), (.025, .1), (.025, .82)], 14, B, ton=nu(I, 'sombre')); I.tour([(.13, .8), (.19, .9), (.2, 1.0), (.155, 1.14), (.2, 1.32), (.2, 1.42), (.1, 1.5), (.05, 1.53), (.05, 1.58), (.003, 1.6)], 20, TI, ton=nu(I, 'lin_', .85, 1)); q = [(math.cos(a)*.205*(1 if abs(math.sin(a)) < .8 else .98), math.sin(a)*.205, 1.18-.24*math.cos(a)) for a in [i/20*tau for i in range(20)]]; [I.tube([(x*k_, y*k_, z+dz) for x, y, z in q], .021, TI, C[c], 6, 0, True) for dz, c, k_ in ((-.04, OR, 1.0), (0, ROUGE, 1.02), (.04, OR, 1.0))]; I.boule((-.17, -.12, .98), (.05, .03, .05), ME, 2, ton=C[OR])
