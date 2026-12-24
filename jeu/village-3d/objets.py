"""Les objets des pièces composées à la main. Chacun est posé sur son origine, l'avant vers -y, en mètres."""
import math, random
from mathutils import Matrix, Vector
from peinture import lin
T, R, tau = Matrix.Translation, Matrix.Rotation, math.tau
B, P, EN, CU, TI, OS, ME, PA, MA, EM, CI, VE, FE, LI = 'Bois peint', 'Pierre peinte', 'Enduit', 'Cuir', 'Tissu peint', 'Osier', 'Metal peint', 'Papier', 'Mat', 'Email', 'Cire', 'Verre', 'Feu', 'Liquide'
class Couleurs(dict):
    def __missing__(s, k):
        if isinstance(k, tuple): return k
        s[k] = lin(k or '#b5a78f'); return s[k]
C = Couleurs({k:lin(v) for k, v in dict(chene='#8a5530', sombre='#5e3620', clair='#b07a45', miel='#c08a4c', rouge='#7c4226', gris='#7d6b58', vert='#4d6149', vertfonce='#3a4c3a', bleu='#3f5a68', fer='#74716f', noir='#3a3532', laiton='#d9a441', cuivre='#d07a48', or_='#e0b04c', gres='#e2d2b0', creme='#efe2c4', brun='#6b3a22', terre='#b5603c', tomette='#b4593a', brique='#97573d', pierre='#b3a48b', ardoise='#8b8377', platre='#ead9b6',
 emvert='#5f7a34', embleu='#2f4c7a', embrun='#7a4320', lin_='#dccaa6', rouge_='#a63a2e', kraft='#c69a62', parchemin='#e6cf9c', papier='#f0e4c6', marine='#2c3558', lavande='#8a6fc0', souci='#ee8a25', jaune='#edc13c', feuille='#6f9440', feuillef='#4f7434', sauge='#9aa87c', baie='#b3262a', camo='#f4ecd0', racine='#b98a55', cire='#f3dfae', flamme='#ff8a20', braise='#ff4208', encre='#1c2244', cuir='#8a4a26', cuirf='#5f3019', liege='#c39a68', blanc='#ffffff', verre='#d8ece4', ambre='#8c4a14', bouteille='#3d6b34', charbon='#2a2726').items()})
def nu(I, c, a=.86, b=1.12): c = C[c] if isinstance(c, str) else c; k = I.r.uniform(a, b); return tuple(min(1, q*k) for q in c)
def mel(a, b, t): a, b = (C[q] if isinstance(q, str) else q for q in (a, b)); return tuple(x*(1-t)+y*t for x, y in zip(a, b))
def u(I, a): return I.r.uniform(-a, a)
# ------------------------------------------------------------------ petites aides
def planche(I, x0, x1, y0, y1, z, e=.035, c='chene', n=1, b=.008):
    """un plateau fait de n planches jointives"""
    q = [y0]+[y0+(y1-y0)*(i+I.us(.12))/n for i in range(1, n)]+[y1]
    for i in range(n): I.bloc(((x0+x1)/2, (q[i]+q[i+1])/2, z-e/2), (x1-x0-I.us1(.006), q[i+1]-q[i]-.004*(n > 1), e-I.us1(.002)), B, b, ton=nu(I, c, .82, 1.1))
def clou(I, x, y, z, r=.012, d=(0, -1, 0), c='fer'): I.boule((x, y, z), tuple(r*(.55 if abs(q) > .5 else 1) for q in d), ME, 1, ton=nu(I, c))
def feuille(I, p, d, L, l, c='feuille', m=MA, haut=(0, 0, 1), courbe=.25):
    p, d = Vector(p), Vector(d).normalized(); s = d.cross(Vector(haut)); s = s.normalized() if s.length > .05 else Vector((1, 0, 0)); h = s.cross(d); q = [p, p+d*L*.35+h*L*.05, p+d*L*.72-h*L*courbe*.3, p+d*L-h*L*courbe]; g, k = nu(I, c, .75, 1.05), nu(I, c, .95, 1.3)
    I.ajoute([q[0], q[1]+s*l*.5+h*l*.12, q[2]+s*l*.42+h*l*.1, q[3], q[2]-s*l*.42+h*l*.1, q[1]-s*l*.5+h*l*.12, q[1], q[2]], [[0, 6, 1], [6, 7, 2, 1], [7, 3, 2], [0, 5, 6], [6, 5, 4, 7], [7, 4, 3]], m, [g, g, g, k, k, k], True)
def fleur(I, p, r, c, n=6, d=(0, 0, 1)):
    M = Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.translation = Vector(p); k = nu(I, c, .85, 1.15); vs = [(0, 0, 0)]; f = []
    for i in range(n): a = i/n*tau; w = tau/n*.42; vs += [(math.cos(a-w)*r*.7, math.sin(a-w)*r*.7, r*.18), (math.cos(a)*r, math.sin(a)*r, r*.1), (math.cos(a+w)*r*.7, math.sin(a+w)*r*.7, r*.18)]; f.append([0, 3*i+1, 3*i+2, 3*i+3])
    I.ajoute([M @ Vector(v) for v in vs], f, MA, [tuple(min(1, q*I.r.uniform(.85, 1.15)) for q in k) for _ in f]); I.boule(M @ Vector((0, 0, r*.14)), r*.24, MA, 1, ton=nu(I, 'jaune' if c != 'jaune' else 'souci', .6, .9))
def flamme(I, p, h=.035):
    x, y, z = p; I.tour([(h*.1, 0), (h*.27, h*.28), (h*.2, h*.62), (h*.02, h*1.15)], 8, FE, (x, y, z), ton=C['flamme'], dx=I.us(h*.12))
def bougie(I, h=.12, r=.017, coupelle=True, allume=True):
    if coupelle: I.tour([(.03, .001), (.062, .004), (.068, .016), (.064, .017), (.03, .009)], 16, ME, ton=nu(I, 'fer')); I.tour([(.024, .006), (.02, .02), (.026, .034), (.022, .035), (.019, .02)], 12, ME, ton=nu(I, 'fer')); I.tube([(.062, 0, .012), (.092, 0, .02), (.092, 0, .036), (.064, 0, .02)], .004, ME, nu(I, 'fer'), 6, 2)
    z = .016 if coupelle else .001; I.tour([(r*1.05, 0), (r, h*.3), (r*.97, h*.93), (r*.8, h), (r*.45, h*.985)], 12, CI, (0, 0, z), ton=nu(I, 'cire', .95, 1))
    for k in range(4): a = I.r.uniform(0, tau); l = h*I.r.uniform(.2, .55); I.tube([(math.cos(a)*r*.95, math.sin(a)*r*.95, z+h*.98), (math.cos(a)*r*1.08, math.sin(a)*r*1.08, z+h*.9), (math.cos(a)*r*1.08, math.sin(a)*r*1.08, z+h-l)], [r*.2, r*.24, r*.3], CI, nu(I, 'cire', .97, 1), 6)
    I.rond((0, 0, z+h*.98), (0, 0, z+h+.012), .0016, .0014, 5, MA, ton=C['noir'])
    if allume: flamme(I, (0, 0, z+h+.006))
def corde(I, pts, r=.005, c='lin_', s=3): I.tube(pts, r, TI, nu(I, c), 6, s)
def noeud(I, p, r=.02, c='lin_'):
    x, y, z = p
    for q in (-1, 1): I.tube([(x, y, z), (x+q*r*1.6, y, z+r*.9), (x+q*r*2, y, z+r*.1), (x, y, z)], r*.16, TI, nu(I, c), 5, 2); I.tube([(x, y, z), (x+q*r*.9, y-.002, z-r*1.2)], r*.15, TI, nu(I, c), 5)
# ------------------------------------------------------------------ étoffes
def drape(I, chemin, larg, c='lin_', m=TI, plis=4, amp=.018, raies=None, n=26, serre=0, bas=.0, ourlet=None):
    """une étoffe qui suit un chemin (y, z) et tombe avec des plis de plus en plus marqués ; raies = [(position, largeur, couleur)] le long du chemin"""
    L = [0]; [L.append(L[-1]+math.dist(chemin[i], chemin[i+1])) for i in range(len(chemin)-1)]; tot = L[-1]; ph = I.r.uniform(0, 6); co = nu(I, c, .95, 1.05); zmax = max(q[1] for q in chemin); zmin = min(q[1] for q in chemin)
    def g(a, t):
        s = t*tot; i = max(j for j in range(len(L)-1) if L[j] <= s+1e-9); k = (s-L[i])/max(1e-6, L[i+1]-L[i]); y = chemin[i][0]*(1-k)+chemin[i+1][0]*k; z = chemin[i][1]*(1-k)+chemin[i+1][1]*k; dy, dz = chemin[i+1][0]-chemin[i][0], chemin[i+1][1]-chemin[i][1]; nn = math.hypot(dy, dz) or 1; tombe = min(1, max(0, (zmax-z)/max(.05, zmax-zmin)*1.6)) if abs(dz) > abs(dy) else 0
        f = math.sin(a*plis*tau+ph)*.6+math.sin(a*plis*1.7*tau+ph*2)*.4; o = amp*(f*(.12+tombe)+tombe*.6); lg = larg*(1-serre*tombe); return ((a-.5)*lg, y-dz/nn*-o*(1 if dz < 0 else -1) if abs(dz) > abs(dy) else y, z+(amp*.25*(f+1) if abs(dz) <= abs(dy) else 0)-(bas*math.sin(a*math.pi*1.3+ph)*t if t > .98 else 0))
    def col(a, t):
        s = t*tot
        for p, w, k in raies or ():
            if abs(s-p) < w/2: return C[k]
        if ourlet and min(a, 1-a) < .05: return C[ourlet]
        return co
    I.nappe(g, n, max(12, int(tot/.022)), m, col, tu=larg, tv=tot)
def torchon(I, larg=.32, devant=.42, dessus=.2, c='creme', r='rouge_'):
    """posé sur un bord : le bord est en y = 0, le dessus en z = 0"""
    d = devant; drape(I, [(dessus, .004), (.02, .006), (-.012, -.004), (-.02, -.03), (-.024, -d)], larg, c, plis=2.5, amp=.022, raies=[(dessus+d-.06, .014, r), (dessus+d-.095, .014, r), (dessus+d-.135, .007, r), (.05, .012, r)])
def manteau(I, l=.42, h=.92, c='marine', galon='laiton'):
    """jeté sur un dossier de chaise : le haut du dossier est en z = 0, y = 0, il descend devant (vers -y) et derrière"""
    drape(I, [(.045, -.5), (.05, -.1), (.035, .012), (0, .035), (-.04, .012), (-.055, -.1), (-.075, -h*.78)], l, c, plis=3, amp=.045, n=34, serre=-.12, bas=.05, ourlet=galon)
    I.tube([(l*.42, .05, -.04), (l*.56, .06, -.2), (l*.6, .035, -.42), (l*.56, .05, -.56)], [.05, .062, .056, .06], TI, nu(I, c, .85, 1), 12, 3); I.tube([(l*.575, .046, -.53), (l*.562, .05, -.555)], .064, TI, nu(I, galon), 12)
    for z in (-.18, -.32, -.46): I.boule((-l*.32, -.108-.02*abs(z), z), (.014, .008, .014), ME, 1, ton=C['laiton'])
def coussin(I, l=.45, p=.32, e=.12, c='creme'):
    s = lambda v: math.copysign(abs(math.sin(v*math.pi))**.55, math.sin(v*math.pi)); k = nu(I, c, .95, 1.05)
    for q in (1, -1): I.nappe(lambda a, b: ((a-.5)*l*(1-.08*math.sin(b*math.pi)), (b-.5)*p*(1-.08*math.sin(a*math.pi)), e/2+q*e/2*(max(0, math.sin(a*math.pi)*math.sin(b*math.pi)))**.45), 12, 10, TI, k, tu=l, tv=p)
def tapis(I, l, L, c='bleu', c2='parchemin', fr=True):
    I.nappe(lambda a, b: ((a-.5)*l, (b-.5)*L, .012+.003*math.sin(b*19)*math.sin(a*3)), 14, max(20, int(L/.045)), TI, lambda a, b: C[c2] if .10 < a < .14 or .86 < a < .9 or .19 < a < .21 or .79 < a < .81 else mel(c, 'noir', .18+.12*math.sin(b*L*70)), tu=l, tv=L)
    if fr:
        for q in (-1, 1):
            for i in range(int(l/.035)): x = -l/2+.018+i*.035; I.tube([(x, q*L/2, .012), (x+I.us(.008), q*(L/2+.03), .008), (x+I.us(.012), q*(L/2+.065), .004)], .0035, TI, nu(I, c2), 4)
# ------------------------------------------------------------------ pots, bocaux, vaisselle
def bocal(I, r=.07, h=.2, quoi='feuilles', c='feuille', plein=.8, details=1.0):
    k = r; I.tour([(k*.86, .001), (k, .012), (k, h*.74), (k*.92, h*.83), (k*.74, h*.88), (k*.74, h*.92), (k*.8, h*.93)], 18, VE, ton=C['verre']); hc = h*.78*plein; ri = k*.9
    I.tour([(ri*.86, .006), (ri, .016), (ri, hc*.94), (ri*.6, hc), (.004, hc*1.03)], 16, MA, ton=nu(I, c, .5, .68))
    n = int(tau*ri*hc*5200*details)+8; forme = quoi
    for i in range(min(n, 95)):
        haut_ = i < n*.24; a = I.r.uniform(0, tau); q = ri*math.sqrt(I.r.random())*.95 if haut_ else ri*.975; z = hc if haut_ else I.r.uniform(.02, hc*.97); p = (math.cos(a)*q, math.sin(a)*q, z); d = (math.cos(a)*(.5 if haut_ else .1)+I.us(.6), math.sin(a)*(.5 if haut_ else .1)+I.us(.6), I.us(1))
        if forme == 'feuilles': feuille(I, p, d, .03, .018, c, haut=(math.cos(a), math.sin(a), .4))
        elif forme == 'petales': fleur(I, p, .015, c, 5, (math.cos(a), math.sin(a), .5+2*haut_))
        elif forme == 'baies': I.boule(p, I.r.uniform(.007, .011), EM, 1, ton=nu(I, c, .8, 1.2))
        elif forme == 'racines': I.rond(p, (p[0]+d[0]*.02-math.sin(a)*.016, p[1]+d[1]*.02+math.cos(a)*.016, z+d[2]*.012), .0052, .0035, 6, MA, ton=nu(I, c, .7, 1.25))
        else: I.boule(p, (.006, .006, .0045), MA, 1, ton=nu(I, c, .7, 1.3))
    I.tour([(k*.7, 0), (k*.86, .004), (k*.88, .016), (k*.6, .03), (k*.2, .038), (k*.16, .046), (k*.26, .06), (k*.2, .074), (k*.02, .078)], 16, VE, (0, 0, h*.93), ton=C['verre']); I.tour([(k*.68, 0), (k*.68, .02)], 14, MA, (0, 0, h*.9), ton=nu(I, 'liege'))
def flacon(I, r=.045, h=.2, c='bouteille', bouchon=True):
    I.tour([(r*.9, .001), (r, .01), (r, h*.55), (r*.85, h*.66), (r*.36, h*.78), (r*.33, h*.92), (r*.42, h*.93), (r*.42, h*.97), (r*.3, h*.975)], 16, EM, ton=nu(I, c, .8, 1.1))
    if bouchon: I.rond((0, 0, h*.95), (0, 0, h*1.06), r*.29, r*.35, 10, MA, ton=nu(I, 'liege'))
def pot(I, r=.08, h=.2, c='gres', bande='embleu', couvercle=True):
    I.tour([(r*.84, .001), (r*.98, h*.08), (r*1.02, h*.4), (r*.98, h*.7), (r*.8, h*.86), (r*.76, h*.93), (r*.84, h*.97), (r*.82, h), (r*.72, h*.98), (r*.7, h*.8)], 18, EM, ton=nu(I, c, .9, 1.02))
    if bande: [I.tour([(r*1.0, 0), (r*1.045, 0), (r*1.045, h*q), (r*1.0, h*q)], 18, EM, (0, 0, h*z), ton=C[bande], anneau=True) for z, q in ((.44, .028), (.5, .012))]
    if couvercle: I.tour([(r*.8, 0), (r*.84, h*.03), (r*.5, h*.09), (r*.16, h*.11), (r*.14, h*.15), (r*.22, h*.19), (r*.02, h*.22)], 16, EM, (0, 0, h), ton=nu(I, c, .85, 1))
