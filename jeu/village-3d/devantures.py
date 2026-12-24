"""Ce qui fait qu'on reconnaît une maison en se promenant : son enseigne sculptée, sa devanture, son auvent, ce qui est accroché à sa façade.
Tout est attaché à la maison (murs et toit). Ce qui est posé par terre autour est dans autour.py."""
import math
from mathutils import Matrix, Vector, noise
import objets as O, objets2 as O2, objets3 as O3, deco as D, facades as FA, batiments as BA
from batiments import maison, banc, halle, planches, lanterne, T, R
from facades import pan, nu, C, u, BOIS, B, P, EN, CU, TI, OS, ME, PA, MA, EM, tau, PIERRES
from salles import pose, jambon, saucisses, ail
FER = '#57524c'
K = lambda k: Matrix.Scale(k, 4)
def face(F, b, c='a', haut=False): return F.dans(F.face(c, b['w'], b['ds'] if haut else b['d']))
def decoupe(F, pts, e, c, y=0, k=1.0):
    """une silhouette sciée dans une grosse planche, les bords adoucis"""
    n = len(pts); cx, cz = sum(p[0] for p in pts)/n, sum(p[1] for p in pts)/n; P_ = lambda q, yy: [(k*(cx+(x-cx)*q), y+yy, k*(cz+(z-cz)*q)) for x, z in pts]; q = nu(F, c); d = tuple(v*.72 for v in q)
    vs = P_(.94, -e/2)+P_(1, -e/2+e*.18)+P_(1, e/2-e*.18)+P_(.94, e/2); f = [list(range(n)), list(range(4*n-1, 3*n-1, -1))]+[[j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n] for j in range(3) for i in range(n)]; F.ajoute(vs, f, B, [q, q]+[d]*(3*n), True)
def lisse(pts, n=3): return [(p[0], p[1]) for p in D.lisse(pts, n)]
# ------------------------------------------------------------------ les enseignes : de gros objets de bois, de fer ou de terre, pendus au-dessus de la rue
def e_pain(F):
    F.boule((0, 0, -.38), (.52, .19, .23), B, 3, .03, ton=nu(F, '#b0824c')); [F.tube([(x-.05, -.1, -.24+.0*x), (x, -.0, -.165), (x+.05, .1, -.24)], [.03, .036, .03], B, nu(F, '#d9b88a', .92, 1.05), 6, 2) for x in (-.26, -.09, .09, .26)]; return (-.3, .3), -.2
def e_chope(F):
    n = 14; [F.bloc((math.cos(a)*.2, math.sin(a)*.2, -.42), (.04, .098, .56), B, .01, (0, 0, a), ton=nu(F, '#8a6040', .8, 1.12)) for a in [i/n*tau for i in range(n)]]; F.tour([(.19, 0), (.19, .03)], 14, B, (0, 0, -.68), ton=nu(F, '#5c4030')); [F.tour([(.225, 0), (.232, .02), (.225, .045)], 16, ME, (0, 0, z), ton=nu(F, FER)) for z in (-.66, -.44, -.2)]
    F.tube([(.21, 0, -.24), (.4, 0, -.26), (.42, 0, -.5), (.22, 0, -.58)], .035, B, nu(F, '#6a4a33'), 8, 3); [F.boule((math.cos(i*2.4)*.13, math.sin(i*2.4)*.13, -.13+.03*(i % 3)), .085, B, 2, .1, ton=nu(F, '#d8c9a8')) for i in range(9)]; return (-.17, .17), -.14
def e_bougie(F):
    F.tour([(.115, 0), (.12, .1), (.112, .4), (.118, .55), (.09, .58), (.03, .575)], 14, B, (0, 0, -.88), ton=nu(F, '#cdb98e', .95, 1.05)); [F.tube([(math.cos(a)*.112, math.sin(a)*.112, -.32), (math.cos(a)*.13, math.sin(a)*.13, -.4), (math.cos(a)*.128, math.sin(a)*.128, -.4-l)], [.02, .026, .03], B, nu(F, '#d6c49c'), 6, 1) for a, l in ((.4, .1), (2.1, .2), (3.7, .07), (5.2, .15))]
    F.tour([(.03, 0), (.2, .02), (.24, .07), (.2, .06), (.03, .04)], 14, ME, (0, 0, -.93), ton=nu(F, FER)); F.tour([(.01, 0), (.055, .05), (.06, .1), (.03, .19), (.004, .27)], 9, B, (0, 0, -.29), ton=nu(F, '#c08a45')); return (-.02, .02), -.03
def e_cor(F):
    p = [(-.34+.0, 0, -.2), (-.3, 0, -.38), (-.12, 0, -.55), (.12, 0, -.52), (.27, 0, -.34), (.3, 0, -.12)]; F.tube(p, [.022, .034, .05, .068, .09, .13], B, nu(F, '#94714a'), 12, 5); F.tour([(.135, 0), (.15, .03), (.12, .035)], 14, ME, (.3, 0, -.15), ton=nu(F, '#8a7650')); [F.tube([(x+math.cos(a)*r, math.sin(a)*r, z) for a in [i/12*tau for i in range(12)]], .012, ME, nu(F, '#8a7650'), 5, 0, True) for x, z, r in ((-.32, -.32, .034),)]
    F.tube([(-.32, 0, -.24), (-.1, .03, -.02), (.2, .0, -.2)], .014, CU, nu(F, '#6b4a32'), 6, 4)
    with F.dans(T((-.02, -.0, -.31)) @ R(.12, 4, 'Y')): F.bloc((0, 0, 0), (.3, .035, .2), B, .01, ton=nu(F, '#d2c09a')); [F.poutre((s*.145, y, .09), (0, y, -.02), .014, .008, B, .001, ton=C['#7a5b3f']) for s in (-1, 1) for y in (-.021, .021)]; [F.boule((0, y, -.02), (.035, .014, .035), B, 1, ton=nu(F, '#7a3a2c')) for y in (-.022, .022)]
    return (-.3, .3), -.16
def e_fer(F):
    with F.dans(T((0, -.03, -.42)) @ R(math.pi/2, 4, 'X') @ R(math.pi, 4, 'Z') @ K(4.6)): O.fer(F, 1.0, FER)
    return (-.16, .16), -.1
def e_cheval(F):
    pt = lisse([(-.3, -.78), (.12, -.78), (.1, -.5), (.2, -.38), (.42, -.34), (.5, -.22), (.42, -.12), (.2, -.06), (.08, .04), (.04, .16), (-.03, .06), (-.14, .0), (-.3, -.2), (-.36, -.5)], 3); pt = [(x*.95, z*.95-.18) for x, z in pt]; decoupe(F, pt, .11, '#8a6040')
    [F.tube([(-.1-.05*i, y, -.13-.09*i), (-.19-.04*i, y*1.3, -.2-.1*i), (-.24-.028*i, y, -.33-.1*i)], [.03, .034, .012], B, nu(F, '#4a3527'), 6, 2) for i in range(5) for y in (-.05, .05)]; [F.boule((.13, y, -.27), (.025, .014, .025), B, 1, ton=C['#1f1712']) for y in (-.055, .055)]; [F.tube([(.36, y, -.48), (.3, y, -.36), (.26, y, -.26)], .013, CU, nu(F, '#5a3d2a'), 5, 2) for y in (-.062, .062)]; [F.tube([(.3, y, -.36), (.05, y, -.4), (-.1, y, -.22)], .013, CU, nu(F, '#5a3d2a'), 5, 2) for y in (-.062, .062)]; return (-.05, .0), -.12
def e_ciseaux(F):
    for s in (-1, 1):
        y = s*.018; F.ajoute([(x*s, y+dy, z) for dy in (-.012, .012) for x, z in ((.02, -.42), (.075, -.46), (.13, -.75), (.15, -1.0), (.09, -.8), (-.0, -.5))], [[0, 1, 2, 3, 4, 5], [11, 10, 9, 8, 7, 6]]+[[i, 6+i, 6+(i+1) % 6, (i+1) % 6] for i in range(6)], ME, nu(F, '#77716a')); F.tube([(s*.03, y, -.5), (-s*.02, y, -.4), (-s*.09, y, -.3)], [.03, .028, .022], ME, nu(F, FER), 8, 2); F.tube([(-s*.15+math.cos(a)*.095, y, -.2+math.sin(a)*.12) for a in [i/16*tau for i in range(16)]], .022, ME, nu(F, FER), 7, 0, True)
    F.boule((0, 0, -.455), (.035, .04, .035), ME, 1, ton=nu(F, '#8a837a')); return (-.15, .15), -.08
def e_bouquet(F):
    """le bouquet d'herbes, grand comme un enfant, la tête en bas ; dessous, le mortier de pierre"""
    r = F.r; tg = ('#7f8a62', '#8f9670', '#6f7a52')
    for i in range(90):
        a = i*2.4; q = math.sqrt((i+.5)/90); L = r.uniform(.62, .82); x, y = math.cos(a)*q, math.sin(a)*q; p = [(x*.05, y*.05, -.06), (x*.07, y*.07, -.26), (x*.2, y*.2, -.26-L*.55), (x*.27, y*.27, -.2-L*(1-.18*q))]; F.tube(p, [.006, .006, .005, .003], MA, nu(F, tg[i % 3], .8, 1.15), 4, 1)
        [O.feuille(F, tuple(p[2][j]*(1-t)+p[3][j]*t for j in range(3)), (math.cos(a+k), math.sin(a+k), -.8), .1, .04, tg[(i+k) % 3]) for k, t in enumerate((.1, .45, .8))]
        if i % 2: z = p[3][2]; c = ('#8d7fa0', '#8d7fa0', '#c2a15a')[i % 3]; [F.boule((p[3][0], p[3][1], z-.025*j), (.016, .016, .018), MA, 1, .1, ton=nu(F, c)) for j in range(4)]
    F.tube([(math.cos(a)*.08, math.sin(a)*.08, -.25) for a in [i/12*tau for i in range(12)]], .016, TI, nu(F, '#b9a67e'), 6, 0, True); F.tube([(0, 0, 0), (.0, 0, -.1)], .014, TI, nu(F, '#b9a67e'), 6); return (0, 0), -.06
def e_mortier(F):
    F.tour([(.12, 0), (.13, .04), (.08, .09), (.17, .16), (.25, .36), (.27, .42), (.23, .42), (.2, .36), (.05, .2)], 16, B, (0, 0, -.62), ton=nu(F, '#94744f')); F.tube([(.05, 0, -.36), (.16, 0, -.12), (.2, 0, -.02)], [.055, .03, .045], B, nu(F, '#6f5038'), 9, 2); return (-.2, .2), -.22
def e_cochon(F):
    pt = lisse([(-.46, -.42), (-.42, -.3), (-.25, -.2), (.1, -.17), (.27, -.2), (.33, -.12), (.38, -.24), (.47, -.33), (.54, -.38), (.52, -.47), (.42, -.5), (.34, -.55), (.3, -.62), (.3, -.74), (.22, -.74), (.2, -.62), (-.18, -.62), (-.22, -.74), (-.32, -.74), (-.33, -.6), (-.44, -.54)], 2); decoupe(F, pt, .1, '#9c6a4c')
    F.tube([(-.45, 0, -.38), (-.54, .02, -.33), (-.53, -.02, -.25), (-.48, .01, -.28), (-.53, 0, -.35)], .016, B, nu(F, '#8a5a40'), 6, 3); [F.boule((.38, y, -.32), (.018, .012, .018), B, 1, ton=C['#1f1712']) for y in (-.05, .05)]; [F.ajoute([(.3, y, -.2), (.4, y*1.2, -.15), (.38, y*1.5, -.3)], [[0, 1, 2]], B, nu(F, '#7a4c36')) for y in (-.055, .055)]; [F.poutre((x, y, -.23), (x+.03, y, -.58), .012, .01, B, .001, ton=C['#6a4430']) for x in (-.2, .04, .2) for y in (-.052, .052)]; return (-.25, .25), -.18
