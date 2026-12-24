"""Ambroise, le cirier. Lent, doux, rond comme un pot de miel. Il parle à ses abeilles et leur demande la permission avant de prendre la cire.
Sa passion : sculpter la cire. En haut, il refait tout le village en miniature, maison par maison, habitant par habitant."""
from vie import *
import objets3 as O3
from betes import abeille
MIEL, CIRE, VERT, NOYER, LAIT = '#d99a3a', '#efd9a0', '#6f8a6a', '#6a4a33', '#f1e6cc'
TEINTES = ('#efe2bd', '#d98a3c', '#8f5a44', '#5f7f8c', '#7a9a6a', '#8f5f7a', '#e8c25a')
def cierge(I, h=.3, r=.022, c=CIRE, flamme=False):
    I.tour([(r*.95, 0), (r, h*.3), (r*.97, h), (.002, h+r*.4)], 11, CI, ton=nu(I, c, .94, 1.05)); [I.tube([(math.cos(a)*r, math.sin(a)*r, h*.98), (math.cos(a)*r*1.12, math.sin(a)*r*1.12, h*I.r.uniform(.45, .8))], .0055, CI, nu(I, c), 5, 1) for a in (I.r.uniform(0, 6), I.r.uniform(0, 6))]; I.tube([(0, 0, h), (.003, 0, h+.028)], .002, MA, C['noir'], 4); O.flamme(I, (0, 0, h+.028)) if flamme else None
def baguette(I, l=.8, n=8, h=.3, c=CIRE):
    """une baguette de chandelles qui sèchent, deux par deux par leur mèche"""
    I.rond((-l/2, 0, 0), (l/2, 0, 0), .009, .009, 7, B, ton=nu(I, 'miel')); [I.tour([(.004, -h-.05), (.017, -h-.03), (.018, -.12), (.009, -.06), (.002, -.05)], 9, CI, (-l/2+l/n*(i+.5), 0, 0), ton=nu(I, c, .93, 1.05)) or I.tube([(-l/2+l/n*(i+.5), 0, -.055), (-l/2+l/n*(i+.5), 0, .008)], .002, TI, C['creme'], 3) for i in range(n)]
def sechoir(I, l=1.5, h=2.05, p=.7):
    """le séchoir : un cadre haut, quatre rangs de baguettes, toutes les couleurs"""
    [I.poutre((sx*l/2, sy*p/2, 0), (sx*l/2, sy*p*.42, h), .065, .065, B, .015, ton=nu(I, 'chene')) for sx in (-1, 1) for sy in (-1, 1)]; [I.poutre((sx*l/2, -p/2, z), (sx*l/2, p/2, z), .05, .05, B, .012, ton=nu(I, 'chene')) for sx in (-1, 1) for z in (.2, .72, 1.3, 1.88)]; [I.poutre((-l/2, sy*p*.45, .2), (l/2, sy*p*.45, .2), .05, .05, B, .012, ton=nu(I, 'chene')) for sy in (-1, 1)]
    for j, z in enumerate((.75, 1.33, 1.91)): [pose(I, baguette, 0, -p/2+p*(i+.5)/4, z, l, 10, (.34, .4, .3)[j], TEINTES[(i+j*2) % 7]) for i in range(4)]
def cuve_cire(I, r=.42, h=.78):
    """la cuve : un foyer de briques, le chaudron de cuivre, la cire fondue qui déborde, la roue à tremper au-dessus"""
    n = 11
    for j in range(5):
        for k in range(n):
            a = (k+(j % 2)*.5)/n*tau; ec = abs(((a+math.pi/2+math.pi) % tau)-math.pi)
            if j < 3 and ec < .42: continue
            I.bloc((math.cos(a)*r, math.sin(a)*r, .06+.116*j), (.13, 2*r*math.sin(math.pi/n)*.97, .108), MA, .018, (0, 0, a), ton=nu(I, ('#a5553c', '#b9694a', '#96503c')[I.r.randint(0, 2)]))
    with I.dans(T((0, -r*.55, .02))): O.feu(I, .3, .3, 6) if hasattr(O, 'feu') else None
    I.tour([(r*.7, .5), (r*.98, .62), (r*1.04, h), (r*1.12, h+.02), (r*1.1, h+.05), (r*.96, h+.03), (r*.9, h-.08)], 28, ME, ton=nu(I, 'cuivre')); I.tour([(r*.95, h-.05), (.003, h-.04)], 28, CI, ton=C[MIEL]); [I.tube([(math.cos(a)*r*1.0, math.sin(a)*r*1.0, h+.045), (math.cos(a)*r*1.13, math.sin(a)*r*1.13, h+.03), (math.cos(a)*r*1.09, math.sin(a)*r*1.09, h-I.r.uniform(.1, .26))], [.016, .015, .012], CI, C[MIEL], 7, 1) for a in (.4, 1.0, 2.6, 4.0, 5.2, 5.6)]