def cruche(I, r=.09, h=.26, c='emvert', motif=None):
    I.tour([(r*.72, .001), (r*.78, h*.03), (r*1.02, h*.3), (r*1.0, h*.48), (r*.66, h*.74), (r*.6, h*.86), (r*.74, h*.98), (r*.7, h), (r*.55, h*.9), (r*.5, h*.7)], 20, EM, ton=nu(I, c, .92, 1.05)); I.tube([(r*.6, 0, h*.88), (r*1.25, 0, h*.92), (r*1.6, 0, h*.7), (r*1.45, 0, h*.45), (r*.95, 0, h*.32)], [r*.14, r*.15, r*.14, r*.13, r*.12], EM, nu(I, c, .85, 1), 8, 3)
    I.tour([(r*.34, 0), (r*.22, r*.18)], 8, EM, (-r*.62, 0, h*.93), ton=nu(I, c, .92, 1))
    if motif: [feuille(I, (math.cos(a)*r*1.0, math.sin(a)*r*1.0, h*(.3+.09*k)), (math.cos(a+1.2)*.8, math.sin(a+1.2)*.8, .7), r*.42, r*.22, motif, EM, (math.cos(a), math.sin(a), 0), 0) for k in range(3) for a in (-1.9+.25*k, -1.2-.2*k)]
def chope(I, c='gres', b='emvert', r=.042, h=.1, dedans='ambre'):
    I.tour([(r*.94, .001), (r, .006), (r, h*.97), (r*.95, h), (r*.86, h*.98), (r*.86, h*.8), (.002, h*.79)], 16, EM, ton=nu(I, c, .92, 1.03)); [I.tour([(r*.98, 0), (r*1.05, 0), (r*1.05, .008), (r*.98, .008)], 16, EM, (0, 0, h*z), ton=C[b], anneau=True) for z in (.1, .84)]; I.tour([(r*.85, 0), (r*.02, .001)], 14, LI, (0, 0, h*.8), ton=C[dedans])
    I.tube([(r*.95, 0, h*.82), (r*1.6, 0, h*.8), (r*1.75, 0, h*.5), (r*1.5, 0, h*.24), (r*.95, 0, h*.2)], r*.15, EM, nu(I, c, .9, 1), 8, 2)
def verre(I, r=.034, h=.095, vin=None):
    I.tour([(r*.8, .001), (r*.86, .008), (r, h), (r*.94, h), (r*.78, .014), (.002, .012)], 14, VE, ton=C['verre'])
    if vin: I.tour([(r*.76, 0), (r*.84, h*.42), (.002, h*.42)], 12, LI, (0, 0, .015), ton=C[vin])
def assiette(I, r=.12, c='creme', b='emvert', motif=False):
    I.tour([(r*.5, .001), (r*.58, .003), (r*.72, .012), (r, .022), (r*.99, .026), (r*.7, .017), (r*.55, .008), (.002, .008)], 22, EM, ton=nu(I, c, .95, 1.02), irr=.004)
    if b: I.tour([(r*.88, -.004), (r*.99, .001), (r*1.006, .003), (r*.96, .0045), (r*.9, .002)], 22, EM, (0, 0, .0225), ton=C[b], anneau=True, irr=0)
def pile(I, n=9, r=.115, c='creme', b='emvert'):
    for i in range(n):
        with I.dans(T((I.us(.002), I.us(.002), i*.0125))): assiette(I, r, c, b if i % 3 == 0 or i == n-1 else None)
def bol(I, r=.075, h=.06, c='creme', b='emvert', dedans=None):
    I.tour([(r*.45, .001), (r*.5, h*.08), (r*.84, h*.45), (r, h*.96), (r*.95, h), (r*.76, h*.5), (r*.4, h*.18), (.002, h*.15)], 18, EM, ton=nu(I, c, .92, 1.03))
    if b: I.tour([(r*.9, 0), (r*1.0, 0), (r*1.03, h*.09), (r*.98, h*.14)], 18, EM, (0, 0, h*.8), ton=C[b], anneau=True)
    if dedans: I.tour([(r*.8, 0), (r*.3, h*.08), (.002, h*.09)], 14, MA, (0, 0, h*.6), ton=nu(I, dedans))
def pile_bols(I, n=4, r=.075, c='creme', b='emvert'):
    for i in range(n):
        with I.dans(T((I.us(.002), 0, i*.026))): bol(I, r, .06, c, b)
def couverts(I, c='gres'):
    I.tour([(.046, .001), (.05, .01), (.048, .1), (.052, .108), (.044, .108), (.042, .02)], 16, EM, ton=nu(I, c)); 
    for i in range(9):
        a = i/9*tau+I.us(.2); x, y = math.cos(a)*.025, math.sin(a)*.025; h = I.r.uniform(.15, .19); q = (x*2.0, y*2.0, h); I.tube([(x*.7, y*.7, .02), q], [.003, .0026], ME, C['fer'] if i % 3 else C['laiton'], 5)
        if i % 2: I.boule((q[0], q[1], h+.018), (.013, .006, .022), ME, 1, ton=(.6, .56, .5))
        else: [I.tube([(q[0]+k*.006, q[1], h), (q[0]+k*.007, q[1], h+.035)], .0018, ME, (.6, .56, .5), 4) for k in (-1, 0, 1)]
def cuillere(I, L=.16, c=(.62, .58, .5), m=ME, k=1): I.tube([(0, -L*.5, .006), (0, -L*.1, .012), (0, L*.22, .005)], [.0045*k, .0035*k, .0036*k], m, c, 6, 2); I.boule((0, L*.36, .009), (.017*k, .027*k, .006*k), m, 2, ton=c)
def couteau(I, L=.2): I.bloc((0, -L*.27, .009), (.022, L*.42, .016), B, .005, ton=nu(I, 'sombre')); I.bloc((0, L*.22, .008), (.021, L*.54, .003), ME, .001, ton=(.62, .6, .56))
def pain(I, l=.2, r=.055, c='miel'):
    I.boule((0, 0, r*.8), (l/2, r, r*.8), MA, 3, .05, ton=nu(I, mel('miel', 'brun', .25))); [I.bloc((x, 0, r*1.55), (.012, r*1.1, .008), MA, .003, (0, 0, .5), ton=C['creme']) for x in (-l*.24, 0, l*.24)]
def miche(I, r=.09, coupe=False):
    I.boule((0, 0, r*.55), (r, r, r*.6), MA, 3, .04, ton=nu(I, mel('miel', 'brun', .28))); [I.bloc((I.us(.004), y, r*1.1), (r*1.0, .009, .007), MA, .002, (0, 0, .3), ton=C['creme']) for y in (-r*.3, 0, r*.3)]
def tranche(I, r=.05): I.tour([(r*.96, .001), (r, .006), (r, .022), (r*.95, .026)], 14, MA, ton=nu(I, 'miel', .8, .95)); I.tour([(r*.9, 0), (r*.2, .001)], 14, MA, (0, 0, .0265), ton=C['creme'])
def fromage(I): I.tour([(.09, .001), (.095, .01), (.095, .055), (.088, .064)], 18, CI, ton=nu(I, 'jaune', .75, .85)); 
def miettes(I, r=.06, n=9, c='miel'): [I.boule((I.us(r), I.us(r), .003), I.r.uniform(.002, .0045), MA, 1, ton=nu(I, c)) for _ in range(n)]
def panier(I, r=.16, h=.15, anse=True, c='miel', ouvert=1.12):
    I.tour([(r*.8, .001), (r*.86, .012), (r*ouvert, h), (r*(ouvert-.08), h), (r*.78, .02), (.002, .018)], 20, OS, ton=nu(I, c, .85, 1.05))
    for z, q in ((h, ouvert-.03), (.014, .87)): n = 40; I.tube([(math.cos(i/n*tau)*r*q, math.sin(i/n*tau)*r*q, z+.006*math.sin(i*2.6)) for i in range(n)], r*.055, OS, nu(I, c, .8, 1), 6, 0, True)
    if anse: n = 9; I.tube([(math.cos(i/(n-1)*math.pi)*r*ouvert*.98, 0, h+math.sin(i/(n-1)*math.pi)*r*1.15) for i in range(n)], r*.06, OS, nu(I, c, .8, 1), 7, 1)
def tonneau(I, r=.3, h=.85, c='chene', couche=False, robinet=False):
    """debout ; couché : l'axe va vers -y, le fond devant"""
    M = T((0, 0, r)) @ R(math.pi/2, 4, 'X') if couche else Matrix.Identity(4); n = 18
    with I.dans(M), I.gauchi(.014*r/.3):
        q = [(r*.84, 0), (r*.93, h*.2), (r, h*.5), (r*.93, h*.8), (r*.84, h)]; I.tour([(r*.72, h*.035)]+q+[(r*.72, h*.965)], n, B, ton=[nu(I, c, .72, 1.1) for _ in range(1)]*0+[k for _ in range(6) for k in DOUVES(I, n, c)]+[nu(I, c), nu(I, c)], lisse=True)
        for z in (.03, .965): I.tour([(r*.735, 0), (r*.735, .008)], n, B, (0, 0, h*z-.004), ton=nu(I, c, .8, .95))
        for z, w in ((.09, .035), (.28, .03), (.72, .03), (.91, .035)): rr = r*(1-.16*(abs(z-.5)*2)**1.9)+.004; I.tour([(rr-.008, -w/2), (rr+.004, -w/2), (rr+.004, w/2), (rr-.008, w/2)], n, ME, (0, 0, h*z), ton=nu(I, 'fer'), lisse=True, anneau=True)
    if couche and robinet: z = r*.52; I.rond((0, -h+.02, z), (0, -h-.075, z), .017, .014, 9, B, ton=nu(I, 'clair')); I.rond((0, -h-.055, z+.035), (0, -h-.055, z-.03), .011, .011, 8, ME, ton=C['laiton']); I.bloc((0, -h-.055, z+.045), (.05, .012, .014), ME, .004, ton=C['laiton'])