def e_cruche(F):
    F.tour([(.12, 0), (.16, .04), (.27, .24), (.28, .36), (.2, .54), (.12, .62), (.12, .7), (.17, .76), (.14, .76), (.09, .68)], 18, P, (0, 0, -.92), ton=nu(F, '#a5684a')); [F.tour([(q*1.0, 0), (q*1.012, .018), (q, .036)], 18, P, (0, 0, z), ton=nu(F, c)) for q, z, c in ((.279, -.62, '#cdb98e'), (.283, -.57, '#6f4636'), (.273, -.52, '#cdb98e'))]; F.tube([(.1, 0, -.24), (.3, 0, -.22), (.36, 0, -.42), (.27, 0, -.56)], [.03, .032, .032, .026], P, nu(F, '#a5684a'), 8, 3); return (-.09, .09), -.16
def e_botte(F):
    pt = lisse([(-.2, -.12), (.12, -.12), (.13, -.5), (.2, -.64), (.42, -.7), (.5, -.78), (.48, -.86), (-.2, -.86), (-.22, -.6)], 3); decoupe(F, pt, .17, '#7a5238'); F.bloc((.13, 0, -.885), (.68, .19, .05), B, .015, ton=nu(F, '#4a3527')); F.bloc((-.14, 0, -.93), (.16, .18, .07), B, .015, ton=nu(F, '#4a3527')); F.tube([(-.21+.33*t, y, -.17) for y in (-.09,) for t in (0, .5, 1)], .022, B, nu(F, '#a5835c'), 6); [F.boule((.0+.07*i, y, -.72+.0*i), (.012, .008, .012), ME, 1, ton=C[FER]) for i in range(6) for y in (-.088, .088)]; return (-.12, .06), -.12
def e_roue(F, r=.42):
    from salle_bastien import roue
    with F.dans(T((0, 0, -r-.12))): roue(F, r, '#8a6a4a', 9, .06)
    return (-.02, .02), -.13
def e_luth(F):
    import musique
    with F.dans(T((0, .02, -.98)) @ K(1.15)): musique.luth(F, 1.0, '#a5784a', '#5c4030')
    return (0, 0), -.06
def e_poisson(F):
    pt = lisse([(-.5, -.3), (-.32, -.17), (0, -.12), (.25, -.2), (.4, -.32), (.56, -.2), (.52, -.35), (.58, -.52), (.4, -.4), (.24, -.5), (0, -.56), (-.32, -.48)], 3); decoupe(F, pt, .1, '#8b8272'); [F.tube([(x+.05, y, -.24), (x, y, -.34), (x+.05, y, -.45)], .009, B, nu(F, '#6a6256'), 5, 2) for x in (-.18, -.05, .08, .2) for y in (-.052, .052)]; [F.boule((-.36, y, -.29), (.024, .012, .024), B, 1, ton=C['#1f1712']) for y in (-.05, .05)]; return (-.15, .1), -.14
def e_champignon(F):
    F.tour([(.1, 0), (.12, .06), (.08, .3), (.075, .42)], 11, B, (0, 0, -.82), ton=nu(F, '#cbb68e')); F.tour([(.07, -.02), (.3, -.03), (.34, .03), (.28, .16), (.14, .25), (.01, .28)], 16, B, (0, 0, -.42), ton=nu(F, '#8f4f38')); [F.boule((math.cos(a)*q, math.sin(a)*q, -.42+z), (.04, .04, .025), B, 1, ton=nu(F, '#dccba6')) for a, q, z in [(i*2.4, *((.3, .1), (.2, .2), (.08, .26))[i % 3]) for i in range(11)]]; return (0, 0), -.14
def e_chat(F):
    pt = lisse([(-.18, -.86), (.2, -.86), (.24, -.7), (.17, -.48), (.12, -.4), (.18, -.3), (.18, -.2), (.2, -.08), (.12, -.15), (.03, -.15), (-.05, -.08), (-.04, -.2), (-.05, -.3), (0, -.4), (-.12, -.55), (-.2, -.72)], 3); decoupe(F, pt, .09, '#6a4f3c'); F.tube([(-.16, 0, -.82), (-.32, 0, -.8), (-.36, 0, -.62), (-.28, 0, -.5), (-.3, 0, -.4)], [.035, .034, .03, .026, .02], B, nu(F, '#6a4f3c'), 7, 3); [F.boule((x, y, -.25), (.018, .012, .022), B, 1, ton=nu(F, '#cdb05c')) for x in (.02, .11) for y in (-.047, .047)]; return (.07, .07), -.13
def e_scie(F):
    n = 22; L = 1.15; F.ajoute([(-L/2, y, -.42) for y in (-.008, .008)]+[(L/2, y, -.42) for y in (-.008, .008)]+[(-L/2+L*i/(2*n), y, -.62-(.05 if i % 2 else 0)-.05*math.sin(math.pi*i/(2*n))) for y in (-.008, .008) for i in range(2*n+1)], [[0, 2]+[4+i for i in range(2*n, -1, -1)], [3, 1]+[4+2*n+1+i for i in range(2*n+1)], [0, 1, 3, 2]], ME, nu(F, '#7d776e')); [F.tube([(s*L/2, 0, -.66), (s*(L/2+.02), 0, -.4), (s*L/2, 0, -.2)], .032, B, nu(F, '#8a6a4a'), 8, 2) for s in (-1, 1)]; F.tube([(-L/2, 0, -.24), (0, .0, -.21), (L/2, 0, -.24)], .022, B, nu(F, '#8a6a4a'), 7, 2); return (-.3, .3), -.2
def e_epi(F):
    """un épi de blé sculpté et une petite meule"""
    F.tube([(-.05, 0, -.1), (.02, 0, -.5), (0, 0, -.95)], .02, B, nu(F, '#a88a52'), 7, 3); [F.boule((s*(.06+.02*(i % 2)), 0, -.18-.075*i), (.045, .035, .06), B, 1, ton=nu(F, '#bd9a58')) for i in range(6) for s in (-1, 1)]; F.boule((-.02, 0, -.11), (.035, .03, .07), B, 1, ton=nu(F, '#bd9a58')); F.rond((.0, -.05, -.98), (0, .05, -.98), .2, .2, 18, P, ton=nu(F, '#a39a8a')); F.rond((0, -.06, -.98), (0, .06, -.98), .045, .045, 9, P, ton=C['#4a4138']); return (-.04, .0), -.06
def e_vache(F):
    decoupe(F, lisse([(-.17, -.2), (-.1, -.12), (.1, -.12), (.17, -.2), (.16, -.42), (.12, -.62), (.06, -.72), (-.06, -.72), (-.12, -.62), (-.16, -.42)], 2), .12, '#8a6040'); [F.tube([(s*.12, 0, -.15), (s*.32, 0, -.14), (s*.38, 0, .0)], [.035, .028, .008], B, nu(F, '#d2c09a'), 8, 3) for s in (-1, 1)]; [F.boule((s*.24, 0, -.24), (.09, .025, .045), B, 2, ton=nu(F, '#7a5238')) for s in (-1, 1)]; F.boule((0, -.03, -.65), (.11, .06, .07), B, 2, ton=nu(F, '#c9a987')); [F.boule((s*.09, -.065, -.35), (.02, .012, .026), B, 1, ton=C['#1f1712']) for s in (-1, 1)]; F.tour([(.075, 0), (.06, .08), (.03, .1)], 10, ME, (0, 0, -.92), ton=nu(F, '#8a7650')); F.tube([(-.1, 0, -.7), (0, 0, -.84), (.1, 0, -.7)], .015, CU, nu(F, '#5a3d2a'), 5, 2); return (0, 0), -.1
def e_lune(F):
    decoupe(F, [(.3*math.cos(a), -.42+.3*math.sin(a)) for a in [math.radians(70+220*i/14) for i in range(15)]]+[(.1+.23*math.cos(a), -.42+.23*math.sin(a)) for a in [math.radians(290-220*i/14) for i in range(1, 14)]], .07, '#b39c6c'); [decoupe(F, [(x+q*math.cos(a), z+q*math.sin(a)) for a, q in [(math.pi/2+i*math.pi/5, r if i % 2 == 0 else r*.42) for i in range(10)]], .05, '#b39c6c') for x, z, r in ((.17, -.3, .1), (.3, -.55, .07))]; return (.0, .02), -.14
def e_livre(F): 
    [F.bloc((s*.2, 0, -.42+.0*s), (.4, .06, .46), B, .015, (0, 0, s*.28), ton=nu(F, '#cdb98e')) for s in (-1, 1)]; [F.bloc((s*.2, .035, -.42), (.43, .03, .5), B, .012, (0, 0, s*.28), ton=nu(F, '#6f5038')) for s in (-1, 1)]; [F.bloc((s*.2, -.04-.0*s-.05*0, -.29-.075*i), (.27-.05*(i == 4), .012, .016), B, .002, (0, 0, s*.28), ton=C['#5c4a38']) for s in (-1, 1) for i in range(5)]; return (-.25, .25), -.17
def e_herisson(F):
    F.tube([(0, 0, -.05), (0, 0, -.42)], .02, B, nu(F, '#7a6249'), 7); r = F.r
    for i in range(110): a = i*2.4; z = 1-2*(i+.5)/110; q = math.sqrt(1-z*z); F.tube([(0, 0, -.55), (math.cos(a)*q*.27, math.sin(a)*q*.27, -.55+z*.27)], [.007, .004], ME, nu(F, '#4a4642'), 3)
    F.tube([(0, 0, -.8), (0, .0, -.95)], .012, TI, nu(F, '#8a7a5e'), 5); F.boule((0, 0, -1.0), .06, ME, 1, ton=nu(F, FER)); return (0, 0), -.05
def e_pantin(F): 
    with F.dans(T((0, 0, -.98)) @ K(2.0)): O3.marionnette(F, 1)
    return (0, 0), -.05
def e_quille(F):
    [F.tour([(.05*k, 0), (.09*k, .12*k), (.075*k, .24*k), (.035*k, .36*k), (.055*k, .46*k), (.01, .52*k)], 12, B, (x, 0, -.86), ton=nu(F, c)) for x, k, c in ((-.2, 1.1, '#a5835c'), (0, 1.35, '#8a6a4a'), (.2, 1.1, '#a5835c'))]; F.boule((.1, -.12, -.78), .08, B, 2, ton=nu(F, '#6a4a33')); F.bloc((0, -.02, -.89), (.72, .3, .05), B, .015, ton=nu(F, '#6a5644')); return (-.3, .3), -.86
def e_lanterne(F): O.lanterne(F, .62, .2, .06, 'fer'); return (0, 0), -.0
def e_pont(F):
    m = 9; [F.bloc((math.cos(a)*.3, 0, -.72+math.sin(a)*.26), (.15, .2, .12), B, .015, (0, math.pi/2-a, 0), ton=nu(F, '#94785a')) for a in [math.pi*(i+.5)/m for i in range(m)]]; [F.bloc((x, 0, -.385-.02*abs(x)*3), (.2, .24, .06), B, .012, (0, x*.25, 0), ton=nu(F, '#7a6249')) for x in (-.42, -.21, 0, .21, .42)]; [F.bloc((s*.46, 0, -.6), (.2, .2, .32), B, .02, ton=nu(F, '#8a7055')) for s in (-1, 1)]; return (-.36, .36), -.4