def roue_a_tremper(I, h=2.2, l=.95):
    """la roue : elle porte six baguettes de chandelles et les fait passer l'une après l'autre dans la cire"""
    I.poutre((0, 0, 0), (0, 0, h), .1, .1, B, .02, ton=nu(I, 'sombre')); [I.poutre((math.cos(a)*.4, math.sin(a)*.4, .02), (0, 0, .32), .06, .06, B, .015, ton=nu(I, 'sombre')) for a in (.8, 2.4, 3.9, 5.5)]; I.boule((0, 0, h+.02), .07, B, 2, ton=nu(I, 'miel'))
    for i in range(6): a = i/6*tau+.3; x, y = math.cos(a), math.sin(a); I.poutre((0, 0, h-.12), (x*l, y*l, h-.12), .05, .045, B, .012, ton=nu(I, 'chene')); I.tube([(x*l, y*l, h-.12), (x*l, y*l, h-.4)], .005, TI, nu(I, 'lin_'), 4); pose(I, baguette, x*l, y*l, h-.4, .42, 5, .32, TEINTES[i], rz=a+math.pi/2)
def ruche(I, r=.24, h=.5, pied=True, c='jaune'):
    """une ruche de paille tressée, sa petite porte, trois abeilles devant"""
    z0 = .34 if pied else 0
    if pied: I.bloc((0, 0, z0-.02), (r*2.3, r*2.3, .04), B, .012, ton=nu(I, 'clair')); [I.poutre((sx*r*.9, sy*r*.9, 0), (sx*r*.8, sy*r*.8, z0-.03), .05, .05, B, .012, ton=nu(I, 'clair')) for sx in (-1, 1) for sy in (-1, 1)]
    n = 11; [I.tube([(math.cos(a)*R_, math.sin(a)*R_, z0+.025+h*j/n) for a in [i/22*tau for i in range(22)]], h/n*.6, OS, nu(I, c, .86, 1.05), 7, 0, True) for j in range(n) for R_ in (r*math.sqrt(max(.02, 1-(j/n)**2.3)),)]; I.boule((0, 0, z0+h+.02), .035, OS, 1, ton=nu(I, 'racine')); I.rond((0, -r*.96, z0+.07), (0, -r*1.13, z0+.065), .04, .037, 12, MA, ton=C['noir'])
    for dx, dy, dz in ((.09, -.33, .16), (-.12, -.3, .26), (.02, -.38, .05)): I.boule((dx, dy, z0+dz), .001, MA, 1); pose(I, abeille, dx, dy, z0+dz, 1.5, rz=u(I, 2))
def rayon_miel(I, l=.4, h=.28):
    """un cadre de ruche plein de miel"""
    [I.bloc((s*l/2, 0, h/2), (.025, .035, h), B, .005, ton=nu(I, 'clair')) for s in (-1, 1)]; [I.bloc((0, 0, z), (l+(.09 if z > .1 else 0), .035, .025), B, .005, ton=nu(I, 'clair')) for z in (0, h)]; I.bloc((0, 0, h/2), (l-.02, .016, h-.02), CI, .002, ton=C['#b5742a'])
    for i in range(14):
        for j in range(9): x, z = -l/2+.026+.0265*(i+(j % 2)*.5), .03+.0265*j; (x < l/2-.02 and z < h-.02) and [I.rond((x, s*.009, z), (x, s*.013, z), .0135, .0105, 6, CI, ton=nu(I, MIEL if ns(i*.3, j*.3) > -.05 else CIRE, .9, 1.1)) for s in (-1, 1)]
def pot_miel(I, r=.06, h=.12, c='#d08a2a'): I.tour([(r*.72, .001), (r*.95, h*.2), (r, h*.5), (r*.86, h*.82), (r*.9, h*.9)], 14, EM, ton=nu(I, I.r.choice(('#b89a6a', '#a87a50', '#cdb98e', '#8f6a48')))); I.tour([(r*1.02, h*.84), (r*.95, h*.96), (r*.5, h*1.03), (.003, h*1.04)], 13, TI, ton=nu(I, I.r.choice(('#cdbd9a', '#b8a684', '#a89270'))), irr=.05); I.tube([(math.cos(a/8*6.283)*r*.96, math.sin(a/8*6.283)*r*.96, h*.86) for a in range(8)], .004, TI, C['lin_'], 4, 0, True)
def pain_cire(I, k=0): I.tour([(.085, .001), (.09, .008), (.078, .06), (.003, .062)], 18, CI, ton=nu(I, TEINTES[k % 7] if k else MIEL)); V_.pose_dessin(I, D.fleur(.04, CIRE, MIEL, 6), 0, T((0, 0, .064)) @ R(-math.pi/2, 4, 'X')) if k % 2 == 0 else None
def moule_chandelles(I, nx=4): I.bloc((0, 0, .26), (.09*nx+.03, .16, .03), ME, .006, ton=nu(I, 'fer')); [I.rond((-.045*(nx-1)+.09*i, y, .02), (-.045*(nx-1)+.09*i, y, .26), .02, .024, 10, ME, ton=nu(I, 'fer', .9, 1.2)) for i in range(nx) for y in (-.04, .04)]; I.bloc((0, 0, .012), (.09*nx+.05, .18, .022), ME, .006, ton=nu(I, 'fer'))
def comptoir_cirier(I, l=1.9, p=.6, h=.96):
    I.bloc((0, 0, h/2), (l-.08, p-.1, h-.06), B, .015, ton=nu(I, VERT)); [I.bloc(((i-1)*(l-.1)/3, -p/2+.04, h/2), ((l-.1)/3-.06, .02, h-.26), B, .012, ton=nu(I, VERT, 1.1, 1.2)) for i in range(3)]; V_.pose_dessin(I, sum((D.tr(sum((D.tr([([(math.cos(a)*.05, math.sin(a)*.05) for a in [math.pi/6+k*math.pi/3 for k in range(6)]], (MIEL, CIRE, '#c77f2e')[(q_+w_) % 3])], (q_-1)*.092+(w_ % 2)*.046, (w_-1)*.08) for q_ in range(3) for w_ in range(3)), []), (i-1)*(l-.1)/3-.02, h/2) for i in range(3)), []), -p/2+.012); I.bloc((0, 0, h-.03), (l, p, .06), B, .018, ton=nu(I, 'miel'))
