"""Roch, le tanneur et cordonnier. Bourru, dix mots par jour, des bras de forgeron. Il sent le cuir et l'écorce ; il répare les bottes de tout le village sans jamais dire le prix.
Sa passion : les masques. Il sculpte dans le cuir mouillé des têtes de bêtes et de lutins ; pour le carnaval, tout le monde vient lui en emprunter un."""
from vie import *
OCRE_, SAUGE, BOIS_, CREM, FAUVE, ROUILLE = '#b5733a', '#6f8468', '#4f3426', '#e6d9c0', '#8a5230', '#9a4a30'
PEAUX = ('#a5683a', '#7a4a2c', '#c4935a', '#5f3a28', '#b9824e', '#8a3f34', '#d2b083')
def masque(I, k=0, s=1.0):
    """un masque de cuir : renard, loup, hibou, cerf, lutin, sanglier, lapin, soleil, corbeau, ours"""
    k %= 10; c = nu(I, ('#c4683a', '#6f6a66', '#8a6238', '#a5683a', '#6f8a4a', '#5f4638', '#c9b08a', '#d9a03c', '#2f2f38', '#7a4a2c')[k], .95, 1.05); d = nu(I, ('#efe0c8', '#d8d0c4', '#d9b984', '#e6cfa4', '#c9a03c', '#9a7a5a', '#f0dcc8', '#e8c86a', '#d99a3a', '#c4935a')[k]); P3 = lambda x, y, z: (x*s, -y*s, z*s); B_ = lambda p, r, q=c, n=2: I.boule(P3(*p), tuple(v*s for v in r), CU, n, .02, ton=q)
    I.nappe(lambda a, b: P3(math.sin((a-.5)*2.5)*.12*math.sin(b*math.pi)**.55, .02+.085*math.cos((a-.5)*2.5)*math.sin(b*math.pi)**.6, .15-.3*b+(.0)), 22, 18, CU, lambda a, b: d if (b > .62 and abs(a-.5) < .3) or (k == 2 and (abs(a-.33) < .14 or abs(a-.67) < .14) and .2 < b < .55) else c)
    for q in (-1, 1): I.boule(P3(q*.045, .102, .035), (.024*s, .008*s, .016*s), MA, 2, ton=C['#1c1614']); I.tube([P3(q*.072, .088, .04), P3(q*.045, .112, .058), P3(q*.018, .112, .045)], .006*s, CU, nu(I, FAUVE, .5, .6), 6, 2)
    nez = {0:(.02, .15, .024), 1:(.024, .16, .028), 5:(.03, .14, .032), 9:(.034, .125, .034)}.get(k)
    if nez: I.tube([P3(0, .09, -.02), P3(0, nez[1], -.045)], [nez[2]*1.5*s, nez[2]*.8*s], CU, c, 10, 1); B_((0, nez[1]+.008, -.04), (nez[2]*.6, .012, nez[2]*.5), C['#1c1614'], 1)
    if k in (2, 8): I.rond(P3(0, .1, .01), P3(0, .15+.07*(k == 8), -.05-.02*(k == 8)), .022*s, .003*s, 8, CU, ton=d if k == 2 else nu(I, '#3a3630'))
    if k in (0, 1): [I.ajoute([P3(q*.115, .03, .1), P3(q*.03, .05, .14), P3(q*.1, .03, .25), P3(q*.07, .01, .13)], [[0, 1, 2], [1, 3, 2], [3, 0, 2]], CU, c) for q in (-1, 1)]
    if k == 2: [I.ajoute([P3(q*.12, .03, .12), P3(q*.05, .06, .13), P3(q*.13, .02, .21), P3(q*.08, .01, .12)], [[0, 1, 2], [1, 3, 2], [3, 0, 2]], CU, c) for q in (-1, 1)]; [O.feuille(I, P3(x, .08, z), (x*3, -.3, -1), .06*s, .03*s, FAUVE, CU) for z in (-.08, -.11) for x in (-.06, -.02, .02, .06)]
    if k == 3: [I.tube([P3(q*.05, .03, .13), P3(q*.12, .02, .25), P3(q*.1, .03, .38)], [.014*s, .011*s, .004*s], B, nu(I, 'racine'), 8, 3) or [I.tube([P3(q*(.075+.03*t), .025, .17+.08*t), P3(q*(.16+.03*t), .05, .24+.08*t)], [.009*s, .002*s], B, nu(I, 'racine'), 6, 2) for t in (0, 1)] or I.boule(P3(q*.13, .02, .08), (.045*s, .01*s, .02*s), CU, 1, ton=c) for q in (-1, 1)]
    if k == 4: I.tube([P3(0, .1, .0), P3(0, .19, -.03), P3(.01, .21, .0)], [.026*s, .018*s, .008*s], CU, c, 9, 3); [I.ajoute([P3(q*.11, .03, .06), P3(q*.11, .03, -.02), P3(q*.23, .0, .07)], [[0, 1, 2], [2, 1, 0]], CU, c) for q in (-1, 1)]; I.tour([(.12*s, 0), (.06*s, .12*s), (.0, .24*s)], 14, CU, P3(0, -.0, .12), ton=nu(I, ROUILLE))
    if k == 5: [I.tube([P3(q*.045, .09, -.07), P3(q*.075, .12, -.06), P3(q*.08, .12, .0)], [.012*s, .01*s, .002*s], EM, C[CREM], 7, 2) or B_((q*.1, .02, .12), (.03, .012, .04), c, 1) for q in (-1, 1)]
    if k == 6: [I.tube([P3(q*.04, .03, .12), P3(q*.055, .02, .26), P3(q*.05, .03, .38)], [.02*s, .03*s, .012*s], CU, c, 9, 2) or I.boule(P3(q*.052, .035, .26), (.014*s, .012*s, .07*s), CU, 1, ton=nu(I, '#d9a090')) for q in (-1, 1)]; [I.bloc(P3(q*.011, .1, -.085), (.018*s, .01*s, .03*s), EM, .003, ton=C[CREM]) for q in (-1, 1)]
    if k == 7: [I.rond(P3(math.cos(a)*.12, .03, math.sin(a)*.15), P3(math.cos(a)*(.2+.03*(i % 2)), .02, math.sin(a)*(.235+.03*(i % 2))), .022*s, .001, 5, CU, ton=c if i % 2 else nu(I, ROUILLE)) for i, a in enumerate([j/16*tau for j in range(16)])]
    if k == 8: [O.feuille(I, P3(x, .03, .12), (x*4, 0, 1), .13*s, .035*s, '#2f2f38', CU, courbe=.1) for x in (-.09, -.05, 0, .05, .09)]
    if k == 9: [B_((q*.1, .02, .125), (.04, .02, .04), c, 2) or B_((q*.1, .036, .125), (.022, .01, .022), d, 1) for q in (-1, 1)]
