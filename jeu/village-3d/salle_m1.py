"""m1 — les bateleurs : une famille qui va de foire en foire avec ses pantins de bois, trois balles de cuir et un tambour. (Refait au rustique : plus de chapiteau, plus d'affiches, plus de ballons.)"""
from vie import *
import objets3 as O3
def lits_etages(I, l=.95, L=1.85, h=2.15, n=3):
    """des couchettes de planches l'une sur l'autre, des paillasses, des couvertures de laine, une échelle de branches"""
    [O.poutre_tordue(I, (sx*l/2, sy*L/2, 0), (sx*l/2, sy*L/2, h), .085, .085, '#6a4d35', .6, 6, False) for sx in (-1, 1) for sy in (-1, 1)]; cs = ('#8a6a4a', '#94553f', '#8f8468')
    for j in range(n):
        z = .28+.68*j; [I.bloc((0, -L/2+L*(i+.5)/7, z), (l, L/7-.008, .04), B, .01, ton=nu(I, '#8f6d49')) for i in range(7)]; [O.poutre_tordue(I, (s*l/2, -L/2, z+.05), (s*l/2, L/2, z+.05), .11, .05, '#7a5a3d', .6, 5, False) for s in (-1, 1)]; pose(I, O3.paillasse, 0, 0, z+.0, l-.12, L-.1); f = I.r.uniform(0, 9)
        I.nappe(lambda a, b: ((a-.5)*(l-.03), -L*.47+b*L*.66, z+.2+.025*ns(a*4+f, b*5, j)-.06*max(0, abs(a-.5)-.4)/.1), 16, 18, TI, lambda a, b: nu(I, cs[j % 3], .75, .82) if .86 < b < .92 else nu(I, cs[j % 3], .94, 1.05)); pose(I, O.coussin, 0, L*.36, z+.19, .5, .32, .12, '#cdbb95')
    [I.tube([(-l/2-.06, y, 0), (-l/2-.05, y+u(I, .02), h-.1)], .024, B, nu(I, '#8f6d49'), 8) for y in (.42, .78)]; [I.tube([(-l/2-.06, .4, .2+.24*i+u(I, .012)), (-l/2-.06, .8, .2+.24*i+u(I, .012))], .017, B, nu(I, '#a98a62'), 7) for i in range(int((h-.2)/.24))]
def malle(I):
    """la malle aux costumes : de la vieille laine, un chapeau de feutre, une cape"""
    O.coffre(I, .95, .52, .46, True, 'brun'); [I.nappe(lambda a, b: (x+(a-.5)*.3, -.1+(b-.5)*.44, .47+.05*math.sin(b*3.1)-.34*max(0, .28-b)*2+.02*ns(a*5, b*5, i)), 10, 12, TI, nu(I, c)) for i, (x, c) in enumerate(((-.28, '#8a4a38'), (.02, '#b9a47e'), (.3, '#6f6650')))]
def salle(b, I):
    S, A, X, Y, H = debut(b, I, 'm1', -1.6, [(-1.7, -.4), (.5, 1.0), (-1.6, .6)]); r = I.r
    coque(S, ('planches', '#a07a50'), '#4a2f28', 'platre', {}, None, .9, '#5a3a2c', '#a5804f', (-1.25, 1.2), .95, 1, .17)
    S.contre('d', .1, cheminee_u, 1.6, .82, H, 1.5, H-.06, .74, '#d8ccb4', '#4a2f28', n='#cheminee'); S.monte(X-1.15, .1, .8, 30, (1, .5, .2))
    S.sol(lits_etages, X-.6, Y-1.05, 0, 1.12, 1.95, 2.2, nom='lits etages', ok=('poteau',)); S.sol(lits_etages, -X+.62, Y-1.05, 180, 1.12, 1.95, 1.5, .95, 1.85, 1.48, 2, nom='lits etages', ok=('poteau',)); S.occ += [('v', -X, -X+1.2, 0, 1.6), ('v', X-1.2, X, 0, 2.3), ('g', Y-2.05, Y, 0, 1.6), ('d', Y-2.05, Y, 0, 2.3)]
    S.sol(O3.treteau, 0, Y-.62, 0, 1.6, .85, 1.7, nom='treteau des pantins'); S.occ.append(('v', -.85, .85, 0, 1.75)); [S(O3.marionnette, x, Y-.62+y, .98+dz, a, k, .4) for x, y, dz, a, k in ((-.38, -.05, 0, 10, 0), (.12, .0, .02, -20, 1), (.48, -.1, -.01, 15, 2))]; S(O3.bete_bois, -.1, Y-.85, .57, 40, 1.6, 0)
    tablee(S, -.15, -1.15, 0, 1.75, .85, 'cc tt', .12); S.contre('d', -1.6, evier_u, 1.0, .58, .95, .95, .54, .84); S.contre('g', -.2, malle, 1.05, .58, .75, centre=True); S.sol(O3.tambour, 1.35, 1.1, 0, .55, .55, .4, nom='tambour')
    S.place([('a', .0), ('g', -.2)], (1.9, 1.8), O3.marionnettes_mur, 1.0, .62, .1, 3); S.place([('g', -.2), ('a', 1.4)], (1.85, 1.75), O3.marionnettes_mur, .75, .62, .1, 2)
    menage_u(S, 'g', -1.6); S.rideaux(('creme',)); PT = [(O3.balles, .13), (O3.toupie, .06), (O3.bete_bois, .1, 1.2, 0), (O3.bete_bois, .1, 1.2, 2), (O3.poupee, .13, .24), (O.pile_bols, .1, 4, .08), (O.chope, .08, 'gres', 'brun', .036, .07), (O.pain, .13, .2, .06), (O.pot, .09, .07, .17, 'gres', None), (O.bougie, .07, .12, .02), (O3.gourde, .11)]
    S.bords(('bols', 'boites', 'gres', 'bois', 'linge'), PT, ('etagere', 'vaisselier'), ('coffre', 'banc', 'coffre')); S.comble(('boites', 'gres', 'bois', 'linge'), [(dessin_enfant, .28, .14, .14, (1.2, 1.45, 1.7), k) for k in range(5)], 28)
    S.coins([(O3.echasses_u, .4, .3, 1.5, 1.4), (tas_linge, .5, .42, .2, .22, ('#8a4a38', '#cdbb95', '#7a6a4a')), (O3.echasses_u, .36, .28, 1.2, 1.1), (O.sabots, .3, .3, .12), (O3.cheval_baton, .3, .3, 1.2), (O.panier, .42, .42, .3, .18, .22, True, 'racine'), (O.sabots, .3, .3, .12)]); S.milieu([(O3.quilles, .85, .9, .4), (O.tonneau, .5, .5, .7, .22, .6, 'gris'), (O.panier, .45, .45, .4, .2, .24, True, 'miel')], .42)
    S(tapis_u, .15, .45, .004, 0, 1.0, 1.4); S.pend([(ail, .5, 8), (O.bouquet_pendu, .4, 'thym', .34), (panier_pendu, .5, .15, .13, 'racine'), (corde_roulee, .4, .12), (O.casserole, .4, .12)], 9); lampes(S, ((-1.5, -1.6, 20), (1.4, -1.6, 20), (.0, .4, 22), (-.9, 1.75, 14)), .085, .28); S.jour(7); return rends(S, A)