def mur_de_cierges(I, l=2.0, h=2.3, p=.3, nx=5, nz=6):
    """le mur de cierges : les bougies rangées par couleur, de la plus claire à la plus sombre, par taille de bas en haut"""
    c = '#4a3040'; I.bloc((0, -.012, h/2), (l, .022, h), B, .004, ton=C['#2f2228']); w = l/nx; [I.bloc((-l/2+w*i, -p/2, h/2), (.04, p, h), B, .01, ton=nu(I, c)) for i in range(nx+1)]; hz = (h-.45)/nz; Z = [.36+hz*j for j in range(nz)]; [I.bloc((0, -p/2, z-.012), (l, p, .026), B, .007, ton=nu(I, c, 1.1, 1.3)) for z in Z+[h-.09]]; I.bloc((0, -p/2-.01, h-.02), (l+.1, p+.08, .08), B, .018, ton=nu(I, MIEL)); I.bloc((0, -p/2-.02, .17), (l, p+.02, .34), B, .012, ton=nu(I, c)); [I.bloc((-l/2+w*(i+.5), -p-.03, .18), (w-.07, .02, .24), B, .008, ton=nu(I, c, 1.2, 1.4)) or I.boule((-l/2+w*(i+.5), -p-.045, .18), .014, ME, 1, ton=C['laiton']) for i in range(nx)]
    for i in range(nx):
        for j, z in enumerate(Z):
            q = TEINTES[(0, 6, 1, 2, 5, 3, 4)[(i+j//2) % 7]]; x = -l/2+w*(i+.5); t = (i+j) % 4
            if t == 0: [pose(I, cierge, x+(k-2.5)*(w-.1)/6, -p*(.4+.25*(k % 2)), z+.002, hz*.62, .021, q) for k in range(6)]
            if t == 1: [pose(I, cierge, x+(k-1.5)*(w-.1)/4, -p*.6, z+.002, hz*(.35+.1*k), .036, q) for k in range(4)]
            if t == 2: [I.tube([(x-(w-.12)/2, -p*(.35+.12*(k % 3)), z+.02+.034*(k//3)), (x+(w-.12)/2, -p*(.35+.12*(k % 3)), z+.02+.034*(k//3))], .0165, CI, nu(I, q, .92, 1.06), 8) for k in range(9)]; [I.tube([(x+s*w*.2, -p*.25, z+.12), (x+s*w*.2, -p*.7, z+.12), (x+s*w*.2, -p*.72, z+.01)], .005, TI, C['rouge_'], 5) for s in (-1, 1)]
            if t == 3: [I.boule((x+(k-1)*(w-.1)/3, -p*.6, z+.05), .048, CI, 2, ton=nu(I, q)) or I.tube([(x+(k-1)*(w-.1)/3, -p*.6, z+.095), (x+(k-1)*(w-.1)/3, -p*.6, z+.12)], .002, MA, C['noir'], 3) for k in range(3)]
def etal_lanternes(I, h=1.8):
    """l'arbre à lanternes : un tronc, des branches de fer, une lanterne différente à chaque bout"""
    I.tour([(.36, 0), (.38, .05), (.12, .09)], 18, B, ton=nu(I, 'chene')); I.tube([(0, 0, .06), (.02, .01, h*.5), (0, 0, h)], [.06, .05, .035], B, nu(I, 'gris'), 11, 3)
    for i in range(8): a = i*2.4; z = .75+.15*i; L = .42-.02*i; x, y = math.cos(a)*L, math.sin(a)*L; I.tube([(0, 0, z-.05), (x*.6, y*.6, z+.03), (x, y, z), (x, y, z-.03)], .011, ME, nu(I, 'fer'), 6, 3); pose(I, O.lanterne, x, y, z-.02, (.2, .24, .17)[i % 3], (.06, .075, .05)[i % 3], .02)
    I.boule((0, 0, h+.02), .05, ME, 2, ton=C['laiton'])
def gradins_cire(I, l=1.65, kk=0, h=1.0, p=.58, n=3):
    """l'étal : les pots de miel devant, les savons de cire au milieu, les bougeoirs et les cierges peints derrière"""
    [I.poutre((s*(l/2-.05), y, 0), (s*(l/2-.05), y, h*.42), .055, .055, B, .014, ton=nu(I, NOYER)) for s in (-1, 1) for y in (-.05, -p+.06)]; hz = [h*.45+(h*.55)*j/(n-1) for j in range(n)]; pz = p/n
    for j in range(n):
        y = -p+pz*(j+.5); I.bloc((0, y, hz[j]-.02), (l, pz, .035), B, .008, ton=nu(I, 'miel')); I.bloc((0, y-pz/2+.008, hz[j]-.11), (l-.04, .016, .16), B, .005, ton=nu(I, VERT)); m = int((l-.1)/(.15, .2, .13)[j])
        for i in range(m):
            x = -l/2+.1+i*(l-.2)/(m-1)
            if j == 0: pose(I, pot_miel, x, y, hz[j]+.002, .055+.008*((i+kk) % 2), .1+.03*((i*2+kk) % 3), ('#d08a2a', '#e0a93a', '#a9642a', '#c97a24')[(i+kk) % 4])
            if j == 1: pose(I, pain_cire, x, y, hz[j]+.002, i+kk, rz=u(I, 1)); pose(I, pain_cire, x, y, hz[j]+.066, i+kk+1, rz=u(I, 1)) if i % 2 else None
            if j == 2: I.tour([(.035, 0), (.045, .01), (.012, .02), (.012, .045), (.028, .055), (.02, .06)], 12, ME, (x, y, hz[j]+.002), ton=nu(I, ('laiton', 'cuivre', 'fer')[i % 3])); pose(I, cierge, x, y, hz[j]+.05, .14+.05*((i+kk) % 3), .017, TEINTES[(i+kk) % 7], i % 3 == 0)
def tas_pains(I):
    """les pains de cire de l'année, en pyramide sur leur caisse"""
    I.bloc((0, 0, .14), (.55, .55, .28), B, .02, ton=nu(I, 'clair')); [pose(I, pain_cire, (x-(2-z)/2)*.18, (y-(2-z)/2)*.18, .282+.063*z, (x+y*2+z*3) % 7, rz=u(I, 1)) for z in range(3) for x in range(3-z) for y in range(3-z)]
def chandelier_couronne(I, r=.5, n=10):
    """la couronne du plafond : une roue de charrette, dix chandelles de couleur"""
    I.tube([(math.cos(a)*r, math.sin(a)*r, -.62) for a in [i/26*tau for i in range(26)]], .03, B, nu(I, 'chene'), 9, 0, True); [I.poutre((0, 0, -.62), (math.cos(a)*r, math.sin(a)*r, -.62), .035, .035, B, .01, ton=nu(I, 'chene')) for a in [i/5*tau for i in range(5)]]; I.boule((0, 0, -.62), .06, B, 2, ton=nu(I, 'miel')); [I.tube([(math.cos(a)*r, math.sin(a)*r, -.6), (0, 0, 0)], .006, ME, nu(I, 'fer'), 5) for a in (.3, 2.4, 4.5)]
    for i in range(n): a = i/n*tau+.15; I.tour([(.03, 0), (.045, .012), (.003, .01)], 12, ME, (math.cos(a)*r, math.sin(a)*r, -.59), ton=nu(I, 'laiton')); pose(I, cierge, math.cos(a)*r, math.sin(a)*r, -.58, I.r.uniform(.09, .16), .02, TEINTES[i % 7], True)
def maison_cire(I, k=0):
    """une maison du village en cire, haute comme la main : jamais la même"""
    r = I.r; w, d, h = r.uniform(.1, .15), r.uniform(.1, .13), r.uniform(.08, .13); c = nu(I, (CIRE, '#e9cfa0', '#d9c9b4', '#e2b98a', '#dcd3b4')[k % 5]); t = nu(I, ('#a9583a', '#8a6a44', '#c08a3c', '#7a5a4a', '#6f7f84')[(k*3) % 5]); I.bloc((0, 0, h/2), (w, d, h), CI, .01, ton=c); e = d*.75; I.ajoute([(-w*.6, -d*.66, h-.006), (w*.6, -d*.66, h-.006), (w*.6, d*.66, h-.006), (-w*.6, d*.66, h-.006), (-w*.58, 0, h+e), (w*.58, 0, h+e)], [[0, 1, 5, 4], [2, 3, 4, 5], [0, 4, 3], [1, 2, 5], [3, 2, 1, 0]], CI, t); I.bloc((w*.22, d*.2, h+e*.75), (.022, .022, .09), CI, .004, ton=nu(I, '#a8988a')) if k % 3 else None; I.bloc((-w*.15, -d/2-.003, .025), (.028, .008, .05), CI, .003, ton=nu(I, '#6a4226')); [I.bloc((x*w, -d/2-.003, h*.62), (.02, .006, .022), CI, .002, ton=C['#e8b34a']) for x in (-.28, .25)]
    if k == 7: I.bloc((w*.3, 0, h+.08), (.05, .05, .2), CI, .006, ton=c); I.tour([(.045, 0), (.0, .09)], 4, CI, (w*.3, 0, h+.18), ton=t)
def bonhomme(I, k=0, h=.075): c = nu(I, ('#8f5a44', '#5f7f8c', '#7a9a6a', '#d98a3c', '#8f5f7a', '#5a4a3a')[k % 6]); I.tour([(h*.26, 0), (h*.2, h*.35), (h*.1, h*.62), (.002, h*.66)], 10, CI, ton=c); I.boule((0, 0, h*.8), h*.17, CI, 2, ton=nu(I, '#ecc9a0')); I.boule((0, h*.03, h*.86), (h*.18, h*.17, h*.13), CI, 1, ton=nu(I, ('#6a4226', '#d9b46a', '#3a302a', '#b9b4aa')[k % 4])); [I.tube([(s*h*.12, 0, h*.55), (s*h*.27, -h*.06, h*.34)], h*.05, CI, c, 6) for s in (-1, 1)]
def village_cire(I, l=2.0, p=1.15):
    """LE VILLAGE EN CIRE : la colline, la place, l'église, trente maisons, les habitants, la rivière"""
    H_ = lambda x, y: .05+.09*math.exp(-((x-.3)**2+(y-.2)**2)*3)+.02*ns(x*3, y*3); I.nappe(lambda a, b: ((a-.5)*l, (b-.5)*p, H_((a-.5)*l, (b-.5)*p) if .01 < a < .99 and .01 < b < .99 else .0), 44, 28, CI, lambda a, b: C['#7fa0a8'] if abs((b-.5)*p-.2*math.sin((a-.5)*l*2.6)+.3) < .04 else C['#cbb489'] if math.hypot((a-.5)*l-.1, (b-.5)*p-.02) < .15 or abs(math.hypot((a-.5)*l-.1, (b-.5)*p-.02)-.38) < .035 else mel('#8fa86a', '#a9ba7c', .5+ns(a*7, b*7)))
    n = 0
    for R_, m in ((.26, 7), (.5, 12), (.76, 15)):
        for i in range(m):
            a = i/m*tau+R_*3; x, y = .1+math.cos(a)*R_*1.15, .02+math.sin(a)*R_*.68
            if abs(x) > l/2-.09 or abs(y) > p/2-.08 or abs(y-.2*math.sin(x*2.6)+.3) < .09: continue
            pose(I, maison_cire, x, y, H_(x, y)-.006, n if n != 7 else 8, rz=a+math.pi/2+u(I, .3)); n += 1
    pose(I, maison_cire, .12, .1, H_(.12, .1), 7, rz=.2); [pose(I, bonhomme, .1+u(I, .13), .0+u(I, .08), H_(.1, 0)+.002, k, .05, rz=u(I, 3)) for k in range(8)]
    for _ in range(34):
        x, y = u(I, l/2-.05), u(I, p/2-.05)
        if math.hypot(x-.1, (y-.02)*1.6) > .8 and abs(y-.2*math.sin(x*2.6)+.3) > .07: z = H_(x, y); I.tour([(.03, 0), (.0, .09)], 7, CI, (x, y, z+.012), ton=nu(I, '#5f7f4a')); I.rond((x, y, z-.005), (x, y, z+.016), .006, .006, 5, CI, ton=C['brun'])
def buste_cire(I, k=0):
    """un buste de cire en cours : la boule, le nez, les oreilles, posé sur sa sellette"""
    c = nu(I, ('#e9c9a0', CIRE, '#dcb488')[k % 3]); I.tour([(.07, 0), (.075, .015), (.045, .03), (.04, .06)], 16, B, ton=nu(I, 'sombre')); I.tour([(.085, .055), (.1, .08), (.05, .12), (.04, .16)], 18, CI, ton=c); I.boule((0, 0, .225), (.066, .07, .083), CI, 3, ton=c); I.boule((0, -.072, .215), (.014, .022, .02), CI, 2, ton=c); [I.boule((s*.067, .0, .22), (.012, .018, .024), CI, 1, ton=c) or I.boule((s*.026, -.06, .24), (.011, .008, .009), CI, 1, ton=C[LAIT]) or I.tube([(s*.012, -.066, .262), (s*.04, -.06, .264)], .005, CI, nu(I, '#8a5a34'), 5) for s in (-1, 1)]; I.tube([(-.022, -.067, .185), (0, -.071, .18), (.022, -.067, .185)], .005, CI, nu(I, '#a9583a'), 5, 1); [I.boule((math.cos(i*2.4)*.05*math.sqrt(i/18), .012+math.sin(i*2.4)*.05*math.sqrt(i/18), .295-.05*(i/18)), .022, CI, 1, ton=nu(I, ('#6a4226', '#b9b4aa', '#d9a24a')[k % 3])) for i in range(18)] if k != 1 else None
def ruche_basse(I): ruche(I, .2, .4, False, 'racine')
def salle(b, I):
    A, U = pieces_de(b, I, 'cirier'); S = Vie(I, b, A); r = I.r; X, Y, H = S.X, S.Y, S.H; xs = -(X-b['el'])
    A.b = [q for q in A.b if q[3] != 'atre']; A.zones = [rect(.8, 2.4, -Y, -Y+1.2), rect(xs-.1, xs+.8, Y-1.05, Y)]; A.cibles = [(1.6, -Y+.8), (xs+.45, Y-.95), (.6, .7), (-1.6, -1.5), (.9, -.75)]; S.occ += [('v', -X, xs+.1, 0, H)]
    coque(S, ('dalles', '#b8a487', .6), '#3a2a22', '#547560', {'v':'#547560', 'g':'#547560', 'd':'#8f4f48', 'a':'#8f4f48'}, '#3f3036', .92, '#553a2a', '#a57c4c', (-1.5, 1.3), .9, 2, .17, solives=('#66452f', '#66452f', '#a8743a', '#66452f', '#5f7f62'))
    hexa = lambda c, r_=.075: [([(math.cos(a)*r_, math.sin(a)*r_) for a in [math.pi/6+k*math.pi/3 for k in range(6)]], c)]; ab = lambda: D.petale(-.05, 0, .1, .055, 0, MIEL)+[([(-.012, -.022), (.0, -.022), (.0, .022), (-.012, .022)], 'noir'), ([(.014, -.018), (.024, -.018), (.024, .018), (.014, .018)], 'noir')]+D.petale(-.005, .015, .05, .03, 2.0, LAIT)+D.petale(.005, .015, .05, .03, 1.2, LAIT)
    frises(S, 'avgd', .92, lambda I, L: D.filet(I, L, 0, .04, MIEL)); frises(S, 'avgd', .5, suite((D.tr(hexa(MIEL), 0, .06)+D.tr(hexa('#b5742a'), .066, -.055), D.tr(hexa(CIRE), 0, .06)+D.tr(hexa(MIEL), .066, -.055), D.tr(hexa('#c98a45'), 0, .06)+D.tr(hexa(CIRE), .066, -.055)), .15)); frises(S, 'avgd', 2.24, suite((ab(), D.tr(D.fleur(.055, LAIT, MIEL, 8), 0, 0), D.tr(ab(), 0, .03, .5), D.tr(D.fleur(.05, '#8f5f7a', MIEL, 6), 0, 0)), .3))
    S.contre('d', .1, cheminee_u, 1.55, .8, H, 1.45, H-.06, .7, '#e3d2ac', NOYER, n='#cheminee'); S.monte(X-1.1, .1, .8, 24, (1, .56, .24))
    # la cuve et la roue à tremper au milieu, le séchoir, les ruches, le comptoir
    S.sol(cuve_cire, -1.2, .98, 0, 1.0, 1.0, .85, .4, nom='cuve'); S.sol(roue_a_tremper, -2.12, .42, 0, .7, .7, 2.2, 2.22, .92, nom='roue a tremper'); S.monte(-1.1, .1, 1.2, 11, (1, .55, .25)); A.bloque(rect(-3.1, -.78, -.8, 1.5), 1.35, 2.3, 'roue haut')
    S.contre('d', 1.85, sechoir, 1.45, .74, 2.1, 1.4, 2.0, .66, centre=True); CX, CY = 1.72, -1.45; S.sol(comptoir_cirier, CX, CY, 0, 2.7, .62, 1.0, 2.65, nom='comptoir'); hc = .962; S.sol(mur_de_cierges, 1.17, -.02, 0, 2.05, .32, 2.45, 2.0, dy=-.16, nom='mur de cierges'); S(dos, 1.17, -.01, .003, 180, 1.95, 2.2, '#553a2a', ('bocaux', 'gres', 'vides'), 5); S.sol(etal_lanternes, 2.93, -2.95, 0, 1.0, 1.0, 1.85, nom='etal aux lanternes')
    for f, x, y, a, *k in ((pot_miel, -.8, .05, 0, .06, .13), (pot_miel, -.64, -.08, 0, .055, .11, '#e0a93a'), (pot_miel, -.5, .08, 0, .05, .14, '#a9642a'), (pain_cire, -.25, 0, 0, 0), (pain_cire, -.05, .03, 0, 2), (O.balance, .35, 0, 0, .44, .42, 'souci'), (cierge, .78, .1, 0, .3, .03, '#8f5a44'), (cierge, .86, -.04, 0, .22, .035, CIRE, True), (cierge, .72, -.06, 0, .17, .028, '#5f7f8c')): S(f, CX+x, CY+y, hc, a, *k)
    S.contre('g', -.75, ruche, .62, .7, .95, .25, .5, centre=True); S.contre('g', .3, ruche, .62, .7, .95, .22, .42, True, 'miel', centre=True); S.contre('g', -2.35, gradins_cire, 1.7, .62, 1.05, 1.65); S.contre('a', -1.9, gradins_cire, 1.7, .62, 1.05, 1.65, 3); S.contre('v', 2.72, O.table_u, 1.2, .66, .84, 1.16, .62, .8, centre=True, n='table aux moules'); x0 = 2.72
    for f, x, y, a, *k in ((moule_chandelles, -.4, .3, 0, 3), (rayon_miel, .1, .2, 10, .36, .26), (rayon_miel, .14, .32, 6, .36, .26), (pain_cire, .45, .3, 0, 0), (pain_cire, .47, .3, 40, 4), (O.bol, -.1, .5, 0, .09, .07, 'creme', 'emvert', MIEL), (pot_miel, .5, .5, 0)): S(f, x0+x, Y-y, .805+(.063 if f is pain_cire and a == 40 else 0), a, *k)
    for x, f, *k in ((-2.7, O.tonneau, .24, .6, 'miel'), (-2.15, O.pot, .17, .4, 'gres', 'souci'), (-1.7, O.panier, .19, .22, True, 'jaune'), (-1.25, ruche, .19, .34, False, 'racine')): S(f, x, Y-.5, .003, 0, *k)
    A.bloque(rect(-X, -.95, Y-.9, Y), 0, .7, 'reserve'); menage_u(S, 'a', -.4); S.rideaux((LAIT, MIEL)); PT = [(pot_miel, .08), (pot_miel, .08, .055, .13, '#e0a93a'), (pain_cire, .11, 1), (pain_cire, .11, 0), (cierge, .06, .24, .026, '#8f5a44'), (cierge, .06, .18, .03, CIRE), (cierge, .06, .28, .022, '#7a9a6a'), (moule_chandelles, .2, 3), (D.bocal_vide, .08, .055, .16), (O.panier, .17, .14, .12, False, 'racine'), (rayon_miel, .22, .34, .22), (O.bobine, .05)]
    S.bords(('vides', 'gres', 'bocaux', 'paniers', 'boites'), PT, ('etagere', 'etagere', 'vaisselier'), ('table', 'coffre', 'tonneaux'), cols=(MIEL, VERT, LAIT)); S.garnir([(baguette, .9, .45, .05, (1.85, 1.7), .8, 8, .3, TEINTES[k]) for k in (1, 3, 5)]+[(planche_pleine, .8, .24, .36, (1.5, 1.75), .8, .2, ('bocaux', 'gres', 'vides'))]*1, y=-.1) if False else None
    [S.place([], (1.95, 1.8), lambda I, k=k: (I.bloc((-.36, -.06, .0), (.03, .13, .05), B, .008, ton=nu(I, 'chene')), I.bloc((.36, -.06, 0), (.03, .13, .05), B, .008, ton=nu(I, 'chene')), pose(I, baguette, 0, -.1, .03, .84, 9, (.3, .36, .26)[k % 3], TEINTES[k])), .9, .5, .06) for k in (1, 3, 5, 2)]
    S.comble(('bocaux', 'gres', 'vides', 'boites'), maxi=24); S.pend([(panier_pendu, .5, .14, .12), (O.bouquet_pendu, .4, 'lavande', .34), (O.bouquet_pendu, .4, 'camo' if False else 'souci', .32)], 10); S(chandelier_couronne, 1.5, -2.35, H-.28, 0, .42, 8); S.lum.append(((1.5, -2.35, H-.5), 22, (1, .7, .4))); [S(O.lanterne, x, y, H-.29, 0, .2+.05*(i % 3), .06+.014*(i % 3), .06+.1*((i*2) % 3)) for i, (x, y) in enumerate(((-2.6, -2.6), (-2.2, -2.2), (-1.8, -2.75), (-1.35, -2.3), (-.9, -2.85), (.3, -2.7), (.6, -2.2), (-.2, -2.2), (-.5, -2.65)))]; S.lum += [((-2.1, -2.4, H-.75), 20, (1, .7, .38))]
    S.milieu([(tas_pains, .6, .6, .6), (gueridon_u, .76, .76, .95, (LAIT, MIEL)), (O.tonneau, .5, .5, .7, .22, .6, 'miel')])
    with I.obj('abeilles'): [pose(I, abeille, *p, 1.0, rz=u(I, 3)) for p in ((2.2, -2.2, 1.5), (2.5, -2.0, 1.3), (1.9, -2.5, 1.7), (-.3, -2.0, 1.45), (.6, -1.4, 1.8), (2.4, -1.5, 1.6))]
    for x, y in ((1.2, -.75), (.9, 1.75), (-1.6, 1.8)): S.lampe(x, y, H-.29, 22, .32, .1, c=W_)
    S(tapis_u, 1.6, -2.45, .004, 0, .95, 1.3, (MIEL, LAIT, VERT, '#8a5a34')); S.jour(7); S.coins([(O.panier, .42, .42, .35, .18, .24, True, 'racine'), (O.seau, .34, .34, .3, .13, .24, False), (D.caisse_bocaux, .56, .36, .3, 4, 2, .055, .17), (O.tabouret_u, .36, .36, .46), (ruche, .44, .5, .42, .18, .36, False)]); S.fini(); L2 = chambre(U, b, I); return [(p, e*.75, c) for p, e, c in S.lum]+[((x, y, z+U.z), e*.75, c) for (x, y, z), e, c in L2], [A, U]
def chambre(U, b, I):
    I.T = Matrix.Identity(4); S = Vie(I, b, U, b['wi'], b['dsi'], b['H2']); r = I.r; X, Y, H = S.X, S.Y, S.H; U.zones = [rect(-X, -X+.95, Y-1.2, Y)]; U.cibles = [(-X+.55, Y-.9), (-1.9, .5), (1.7, -.4), (-.3, -2.5)]
    murs(S, '#5f8068', 1, True, (), {'v':'#5f8068', 'd':'#a8604c', 'a':'#5f8068', 'g':'#b98a72'}, '#4a3038', .85); plinthes(S, '#3a2a22', .15); plafond_haut(S, '#b08a58', '#553a2a'); frises(S, 'avgd', .85, lambda I, L: D.filet(I, L, 0, .035, LAIT)); frises(S, 'avgd', .42, suite((D.tr(D.brin(.26, '#a9c09a', fl='#d9c26a') if False else D.brin(.26, '#a9c09a'), 0, -.13), D.tr(D.tulipe(.05, LAIT, MIEL), 0, .02), D.tr(D.brin(.22, '#c2d0a8'), 0, -.13), D.tr(D.fleur(.05, MIEL, LAIT, 7), 0, .03)), .19)); frises(S, 'avgd', 2.06, suite((D.fleur(.05, MIEL, NOYER, 8), D.petale(-.06, 0, .12, .05, .1, VERT), D.fleur(.04, '#a9583a', MIEL, 6), D.petale(-.06, 0, .12, .05, -.1, VERT)), .2))
    # LE VILLAGE EN CIRE au milieu, sur sa grande table basse ; la lampe à loupe ; les outils
    S.sol(O.table_u, -.15, -.95, 0, 2.2, 1.3, .7, 2.15, 1.25, .62, nom='table du village en cire'); S(village_cire, -.15, -.95, .632, 0, 2.0, 1.12); S.monte(-.15, -1.0, 1.75, 16); S.sol(O.tabouret_u, 1.35, -1.2, 0, .38, .38, .5, nom='tabouret')
    S.contre('v', X-.8, lit_u, 1.2, 2.05, 1.2, 1.1, 1.95, (VERT, LAIT, MIEL), centre=True, n='lit'); S.contre('v', X-1.8, commode_u, .5, .42, .62, .46, .58, .38); S(O.lampe, X-1.8, Y-.25, .605, 0); S.monte(X-1.8, Y-.6, 1.2, 7)
    S.contre('g', -.9, O.table_u, 1.7, .68, .84, 1.65, .64, .8, centre=True, n='table du sculpteur'); y = -.9
    for f, dx, dy, a, *k in ((maison_cire, .25, -.55, 70, 0), (pain_cire, .26, .05, 100, 1), (maison_cire, .24, .58, 95, 2), (pain_cire, .45, -.2, 0, 3), (pain_cire, .47, .3, 0, 0), (O.couteau, .5, .02, 80), (O.bougie, .12, .3, 0, .12, .02)): S(f, -X+dx, y+dy, .81, a, *k)
    for z in (1.25, 1.6): console(S, 'd', -2.35, -.75, z, .22, 'miel'); etal(S, 'd', -2.25, -.85, z+.003, [(bonhomme, k+int(z*4), (.13, .16, .11, .15)[k % 4]) for k in range(8)], y=-.12)
    S.occ.append(('d', -2.4, -.7, 1.0, 1.9)); S.contre('d', -1.5, O.coffre, 1.2, .5, .5, 1.15, .46, .44, False, 'miel', centre=True); S.sol(fauteuil_u, 2.0, .5, 60, .85, .85, 1.3, VERT, MIEL, nom='fauteuil')
    S.rideaux((LAIT, VERT)); PT = [(maison_cire, .12, k) for k in range(5)]+[(bonhomme, .06, k, .12) for k in range(4)]+[(cierge, .06, .2, .025, TEINTES[k]) for k in (1, 3)]+[(O.sachet, .07, .05, .11), (pot_miel, .08), (O3.gourde, .11)]
    S.bords(('livres', 'vides', 'gres', 'plantes', 'boites'), PT, ('etagere', 'armoire'), ('commode', 'coffre', 'banc'), motif=D.fleur(.12, MIEL, LAIT, 8), cols=(VERT, MIEL, LAIT)); S.comble(('gres', 'livres', 'vides', 'plantes'), maxi=20, hauts=(1.45, 1.75), zc=(1.3, 1.5, 1.7)); S.pend([(O.bouquet_pendu, .34, 'lavande', .3), (panier_pendu, .5, .13, .12)], 7, H-.2)
    S.milieu([(gueridon_u, .76, .76, .95, (LAIT, VERT)), (ruche_basse, .5, .5, .5), (coussins_u, 1.1, 1.1, .16, (VERT, LAIT, MIEL), .52)])
    S(tapis_u, 1.7, -1.9, .024, 0, 1.0, 1.5, (MIEL, LAIT, VERT, '#a9583a')); S(tapis_u, -1.75, 1.1, .024, 90, .9, 1.4, (VERT, LAIT, '#a9583a', MIEL)); S.coins([(O.sabots, .3, .3, .12), (O.panier, .4, .4, .3, .17, .2, False, 'miel')])
    for x, y in ((-1.4, .35), (1.4, .2), (1.3, -2.4)): S.lampe(x, y, H-.3 if abs(y) < 1 else H-.42, 20, .3, .09, .12)
    S.jour(5); S.fini(); return S.lum