def mur_de_masques(I, l=2.6, h=1.2, n=5, m=2, k0=0):
    """le mur des masques : dix visages qui regardent la porte"""
    I.bloc((0, -.012, 0), (l, .024, h), B, .012, ton=nu(I, BOIS_)); [I.bloc((0, -.03, s*(h/2-.02)), (l+.04, .05, .05), B, .012, ton=nu(I, OCRE_)) for s in (-1, 1)]; [pose(I, masque, -l/2+l/n*(i+.5), -.02, (j-(m-1)/2)*h/m-.03, k0+i+j*n, 1.0+.12*((i+j) % 2)) for i in range(n) for j in range(m)]
def cadre_peau(I, l=1.0, h=1.35, k=0, motif=False):
    """une peau tendue sur son cadre par des lacets"""
    [I.poutre((s*l/2, 0, 0), (s*l/2, 0, h), .055, .05, B, .014, ton=nu(I, 'gris')) for s in (-1, 1)]; [I.poutre((-l/2-.06, -.01, z), (l/2+.06, -.01, z), .055, .05, B, .014, ton=nu(I, 'gris')) for z in (.06, h-.06)]; c = PEAUX[k % 7]; n = 40; R_ = lambda t: (.36+.05*math.cos(2*t)+.07*abs(math.cos(2*t))**3*(1 if math.sin(t*2) else 1)+.02*ns(t*2, k))
    P_ = [(math.cos(i/n*tau)*R_(i/n*tau)*l, h/2+math.sin(i/n*tau)*R_(i/n*tau)*h*.98) for i in range(n)]; I.ajoute([(x, -.02, z) for x, z in P_], [list(range(n))], CU, nu(I, c)); I.ajoute([(x*.985, -.012, h/2+(z-h/2)*.985) for x, z in P_], [list(range(n-1, -1, -1))], CU, nu(I, c, .75, .85)); [I.tube([(P_[i][0], -.018, P_[i][1]), (max(-l/2, min(l/2, P_[i][0]*1.6)), -.01, h/2+max(-h/2+.06, min(h/2-.06, (P_[i][1]-h/2)*1.5)))], .003, TI, C['lin_'], 3) for i in range(0, n, 3)]