def e_luge(F):
    [F.tube([(-.5, y, -.62), (.3, y, -.63), (.52, y, -.52), (.56, y, -.36)], .03, B, nu(F, '#7a5a40'), 8, 3) for y in (-.2, .2)]; [F.bloc((-.38+.17*i, 0, -.44), (.14, .5, .035), B, .01, ton=nu(F, '#94785a')) for i in range(5)]; [F.poutre((x, y, -.62), (x, y, -.45), .04, .04, B, .01, ton=nu(F, '#6a4a33')) for x in (-.32, .2) for y in (-.2, .2)]; return (-.3, .25), -.4
def e_chou(F):
    from salle_basile import chou
    with F.dans(T((0, 0, -.72))): chou(F, .27, '#7d8a5c')
    F.tube([(math.cos(a)*.2, math.sin(a)*.2, -.5+.04*math.sin(a*3)) for a in [i/14*tau for i in range(14)]], .012, TI, nu(F, '#b9a67e'), 5, 0, True); [F.tube([(math.cos(a)*.2, math.sin(a)*.2, -.5), (0, 0, -.14)], .009, TI, nu(F, '#b9a67e'), 5) for a in (.5, 2.6, 4.7)]; return (0, 0), -.12
ENS = dict(chou=e_chou, luge=e_luge, pain=e_pain, chope=e_chope, bougie=e_bougie, cor=e_cor, fer=e_fer, cheval=e_cheval, ciseaux=e_ciseaux, bouquet=e_bouquet, mortier=e_mortier, cochon=e_cochon, cruche=e_cruche, botte=e_botte, roue=e_roue, luth=e_luth, poisson=e_poisson, champignon=e_champignon, chat=e_chat, scie=e_scie, epi=e_epi, vache=e_vache, lune=e_lune, livre=e_livre, herisson=e_herisson, pantin=e_pantin, quille=e_quille, lanterne=e_lanterne, pont=e_pont)
def poteau_enseigne(F, b, x, quoi, k):
    """le toit de chaume descend trop bas pour y pendre quoi que ce soit : un tronc fourchu planté devant la maison"""
    import assise
    sl = lambda x, y: assise.sol(b, x, y-b['d']/2) if b['id'] not in ('eglise', 'ferme') else -b.get('bas', .3)
    s = 1 if x < (b.get('porte') or 0) else -1; h = 3.05; L = .3+.42*k; s = -s if abs(x+s*L-(b.get('porte') or 99)) < 1.05 else s
    g = sl(x, -1.0)
    with F.obj('enseigne'), face(F, b):
        F.tube([(x, -1.0, g-1.3), (x+u(F, .04), -1.02, g+.9), (x+u(F, .04), -.98, 1.9), (x, -1.0, h+.12)], [.11, .1, .085, .075], B, nu(F, BOIS[F.sty['bois']]), 10, 3); F.tube([(x, -1.0, h-.1), (x+s*L*.6, -1.02, h-.02), (x+s*(L+.3), -1.0, h-.06)], [.06, .055, .045], B, nu(F, BOIS[F.sty['bois']]), 8, 2); F.tube([(x, -1.0, h-.72), (x+s*L*.35, -1.0, h-.4), (x+s*L*.7, -1.0, h-.06)], [.045, .04, .035], B, nu(F, BOIS[F.sty['bois']]), 7, 2)
        for i in range(9): a = i/9*tau+u(F, .2); F.bloc((x+math.cos(a)*.2, -1.0+math.sin(a)*.2, sl(x+math.cos(a)*.2, -1.0+math.sin(a)*.2)-.05), (.17, .21, .3), P, .04, (u(F, .2), u(F, .2), a), ton=nu(F, F.r.choice(PIERRES[F.sty['pierre']])))
        with F.dans(T((x+s*L, -1.0, h-.08)) @ R(-s*.45, 4, 'Z') @ K(k)):
            (q0, q1), zz = ENS[quoi](F); [F.tube([(q, 0, .02), (q+u(F, .006), .004, zz*.5), (q, 0, zz-.03)], .011/k**.5, ME, nu(F, FER), 5) for q in ((q0, q1) if q1-q0 > .05 else (q0,))]
def enseigne(F, b, x, z, quoi, k=1.0, L=None, forge=None, c='a', haut=None, a0=0, poteau=None):
    """le bras sort du mur ; l'objet pend dessous, tourné pour qu'on le voie en remontant la rue. z = la hauteur du bras"""
    L = L or .62+.52*k; haut = z > 2.9 if haut is None else haut; y = -(L-.5*k-.06)
    if not b.get('etage') and b.get('top', 9) < 3.2 and c == 'a' and poteau is not False: return poteau_enseigne(F, b, x, quoi, k)
    with F.obj('enseigne'), face(F, b, c, haut):
        if forge if forge is not None else F.r.random() < .4:
            f = nu(F, FER); F.bloc((x, -.06, z-.08), (.07, .05, .5), ME, .01, ton=f); F.tube([(x, -.05, z), (x, -L*.5, z+.02), (x, -L, z)], .022, ME, f, 7, 3); F.tube([(x, -.06, z-.3), (x, -L*.3, z-.26), (x, -L*.55, z-.02)], .016, ME, f, 7, 3); F.tube([(x, -L+math.cos(a)*.05*(1-i/22)-.03, z+.05+math.sin(a)*.055*(1-i/22)) for i, a in enumerate([-1.5+i*.45 for i in range(16)])], .012, ME, f, 6)
        else: pan(F, (x, .05, z), (x+u(F, .03), -L, z+.03), .1, .11); pan(F, (x, -.02, z-.55), (x, -L*.62, z-.03), .08, .08)
        with F.dans(T((x, y, z-.03)) @ R(math.pi/2+a0, 4, 'Z') @ K(k)):
            (q0, q1), zz = ENS[quoi](F); [F.tube([(q, 0, .02), (q+u(F, .006), .004, zz*.5), (q, 0, zz-.03)], .011/k**.5, ME, nu(F, FER), 5) for q in ((q0, q1) if q1-q0 > .05 else (q0,))]
def au_dessus(F, b, x, z, quoi, k=1.0, y=-.16, c='a', haut=False):
    """le même objet, plaqué à la façade : on le voit de face"""
    with F.obj('enseigne'), face(F, b, c, haut), F.dans(T((x, y, z)) @ K(k)): ENS[quoi](F)
# ------------------------------------------------------------------ les auvents, les étals
def auvent(F, x0, x1, z, p=1.0, pente=.42, couv='bardeau', poteaux=False, bas=None, pal=None):
    """un petit toit contre la façade (on est dans le repère de la façade). z = le bord bas, devant"""
    r = F.r; zh = z+p*pente; n = max(2, round((x1-x0)/.8)); bois = BOIS[F.sty['bois']]; L = math.hypot(p+.12, (p+.12)*pente); a = math.atan(pente)
    with F.obj('auvent'):
        pan(F, (x0-.08, -p, z-.05), (x1+.08, -p, z-.05+u(F, .03)), .13, .12); pan(F, (x0-.05, -.05, zh-.07), (x1+.05, -.05, zh-.07), .11, .11)
        for i in range(n+1): x = x0+(x1-x0)*i/n; pan(F, (x, -.02, zh), (x+u(F, .02), -p-.16, z-.16*pente+.01), .075, .08)
        for x in ([x0+.05, x1-.05] if x1-x0 < 3.4 else [x0+.05, (x0+x1)/2, x1-.05]):
            if poteaux: pan(F, (x, -p, (bas if bas is not None else -.4)-1.2), (x+u(F, .04), -p, z-.08), .15, .15, None, 1.5); [pan(F, (x, -p, z-.55), (x+s*.42, -p, z-.1), .08, .08) for s in (-1, 1) if x0 < x+s*.4 < x1]
            else: pan(F, (x, -.04, z-.62*min(1, p)), (x, -p+.03, z-.08), .1, .1, None, 1.6)
        M = lambda x, q: T((x, -p-.14+(L)*math.cos(a)*q, z-.14*pente+L*math.sin(a)*q+.07)) @ R(a, 4, 'X')
        if couv == 'chaume':
            g0 = FA.mel(C[F.sty['paille']], '#93795c', .5); m = max(4, round((x1-x0)/.3)); X = [x0-.14+(x1-x0+.28)*i/m for i in range(m+1)]; prof = [(-.05, 0), (-.06, .16), (-.03, .24), (.5, .22), (1.0, .2), (1.02, .0)]; vs, tn = [], []
            for x in X:
                for q, h in prof: v = M(x, q) @ Vector((0, 0, h+.03*noise.noise(Vector((x*2, q*3, z))))); vs.append(v); k = (.7 if h < .1 else 1)*(1+.2*noise.noise(Vector((x*3, q*4, 5)))); tn.append(tuple(min(1, w*k) for w in g0))
            w = len(prof); f = [[i*w+j, (i+1)*w+j, (i+1)*w+(j+1) % w, i*w+(j+1) % w] for i in range(m) for j in range(w)]+[list(range(w)), [m*w+j for j in range(w)][::-1]]; F.ajoute(vs, f, 'Paille', [[tn[v] for v in q] for q in f], True, [[(vs[v][0], vs[v][1]*1.1) for v in q] for q in f])
        elif couv == 'toile':
            c = nu(F, pal or '#cdbd9a'); F.nappe(lambda s, t: (x0-.1+(x1-x0+.2)*s, .0-(p+.2)*t, zh+.05-(p+.2)*pente*t-.06*math.sin(t*math.pi)*(1+.5*math.sin(s*n*math.pi*1.0)**2)), 6*n, 8, TI, lambda s, t: nu(F, c, .94, 1.04)); F.nappe(lambda s, t: (x0-.1+(x1-x0+.2)*s, -p-.2-.02*t, zh+.05-(p+.2)*pente-t*(.13+.03*math.sin(s*n*math.pi*4))), 8*n, 2, TI, nu(F, c, .86, .95))
        elif couv == 'planches':
            x = x0-.12
            while x < x1+.1: w = min(r.uniform(.16, .3), x1+.14-x); F.bloc(M(x+w/2, .5) @ Vector((0, 0, .02+u(F, .006))), (w-.012, L*r.uniform(1.0, 1.06), .035), B, .01, (a, u(F, .015), u(F, .01)), ton=nu(F, bois, .74, 1.12)); x += w
        else:
            pal_ = [C[q] for q in FA.TUILES[couv]]; ty = .3; m = max(2, round(L/ty))
            F.bloc(M((x0+x1)/2, .5) @ Vector((0, 0, -.0)), (x1-x0+.2, L, .02), B, .004, (a, 0, 0), ton=nu(F, '#4f3f31'))
            for j in range(m):
                x = x0-.14-r.uniform(0, .1)
                while x < x1+.1: w = r.uniform(.16, .28); g = r.choice(pal_); k = r.uniform(.78, 1.14); g = tuple(min(1, v*k) for v in g); ve = max(0, noise.noise(Vector((x*.8, j*.7, z)))*1.4)*F.sty['mousse']; g = FA.mel(g, '#6c7046', min(.7, ve)); FA.tuile(F, M(x+w/2, (j+.45)/m) @ T((0, 0, .035+u(F, .006))) @ R(-.07+u(F, .03), 4, 'X') @ R(u(F, .04), 4, 'Z'), w*.96, L/m*1.24, .03 if couv.startswith('bardeau') else .045, B if couv.startswith('bardeau') else P, g, -1, 'brute'); x += w