def DOUVES(I, n, c): q = I.__dict__.setdefault('_dv', {}); k = (len(I.f)//2000, n, c); q.setdefault(k, [nu(I, c, .72, 1.12) for _ in range(n)]); return q[k]
def seau(I, r=.15, h=.26, eau=True):
    with I.gauchi(.008):
        n = 14; I.tour([(r*.82, .001), (r, h), (r*.92, h), (r*.76, .03), (.002, .03)], n, B, ton=[k for _ in range(4) for k in DOUVES(I, n, 'clair')]+[C['clair']]*2, lisse=True); [I.tour([(r*(.82+.18*z)+.001, 0), (r*(.82+.18*z)+.006, 0), (r*(.82+.18*z)+.009, .025), (r*(.82+.18*z)-.003, .025)], n, ME, (0, 0, h*z), ton=C['fer'], anneau=True) for z in (.15, .78)]
        if eau: I.tour([(r*.92, 0), (.002, .001)], n, LI, (0, 0, h*.8), ton=(.12, .2, .2))
        I.tube([(-r*.98, 0, h*.93), (-r*.9, -r*.3, h*1.12), (0, -r*.8, h*1.2), (r*.9, -r*.3, h*1.12), (r*.98, 0, h*.93)], .006, ME, C['fer'], 6, 3)
# ------------------------------------------------------------------ papier, livres
LIVRES = ('rouge_', 'marine', 'vert', 'brun', 'cuirf', 'embleu', 'embrun', 'vertfonce', 'cuir', 'bleu')
def livre(I, e=.035, h=.24, p=.17, c=None, or_=True):
    """debout, le dos vers -y, x centré"""
    c = c or I.r.choice(LIVRES); k = nu(I, c, .8, 1.15); I.bloc((0, 0, h/2+.004), (e-.007, p-.012, h-.012), PA, .001, ton=nu(I, 'papier', .8, .95)); [I.bloc((q*(e/2-.002), 0, h/2+.003), (.0045, p, h), CU, .0012, ton=k) for q in (-1, 1)]
    I.tour([(e/2, 0), (e/2, h)], 12, CU, (0, -p/2+.004, .003), ton=k)
    if or_ and e > .018: [I.tour([(e/2+.0012, 0), (e/2+.0012, .004 if j % 2 else .007)], 12, ME, (0, -p/2+.004, h*z), ton=C['or_']) for j, z in enumerate((.12, .2, .74, .84))]
def livre_couche(I, l=.24, p=.17, e=.035, c=None, lien=False):
    with I.dans(T((0, 0, e/2+.0045)) @ R(math.pi/2, 4, 'Y') @ T((0, 0, -l/2))): livre(I, e, l, p, c)
    if lien: [I.tube([(x, -p/2-.02, .002), (x, -p/2-.02, e+.006), (x, p/2+.004, e+.006), (x, p/2+.004, .002)], .003, TI, C['lin_'], 5) for x in (0,)]
def pile_livres(I, n=4, c=None):
    z = 0
    for i in range(n):
        e = I.r.uniform(.03, .055); 
        with I.dans(T((I.us(.012), I.us(.01), z)) @ R(I.us(.14), 4, 'Z')): livre_couche(I, .25-.012*i+I.us(.01), .18-.008*i, e, lien=I.r.random() < .2)
        z += e+.0085
    return z
def rang_livres(I, L, h=.3, p=.2, plein=1.0):
    """une rangée de livres : par paquets de même taille, un qui penche, une petite pile couchée"""
    x = -L/2
    while x < L/2-.02:
        n = I.r.randint(3, 8); hh = min(h*.94, I.r.uniform(.6, .92)*h); c = I.r.choice(LIVRES); mem = I.r.random() < .45
        if I.r.random() < .16 and L/2-x > .26:
            with I.dans(T((x+.13, 0, .001))): z = 0; [None for _ in ()]; m = max(1, int(h*.7/.055)); m = min(m, I.r.randint(2, 4))
            for j in range(m):
                e = I.r.uniform(.03, .045)
                with I.dans(T((x+.127, I.us(.01), z+.001)) @ R(I.us(.05), 4, 'Z')): livre_couche(I, .235, .16, e, lien=I.r.random() < .3)
                z += e+.0085
            x += .262; continue
        for _ in range(n):
            e = I.r.uniform(.02, .052)
            if x+e > L/2: x = L/2; break
            with I.dans(T((x+e/2, I.us(.008), .001))): livre(I, e-.001, hh*(1 if mem else I.r.uniform(.88, 1.03)), p*I.r.uniform(.8, .95), c if mem else None)
            x += e
        if I.r.random() < .4 and x+.12 < L/2:
            e = .034; a = .24; hh *= .93
            with I.dans(T((x+.004, 0, .001+math.sin(a)*0)) @ R(-a*0, 4, 'Y')): pass
            with I.dans(T((x+math.sin(a)*hh+e*.5+.004, 0, .002+e/2*math.sin(a))) @ R(-a, 4, 'Y')): livre(I, e, hh, p*.85)
            x += math.sin(a)*hh+e*1.2+.012
def livre_ouvert(I, l=.5, p=.36, fond='papier', dessin=None):
    """à plat, ouvert ; dessin(I, cote, f) ajoute des traits sur la page (f donne le point sur la page)"""
    I.bloc((0, 0, .006), (l+.02, p+.02, .01), CU, .003, ton=nu(I, 'cuirf')); z = lambda a: .014+.034*math.sin(min(1, a*1.25)*math.pi)**.8*(1-a*.35)+.012*(1-a)
    for q in (-1, 1):
        I.nappe(lambda a, b: (q*a*l/2, (b-.5)*p, z(a) if 0 < b < 1 else z(a)), 14, 6, PA, C[fond]); 
        for b_ in (-.5, .5): I.nappe(lambda a, b: (q*a*l/2, b_*p, .011+(z(a)-.011)*b), 14, 3, PA, lambda a, b: mel('papier', 'parchemin', .3+.5*(int(b*3) % 2)))
        I.nappe(lambda a, b: (q*l/2, (a-.5)*p, .011+(z(1)-.011)*b), 3, 3, PA, C['parchemin'])
        if dessin: dessin(I, q, lambda a, b: (q*a*l/2, (b-.5)*p, z(a)+.0012))
def ciel(I, q, f):
    """une page d'étoiles : des points dorés reliés"""
    for _ in range(3):
        a, b = I.r.uniform(.2, .7), I.r.uniform(.2, .8); S = [(min(.95, max(.08, a+I.us(.2))), min(.94, max(.06, b+I.us(.24)))) for _ in range(5)]; [I.boule(f(*s), (.006, .006, .0022), FE, 1, ton=(.8, .55, .2)) for s in S]
        for s, t in zip(S, S[1:]): I.tube([f(s[0]+(t[0]-s[0])*k/6, s[1]+(t[1]-s[1])*k/6) for k in range(7)], .0011, MA, C['laiton'], 4)
    for _ in range(34): I.boule(f(I.r.uniform(.06, .95), I.r.uniform(.06, .94)), (.0022, .0022, .0012), FE, 1, ton=(.7, .6, .4))
def lignes(I, q, f):
    for i in range(13):
        b = .1+i*.062; m = .9 if i % 4 else .6; I.tube([f(.12+(m-.12)*k/7, 1-b) for k in range(8)], .0011, MA, C['brun'], 4)
def montagnes(I, q, f):
    for j in range(3): I.tube([f(.12+.76*k/12, .3+.2*j+.07*abs(math.sin(k*1.3+j))) for k in range(13)], .0013, MA, C['brun'], 4)
def lunes(I, l=.4, p=.3):
    """le tableau des lunes, sur son pupitre ; penché, l'avant vers -y"""
    with I.dans(T((0, .03, .03)) @ R(math.radians(66), 4, 'X')):
        I.bloc((0, p/2, -.012), (l+.05, p+.05, .018), B, .005, ton=nu(I, 'sombre')); I.bloc((0, p/2, 0), (l, p, .012), PA, .003, ton=C['parchemin'])
        for x, y, r, f in ((-.13, .08, .036, 1), (.0, .08, .036, .5), (.13, .08, .036, 0), (-.08, .2, .046, .8), (.07, .2, .046, .25)): I.tour([(r*p*3.3, 0), (r*p*3.3-.001, .002)], 20, PA, (x*l*2.5, y*p*3.33, .006), ton=C['ardoise']); I.tour([(r*p*3.0, 0), (r*p*3.0-.001, .0015)], 20, PA, (x*l*2.5+r*.35*(f-.5)*2, y*p*3.33, .0083), ton=mel('papier', 'ardoise', .15+.5*f))
        I.bloc((0, -.012, .02), (l+.07, .03, .05), B, .006, ton=nu(I, 'chene'))
    for q in (-1, 1): I.poutre((q*l*.42, -.01, .002), (q*l*.36, .2, p*.8), .022, .022, B, .004, ton=nu(I, 'sombre')); I.poutre((q*l*.36, .235, .012), (q*l*.36, .19, p*.72), .02, .02, B, .004, ton=nu(I, 'sombre'))
def rouleau(I, L=.5, r=.03, lien=None):
    """un parchemin roulé, debout, bien rond ; on voit la spirale en haut"""
    n = 40; tr = 1.6; I.nappe(lambda a, b: ((lambda t, q: (math.cos(t)*q, math.sin(t)*q, b*L))(a*tr*tau, r*(1-.42*a))), n, 4, PA, nu(I, 'parchemin', .85, 1.05), tu=.3, tv=L)
    if lien: I.tour([(r*1.0, 0), (r*1.09, .005), (r*1.0, .01)], 14, TI, (0, 0, L*.6), ton=C[lien], anneau=True); noeud(I, (0, -r*1.08, L*.61), .016, lien)
def carte(I, l=.8, p=.5):
    I.nappe(lambda a, b: ((a-.5)*l, (b-.5)*p, .002+.018*max(0, a-.93)*9+.012*max(0, .06-a)*9), 26, 14, PA, lambda a, b: mel('parchemin', 'kraft', .2+.5*(min(a, 1-a, b, 1-b) < .04)))
    I.tube([((a_-.5)*l, (.35+.18*math.sin(a_*5)-.5)*p, .0036) for a_ in [k/22 for k in range(1, 20)]], .0045, MA, C['bleu'], 5)
    for _ in range(16): x, y = I.us(l*.4), I.us(p*.38); [I.tube([(x+k*.022-.014, y-.008, .0036), (x+k*.022, y+.012, .0036), (x+k*.022+.014, y-.008, .0036)], .0013, MA, C['brun'], 4) for k in range(I.r.randint(1, 3))]
    for _ in range(9): x, y = I.us(l*.4), I.us(p*.38); I.boule((x, y, .003), (.008, .007, .001), MA, 1, ton=C['feuillef'])
def compas(I, L=.2):
    a = .2; I.boule((0, L*.5, .012), .012, ME, 2, ton=C['laiton'])
    for q in (-1, 1): I.tube([(0, L*.5, .01), (q*L*.13, L*.1, .009), (q*L*.24, -L*.45, .004)], [.006, .0055, .0015], ME, C['laiton'], 6)
    I.tube([(-L*.09, L*.24, .01), (L*.09, L*.24, .01)], .003, ME, C['laiton'], 5)
def encrier(I): I.tour([(.034, .001), (.037, .006), (.037, .035), (.02, .046), (.017, .054), (.022, .058), (.021, .064), (.014, .064)], 14, EM, ton=C['encre'])
def plume(I, L=.27): I.tube([(0, -L*.5, .003), (0, L*.5, .03)], [.0012, .0028], MA, C['creme'], 5); I.nappe(lambda a, b: ((a-.5)*.05*math.sin(max(.03, b)*math.pi)**.55, L*(-.2+.72*b), .012+.022*b+.006*abs(a-.5)), 4, 12, MA, lambda a, b: nu(I, 'papier', .9, 1.05))
def lunettes(I): [I.tube([(q*.027+math.cos(i/14*tau)*.021, math.sin(i/14*tau)*.021, .004) for i in range(14)], .0022, ME, C['laiton'], 5, 0, True) for q in (-1, 1)]; I.tube([(-.007, 0, .004), (0, .006, .005), (.007, 0, .004)], .002, ME, C['laiton'], 5, 1)
def sphere(I, r=.2):
    """la sphère armillaire"""
    I.tour([(.09, .001), (.095, .012), (.07, .026), (.03, .036), (.018, .06), (.03, .08), (.014, .1), (.014, .15)], 18, ME, ton=C['laiton']); c = Vector((0, 0, .15+r)); n = 36; rr = [(.0, -.6), (.9, -.6), (1, -.4), (1, .4), (.9, .6), (0, .6)]
    for k, (ax, a, q) in enumerate((('Y', 0, 1), ('X', 80, .97), ('X', -62, .93), ('Y', 62, .89), ('X', 23, 1.12))):
        M = T(c) @ R(math.radians(a), 4, ax); M = M @ R(math.pi/2, 4, 'X') if k == 0 else M; I.tube([M @ Vector((math.cos(i/n*tau)*r*q, math.sin(i/n*tau)*r*q, 0)) for i in range(n)], 1, ME, nu(I, 'laiton', .75, 1.05), sect=[(-.0035, -.011), (.0035, -.011), (.0035, .011), (-.0035, .011)], ferme=True, plat=M.to_3x3() @ Vector((0, 0, 1)))
    I.rond(c-Vector((0, 0, r*1.02)), c+Vector((0, 0, r*1.05)), .004, .004, 6, ME, ton=C['laiton']); I.boule(c, r*.2, EM, 2, ton=C['embleu']); I.boule(c+Vector((r*.55, 0, r*.2)), r*.07, ME, 2, ton=C['cuivre'])
def lampe(I):
    """la lampe à huile en laiton, avec son verre"""
    I.tour([(.07, .001), (.075, .012), (.04, .03), (.03, .045), (.075, .075), (.09, .105), (.078, .135), (.035, .15), (.035, .165), (.05, .172), (.048, .18)], 20, ME, ton=C['laiton']); I.tour([(.036, 0), (.05, .05), (.046, .1), (.028, .15), (.026, .2), (.024, .2)], 16, VE, (0, 0, .178), ton=C['verre']); I.rond((0, 0, .17), (0, 0, .2), .01, .008, 8, MA, ton=C['lin_']); flamme(I, (0, 0, .195), .06)
    for q in (-1, 1): I.tube([(q*.08, 0, .09), (q*.125, 0, .115), (q*.115, 0, .15), (q*.07, 0, .14)], .005, ME, C['laiton'], 6, 2)
# ------------------------------------------------------------------ meubles
def pied_tourne(I, x, y, z0, z1, r=.03, c='chene', q=None): h = z1-z0; I.tour([(r*.75, 0), (r*.9, h*.04), (r*.6, h*.1), (r, h*.22), (r*.75, h*.42), (r*1.15, h*.55), (r*.7, h*.66), (r*1.05, h*.72), (r*1.05, h)], 12, B, (x, y, z0), ton=nu(I, c), dx=0)
def table_simple(I, l=1.9, p=.85, h=.76, c='chene', n=4):
    planche(I, -l/2, l/2, -p/2, p/2, h, .06, c, n, .016); [I.bloc((q*(l/2-.05), 0, h-.032), (.1, p+.012, .064), B, .014, ton=nu(I, c, .8, .95)) for q in (-1, 1)]
    for a in (-1, 1):
        I.bloc((a*l*.38, 0, h-.105), (.11, p*.82, .085), B, .014, ton=nu(I, c)); I.bloc((a*l*.38, 0, .04), (.12, p*.86, .075), B, .016, ton=nu(I, c)); [I.poutre((a*l*.38, b*p*.26, .06), (a*l*.38, b*p*.2, h-.13), .1, .1, B, .016, ton=nu(I, c)) for b in (-1, 1)]
    I.bloc((0, 0, .22), (l*.76, .06, .11), B, .014, ton=nu(I, c))
def banc(I, l=1.7, h=.46, c='chene'):
    planche(I, -l/2, l/2, -.15, .15, h, .055, c, 1, .016); [(I.poutre((a*(l/2-.2), b*.1, .002), (a*(l/2-.26), b*.055, h-.05), .07, .055, B, .012, ton=nu(I, c))) for a in (-1, 1) for b in (-1, 1)]; I.bloc((0, 0, h-.09), (l*.72, .05, .06), B, .01, ton=nu(I, c))
def tabouret(I, r=.17, h=.46, c='chene', n=4):
    I.tour([(r*.9, 0), (r, .008), (r, .03), (r*.93, .042), (.002, .036)], 18, B, (0, 0, h-.042), ton=nu(I, c)); P_ = [(math.cos((i+.5)/n*tau), math.sin((i+.5)/n*tau)) for i in range(n)]
    for a, b in P_: I.rond((a*r*1.02, b*r*1.02, .001), (a*r*.6, b*r*.6, h-.035), .019, .023, 9, B, ton=nu(I, c))
    for i in range(n): k = .42 if i % 2 else .34; a, b = P_[i], P_[(i+1) % n]; q = r*(1.02-.42*k); I.rond((a[0]*q, a[1]*q, h*k), (b[0]*q, b[1]*q, h*k), .011, .011, 7, B, ton=nu(I, c))
def chaise(I, c='chene', h=.95):
    """l'avant vers -y ; le haut du dossier est à (y = .27, z = h)"""
    s = .45; I.bloc((0, 0, s-.02), (.44, .42, .042), B, .014, ton=nu(I, c)); D = [(-1, .17), (1, .17)]
    for q in (-1, 1): pied_tourne(I, q*.18, -.17, .001, s-.04, .023, c); I.poutre((q*.18, .18, .001), (q*.185, .18, s), .038, .038, B, .008, ton=nu(I, c)); I.poutre((q*.19, .185, s-.02), (q*.2, .27, h-.03), .04, .036, B, .008, ton=nu(I, c)); I.boule((q*.2, .272, h-.012), .026, B, 2, ton=nu(I, c)); I.rond((q*.18, -.17, .2), (q*.18, .18, .2), .012, .012, 7, B, ton=nu(I, c))
    I.rond((-.18, 0, .2), (.18, 0, .2), .012, .012, 7, B, ton=nu(I, c)); I.rond((-.18, -.17, .27), (.18, -.17, .27), .012, .012, 7, B, ton=nu(I, c))
    for z, hh, y in ((h-.09, .1, .262), (s+.12, .055, .205)): I.nappe  # (dossier cintré)
    for z, hh, y in ((h-.09, .1, .256), (s+.13, .05, .212)): I.tube([(-.195, y, z), (-.1, y+.022, z), (0, y+.03, z), (.1, y+.022, z), (.195, y, z)], 1, B, nu(I, c), sect=[(-.011, -hh/2), (.011, -hh/2), (.011, hh/2), (-.011, hh/2)], souple=1, plat=(0, 0, 1))
    for i in range(5): x = -.13+i*.065; I.rond((x, .222+.012*(2-abs(i-2)), s+.14), (x, .262+.012*(2-abs(i-2)), h-.12), .0095, .0095, 7, B, ton=nu(I, c))
def comptoir(I, l=3, p=.62, h=.98, c='sombre', cp='chene', n=None):
    """le côté client est devant (-y) ; derrière, il est ouvert, avec une tablette"""
    n = n or max(2, round(l/.55)); planche(I, -l/2-.05, l/2+.05, -p/2-.07, p/2+.02, h, .065, cp, 3, .02); I.bloc((0, -p/2+.02, .06), (l, .05, .12), B, .012, ton=nu(I, c, .7, .85)); I.bloc((0, -p/2+.035, h/2), (l-.04, .02, h-.1), B, .002, ton=nu(I, c, .7, .85)); w = l/n
    for i in range(n+1): I.bloc((-l/2+i*w*(1-.0)+(0 if 0 < i < n else (.04 if i == 0 else -.04)), -p/2+.015, h/2+.02), (.085, .055, h-.17), B, .01, ton=nu(I, c))
    for z in (.155, h-.115): I.bloc((0, -p/2+.017, z), (l, .05, .085), B, .01, ton=nu(I, c))
    for i in range(n): x = -l/2+(i+.5)*w; I.bloc((x, -p/2+.024, h/2+.02), (w-.17, .022, h-.36), B, .012, ton=nu(I, c, .85, 1.05))
    for q in (-1, 1): I.bloc((q*(l/2-.02), .02, h/2-.02), (.04, p-.06, h-.05), B, .008, ton=nu(I, c))
    planche(I, -l/2+.03, l/2-.03, -p/2+.05, p/2-.02, .42, .03, c, 1)
def rayonnage(I, l, h, p=.3, z=(.08, .5, .9, 1.3, 1.7, 2.1), c='chene', fond='sombre', montants=None, corniche=True):
    """le dos est en y = 0, l'avant en y = -p. Renvoie les tablettes (hauteur du dessus, place libre au-dessus)"""
    n = montants or max(1, round(l/1.15)); w = l/n; I.bloc((0, -.012, h/2), (l-.01, .016, h-.02), B, .001, ton=nu(I, fond, .62, .74)); 
    for i in range(int(l/.2)): I.bloc((-l/2+.1+i*(l-.0)/int(l/.2), -.022, h/2), (.006, .006, h-.03), B, .001, ton=nu(I, fond, .4, .5))
    for i in range(n+1): I.bloc((-l/2+i*w+(.019 if i == 0 else -.019 if i == n else 0), -p/2-.008, h/2+.001), (.038, p-.016, h), B, .008, ton=nu(I, c))
    for q in z: I.bloc((0, -p/2-.006, q-.016), (l-.03, p-.02, .032), B, .008, ton=nu(I, c, .85, 1.08)); I.bloc((0, -p+.004, q-.02), (l-.002, .022, .044), B, .007, ton=nu(I, c, .9, 1.1))
    if corniche: I.bloc((0, -p/2-.01, h+.018), (l+.05, p+.04, .036), B, .012, ton=nu(I, c)); 
    I.bloc((0, -p+.012, .03), (l, .02, .06), B, .004, ton=nu(I, c, .7, .85))
    zz = list(z)+[h]; return [(zz[i]+.002, zz[i+1]-zz[i]-.036) for i in range(len(z))], [(-l/2+i*w+.028, -l/2+(i+1)*w-.028) for i in range(n)]
def tiroirs(I, l, h, p=.34, nx=4, nz=6, c='rouge', poignee='laiton', ouvert=None, dedans='lin_'):
    """un meuble à petits tiroirs ; ouvert = (colonne, rang) d'un tiroir tiré"""
    I.bloc((0, -p/2+.004, h/2), (l, p-.012, h), B, .008, ton=nu(I, c, .55, .65)); planche(I, -l/2-.02, l/2+.02, -p-.02, 0, h+.034, .032, c); w, k = (l-.05)/nx, (h-.07)/nz
    for i in range(nx):
        for j in range(nz):
            x, z = -l/2+.025+(i+.5)*w, .045+(j+.5)*k; o = .17 if ouvert == (i, j) else 0; I.bloc((x, -p-.002-o, z), (w-.016, .024, k-.016), B, .006, ton=nu(I, c, .85, 1.15)); I.tour([(.026, 0), (.024, .006), (.012, .018)], 10, ME, (x, -p-.015-o, z+.004), ton=nu(I, poignee), ang=0) if False else I.tube([(x-.024, -p-.014-o, z+.008), (x-.018, -p-.03-o, z-.004), (x, -p-.035-o, z-.008), (x+.018, -p-.03-o, z-.004), (x+.024, -p-.014-o, z+.008)], [.004, .006, .007, .006, .004], ME, nu(I, poignee), 6, 1)
            if o:
                [I.bloc((x+q*(w/2-.016), -p-o/2+.004, z-.005), (.01, o-.004, k-.03), B, .001, ton=nu(I, c, .7, .8)) for q in (-1, 1)]; I.bloc((x, -p-o/2+.004, z-k/2+.02), (w-.03, o, .008), B, .001, ton=nu(I, c, .7, .8)); [sachet(I, .028, .06, x+q*.045, -p-o/2, z-k/2+.026) for q in (-1, 0, 1) if w > .14 or q]
def sachet(I, r=.045, h=.1, x=0, y=0, z=0, c='lin_', lien='brun'):
    I.tour([(r*.7, .001), (r, h*.2), (r*.98, h*.42), (r*.42, h*.68), (r*.34, h*.74), (r*.62, h*.95), (r*.5, h), (r*.2, h*.8)], 12, TI, (x, y, z), ton=nu(I, c, .85, 1.02)); I.tour([(r*.42, 0), (r*.46, h*.03), (r*.42, h*.06)], 10, TI, (x, y, z+h*.68), ton=C[lien])
def paquet(I, l=.17, p=.12, h=.1, c='kraft', lien='lin_'):
    if getattr(I, 'terre', False): return __import__('objets3').ballot(I, l, p, h)
    I.bloc((0, 0, h/2+.001), (l, p, h), PA, .008, ton=nu(I, c, .85, 1.05)); I.tube([(0, -p/2-.002, .002), (0, -p/2-.002, h+.003), (0, p/2+.002, h+.003), (0, p/2+.002, .002)], .0025, TI, C[lien], 5); I.tube([(-l/2-.002, 0, .002), (-l/2-.002, 0, h+.003), (l/2+.002, 0, h+.003), (l/2+.002, 0, .002)], .0025, TI, C[lien], 5); noeud(I, (0, 0, h+.006), .018, lien)
def coffre(I, l=.95, p=.5, h=.46, ouvert=True, c='rouge'):
    planche(I, -l/2+.01, l/2-.01, -p/2+.01, p/2-.01, .05, .04, c); e = .03
    for q in (-1, 1):
        for k in range(3): z0, z1 = .02+k*(h-.02)/3, .02+(k+1)*(h-.02)/3; I.bloc((0, q*(p/2-e/2), (z0+z1)/2), (l, e, z1-z0-.004), B, .007, ton=nu(I, c)); I.bloc((q*(l/2-e/2), 0, (z0+z1)/2), (e, p-2*e, z1-z0-.004), B, .007, ton=nu(I, c))
        for r_ in (-1, 1): I.bloc((q*(l/2-.02), r_*(p/2-.02), h/2+.01), (.06, .06, h+.002), ME, .008, ton=nu(I, 'fer')); clou(I, q*(l/2-.02), r_*(p/2+.012), h*.25, d=(0, 1, 0)); clou(I, q*(l/2-.02), r_*(p/2+.012), h*.75, d=(0, 1, 0))
    M = T((0, p/2, h+.006)) @ R(math.radians(104 if ouvert else 0)*-1, 4, 'X')
    with I.dans(M): [I.bloc((0, -p/2+(k-1)*p/3, .05+.03*(k == 1)), (l+.02, p/3+.004, .035), B, .008, ((1-k)*.35, 0, 0), ton=nu(I, c)) for k in range(3)]; [I.bloc((q*(l/2-.005), -p/2, .03), (.03, p-.02, .055), B, .006, ton=nu(I, c, .8, .95)) for q in (-1, 1)]; [I.bloc((q*l*.3, -p/2+(k-1)*p/3, .07+.03*(k == 1)), (.05, p/3+.006, .008), ME, .002, ((1-k)*.35, 0, 0), ton=nu(I, 'fer')) for q in (-1, 1) for k in range(3)]
    I.bloc((0, -p/2-.01, h-.07), (.08, .015, .1), ME, .004, ton=C['laiton'])
def lit(I, l=1.0, L=1.95, c='chene', couv='marine', gal='parchemin'):
    """la tête vers +y"""
    for q in (-1, 1): [I.poutre((q*(l/2), b*(L/2), .001), (q*(l/2), b*(L/2), 1.0 if b > 0 else .72), .075, .075, B, .012, ton=nu(I, c)) for b in (-1, 1)]; [I.boule((q*l/2, b*L/2, (1.0 if b > 0 else .72)+.035), .048, B, 2, ton=nu(I, c)) for b in (-1, 1)]; I.bloc((q*l/2, 0, .34), (.045, L-.06, .16), B, .012, ton=nu(I, c))
    for b, z0, z1 in ((1, .4, .92), (-1, .4, .64)): n = 5; [I.bloc((-l/2+.07+(i+.5)*(l-.14)/n, b*L/2, (z0+z1)/2), ((l-.14)/n-.006, .025, z1-z0), B, .006, ton=nu(I, c)) for i in range(n)]; I.bloc((0, b*L/2, z1), (l-.05, .05, .07), B, .014, ton=nu(I, c))
    I.bloc((0, 0, .43), (l-.07, L-.1, .16), TI, .05, ton=C['creme'])
    with I.dans(T((-.0, L/2-.27, .515)) @ R(.22, 4, 'X')): coussin(I, l*.72, .4, .17)
    # l'édredon : matelassé, il retombe des deux côtés
    W = l+.34
    def g(a, b): s = (a-.5)*W; e = abs(s)-(l/2-.02); y = -L/2+.05+b*(L*.68); f = .5+.5*math.cos(a*26)*math.cos(b*30); z = .545+.022*f+.012*math.sin(b*7+a*4); 
    def g(a, b):
        s = (a-.5)*W; e = abs(s)-(l/2+.012); y = -L/2+.06+b*L*.66; f = abs(math.sin(a*13))**.5*abs(math.sin(b*15))**.5
        if e <= 0: return (s, y, .522+.03*f+.01*math.sin(b*7+a*4))
        return (math.copysign(l/2+.038+.012*f, s), y, .53-e*1.0+.004*math.sin(b*20))
    I.nappe(g, 52, 60, TI, lambda a, b: C[gal] if b > .955 or abs(a-.5) > .485 else mel(couv, 'bleu', .5+.5*math.sin(int(a*8)*3.1+int(b*10)*1.7)), tu=W, tv=L*.66)
def escabeau(I, c='chene'):
    for q in (-1, 1): I.poutre((q*.2, -.24, .001), (q*.17, .1, .72), .04, .07, B, .01, ton=nu(I, c)); I.poutre((q*.2, .32, .001), (q*.17, .13, .7), .035, .05, B, .01, ton=nu(I, c))
    for k, z in enumerate((.24, .48, .74)): y = -.24+.34*z/.72+(-.02 if k < 2 else .02); I.bloc((0, y, z), (.42, .22 if k < 2 else .25, .035), B, .01, ton=nu(I, c))
def sabots(I, c='clair'):
    for q in (-1, 1):
        with I.dans(T((q*.065, q*.03, 0)) @ R(q*.12, 4, 'Z')): I.boule((0, -.05, .04), (.05, .085, .045), B, 3, ton=nu(I, c)); I.boule((0, -.13, .055), (.026, .04, .03), B, 2, ton=nu(I, c)); I.tour([(.04, 0), (.05, .03), (.046, .075), (.038, .075), (.036, .02)], 14, B, (0, .055, .001), ton=nu(I, c)); I.tour([(.034, 0), (.002, .001)], 12, MA, (0, .055, .06), ton=C['noir'])
# ------------------------------------------------------------------ lumières
def lanterne(I, h=.34, r=.1, pendu=0, c='brun'):
    """jamais deux fois la même lanterne ; pendu > 0 : l'origine est en haut, au bout d'une chaîne de cette longueur"""
    q = unique(I, 'lanterne', cotes=(4, 5, 6, 8, 12), forme=('evasee', 'droite', 'ventrue', 'pincee'), toit=('cloche', 'pointu', 'pagode', 'plat'), barres=(1, 2, 3, 0), metal=('cuivre', 'fer', 'laiton', 'vert', 'rouge_', 'embleu', 'brun')); n = q['cotes']; o = T((0, 0, -pendu-h-.09)) if pendu else Matrix.Identity(4); m = q['metal']; k = C['fer'] if c == 'fer' else nu(I, m, .3, .4) if m == 'cuivre' else nu(I, m, .55, .7) if m == 'laiton' else nu(I, m, .5, .7)
    pr = {'evasee':(.82, .9, .98), 'droite':(.9, .9, .9), 'ventrue':(.72, 1.06, .78), 'pincee':(.98, .8, .94)}[q['forme']]; rr = lambda t: pr[0]*(1-t)**2+2*pr[1]*t*(1-t)+pr[2]*t*t if q['forme'] != 'droite' else pr[0]
    with I.dans(o):
        I.tour([(r*.8, 0), (r*1.04, .012), (r*1.0, .03)], n, ME, ton=k, lisse=False); I.tour([(r*rr(t)*.96, .03+(h*.7-.03)*t) for t in (0, .25, .5, .75, 1)], n, FE, ton=(.62, .3, .09), lisse=False)
        P_ = lambda i, t: (math.cos(i/n*tau)*r*(rr(t)+.03), math.sin(i/n*tau)*r*(rr(t)+.03), .02+(h*.72-.02)*t); pas = 1 if n < 8 else 2
        for i in range(0, n, pas): I.tube([P_(i, t) for t in (0, .25, .5, .75, 1)], .0075, ME, k, 6); [I.rond(P_(i, t), P_(i+pas, t), .006, .006, 5, ME, ton=k) if n < 8 else [I.rond(P_(i+j, t), P_(i+j+1, t), .006, .006, 5, ME, ton=k) for j in range(pas)] for t in {0:(), 1:(.5,), 2:(.34, .67), 3:(.25, .5, .75)}[q['barres']]]
        tt = {'cloche':[(1.18, .72), (1.2, .75), (.8, .88), (.36, .98), (.36, 1.05), (.5, 1.07), (.12, 1.16)], 'pointu':[(1.12, .71), (1.16, .74), (.62, .92), (.22, 1.1), (.1, 1.16)], 'pagode':[(1.3, .7), (1.22, .75), (.78, .8), (.84, .85), (.8, .88), (.42, .96), (.2, 1.09), (.12, 1.16)], 'plat':[(1.1, .71), (1.14, .73), (1.1, .78), (.7, .82), (.62, .96), (.7, .98), (.3, 1.04), (.12, 1.16)]}[q['toit']]
        I.tour([(r*x, h*z) for x, z in tt], n if n > 6 else n*2 if q['toit'] == 'cloche' else n, ME, ton=k, lisse=n > 6); I.tube([(math.cos(i/12*tau)*.024, 0, h*1.16+.022+math.sin(i/12*tau)*.024) for i in range(12)], .0045, ME, k, 6, 0, True)
    if pendu: chaine(I, (0, 0, 0), (0, 0, -pendu-.03))
def chaine(I, a, b, r=.014):
    a, b = Vector(a), Vector(b); d = b-a; n = max(1, int(d.length/(r*2.3))); D = d.normalized(); X = D.orthogonal().normalized(); Y = D.cross(X)
    for i in range(n): c = a+d*(i+.5)/n; w = X if i % 2 else Y; I.tube([c+w*math.cos(k/8*tau)*r*.75+D*math.sin(k/8*tau)*r*1.5 for k in range(8)], r*.24, ME, C['fer'], 5, 0, True)
def potence(I):
    """une lanterne accrochée au mur ; le mur est en y = 0"""
    I.bloc((0, -.012, .1), (.05, .02, .26), ME, .005, ton=C['fer']); I.tube([(0, -.02, .02), (0, -.13, .12), (0, -.2, .17)], .009, ME, C['fer'], 7, 2); I.tube([(0, -.02, .19), (0, -.2, .19), (0, -.225, .175), (0, -.215, .155)], .009, ME, C['fer'], 7, 2)
    with I.dans(T((0, -.2, .182))): lanterne(I, .27, .078, .02, 'fer')
def lustre(I, r=.42, n=6, ch=.6):
    """l'origine est au crochet, sous la poutre"""
    z = -ch; m = 40; I.tube([(math.cos(i/m*tau)*r, math.sin(i/m*tau)*r, z) for i in range(m)], 1, ME, C['noir'], sect=[(-.012, -.028), (.012, -.028), (.012, .028), (-.012, .028)], ferme=True, plat=(0, 0, 1)); I.tour([(.03, 0), (.045, .02), (.03, .045)], 10, ME, (0, 0, -.06), ton=C['fer'])
    for i in range(3): a = i/3*tau+.3; chaine(I, (math.cos(a)*.02, math.sin(a)*.02, -.05), (math.cos(a)*r, math.sin(a)*r, z+.03), .017)
    for i in range(n):
        a = i/n*tau
        with I.dans(T((math.cos(a)*r, math.sin(a)*r, z+.02))): I.tour([(.02, 0), (.05, .02), (.054, .034), (.046, .034), (.02, .02)], 14, ME, ton=C['fer']); I.dans  # la coupelle
        with I.dans(T((math.cos(a)*r, math.sin(a)*r, z+.04))): bougie(I, I.r.uniform(.11, .16), .022, False)
# ------------------------------------------------------------------ plantes
def bouquet_pendu(I, quoi='lavande', L=.42):
    """la tête en bas, pendu à l'origine"""
    I.tube([(0, 0, 0), (0, 0, -.05)], .004, TI, C['lin_'], 5); k = {'lavande':('lavande', 'sauge'), 'souci':('jaune', 'feuille'), 'sauge':('sauge', 'sauge'), 'thym':('feuille', 'feuillef'), 'olivier':('sauge', 'feuillef'), 'baies':('baie', 'feuillef')}[quoi]; n = 15
    I.tour([(.024, 0), (.019, .035), (.021, .06), (.012, .11)][::-1] if False else [(.012, 0), (.021, .05), (.019, .075), (.026, .11)], 9, MA, (0, 0, -.15), ton=nu(I, 'racine', .6, .8)); I.tour([(.023, 0), (.026, .01), (.023, .026)], 10, TI, (0, 0, -.105), ton=C['lin_'])
    for i in range(n):
        a = i*2.4; q = math.sqrt((i+.5)/n); e = L*I.r.uniform(.82, 1); w = .115*q*L/.42; p0, p1 = Vector((math.cos(a)*.01, math.sin(a)*.01, -.13)), Vector((math.cos(a)*w, math.sin(a)*w, -.05-e)); m = (p0+p1)/2+Vector((math.cos(a)*w*.12, math.sin(a)*w*.12, 0)); I.tube([p0, m, p1], .0022, MA, nu(I, k[1], .6, .9), 4, 1); at = lambda t: p0.lerp(p1, t)
        if quoi == 'lavande': [I.boule(at(.52+.48*j/8)+Vector((I.us(.006), I.us(.006), 0)), (.0085, .0085, .012), MA, 1, ton=nu(I, k[0], .7, 1.25)) for j in range(9)]
        elif quoi == 'souci': fleur(I, p1, .026, k[0], 8, (p1-m)); [feuille(I, at(t), (I.us(1), I.us(1), -.7), .05, .018, k[1]) for t in (.4, .6, .75)]
        elif quoi == 'baies': [feuille(I, at(t), (I.us(1), I.us(1), -.7), .05, .022, k[1]) for t in (.35, .55, .75)]; [I.boule(p1+Vector((I.us(.018), I.us(.018), I.us(.02))), .0085, EM, 1, ton=nu(I, 'baie')) for _ in range(4)]
        else: l, w_ = {'sauge':(.085, .034), 'thym':(.035, .014), 'olivier':(.075, .016)}[quoi]; [feuille(I, at(.3+.7*j/9), (math.cos(a+j*2.1)*.8, math.sin(a+j*2.1)*.8, -1), l*I.r.uniform(.8, 1.15), w_, k[0]) for j in range(10)]
def bouquet(I, quoi='lavande', h=.3, n=16, e=.1):
    """des tiges dans un vase dont le col est à l'origine"""
    for i in range(n):
        a = i*2.4; q = math.sqrt((i+.5)/n); hh = h*I.r.uniform(.75, 1.05); p = Vector((math.cos(a)*e*q, math.sin(a)*e*q, hh)); m = Vector((p.x*.35, p.y*.35, hh*.5)); I.tube([(p.x*.1, p.y*.1, -.03), m, p], .0025, MA, nu(I, 'feuillef'), 4, 1)
        if quoi == 'lavande': [I.boule(m.lerp(p, .35+.65*j/7), (.009, .009, .013), MA, 1, ton=nu(I, 'lavande', .7, 1.25)) for j in range(8)]
        else: fleur(I, p, I.r.uniform(.022, .032), quoi, 8, (p-m)+Vector((0, -.08, 0)))
        [feuille(I, m*t+Vector((0, 0, 0)), (math.cos(a+t*5), math.sin(a+t*5), .5), .055, .016, 'feuille') for t in (.6, 1)]
def touffe(I, r=.13, h=.16, n=40, c='feuille', l=.05, fl=None):
    """une plante en boule, dans un pot dont le bord est à l'origine"""
    for i in range(n):
        a = i*2.4; q = math.sqrt((i+.5)/n); z = h*(1-q*q*.6)*I.r.uniform(.6, 1); p = Vector((math.cos(a)*r*q, math.sin(a)*r*q, z))
        if i % 3 == 0: I.tube([(p.x*.2, p.y*.2, -.02), p], .002, MA, nu(I, 'feuillef', .7, .9), 4)
        [feuille(I, p-Vector((p.x, p.y, z))*(.18*j), (math.cos(a+j*2.2)*1.2, math.sin(a+j*2.2)*1.2, .55), l*I.r.uniform(.7, 1.1), l*.45, c) for j in range(3)]
        if fl and i % 4 == 0: fleur(I, p+Vector((0, 0, .02)), .02, fl, 6)
def pot_plante(I, r=.1, h=.15, c='terre', pl='feuille', fl=None, t=1.0):
    I.tour([(r*.66, .001), (r*.94, h*.82), (r*1.06, h*.83), (r*1.06, h), (r*.92, h), (r*.86, h*.8), (.002, h*.8)], 16, P, ton=nu(I, c)); I.tour([(r*.88, 0), (.002, .006)], 12, MA, (0, 0, h*.86), ton=C['charbon'])
    with I.dans(T((0, 0, h))): touffe(I, r*1.35*t, r*1.8*t, 34, pl, r*.52, fl)
def lierre(I, pts, n=None, c='feuille', l=.065):
    """une tige qui court et des feuilles en cœur"""
    P_ = [Vector(p) for p in pts]; L = sum((b-a).length for a, b in zip(P_, P_[1:])); I.tube(P_, .0032, MA, nu(I, 'feuillef'), 5, 2); n = n or int(L/.045); k = 0
    for i in range(n):
        s = (i+.5)/n*L; j = 0
        while j < len(P_)-2 and s > (P_[j+1]-P_[j]).length: s -= (P_[j+1]-P_[j]).length; j += 1
        d = (P_[j+1]-P_[j]).normalized(); p = P_[j]+d*s; feuille(I, p, Vector((I.us(1), -abs(I.us(1))-.25, -.55+I.us(.4))), l*I.r.uniform(.65, 1.1), l*.72, c, haut=(0, -.6, .8))
# ------------------------------------------------------------------ l'herboriste
def balance(I, h=.52, l=.5, plein='souci'):
    I.bloc((0, 0, .03), (l*.72, .2, .05), B, .014, ton=nu(I, 'sombre')); I.bloc((0, 0, .066), (l*.4, .13, .024), ME, .01, ton=C['laiton']); [I.boule((x, y, .006), .016, ME, 1, ton=C['laiton']) for x in (-l*.31, l*.31) for y in (-.075, .075)]
    I.tour([(.03, 0), (.036, .02), (.018, .05), (.026, .09), (.014, .14), (.014, h*.6), (.024, h*.64), (.016, h*.68), (.022, h*.78), (.012, h*.84), (.02, h*.88), (.003, h*.96)], 16, ME, (0, 0, .076), ton=C['laiton']); z = .076+h*.74; d = .03
    I.tube([(-l/2, 0, z-d+.012), (-l*.36, 0, z-d+.03), (-l*.2, 0, z-.012), (0, 0, z+.012), (l*.2, 0, z+.012), (l*.36, 0, z+d+.02), (l/2, 0, z+d+.002)], [.006, .009, .009, .013, .009, .009, .006], ME, C['laiton'], 8, 2)
    for q, dz in ((-1, -d), (1, d)):
        x, zz = q*l/2, z+dz; zp = zz-h*.56; [chaine(I, (x, 0, zz), (x+math.cos(a)*.105, math.sin(a)*.105, zp+.018), .0065) for a in (.5, 2.6, 4.7)]; I.tour([(.03, 0), (.08, .007), (.112, .024), (.108, .026), (.075, .012), (.002, .008)], 22, ME, (x, 0, zp), ton=C['laiton'])
        if q < 0 and plein: [fleur(I, (x+math.cos(i*2.4)*.075*math.sqrt(i/34), math.sin(i*2.4)*.075*math.sqrt(i/34), zp+.02+.035*(1-i/34)), .019, plein, 8, (I.us(.6), I.us(.6), 1)) for i in range(34)]
def poids(I, s=1.0): I.tour([(.02*s, .001), (.022*s, .004), (.022*s, .03*s), (.017*s, .036*s), (.008*s, .04*s), (.007*s, .046*s), (.013*s, .055*s), (.002, .063*s)], 14, ME, ton=C['laiton'])
def boite_poids(I):
    l, p, h = .26, .15, .075; [I.bloc((0, q*(p/2-.006), h/2), (l, .012, h), B, .003, ton=nu(I, 'rouge')) for q in (-1, 1)]; [I.bloc((q*(l/2-.006), 0, h/2), (.012, p-.024, h), B, .003, ton=nu(I, 'rouge')) for q in (-1, 1)]; I.bloc((0, 0, .016), (l-.02, p-.02, .03), TI, .002, ton=mel('lavande', 'noir', .72))
    with I.dans(T((0, p/2, h)) @ R(math.radians(-108), 4, 'X')): I.bloc((0, -p/2, .012), (l, p, .012), B, .003, ton=nu(I, 'rouge')); I.bloc((0, -p/2, .004), (l-.024, p-.024, .006), TI, .001, ton=mel('lavande', 'noir', .72)); [I.bloc((0, -.006+q*(p-.012)*-1, .002), (l, .012, .024), B, .003, ton=nu(I, 'rouge')) for q in (0, 1)]
    for i, s in enumerate((1.35, 1.1, .85, .7, .55)):
        with I.dans(T((-.095+i*.046+.004*i*0, .012 if i % 2 else -.022, .032))): poids(I, s)
    I.bloc((0, -p/2-.003, h-.018), (.03, .006, .03), ME, .002, ton=C['laiton'])
def mortier(I, r=.12): h = r*1.15; I.tour([(r*.62, .001), (r*.66, h*.1), (r*.52, h*.18), (r*.9, h*.5), (r*1.02, h*.96), (r*.98, h), (r*.84, h), (r*.72, h*.55), (r*.3, h*.3), (.002, h*.28)], 20, P, ton=nu(I, 'ardoise')); I.rond((r*.1, 0, h*.36), (-r*.75, .0, h*1.75), r*.17, r*.11, 12, P, ton=nu(I, 'ardoise', .85, .95)); I.boule((-r*.78, 0, h*1.8), r*.15, P, 2, ton=nu(I, 'ardoise', .85, .95))
def cornet(I, c='lavande'):
    """un cornet de papier couché, la lavande qui en sort"""
    L, r = .26, .07; M = T((0, 0, r*.98)) @ R(math.radians(90), 4, 'Y') @ R(math.radians(-14)*0, 4, 'X')
    with I.dans(T((0, 0, .0))): I.nappe(lambda a, b: ((lambda q, t: (-L/2+b*L, math.cos(t)*q, r*.97*(1-b)+.004+math.sin(t)*q))(r*(1-b)+.0015, a*tau*1.08)), 26, 8, PA, nu(I, 'kraft', .95, 1.05), tu=.4, tv=L)
    for i in range(150): d = I.r.random(); s = I.r.betavariate(1.2, 2.6) if False else abs(I.r.gauss(0, .5)); x = -L/2+.035-s*.2; w = .05+.05*min(1, s); y = I.us(w); z = .004+max(0, .05*(1-s*1.5))*I.r.random(); I.boule((x, y, z), (.004, .0036, .0058), MA, 1, ton=nu(I, c, .6, 1.3))
def bobine(I): I.tour([(.034, .001), (.034, .012), (.018, .013), (.018, .075), (.034, .076), (.034, .088)], 14, B, ton=nu(I, 'clair')); I.tour([(.022, 0), (.028, .01), (.028, .05), (.022, .06)], 14, TI, (0, 0, .014), ton=C['lin_'])
def cote(I, fl=True):
    """la hotte de cueillette, posée contre le mur"""
    with I.dans(R(.1, 4, 'X')):
        I.tour([(.13, .001), (.14, .02), (.2, .5), (.185, .5), (.12, .03), (.002, .03)], 20, OS, ton=nu(I, 'racine')); n = 36; [I.tube([(math.cos(i/n*tau)*q, math.sin(i/n*tau)*q, z+.006*math.sin(i*2.6)) for i in range(n)], .012, OS, nu(I, 'racine'), 6, 0, True) for z, q in ((.5, .195), (.27, .172), (.02, .142))]
        for x in (-.085, .085): I.tube([(x, -.142, .02), (x*1.2, -.2, .47)], 1, CU, C['cuirf'], sect=[(-.022, -.003), (.022, -.003), (.022, .003), (-.022, .003)], plat=(0, -1, 0))
        I.tube([(.17, 0, .47), (.27, -.05, .33), (.25, -.05, .14), (.15, 0, .06)], 1, CU, C['cuir'], sect=[(-.02, -.003), (.02, -.003), (.02, .003), (-.02, .003)], souple=3, plat=(1, 0, 0))
        if fl:
            with I.dans(T((0, 0, .47))): touffe(I, .2, .26, 44, 'feuille', .08); [I.dans for _ in ()]
            with I.dans(T((-.05, .02, .5))): bouquet(I, 'lavande', .26, 10, .12)
# ------------------------------------------------------------------ la forge
def enclume(I, l=.78):
    """sur son billot : la table est à z = 0 en bas du pied"""
    k = l/.78; s = lambda *q: tuple(v*k for v in q); t = nu(I, 'fer', .8, .95); I.bloc(s(0, 0, .035), s(.44, .26, .07), ME, .018*k, ton=t); I.bloc(s(0, 0, .11), s(.34, .19, .09), ME, .02*k, ton=t, haut=(.62, .62)); I.bloc(s(0, 0, .185), s(.22, .115, .1), ME, .015*k, ton=t); I.bloc(s(.0, 0, .255), s(.3, .125, .07), ME, .015*k, ton=t, haut=(1.35, 1.12)); I.bloc(s(-.03, 0, .32), s(.46, .145, .085), ME, .012*k, ton=nu(I, 'fer', .95, 1.1))
    I.tube([s(.19, 0, .325), s(.28, 0, .33), s(.37, 0, .342), s(.45, 0, .356), s(.5, 0, .365)], [.062*k, .058*k, .044*k, .024*k, .006*k], ME, nu(I, 'fer', .95, 1.1), 12, 2); I.bloc(s(-.3, 0, .335), s(.1, .13, .05), ME, .01*k, ton=t); I.bloc(s(-.235, .03, .3632), s(.026, .026, .003), MA, .0005, ton=C['noir'])
def billot(I, r=.42, h=.5):
    with I.gauchi(.016, 2.4):
        n = 20; I.tour([(r*1.0, .001), (r*1.03, h*.1), (r, h*.6), (r*.98, h*.95), (r*.94, h)], n, B, ton=[k for _ in range(4) for k in DOUVES(I, n, 'chene')]+[C['chene'], C['clair']], lisse=True); [I.tour([(r*.36*k, -.002), (r*.36*k+.005, .0012), (r*.36*k-.005, .0012)], 26, B, (.02, .01, h), ton=nu(I, 'chene', .55, .75), anneau=True) for k in (.35, .8, 1.3, 1.8, 2.3)]
        for z in (.2, .82): I.tour([(r*.98, 0), (r*1.045, 0), (r*1.045, .06), (r*.98, .06)], n*2, ME, (0, 0, h*z-.03), ton=nu(I, 'fer'), anneau=True); [I.boule((math.cos(a)*r*1.04, math.sin(a)*r*1.04, h*z), .015, ME, 1, ton=C['fer']) for a in [i/10*tau for i in range(10)]]
        for _ in range(6): a = I.r.uniform(0, tau); q = r*I.r.uniform(.3, .85); I.bloc((math.cos(a)*q, math.sin(a)*q, h+.001), (.004, r*.3, .002), MA, .0005, (0, 0, a), ton=C['noir'])
def fer(I, k=1.0, c='fer', m=ME, e=.013):
    """un fer à cheval à plat, ouvert vers -y"""
    P_ = [(.045, -.075), (.066, -.03), (.066, .02), (.045, .058), (0, .078), (-.045, .058), (-.066, .02), (-.066, -.03), (-.045, -.075)]; t = nu(I, c); I.tube([(x*k, y*k, e*k/2+.0005) for x, y in P_], 1, m, t, sect=[(-.0125*k, -e*k/2), (.0125*k, -e*k/2), (.0125*k, e*k/2), (-.0125*k, e*k/2)], souple=2, plat=(0, 0, 1)); [I.boule((x*k, y*k, e*k), (.0035*k,)*3, MA, 1, ton=C['noir'] if m == ME else C['brun']) for x, y in ((.064, -.02), (.062, .02), (.045, .055), (-.064, -.02), (-.062, .02), (-.045, .055))]
def marteau(I, L=.36, t=.06, c='chene'):
    """le manche le long de y, la tête en +y, posé à plat"""
    I.tube([(0, -L*.55, t*.5), (0, -L*.2, t*.5), (0, L*.3, t*.5), (0, L*.52, t*.5)], [t*.3, t*.25, t*.2, t*.22], B, nu(I, c), 9, 1); I.bloc((0, L*.45, t*.5), (t*2.4, t*.92, t*.95), ME, t*.14, ton=nu(I, 'fer')); I.bloc((t*1.25, L*.45, t*.5), (t*.3, t*1.0, t*1.03), ME, t*.12, ton=nu(I, 'fer', 1, 1.3))
def tenaille(I, L=.55, rouge=False, ouv=.05):
    """à plat, les mâchoires vers +y"""
    for q in (-1, 1): I.tube([(q*ouv*.9, -L*.6, .012), (q*ouv*.75, -L*.2, .012), (q*.014, L*.16, .012+q*.004), (-q*.03, L*.26, .012), (-q*.032, L*.33, .012), (-q*.006, L*.4, .012)], [.0085, .009, .012, .013, .012, .009], ME, nu(I, 'fer'), 8, 2)
    I.rond((0, L*.16, .0), (0, L*.16, .027), .013, .012, 9, ME, ton=nu(I, 'fer', 1.1, 1.3))
def rateau(I, l, c='chene'): I.bloc((0, -.018, 0), (l, .034, .075), B, .01, ton=nu(I, c)); [clou(I, x, -.037, 0) for x in (-l/2+.05, l/2-.05)]
def fers_au_mur(I, n=4, k=1.4, l=None):
    l = l or n*.155*k+.08; rateau(I, l)
    for i in range(n):
        x = (i-(n-1)/2)*.155*k; I.rond((x, -.03, .012), (x, -.075, .024), .006, .006, 6, ME, ton=C['fer'])
        with I.dans(T((x, -.05, .024-.078*k+.012*k)) @ R(math.pi/2, 4, 'X') @ R(I.us(.05), 4, 'Z')): fer(I, k*I.r.uniform(.94, 1.03))
def marteaux_au_mur(I, tailles=(.8, .95, 1.1, 1.3, 1.5)):
    """pendus par la tête sur une double tringle, du plus petit au plus grand"""
    W = sum(.12*t+.05 for t in tailles); l = W+.1; I.bloc((0, -.05, 0), (l, .09, .035), B, .01, ton=nu(I, 'chene')); I.bloc((0, -.012, .03), (l, .022, .12), B, .008, ton=nu(I, 'chene')); x = -W/2
    for t in tailles:
        w = .12*t+.05; k = .05*t; L = .27*t+.08; cx = x+w/2; x += w; I.tube([(cx, -.055, .022), (cx, -.055, -L)], [k*.24, k*.32], B, nu(I, 'clair'), 9); I.bloc((cx, -.055, .02+k*.5), (k*2.5, k*1.0, k), ME, k*.15, ton=nu(I, 'fer')); I.bloc((cx+k*1.28, -.055, .02+k*.5), (k*.26, k*1.1, k*1.1), ME, k*.12, ton=nu(I, 'fer', 1.1, 1.3))
def pinces_au_mur(I, n=6):
    l = n*.115+.1; rateau(I, l)
    for i in range(n):
        x = (i-(n-1)/2)*.115; I.rond((x, -.03, .01), (x, -.09, .018), .006, .006, 6, ME, ton=C['fer'])
        with I.dans(T((x, -.085, -.13)) @ R(math.pi/2, 4, 'X') @ R(math.pi*0, 4, 'Z')): tenaille(I, I.r.uniform(.44, .56), ouv=.032)
def limes_au_mur(I, n=6):
    l = n*.075+.08; rateau(I, l)
    for i in range(n): x = (i-(n-1)/2)*.075; L = I.r.uniform(.26, .4); I.tour([(.012, 0), (.017, .03), (.015, .08), (.01, .11)], 9, B, (x, -.052, .03), ton=nu(I, 'chene')); I.bloc((x, -.052, .03-L/2), (.022+.008*(i % 3 == 0), .009, L), ME, .002, haut=(1, 1), ton=nu(I, 'fer', .9, 1.3))
def tablier(I, l=.52, h=.95, c='cuir'):
    """pendu à un clou à l'origine, contre le mur (y = 0)"""
    I.rond((0, 0, .0), (0, -.07, .012), .009, .011, 8, ME, ton=C['fer']); lar = lambda b: l*(.42+.58*min(1, max(0, b-.12)*2.6)); k = nu(I, c, .9, 1.05)
    I.nappe(lambda a, b: ((a-.5)*lar(b)*(1-.1*math.sin(b*3)), -.05-.028*math.sin(a*math.pi*3+1)*(.3+b)-.02*b, -.2-b*h), 22, 22, CU, lambda a, b: mel(k, 'cuirf', .55) if min(a, 1-a) < .05 or b > .96 or b < .03 else k, tu=l, tv=h)
    for q in (-1, 1): I.tube([(q*l*.17, -.052, -.2), (q*.05, -.05, -.05), (0, -.055, .018)], 1, CU, C['cuirf'], sect=[(-.014, -.003), (.014, -.003), (.014, .003), (-.014, .003)], souple=2, plat=(0, -1, 0))
    I.nappe(lambda a, b: ((a-.5)*l*.6, -.092-.012*math.sin(a*math.pi)-.02*(.55+.25*b), -.2-(.5+.26*b)*h), 8, 5, CU, lambda a, b: mel(k, 'cuirf', .6) if b < .16 or min(a, 1-a) < .08 else mel(k, 'cuirf', .15), tu=.3, tv=.25)
def soufflet(I, L=1.25, l=.62):
    """le grand soufflet : le bec vers -x, à z = 0"""
    n = 7; e0 = .52; S = lambda s, q: (s*L, q)
    def cont(b): return .05+(l/2-.05)*min(1, (b*1.9))**.8*(1 if b < .82 else math.sqrt(max(.05, 1-((b-.82)/.2)**2)))
    for q, a in ((-1, -.17), (1, .2)):          # les deux planches
        with I.dans(T((0, 0, q*.035)) @ R(-a, 4, 'Y')): 
            k = nu(I, 'chene'); V = [(b*L, s*cont(b), z) for z in (-.02, .02) for s, bs in ((-1, [i/12 for i in range(13)]), (1, [i/12 for i in range(12, -1, -1)])) for b in bs]; m = len(V)//2; I.ajoute(V, [list(range(m))[::-1], [m+i for i in range(m)]]+[[i, (i+1) % m, m+(i+1) % m, m+i] for i in range(m)], B, k)
    for i in range(n):          # les plis de cuir
        t = (i+.5)/n; a = -.17+.37*t; pts = []
        for s, bs in ((-1, [i_/10 for i_ in range(1, 11)]), (1, [i_/10 for i_ in range(10, 0, -1)])):
            for b in bs: x, y = b*L, s*(cont(b)+.012); pts.append(R(-a, 4, 'Y') @ Vector((x, y, 0))+Vector((0, 0, -.035+.07*t)))
        h_ = [math.hypot(p.x, p.y)*.37/n*.62+.006 for p in pts]; I.tube(pts, h_, CU, nu(I, 'cuir', .8, 1.05), 8)
    I.tube([(.12, 0, 0), (0, 0, 0), (-.2, 0, -.02), (-.42, 0, -.05)], [.07, .058, .04, .032], ME, nu(I, 'cuivre', .4, .5), 12, 1); I.tour([(.085, 0), (.09, .02), (.085, .05)], 14, ME, (0, 0, 0), ton=C['laiton']) if False else None
    for i in range(9): b = .25+.72*i/8; [clou(I, *(R(.17*q_ if q_ > 0 else -.2*-1*0+.17*0, 4, 'Y') @ Vector((b*L, -cont(b)-.004, 0)))[:3], c='laiton') for q_ in ()]
def braises(I, l, p, n=70, h=.12):
    I.nappe(lambda a, b: ((a-.5)*l, (b-.5)*p, h*.75*(math.sin(a*math.pi)*math.sin(b*math.pi))**.6), 10, 8, FE, lambda a, b: mel('noir', 'braise', .55*math.sin(a*math.pi)*math.sin(b*math.pi)+.05))
    for i in range(n):
        x, y = I.us(l*.47), I.us(p*.47); q = math.cos(x/l*math.pi)*math.cos(y/p*math.pi); r = I.r.uniform(.022, .042); ch = I.r.random() < .2+.55*q; k = mel('noir', 'braise', I.r.uniform(.35, 1)) if ch else nu(I, 'charbon'); I.boule((x, y, h*.75*max(0, q)**.6+r*.5), (r, r*.85, r*.8), FE if ch else MA, 1, .35, ton=k, lisse=False)
def feu(I, l=.5, h=.5, n=9):
    """des flammes : de grandes langues peintes, claires en bas"""
    for i in range(n):
        x = (i/(n-1)-.5)*l*.86; k = h*(.45+.55*math.cos(x/l*2.6))*I.r.uniform(.6, 1.05); w = .06*I.r.uniform(.8, 1.3)*h/.45; y = I.us(.05); s = I.r.uniform(0, 6)
        I.nappe(lambda a, b: (x+(a-.5)*2*w*math.sin(min(1, b*1.05+.12)*math.pi)**.8*(1-b*.45)+.03*math.sin(b*5+s)*b, y+.02*math.sin(a*math.pi)*(1-b), b*k), 5, 11, FE, lambda a, b: mel((1, .5, .07), (.8, .1, .008), min(1, .1+1.15*b*(.55+abs(a-.5)))))
def buche(I, L=.6, r=.055, c='brun'):
    """couchée le long de x, posée au sol"""
    I.tube([(-L/2, 0, r), (-L*.1, I.us(.008), r+.003), (L/2, 0, r)], [r, r*1.03, r*.97], B, nu(I, c, .7, 1), 10); [I.tour([(r*.9, 0), (r*.88, .002)], 12, B, ton=nu(I, 'clair', .95, 1.1)) for _ in ()]
    for q in (-1, 1): I.rond((q*L/2, 0, r), (q*(L/2+.002), 0, r), r*.88, r*.86, 12, B, ton=nu(I, 'miel', .9, 1.1))
def tas_buches(I, L, h, p=.4, r=.062):
    """rangées, le bout vers -y, tablette de largeur L"""
    k = 0; z = r
    while z+r < h:
        x = -L/2+r+(r if k % 2 else 0)
        while x+r <= L/2+.001:
            q = r*I.r.uniform(.84, .985)
            with I.dans(T((x, -p/2, z-q+(q-r)*0)) @ R(math.pi/2, 4, 'Z') @ T((0, 0, 0))): buche(I, p*I.r.uniform(.9, 1), q)
            x += 2*r
        z += r*1.78; k += 1
def cheminee(I, l=2.1, h=2.35, p=.75, ouv=(1.25, .98), c='pierre', haut=None, orne=True):
    """la grande cheminée de pierre ; le dos en y = 0, l'avant en y = -p, le foyer relevé d'une marche"""
    lo, ho = ouv; ze = .3; I.bloc((0, -p/2-.13, ze/2), (l+.3, p+.26, ze), P, .03, ton=nu(I, c, .6, .7)); w = (l+.3)/6
    for i in range(6): I.bloc((-l/2-.15+(i+.5)*w, -p-.2, ze-.05), (w-.012, .16, .13), P, .03, ton=nu(I, c, .8, 1.1)); I.bloc((-l/2-.15+(i+.5)*w, -p-.262, .1), (w*.97, .04, .2), P, .02, ton=nu(I, c, .7, .95))
    fond = nu(I, 'brique', .1, .14); I.bloc((0, -.06, ze+ho*.6), (lo+.3, .1, ho*1.25), P, .005, ton=fond); [I.bloc((q*(lo/2+.03), -p/2, ze+ho*.55), (.08, p-.1, ho*1.1), P, .005, ton=fond) for q in (-1, 1)]; I.bloc((0, -p/2, ze+.006), (lo, p-.05, .012), P, .002, ton=nu(I, 'brique', .16, .2))
    lj = (l-lo)/2; z = ze; k = 0          # les jambages, pierre par pierre
    while z < ze+ho*.72:
        hh = min(I.r.uniform(.17, .25), ze+ho*.72-z+.02)
        for q in (-1, 1):
            x0, x1 = lo/2, l/2; m = lo/2+lj*(.42 if k % 2 else .6)
            for a, b in ((x0, m), (m, x1)): I.bloc((q*(a+b)/2, -p/2-.02, z+hh/2), (b-a-.008, p+.03+I.us(.03), hh-.01), P, .028, ton=nu(I, c, .72, 1.12))
        z += hh; k += 1
    za = z; R_ = (lo/2)*1.06; f = ze+ho-za; n = 9          # l'arc surbaissé
    for i in range(n):
        a0 = math.pi*(i/n); a1 = math.pi*((i+1)/n); am = (a0+a1)/2; ri = lambda a: (-math.cos(a)*lo/2, za+math.sin(a)*f); re = lambda a: (-math.cos(a)*(lo/2+.3), za+math.sin(a)*(f+.3)); q = [ri(a0+.008), ri(a1-.008), re(a1-.008), re(a0+.008)]; y0, y1 = -p-.055+I.us(.012), -.06; I.ajoute([(x, y, zz) for y in (y0, y1) for x, zz in q], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], P, nu(I, c, .82, 1.15))
    zt = haut or h; z = za; k = 0         # le reste du manteau
    I.bloc((0, -p/2+.02, (ze+ho+.1+zt)/2+.1), (l-.06, p-.12, zt-ze-ho-.1+.0), P, .004, ton=nu(I, c, .5, .6)); [I.bloc((q*(lo/2+lj/2+.06), -p/2+.02, (za+zt)/2), (lj-.14, p-.12, zt-za), P, .004, ton=nu(I, c, .5, .6)) for q in (-1, 1)]
    while z < zt-.05:
        hh = min(I.r.uniform(.16, .26), zt-z); x = -l/2+(0 if k % 2 else -.0)
        while x < l/2-.05:
            w = min(I.r.uniform(.22, .44), l/2-x); w = l/2-x if l/2-x-w < .12 else w; cx, cz = x+w/2, z+hh/2; e = lambda X, Z: (X/(lo/2+.31))**2+(max(0, Z-za)/(f+.31))**2 < 1
            if not any(e(X, Z) for X in (x+.02, cx, x+w-.02) for Z in (z+.02, z+hh-.02)): I.bloc((cx, -p/2-.0, cz), (w-.01, p+I.us(.02), hh-.01), P, .026, ton=nu(I, c, .72, 1.12))
            elif not e(cx, cz): I.bloc((cx, -p/2+.06, cz), (w-.01, p-.1, hh-.01), P, .026, ton=nu(I, c, .62, .85))
            x += w
        z += hh; k += 1
    zm = ze+ho+.42
    if h > 2: I.bloc((0, -p-.06, zm), (l+.24, .3, .12), B, .03, ton=nu(I, 'brun')); [I.bloc((q*(l/2-.12), -p-.03, zm-.15), (.14, .2, .2), P, .03, ton=nu(I, c, .8, 1)) for q in (-1, 1)]; plaque(I, (0, -p-.03, zm+.42), .62, .52) if orne else None
    with I.dans(T((0, -p*.52, ze+.012))):
        chaine(I, (0, -.02, ho*1.06), (0, -.02, ho*.74), .015); I.dans
        with I.dans(T((0, -.02, ho*.33))): marmite(I, lo*.17, True)
        for q in (-1, 1): I.bloc((q*lo*.3, -.02, .1), (.022, .42, .022), ME, .004, ton=C['noir']); I.rond((q*lo*.3, -.24, .001), (q*lo*.3, -.24, .26), .013, .011, 8, ME, ton=C['noir']); I.boule((q*lo*.3, -.24, .29), .035, ME, 2, ton=C['noir']); I.rond((q*lo*.3, .17, .001), (q*lo*.3, .17, .1), .011, .011, 6, ME, ton=C['noir'])
        for x, y, z, a, r in ((0, -.08, .115, .08, .062), (.02, .08, .115, -.1, .066), (-.02, 0, .22, .22, .055)):
            with I.dans(T((x, y, z)) @ R(a, 4, 'Z')): buche(I, lo*.74, r, 'brun')
        braises(I, lo*.72, .36, 46, .07)
        with I.dans(T((0, .0, .16))): feu(I, lo*.62, ho*.62, 9)