def etabli_cuir(I, l=1.9, p=.8):
    """ce qu'il y a sur l'établi : la botte sur sa forme, le patron, les emporte-pièces, les alênes, le fil, les chutes"""
    pose(I, botte, -.55, .02, .002, '#7a4a2c', 1.0, rz=.5); pose(I, forme_pied, -.3, .2, .002, rz=-.4); pose(I, forme_pied, -.22, -.12, .002, rz=.2); I.nappe(lambda a, b: (-.02+(a-.5)*.6, (b-.5)*.5, .004+.004*ns(a*4, b*4)), 12, 10, CU, nu(I, PEAUX[2])); [I.tube([(-.2+.36*math.cos(t)*.6+.15, .17*math.sin(t), .011) for t in [i/20*tau for i in range(20)]], .002, MA, C['creme'], 3, 0, True)]; pose(I, O.couteau, .3, -.1, .012, .24, rz=1.0)
    for i in range(7): x = .5+.06*i; I.rond((x, .24, .0), (x, .24, .11), .01, .012, 8, ME, ton=nu(I, 'fer', .9, 1.3))
    for i in range(5): y = -.2+.07*i; I.tube([(.52, y, .016), (.62, y, .016)], [.016, .012], B, nu(I, ('rouge', 'miel', 'chene')[i % 3]), 8); I.tube([(.62, y, .016), (.71, y, .014)], [.004, .001], ME, nu(I, 'fer', 1, 1.4), 5)
    pose(I, O.bobine, .8, -.05, .002); pose(I, O.bobine, .84, .08, .002); pose(I, O.marteau, .15, .24, .012, .3, .05, 'miel', rz=1.4) if False else None; pose(I, O.bougie, .82, .28, .002, .12, .02); pose(I, masque_en_cours, -.82, -.02, .002)
def masque_en_cours(I): I.tour([(.09, 0), (.095, .02), (.03, .035), (.028, .13)], 16, B, ton=nu(I, 'chene')); I.boule((0, 0, .24), (.105, .095, .135), B, 3, ton=nu(I, 'clair')); 
def botte(I, c='#7a4a2c', k=1.0, h=.3):
    q = nu(I, c); I.tube([(0, .02*k, .07*k), (0, .02*k, .16*k), (0, .025*k, h*k)], [.05*k, .047*k, .062*k], CU, q, 14, 2); I.tour([(.063*k, h*k-.03*k), (.068*k, h*k), (.056*k, h*k+.002), (.05*k, h*k-.05*k)], 14, CU, (0, .025*k, 0), ton=nu(I, c, .72, .82)); I.tube([(0, .055*k, .05*k), (0, -.03*k, .05*k), (0, -.12*k, .042*k), (0, -.165*k, .035*k)], [.048*k, .055*k, .05*k, .025*k], CU, q, 13, 3); I.bloc((0, -.045*k, .01*k), (.095*k, .25*k, .02*k), CU, .008, ton=C['sombre']); I.bloc((0, .06*k, .012*k), (.09*k, .06*k, .03*k), B, .006, ton=C['sombre'])