def etal(F, x0, x1, z, p=.62, bas=0, y0=-.12, nappe=None):
    """un étal contre le mur : des tréteaux, trois planches mal équarries. Renvoie le repère du dessus"""
    r = F.r
    with F.obj('etal'):
        for i in range(3): F.bloc(((x0+x1)/2+u(F, .02), y0-p*(i+.5)/3, z-.025), (x1-x0+u(F, .05), p/3-.012, .05), B, .015, (0, u(F, .004), 0), ton=nu(F, '#8f7354', .8, 1.12))
        for x in (x0+.22, x1-.22): [pan(F, (x+s*.02, y0-p*(.1 if s < 0 else .9), bas-.4), (x, y0-p*(.35 if s < 0 else .65), z-.06), .08, .07, 'chene') for s in (-1, 1)]; pan(F, (x, y0-.06, z-.09), (x, y0-p+.06, z-.09), .08, .07, 'chene')
        if nappe: F.nappe(lambda a, b: (x0-.02+(x1-x0+.04)*a, y0-p*min(1, b*1.5)-.02*(b > .66), z+.004-max(0, b-.66)*.8*(1+.12*math.sin(a*19))), 24, 9, TI, nu(F, nappe))
def dessus(F, x, y, z, f, *a, rz=0, k=1.0, nom=None, **kw):
    with F.obj(nom or getattr(f, '__name__', 'objet').strip('_')), F.dans(T((x, y, z)) @ R(rz, 4, 'Z') @ K(k)): f(F, *a, **kw)
def rang(F, x0, x1, y, z, L_, pas=.24, k=1.0):
    n = max(1, round((x1-x0)/pas)); [dessus(F, x0+(x1-x0)*(i+.5)/n, y+u(F, .02), z, *L_[i % len(L_)], rz=u(F, .4), k=k) for i in range(n)]
def suspendus(F, x0, x1, y, z, L_, pas=.3):
    n = max(1, round((x1-x0)/pas)); [dessus(F, x0+(x1-x0)*(i+.5)/n, y+u(F, .03), z+u(F, .02), *L_[i % len(L_)], rz=u(F, .5)) for i in range(n)]
def lanterne_mur(F, x, z, k=1.0): dessus(F, x, -.08, z, O.potence, k=1.35*k, nom='lanterne')
def cadran(F, x, z, r=.6):
    """le cadran solaire : une grande planche ronde, des traits au charbon, une tige de fer"""
    with F.obj('cadran solaire'):
        F.rond((x, -.05, z), (x, -.13, z), r, r*.98, 28, B, ton=nu(F, '#b89f74')); F.tube([(x+math.cos(a)*r*.97, -.13, z+math.sin(a)*r*.97) for a in [i/30*tau for i in range(30)]], .028, B, nu(F, '#6a4f38'), 7, 0, True)
        for i in range(13): a = math.radians(180+15*i); F.poutre((x+math.cos(a)*r*.62, -.134, z+.12*r+math.sin(a)*r*.62), (x+math.cos(a)*r*(.9 if i % 3 else .98)*(.94), -.134, z+.12*r+math.sin(a)*r*.86), .022 if i % 3 else .034, .008, B, .001, ton=C['#4a3a2c'])
        F.tube([(x, -.13, z+.14*r), (x, -.13-r*.62, z-r*.32)], [.02, .01], ME, nu(F, FER), 6); F.tube([(x, -.13, z-r*.4), (x, -.13-r*.4, z-r*.18)], .009, ME, nu(F, FER), 5); F.boule((x, -.14, z+.14*r), (.05, .02, .05), ME, 1, ton=nu(F, FER)); [F.poutre((x+math.cos(a)*r*.13, -.136, z+r*.58+math.sin(a)*r*.13), (x+math.cos(a)*r*.24, -.136, z+r*.58+math.sin(a)*r*.24), .016, .006, B, .001, ton=C['#7a4a30']) for a in [i/9*tau for i in range(9)]]; F.rond((x, -.13, z+r*.58), (x, -.138, z+r*.58), r*.1, r*.1, 14, B, ton=C['#8a5a38'])
def lucarne(F, G, b, x, t=.3, l=1.15, h=.95, c=-1, couv='bardeau'):
    """une lucarne sur le toit : un petit pignon, sa fenêtre, son chapeau"""
    k = b['rise']/(b['ds']/2); y = c*(b['ds']/2)*(1-t); z = b['top']+b['rise']*t+(.1 if b.get('_tuile') else .34); dp = (h+l*.42)/k+.25; M = T((x, y, z)) @ (R(math.pi, 4, 'Z') if c > 0 else Matrix.Identity(4)); r = F.r
    with G.obj('#lucarne'), G.dans(M):
        G.sty = F.sty; e = C[FA.ENDUIT[F.sty['enduit']]]; G.ajoute([(-l/2, 0, -.4), (l/2, 0, -.4), (l/2, 0, h), (0, 0, h+l*.42), (-l/2, 0, h)], [[0, 1, 2, 3, 4]], EN, tuple(v*.94 for v in e)); [G.ajoute([(s*l/2, 0, -.4), (s*l/2, dp, -.4+0*k), (s*l/2, dp, h), (s*l/2, 0, h)], [[0, 1, 2, 3]], EN, tuple(v*.85 for v in e)) for s in (-1, 1)]
        [pan(G, (s*(l/2-.06), -.05, -.35), (s*(l/2-.06), -.05, h), .15, .14) for s in (-1, 1)]; [pan(G, (-l/2-.05, -.05, zz), (l/2+.05, -.05, zz), .13, .14) for zz in (-.02, h)]; G.fenetre(0, .14, .56, h-.3, None, perce=False); [pan(G, (s*(l/2+.12), -.06, h-.08), (0, -.06, h+l*.42+.06), .12, .13) for s in (-1, 1)]
        pal = [C[q] for q in FA.TUILES[couv]]; W = l/2+.22; H_ = W*.84; Lg = math.hypot(W, H_); a = math.atan2(H_, W)
        for s in (-1, 1):
            G.ajoute([(s*W, -.24, h+l*.42-H_+.02), (0, -.24, h+l*.42+.05), (0, dp, h+l*.42+.05), (s*W, dp, h+l*.42-H_+.02)], [[0, 1, 2, 3]], B, C['#4f3f31'])
            for j in range(4):
                yy = -.28
                while yy < dp: w = r.uniform(.15, .26); q = (j+.45)/4; g = r.choice(pal); kk = r.uniform(.78, 1.14); g = tuple(min(1, v*kk) for v in g); FA.tuile(G, FA.pente_(s, a, (s*W*(1-q), yy+w/2, h+l*.42-H_+H_*q+.07)) @ R(-.07, 4, 'X'), w*.96, Lg/4*1.25, .035, B if couv.startswith('bardeau') else P, g, -1, 'brute'); yy += w
        G.tube([(0, -.3, h+l*.42+.11), (0, dp, h+l*.42+.11)], .07, B, nu(G, '#6a5a48'), 7)
def vigne(F, L, x, z1, z0=-.5, larg=1.6, fleurs=None, c='#6f7f4a', dens=150):
    """une plante qui grimpe : un vieux pied tordu, trois bras, des feuilles (dans le repère de la façade)"""
    r = F.r; y = -.13
    with F.obj('#lierre'):
        bras = [[(x, y, z0)]+[(x+s*larg*.5*(t**1.4)+.12*math.sin(t*7+k*2), y-.03*math.sin(t*9), z0+(z1-z0)*(t**(.85 if s else .7))*(1 if s == 0 else .86)) for t in (.2, .4, .6, .8, 1)] for k, s in enumerate((-1, 0, 1))]; [F.tube(p, [.055, .042, .032, .024, .016, .009], B, nu(F, '#6b5642'), 6, 2) for p in bras]
        for i in range(dens):
            p = r.choice(bras); t = r.uniform(.8, 4.98); j = int(t); q = t-j; v = [p[j][m]*(1-q)+p[j+1][m]*q for m in range(3)]; v = (v[0]+u(F, .26*min(1, t/2.5)), y-r.uniform(.02, .12), v[2]+u(F, .24)); a = r.uniform(0, tau); O.feuille(F, v, (math.cos(a)*.8, -.45, -.5+.4*math.sin(a)), r.uniform(.09, .16), r.uniform(.07, .12), nu(F, c, .75, 1.2), MA, (0, -1, .3))
            if fleurs and i % 4 == 0: O.fleur(F, (v[0], v[1]-.06, v[2]), .04, nu(F, fleurs), 5, (0, -1, .2))
def jardiniere(F, t):
    """une auge de bois sous la fenêtre, avec du thym, de la sauge et trois fleurs des champs"""
    x, z, l, _ = t; r = F.r
    with F.obj('jardiniere'):
        k = nu(F, BOIS[F.sty['bois']]); F.bloc((x, -.33, z-.27), (l+.1, .22, .19), B, .025, (0, u(F, .015), 0), ton=k); [pan(F, (x+q*l*.34, -.1, z-.62), (x+q*l*.34, -.36, z-.38), .055, .055) for q in (-1, 1)]; F.bloc((x, -.33, z-.17), (l+.02, .15, .02), MA, .004, ton=C['#5c4838']); c = r.choice(('#75804f', '#83896a', '#6b7a48')); f = r.choice(('#cbbfa0', '#a593a5', '#b98a5a', '#c9b06a'))
        for i in range(46): a = r.uniform(0, tau); O.feuille(F, (x+u(F, l*.48), -.33+u(F, .06), z-.17+r.uniform(0, .1)), (math.cos(a)*.6, -.3+math.sin(a)*.5, r.uniform(.2, .9)), r.uniform(.07, .14), r.uniform(.03, .06), nu(F, c, .75, 1.2))
        for i in range(9): p = (x+u(F, l*.46), -.36+u(F, .06), z-.02+u(F, .06)); F.tube([(p[0], -.33, z-.17), p], .004, MA, nu(F, c), 4); O.fleur(F, p, .026, nu(F, f), 6, (0, -.6, .8))
