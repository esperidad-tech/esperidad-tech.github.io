"""La citerne. L'eau de la place attend là-haut. Céleste, la potière, l'a couverte de mosaïque : des poissons qui tournent autour, tous différents ; et l'eau sort de la bouche d'une grosse grenouille."""
from vie import *
import interieurs as N
from salle_scierie import etal
EC = ('#4f8fa5', '#7fb5b0', '#e3b04a', '#b8543a', '#5f8a5a', '#f1e6cf', '#7a5a86')
def grenouille_g(I):
    """la grenouille-fontaine"""
    c = '#6f9a55'; I.boule((0, .1, .55), (.42, .45, .36), EM, 3, ton=nu(I, c)); I.boule((0, -.2, .78), (.36, .34, .24), EM, 3, ton=nu(I, c)); I.boule((0, -.2, .5), (.33, .3, .22), EM, 3, ton=nu(I, '#d9dba0')); [I.boule((s*.2, -.2, 1.0), .11, EM, 2, ton=nu(I, c)) or I.boule((s*.21, -.285, 1.02), .065, EM, 2, ton=C['creme']) or I.boule((s*.215, -.34, 1.025), .032, EM, 1, ton=C['noir']) or I.tube([(s*.3, .1, .4), (s*.48, -.05, .5), (s*.42, -.3, .22)], [.13, .1, .06], EM, nu(I, c), 12, 3) or [I.tube([(s*.42, -.3, .22), (s*(.42+.09*k), -.45, .2)], [.035, .025], EM, nu(I, c), 7) for k in (-1, 0, 1)] for s in (-1, 1)]; I.tube([(-.3, -.42, .76), (-.15, -.5, .7), (0, -.53, .685), (.15, -.5, .7), (.3, -.42, .76)], .014, EM, C['#4a6a3a'], 6, 3); I.rond((0, -.45, .7), (0, -.6, .67), .07, .055, 14, ME, ton=nu(I, 'cuivre')); I.nappe(lambda a, b: (math.cos(b*tau)*.035*(1-.2*a), -.58-.32*a+math.sin(b*tau)*.03, .67-.75*a*a), 12, 12, LI, C['#a9d0d9'])
def poisson_m(r=.2, c='#e3b04a', c2='#b8543a'): return [([(-r, 0), (-r*.5, r*.42), (r*.2, r*.45), (r*.7, 0), (r*.2, -r*.45), (-r*.5, -r*.42)], c), ([(r*.55, 0), (r*1.1, r*.42), (r*.95, 0), (r*1.1, -r*.42)], c2), ([(-r*.1, r*.42), (r*.3, r*.72), (r*.3, r*.38)], c2)]+D.rond(-r*.62, r*.1, r*.09, 'noir', 8)+sum((D.trait([(x*r, -r*.3), (x*r+.05*r, 0), (x*r, r*.3)], r*.05, c2, 2) for x in (-.25, .05, .3)), [])
def salle(b, I):
    r0 = 2.62; A = N.Piece(I, 'Citerne', rect(-.1, .1, -.1, .1), [], 0, 2, [], 'citerne'); r = I.r
    with I.obj('mosaique des poissons'):
        n = 60; nz = 7
        for i in range(n):
            for j in range(nz): a = i/n*tau; z = .62+.13*j+u(I, .006); I.bloc((math.cos(a)*r0, math.sin(a)*r0, z), (.03, tau*r0/n*.9, .118), EM, .008, (0, 0, a), ton=nu(I, EC[(1 if (i+j) % 3 else 0) if j not in (0, nz-1) else 5 if (i+j) % 2 else 3], .85, 1.12))
        for k in range(17): a = k/17*tau+.2; V_.pose_dessin(I, D.tr(poisson_m(.2+.045*(k % 3), EC[(2, 3, 5, 6)[k % 4]], EC[(3, 2, 0, 5)[k % 4]]), 0, .17*math.sin(k*2.3), .12*math.sin(k), 1, 1 if k % 2 else -1), 0, T((math.cos(a)*(r0+.03), math.sin(a)*(r0+.03), 1.02)) @ R(a+math.pi/2, 4, 'Z'), .002)
    with I.dans(T((0, -r0-.2, .05))), I.obj('grenouille fontaine'): grenouille_g(I)
    with I.obj('grenouille fontaine'): [I.bloc((math.cos(a)*.62, -3.35+math.sin(a)*.5, .1), (.26, .16, .34), P, .03, (0, 0, a+math.pi/2), ton=nu(I, 'pierre')) for a in [i/12*tau for i in range(12)]]; I.tour([(.56, .16), (.003, .165)], 22, LI, (0, -3.35, 0), ton=C['#7fb0bd'])
    with I.obj('autour de la citerne'): [pose(I, f, x, y, z, *k, rz=q) for f, x, y, z, q, *k in ((O.seau, 1.0, -3.0, 0, .3, .15, .28, True), (O.seau, 1.35, -2.75, 0, 0, .13, .24, False), (M2.arrosoir, -1.05, -3.05, 0, .8), (grand_pot, -1.5, -2.55, 0, 0, 0), (grand_pot, 1.85, -2.2, 0, 0, 1), (O.echelle if False else grand_pot, -2.1, -2.0, 0, 0, 2))]
    return [((0, -3.6, 1.8), 10, W_)], [A]
def grand_pot(I, k=0): O.pot(I, .17, .36, ('terre', EC[0], EC[2])[k % 3], None) if False else I.tour([(.14, 0), (.19, .1), (.2, .26), (.17, .32), (.19, .35), (.15, .35), (.003, .3)], 18, EM, ton=nu(I, (EC[3], EC[0], EC[2])[k % 3])); O.touffe(I, .2, .3, 34, 'feuille', .08, None) if False else [I.tube([(u(I, .08), u(I, .08), .3), (x*.6, y*.6, .5), (x, y, z)], .007, MA, nu(I, 'feuillef'), 4, 2) or V_.pose_dessin(I, D.fleur(.05, EC[(i+k) % 7], 'jaune'), 0, T((x, y-.02, z))) for i, (x, y, z) in enumerate([(u(I, .24), u(I, .2), .6+u(I, .14)) for _ in range(12)])]