def forme_pied(I, k=1.0): I.tube([(0, .1*k, .035*k), (0, 0, .045*k), (0, -.09*k, .032*k), (0, -.135*k, .025*k)], [.032*k, .04*k, .042*k, .018*k], B, nu(I, 'miel'), 12, 3); I.tube([(0, .08*k, .05*k), (0, .09*k, .12*k)], [.034*k, .03*k], B, nu(I, 'miel'), 11)
def rayon_bottes(I, l=1.8, h=2.1, p=.34, nz=4):
    """les bottes finies, par paires, étiquetées ; en haut les sacs, en bas les sabots"""
    c = BOIS_; I.bloc((0, -.012, h/2), (l, .022, h), B, .004, ton=C['#6f8468']); [I.bloc((s*l/2, -p/2, h/2), (.05, p, h), B, .012, ton=nu(I, c)) for s in (-1, 1)]; hz = (h-.2)/nz; [I.bloc((0, -p/2, .1+hz*j), (l, p, .035), B, .009, ton=nu(I, c, 1.05, 1.25)) for j in range(nz+1)]
    for j in range(nz):
        n = 5
        for i in range(n):
            x = -l/2+.2+(l-.4)*i/(n-1); q = PEAUX[(i*3+j*2) % 7]; k = (.95, 1.0, .85, .7)[j]
            if j == 3: sac(I, x, -p*.5, .118+hz*j, q)
            else: [pose(I, botte, x+s*.06, -p*.42, .118+hz*j, q, k*(1 if hz > .4 else .9), (.18, .3, .24)[j], rz=s*.12) for s in (-1, 1)]
def sac(I, x, y, z, c): I.nappe(lambda a, b: (x+math.cos(a*tau)*(.1-.02*b), y+math.sin(a*tau)*(.05-.02*b), z+.18*b), 16, 6, CU, nu(I, c), True); I.nappe(lambda a, b: (x+(a-.5)*.19, y-.052+.0*b, z+.18-.1*b*(1-1.5*(a-.5)**2)), 10, 5, CU, nu(I, c, .7, .8)); I.boule((x, y-.058, z+.09), .01, ME, 1, ton=C['laiton']); I.tube([(x-.07, y, z+.17), (x-.05, y, z+.25), (x+.05, y, z+.25), (x+.07, y, z+.17)], .008, CU, nu(I, c, .7, .8), 6, 2)
def cuve_tan(I, r=.5, h=.7, c='#6a3a24'):
    """une cuve de tan, cerclée, les peaux qui trempent, la perche"""
    O.tonneau(I, r*.93, h, 'gris') if False else I.tour([(r*.94, 0), (r, h*.4), (r*.97, h), (r*.9, h), (r*.9, h*.82), (.003, h*.82)], 26, B, ton=nu(I, 'gris')); [I.tour([(r*1.0, z), (r*1.02, z), (r*1.02, z+.05), (r*1.0, z+.05)], 26, ME, ton=nu(I, 'fer')) for z in (h*.2, h*.7)]; I.tour([(r*.895, h*.86), (.003, h*.862)], 24, LI, ton=C[c]); [I.nappe(lambda a, b: (u_*r*.5+(a-.5)*.3, (b-.5)*r*2.02+0, h+.012+.03*math.cos((b-.5)*math.pi)-(.32*max(0, abs(b-.5)-.42)*9*.4)), 8, 18, CU, nu(I, PEAUX[i])) for i, u_ in enumerate((-.7, .75))]; I.tube([(.1, -.1, h*.6), (.34, .3, h+.75)], .017, B, nu(I, 'miel'), 8)
def rouleaux_cuir(I, l=1.3, h=1.0, p=.45):
    """les cuirs roulés, dans leur râtelier, de toutes les teintes"""
    [I.poutre((sx*l/2, -p*q, 0), (sx*l/2, -p*q, h), .055, .055, B, .014, ton=nu(I, 'chene')) for sx in (-1, 1) for q in (.12, .88)]; [I.poutre((-l/2, -p*q, z), (l/2, -p*q, z), .05, .05, B, .012, ton=nu(I, 'chene')) for z in (.14, .5) for q in (.12, .88)]
    k = 0
    for z in (.24, .6):
        for i in range(6): x = -l/2+.15+(l-.3)*i/5; r = I.r.uniform(.07, .095); q = PEAUX[k % 7]; k += 1; I.rond((x, 0, z), (x, -p-.05, z), r, r, 16, CU, ton=nu(I, q)); I.tube([(x+math.cos(t)*r*(1-t/22), -p-.053, z+math.sin(t)*r*(1-t/22)) for t in [j*.6 for j in range(26)]], .006, CU, nu(I, q, .65, .75), 5)
    for i in range(4): x = -l/2+.22+(l-.44)*i/3; I.rond((x, 0, .97), (x, -p, .97), .1, .1, 16, CU, ton=nu(I, PEAUX[(i*2+1) % 7]))
