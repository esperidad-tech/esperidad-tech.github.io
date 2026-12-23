"""Les petites bêtes : oiseaux, papillons, abeilles, souris."""
from vie import *
def oiseau(I, c='#8f97a3', v='#d8d5ce', bec='souci', k=1.0, aile=None, pose_='pose', crete=None):
    """un oiseau : k = 1 pour un pigeon, .45 pour un canari ; pose_ = 'pose' ou 'vole'"""
    aile = aile or c; q = lambda c_=c: nu(I, c_, .92, 1.08); m = lambda *p: tuple(x*k for x in p)
    with I.dans(R(-.38 if pose_ == 'pose' else 0, 4, 'X') if False else T((0, 0, 0))):
        B_ = lambda p, r, col, n=2: I.boule(m(*p), m(*r), TI, n, .02, ton=col); z = .1
        B_((0, .01, z), (.055, .085, .062), q(), 3); B_((0, -.045, z-.004), (.045, .05, .052), nu(I, v)); B_((0, -.075, z+.065), (.038, .04, .038), q(), 3); I.rond(m(0, -.105, z+.064), m(0, -.142, z+.055), .011*k, .001, 6, MA, ton=nu(I, bec)); [I.boule(m(s*.026, -.097, z+.074), m(.0075, .006, .0085), EM, 1, ton=C['noir']) for s in (-1, 1)]
        [I.tube([m(s*.02*j, .075, z+.01), m(s*.022*j, .16, z-.005-.004*j), m(s*.028*j, .195, z-.015)], [.016*k, .013*k, .006*k], TI, q(), 6, 1) for s in (-1, 1) for j in (0, 1)]
        if pose_ == 'vole': [I.nappe(lambda a, b: (s*(.045+.24*a)*k, (-.04+.13*b*(1-.55*a)+.05*a)*k, (z+.03+.09*math.sin(a*2.2)-.02*b)*k), 8, 4, TI, lambda a, b: mel(aile, v, .5) if b > .7 else nu(I, aile, .95, 1.05)) for s in (-1, 1)]
        else: [B_((s*.05, .03, z+.008), (.016, .085, .042), nu(I, aile)) for s in (-1, 1)]; [I.tube([m(s*.022, .0, z-.05), m(s*.022, -.005, .006)], .005*k, MA, nu(I, bec), 5) for s in (-1, 1)]; [I.tube([m(s*.022, -.005, .006), m(s*.022+dx, -.035, .004)], .004*k, MA, nu(I, bec), 4) for s in (-1, 1) for dx in (-.014, 0, .014)]
        [I.boule(m(0, -.07+.014*i, z+.108-.003*i), m(.005, .009, .014), TI, 1, ton=nu(I, crete)) for i in range(3)] if crete else None
def cage(I, r=.17, h=.42, c='laiton', qui=('#e8c24a',), toit='dome', pendu=True):
    """une cage ronde, ses barreaux, son perchoir et son oiseau ; pendue : z = 0 en haut"""
    z0 = -h-.16 if pendu else .0
    with I.dans(T((0, 0, z0))):
        I.tour([(r*1.02, .001), (r*1.06, .02), (r*1.0, .04), (.003, .035)], 24, (OS if I.terre else ME), ton=nu(I, '#a98a55' if I.terre else c)); [I.tube([(math.cos(a)*r, math.sin(a)*r, .03)]+[(math.cos(a)*r*math.cos(t), math.sin(a)*r*math.cos(t), h*.62+math.sin(t)*h*.36) for t in (0, .5, 1.0, 1.4)], .0028, (OS if I.terre else ME), nu(I, '#a98a55' if I.terre else c), 4, 2) for a in [i/16*tau for i in range(16)]]; [I.tube([(math.cos(a)*r, math.sin(a)*r, z) for a in [i/20*tau for i in range(20)]], .004, (OS if I.terre else ME), nu(I, '#a98a55' if I.terre else c), 5, 0, True) for z in (h*.3, h*.62)]; I.boule((0, 0, h), .016, (OS if I.terre else ME), 2, ton=nu(I, '#a98a55' if I.terre else c)); I.tube([(-r*.95, 0, h*.34), (r*.95, 0, h*.34)], .005, B, nu(I, 'miel'), 6)
        for i, q in enumerate(qui): pose(I, oiseau, (i-(len(qui)-1)/2)*.13, 0, h*.34, q, 'creme', 'souci', .55, rz=u(I, .8))
    if pendu: I.tube([(0, 0, 0), (0, 0, z0+h)], .004, ME, nu(I, 'fer'), 5)