def serviteur(I):
    """pelle, tisonnier et pince, accrochés au mur"""
    I.tube([(-.2, -.05, 0), (.2, -.05, 0)], .008, ME, C['noir'], 6); [I.rond((q*.18, 0, 0), (q*.18, -.055, 0), .009, .009, 6, ME, ton=C['noir']) for q in (-1, 1)]
    for i, x in enumerate((-.13, 0, .13)): I.tube([(x, -.06, .03), (x, -.062, -.62)], .0065, ME, C['noir'], 6); I.tube([(x+math.cos(k/8*tau)*.018, -.06, .045+math.sin(k/8*tau)*.018) for k in range(8)], .004, ME, C['noir'], 5, 0, True)
    I.bloc((-.13, -.066, -.7), (.11, .02, .16), ME, .008, ton=C['noir']); I.tube([(0, -.062, -.6), (0, -.062, -.72), (.03, -.062, -.69)], .0065, ME, C['noir'], 6); [I.tube([(.13, -.062, -.52), (.13+q*.035, -.062, -.64), (.13+q*.01, -.062, -.74)], .006, ME, C['noir'], 6, 1) for q in (-1, 1)]
def louches(I, n=5, l=.62):
    """des louches et des écumoires en cuivre, pendues à une tringle"""
    I.tube([(-l/2, -.05, 0), (l/2, -.05, 0)], .008, ME, C['laiton'], 7); [I.rond((q*l*.46, 0, 0), (q*l*.46, -.05, 0), .008, .008, 6, ME, ton=C['laiton']) for q in (-1, 1)]
    for i in range(n): x = (i-(n-1)/2)*l*.92/n; L = .34+.03*(i % 3); k = nu(I, 'cuivre' if i % 2 else 'laiton'); I.tube([(x, -.052, .016), (x, -.066, -.002), (x, -.064, -L)], [.004, .005, .0055], ME, k, 6, 1); r = .05-.004*(i % 3); I.boule((x, -.07, -L-r*.7), (r, r*.55, r), ME, 2, ton=k)