def petit_theatre_carnaval(I, l=1.1, h=1.95):
    """le mannequin du carnaval : la grande cape de plumes de cuir et le masque du cerf"""
    I.tour([(.25, 0), (.27, .04), (.05, .07)], 18, B, ton=nu(I, 'chene')); I.rond((0, 0, .05), (0, 0, 1.45), .025, .022, 9, B, ton=nu(I, 'chene')); n = 9
    for j in range(n):
        z = .3+j*.125; R_ = .36-.02*j if j < 7 else .22-.05*(j-7); q = int(R_*42); [O.feuille(I, (math.cos(a)*R_*.92, math.sin(a)*R_*.62, z+.14), (math.cos(a)*.35, math.sin(a)*.3, -1), .2, .085, PEAUX[(i+j*2) % 7] if (i+j) % 4 else ROUILLE, CU, courbe=.05) for i, a in enumerate([t/q*tau+j*.2 for t in range(q)])]
    I.tour([(.33, .2), (.32, .8), (.2, 1.3), (.09, 1.42)], 20, CU, ton=nu(I, FAUVE, .6, .7), sx=1) if False else None; I.boule((0, 0, 1.55), (.1, .1, .14), B, 2, ton=nu(I, 'clair')); pose(I, masque, 0, .0, 1.56, 3, 1.15)
def comptoir_tanneur(I, l=2.6, p=.62, h=.97):
    """le comptoir : des panneaux de cuir repoussé, cloutés de laiton"""
    I.bloc((0, 0, h/2), (l-.04, p-.08, h-.06), B, .015, ton=nu(I, BOIS_)); I.bloc((0, 0, h-.03), (l+.06, p+.06, .06), B, .02, ton=nu(I, 'miel')); n = 4; w = l/n
    for i in range(n):
        x = -l/2+w*(i+.5); I.bloc((x, -p/2+.03, h/2), (w-.08, .03, h-.22), CU, .012, ton=nu(I, (FAUVE, ROUILLE)[i % 2])); V_.pose_dessin(I, D.tr((D.epi(.4, CREM), D.fleur(.13, CREM, OCRE_, 8), D.spirale(.15, CREM, 2, .02), D.etoile(.13, CREM, 8, .45))[i], x, h/2-(.2 if i == 0 else 0)), -p/2+.014)
        [I.boule((x+sx*(w/2-.075)*t, -p/2+.013, h/2+sz*(h/2-.145)), .009, ME, 1, ton=C['laiton']) for sx in (-1, 1) for sz in (-1, 1) for t in (0, .25, .5, .75, 1)]