# ------------------------------------------------------------------ les maisons, une par une (mêmes murs, mêmes ouvertures qu'avant : le dedans n'a pas bougé)
def mairie(b):
    F = maison(b, etage=True, bas='Pierre', toit='tuile', H=3.1, pente=.46, porte=0, volets='Volet rouge', chem=5.2, fen=[-5.4, -3.2, 3.2, 5.4], lum=(), jard=0); w, d = b['w'], b['d']; z = b['top']+b['rise']; G = F.G; g = -b['bas']; gr = PIERRES['blanche']
    with G.dans(Matrix.Identity(4)), G.obj('#clocheton'):          # le clocheton et sa cloche : on le voit de tout le village
        G.bloc((0, 0, z+.25), (1.7, 1.7, 1.5), B, .06, ton=nu(G, '#6a5644')); [[(G.bloc((x, s*.88, z+.3+u(G, .02)), (.2, .05, 1.35), B, .01, ton=nu(G, '#7d6b56', .78, 1.12)), G.bloc((s*.88, x, z+.3+u(G, .02)), (.05, .2, 1.35), B, .01, ton=nu(G, '#7d6b56', .78, 1.12))) for x in [-.76+.217*i for i in range(8)]] for s in (-1, 1)]
        [pan(G, (x*.72, y*.72, z+.9), (x*.7, y*.7, z+2.55), .19, .19) for x in (-1, 1) for y in (-1, 1)]; [pan(G, (x*.72, y*.72, z+2.0), (x*.72*(1-abs(dx)*2)+dx*0, y*.72, z+2.45), .1, .1) if False else None for x in (-1, 1) for y in (-1, 1) for dx in (0,)]; [(pan(G, (-.85, s*.72, zz), (.85, s*.72, zz), .15, .15), pan(G, (s*.72, -.85, zz), (s*.72, .85, zz), .15, .15)) for s in (-1, 1) for zz in (z+1.02, z+2.5)]
        G.tour([(.48, 0), (.5, .04), (.38, .2), (.29, .5), (.25, .66), (.1, .76), (.05, .78)], 18, ME, (0, 0, z+1.38), ton=nu(G, '#8a7650')); G.tube([(0, 0, z+1.5), (0, 0, z+1.3)], .05, ME, C[FER], 6); pan(G, (-.72, 0, z+2.24), (.72, 0, z+2.24), .15, .16); G.cone((0, 0, z+2.55), 1.4, 1.75, 'Bois clair', 8)
        with G.dans(T((0, 0, z+4.4))): O2.girouette(G, .95)
    with F.dans(F.face('a', w, d)):
        # le perron couvert : deux murets, deux piles de pierre, un toit à pignon, le blason, le nom taillé dans la poutre
        X, Y = 2.05, -1.55
        with F.obj('#perron'):
            for s in (-1, 1):
                zz = g-.5
                while zz < .74: h = F.r.uniform(.24, .34); F.bloc((s*X, Y+.02, zz+h/2), (.62+u(F, .03), .6+u(F, .03), h-.012), P, .04, (0, 0, u(F, .03)), ton=nu(F, F.r.choice(gr), .85, 1.08)); zz += h
                F.bloc((s*X, Y+.02, zz+.05), (.76, .74, .12), P, .04, ton=nu(F, gr[1], .9, 1.05)); [[F.bloc((s*X, -.17-.4*i-.12*(j % 2), g-.5+(j+.5)*.31), (.4+u(F, .03), .39, .3), P, .04, (0, 0, u(F, .03)), ton=nu(F, F.r.choice(gr), .85, 1.08)) for i in range(3)] for j in range(max(1, round((.56-g+.5)/.31)))]; F.bloc((s*X, -.62, .62), (.5, 1.25, .11), P, .035, ton=nu(F, gr[0], .9, 1.05))
                pan(F, (s*X, Y, zz+.08), (s*X, Y, 2.72), .27, .27, None, .7); pan(F, (s*X, Y, 2.0), (s*(X-.62), Y, 2.6), .14, .14, None, .7); pan(F, (s*X, Y, 2.68), (s*X, .1, 2.68), .22, .2, None, .6)
            F.bloc((0, Y, 2.86), (2*X+.75, .32, .44), B, .05, ton=nu(F, '#a58560', .97, 1.05), main=.25)
            H_ = .86; W = X+.45; e = C[FA.ENDUIT['chaux']]; F.ajoute([(-X, Y+.02, 3.05), (X, Y+.02, 3.05), (0, Y+.02, 3.05+H_)], [[0, 1, 2]], B, nu(F, '#7d6b56')); [pan(F, (s*W, Y-.06, 2.98), (0, Y-.06, 3.1+H_), .17, .16, None, .6) for s in (-1, 1)]
            for s in (-1, 1):          # la couverture du porche
                a = math.atan2(H_+.12, W); Lg = math.hypot(W, H_+.12); F.ajoute([(s*W, Y-.25, 3.02), (0, Y-.25, 3.14+H_), (0, .1, 3.14+H_), (s*W, .1, 3.02)], [[0, 1, 2, 3]], B, C['#4f3f31']); pal = [C[q] for q in FA.TUILES['brune']]
                for j in range(7):
                    yy = Y-.32
                    while yy < .1: q = (j+.45)/7; g_ = F.r.choice(pal); kk = F.r.uniform(.78, 1.14); FA.tuile(F, FA.pente_(s, a, (s*W*(1-q), yy+.13, 3.02+(H_+.12)*q+.06)) @ R(-.07, 4, 'X'), .25, Lg/7*1.25, .045, P, tuple(min(1, v*kk) for v in g_), -1, 'ronde'); yy += .26
            F.tube([(0, Y-.34, 3.2+H_), (0, .1, 3.2+H_)], .1, P, nu(F, FA.TUILES['brune'][0]), 8)
        import catalogue2
        with F.obj('le nom de la mairie'): catalogue2.texte(F, 'MAIRIE', 0, Y-.186, 2.86, .36, B, C['#2a201a'])
        with F.obj('blason'):          # le blason du village : une lanterne sur un pont, sculptés dans le bois
            z0 = 3.02; q = lisse([(-.3, .62), (.3, .62), (.3, .22), (.17, -.0), (0, -.12), (-.17, 0), (-.3, .22)], 3)
            with F.dans(T((0, Y-.13, z0+.12))): decoupe(F, q, .1, '#94785a'); F.tube([(x*1.0, -.055, z_) for x, z_ in q], .022, B, nu(F, '#5c4838'), 6, 0, True); F.bloc((0, -.07, .36), (.15, .04, .2), B, .01, ton=nu(F, '#d0b27a')); F.bloc((0, -.07, .485), (.21, .05, .04), B, .01, ton=nu(F, '#5c4838')); F.bloc((0, -.07, .25), (.2, .05, .035), B, .01, ton=nu(F, '#5c4838')); [F.bloc((x, -.085, .36), (.018, .02, .2), B, .003, ton=nu(F, '#5c4838')) for x in (-.07, 0, .07)]; F.tube([(math.cos(a)*.05, -.07, .53+math.sin(a)*.05) for a in [i/10*tau for i in range(10)]], .01, B, nu(F, '#5c4838'), 5, 0, True); [F.bloc((math.cos(a)*.17, -.065, .02+math.sin(a)*.12), (.08, .03, .05), B, .008, (0, math.pi/2-a, 0), ton=nu(F, '#6f5a46')) for a in [math.pi*(i+.5)/6 for i in range(6)]]
        [lanterne_mur(F, x, 1.95, 1.15) for x in (-1.25, 1.25)]
        for x in (-4.3, 4.3):      # les soupiraux du cachot
            F.bloc((x, -.03, .1), (.8, .12, .36), 'Creux', .01); F.bloc((x, -.08, .34), (1.1, .24, .14), P, .03, ton=nu(F, gr[2])); [F.poutre((x-.3+i*.2, -.13, -.1), (x-.3+i*.2, -.13, .3), .045, .045, ME, .005, ton=nu(F, FER)) for i in range(4)]
    return F
def cirier(b):
    from salle_cirier import baguette, cierge, ruche_basse
    F = maison(b, etage=True, volets='Volet vert', chem=2.2, porte=1.6); g = -b['bas']; enseigne(F, b, .55, 2.62, 'bougie', 1.05); lucarne(F, F.G, b, -1.7, .3)
    with face(F, b):
        auvent(F, -3.6, -.2, 2.24, .95, .3, 'bardeau_brun'); [dessus(F, -3.2+i*.92, -.62, 2.14, baguette, .8, 8, .3+.06*(i % 2), nom='chandelles qui sèchent') for i in range(4)]
        etal(F, -3.3, -.5, g+.92, .62, g); rang(F, -3.15, -.7, -.3, g+.92, [(cierge, .3, .03), (cierge, .42, .036), (cierge, .22, .045), (cierge, .36, .03)], .2); rang(F, -3.1, -.7, -.56, g+.92, [(cierge, .16, .04), (cierge, .12, .05)], .26)
    return F