def casserole(I, r=.13, c='cuivre'):
    """pendue par la queue, le fond vers nous"""
    I.rond((0, 0, 0), (0, -.05, .01), .006, .006, 6, ME, ton=C['fer']); I.tube([(0, -.045, 0), (0, -.045, -.2)], [.009, .012], ME, C['fer'], 7); M = T((0, -.03, -.2-r)) @ R(math.pi/2, 4, 'X')
    with I.dans(M): I.tour([(r*.92, -.05) if False else (r, -.0), (r*1.01, .01), (r*.95, .07), (r*.86, .08), (.002, .081)], 20, ME, ton=nu(I, c))
# ------------------------------------------------------------------ LA RÈGLE DU VILLAGE : jamais deux meubles identiques
VUS = {}
def unique(I, genre, **choix):
    """tire une combinaison jamais encore servie dans tout le village, et le plus loin possible des précédentes"""
    deja = VUS.setdefault(genre, []); meil = None
    for _ in range(60):
        q = {k:I.r.choice(v) for k, v in choix.items()}; t = tuple(q[k] for k in sorted(q)); d = min((sum(a != b for a, b in zip(t, o)) for o in deja), default=99)
        if meil is None or d > meil[0]: meil = (d, q, t)
    if meil[0] == 0: raise ValueError('plus de '+genre+' différent : ajouter des variantes')
    deja.append(meil[2]); return meil[1]