def salle(b, I):
    A, = pieces_de(b, I, 'tannerie'); S = Vie(I, b, A); r = I.r; X, Y, H = S.X, S.Y, S.H; A.b = [q for q in A.b if q[3] != 'atre']; A.zones = [rect(1.75, 3.35, -Y, -Y+1.25)]; A.cibles = [(2.6, -Y+.8), (-.3, -1.6), (2.3, .2), (-3.0, -.3), (-.6, 1.9), (3.9, 1.6)]
    coque(S, ('planches', '#7f6248'), '#33241c', SAUGE, {'v':'#a86a42', 'g':SAUGE, 'd':'#a86a42', 'a':SAUGE}, '#4a3428', .9, '#4a3426', '#94703f', (-1.4, 1.3), .95, 2, .17, solives=('#5a4030', '#5a4030', ROUILLE, '#5a4030', '#5a4030', '#5f7a5c'))
    frises(S, 'avgd', .9, lambda I, L: D.filet(I, L, 0, .04, OCRE_)); frises(S, 'avgd', .5, suite((D.trait([(-.05, -.05), (.05, .05)], .018, CREM, 1)+D.trait([(-.05, .05), (.05, -.05)], .018, CREM, 1), D.rond(0, 0, .018, OCRE_, 8)), .14)); frises(S, 'avgd', 2.02, suite((patte_bete(.06, CREM), D.tr(D.brin(.17, '#c9b06a'), 0, -.08), patte_bete(.05, OCRE_), D.tr(D.brin(.17, CREM), 0, -.08)), .3))
    # LA BOUTIQUE, face à la porte : le comptoir clouté, le mur de bottes, le mannequin
    CX, CY = 3.0, -.95; S.sol(comptoir_tanneur, CX, CY, 0, 2.75, .68, 1.0, 2.7, nom='comptoir'); S.occ.append(('d', -1.35, -.55, 0, 1)); hc = .972; S.sol(rayon_bottes, 3.2, .62, 0, 2.0, .38, 2.15, 1.95, 2.05, dy=-.17, nom='mur de bottes'); S(dos, 3.2, .63, .003, 180, 1.9, 2.0, '#4a3426', ('bobines', 'boites', 'gres'), 5); S.contre('a', 4.45, petit_theatre_carnaval, .85, .8, 1.95, centre=True)
    for f, x, y, a, *k in ((botte, -1.05, 0, 20, '#8a3f34', 1.0), (botte, -.9, .04, 35, '#8a3f34', 1.0), (sac_pose, -.5, 0, 0, '#c4935a'), (masque_pose, .1, .02, 0, 0), (O.livre_ouvert, .55, 0, 0, .3, .22, 'papier', O.lignes), (O.bobine, .9, .1, 0), (O.bougie, 1.1, 0, 0, .12, .02)): S(f, CX+x, CY+y, hc, a, *k)
    # les masques, le grand mur du fond ; l'établi au milieu
    for t, k0 in ((0, 0), (-2.75, 5), (2.75, 7)): S.acc('v', t, 1.48, mur_de_masques, 1.3, .58, .6, 1.16, 1.08, 2, 2, k0, y=-.06)
    ht = S.sol(O.table_u, -.5, .15, 0, 2.05, .9, .82, 2.0, .88, .8, nom='etabli'); S(etabli_cuir, -.5, .15, ht+.004, 0, 1.9, .8); S.sol(O.tabouret_u, -.4, .92, 0, .36, .36, .5, nom='tabouret')
    S.contre('g', .1, cheminee_u, 1.7, .82, H, 1.6, H-.06, .74, '#b9a084', '#4a3426', n='#cheminee'); S.monte(-X+1.15, .1, .8, 32, (1, .5, .2))
    # LA TANNERIE : les cuves, les peaux tendues, les cuirs roulés
    S.contre('g', -1.85 if False else -1.6, cuve_tan, 1.1, 1.1, .75, .5, .68, centre=True); S.contre('a', -4.35, cuve_tan, 1.1, 1.1, .75, .46, .62, '#8a5a34', centre=True); S.sol(cadre_peau, -2.35, -1.95, 65, 1.15, .3, 1.6, 1.1, 1.55, 0, nom='peau tendue'); S.contre('a', -1.7, cadre_peau, 1.2, .16, 1.7, 1.15, 1.62, 2, centre=True, jeu=.06); S.contre('a', 1.1, rouleaux_cuir, 1.35, .52, 1.1)
    S.contre('v', -4.4, lit_u, 1.3, 2.05, 1.2, 1.2, 1.95, (FAUVE, CREM, SAUGE), centre=True, n='lit') if False else S.contre('g', 2.35, lit_u, 1.35, 2.05, 1.0, 1.25, 1.95, (ROUILLE, CREM, SAUGE), centre=True, n='lit'); S.contre('d', 3.0, evier_u, 1.05, .6, .95, 1.0, .56, .84); S.contre('v', 4.2 if False else 2.75, O.coffre, 1.3, .52, .52, 1.25, .48, .46, False, 'sombre', centre=True)
    S(D.peau, -2.6, 1.9, .004, 20, 1.7, 1.2, '#7a5238', '#4f3323'); S(D.peau, 2.55, -2.3, .004, 95, 1.25, .9, '#c9b08a', '#8a6a4a') if False else S(tapis_u, 2.6, -2.35, .004, 0, .95, 1.25, (ROUILLE, CREM, SAUGE, OCRE_)); menage_u(S, 'd', 1.35); S.rideaux((CREM, ROUILLE)); PT = [(forme_pied, .12), (botte, .14, '#7a4a2c', .7, .22), (O.bobine, .05), (sac_pose, .13, '#b9824e'), (O.pot, .09, .07, .17, 'gres', 'embleu'), (D.bocal_vide, .08, .055, .16), (O.bougie, .07, .12, .018), (O.pile_livres, .14, 3), (masque_pose, .15, 6), (masque_pose, .15, 4)]
    S.bords(('boites', 'gres', 'vides', 'paniers', 'bobines'), PT, ('etagere', 'etagere', 'armoire'), ('table', 'coffre', 'banc', 'commode'), cols=(ROUILLE, CREM, SAUGE)); S.comble(('gres', 'boites', 'vides', 'bobines'), [(masque, .34, .2, .42, (1.35, 1.5), k, 1.0) for k in (8, 4, 7, 2, 9, 5)], 24, (1.4, 1.65), (1.3, 1.5, 1.7))
    S.milieu([(cuve_tan, 1.05, 1.05, .75, .46, .6, '#4f2f22'), (gueridon_u, .76, .76, .95, (CREM, ROUILLE)), (tas_peaux, .8, .7, .4), (O.billot, .7, .7, .55, .3, .5), (plante_u, .5, .5, 1.3), (cadre_peau, 1.1, .3, 1.55, 1.0, 1.45, 4)], .55); S.coins([(O.panier, .42, .42, .3, .18, .22, True, 'racine'), (tas_peaux, .8, .6, .35), (O.seau, .34, .34, .3, .13, .24, True), (D.caisse_bocaux, .5, .34, .3, 3, 2, .055, .16)])
    S.pend([(O.bouquet_pendu, .4, 'thym', .34), (peau_pendue, .55), (ail, .5, 7), (peau_pendue, .5, 3), (panier_pendu, .45, .13, .1)], 14); W_ = (1, .72, .42)
    for x, y, e in ((2.2, -.15, 24), (4.0, -.2, 20), (-.5, -.35, 28), (-3.0, 1.5, 22), (-2.6, -2.6, 20), (1.2, 2.2, 22)): S.lampe(x, y, H-.29, e, .26, .085, .06, c=W_)
    S.monte(2.6, -2.5, 2.0, 11, W_); S.monte(0, Y-1.0, 1.8, 9, W_); S.jour(7); S.fini(); return [(p, e*.75, c) for p, e, c in S.lum], [A]