def nichoir(I, c='embleu', t='rouge_', k=1.0, qui=None):
    """un nichoir accroché : une maisonnette, son trou, son perchoir"""
    l, h = .16*k, .19*k; I.bloc((0, -.07*k, h/2), (l, .12*k, h), B, .012, ton=nu(I, c)); [I.bloc((s*l*.32, -.075*k, h+.028*k), (l*.86, .17*k, .016*k), B, .005, (0, s*.62, 0), ton=nu(I, t)) for s in (-1, 1)]; I.rond((0, -.13*k, h*.6), (0, -.136*k, h*.6), .026*k, .026*k, 14, MA, ton=C['noir']); I.tube([(0, -.12*k, h*.33), (0, -.18*k, h*.33)], .006*k, B, nu(I, 'miel'), 6)
    if qui: pose(I, oiseau, 0, -.155*k, h*.33, qui, 'creme', 'souci', .42*k)
def abeille(I, k=1.0):
    I.boule((0, 0, 0), (.011*k, .017*k, .011*k), TI, 2, ton=C['souci']); [I.boule((0, y*k, 0), (.0115*k, .003*k, .0115*k), TI, 1, ton=C['noir']) for y in (-.004, .006)]; I.boule((0, -.019*k, .001), .008*k, TI, 1, ton=C['noir']); [I.boule((s*.013*k, .001*k, .011*k), (.013*k, .007*k, .002*k), PA, 1, ton=C['creme']) for s in (-1, 1)]
def papillon3d(I, c='#5b7fb0', c2='souci', k=1.0, ouvert=.5):
    for s in (-1, 1):
        for L, a0, r_ in ((.055, .55, .036), (.04, -.6, .028)): I.nappe(lambda a, b: (s*(.004+L*b*math.cos(a0)*1.0+math.cos(a*tau)*r_*.0)*k*math.cos(ouvert)+s*(math.sin(b*math.pi)*r_*(a-.5)*1.4*math.sin(a0))*k*-1*math.cos(ouvert), (-L*b*math.sin(a0)-math.sin(b*math.pi)*r_*(a-.5)*1.7*math.cos(a0))*k, (.004+L*b*math.sin(ouvert))*k), 6, 6, PA, lambda a, b: C[c2] if .55 < b < .8 and .3 < a < .7 else C['noir'] if b > .9 else nu(I, c, .95, 1.05))
    I.tube([(0, .02*k, .004), (0, -.022*k, .006)], .0035*k, TI, C['noir'], 5); [I.tube([(0, -.022*k, .006), (s*.012*k, -.045*k, .014)], .0008*k, MA, C['noir'], 3) for s in (-1, 1)]
def souris(I, c='#8f8a86', k=1.0):
    I.boule((0, 0, .02*k), (.02*k, .032*k, .02*k), TI, 2, ton=nu(I, c)); I.boule((0, -.032*k, .02*k), (.012*k, .017*k, .012*k), TI, 2, ton=nu(I, c)); [I.boule((s*.012*k, -.028*k, .034*k), (.009*k, .003*k, .009*k), TI, 1, ton=nu(I, '#d9a49a')) for s in (-1, 1)]; I.tube([(0, .03*k, .012*k), (.01*k, .06*k, .006*k), (-.01*k, .09*k, .004*k)], [.003*k, .0025*k, .001*k], TI, nu(I, '#d9a49a'), 5, 2)