BOISES = ('chene', 'sombre', 'clair', 'miel', 'rouge', 'gris')
def coupe(I, forme, x, y, z0, z1, r, c):
    """un pied : tourné, carré, en biseau, en bobine, ou une branche écorcée"""
    if forme == 'tourne': pied_tourne(I, x, y, z0, z1, r, c)
    elif forme == 'carre': I.poutre((x, y, z0), (x+u(I, r*.3), y+u(I, r*.3), z1), r*1.7, r*1.7, B, r*.35, ton=nu(I, c))
    elif forme == 'biseau': I.bloc((x, y, (z0+z1)/2), (r*1.25, r*1.25, z1-z0), B, r*.3, haut=(1.7, 1.7), ton=nu(I, c))
    elif forme == 'bobine': h = z1-z0; I.tour([(r*.8, 0)]+[(r*(1.12 if k % 2 else .7), h*(k+1)/11) for k in range(9)]+[(r, h*.93), (r, h)], 11, B, (x, y, z0), ton=nu(I, c))
    elif forme == 'branche': I.tube([(x+u(I, r*.4), y+u(I, r*.4), z0), (x+u(I, r*.7), y+u(I, r*.7), z0+(z1-z0)*.35), (x+u(I, r*.7), y+u(I, r*.7), z0+(z1-z0)*.7), (x, y, z1)], [r*1.0, r*.85, r*.9, r*.95], B, nu(I, c), 9, 1); I.boule((x+r*.7, y, z0+(z1-z0)*.45), r*.4, B, 1, ton=nu(I, c))