def patte_bete(r=.06, c=CREM): return D.rond(0, -.2*r, .5*r, c, 10)+sum((D.petale(math.cos(a)*r*.7, math.sin(a)*r*.7, r*.6, r*.3, a, c) for a in (.5, 1.2, 1.94, 2.64)), [])
def sac_pose(I, c): sac(I, 0, 0, 0, c)
def masque_pose(I, k=0): I.tube([(0, .06, .0), (0, .04, .16)], .012, B, nu(I, 'chene'), 7); I.tour([(.08, 0), (.085, .015), (.003, .02)], 14, B, (0, .05, 0), ton=nu(I, 'chene')); pose(I, masque, 0, .03, .2, k, .95)
def tas_peaux(I): [I.nappe(lambda a, b: ((a-.5)*.72*(1-.03*i)+u_, (b-.5)*.58*(1-.03*i)+v_, .012+.034*i+.008*ns(a*5, b*5, i)-.02*max(0, abs(a-.5)-.42)*6), 14, 12, CU, nu(I, PEAUX[(i*2+1) % 7])) for i in range(8) for u_, v_ in ((u(I, .03), u(I, .03)),)]
def peau_pendue(I, k=0): I.tube([(0, 0, .02), (0, 0, -.08)], .005, TI, C['lin_'], 4); I.nappe(lambda a, b: ((a-.5)*(.1+.22*math.sin(b*2.6))*1.2, .02*math.sin(a*9)*b, -.07-.42*b), 12, 10, CU, nu(I, PEAUX[k % 7]))