def boulangerie(b):
    from salle_boulangerie import miche_u, panier_miches, pelles, bretzel_geant
    F = maison(b, bas='Pierre', etage=True, toit='tuile', porte=-1.6, chem=2.6, volets='Volet bleu', fen=[1.4], lum=(), pente=.5, jard=0); g = -b['bas']; enseigne(F, b, -3.35, 2.95, 'pain', 1.25, haut=False); b['_tuile'] = 1; lucarne(F, F.G, b, 0, .3, couv='rousse')
    with face(F, b):
        auvent(F, .1, 4.1, 2.42, 1.05, .3, 'chaume'); etal(F, .35, 3.85, .92, .66, g, nappe='#d6ccb4')
        for i in range(17): x = .5+(i % 9)*.4; dessus(F, x, -.3-.27*(i//9), .925, miche_u, F.r.uniform(.12, .17), i, rz=u(F, 1.5))
        dessus(F, 2.9, -.62, .925, panier_miches, k=.9); suspendus(F, .5, 3.9, -.75, 2.3, [(ail, 7), (lambda I: O.tube_ if False else None,)][:1], 1.5)
        dessus(F, 4.25, -.1, .2, pelles, nom='pelles à four') if False else None
    return F
def taverne(b):
    F = maison(b, etage=True, bas='Pierre', porte=.6, chem=-4.4, volets='Volet vert', saillie=.35, fen=[-4.8, -2.4, 3.2, 5.2], lum=(), jard=0); g = -b['bas']; enseigne(F, b, -1.15, 2.7, 'chope', 1.35, haut=False); lucarne(F, F.G, b, -2.6, .26); lucarne(F, F.G, b, 2.8, .26)
    with face(F, b):
        auvent(F, -.35, 1.55, 2.5, 1.15, .3, 'chaume', True, g); lanterne_mur(F, 1.95, 2.0, 1.1); vigne(F, b['w'], -6.0, 2.75, g, 1.6, None, '#6b7a45', 170)
        with F.dans(T((2.3, -.14, 1.75))): F.bloc((0, 0, 0), (.0101, .01, .01), B, .001)
    return F
def boucherie(b):
    from salle_boucherie import billot_boucher, terrine
    F = maison(b, bas='Pierre', toit='tuile', H=3.25, porte=-2, chem=-2, volets='Volet rouge', fen=[1.1], jard=0); g = -b['bas']; enseigne(F, b, -3.4, 2.72, 'cochon', 1.15, haut=False)
    with face(F, b):
        auvent(F, -.5, 3.9, 2.45, 1.15, .28, 'planches', True, g); F.tube([(-.4, -.78, 2.36), (1.7, -.78, 2.33), (3.8, -.78, 2.36)], .028, ME, nu(F, FER), 7, 3); suspendus(F, -.25, 3.7, -.78, 2.33, [(jambon, .85), (saucisses, 6), (saucisses, 5), (jambon, .7), (ail, 9), (saucisses, 7)], .37)
        etal(F, -.2, 3.1, .86, .7, g); rang(F, -.05, 1.9, -.45, .86, [(terrine, 0), (terrine, 1), (O.pot, .09, .16, 'gres', 'brun')], .34); dessus(F, 2.6, -.46, .86, O.planche_a_pain)
    return F
def h_marche(b):
    F = Forme_(b); w, d = b['w'], b['d']; halle(F, w, d, 3.3, 3.5, 'chaume', 5)
    # derrière, le terrain descend d'un mètre et demi : un mur sec sous le dallage, et un large escalier de pierre vers la cour cachée
    F.bloc((0, d/2-.32, -1.25), (w-.12, .4, 2.44), 'Pierre', .04, ton=.55); [F.bloc((q*(w/2-.26), .6, -1.25), (.4, d-1.4, 2.44), 'Pierre', .04, ton=.55) for q in (-1, 1)]
    for c, L in (('v', w), ('g', d), ('d', d)):
        if c == 'd' and b.get('colle_d'): continue
        with F.dans(F.face(c, w, d)): FA.moellons(F, -L/2+.02, L/2-.02, -2.4, -.02, k_=1.1, y=.1)
    n = 10; x0 = 1.46; r = F.r
    for i in range(n):
        z = .06-.187*(i+1); y = d/2-.1+.33*(i+.5); x = x0-1.22-r.uniform(0, .08); fin = x0+1.22+r.uniform(0, .08); F.bloc((x0, y, z-.48), (2.4, .38, .9), 'Pierre', .01, ton=.55)
        while x < fin-.05:
            l = min(r.uniform(.5, .95), fin-x); l = fin-x if fin-x-l < .3 else l; F.bloc((x+l/2, y+r.uniform(-.015, .015), z-.45+r.uniform(-.008, .008)), (l-.02, .4, .9), 'Pierre', .035, (0, r.uniform(-.008, .008), 0), ton=F.ton(.82, 1.08)); x += l
    for q in (-1, 1):          # deux murets bas de grosses pierres
        for i in range(0, n, 2): F.bloc((x0+q*1.46, d/2+.2+.33*i, -.187*i-.36), (.36, .66, 1.05), 'Pierre', .07, (r.uniform(-.03, .03), 0, r.uniform(-.05, .05)), ton=F.ton(.75, 1.0))
    return dedans_(F, b, w, d, 3.3, 3.5)
def Forme_(b, g=None):
    from formes import Forme
    F = Forme(b['nom']); FA.poser(b, F); return F
def dedans_(F, b, w, d, H, rise):
    from formes import Forme
    F.I = Forme(b['nom']+' - interieur'); F.I.peint = True; b.update(wi=w-.3, di=d-.3, H=H, rise=rise, cc=None); return F
def poste(b):
    from salle_poste import sacoche, enveloppe
    F = maison(b, etage=True, porte=-1.5, volets='Volet bleu', chem=2, toit='chaume', fen=[1.4], lum=()); g = -b['bas']; enseigne(F, b, .05, 2.62, 'cor', 1.3, forge=True); lucarne(F, F.G, b, 1.6, .28)
    with face(F, b):
        # la boîte aux lettres : un tronc creusé, un petit toit, une fente
        with F.obj('boite aux lettres'): F.tour([(.24, 0), (.23, .5), (.25, 1.18)], 11, B, (-2.95, -.42, g-.1), ton=nu(F, '#7d6b56')); F.bloc((-2.95, -.66, g+.86), (.26, .05, .035), B, .004, ton=C['#1f1712']); F.bloc((-2.95, -.655, g+.92), (.32, .04, .05), B, .01, ton=nu(F, '#5c4838')); [F.bloc((-2.95+s*.16, -.44, g+1.2), (.42, .62, .045), B, .012, (0, s*.5, 0), ton=nu(F, '#6a5644')) for s in (-1, 1)]; dessus(F, -2.95, -.67, g+.66, lambda I: decoupe(I, [(-.12, -.07), (.12, -.07), (.12, .07), (-.12, .07)], .03, '#d2c09a'), nom='lettre')
        auvent(F, .5, 2.6, 2.42, .8, .34, 'bardeau'); etal(F, .55, 2.35, .66, .5, g); [dessus(F, .8+.32*i, -.38, .66, O.paquet, F.r.uniform(.18, .28), .18, F.r.uniform(.12, .22), '#b39a72', '#6b5a42', rz=u(F, .3)) for i in range(5)]; dessus(F, 2.85, -.09, 1.55, sacoche, 1.3)
    with face(F, b, 'd', True):          # le pigeonnier des pigeons voyageurs, sous le pignon
        with F.obj('pigeonnier'), F.dans(T((0, -.32, b['H']-.55))):
            pass
    pigeonnier(F, b, 'd'); return F
def pigeonnier(F, b, c):
    from betes import oiseau
    with face(F, b, c, True), F.obj('pigeonnier'), F.dans(T((0, 0, b['top']-.35))):
        F.bloc((0, -.2, -.16), (1.5, .55, .05), B, .012, ton=nu(F, '#6a5644')); F.bloc((0, -.18, .16), (1.35, .4, .6), B, .02, ton=nu(F, '#8a7558')); [F.rond((-.45+.3*i, -.39, .28-.3*j+.02), (-.45+.3*i, -.375, .28-.3*j+.02), .075, .075, 11, B, ton=C['#1f1712']) for i in range(4) for j in range(2)]; [F.bloc((s*0, -.2-.0*s, .5), (1.6, .62, .05), B, .012, (.18, 0, 0), ton=nu(F, '#6a5644')) for s in (1,)]; [pan(F, (x, .0, -.6), (x, -.4, -.2), .08, .08) for x in (-.55, .55)]
        [dessus(F, x, -.36, z, oiseau, '#8d8f94', '#c9c4b8', k=1.0, rz=a) for x, z, a in ((-.5, -.13, 0), (.2, -.13, .8), (.45, .53, 2.4))]
def ecurie(b):
    F = maison(b, bas='Pierre', colomb=False, H=2.8, porte=None, fen=[], pente=.62, cotes_fen=False, sol='Terre battue', ouv=[(-3.3, -.1, 1.75, 2.45), (0, -.1, 1.75, 2.45)]); w, d = b['w'], b['d']; g = -b['bas']; enseigne(F, b, 1.65, 2.72, 'cheval', 1.2, haut=False)
    with F.dans(F.face('a', w, d)):
        for x in (-3.3, 0):         # deux boxes, le bas de la porte seulement
            [pan(F, (x+q*.98, .06, g-.3), (x+q*(.98+F.r.uniform(-.02, .04)), .06, 2.45), .24, .46, None, .8) for q in (-1, 1)]; pan(F, (x-1.35, .03, 2.52), (x+1.35, .03, 2.5), .3, .46, None, 1.2)
        px = lambda i: -3.98+i*.34; [F.bloc((px(i), .1, .55+u(F, .03)), (.32, .07, 1.15+u(F, .05)), B, .015, (0, u(F, .01), 0), ton=nu(F, '#8f7354', .76, 1.12)) for i in range(5)]; [F.bloc((-3.3, .045, zz), (1.66, .04, .12), B, .012, (0, u(F, .01), 0), ton=nu(F, '#6a5644')) for zz in (.25, .85)]
        with F.dans(T((.86, .1, 0)) @ R(-1.75, 4, 'Z')): [F.bloc((-.17-i*.34, 0, .55+u(F, .03)), (.32, .07, 1.15), B, .015, (0, u(F, .01), 0), ton=nu(F, '#8f7354', .76, 1.12)) for i in range(5)]; [F.bloc((-.85, -.05, zz), (1.66, .04, .12), B, .012, ton=nu(F, '#6a5644')) for zz in (.25, .85)]
        F.tube([(1.25, -.09, 1.62), (2.9, -.1, 1.6), (4.6, -.09, 1.63)], .035, B, nu(F, '#7a6249'), 7, 2)
        from salle_ecurie import harnais
        [dessus(F, x, -.1, 1.78, harnais, i, k=.95, nom='collier de cheval') for i, x in enumerate((2.35, 3.05))]; [dessus(F, x, -.14, 1.5, O.fer, 1.7, FER, nom='fer') if False else None for x in ()]
        with F.dans(T((4.05, -.13, 1.56)) @ R(math.pi/2, 4, 'X') @ R(math.pi, 4, 'Z')): O.fer(F, 2.0, FER)
        for i in range(3): dessus(F, 3.7+.2*i, -.12, 1.55, lambda I: I.tube([(0, 0, 0), (.02, -.03, -.35), (.05, -.02, -.62), (-.02, -.03, -.3), (0, 0, 0)], .012, CU, nu(I, '#6b4a32'), 5, 3), nom='longe') if i != 2 else None
    # la porte du foin, au pignon : une poulie, une corde
    foin_haut(F, b, 'd'); return F
def foin_haut(F, b, c='d', z=None, k=1.0):
    zz = b['top']+.25 if z is None else z; r_ = b['rise']
    with face(F, b, c, True), F.obj('porte à foin'):
        F.bloc((0, -.06, zz+.62), (1.05, .12, 1.15), B, .01, ton=C['#2c241d']); [F.bloc((-.36+.24*i, -.12, zz+.62+u(F, .02)), (.22, .05, 1.12), B, .012, ton=nu(F, '#8a7660', .76, 1.12)) for i in range(4)]; [F.bloc((0, -.155, zz+q), (.98, .03, .1), B, .01, ton=nu(F, '#5c4838')) for q in (.25, .98)]; [pan(F, (s*.6, -.08, zz-.02), (s*.6, -.08, zz+1.3), .14, .15) for s in (-1, 1)]; pan(F, (-.8, -.1, zz+1.28), (.8, -.1, zz+1.28), .17, .18); pan(F, (-.75, -.1, zz-.02), (.75, -.1, zz-.02), .14, .2)
        if zz+1.75 < b['top']+r_-.3: pan(F, (0, .2, zz+1.72), (0, -1.05, zz+1.76), .15, .16); F.rond((-.04, -.85, zz+1.52), (.04, -.85, zz+1.52), .11, .11, 14, B, ton=nu(F, '#6a5644')); F.tube([(0, -.85, zz+1.66), (0, -.85, zz+1.4)], .012, ME, C[FER], 5); [F.tube([(0, -.85+s*.105, zz+1.5), (.0, -.85+s*.1, zz+.2), (.02*s, -.85+s*.08, zz-1.1)], .013, TI, nu(F, '#a99a7c'), 5, 2) for s in (-1, 1)]
def forge(b):
    F = maison(b, bas='Pierre', colomb=False, toit='tuile', H=3.1, porte=None, fen=[], pente=.52, cotes_fen=False, chem=2, sol='Terre battue', ouv=[(-.6, -.1, 4.8, 2.75)]); w, d = b['w'], b['d']; g = -b['bas']; BA.entree_forge(F, w, d); enseigne(F, b, 2.75, 2.85, 'fer', 1.5, forge=False, haut=False)
    with face(F, b): auvent(F, -3.5, 2.25, 2.86, .85, .2, 'lauze'); lanterne_mur(F, 3.9, 1.9, 1.1)
    from salle_bastien import roue
    with face(F, b, 'g'): auvent(F, -2.8, .6, 2.3, 1.5, .35, 'planches', True, g)
    return F
def couture(b):
    F = maison(b, etage=True, volets='Volet rouge', porte=1.3, chem=-2, fen=[-1.4], lum=()); g = -b['bas']; enseigne(F, b, -3.25, 2.7, 'ciseaux', 1.05, forge=True); lucarne(F, F.G, b, -.9, .3)
    with face(F, b):
        auvent(F, -2.7, -.1, 2.42, 1.0, .34, 'toile', False, None, '#c9b48c')
        with FA.RU.vif(F):          # la seule du village qui ait de vraies couleurs : c'est son métier
            F.tube([(-2.6, -.62, 2.25), (-1.4, -.62, 2.22), (-.2, -.62, 2.25)], .024, B, nu(F, '#8a6a4a'), 7, 2)
            for i, (c, l, h) in enumerate((('#8a5242', .5, 1.25), ('#b89a5e', .42, 1.05), ('#74838a', .5, 1.35), ('#d2c6ae', .4, .9))): x = -2.3+.6*i; f = u(F, 3); F.nappe(lambda a, q, x=x, l=l, h=h, f=f: (x+(a-.5)*l, -.64-.05*math.sin(a*14+f)*(q+.2)-.02, 2.25-h*q), 16, 8, TI, nu(F, c)) if i in (0, 3) else F.nappe(lambda a, q, x=x, l=l, h=h, f=f: (x+(a-.5)*l, -.64-.05*math.sin(a*14+f)*(q+.2)-.02, 2.25-h*.55*q), 16, 6, TI, nu(F, c))
            etal(F, -2.6, -.3, g+.8, .55, g); [dessus(F, -2.35+.34*i, -.4, g+.89, lambda I, c=c: (I.tube([(0, -.22, 0), (0, .24, 0)], .085, TI, nu(I, c), 12), I.tube([(0, -.25, 0), (0, .27, 0)], .02, B, nu(I, '#a5835c'), 6)), nom='rouleau d étoffe') for i, c in enumerate(('#7d8a5c', '#b98a45', '#8f4a3a', '#5f7886', '#d2c4a4', '#7a5a6a'))]
    return F
def potier(b):
    from salle_potier import mosaique, vague_f, soleil_f, poterie
    F = maison(b, bas='Pierre', toit='tuile', H=3.25, porte=-1.4, chem=None, volets='Volet vert', fen=[1.4], pente=.52, jard=0); g = -b['bas']; enseigne(F, b, 3.35, 2.85, 'cruche', 1.2, haut=False); w, d = b['w'], b['d']
    # le four à pots, derrière : un gros œuf de briques et de terre
    with F.obj('#four du potier'), F.dans(T((w*.18, d/2+1.95, .2))):
        z = -1.2; prof = lambda t: 1.42*(1-.0*t) if t < 1.8 else 1.42-(t-1.8)*.62
        F.tour([(1.3, -1.2), (1.38, .6), (1.24, 1.8), (.7, 2.9), (.37, 3.6), (.45, 4.3)], 14, EN, ton=C['#a07a5c']); k = 0
        while z < 3.5:
            rr = 1.4 if z < .6 else 1.4-.13*(z-.6)/1.2 if z < 1.8 else 1.27-.54*(z-1.8)/1.1 if z < 2.9 else .73-.32*(z-2.9)/.7; n = round(tau*rr/.3); [F.bloc((math.cos(a)*rr, math.sin(a)*rr, z+.07), (.1, .27, .125), P, .025, (0, u(F, .04), a), ton=nu(F, F.r.choice(('#94604a', '#a36f55', '#83523f', '#a5835c')), .8, 1.12)) for a in [(i+.5*(k % 2)+u(F, .08))/n*tau for i in range(n)] if F.r.random() < .82 and not (z < -.05 and abs(a-tau/4) < .28)]; z += .14; k += 1
        F.bloc((0, 1.42, -.5), (.6, .1, .7), P, .02, ton=C['#1f1a16'])
    with face(F, b):
        with F.obj('mosaïque de la porte'), FA.RU.vif(F):
            for s in (-1, 1):
                with F.dans(T((-1.4+s*.98, -.1, 1.28))): mosaique(F, .2, 1.95, vague_f, .05)
            with F.dans(T((-1.4, -.2, 2.52))): mosaique(F, 1.55, .26, vague_f, .05)
        auvent(F, .1, 2.9, 2.5, .8, .32, 'rousse'); etal(F, .3, 2.7, .86, .58, g); rang(F, .45, 2.6, -.42, .86, [(poterie, 0, '#a5684a', 1.0), (poterie, 1, '#94593f', 1.1), (poterie, 2, '#b9a27c', .9), (poterie, 3, '#8a6a52', 1.0), (poterie, 4, '#a5684a', 1.0)], .4)
        for i in range(6): dessus(F, .4+.42*i, -.5, 2.35-.0*i, lambda I: O.cruche(I, .06, .15, ('terre', 'gres', 'brun')[i % 3]), k=1, nom='cruche pendue') if False else None
    return F
def herboristerie(b):
    F = maison(b, etage=True, porte=1.7, volets='Volet vert', chem=-2.6, fen=[-2.7, -.6], lum=(), jard=.99); g = -b['bas']; enseigne(F, b, .55, 2.75, 'bouquet', 1.25, forge=False); au_dessus(F, b, 1.7, 3.62, 'mortier', .62, -.3, haut=True)
    with face(F, b):
        auvent(F, -4.3, .1, 2.36, 1.1, .3, 'chaume', True, g); [F.tube([(-4.2, y, 2.26), (-2.1, y, 2.22), (0, y, 2.26)], .022, B, nu(F, '#7a6249'), 6, 2) for y in (-.35, -.7, -1.0)]
        for y, k in ((-.35, 0), (-.7, 1), (-1.0, 2)): suspendus(F, -4.15, -.05, y, 2.25, [(O.bouquet_pendu, q, L) for q, L in (('lavande', .42), ('sauge', .38), ('souci', .4), ('thym', .36), ('lavande', .46), ('souci', .4), ('thym', .34))][k:]+[(O.bouquet_pendu, 'lavande', .4)], .4)
        etal(F, -4.1, -1.6, g+.86, .6, g); rang(F, -4.0, -1.7, -.42, g+.86, [(O.pot_plante, .1, .14, '#a5684a', 'sauge'), (O.panier, .15, .12, False, 'miel'), (O.pot_plante, .09, .13, '#94593f', 'feuille', 'lavande'), (O.pot, .07, .17, 'gres', 'brun'), (O.pot_plante, .11, .15, '#b57a58', 'feuillef')], .34)
        vigne(F, b['w'], 3.75, 5.0, g, 1.5, '#cfc4a8', '#75834e', 260)
    with face(F, b, 'a', True): vigne(F, b['w'], -4.0, 5.2, 3.0, 1.4, '#a593b0', '#75834e', 120)
    return F
def ecole(b):
    F = maison(b, bas='Pierre', H=3, porte=0, chem=4, volets='Volet vert', fen=[-3.9, -2, 2, 3.9], toit='chaume', pente=.55, jard=0); z = b['top']+b['rise']; G = F.G; b['_n'] = 1; enseigne(F, b, -1.35, 2.7, 'livre', 1.0)
    with G.obj('#clocher de l école'):
        [pan(G, (x, 0, z-.3), (x*.92, 0, z+1.95), .18, .2) for x in (-.55, .55)]; pan(G, (-.62, 0, z+1.62), (.62, 0, z+1.62), .13, .15); G.tour([(.3, 0), (.31, .03), (.22, .16), (.17, .32), (.06, .41), (.03, .42)], 15, ME, (0, 0, z+1.14), ton=nu(G, '#8a7650')); G.tube([(0, 0, z+1.3), (0, .0, z+1.05)], .03, ME, C[FER], 5); G.tube([(0, 0, z+1.07), (.12, -.9, z+.3), (.16, -2.6, z-1.35), (.14, -b['d']/2-.45, z-b['rise']+.0)], .012, TI, nu(G, '#a99a7c'), 5, 4)
        G.ecailles(-1.0, 1.0, 1.3, z+1.95, .7, 'Bois clair', o=.15, tx=.42, ty=.4)
    with face(F, b): lanterne_mur(F, .95, 1.95)
    return F
def odette(b):
    import chats
    F = maison(b, porte=-1.5, volets='Volet rouge', chem=2, fen=[1.3], lum=(), sol='Pierre', jard=0); g = -b['bas']; w, d = b['w'], b['d']; enseigne(F, b, -3.1, 2.65, 'chat', 1.1)
    with face(F, b):
        dessus(F, 1.3, -.17, .99, chats.le, 'caramel', 'couche', k=1.0, rz=1.2, nom='chat')
        # l'échelle à chats, de la fenêtre au toit
        [F.bloc((2.5+.22*i, -.24, 1.0+.36*i), (.34, .28, .05), B, .015, (0, u(F, .03), 0), ton=nu(F, '#8f7354')) for i in range(5)]; [pan(F, (2.5+.22*i, -.02, .84+.36*i), (2.5+.22*i, -.24, .97+.36*i), .05, .05) for i in range(5)]
        L_ = list(chats.SEPT); dessus(F, 2.94, -.24, 1.75, chats.le, L_[1 % len(L_)], 'assis', k=.95, rz=-.6, nom='chat'); dessus(F, -2.2, -.3, 3.06, chats.le, L_[2 % len(L_)], 'couche', k=1.05, rz=1.45, nom='chat')
    return F
def tim(b):
    F = maison(b, porte=1.2, volets='Volet bleu', chem=-1.6, fen=[-1.2], jard=0); g = -b['bas']; enseigne(F, b, -2.55, 2.68, 'herisson', 1.0)
    with face(F, b):          # la grande échelle du ramoneur, jusqu'au toit
        with F.obj('échelle du ramoneur'):
            [F.tube([(x, -1.05, g-.1), (x+u(F, .02), -.6, 1.4), (x, -.3, 3.35)], .035, B, nu(F, '#8a7055'), 7, 3) for x in (2.45, 2.88)]; N = 12; [F.tube([(2.42, -1.05+.75*t, g+(3.35-g)*t), (2.91, -1.05+.75*t, g+(3.35-g)*t+u(F, .02))], .022, B, nu(F, '#94785a'), 6) for t in [(i+.7)/N for i in range(N)]]
        from salle_tim import seau_herissons
    return F
def basile(b):
    from salle_basile import citrouille
    F = maison(b, porte=-1.3, volets='Volet vert', chem=2.1, fen=[1.2], jard=0); g = -b['bas']; enseigne(F, b, .1, 2.7, 'chou', 1.0)
    with face(F, b):
        F.tube([(.35, -.4, 2.2), (1.8, -.42, 2.16), (3.3, -.4, 2.2)], .022, B, nu(F, '#7a6249'), 6, 2); suspendus(F, .5, 3.2, -.4, 2.18, [(ail, 11), (epis, ), (ail, 9), (oignons, ), (epis, )], .42); [dessus(F, x, -.17, .99, citrouille, .12*k, '#b5743a', .8, 10, nom='courge') for x, k in ((.95, 1.0), (1.42, .8))]
        pass
    with face(F, b, 'g'): auvent(F, -2.6, 1.9, 2.3, 1.5, .36, 'planches', True, g)
    return F
def from_chou(F):
    """un chou et deux carottes, taillés dans une planche"""
    decoupe(F, lisse([(-.62, -.16), (.62, -.16), (.66, .02), (.6, .2), (-.6, .2), (-.66, .02)], 2), .06, '#8a7055'); [F.boule((0, -.06, .02), (.17-.03*i, .05+.015*i, .15-.025*i), B, 2, .1, ton=nu(F, ('#7d8560', '#8d956c', '#a3a87e')[i])) for i in range(3)]; [F.tube([(s*.5, -.05, .06), (s*.38, -.06, .02), (s*.22, -.05, -.05)], [.05, .042, .008], B, nu(F, '#a8683a'), 8, 2) for s in (-1, 1)]; [F.tube([(s*.5, -.05, .06), (s*(.56+.03*j), -.05, .12+.02*j)], [.012, .008], B, nu(F, '#7d8560'), 5) for s in (-1, 1) for j in range(3)]
def epis(I, n=6):
    """des épis noués par la feuille"""
    [(I.tube([(math.cos(i*2.4)*.03, math.sin(i*2.4)*.03, -.02-.03*i), (math.cos(i*2.4)*.075, math.sin(i*2.4)*.075, -.12-.035*i), (math.cos(i*2.4)*.06, math.sin(i*2.4)*.06, -.3-.035*i)], [.012, .034, .012], B, nu(I, '#c2994f', .85, 1.1), 7, 2), I.tube([(0, 0, 0), (math.cos(i*2.4)*.05, math.sin(i*2.4)*.05, -.08-.035*i)], [.006, .014], 'Paille', nu(I, '#cdb988'), 5)) for i in range(n)]
def oignons(I, n=12): I.tube([(0, 0, 0), (.01, 0, -.3), (0, 0, -.62)], .012, 'Paille', nu(I, '#a5935f'), 5, 2); [I.boule((math.cos(i*2.4)*.055, math.sin(i*2.4)*.055, -.12-.043*i), (.045, .045, .042), MA, 2, ton=nu(I, '#a5744a', .85, 1.12)) for i in range(n)]
def bastien(b):
    from salle_bastien import roue
    F = maison(b, porte=1.4, volets='Volet rouge', chem=-2, fen=[-1.2], jard=0); g = -b['bas']; enseigne(F, b, -.15, 2.7, 'roue', 1.1)
    with face(F, b):
        for x, z, r_, n in ((2.9, 1.5, .5, 9), (.18, 1.75, .3, 8), (-2.85, 1.75, .36, 8)):
            with F.obj('roue'), F.dans(T((x, -.2, z))): roue(F, r_, F.r.choice(('#8a6a4a', '#7d6b56', '#94785a')), n, .06, cassee=(2,) if r_ < .35 else ())
    return F
def barde(b):
    F = maison(b, porte=1.4, volets='Volet bleu', chem=-2.1, fen=[-1.4], lum=(), jard=.99); g = -b['bas']; enseigne(F, b, .2, 2.78, 'luth', 1.15, a0=0)
    with face(F, b): vigne(F, b['w'], -3.2, 2.3, g, 1.3, '#b58a8a', '#75834e', 160)
    with face(F, b, 'd'): auvent(F, -2.4, 2.2, 2.35, 1.7, .3, 'chaume', True, g)
    return F
def pisteur(b):
    import trophees
    F = VIEUX['pisteur'](b); w, d = b['w']-.5, b['d']-1.4; y0 = .6
    ya, yc = y0-d/2-2.25, y0-d/2+.15; an = math.atan2(.8, yc-ya); L = math.hypot(.8, yc-ya); pal = [C[q] for q in FA.TUILES['bardeau']]          # des bardeaux sur l'auvent
    for j in range(8):
        x = -w/2-.45-F.r.uniform(0, .12)
        while x < w/2+.4: l = F.r.uniform(.17, .32); g_ = F.r.choice(pal); kk = F.r.uniform(.76, 1.14); q = (j+.45)/8; FA.tuile(F.G, T((x+l/2, ya+(yc-ya)*q, 2.92+.8*q+.05+u(F, .008))) @ R(an-.06, 4, 'X') @ R(u(F, .04), 4, 'Z'), l*.96, L/8*1.28, .035, B, tuple(min(1, v*kk) for v in g_), -1, 'brute'); x += l
    with F.dans(T((-1.2, y0-d/2-2.12, 3.02))): 
        with F.obj('enseigne'): 
            for s in (-1, 1): F.tube([(0, 0, 0), (s*.25, -.02, .12), (s*.42, -.03, .42), (s*.36, -.02, .72)], [.035, .032, .026, .01], B, nu(F, '#c2ad88'), 8, 3); [F.tube([(s*x, -.02, z), (s*(x+.02), -.1, z+.2)], [.022, .007], B, nu(F, '#c2ad88'), 7) for x, z in ((.25, .12), (.38, .32), (.41, .5))]
            F.boule((0, -.0, -.02), (.1, .08, .12), B, 2, ton=nu(F, '#cbb68e'))
    with F.dans(T((0, y0-d/2-1.95, 0))):          # sous l'auvent : des peaux, des poissons, des bouquets
        from salle_tannerie import cadre_peau
        suspendus(F, .2, 2.9, .12, 2.66, [(O3.poissons_secs, 4, .5), (O.bouquet_pendu, 'sauge', .34), (ail, 9)], .75)
    with F.dans(T((1.4+1.35, y0-d/2-.12, .4))): dessus(F, 0, 0, 0, cadre_peau, .8, 1.25, 1, nom='peau sur son cadre')
    return F
def silas(b):
    F = maison(b, porte=-1.2, volets='Volet bleu', chem=2, fen=[1.3], jard=0); g = -b['bas']; enseigne(F, b, .1, 2.72, 'pont', 1.0, forge=False)
    with face(F, b): lanterne_mur(F, -2.35, 1.95)
    return F
def voisin(b):
    F = maison(b, porte=1.3, volets='Volet vert', chem=-1.6, fen=[-1.1], jard=0)
    with face(F, b): cadran(F, .1, 2.35, .42) if False else cadran(F, .1, 1.62, .4)
    with F.G.obj('#coq du toit'), F.G.dans(T((b['w']/2-.7, 0, b['top']+b['rise']+.42))): O2.girouette(F.G, 1.1)
    return F
def ordinaire(b):
    i = int(b['id'][1]); F = maison(b, etage=i in (2, 4, 6), bas='Pierre' if i in (3, 4) else 'Torchis', porte=[-1.6, 1.5, 0, 1.6, -1.5, 1.4][i-1], volets=['Volet vert', 'Volet bleu', 'Volet rouge'][i % 3], chem=[2.2, -2, 2.6, -2.3, 2, -2.2][i-1], toit='chaume', lum=(), jard=.99 if i in (3, 6) else .3); g = -b['bas']
    if i == 1:
        enseigne(F, b, -.35, 2.75, 'pantin', .95)
    if i == 2:
        enseigne(F, b, .2, 2.7, 'poisson', 1.2)
        with face(F, b): F.tube([(-3.0, -.2, 2.42), (-1.4, -.22, 2.38), (.0, -.2, 2.42)], .022, B, nu(F, '#7a6249'), 6, 2); [dessus(F, x, -.22, 2.4, O3.poissons_secs, 5, .7) for x in (-2.5, -1.6)]
        with face(F, b, 'd'): auvent(F, -2.4, 2.4, 2.35, 1.6, .3, 'bardeau', True, g)
    if i == 3:
        enseigne(F, b, -1.3, 2.75, 'champignon', 1.15)
        with face(F, b): vigne(F, b['w'], 3.4, 2.3, g, 1.5, None, '#66733f', 150); vigne(F, b['w'], -3.5, 2.25, g, 1.2, None, '#6f7f4a', 110)
        with face(F, b, 'd'): auvent(F, -2.2, 2.3, 2.3, 1.6, .35, 'chaume', True, g)
    if i == 4:
        enseigne(F, b, .35, 2.75, 'quille', 1.05); lucarne(F, F.G, b, -1.9, .3); lucarne(F, F.G, b, 1.6, .3)
        with face(F, b): auvent(F, .75, 2.45, 2.5, .7, .4, 'bardeau_brun')
    if i == 5:
        from salle_m5 import luge_pendue, raquettes
        with face(F, b): dessus(F, .1, -.16, 1.75, luge_pendue, 0, .95, nom='luge'); dessus(F, 3.45, -.16, 1.5, raquettes, k=1.1, nom='raquettes')
        with face(F, b, 'g'): auvent(F, -2.6, 2.6, 2.3, 1.7, .35, 'bardeau', True, g)
        enseigne(F, b, -.35, 2.7, 'luge', 1.1)
    if i == 6:
        enseigne(F, b, .1, 2.8, 'lanterne', 1.1, forge=True); lucarne(F, F.G, b, 0, .32)
        with face(F, b): auvent(F, .55, 2.25, 2.5, .75, .4, 'bardeau'); vigne(F, b['w'], -3.3, 5.0, g, 1.3, '#a593b0', '#6f7a4c', 170)
    return F
def moulin(b):
    F = VIEUX['moulin'](b); enseigne(F, b, .35, 3.0, 'epi', 1.35, haut=False); foin_haut(F, b, 'd', b['H']+.4) if False else None
    with face(F, b): auvent(F, -2.1, .1, 2.6, 1.0, .35, 'chaume', True, -b['bas']); lanterne_mur(F, 2.65, 1.95)
    return F
def scierie(b):
    F = VIEUX['scierie'](b)
    with F.obj('enseigne'), F.dans(T((1.9, -b['d']/2+.18, 3.12)) @ K(1.35)): (e_scie(F), [F.tube([(q, 0, .1), (q, 0, -.22)], .009, ME, nu(F, FER), 5) for q in (-.4, .4)])
    return F
def tannerie(b):
    from salle_tannerie import cadre_peau
    F = maison(b, bas='Pierre', porte=2.6, volets='Volet rouge', chem=-3.4, colomb=False, H=2.6, fen=[-3.4, 0], jard=0); g = -b['bas']; w, d = b['w'], b['d']; enseigne(F, b, 1.35, 2.62, 'botte', 1.25, haut=False)
    with face(F, b, 'g'): auvent(F, -3.0, 2.6, 2.3, 1.9, .3, 'chaume', True, g)
    return F
def ferme(b):
    F = VIEUX['ferme'](b); w = b['w']; m, e = b['parts']
    with F.dans(T((-w/4, 0, 0))): enseigne(F, m, -.55, 2.72, 'vache', 1.2)
    with F.dans(T((-w/4, 0, 0))), face(F, m): auvent(F, .1, 1.95, 2.5, .8, .4, 'chaume')
    with F.dans(T((w/4, .5, 0))):
        if not b.get('colle_d'):
            with face(F, e, 'd'): auvent(F, -3.0, 3.0, 2.35, 1.9, .3, 'chaume', True, -b['bas'])
    return F
def grange(b):
    F = VIEUX['grange'](b); enseigne(F, b, 2.35, 3.35, 'roue', .1) if False else None
    with F.obj('enseigne'), face(F, b), F.dans(T((4.15, -.17, 1.7))):          # une fourche et un fléau croisés, à côté du portail
        for s in (-1, 1):
            with F.dans(R(s*1.12, 4, 'Y') @ T((0, 0, -.95))): (O3.fourche(F, 1.9) if s < 0 else (F.tube([(0, 0, 0), (0, .02, 1.35)], .022, B, nu(F, '#8f6d49'), 7), F.tube([(0, 0, 1.35), (.02, 0, 1.42)], .012, CU, nu(F, '#6b4a32'), 5), F.tube([(.02, 0, 1.44), (.05, .0, 1.95)], [.03, .036], B, nu(F, '#7a5a3d'), 8)))
    if not b['colle_g']: foin_haut(F, b, 'g')
    if not b['colle_g']:
        with face(F, b, 'g'): auvent(F, -3.6, 3.6, 2.5, 2.0, .3, 'chaume', True, -b['bas'])
    return F
def alchimiste(b):
    F = VIEUX['alchimiste'](b); g = -b['bas']
    with F.dans(T((0, -5.55, 0))), F.obj('enseigne'):          # un petit alambic pendu à la potence, et une lune de bois
        f = nu(F, FER); F.tube([(1.15, .1, 2.65), (1.25, -.4, 2.72), (1.3, -.95, 2.68)], .022, ME, f, 7, 3)
        with F.dans(T((1.29, -.8, 2.62)) @ R(math.pi/2, 4, 'Z') @ K(.95)): e_lune(F)
        F.tube([(1.29, -.8, 2.68), (1.29, -.8, 2.45)], .011, ME, f, 5)
    return F
def sage(b):
    F = VIEUX['sage'](b); enseigne(F, b, 2.4, 2.72, 'lune', 1.25, forge=True)
    return F
def bois(b): return VIEUX['bois'](b)
VIEUX = dict(BA.FAIRE)
NEUF = dict(mairie=mairie, cirier=cirier, boulangerie=boulangerie, taverne=taverne, boucherie=boucherie, halle=h_marche, poste=poste, ecurie=ecurie, forge=forge, couture=couture, potier=potier, herboristerie=herboristerie, ecole=ecole, odette=odette, tim=tim, basile=basile, bastien=bastien, barde=barde, sage=sage, alchimiste=alchimiste, pisteur=pisteur, moulin=moulin, scierie=scierie, tannerie=tannerie, ferme=ferme, grange=grange, voisin=voisin, silas=silas, m1=ordinaire, m2=ordinaire, m3=ordinaire, m4=ordinaire, m5=ordinaire, m6=ordinaire)
BA.FAIRE.update(NEUF)