def plateau(I, l, p, z, e, c, bord, n):
    """le dessus d'une table : planches, rallonges en bout, bord vivant, coins ronds ou plateau rond"""
    if bord == 'rond':
        n_ = 26; I.tour([(l/2*.97, 0), (l/2, e*.3), (l/2, e*.7), (l/2*.97, e)], n_, B, (0, 0, z-e), ton=nu(I, c)); [I.bloc((l*(k-2)/5.2, 0, z+.0006), (.005, math.sqrt(max(.01, (l/2*.94)**2-(l*(k-2)/5.2)**2))*2, .002), B, .0005, ton=nu(I, 'noir')) for k in range(5)]; return
    q = [-p/2]+[-p/2+p*(i+u(I, .16))/n for i in range(1, n)]+[p/2]
    for i in range(n):
        d = u(I, .022) if bord != 'net' else u(I, .006)
        if bord == 'vivant' and i in (0, n-1):      # le bord de l'arbre, tel quel
            s = -1 if i == 0 else 1; m = 14; y1 = q[1]-.003 if s < 0 else q[n-1]+.003; y0 = q[0] if s < 0 else q[n]; ph = u(I, 3); on = [y0+s*(.022*math.sin(k*.9+ph)+.014*math.sin(k*2.1)) for k in range(m+1)]; V = [(-l/2+l*k/m, y, zz) for zz in (z-e, z) for y in (0, 1) for k in range(m+1)]; V = [(x, y1 if yy == 0 else on[round((x+l/2)/l*m)]-(s*.012 if zz < z else 0), zz) for x, yy, zz in V]; w = m+1; a, b, c_, d_ = 0, w, 2*w, 3*w
            I.ajoute(V, [[a+k, a+k+1, b+k+1, b+k] for k in range(m)]+[[c_+k, d_+k, d_+k+1, c_+k+1] for k in range(m)]+[[b+k, b+k+1, d_+k+1, d_+k] for k in range(m)]+[[a+k, c_+k, c_+k+1, a+k+1] for k in range(m)]+[[a, b, d_, c_], [a+m, c_+m, d_+m, b+m]], B, nu(I, c), True); continue
        I.bloc((d/2, (q[i]+q[i+1])/2, z-e/2+u(I, .0015)), (l-abs(d), q[i+1]-q[i]-.005, e), B, .012, ton=nu(I, c, .8, 1.14))
    if bord == 'rallonges': [I.bloc((s*(l/2+.03), 0, z-e/2), (.075, p+.03, e+.004), B, .014, ton=nu(I, c, .75, .95)) for s in (-1, 1)]; [clou(I, s*(l/2+.03), p*k, z+.002, .009, (0, 0, 1), 'sombre') for s in (-1, 1) for k in (-.3, 0, .3)]
def table_u(I, l=1.8, p=.85, h=.76, rond=False, gros=1.35):
    q = unique(I, 'table', pied=('tourne', 'carre', 'biseau', 'bobine', 'branche', 'treteau', 'croix', 'colonne', 'planche'), bord=('rond',) if rond else ('net', 'vivant', 'rallonges', 'bosses'), n=(2, 3, 4), c=BOISES, c2=BOISES, trav=('H', 'cadre', 'basse', 'aucune'), plus=('tiroir', 'cale', 'rien', 'agrafe')); c, c2, f = q['c'], q['c2'], q['pied']; e = I.r.uniform(.05, .068)*gros; h += u(I, .02)
    if rond and f in ('treteau', 'planche'): f = 'colonne'
    plateau(I, l, p, h, e, c, q['bord'], q['n']); z = h-e; X, Y = l/2*(.6 if rond else 1)-.12, p/2*(.6 if rond else 1)-.1
    if f in ('tourne', 'carre', 'biseau', 'bobine', 'branche'):
        for a in (-1, 1):
            for b in (-1, 1): coupe(I, f, a*X, b*Y, .001, z-.07, (.044+u(I, .005))*gros, c2)
            I.bloc((a*X, 0, z-.055), (.05*gros, 2*Y+.06, .11), B, .016, ton=nu(I, c2)); I.bloc((0, a*Y, z-.055), (2*X, .05*gros, .11), B, .016, ton=nu(I, c2))
            if q['trav'] in ('H', 'cadre'): I.bloc((a*X, 0, .17), (.055*gros, 2*Y, .06*gros), B, .012, ton=nu(I, c2))
            if q['trav'] == 'cadre': I.bloc((0, a*Y, .15), (2*X, .055*gros, .06*gros), B, .012, ton=nu(I, c2))
        if q['trav'] == 'H': I.bloc((0, 0, .17), (2*X, .06*gros, .06*gros), B, .014, ton=nu(I, c2))
        if q['trav'] == 'basse' and not rond: planche(I, -X+.02, X-.02, -Y+.02, Y-.02, .2, .03, c2, 3)
    elif f == 'colonne':
        I.tour([(.13, 0), (.14, .05), (.075, .12), (.1, .26), (.07, .36), (.085, z-.12), (.14, z-.01)], 14, B, ton=nu(I, c2))
        for i in range(4): a = i/4*tau+.785; I.poutre((math.cos(a)*.08, math.sin(a)*.08, .12), (math.cos(a)*min(X, Y)*1.25, math.sin(a)*min(X, Y)*1.25, .035), .07, .07, B, .02, ton=nu(I, c2))
        if not rond: [(I.tour([(.12, 0), (.07, .12), (.09, .3), (.08, z-.05)], 12, B, (s*l*.28, 0, .05), ton=nu(I, c2)), I.bloc((s*l*.28, 0, .035), (.1, p*.7, .07), B, .02, ton=nu(I, c2))) for s in (-1, 1)]
    elif f == 'planche':       # deux joues découpées et une clé
        for s in (-1, 1): I.bloc((s*l*.34, 0, z/2), (.055, p*.52, z), B, .014, haut=(1, 1.25), ton=nu(I, c2)); I.bloc((s*l*.34, 0, .035), (.09, p*.8, .065), B, .02, ton=nu(I, c2)); I.bloc((s*(l*.34+.055), 0, .3), (.05, .05, .11), B, .01, (.25, 0, 0), ton=nu(I, 'clair'))
        I.bloc((0, 0, .3), (l*.68+.2, .045, .12), B, .014, ton=nu(I, c2))
    else:
        for s in (-1, 1):
            x = s*l*.33; I.bloc((x, 0, z-.045), (.09, p*.84, .085), B, .02, ton=nu(I, c2))
            if f == 'croix': I.poutre((x-.02, -p*.4, .002), (x-.02, p*.32, z-.08), .07*gros, .085*gros, B, .02, ton=nu(I, c2)); I.poutre((x+.045, p*.4, .002), (x+.055, -p*.32, z-.08), .07*gros, .085*gros, B, .02, ton=nu(I, c2))
            else: [I.poutre((x+b*.02, b*p*.42, .002), (x, b*p*.14, z-.08), .08*gros, .08*gros, B, .02, ton=nu(I, c2)) for b in (-1, 1)]; I.bloc((x, 0, .27), (.055, p*.6, .07), B, .016, ton=nu(I, c2))
        I.bloc((0, 0, .3 if f == 'croix' else .29), (l*.66, .06, .085), B, .02, ton=nu(I, c2))
    if q['plus'] == 'tiroir' and not rond: I.bloc((l*.12, -p/2+.05, z-.06), (.36, .05, .1), B, .01, ton=nu(I, c, .7, .85)); I.boule((l*.12, -p/2+.012, z-.06), .017, B, 2, ton=nu(I, 'clair'))
    if q['plus'] == 'cale': I.bloc((X, -Y, .006), (.11, .1, .012), B, .003, (0, 0, .4), ton=nu(I, 'clair'))
    if q['plus'] == 'agrafe' and not rond: [I.bloc((l*k, 0, h+.0015), (.03, p*.3, .005), ME, .001, ton=nu(I, 'fer')) for k in (-.22, .27)]
    return h
def tabouret_u(I, r=.17, h=.46):
    q = unique(I, 'tabouret', n=(3, 4), forme=('rond', 'carre', 'buche', 'demi', 'selle'), pied=('tourne', 'carre', 'biseau', 'branche', 'bobine'), c=BOISES, c2=BOISES, trav=('haut', 'bas', 'aucune', 'croise'), dessus=('nu', 'coussin', 'peau', 'nu', 'cuir')); c, c2 = q['c'], q['c2']; h += u(I, .035); r *= I.r.uniform(.92, 1.12); f = q['forme']
    if f == 'buche': I.tour([(r*.92, .001), (r*1.02, .04), (r*.94, h*.5), (r*1.0, h*.93), (r*.96, h)], 15, B, ton=nu(I, 'brun')); I.tour([(r*.9, 0), (r*.88, .003)], 15, B, (0, 0, h), ton=nu(I, 'miel')); [I.tube([(math.cos(i/16*tau)*r*k, math.sin(i/16*tau)*r*k, h+.0035) for i in range(16)], .0018, B, nu(I, 'chene'), 4, 0, True) for k in (.3, .55, .75)]
    else:
        if f == 'rond': I.tour([(r*.9, 0), (r, .01), (r, .035), (r*.93, .045), (.002, .038)], 16, B, (0, 0, h-.045), ton=nu(I, c))
        elif f == 'demi': I.tour([(r*1.05, 0), (r*1.12, .012), (r*1.1, .06), (r*.98, .075)], 14, B, (0, 0, h-.075), ton=nu(I, c))
        elif f == 'selle': I.nappe(lambda a, b: ((a-.5)*r*2.4, (b-.5)*r*1.6, h-.02+.03*(2*a-1)**2), 8, 4, B, nu(I, c)); I.bloc((0, 0, h-.035), (r*2.4, r*1.6, .028), B, .01, ton=nu(I, c, .8, .95))
        else: [I.bloc((0, s*r*.46, h-.022), (r*1.95, r*.88, .044), B, .013, ton=nu(I, c)) for s in (-1, 1)]
        n = q['n']; P_ = [(math.cos((i+.5)/n*tau), math.sin((i+.5)/n*tau)) for i in range(n)]; zt = h-(.075 if f == 'demi' else .044)
        for a, b in P_:
            M = T((a*r*.62, b*r*.62, zt)); w = Vector((a*r*.42, b*r*.42, -zt+.004)); M = M @ Vector((0, 0, 1)).rotation_difference(-w).to_matrix().to_4x4()
            with I.dans(M): coupe(I, q['pied'], 0, 0, -w.length, .0, .029, c2)
        if q['trav'] != 'aucune':
            k = .55 if q['trav'] == 'haut' else .32; at = lambda i: ((P_[i % n][0]*r*(1.04-.42*k)), (P_[i % n][1]*r*(1.04-.42*k)))
            for i in range(n if q['trav'] != 'croise' or n == 3 else 2): a, b = at(i), at(i+(2 if q['trav'] == 'croise' and n == 4 else 1)); z_ = h*(k+.05*(i % 2)); I.rond((*a, z_), (*b, z_), .012, .011, 8, B, ton=nu(I, c2))
    if q['dessus'] == 'coussin' and f != 'buche':
        with I.dans(T((0, 0, h-.012))): coussin(I, r*1.9, r*1.8, .06, I.r.choice(('rouge_', 'marine', 'vert', 'lin_', 'embrun')))
    if q['dessus'] == 'cuir' and f in ('rond', 'demi'): I.tour([(r*.98, 0), (r*.99, .012), (r*.8, .03), (.002, .034)], 16, CU, (0, 0, h-.008), ton=nu(I, 'cuir')); [clou(I, math.cos(i/14*tau)*r*1.0, math.sin(i/14*tau)*r*1.0, h-.004, .007, c='laiton') for i in range(14)]
    return h
def chaise_u(I, h=.95, gros=1.3):
    """l'avant vers -y ; rend la hauteur du haut du dossier"""
    q = unique(I, 'chaise', av=('tourne', 'carre', 'biseau', 'bobine', 'branche'), dos=('fuseaux', 'echelle', 'planche', 'coeur', 'croix', 'arceau'), haut=('cintre', 'droit', 'vague', 'cornes'), assise=('bois', 'paille', 'deux', 'coussin'), c=BOISES, c2=BOISES); c, c2 = q['c'], q['c2']; h += u(I, .05); s = .45+u(I, .015); w = I.r.uniform(.4, .47); pd = I.r.uniform(.38, .43)
    if q['assise'] == 'paille':          # l'assise paillée : quatre triangles de corde
        for a in range(4):
            with I.dans(R(a*math.pi/2, 4, 'Z')): lx, ly = (w/2, pd/2) if a % 2 == 0 else (pd/2, w/2); [I.tube([(-lx*(1-k/8), -ly*(1-k/8), s-.012), (0, -ly*(1-k/8), s-.004), (lx*(1-k/8), -ly*(1-k/8), s-.012)], .013, OS, nu(I, 'miel', .8, 1.1), 6) for k in range(8)]
    elif q['assise'] == 'deux': [I.bloc((k*w*.255, 0, s-.02), (w*.49, pd, .038), B, .013, ton=nu(I, c)) for k in (-1, 1)]
    else: I.bloc((0, 0, s-.024), (w+.02, pd+.02, .052), B, .018, ton=nu(I, c))
    if q['assise'] == 'coussin':
        with I.dans(T((0, -.01, s))): coussin(I, w*.92, pd*.9, .06, I.r.choice(('rouge_', 'marine', 'vert', 'lin_', 'jaune')))
    X, Y = w/2-.035, pd/2-.035; yh = Y+.085
    for k in (-1, 1):
        coupe(I, q['av'], k*X, -Y, .001, s-.035, .023*gros, c2); I.poutre((k*X, Y+.015, .001), (k*X, Y, s), .04*gros, .04*gros, B, .012, ton=nu(I, c2)); I.poutre((k*X, Y, s-.02), (k*(X+.012), yh, h-.05), .04*gros, .036*gros, B, .01, ton=nu(I, c2)); I.rond((k*X, -Y, .2+.03*k), (k*X, Y, .2+.03*k), .0125, .0115, 8, B, ton=nu(I, c2))
        if q['haut'] in ('droit', 'cornes'): I.boule((k*(X+.012), yh, h-.03), (.022, .022, .03 if q['haut'] == 'droit' else .045), B, 2, ton=nu(I, c2))
    I.rond((-X, .02, .215), (X, .02, .215), .012, .012, 8, B, ton=nu(I, c2)); I.rond((-X, -Y, .3), (X, -Y, .3), .012, .012, 8, B, ton=nu(I, c2)); y = lambda z: Y+(yh-Y)*(z-s)/(h-.05-s); zt = h-.085
    prof = {'cintre':.02, 'droit':.0, 'vague':.03, 'cornes':.035}[q['haut']]; I.tube([(-X-.008, y(zt), zt+(prof if q['haut'] == 'cornes' else 0)), (-X*.5, y(zt)+.012, zt+(prof*.6 if q['haut'] == 'vague' else prof*.5 if q['haut'] == 'cintre' else 0)), (0, y(zt)+.018, zt+(prof if q['haut'] in ('cintre',) else -.0)), (X*.5, y(zt)+.012, zt+(prof*.6 if q['haut'] == 'vague' else prof*.5 if q['haut'] == 'cintre' else 0)), (X+.008, y(zt), zt+(prof if q['haut'] == 'cornes' else 0))], 1, B, nu(I, c), sect=[(-.017, -.042), (-.009, -.054), (.009, -.054), (.017, -.042), (.017, .042), (.009, .054), (-.009, .054), (-.017, .042)], souple=2, plat=(0, 0, 1))
    zb = s+.11; d = q['dos']
    if d in ('fuseaux', 'planche', 'coeur', 'croix'): I.rond((-X, y(zb), zb), (X, y(zb), zb), .014, .014, 8, B, ton=nu(I, c2))
    if d == 'fuseaux': n = I.r.choice((4, 5)); [I.tour([(.008, 0), (.013, .1), (.009, .2), (.008, zt-zb-.03)], 8, B, (-X+(i+1)*2*X/(n+1), y(zb)+.005, zb), dx=0, ton=nu(I, c)) for i in range(n)] if False else [I.rond((-X+(i+1)*2*X/(n+1), y(zb), zb), (-X+(i+1)*2*X/(n+1), y(zt)+.01, zt-.03), .011, .0085, 8, B, ton=nu(I, c)) for i in range(n)]
    if d == 'echelle': [I.bloc((0, y(z)+.004, z), (2*X, .022, .066), B, .009, (0, u(I, .03), 0), ton=nu(I, c)) for z in (s+.12, s+.23, s+.34) if z < zt-.08]
    if d == 'planche': [I.bloc((k*X*.48, (y(zb)+y(zt))/2, (zb+zt)/2), (X*.8, .018, zt-zb-.02), B, .007, (-math.atan((yh-Y)/(h-s)), 0, 0), ton=nu(I, c)) for k in (-1, 1)]
    if d == 'coeur': I.bloc((0, (y(zb)+y(zt))/2, (zb+zt)/2), (.15, .018, zt-zb-.02), B, .007, (-math.atan((yh-Y)/(h-s)), 0, 0), ton=nu(I, c)); [I.boule((k*.017, y((zb+zt)/2+.03)-.0105, (zb+zt)/2+.03), (.021, .003, .02), MA, 1, ton=C['noir']) for k in (-1, 1)]; I.boule((0, y((zb+zt)/2)-.0105, (zb+zt)/2+.006), (.018, .003, .024), MA, 1, ton=C['noir'])
    if d == 'croix': I.poutre((-X+.02, y(zb), zb+.02), (X-.02, y(zt), zt-.04), .034, .015, B, .005, ton=nu(I, c)); I.poutre((X-.02, y(zb)+.017, zb+.02), (-X+.02, y(zt)+.017, zt-.04), .034, .015, B, .005, ton=nu(I, c))
    if d == 'arceau': I.tube([(-X*.75, y(s+.02), s), (-X*.7, y(zt-.12), zt-.14), (0, y(zt)+.005, zt-.045), (X*.7, y(zt-.12), zt-.14), (X*.75, y(s+.02), s)], .012, B, nu(I, c), 8, 3); I.rond((0, y(s), s), (0, y(zt), zt-.06), .012, .01, 8, B, ton=nu(I, c))
    return h, yh
def banc_u(I, l=1.7, h=.46, gros=1.35):
    q = unique(I, 'banc', pied=('tourne', 'carre', 'biseau', 'branche', 'planche', 'bobine'), bord=('net', 'vivant', 'deux'), c=BOISES, c2=BOISES, trav=('oui', 'non')); c, c2 = q['c'], q['c2']; h += u(I, .02); p = I.r.uniform(.28, .34); plateau(I, l, p, h, .055*gros, c, 'net' if q['bord'] == 'deux' else q['bord'], 2 if q['bord'] != 'net' else 1)
    for s in (-1, 1):
        x = s*(l/2-.22)
        if q['pied'] == 'planche': I.bloc((x, 0, (h-.05*gros)/2), (.06*gros, p*.72, h-.05*gros), B, .018, haut=(1, 1.2), ton=nu(I, c2))
        else: [coupe(I, q['pied'], x, b*(p/2-.055), .001, h-.05*gros, .034*gros, c2) for b in (-1, 1)]; I.bloc((x, 0, h-.075), (.05, p*.8, .05), B, .012, ton=nu(I, c2))
    if q['trav'] == 'oui': I.bloc((0, 0, .2), (l-.44, .04, .06), B, .012, ton=nu(I, c2))
    return h
def poutre_tordue(I, a, b, l=.24, e=.24, c='brun', tord=1.0, m=7, noeuds=True):
    """une vraie poutre de vieux chêne : elle ploie, elle enfle, elle a des nœuds et des coups de hache"""
    a, b = Vector(a), Vector(b); d = b-a; L = d.length; z = d.normalized(); up = Vector((0, 0, 1)) if abs(z.z) < .8 else Vector((0, 1, 0)); x = up.cross(z).normalized(); y = z.cross(x); from mathutils import noise as ns; o = Vector((I.r.random()*90, I.r.random()*90, 0)); n = max(5, round(L/.24)); f = min(.075, L*.016)*tord; sg = I.r.choice((-1, 1)); vs, lo = [], []; K = 14
    for i in range(-1, n+2):
        t = min(1, max(0, i/n)); s = t*L; bout = .86 if i in (-1, n+1) else 1; cx = f*(sg*math.sin(math.pi*t)*.8+1.1*ns.noise(o+Vector((s*.55, 0, 3)))); cy = f*(-math.sin(math.pi*t)*.55+1.1*ns.noise(o+Vector((s*.55, 9, 3)))); g = 1+.13*tord*ns.noise(o+Vector((s*1.1, 5, 0)))*1.5
        for k in range(K):
            w = (k+.5)/K*tau; cc, ss = math.cos(w), math.sin(w); r = 1/((abs(cc)**m+abs(ss)**m)**(1/m)); h = 1+.055*tord*ns.noise(o+Vector((cc*1.3, ss*1.3, s*2.6)))*1.6+.025*tord*ns.noise(o+Vector((cc*3, ss*3, s*7))); p = Vector((cc*r*l/2*g*h*bout+cx, ss*r*e/2*g*h*bout+cy, s)); lo.append(p); vs.append(a+x*p.x+y*p.y+z*p.z)
    N = n+3; fa = [[i*K+k, i*K+(k+1) % K, (i+1)*K+(k+1) % K, (i+1)*K+k] for i in range(N-1) for k in range(K)]+[list(range(K))[::-1], [(N-1)*K+k for k in range(K)]]; I.ajoute(vs, fa, B, nu(I, c, .82, 1.1), True, I.uv_bloc(lo, fa, (l, e, L)))
    if noeuds:
        for _ in range(int(L/1.3)): t = I.r.uniform(.12, .88); s = I.r.choice((-1, 1)); v = I.r.random() < .5; p = a+d*t+(x*s*l*.49 if v else -y*e*.49); I.boule(p, (.035, .035, .045), B, 2, .12, ton=nu(I, c, .55, .72))

def plaque(I, c, l, h):
    """la plaque de fonte au-dessus du feu : deux cerfs et un arbre, en relief"""
    x, y, z = c; k = nu(I, 'noir', 1.0, 1.2); n = 12; q = [(-l/2, -h/2), (l/2, -h/2), (l/2, h*.12)]+[(math.cos(i/n*math.pi)*l/2, h*.12+math.sin(i/n*math.pi)*h*.38) for i in range(1, n)]+[(-l/2, h*.12)]; m = len(q); I.ajoute([(x+a, yy, z+b) for yy in (y, y-.035) for a, b in q], [list(range(m)), [2*m-1-i for i in range(m)]]+[[i, m+i, m+(i+1) % m, (i+1) % m] for i in range(m)], ME, k); I.tube([(x+a*.93, y-.036, z+b*.93) for a, b in q], .012, ME, nu(I, 'noir', 1.2, 1.5), 7, 0, True)
    for s in (-1, 1): I.boule((x+s*l*.2, y-.045, z-h*.12), (l*.12, .02, h*.09), ME, 2, ton=nu(I, 'noir', 1.3, 1.6)); [I.tube([(x+s*(l*.2+d), y-.045, z-h*.16), (x+s*(l*.2+d*1.15), y-.045, z-h*.36)], .008, ME, nu(I, 'noir', 1.3, 1.6), 6) for d in (-l*.09, -l*.05, l*.05, l*.09)]; I.tube([(x+s*l*.1, y-.045, z-h*.1), (x+s*l*.055, y-.045, z+h*.06)], [.016, .012], ME, nu(I, 'noir', 1.3, 1.6), 7); I.boule((x+s*l*.045, y-.048, z+h*.08), (.03, .016, .02), ME, 1, ton=nu(I, 'noir', 1.3, 1.6)); [I.tube([(x+s*l*.06, y-.046, z+h*.1), (x+s*(l*.06+d), y-.046, z+h*.2), (x+s*(l*.06+d*1.7), y-.046, z+h*.28)], .005, ME, nu(I, 'noir', 1.3, 1.6), 5) for d in (.012, .045)]
def marmite(I, r=.18, pendue=False, soupe='souci', louche=False):
    """le chaudron de fonte ; posé, il a trois pieds"""
    I.tour([(r*.3, .012), (r*.8, r*.18), (r*1.02, r*.62), (r*.96, r*1.02), (r*.84, r*1.16), (r*.95, r*1.26), (r*.88, r*1.27), (r*.78, r*1.12), (.003, r*1.08)], 22, ME, ton=nu(I, 'noir', .9, 1.1)); [I.tour([(r*q-.01, 0), (r*q+.012, .006), (r*q-.01, .016)], 22, ME, (0, 0, r*z), ton=nu(I, 'noir', 1.2, 1.4), anneau=True) for z, q in ((.6, 1.02), (.86, 1.0))]
    I.tour([(r*.82, 0), (.003, .003)], 18, MA, (0, 0, r*1.05), ton=nu(I, soupe, .55, .7)); [I.rond((math.cos(a)*r*.6, math.sin(a)*r*.6, 0), (math.cos(a)*r*.66, math.sin(a)*r*.66, r*.3), r*.07, r*.1, 7, ME, ton=nu(I, 'noir')) for a in (.6, 2.7, 4.8)]
    A = [(-r*.92, 0, r*1.18), (-r*.86, 0, r*1.9), (0, 0, r*2.35), (r*.86, 0, r*1.9), (r*.92, 0, r*1.18)] if pendue else [(-r*.92, 0, r*1.18), (-r*1.02, -r*.6, r*1.2), (0, -r*1.22, r*1.02), (r*1.02, -r*.6, r*1.2), (r*.92, 0, r*1.18)]; I.tube(A, r*.05, ME, nu(I, 'noir', 1.1, 1.3), 7, 3)
    if louche: [I.tube([(s*r*.2, r*.1, r*1.0), (s*r*.9, r*.35, r*2.0)], r*.055, B, nu(I, 'miel'), 8) for s in (-1, 1)]
def cadre(I, l=.4, h=.3, quoi='paysage'):
    """un petit tableau au mur : des collines, une bête, un portrait"""
    if I.terre: import rustique as RU; return RU.accroche_u(I, l, h)
    c = I.r.choice(('sombre', 'chene', 'rouge', 'miel', 'laiton')); m = ME if c == 'laiton' else B; [I.bloc((0, -.018, q*(h/2)), (l+.05, .035, .05), m, .01, ton=nu(I, c)) for q in (-1, 1)]; [I.bloc((q*(l/2), -.018, 0), (.05, .035, h), m, .01, ton=nu(I, c)) for q in (-1, 1)]; ph = u(I, 9)
    if quoi == 'paysage': ci = mel('parchemin', 'bleu', I.r.uniform(.1, .5)); I.nappe(lambda a, b: ((a-.5)*l, -.012, (b-.5)*h), 16, 14, MA, lambda a, b: nu(I, 'feuillef', .7, .9) if b < .22+.08*math.sin(a*6+ph) else nu(I, 'sauge', .65, .8) if b < .4+.1*math.sin(a*4+ph*2) else mel('ardoise', ci, .4) if b < .58+.13*math.sin(a*5+ph*3) else ci); I.bloc((l*.18, -.016, -h*.1), (l*.12, .006, h*.14), MA, .001, ton=C['platre']); I.ajoute([(l*.18-l*.08, -.02, -h*.03), (l*.18+l*.08, -.02, -h*.03), (l*.18, -.02, h*.07)], [[0, 1, 2]], MA, C['rouge_'])
    else: I.nappe(lambda a, b: ((a-.5)*l, -.012, (b-.5)*h), 4, 4, MA, nu(I, 'brun', .45, .7)); I.boule((0, -.014, h*.1), (l*.13, .012, h*.15), MA, 2, ton=nu(I, 'racine', 1, 1.3)); I.boule((0, -.014, -h*.24), (l*.28, .012, h*.2), MA, 2, ton=nu(I, I.r.choice(('marine', 'rouge_', 'vert')))); I.boule((0, -.016, h*.2), (l*.15, .012, h*.09), MA, 2, ton=nu(I, I.r.choice(('charbon', 'souci', 'gris', 'brun'))))
def assiette_murale(I, r=.19, quoi='coq'):
    """une assiette peinte accrochée au mur : un coq, un lapin, une fleur, un poisson"""
    if I.terre: import rustique as RU; return RU.assiette_r(I, r)
    with I.dans(T((0, -.012, 0)) @ R(math.pi/2, 4, 'X')):
        assiette(I, r, 'creme', I.r.choice(('emvert', 'embleu', 'rouge_'))); [I.boule((math.cos(i/18*tau)*r*.84, math.sin(i/18*tau)*r*.84, .023), (.009, .009, .003), MA, 1, ton=C[('emvert', 'rouge_', 'embleu')[i % 3]]) for i in range(18)]; z = .0125; k = r/.19; e = lambda x, y, a, b, c, an=0: I.ajoute([Matrix.Translation((x*k, y*k, z)) @ (R(an, 4, 'Z') @ Vector((math.cos(i/12*tau)*a*k, math.sin(i/12*tau)*b*k, 0))) for i in range(12)], [list(range(12))], MA, C[c])
        if quoi == 'coq': e(0, -.01, .055, .042, 'embrun'); z += .001; e(.045, .035, .022, .038, 'souci', -.4); [e(-.05-.008*i, .01+.022*i, .035, .01, ('vert', 'embleu', 'rouge_', 'souci')[i], 2.3-.3*i) for i in range(4)]; z += .001; e(.058, .07, .018, .016, 'embrun'); e(.058, .09, .012, .012, 'rouge_'); e(.08, .068, .012, .005, 'jaune'); [e(x, -.065, .003, .02, 'jaune') for x in (-.01, .02)]
        elif quoi == 'lapin': e(0, -.01, .065, .036, 'racine'); z += .001; e(.06, .025, .026, .022, 'racine'); e(.05, .062, .009, .03, 'racine', .3); e(.066, .062, .009, .03, 'brun', .1); e(-.065, .0, .014, .014, 'creme'); [e(x, -.045, .006, .018, 'racine') for x in (-.035, .04)]
        elif quoi == 'poisson': e(0, 0, .07, .032, 'embleu'); z += .001; e(-.08, .0, .012, .032, 'embleu'); [e(.03-.03*i, 0, .006, .024, 'creme') for i in range(3)]; e(.05, .008, .005, .005, 'noir')
        else: [e(math.cos(i/6*tau)*.042, math.sin(i/6*tau)*.042, .036, .018, 'rouge_', i/6*tau) for i in range(6)]; z += .001; e(0, 0, .02, .02, 'jaune')
def rideau(I, l=.95, h=1.15, c='creme', q='rouge_'):
    if I.terre: import rustique as RU; return RU.rideau_r(I, l, h)
    """deux rideaux à carreaux, retenus par une embrasse ; l'origine est au milieu de la tringle"""
    I.tube([(-l/2-.12, -.07, 0), (l/2+.12, -.07, 0)], .012, B, nu(I, 'brun'), 8); [I.boule((s*(l/2+.14), -.07, 0), .024, B, 1, ton=nu(I, 'brun')) for s in (-1, 1)]
    for s in (-1, 1):
        ph = u(I, 5); W = lambda b: .3-.15*math.sin(min(1, b/.72)*math.pi/2)**2 if b < .72 else .15+.3*(b-.72)
        I.nappe(lambda a, b: (s*(l/2+.03-a*W(b)), -.07-.022*math.sin(a*tau*2.4+ph)*(.6+.4*b), -.01-b*h), 26, 26, TI, lambda a, b: C[q] if (int(a*13) % 4 == 0) != (int(b*24) % 4 == 0) else mel(q, c, .35) if int(a*13) % 4 == 0 else C[c], tu=.35, tv=h); I.tube([(s*(l/2+.05), -.06, -h*.72), (s*(l/2-.06), -.12, -h*.72), (s*(l/2-.15), -.07, -h*.71)], .012, TI, nu(I, q), 7, 2)
def theiere(I, c='cuivre', r=.09): I.tour([(r*.8, .001), (r*1.05, r*.3), (r*1.0, r*.9), (r*.55, r*1.25), (r*.5, r*1.3), (r*.2, r*1.4), (r*.12, r*1.5), (r*.18, r*1.62), (.002, r*1.7)], 20, ME, ton=nu(I, c)); I.tube([(r*.9, 0, r*.5), (r*1.5, 0, r*.9), (r*1.75, 0, r*1.35)], [r*.2, r*.13, r*.09], ME, nu(I, c), 9, 2); I.tube([(-r*.6, 0, r*1.15), (-r*.5, 0, r*1.95), (r*.35, 0, r*1.95), (r*.5, 0, r*1.2)], r*.07, ME, nu(I, 'fer'), 7, 3)
def planche_a_pain(I): I.bloc((0, 0, .012), (.34, .2, .022), B, .008, ton=nu(I, 'miel')); I.boule((-.17-.03, 0, .012), (.04, .03, .01), B, 1, ton=nu(I, 'miel')); [(I.dans(T((x, 0, .024))), None) for x in ()]; I.boule((.05, .0, .024+.05), (.1, .065, .055), MA, 3, .03, ton=nu(I, mel('miel', 'brun', .25))); I.boule((-.045, 0, .072), (.006, .057, .046), MA, 2, ton=C['creme']); [I.boule((-.1-.03*i, -.02+.02*i, .034+.006*i), (.05, .05, .009), MA, 2, ton=C['creme']) for i in range(2)]
def des(I): [I.bloc((x, y, .011), (.021, .021, .021), CI, .004, (0, 0, a), ton=C['creme']) for x, y, a in ((0, 0, .3), (.045, .012, -.5))]; [I.boule((x, y, .0225), (.002, .002, .0008), MA, 1, ton=C['noir']) for x, y in ((0, 0), (.041, .008), (.049, .016), (.045, .012))]
def cartes(I): [I.bloc((x, y, .0015+.0012*i), (.058, .088, .001), PA, .0004, (0, 0, a), ton=nu(I, 'creme' if i % 2 else 'rouge_', .9, 1)) for i, (x, y, a) in enumerate(((0, 0, .1), (.03, .01, -.2), (.06, .0, -.5), (.12, .05, 1.2), (.14, -.04, .5)))]
def bouteille_couchee(I, L=.26, c='bouteille'):
    """le cul de la bouteille vers nous"""
    with I.dans(T((0, 0, .042)) @ R(math.pi/2, 4, 'X') @ T((0, 0, -L*.5))): flacon(I, .04, L, c)
