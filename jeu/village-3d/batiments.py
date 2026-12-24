"""Les 37 bâtiments. Une fonction commune pour les maisons, puis ce qui rend chacun reconnaissable."""
import bpy, math
from mathutils import Matrix, Vector
from formes import Forme
import facades
T, R = Matrix.Translation, Matrix.Rotation

EP = .3      # épaisseur des murs
SALLES = ('taverne', 'herboristerie', 'forge', 'sage', 'mairie', 'couture', 'boulangerie', 'odette', 'tim', 'poste', 'ecole', 'cirier', 'boucherie', 'potier', 'tannerie', 'barde', 'basile', 'bastien', 'silas', 'voisin', 'alchimiste', 'pisteur', 'm1', 'm2', 'm3', 'm4', 'm5', 'm6', 'moulin', 'ferme', 'ecurie', 'grange', 'eglise', 'halle', 'scierie', 'bois', 'citerne')      # les maisons dont les pièces sont composées à la main (salles.py)
PLAFONNE = ('herboristerie', 'sage', 'taverne', 'mairie', 'couture', 'boulangerie', 'odette', 'tim', 'poste', 'ecole', 'cirier', 'boucherie', 'potier', 'tannerie', 'barde', 'basile', 'bastien', 'silas', 'voisin', 'alchimiste', 'pisteur', 'm1', 'm2', 'm3', 'm4', 'm5', 'm6', 'moulin', 'ferme', 'ecurie', 'grange', 'eglise', 'halle', 'scierie', 'bois', 'citerne')       # l'étage a son propre plafond peint
def places(t, l, autres, L):
    """de quel côté d'une fenêtre un volet ouvert tient sans toucher la porte, la fenêtre d'à côté ou le coin"""
    o = []
    for q in (-1, 1):
        a, c = sorted((t[0]+q*(l/2+.1), t[0]+q*(l/2+.16+l*.5))); ok = a > -L/2+.16 and c < L/2-.16
        for u in autres:
            if u is t: continue
            m = .27 if u[1] < 0 else .16+u[2]*.5+.03 if q > 0 and u[0] > t[0] else .2      # à droite, on laisse aussi la place du volet de la voisine
            if u[0]-u[2]/2-m < c and u[0]+u[2]/2+m > a: ok = False
        o.append(ok)
    return tuple(o)
def maison(b, *, H=2.95, etage=False, H2=2.55, pente=.6, toit='chaume', bas='Torchis', haut='Torchis', saillie=.22, porte=0, volets='Volet bleu', chem=None, colomb=True, fen=None, lum=(), porte_mat='Bois clair', creux=.18, forme=None, cotes_fen=True, ouv=(), sol='Bois clair', escalier=True, sans='', ouvd={}, bord_g=None, jard=.6, ouvh={}):
    """une maison où l'on entre : murs creux, plancher, étage, escalier, cheminée. Toit et intérieur sont des objets à part."""
    F = forme or Forme(b['nom']); G = F.G = getattr(F, 'G', None) or Forme(b['nom']+' - toit'); I = F.I = getattr(F, 'I', None) or Forme(b['nom']+' - interieur'); G.T = F.T.copy(); I.T = F.T.copy(); salle = b['id'] in SALLES; I.peint = salle; S_ = facades.poser(b, F, G); toit = 'tuile' if S_['toit'] else 'chaume'
    w, d = b['w'], b['d']; sg, sd = b['colle_g'], b['colle_d']; vis = 'av'+('' if sg else 'g')+('' if sd else 'd'); s = .5; ws = w-.02
    top = H+(H2 if etage else 0); ds = d+(saillie*2 if etage else 0); rise = ds*pente; A = F.face; cc = None if chem is None else ('d' if chem > 0 else 'g')
    if cc and not salle and {'g':sg, 'd':sd}[cc] is False and {'g':sd, 'd':sg}[cc]: cc = 'd' if cc == 'g' else 'g'      # la cheminée s'adosse au mur partagé
    O, U = {c:[] for c in 'avgd'}, {c:[] for c in 'avgd'}; esc = etage and escalier; el = 4.6; pal = .95; ex = 1 if cc == 'g' else -1      # l'escalier monte le long du mur du fond, loin de la cheminée
    if fen is None: n = max(2, round((w-.6)/1.9)); fen = [x for x in [-w/2+(i+.5)*w/n for i in range(n)] if porte is None or abs(x-porte) > 1.25]
    W = lambda x: (x, 1.05, .85, 1.0)
    O['a'] = [W(x) for x in fen]+([(porte, -.1, 1.15, 2.32)] if porte is not None else [])+list(ouv)
    n = max(1, round(w/3)); O['v'] = [W(x) for x in [-w/2+(i+.5)*w/n for i in range(n)] if not (esc and x*ex > w/2-el-1.0)]
    n = max(2, round(w/2.1)); up = [(-w/2+(i+.5)*w/n, H+.85, .8, 1.0) for i in range(n)]
    if etage: U['a'] = up; U['v'] = [u for u in up if not (esc and w/2-pal-3.4 < u[0]*ex)]
    for c, col in (('g', sg), ('d', sd)):
        O[c] += list(ouvd.get(c, []))
        if col or not cotes_fen or c in sans: continue
        ys = [0] if c != cc and d <= 7.4 else [-d*.26, d*.26] if c != cc else [-d*.3 if c == 'g' else d*.3]
        if c == cc: ys = [(-1 if c == 'd' else 1)*d*.31]
        O[c] += [(y, 1.05, .78, .95) for y in ys if not (esc and etage and c == ('d' if ex > 0 else 'g') and y*(1 if c == 'd' else -1) > d*.1)]
        if etage: U[c] = [(y, H+.85, .75, .95) for y in ys]
    if b['id'] == 'moulin' and salle:      # les fondations s'ouvrent sous la fosse de la grande roue
        for x0, x1, y0, y1 in ((-w/2-.05, w/2+.05, -d/2-.05, 1.93), (-w/2-.05, w/2+.05, 2.57, d/2+.05), (-w/2-.05, -1.32, 1.93, 2.57), (1.32, w/2+.05, 1.93, 2.57)): F.bloc(((x0+x1)/2, (y0+y1)/2, -1.62), (x1-x0, y1-y0, 3.0), 'Pierre', .001, ton=.8)
        F.bloc((0, 2.25, -2.4), (2.7, .7, 1.4), 'Pierre', .001, ton=.7)
    else: F.bloc((0, 0, -1.62), (w-.03, d-.03, 3.0), 'Enduit', .001, ton=facades.C[S_['mortier']])
    F.murs(ws, d-.06, -.14, H, bas, {**O, **ouvh}, 0 if etage else rise, EP); Op = {**O, 'g':O['g']+[(-1.6, -1, 3.7, 20)]} if bord_g else O; F.pierres(w, d, -.75 if b.get('bas', .3) < .35 else -1.75, s, cotes=vis, plein=.7, trous=Op)
    if etage:
        F.murs(ws, ds-.06, H, top, haut, U, rise, EP); n = max(3, round(w/.9))
        for y in (-1, 1): F.bloc((0, y*(ds/2+.05-(saillie+.1)/2), H-.072), (w+.03, saillie+.1, .13), 'Bois', .02, ton=.8)
        for i in range(n):
            x = -w/2+.2+(w-.4)*i/(n-1)
            for y in (-1, 1): F.poutre((x, y*(d/2-.02), H-.17), (x, y*(ds/2+.1), H-.17), .17, .18)
    with F.dans(A('a', w, d)):
        if porte is not None: F.porte(porte, 0, mat=porte_mat, bas=b.get('bas', .3), sens=1 if porte > 0 or abs(porte) < .1 else -1)
    for c in vis:
        with F.dans(A(c, w, d)):
            for k, t in enumerate(O[c]):
                if t[2] < 1 and t[1] > 1: F.fenetre(t[0], t[1], t[2], t[3], volets, lum=c == 'a' and k in lum, place=places(t, t[2], O[c], ws if c in 'av' else d-.1)); F.r.random() < min(jard, S_.get('fleurs', .22)) and jardiniere(F, t)
            if F.r.random() < S_.get('lierre', .1 if c == 'a' else .3): lierre(F, ws if c in 'av' else d-.1, O[c], -b.get('bas', .3), H-.35-F.r.uniform(0, 1.0))
            if bas == 'Torchis': F.patine(ws if c in 'av' else d-.1, s, H, O[c])
            if bas == 'Torchis' and colomb: F.colombage(ws if c in 'av' else d-.1, s, H, O[c], pignon=rise if c in 'gd' and not etage else 0)
            if bas == 'Pierre' and c in 'gd' and not etage and not (bord_g and c == 'g'): F.pierres_pignon(d, top, rise)
        if etage:
            with F.dans(A(c, w, ds)):
                for k, t in enumerate(U[c]): F.fenetre(t[0], t[1], t[2], t[3], volets, lum=c == 'a' and k == 0 and bool(lum), place=places(t, t[2], U[c], ws if c in 'av' else ds-.1))
                if haut == 'Torchis': F.patine(ws if c in 'av' else ds-.1, H, top, U[c])
                if colomb and haut == 'Torchis': F.colombage(ws if c in 'av' else ds-.1, H, top, U[c], pignon=rise if c in 'gd' else 0)
        if c in 'gd' and rise > 3 and cotes_fen:
            with F.dans(A(c, w, ds)): F.fenetre(0, top+.6, .55, .65, None, perce=False)
    if bas == 'Pierre': F.pierres(w, d, s, H-.2, cotes=vis, plein=.82, trous=Op)
    for c, col in (('g', sg), ('d', sd)):
        if col and b.get('libre_'+c, 0) <= .5:               # collée à une voisine plus haute, mais décalée : le bout de mur qui se voit est habillé aussi
            with F.dans(A(c, w-.02, ds)):
                if etage and haut == 'Torchis': F.patine(ds-.1, H, top); F.colombage(ds-.1, H, top, [], pignon=rise)
                elif bas == 'Torchis' and colomb: F.patine(d-.1, s, top); F.colombage(d-.1, s, top, pignon=rise)
                elif bas == 'Pierre' and not etage: F.pierres_pignon(d, top, rise)
            if bas == 'Pierre': F.pierres(w, d, s, H-.2, cotes=c, plein=.82, trous=O)
        if col and b.get('libre_'+c, 0) > .5 and bas == 'Pierre': F.pierres(w, d, s, H-.2, cotes=c, plein=.82, trous=O)
        if col and b.get('libre_'+c, 0) > .5 and haut == 'Torchis' and etage:
            with F.dans(A(c, w-.02, ds)): F.patine(ds-.1, H, top)
        if col and b.get('libre_'+c, 0) > .5:                # collée, mais plus haute que la voisine : on habille ce qui dépasse
            with F.dans(A(c, w-.02, ds)):
                if etage and haut == 'Torchis': F.colombage(ds-.1, H, top, [], pignon=rise)
                elif not etage and bas == 'Torchis' and colomb: F.colombage(d-.1, top-.3, top, pignon=rise)
                elif bas == 'Pierre' and not etage: F.pierres_pignon(d, top, rise)
                if b['libre_'+c] > 1.6 and rise > 2.5: F.fenetre(0, top+.5, .6, .7, None, perce=False)
    x0 = -w/2-(bord_g or (.02 if sg else .42)); x1 = w/2+(.02 if sd else .42)
    if toit == 'chaume': G.chaume(x0, x1, ds, top, rise, creux=creux)
    else: G.ecailles(x0, x1, ds, top, rise, 'Tuile' if toit == 'tuile' else 'Bois clair', creux=creux*.6, **({} if toit == 'tuile' else {'tx':.36, 'ty':.62}))
    # ---- dedans
    wi, di = ws-2*EP, d-.06-2*EP; None if salle else dallage(I, wi, di, sol)
    cx = 0
    if cc:
        q = 1 if cc == 'd' else -1; cx = q*(wi/2-.42); None if salle else foyer(I, cx, .1, q, H if etage else H+.6)
        I.bloc((q*(wi/2-.36), .1, (H+top+rise*.8)/2), (.72, .85, top+rise*.8-H+.4), 'Pierre', .04, ton=.88); G.cheminee(q*(wi/2-.36), .1, top+rise*.72, top+rise+1.15)
    if etage:
        dsi = ds-.06-2*EP; ty = di/2-.52; hx0, hx1 = sorted((ex*(wi/2-pal), ex*(wi/2-pal-2.8)))
        def plancher(a, b_, y0, y1):
            n = max(1, round((y1-y0)/.3))
            if b_-a > .05:
                for i in range(n): I.bloc(((a+b_)/2, y0+(i+.5)*(y1-y0)/n, H-.04), (b_-a, (y1-y0)/n-.008, .09), 'Bois clair', .001, ton=I.ton(.66, .86))
        if esc: plancher(-wi/2, wi/2, -dsi/2, ty-.55); plancher(-wi/2, hx0, ty-.55, dsi/2); plancher(hx1, wi/2, ty-.55, dsi/2); plancher(hx0, hx1, di/2, dsi/2)
        else: plancher(-wi/2, wi/2, -dsi/2, dsi/2)
        n = max(3, round(wi/.95))
        for i in range(0 if salle else n): x = -wi/2+.12+(wi-.24)*i/(n-1); I.poutre((x, -di/2, H-.19), (x, ty-.58 if esc and hx0-.1 < x < hx1+.1 else di/2, H-.19), .16, .2, ton=I.ton(.75, 1))
        if esc:
            N = math.ceil(H/.19); pr = (el-pal)/N; xs = ex*(wi/2-el)
            for i in range(N): z = (i+1)*H/N; I.bloc((xs+ex*(i+.5)*pr, ty, z-.035), (pr+.05, .98, .07), 'Bois clair', .012, ton=I.ton(.7, .95)); I.bloc((xs+ex*i*pr, ty, z-H/N/2-.03), (.04, .94, H/N), 'Bois clair', .001, ton=.6)
            for y in (-.5, .47): I.poutre((xs-ex*.12, ty+y, -.02), (xs+ex*N*pr, ty+y, H-.12), .07, .3, 'Bois', .015)
            I.poutre((xs, ty-.5, 0), (xs, ty-.5, 1.05), .11, .11); I.poutre((xs, ty-.5, 1.0), (xs+ex*pr*N*.62, ty-.5, 1.0+H*.62), .08, .08)
            for x in (hx0+.05, (hx0+hx1)/2, hx1-.05): I.poutre((x, ty-.55, H), (x, ty-.55, H+.93), .09, .09)
            I.poutre((hx0, ty-.55, H+.97), (hx1, ty-.55, H+.97), .08, .1); e = hx0+.05 if ex > 0 else hx1-.05; I.poutre((e, ty-.5, H+.97), (e, dsi/2-.02, H+.97), .1, .08); I.poutre((e, ty, H), (e, ty, H+.93), .08, .08)
    ds2 = (ds if etage else d)-.06-2*EP; n = max(2, round(wi/2.2)+1)
    for i in range(n):          # la charpente, visible de l'intérieur
        x = -wi/2+.14+(wi-.28)*i/(n-1); R_ = rise*(ds2/ds)
        if 0 < i < n-1 and not (cc and abs(x-cx) < .7) and b['id'] not in PLAFONNE: I.poutre((x, -ds2/2, top-.02), (x, ds2/2, top-.02), .2, .24); I.poutre((x, 0, top), (x, 0, top+rise-.35), .16, .16)
        for y in (-1, 1): I.poutre((x, y*ds2/2, top+.12), (x, 0, top+rise-.22), .15, .17)
    I.poutre((-wi/2, 0, top+rise-.3), (wi/2, 0, top+rise-.3-creux*.0), .18, .2)
    if esc: q_ = I.T; F.esc = [q_ @ Vector((xs-ex*.5, ty, 0)), q_ @ Vector((xs, ty, 0)), q_ @ Vector((xs+ex*N*pr, ty, H)), q_ @ Vector((xs+ex*(N*pr+.4), ty, H))]; F.pal = q_ @ Vector((0, -dsi/2+1.2, H))
    b.update(top=top, rise=rise, ds=ds, H=H, H2=H2, etage=etage, wi=wi, di=di, dsi=(ds if etage else d)-.06-2*EP, cc=cc, sol=sol, ex=ex if esc else 0, el=el, pal=pal, O=O, U=U, porte=porte, T=F.T.copy()); return F
def _dallage(I, w, d, mat, y0=0, x0=0, z=0):
    if mat == 'Terre battue': I.bloc((x0, y0, z-.06), (w, d, .12), mat, .001, ton=.85); return
    if mat == 'Pierre':
        ny = max(1, round(d/.7))
        for j in range(ny):
            nx = max(1, round(w/.85)); xs = [-w/2]+[(-w/2+(i+(j % 2)*.4)*w/nx) for i in range(1, nx)]+[w/2]
            for p, q in zip(xs, xs[1:]): I.bloc((x0+(p+q)/2, y0-d/2+(j+.5)*d/ny, z-.06), (q-p-.02, d/ny-.02, .12), 'Pierre', .018, ton=I.ton(.75, 1))
        I.bloc((x0, y0, z-.09), (w, d, .1), 'Terre', .001, ton=.8); return
    I.bloc((x0, y0, z-.105), (w-.02, d-.02, .06), 'Bois', .001, ton=.32); y = y0-d/2
    while y < y0+d/2-.05:
        l = I.r.uniform(.2, .36); l = min(l, y0+d/2-y); l = y0+d/2-y if y0+d/2-y-l < .12 else l; n = 1 if w < 2.4 else 2 if w < 5 else 3; c = sorted(-w/2+w*(k+I.r.uniform(-.3, .3))/n for k in range(1, n)); c = [-w/2]+c+[w/2]
        for p, q in zip(c, c[1:]):
            u = lambda: I.r.uniform(.003, .012); v = [(x0+a+s_*u(), y+t*l+(-1 if t else 1)*u(), z-I.r.uniform(0, .006)) for a, s_ in ((p, 1), (q, -1)) for t in (0, 1)]; g = .012; I.ajoute([(v[0][0], v[0][1], v[0][2]-g), (v[1][0], v[1][1], v[1][2]-g), (v[3][0], v[3][1], v[3][2]-g), (v[2][0], v[2][1], v[2][2]-g)]+[(v[0][0]+g, v[0][1]+g, v[0][2]), (v[1][0]+g, v[1][1]-g, v[1][2]), (v[3][0]-g, v[3][1]-g, v[3][2]), (v[2][0]-g, v[2][1]+g, v[2][2])]+[(a_[0], a_[1], z-.07) for a_ in (v[0], v[1], v[3], v[2])], [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [8, 9, 1, 0], [9, 10, 2, 1], [10, 11, 3, 2], [11, 8, 0, 3]], mat, I.ton(.6, .86))
        y += l
def _foyer(I, x, y, q, H, l=1.55, p=.85, feu=True):
    """un âtre contre le mur (q = +1 à droite, -1 à gauche), sa hotte et son feu"""
    with I.dans(T((x, y, 0)) @ R(-q*math.pi/2, 4, 'Z')):       # -y = vers la pièce
        for k in (-1, 1): I.bloc((k*(l/2-.16), 0, .6), (.32, p, 1.2), 'Pierre', .05, ton=.92); [I.bloc((k*(l/2-.16)+I.j(.02), -p/2+.02, .17+i*.34), (.34, .14, .3), 'Pierre', .04, ton=I.ton(.8, 1.12)) for i in range(4)]
        I.bloc((0, p/2-.09, .75), (l-.03, .16, 1.5), 'Creux', .001); I.bloc((0, -.12, .06), (l+.1, p+.35, .14), 'Pierre', .04, ton=.9); I.poutre((-l/2-.1, -p/2-.02, 1.3), (l/2+.1, -p/2-.02, 1.3), .26, .24)
        h = max(.6, H-1.4); I.bloc((0, .02, 1.4+h/2), (l, p, h), 'Torchis', .02, haut=(.58, .82), ton=.92)
        for i in range(3): I.rond((-.32+i*.1, -.1+i*.14, .2), (.34-i*.08, .02+i*.05, .24+i*.05), .075, n=7, mat='Bois', ton=.6)
        if feu: I.bloc((0, .02, .17), (.6, .36, .07), 'Braise', .02); [I.tour([(.13-.02*i, 0), (.09, .16), (.01, .42-.07*i)], 6, 'Braise' if i else 'Lumiere', (-.12+i*.13, .04-i*.05, .2)) for i in range(3)]
        I.poutre((.42, .1, 1.18), (0, .0, 1.12), .03, .03, 'Metal', .005); I.poutre((0, 0, 1.12), (0, 0, .78), .02, .02, 'Metal', .004); I.tour([(.13, 0), (.21, .1), (.2, .24), (.17, .28)], 9, 'Metal', (0, 0, .5))

def dallage(I, *a, **k):
    with I.obj('#sol'): _dallage(I, *a, **k)
def foyer(I, *a, **k):
    with I.obj('#atre'): _foyer(I, *a, **k)
def enseigne(F, b, x, z, quoi):
    """une planche pendue à une potence, avec le signe de la boutique taillé dedans"""
    with F.obj('enseigne'), F.dans(F.face('a', b['w'], b['ds'] if z > 2.7 else b['d'])):
        F.poutre((x, 0, z+.55), (x, -1.15, z+.55), .1, .1); F.poutre((x, 0, z+.1), (x, -.6, z+.55), .08, .08)
        F.bloc((x, -.72, z+.08), (.09, .8, .7), 'Bois clair', .03, ton=.8)
        for y in (-1, -.44): F.poutre((x, y, z+.4), (x, y, z+.55), .03, .03, 'Metal', .005)
        for c in (-1, 1):
            with F.dans(T((x+c*.06, -.72, z+.08))):
                if quoi == 'pain': F.boule((0, 0, 0), (.05, .28, .14), 'Chaume', 1, ton=1.1); [F.bloc((c*.04, y, .03), (.03, .04, .16), 'Terre', .01, (.5, 0, 0)) for y in (-.12, 0, .12)]
                if quoi == 'aiguille': F.poutre((0, -.24, -.2), (0, .24, .22), .04, .05, 'Metal', .01); F.boule((0, .05, -.1), (.04, .13, .13), 'Volet rouge', 1)
                if quoi == 'enveloppe': F.bloc((0, 0, 0), (.05, .5, .34), 'Tissu', .01, ton=1.15); F.poutre((c*.02, -.24, .15), (c*.02, 0, -.02), .03, .03, 'Bois'); F.poutre((c*.02, .24, .15), (c*.02, 0, -.02), .03, .03, 'Bois')
                if quoi == 'feuille': F.boule((0, 0, 0), (.04, .24, .15), 'Feuillage', 1); F.poutre((c*.03, -.28, -.05), (c*.03, .22, .02), .03, .03, 'Bois')
                if quoi == 'chaudron': F.boule((0, 0, -.03), (.05, .24, .2), 'Metal', 1); F.poutre((0, -.2, .14), (0, .2, .14), .05, .05, 'Metal', .01)
                if quoi == 'bougie': F.bloc((0, 0, -.06), (.05, .14, .34), 'Tissu', .02, ton=1.2); F.boule((0, 0, .18), (.04, .05, .09), 'Lumiere', 1)
                if quoi == 'jambon': F.boule((0, .05, 0), (.05, .2, .16), 'Volet rouge', 1); F.poutre((0, -.1, 0), (0, -.3, .05), .05, .05, 'Tissu')
                if quoi == 'pot': F.tour([(.1, -.2), (.2, -.05), (.18, .08), (.09, .16), (.12, .22)], 8, 'Tuile')
def tonneau(F, *a, **k):
    with F.obj('tonneau'): _tonneau(F, *a, **k)
def caisse(F, *a, **k):
    with F.obj('caisse'): _caisse(F, *a, **k)
def banc(F, *a, **k):
    with F.obj('banc'): _banc(F, *a, **k)
def lierre(F, L, trous, h0, h1):
    """une plante qui grimpe, seulement là où il n'y a ni fenêtre ni volet"""
    c = [x for x in [-L/2+.6+i*.2 for i in range(int((L-1.2)/.2)+1)] if all(abs(x-t[0]) > t[2]*1.05+.55 for t in trous)]
    if not c: return
    x = F.r.choice(c); n = 0
    if F.sty: devantures.vigne(F, L, x, h1, h0, 1.1, None, F.r.choice(('#66733f', '#6f7a4c', '#5f6b45')), 110); return
    with F.obj('#lierre'):
        for i in range(60):
            q = i/60; z = h0+(h1-h0)*q+F.j(.12); l = .42*(1-q)**.5+.08; y = -.15; F.boule((x+F.j(l)+.18*math.sin(q*5), y+F.j(.02), z), (F.r.uniform(.09, .16), .06, F.r.uniform(.08, .14)), 'Feuillage', 1, .2, ton=F.ton(.75, 1.15), lisse=False)
            if i % 9 == 4: F.boule((x+F.j(l), -.22, z), (.045, .03, .045), 'Lavande' if L > 7.6 else 'Volet rouge', 1, ton=1.2)
def jardiniere(F, t):
    if F.sty: return devantures.jardiniere(F, t)
    x, z, l, _ = t; m = F.r.choice(('Volet rouge', 'Lavande', 'Ble', 'Tissu'))
    with F.obj('jardiniere'):
        F.bloc((x, -.297, z-.27), (l+.12, .2, .2), 'Bois clair', .015, ton=.75); [F.poutre((x+q*l*.34, -.18, z-.56), (x+q*l*.34, -.36, z-.4), .05, .05, 'Bois', .008) for q in (-1, 1)]; F.bloc((x, -.297, z-.165), (l+.04, .13, .02), 'Terre', .004, ton=.7); n = 6
        for i in range(n): u = x-l/2+.04+(i+.5)*(l-.06)/n; F.boule((u, -.362, z-.12), (.075, .042, .06), 'Feuillage', 1, .2, ton=F.ton(.9, 1.15), lisse=False); F.boule((u+F.j(.02), -.377, z-.045+F.j(.02)), (.042, .034, .036), m, 1, ton=F.ton(1, 1.25))
def lanterne(F, x, y, z):
    if F.peint:
        import objets as O
        with F.dans(T((x, y, z+.32))): O.lanterne(F, .36, .115, .03, 'fer')
        return
    F.poutre((x, y, z), (x, y, z+.3), .03, .03, 'Metal', .005); F.bloc((x, y, z-.15), (.2, .2, .3), 'Lumiere', .02, ton=1); F.bloc((x, y, z+.03), (.3, .3, .07), 'Metal', .02); F.bloc((x, y, z-.32), (.28, .28, .06), 'Metal', .02)
    for a in (-1, 1):
        for c in (-1, 1): F.poutre((x+a*.11, y+c*.11, z-.3), (x+a*.11, y+c*.11, z), .03, .03, 'Metal', .005)
def _tonneau(F, x, y, z=0, r=.34, h=.95):
    F.tour([(r*.82, 0), (r*.98, h*.3), (r, h*.5), (r*.98, h*.7), (r*.82, h)], 10, 'Bois clair', (x, y, z), ton=[F.ton(.7, 1) for _ in range(42)])
    for k in (.16, .84): F.tour([(r*.95, 0), (r*.97, .07)], 10, 'Metal', (x, y, z+h*k-.03))
def _caisse(F, x, y, z=0, t=.7, plein=None):
    F.bloc((x, y, z+t*.3), (t, t*.75, t*.6), 'Bois clair', .02, ton=.75)
    for q in (-1, 1): F.bloc((x, y+q*t*.38, z+t*.3), (t*1.04, .05, t*.18), 'Bois clair', .01)
    if plein:
        for i in range(8): F.boule((x+F.j(t*.36), y+F.j(t*.25), z+t*.62), t*.13, plein, 2, .06)
def _banc(F, x, y, z=0, l=1.5):
    F.bloc((x, y, z+.45), (l, .36, .1), 'Bois clair', .03)
    for q in (-1, 1): F.bloc((x+q*l*.36, y, z+.2), (.14, .3, .42), 'Bois', .03)
def poteau(F, x, y, z0, z1, pierre=True, l=.26):
    if pierre: F.bloc((x, y, z0-.5), (.6, .6, 1.8), 'Pierre', .06, haut=(.85, .85))
    F.poutre((x, y, z0+.35 if pierre else z0-.6), (x, y, z1), l, l)
def halle(F, w, d, H, rise, toit='chaume', nx=3, pierre=True, z0=0):
    for i in range(nx):
        x = -w/2+.4+(w-.8)*i/(nx-1)
        for y in (-1, 1):
            poteau(F, x, y*(d/2-.35), z0, H, pierre)
            for q in (-1, 1):
                if -w/2 < x+q < w/2: F.poutre((x, y*(d/2-.35), H-1.0), (x+q*.85, y*(d/2-.35), H-.05), .16, .16)
        F.poutre((x, -d/2+.1, H), (x, d/2-.1, H), .24, .26); F.poutre((x, 0, H), (x, 0, H+rise*.9), .18, .18)
        for y in (-1, 1): F.poutre((x, y*(d/2-.1), H), (x, 0, H+rise*.96), .17, .19)
    for y in (-1, 1): F.poutre((-w/2+.05, y*(d/2-.35), H+.02), (w/2-.05, y*(d/2-.35), H+.02), .24, .24)
    if toit == 'chaume': F.chaume(-w/2-.3, w/2+.3, d, H+.12, rise)
    else: F.ecailles(-w/2-.3, w/2+.3, d, H+.12, rise, 'Bois clair' if toit == 'bardeau' else 'Tuile', tx=.38, ty=.62)
def planches(F, L, z0, z1, mat='Bois clair', trous=(), pignon=0):
    """un bardage de planches brutes : aucune n'a la même largeur, ni tout à fait la même longueur"""
    x = -L/2; r = F.r; c = facades.BOIS[(F.sty or {}).get('planches') or (F.sty or {}).get('bois') or 'gris']
    while x < L/2-.02:
        w = min(r.uniform(.17, .38), L/2-x); w = L/2-x if L/2-x-w < .1 else w; m = x+w/2; x += w
        if any(abs(m-t[0]) < t[1]/2 for t in trous): continue
        h = z1+pignon*(1-abs(m)/(L/2))-.05*bool(pignon); F.bloc((m, -.02-r.uniform(0, .025), (z0-r.uniform(0, .07)+h)/2), (w-.018, .09, h-z0), 'Bois peint' if F.peint else mat, .015, (0, F.j(.006), 0), ton=facades.nu(F, c, .7, 1.15) if F.peint else F.ton(.62, .98))

# ---------------------------------------------------------------- les bâtiments
def mairie(b):
    F = maison(b, etage=True, bas='Pierre', toit='tuile', H=3.1, pente=.46, porte=0, volets='Volet rouge', chem=5.2, fen=[-5.4, -3.2, 3.2, 5.4], lum=()); w, d = b['w'], b['d']; z = b['top']+b['rise']
    F.bloc((0, 0, z+.35), (1.5, 1.5, 1.5), 'Bois', .05)          # le clocheton
    for x in (-1, 1):
        for y in (-1, 1): F.poutre((x*.6, y*.6, z+.9), (x*.6, y*.6, z+2.3), .17, .17)
    F.boule((0, 0, z+1.65), (.3, .3, .32), 'Metal', 2); F.cone((0, 0, z+2.3), 1.25, 1.5, 'Bois clair', 8)
    with F.dans(F.face('a', w, d)):
        F.bloc((0, -.55, 2.95), (3, 1.3, .14), 'Bois', .03); [F.poutre((x, -1.1, .0-b['bas']-.4), (x, -1.1, 2.9), .2, .2) for x in (-1.35, 1.35)]
        for x in (-.95, .95): lanterne(F, x, -.75, 2.58)
        for x in (-4.3, 4.3):      # les soupiraux du cachot
            F.bloc((x, -.03, .1), (.8, .12, .36), 'Creux', .01); F.bloc((x, -.08, .34), (1.1, .24, .14), 'Pierre', .03)
            for i in range(4): F.poutre((x-.3+i*.2, -.13, -.1), (x-.3+i*.2, -.13, .3), .05, .05, 'Metal', .005)
    return F
def cirier(b):
    F = maison(b, etage=True, volets='Volet vert', chem=2.2, porte=1.6); enseigne(F, b, -.6, 2.15, 'bougie')
    with F.dans(F.face('a', b['w'], b['ds'])): [lanterne(F, x, -.45, 2.2) for x in (-2.9, .35)]
    return F
def boulangerie(b):
    F = maison(b, bas='Pierre', etage=True, toit='tuile', porte=-1.6, chem=2.6, volets='Volet bleu', fen=[1.4], lum=(0,), pente=.5, jard=0); enseigne(F, b, 3.2, 2.2, 'pain'); d = b['d']
    with F.dans(F.face('a', b['w'], d)):
        F.bloc((1.4, -.45, .85), (2.2, .6, .1), 'Bois clair', .03); [F.bloc((x, -.45, .4), (.14, .4, .85), 'Bois') for x in (.5, 2.3)]
        for i in range(6): F.boule((.6+i*.32, -.45+F.j(.08), .98), (.15, .2, .11), 'Chaume', 1, ton=F.ton(.8, 1.05))
    return F
def taverne(b):
    F = maison(b, etage=True, bas='Pierre', porte=.6, chem=-4.4, volets='Volet vert', saillie=.35, fen=[-4.8, -2.4, 3.2, 5.2], lum=(), jard=0); enseigne(F, b, -.9, 2.25, 'chaudron'); g = -b['bas']
    with F.dans(F.face('a', b['w'], b['d'])):
        for x in (3.6, 4.35, 5.1): tonneau(F, x, -.55, g)
        tonneau(F, 3.98, -.6, g+.957); banc(F, -3.6, -.5, g, 1.9); F.bloc((-3.6, -1.35, g+.78), (1.9, .75, .1), 'Bois clair', .03); [F.bloc((x, -1.35, g+.37), (.16, .6, .78), 'Bois') for x in (-4.3, -2.9)]; banc(F, -3.6, -2.1, g, 1.9)
        for x in (-4, -3.3): F.tour([(.09, 0), (.11, .2)], 7, 'Bois', (x, -1.3, g+.83))
        lanterne(F, 1.7, -.7, 2.2)
    return F
def boucherie(b):
    F = maison(b, bas='Pierre', toit='tuile', H=3.25, porte=-2, chem=-2, volets='Volet rouge', fen=[1.1], jard=0); enseigne(F, b, 2.9, 1.98, 'jambon')
    with F.dans(F.face('a', b['w'], b['d'])): F.bloc((1.1, -.5, .8), (2.4, .7, .14), 'Bois clair', .03); [F.bloc((x, -.5, .3), (.3, .5, 1), 'Bois') for x in (.2, 2)]
    return F
def h_marche(b):
    F = Forme(b['nom']); w, d = b['w'], b['d']; halle(F, w, d, 3.3, 3.5, 'chaume', 5)
    if 'halle' in SALLES: F.I = Forme(b['nom']+' - interieur'); F.I.peint = True; b.update(wi=w-.3, di=d-.3, H=3.3, rise=3.5, cc=None); return F
    for x, p in ((-4.2, 'Feuillage'), (-2.2, 'Tuile'), (3, 'Ble'), (4.8, 'Volet rouge')):
        F.bloc((x, -1.4, .75), (1.7, .9, .1), 'Bois clair', .03); [F.bloc((x+q*.65, -1.4, .3), (.14, .7, .95), 'Bois') for q in (-1, 1)]; caisse(F, x-.4, -1.4, .806, .62, p); caisse(F, x+.4, -1.4, .806, .62, p)
    for x in (-4.6, 4.4): tonneau(F, x, 2.4); caisse(F, x+.9, 2.5, 0, .9)
    return F
def poste(b):
    F = maison(b, etage=True, porte=-1.5, volets='Volet bleu', chem=2, toit='chaume', fen=[1.4], lum=(0,)); enseigne(F, b, 0, 2.15, 'enveloppe')
    with F.dans(F.face('a', b['w'], b['d'])): F.bloc((-2.75, -.2, 1.2), (.55, .32, .6), 'Volet bleu', .04); F.bloc((-2.75, -.37, 1.34), (.36, .03, .05), 'Vitre', .005); F.poutre((-2.75, -.2, -b['bas']-.2), (-2.75, -.2, .95), .14, .14)
    return F
def ecurie(b):
    F = maison(b, bas='Pierre', colomb=False, H=2.8, porte=None, fen=[], pente=.62, cotes_fen=False, sol='Terre battue', ouv=[(-3.3, -.1, 1.75, 2.45), (0, -.1, 1.75, 2.45)]); w, d = b['w'], b['d']; g = -b['bas']
    with F.dans(F.face('a', w, d)):
        for x in (-3.3, 0):         # deux boxes, le bas de la porte seulement
            [F.bloc((x+q*.98, .1, 1.1), (.22, .5, 2.5), 'Bois') for q in (-1, 1)]; F.bloc((x, .07, 2.47), (2.3, .5, .26), 'Bois')
        for i in range(5): F.bloc((-3.98+i*.34, .1, .55), (.32, .09, 1.15), 'Bois clair', .012, ton=F.ton(.65, .95))
        with F.dans(T((.86, .1, 0)) @ R(-1.75, 4, 'Z')): [F.bloc((-.17-i*.34, 0, .55), (.32, .09, 1.15), 'Bois clair', .012, ton=F.ton(.65, .95)) for i in range(5)]
        F.bloc((3.5, -.5, g-.3), (1.9, .75, 1.7), 'Pierre', .06); F.bloc((3.5, -.5, .5+g), (1.6, .5, .12), 'Eau', .02)
        for i in range(3): F.boule((1.95+F.j(.1), -.45, g+.2+i*.28), (.5, .36, .28), 'Ble', 2, .12, ton=F.ton(.8, 1))
    return F
def entree_forge(F, w, d, x0=-3.0, x1=1.8, zt=2.65):
    """la grande ouverture de la forge, faite à la main : deux troncs tordus, un linteau qui ploie, des pierres de toutes les tailles, un seuil usé"""
    import objets as O; pe, ma, dr = F.peint, F.main, getattr(F, 'dedansobj', None); F.peint = F.main = True; r = F.r; fer = O.nu(F, 'fer', .7, .9)
    with F.dans(F.face('a', w, d)):
        for s, x in ((-1, x0), (1, x1)):
            z = -.12
            while z < zt-.1:          # les pierres du bord : chacune avance ou recule, aucune n'est d'aplomb
                h = r.uniform(.17, .38); l = r.uniform(.24, .56); e = r.uniform(.03, .17); F.bloc((x+s*(l/2-e), .16+r.uniform(-.03, .03), z+h/2), (l, r.uniform(.56, .66), h-.012), 'Pierre peinte', .05, (r.uniform(-.03, .03), r.uniform(-.05, .05), r.uniform(-.05, .05)), ton=O.nu(F, 'pierre', .66, 1.08)); z += h
            O.poutre_tordue(F, (x-s*.12, -.12, -.1), (x-s*r.uniform(-.02, .1), -.1, zt+.05), r.uniform(.27, .33), .27, 'brun', 2.0); O.poutre_tordue(F, (x-s*.1, .42, -.05), (x-s*r.uniform(-.02, .08), .42, zt+.05), .24, .2, 'brun', 1.8)
            for y in (-.12, .42): O.poutre_tordue(F, (x-s*.1, y, zt-r.uniform(.75, .95)), (x-s*r.uniform(.75, 1.0), y, zt-.02), .17, .16, 'brun', 1.6, 7, False)
        for y, e in ((-.13, .34), (.43, .28)): O.poutre_tordue(F, (x0-.55, y, zt+.12), (x1+.5, y, zt+.04), e, .26, 'brun', 2.2)
        n = 13; [F.bloc((x0+(i+.5)*(x1-x0)/n, .15, zt+.1+r.uniform(-.03, .05)), ((x1-x0)/n+.03, .5, .2), 'Bois peint', .03, (0, r.uniform(-.03, .03), 0), ton=O.nu(F, 'brun', .6, .9)) for i in range(n)]
        x = x0-.1
        while x < x1+.1: l = r.uniform(.4, .85); F.bloc((x+l/2, .06, -.035+r.uniform(-.012, .012)), (l-.015, r.uniform(.62, .85), .11), 'Pierre peinte', .04, (0, 0, r.uniform(-.05, .05)), ton=O.nu(F, 'pierre', .62, .95)); x += l
        [O.fer(F, 1.3) for _ in ()]
        for x_, k in ((-.6, 1.7), (-1.0, 1.35), (-.2, 1.4)):
            with F.dans(T((x_, -.31, zt+.1)) @ R(math.pi/2, 4, 'X') @ R(r.uniform(-.2, .2), 4, 'Z')): O.fer(F, k)
    F.peint, F.main = pe, ma
def forge(b):
    F = maison(b, bas='Pierre', colomb=False, toit='tuile', H=3.1, porte=None, fen=[], pente=.52, cotes_fen=False, chem=2, sol='Terre battue', ouv=[(-.6, -.1, 4.8, 2.75)]); w, d = b['w'], b['d']; g = -b['bas']
    entree_forge(F, w, d)
    with F.dans(F.face('a', w, d)):
        tonneau(F, 2.7, -.6, g); [F.poutre((-3.75+i*.18, -.5, g), (-3.65+i*.14, -.12, g+1.5), .06, .06, 'Metal' if i % 2 else 'Bois', .01) for i in range(4)]
    return F
def couture(b):
    F = maison(b, etage=True, volets='Volet rouge', porte=1.3, chem=-2, fen=[-1.4], lum=()); enseigne(F, b, -.1, 2.15, 'aiguille'); return F
def potier(b):
    F = maison(b, bas='Pierre', toit='tuile', H=3.25, porte=-1.4, chem=None, volets='Volet vert', fen=[1.4], pente=.52); enseigne(F, b, 2.9, 1.98, 'pot'); g = -b['bas']
    F.tour([(1.35, -1.2), (1.45, .6), (1.3, 1.8), (.75, 2.9), (.42, 3.6), (.5, 4.3)], 12, 'Tuile', (b['w']*.18, b['d']/2+1.95, .2), ton=[F.ton(.72, 1) for _ in range(62)])
    with F.dans(F.face('a', b['w'], b['d'])):
        for i, x in enumerate((.35, .95, 1.6, 2.25)): k = .8+.25*(i % 2); F.tour([(.14*k, 0), (.27*k, .22*k), (.25*k, .42*k), (.13*k, .56*k), (.18*k, .64*k)], 9, 'Tuile', (x, -.4-F.r.random()*.25, g), ton=F.ton(.8, 1.15))
    return F
def herboristerie(b):
    F = maison(b, etage=True, porte=1.7, volets='Volet vert', chem=-2.6, fen=[-2.7, -.6], lum=()); enseigne(F, b, .4, 2.15, 'feuille'); g = -b['bas']
    with F.dans(F.face('a', b['w'], b['ds'])):
        F.poutre((-3.6, -.35, 2.05), (0, -.35, 2.05), .07, .07)
        for i in range(8): x = -3.4+i*.45; F.boule((x, -.35, 1.78), (.12, .12, .24), ['Lavande', 'Feuillage', 'Chaume'][i % 3], 1, .2)
        for x in (-3.2, -1.65, .15): F.tour([(.2, 0), (.28, .4)], 8, 'Tuile', (x, -.75, g)); F.boule((x, -.75, g+.55), (.32, .32, .28), ['Feuillage', 'Lavande', 'Feuillage'][int(x+4) % 3], 2, .25)
    return F
def ecole(b):
    F = maison(b, bas='Pierre', H=3, porte=0, chem=4, volets='Volet vert', fen=[-3.9, -2, 2, 3.9], toit='chaume', pente=.55); z = b['top']+b['rise']
    [F.poutre((x, 0, z-.2), (x, 0, z+1.9), .16, .16) for x in (-.5, .5)]; F.boule((0, 0, z+1.25), (.26, .26, .3), 'Metal', 2); F.ecailles(-.85, .85, 1.3, z+1.75, .7, 'Bois clair', o=.15, tx=.42, ty=.4)
    with F.dans(F.face('a', b['w'], b['d'])): banc(F, -2.9, -.55, -b['bas']); banc(F, 2.9, -.55, -b['bas'])
    return F
def odette(b):
    F = maison(b, porte=-1.5, volets='Volet rouge', chem=2, fen=[1.3], lum=(0,), sol='Pierre', jard=0); g = -b['bas']
    with F.dans(F.face('a', b['w'], b['d'])):
        F.bloc((-1.5, -.22, 2.62), (1.8, .1, .2), 'Pierre', .02, ton=1.1); banc(F, 1.4, -.5, g, 1.5)
        def chat(x, y, z, k, c):    # deux de ses sept chats
            F.boule((x, y, z+.19), (.15, .24, .17), 'Tissu', 2, ton=c); F.boule((x, y-.2, z+.36), .12, 'Tissu', 2, ton=c); [F.bloc((x+q*.07, y-.2, z+.49), (.06, .04, .09), 'Tissu', .01, ton=c, haut=(.2, 1)) for q in (-1, 1)]; F.poutre((x, y+.22, z+.1), (x+k*.18, y+.3, z+.42), .05, .05, 'Tissu', .02, ton=c)
        chat(1.7, -.5, g+.5, 1, (.55, .55, .58)); chat(-.25, -.95, g, -1, (.95, .6, .3))
        for i in range(3): F.tour([(.12, 0), (.17, .07)], 8, 'Tuile', (-.3+i*.33, -.45, g))
    return F
def tim(b):
    F = maison(b, porte=1.2, volets='Volet bleu', chem=-1.6, fen=[-1.2]); g = -b['bas']
    with F.dans(F.face('a', b['w'], b['d'])):
        [F.poutre((x, -.75, g), (x, -.12, 3), .07, .07) for x in (-2.75, -2.3)]; [F.poutre((-2.8, -.75+.63*k, g+(3-g)*k), (-2.25, -.75+.63*k, g+(3-g)*k), .06, .06) for k in (.12, .27, .42, .57, .72, .87)]
        F.poutre((2.6, -.3, g), (2.7, -.12, 1.7), .05, .05); F.boule((2.6, -.3, g+.12), (.2, .2, .14), 'Metal', 1, .3)
    return F
def basile(b):
    F = maison(b, porte=-1.3, volets='Volet vert', chem=2.1, fen=[1.2]); g = -b['bas']
    with F.dans(F.face('a', b['w'], b['d'])): caisse(F, 2.5, -.5, g, .7, 'Tuile'); caisse(F, 3.28, -.6, g, .6, 'Feuillage'); F.poutre((.2, -.35, g), (.1, -.12, 1.6), .06, .06); F.bloc((.2, -.35, g+.15), (.3, .06, .35), 'Metal', .02)
    return F
def bastien(b):
    F = maison(b, porte=1.4, volets='Volet rouge', chem=-2, fen=[-1.2]); 
    with F.dans(F.face('a', b['w'], b['d'])): roue(F, -2.7, -.28, -b['bas']+.62, .62)
    return F
def roue(F, x, y, z, r):
    n = 12
    for i in range(n): a, c = i/n*math.tau, (i+1)/n*math.tau; F.poutre((x+math.cos(a)*r, y, z+math.sin(a)*r), (x+math.cos(c)*r, y, z+math.sin(c)*r), .11, .1, 'Bois')
    for i in range(4): a = i/4*math.pi; F.poutre((x-math.cos(a)*r, y, z-math.sin(a)*r), (x+math.cos(a)*r, y, z+math.sin(a)*r), .07, .06, 'Bois clair')
    F.rond((x, y-.12, z), (x, y+.12, z), .11, mat='Metal')
def barde(b):
    F = maison(b, porte=1.4, volets='Volet bleu', chem=-2.1, fen=[-1.4], lum=(0,)); g = -b['bas']
    with F.dans(F.face('a', b['w'], b['d'])):
        banc(F, -1.3, -.5, g, 1.7)
        with F.dans(T((.15, -.16, 1.55)) @ R(.25, 4, 'Y')): F.boule((0, 0, 0), (.26, .1, .34), 'Bois clair', 2, ton=1.1); F.bloc((0, -.04, .58), (.09, .05, .6), 'Bois', .015); F.bloc((0, 0, .92), (.14, .12, .16), 'Bois', .02); F.boule((0, -.09, .03), (.08, .02, .08), 'Vitre', 1)
    return F
def vitrail(F, x, y, z, l, h):
    """une fenêtre d'église de village : de petits carreaux de verre pâle dans leurs plombs, et une poignée de couleurs"""
    C = ('bleu', 'rouge', 'or', 'bleu', 'vert', 'violet'); nx, nz = 3, max(4, round(h/.36))
    for i in range(nx):
        for j in range(nz): c = C[(i*2+j) % 5] if (i == 1 and j in (2, nz-2)) or (i*5+j*3+int(x*7)) % 11 == 0 else 'clair'; F.bloc((x-l/2+(i+.5)*l/nx, y, z+(j+.5)*h/nz), (l/nx-.014, .022, h/nz-.014), 'Vitrail '+c, .001, ton=F.ton(.8, 1.15))
    [F.bloc((x-l/2+i*l/nx, y, z+h/2), (.022, .045, h), 'Metal', .001) for i in range(nx+1)]; [F.bloc((x, y, z+j*h/nz), (l, .038, .022), 'Metal', .001) for j in range(nz+1)]
def rosace(F, x, z, r):
    F.rond((x, .06, z), (x, -.007, z), r*.98, n=20, mat='Creux'); n = 10; P = lambda a, q, y=-.03: (x+math.cos(a)*q, y, z+math.sin(a)*q)
    for i in range(n):
        a, d = (i+.5)/n*math.tau, math.pi/n*.82; F.ajoute([P(a-d*.5, r*.34), P(a-d, r*.72), P(a-d*.55, r*.93), P(a+d*.55, r*.93), P(a+d, r*.72), P(a+d*.5, r*.34)], [list(range(6))], 'Vitrail '+('bleu', 'rouge')[i % 2], F.ton(.85, 1.15)); F.poutre(P(a+math.pi/n, r*.28, -.05), P(a+math.pi/n, r*.98, -.05), .07, .09, 'Pierre', .012)
    F.ajoute([P(i/12*math.tau, r*.24, -.032) for i in range(12)], [list(range(12))], 'Vitrail or', 1.1); [F.bloc(P(a, r*.29, -.05), (.17, .1, .08), 'Pierre', .015, (0, math.pi/2-a, 0)) for a in [i/9*math.tau for i in range(9)]]; [F.bloc(P(a, r*1.1, -.07), (r*.52, .26, .24), 'Pierre', .04, (0, math.pi/2-a, 0), ton=F.ton(.9, 1.12)) for a in [i/14*math.tau for i in range(14)]]
def eglise(b):
    w, d = b['w'], b['d']; F = Forme(b['nom']); G = F.G = Forme(b['nom']+' - toit'); facades.poser(b, F, G); I = F.I = Forme(b['nom']+' - interieur'); nef = d-5.4; yc = (d-nef)/2; H = 4.8; rise = 4.5; gris = (.9, .9, .92); ep = .4
    [F.bloc((x, y, z), (l, e, hh), 'Pierre', .06, ton=.78) for x, y, z, l, e, hh in ((w/2-.35, 0, -1.92, 1.0, d+.3, 3.6), (-w/2+.35, 0, -1.2, 1.0, d+.3, 2.16), (0, d/2-.35, -1.92, w-1, .9, 3.56), (0, -d/2+.35, -1.92, w-1, .9, 3.56))]; F.bloc((0, -d/2+3.1, -.62), (w-1.3, 5.2, .98), 'Pierre', .06, ton=.78); fx = [-nef/2+(i+.5)*nef/4 for i in range(4)]; O = {c:[(x, 1.65, .85, 2.25) for x in fx] for c in 'av'}; O['g'] = [(0, -.2, 2.2, 3.3)]; N = T((0, yc, 0)) @ R(math.pi/2, 4, 'Z')
    F.pierres(w+.34, d+.34, -2.6 if b['bas'] > .5 else -1.2, -.16, cotes='avgd', gros=.62)
    with F.dans(N):         # la nef : le faîte court vers le fond
        F.murs(nef, w, -.14, H, 'Torchis', O, rise, ep, gris); F.pierres(nef, w, .5, H-.25, cotes='avgd', plein=.86, trous=O); F.pierres(nef, w, -.6, .5, cotes='avgd', plein=.75, trous=O)
        for c in 'av':
            with F.dans(F.face(c, nef, w)):
                for x in fx:
                    vitrail(F, x, .15, 1.66, .85, 2.25)
                    for q in (-1, 1): F.bloc((x+q*.52, -.03, 2.6), (.22, .26, 2), 'Pierre', .04)
                    for k in range(5): a = k/4*math.pi; F.bloc((x+math.cos(a)*.52, -.03, 3.52+math.sin(a)*.42), (.3, .28, .26), 'Pierre', .04, (0, math.pi/2-a, 0))
                    F.bloc((x, -.12, 1.55), (1.3, .34, .16), 'Pierre', .03)
                for i in range(5): x = max(-nef/2+.35, min(nef/2-.35, -nef/2+i*nef/4)); F.bloc((x, -.35, 1.3), (.7, .8, 3.4), 'Pierre', .06, haut=(.9, .45), ton=F.ton(.82, 1)); F.bloc((x, -.42, .2), (.86, 1.0, .5), 'Pierre', .06, ton=.9); F.bloc((x, -.16, 3.45), (.6, .5, 1.2), 'Pierre', .06, haut=(.85, .5), ton=F.ton(.85, 1.05)); F.tour([(.2, 0), (.24, .12), (.03, .75)], 4, 'Pierre', (x, -.18, 4.02), ang=math.pi/4, ton=.95)
    G.T = N.copy(); G.ecailles(-nef/2-.1, nef/2+.45, w, H, rise, 'Tuile', tx=.55, ty=.6); G.T = Matrix.Identity(4)
    fait = I.peint = 'eglise' in SALLES
    with I.dans(N):
        if not fait: dallage(I, nef-2*ep, w-2*ep, 'Pierre')
        for x in [] if fait else [-nef/2+ep+.3+k*(nef-2*ep-.6)/4 for k in range(5)]:
            I.poutre((x, -w/2+ep, H), (x, w/2-ep, H), .24, .28); I.poutre((x, 0, H), (x, 0, H+rise-.4), .165, .165); [I.poutre((x, y*(w/2-ep), H+.1), (x, 0, H+rise-.3), .18, .2) for y in (-1, 1)]; [I.poutre((x, y*(w/2-ep), H-1.1), (x, y*(w/2-ep-1.1), H-.05), .16, .16) for y in (-1, 1)]
    ty, t = -d/2+2.75, 5.3; HT = 11.6; O = {c:[(0, 8.65, 1.5, 2)]+([(0, 5.4, .55, .9)] if c in 'gd' else []) for c in 'avgd'}; O['a'].append((0, -.1, 1.6, 2.72)); O['v'].append((0, -.2, 2.2, 3.3))
    with F.dans(T((0, ty, 0))):
        F.murs(t, t, -.14, HT, 'Torchis', O, 0, .5, gris); F.pierres(t, t, 0, HT-.3, plein=.86, gros=.62, trous=O); F.bloc((0, -t/2-.05, 8), (t+.3, .25, .25), 'Pierre', .05); F.bloc((0, t/2+.05, 8), (t+.3, .25, .25), 'Pierre', .05); [F.bloc((q*(t/2+.05), 0, 8), (.25, t, .25), 'Pierre', .05) for q in (-1, 1)]
        for c in 'avgd':
            with F.dans(F.face(c, t, t)):
                [F.bloc((q*.86, -.02, 9.6), (.24, .3, 2.1), 'Pierre', .04) for q in (-1, 1)]; F.bloc((0, -.04, 10.78), (2.2, .34, .28), 'Pierre', .04); F.bloc((0, -.08, 8.55), (2.1, .34, .18), 'Pierre', .04)
                if c in 'gd': F.fenetre(0, 5.4, .55, .9, None, ep=.5)
        with F.dans(F.face('a', t, t)):
            F.porte(0, 0, 1.6, 2.6, 'Bois', bas=b['bas'], ep=.5); rosace(F, 0, 4.75, .98)
            for k, (y, e) in enumerate(((-.12, 1.02), (-.3, 1.26), (-.48, 1.5))):       # le portail : trois arcs de pierre emboîtés sur leurs colonnettes
                for q in (-1, 1): F.rond((q*e, y, .12), (q*e, y, 2.35), .085, n=9, mat='Pierre', ton=1.05); F.bloc((q*e, y, .06), (.24, .2, .22), 'Pierre', .03); F.tour([(.09, 0), (.14, .16), (.15, .2)], 8, 'Pierre', (q*e, y, 2.35), ton=1.08)
                m = 9; [F.bloc((math.cos(a)*e, y, 2.6+math.sin(a)*(e*.78)), (e*math.pi/m*.98, .2, .2), 'Pierre', .035, (0, math.pi/2-a, 0), ton=F.ton(.88, 1.12)) for a in [(i+.5)/m*math.pi for i in range(m)]]
            for i in range(3): F.bloc((0, -.95-.42*i, -b['bas']+.42-.17*i-.55), (4.4+.5*i, .5, 1.1), 'Pierre', .05, ton=F.ton(.86, 1.05))
            [F.bloc((-t/2+.35+i*(t-.7)/9, -.1, HT-.42), (.2, .3, .24), 'Pierre', .04) for i in range(10)]
    with I.dans(T((0, ty, 0))):
        ti = t-1; None if fait else dallage(I, ti, ti, 'Pierre')
        for z in () if fait else (4.75, 8.3):           # deux planchers, une trappe et une échelle à chaque fois
            for i in range(12): y = -ti/2+(i+.5)*ti/12; a = -ti/2+(1.15 if y > ti/2-1.3 else 0); I.bloc(((a+ti/2)/2, y, z-.05), (ti/2-a, ti/12-.01, .1), 'Bois clair', .001, ton=I.ton(.6, .85))
            [I.poutre((-ti/2, y, z-.2), (ti/2, y, z-.2), .18, .2) for y in (-1.5, 0)]; z0 = 0 if z < 5 else 4.75
            for q in (-.28, .28): I.poutre((-ti/2+.55+q, ti/2-1.15, z0), (-ti/2+.55+q, ti/2-.35, z+.95), .08, .08)
            m = int((z+.8-z0)/.3); [I.poutre((-ti/2+.25, ti/2-1.15+.8*k/m, z0+.3*k), (-ti/2+.85, ti/2-1.15+.8*k/m, z0+.3*k), .05, .05, 'Bois clair') for k in range(1, m)]
        for x, k in () if fait else ((-1.15, .8), (.0, 1.15), (1.15, .62)):     # les trois cloches d'Anselme
            I.tour([(.52*k, 0), (.44*k, .12*k), (.33*k, .5*k), (.26*k, .72*k), (.1*k, .84*k)], 14, 'Metal', (x, -.4, 10.35-.84*k), lisse=True, ton=1.3); I.poutre((x, -.4, 10.3), (x, -.4, 10.75), .09, .09, 'Metal')
        None if fait else I.poutre((-ti/2, -.4, 10.75), (ti/2, -.4, 10.75), .26, .28)
    with G.dans(T((0, ty, 0))):
        for a in range(4):
            with G.dans(R(a*math.pi/2, 4, 'Z')):   # la flèche à quatre pans
                r = t/2+.4; h = 6.4; n = 12; L = math.hypot(r, h); an = math.atan2(h, r); G.ajoute([(-r, -r, HT), (r, -r, HT), (0, 0, HT+h), (0, 0, HT)], [[0, 1, 2], [0, 2, 3], [1, 3, 2], [0, 3, 1]], 'Bois', .6)
                for k in range(n):
                    q = (k+.4)/n; l = 2*r*(1-k/n); m = max(1, round(l/.5))
                    for i in range(m): G.plaque(T((-l/2+(i+.5)*l/m, -r*(1-q)-.05, HT+h*q+.06)) @ R(an-.08, 4, 'X'), l/m*.97, L/n*1.2, .08, 'Bois clair', G.ton(.5, .82))
        G.poutre((0, 0, HT+6.2), (0, 0, HT+7.6), .07, .07, 'Metal', .01); G.boule((.1, 0, HT+7.65), (.3, .05, .16), 'Metal', 1); G.bloc((-.28, 0, HT+7.82), (.26, .05, .32), 'Metal', .01, (0, -.5, 0)); G.bloc((.34, 0, HT+7.85), (.14, .05, .2), 'Metal', .02)
    return F
def citerne(b):
    F = Forme(b['nom']); facades.poser(b, F); r = 2.35; F.tour([(r+.1, -2), (r+.05, .2), (r, 2)], 16, 'Pierre', ton=.8)
    for k in range(6):
        n = 15
        for i in range(n):
            if F.r.random() < .8: a = (i+(k % 2)*.5)/n*math.tau; F.bloc((math.cos(a)*r, math.sin(a)*r, .1+k*.34), (.22, .9, .3), 'Pierre', .05, (0, 0, a), ton=F.ton(.78, 1.12))
    F.cone((0, 0, 2.05), 2.95, 2.2, 'Bois clair', ty=.55); F.poutre((0, -2.2, 1), (0, -3.1, .9), .2, .2, 'Bois clair'); F.bloc((0, -3.0, -.1), (.9, .9, .6), 'Pierre', .06); F.bloc((0, -3.0, .16), (.65, .65, .12), 'Eau', .02)
    if 'citerne' in SALLES: F.I = Forme(b['nom']+' - interieur'); F.I.peint = True; b.update(wi=4, di=4, H=2, cc=None)
    return F

def sage(b):
    w = b['w']; x, y, r = -w/2-1.75, 1.6, 2.05; F = maison(b, bas='Pierre', porte=1.2, volets='Volet bleu', chem=2.4, fen=[-1.3], lum=(0,), pente=.56, sans='g', bord_g=.005, ouvd={'g':[(-1.6, -.1, 1.0, 2.25)]}, ouvh={'gH':[(-1.6, 2.86, 1.0, 1.86), (1.3, 3.72, 1.0, 1.15)]}); H = 7.2; n = 16; L = 2*(r+.05)*math.tan(math.pi/n); I, G = F.I, F.G
    with F.dans(F.face('g', w, b['d'])): F.fenetre(1.3, 3.72, 1.0, 1.15, None)          # la fenêtre du bureau, sous le toit
    F.tour([(r+.3, -2.8), (r+.15, -.12)], n, 'Pierre', (x, y, 0), ton=.8, ang=math.pi/n); fen = {}
    for i in range(n):              # la tour : seize pans creux ; ceux qui sont dans la maison n'existent pas
        a = i/n*math.tau; cx = x+math.sin(a)*r
        t = [(0, 5.5, .6, 1.0)] if i in (3, 7, 10, 13) or i == 12 else []; t = [(0, -.11, 1.02, 2.31), (0, 2.86, 1.02, 1.86)] if i == 4 else [(0, 5.5, .6, 1.0)] if i % 3 == 1 else [(0, 2.3, .5, .9)] if i == 11 else []
        with F.dans(T((x, y, 0)) @ R(a, 4, 'Z') @ T((0, -r, 0))):
            F.paroi(L+.03, -.14, H, 'Pierre', t, .32, .86); [F.fenetre(0, q[1], q[2], q[3], None, lum=q[1] > 5, ep=.32) for q in t if q[1] > 0 and i != 4]
            facades.moellons(F, -L/2-.03, L/2+.03, 6.0 if i in (3, 4, 5) else -.1, H-.25, [(q[0]-q[2]/2-.12, q[0]+q[2]/2+.12, q[1]-.14, q[1]+q[3]+.13) for q in t], k_=.9)
            F.bloc((0, .02, H-.15), (L+.1, .5, .26), 'Pierre', .04, ton=.95)
            if i == 13: F.rond((0, .1, 6.35), (0, -1.1, 6.9), .1, .15, 9, 'Metal'); F.rond((0, -1.0, 6.85), (0, -1.15, 6.92), .19, n=9, mat='Tuile')
    G.cone((x, y, H), r+.75, 4, 'Bois clair', ty=.6); ri = r-.32; I.tour([(ri, -.12), (ri, 0)], n, 'Pierre', (x, y, 0), ton=.85, ang=math.pi/n); Z = 4.75; N = 25; a0 = 1.9
    for k in range(N):               # l'escalier en colimaçon
        a = a0+k/N*math.tau*1.22; z = (k+1)*Z/N
        with I.dans(T((x, y, 0)) @ R(a, 4, 'Z')): I.bloc((ri*.58, 0, z-.056), (ri*.84, .52, .1), 'Bois clair', .02, ton=I.ton(.65, .9))
    I.poutre((x, y, 0), (x, y, Z+1), .24, .24)
    for i in range(n):
        a = i/n*math.tau; fin = (a0+1.22*math.tau-a) % math.tau
        if fin < 1.75: continue
        o = math.pi/n-.003; q = ri/math.cos(math.pi/n)-.01; k = [(x+math.cos(a+u)*r_, y+math.sin(a+u)*r_, z) for z in (Z-.1, Z) for r_, u in ((.16, -o), (q, -o), (q, o), (.16, o))]; I.ajoute(k, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'Bois clair', I.ton(.62, .85))
    return F
def alchimiste(b):
    F = Forme(b['nom']); G = F.G = Forme(b['nom']+' - toit'); facades.poser(b, F, G); I = F.I = Forme(b['nom']+' - interieur'); I.peint = 'alchimiste' in SALLES; n = 8; a0 = math.pi/8; ap = 5.42; cote = 2*ap*math.tan(math.pi/8)
    F.tour([(6.12, -2.6), (5.97, -.12)], n, 'Pierre', ang=a0, ton=.8)
    for i in range(n):
        with F.dans(R(i/n*math.tau, 4, 'Z') @ T((0, -5.64, 0)) @ R(-.045, 4, 'X')): facades.moellons(F, -2.38, 2.38, -2.4, -.14, k_=1.25)
    for i in range(n):
        with F.dans(R(i/n*math.tau, 4, 'Z') @ T((0, -ap, 0)) @ R(-.07, 4, 'X')):
            t = [(0, -.1, 1.15, 2.32)] if i == 0 else [(0, 1.27, .95, .95)] if i % 2 else []
            F.paroi(cote+.24, -.12, 3.05, 'Torchis', t, .26); F.pierres(cote+.1, 0, -.5, .5, cotes='a', plein=.8, trous={'a':t})
            F.poutre((-cote/2-.02, 0, .3), (-cote/2-.12, 0, 3.05), .28, .26); F.poutre((-cote/2, -.02, 2.92), (cote/2, -.02, 2.92), .22, .2)
            if i == 0: F.porte(0, 0, mat='Volet bleu', bas=b['bas'], ep=.26)
            elif i % 2: F.rond((0, .16, 1.75), (0, .1, 1.75), .56, n=14, mat='Vitre'); [F.bloc((math.cos(u)*.6, y, 1.75+math.sin(u)*.6), (.4, .16, .2), 'Bois', .03, (0, math.pi/2-u, 0)) for u in [k/10*math.tau for k in range(10)] for y in (-.05, .28)]; F.poutre((0, .1, 1.2), (0, .1, 2.3), .06, .1, 'Bois'); F.poutre((-.5, .1, 1.75), (.5, .1, 1.75), .06, .1, 'Bois')
            else: F.poutre((-cote/2+.15, 0, .6), (cote/2-.15, 0, 2.8), .17, .17); F.poutre((cote/2-.15, .01, .6), (-cote/2+.15, .01, 2.8), .17, .17)
    G.cone((0, 0, 2.98), 6.85, 5.3, 'Bois clair', dx=.35, r1=1.35, ty=.6, creux=5.3 if I.peint else None)              # le chapeau, un peu de travers
    G.tour([(1.35, 0), (1.55, 1.3)], n, 'Torchis', (.35, 0, 8.23), ang=a0, dx=.12)
    for i in range(0, n, 2):
        with G.dans(T((.42, 0, 8.23)) @ R(i/n*math.tau, 4, 'Z') @ T((0, -1.36, 0))): G.fenetre(0, .35, .5, .6, None, lum=True, perce=False)
    G.cone((.48, 0, 9.48), 2.15, 3.1, 'Bois clair', dx=1.0, ty=.55); I.tour([(5.46, -.12), (5.46, -.012 if I.peint else 0)], n, 'Bois' if I.peint else 'Bois clair', ang=a0, ton=.75); None if I.peint else [I.poutre((-3.3, y, 2.86), (3.3, y, 2.86), .2, .2) for y in (-1.6, 0, 1.6)]
    p = [(-5.7, 1.0, -.6), (-6.1, 1.0, 4.8), (-5.5, .9, 7.2), (-6.3, .8, 9.7)]                 # la cheminée tordue
    for i in range(3):          # des rangs de briques et de pierres montés de travers, trois fois redressés
        A_, B_ = Vector(p[i]), Vector(p[i+1]); dv = B_-A_; M_ = dv.to_track_quat('Z', 'Y').to_matrix().to_4x4(); M_.translation = A_; r0 = .52-.07*i; F.rond(p[i], p[i+1], r0-.06, r0-.09, 9, 'Enduit', ton=facades.C['#6d5f4e']); z_ = 0; kk = 0
        with F.dans(M_):
            while z_ < dv.length+.05: hh = F.r.uniform(.13, .22); nn = round(math.tau*r0/.3); [F.bloc((math.cos(a_)*r0, math.sin(a_)*r0, z_+hh/2), (.16, math.tau*r0/nn*.97, hh*.94), 'Pierre peinte', .03, (F.j(.05), F.j(.05), a_), ton=facades.nu(F, F.r.choice(('#8a6a52', '#94604a', '#7a6450', '#a08468', '#83523f')), .78, 1.12)) for a_ in [(j_+.5*(kk % 2))/nn*math.tau for j_ in range(nn)]]; z_ += hh; kk += 1
    F.tour([(.3, 0), (.62, .35)], 9, 'Metal', (-6.3, .8, 9.7)); g = -b['bas']
    for i, (x, m) in enumerate(((2.3, 'Volet vert'), (2.95, 'Lavande'), (-2.4, 'Volet rouge'))): F.tour([(.22, -.2), (.3, .18), (.24, .36), (.09, .5), (.09, .78), (.14, .82)], 9, m, (x, -5.5-.2*(i % 2), g), ton=1.05)
    tonneau(F, -4.4, -4.9, g); return F
def pisteur(b):
    F = Forme(b['nom']); G = F.G = Forme(b['nom']+' - toit'); facades.poser(b, F, G); I = F.I = Forme(b['nom']+' - interieur'); I.peint = 'pisteur' in SALLES; w, d = b['w']-.5, b['d']-1.4; y0 = .6; H = 2.8; rise = d*.62; z0 = .35; px = -1.2; O = {'a':[(px, z0-.1, 1.15, 2.3), (1.4, z0+.95, .85, .9)]}
    for x in (-1, 0, 1):
        for y in (-1, 1): F.bloc((x*(w/2-.3), y0+y*(d/2-.3), -.8), (.75, .75, 2.2), 'Pierre', .08, haut=(.85, .85))
    nr = 9; r = H/nr/2*1.04
    for k in range(nr):
        z = z0+(k+.5)*H/nr
        for y in (-1, 1):
            xs = [-w/2-.35]; t = [q for q in O['a'] if y < 0 and q[1]-r*.6 < z < q[1]+q[3]+r*.6]
            for q in t: xs += [q[0]-q[2]/2-.012, q[0]+q[2]/2+.012]
            xs.append(w/2+.35); [F.rond((xs[i], y0+y*d/2, z), (xs[i+1], y0+y*d/2, z), r, n=8, mat='Bois clair', ton=F.ton(.62, .9)) for i in range(0, len(xs), 2)]
        for x in (-1, 1): F.rond((x*w/2, y0-d/2-.35, z+r*.9), (x*w/2, y0+d/2+.35, z+r*.9), r, n=8, mat='Bois clair', ton=F.ton(.62, .9))
    with F.dans(T((0, y0, 0))): F.murs(w+.02, d+.02, z0-.12, z0+H, 'Bois clair', O, rise, .2, .72)
    for c in 'gd':
        with F.dans(F.face(c, w, d, y0)): planches(F, d, z0+H, z0+H+.05, pignon=rise-.1); F.fenetre(0, z0+H+.5, .6, .7, None, perce=False)
    with F.dans(F.face('a', w, d, y0)): F.porte(px, z0, mat='Bois', marches=False, ep=.2); F.fenetre(1.4, z0+.95, .85, .9, 'Volet vert', lum=True, ep=.2)
    F.bloc((0, y0-d/2-1.15, z0-.1), (w+.5, 2.0, .16), 'Bois clair', .02, ton=.75)                # l'auvent et sa terrasse
    for x in (-1, .15, 1): F.poutre((x*w/2, y0-d/2-1.95, -1), (x*w/2, y0-d/2-1.95, 2.75), .2, .2)
    F.poutre((-w/2-.1, y0-d/2-1.95, 2.75), (w/2+.1, y0-d/2-1.95, 2.75), .2, .184); F.poutre((.15*w/2, y0-d/2-1.95, 1.25), (w/2, y0-d/2-1.95, 1.25), .1, .1)
    for i in range(4): F.bloc((px, y0-d/2-2.35-.3*i, z0-.3-.2*i-.4), (1.6+.04*i, .36, .96), 'Bois', .02)
    a, c = y0-d/2-2.25, y0-d/2+.15; G.ajoute([(x, y, z+q) for q in (0, .12) for x, y, z in ((-w/2-.4, a, 2.8), (w/2+.4, a, 2.8), (w/2+.4, c, 3.6), (-w/2-.4, c, 3.6))], [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 3, 7, 4]], 'Bois clair', .7)
    G.ecailles(-w/2-.55, w/2+.55, d, z0+H, rise, 'Bois clair', y0=y0, tx=.36, ty=.62); G.cheminee(w/2-.55, y0+.1, z0+H+rise*.7, z0+H+rise+1)
    for q in (-1, 1): F.poutre((px, y0-d/2-2.0, 2.95), (px+q*.55, y0-d/2-2.15, 3.5), .07, .07, 'Tissu'); F.poutre((px+q*.3, y0-d/2-2.1, 3.22), (px+q*.28, y0-d/2-2.2, 3.6), .05, .05, 'Tissu')
    for i in range(9): F.rond((w/2+.75, y0-1+(i % 3)*.34+(i//3)*.17, -.15+(i//3)*.28), (w/2+1.65, y0-1+(i % 3)*.34+(i//3)*.17, -.15+(i//3)*.28), .16, n=7, mat='Bois clair')
    F.rond((-w/2-1.7, y0+.6, 1.2), (-w/2-1.55, y0+.6, 1.2), .7, n=16, mat='Ble', ton=.95); F.rond((-w/2-1.72, y0+.6, 1.2), (-w/2-1.7, y0+.6, 1.2), .28, n=12, mat='Volet rouge'); [F.poutre((-w/2-1.55, y0+.6+q*.55, -.5), (-w/2-1.55, y0+.6+q*.3, 1.9), .09, .09) for q in (-1, 1)]
    with I.dans(T((0, 0, z0))):
        if 'pisteur' not in SALLES: dallage(I, w-.4, d-.4, 'Bois clair', y0); foyer(I, w/2-.2-.42, y0+.1, 1, H+.5, 1.4); I.bloc((w/2-.55, y0+.1, H+rise*.4), (.7, .8, rise*.8+.6), 'Pierre', .04, ton=.88)
        for x in () if 'pisteur' in SALLES else (-w/2+.3, -w/6, w/6): I.poutre((x, y0-d/2+.2, H), (x, y0+d/2-.2, H), .2, .22); [I.poutre((x, y0+y*(d/2-.2), H+.1), (x, y0, H+rise-.25), .14, .16) for y in (-1, 1)]
    return F
def bois(b):
    F = Forme(b['nom']); facades.poser(b, F); w, d = b['w']-2.6, b['d']
    with F.dans(T((-1.2, 0, 0))):
        halle(F, w, d, 2.6, 2.6, 'bardeau', 3)
        if 'bois' in SALLES: F.I = Forme(b['nom']+' - interieur'); F.I.peint = True; b.update(wi=w-.3, di=d-.3, H=2.6, rise=2.6, cc=None); return F
        for k in range(5):
            for i in range(11-(k % 2)):
                for y in (-1.5, 1.0): F.rond((-w/2+.7+i*.5+(k % 2)*.25, y-1.0, .25+k*.42), (-w/2+.7+i*.5+(k % 2)*.25, y+1.0, .25+k*.42), .235, n=7, mat='Bois clair', ton=F.ton(.65, 1.05))
    F.boule((w/2+1.1, .3, .3), (1.7, 1.7, 1.75), 'Terre', 2, .06, ton=.6, lisse=False); F.tour([(.3, 0), (.25, .5)], 7, 'Terre', (w/2+1.1, .3, 1.9), ton=.4)
    with F.dans(T((-1.2, -d/2-.9, 0))): F.tour([(.42, -.4), (.4, .55)], 9, 'Bois clair', ton=.8); F.poutre((-.1, 0, .5), (.45, -.1, 1.15), .06, .06); F.bloc((-.08, .02, .62), (.34, .06, .22), 'Metal', .02, (0, .6, 0))
    return F
def moulin(b):
    F = maison(b, bas='Pierre', haut='Bois', etage=True, H=3.1, H2=2.7, saillie=0, toit='chaume', porte=-1, chem=-4, volets='Volet vert', fen=[-3.6, 1.6, 3.8], colomb=False, pente=.55, jard=0); w, d = b['w'], b['d']
    for c in 'avgd':
        with F.dans(F.face(c, w, d)): planches(F, w if c in 'av' else d, 3.05, b['top'], trous=[(x, .95) for x in ([-4.4, -2.2, 0, 2.2, 4.4] if c in 'av' else [-d*.26, d*.26])], pignon=0 if c in 'av' else b['rise']-.25)
    r = 2.75; y = d/2+1.15; z = b['roue']          # la grande roue
    for q in (-.6, .6):
        for i in range(16): a, c = i/16*math.tau, (i+1)/16*math.tau; F.poutre((math.cos(a)*r, y+q, z+math.sin(a)*r), (math.cos(c)*r, y+q, z+math.sin(c)*r), .24, .1, 'Bois')
        for i in range(4): a = i/4*math.pi+.2; F.poutre((-math.cos(a)*r, y+q, z-math.sin(a)*r), (math.cos(a)*r, y+q, z+math.sin(a)*r), .16, .12, 'Bois clair', ton=.75)
    for i in range(16):
        a = i/16*math.tau
        with F.dans(T((0, y, z)) @ R(-a, 4, 'Y')): F.bloc((r-.05, 0, 0), (.75, 1.3, .08), 'Bois clair', .02, ton=F.ton(.6, .9))
    F.rond((0, d/2-.3, z), (0, y+1.1, z), .2, n=8, mat='Bois'); F.bloc((0, y+1.25, z-1.4), (.9, .5, 3), 'Pierre', .06)
    with F.dans(F.face('a', w, d)): [F.bloc((3.9+F.j(.2), -.5, -b['bas']+.22+i*.34), (.8, .55, .38), 'Tissu', .12, (0, 0, F.j(.2)), ton=F.ton(.9, 1.1)) for i in range(3)]; F.bloc((2.9, -.55, -b['bas']+.22), (.8, .55, .38), 'Tissu', .12)
    return F
def scierie(b):
    F = Forme(b['nom']); facades.poser(b, F); w, d = b['w'], b['d']; F.bloc((0, 0, -1.6), (w, d, 3.1), 'Pierre', .06, ton=.8); halle(F, w-.4, d, 3.2, 3.6, 'bardeau', 4)
    with F.dans(F.face('v', w-.4, d-.7)): planches(F, w-1, 0, 3.1)
    if 'scierie' in SALLES: F.I = Forme(b['nom']+' - interieur'); F.I.peint = True; b.update(wi=w-.8, di=d-.8, H=3.2, rise=3.6, cc=None); return F
    F.bloc((-1.5, -.4, .75), (5.4, 1, .16), 'Bois', .03); [F.bloc((x, -.4, .35), (.25, .9, .7), 'Bois') for x in (-3.8, -1.5, .8)]; F.rond((-3.2, -.4, 1.05), (.6, -.4, 1.05), .32, n=9, mat='Bois clair'); F.rond((-1.2, -.46, 1.1), (-1.2, -.34, 1.1), .62, n=18, mat='Metal')
    for i in range(6): F.bloc((3.6, -1.9+(i % 2)*.1, .1+i*.14), (3, 1.1, .1), 'Bois clair', .015, ton=F.ton(.85, 1.15))
    for i, (x, z) in enumerate(((-4, .3), (-3.35, .3), (-2.7, .3), (-3.7, .85), (-3.05, .85))): F.rond((x, -d/2-2.6, z), (x, -d/2-.3, z), .31, n=9, mat='Bois clair', ton=F.ton(.7, 1))
    return F
def tannerie(b):
    F = maison(b, bas='Pierre', porte=2.6, volets='Volet rouge', chem=-3.4, colomb=False, H=2.6, fen=[-3.4, 0]); g = -b['bas']; w, d = b['w'], b['d']
    for i, x in enumerate((-w/2-1.4, -w/2-3.2)):     # les peaux qui sèchent
        [F.poutre((x, y, g-.4), (x, y, g+2.1), .1, .1) for y in (-1.3, 1.1)]; F.poutre((x, -1.5, g+2.05), (x, 1.3, g+2.05), .09, .09)
        n = 7; vs = [(x+.03*math.sin(k), -1.1+k*.33, z) for z in (g+2.0, g+.75+.12*i) for k in range(n)]; vs = [(v[0], v[1]*(1 if v[2] > g+1 else .8)+.0, v[2]-(0 if v[2] > g+1 else .18*math.cos(j % n))) for j, v in enumerate(vs)]; F.ajoute(vs, [[k, k+1, n+k+1, n+k] for k in range(n-1)], 'Tissu', [.72, .8][i])
    for x in (-1.6, -.4, .8): F.tour([(.5, 0), (.55, .75)], 11, 'Bois', (x, -d/2-1.0, g), ton=.85); F.tour([(.45, 0), (.45, .02)], 11, 'Terre', (x, -d/2-1.0, g+.68), ton=.6)
    return F
def ferme(b):
    w = b['w']; F = Forme(b['nom']); facades.poser(b, F); g = -b['bas']; m = {**b, 'w':w/2, 'colle_g':False, 'colle_d':True}; e = {**b, 'w':w/2, 'colle_g':True, 'colle_d':b['colle_d']}
    with F.dans(T((-w/4, 0, 0))): maison(m, forme=F, bas='Torchis', etage=True, porte=1, volets='Volet vert', chem=2.6, fen=[-2.6, 3.2])
    b.update({k:m[k] for k in ('top', 'rise', 'ds')}); b['parts'] = [m, None]
    with F.dans(T((w/4, .5, 0))):
        b['parts'][1] = e2 = {**e, 'd':b['d']-1}; maison(e2, forme=F, bas='Pierre', colomb=False, porte=None, fen=[3], H=2.8, volets=None, cotes_fen=False, sol='Terre battue', ouv=[(-1.2, -.1, 2.4, 2.45)])
        with F.dans(F.face('a', w/2, b['d']-1)): [F.bloc((-1.2+q*1.3, .1, 1.1), (.24, .5, 2.6), 'Bois') for q in (-1, 1)]; F.bloc((-1.2, .06, 2.465), (3, .5, .26), 'Bois'); [F.bloc((-2.2+i*.4, .1, .5), (.37, .09, 1.05), 'Bois clair', .012) for i in range(3)]
    return F
def grange(b):
    F = maison(b, bas='Bois clair', colomb=False, H=3.6, porte=None, fen=[], pente=.62, cotes_fen=False, creux=.25, sol='Terre battue', ouv=[(0, -.1, 3.2, 3.2)]); w, d = b['w'], b['d']
    for c in 'avgd':
        with F.dans(F.face(c, w, d)):
            if c == 'a': [(lambda M, L: [F.bloc((M-L/2+(i+.5)*L/14, -.02, 1.95), (L/14-.025, .1, 3.1), 'Bois clair', .012, ton=F.ton(.62, .98)) for i in range(14)])(q*(w/4+.8), w/2-1.6) for q in (-1, 1)]
            else: planches(F, w if c == 'v' else d, .45, 3.55, pignon=0 if c == 'v' else b['rise']-.3)
    with F.dans(F.face('a', w, d)):
        F.bloc((0, .05, 3.3), (4, .5, .3), 'Bois'); [F.bloc((q*1.725, .1, 1.6), (.28, .5, 3.4), 'Bois') for q in (-1, 1)]
        for q, a in ((-1, -1.9), (1, 1.75)):
            with F.dans(T((q*1.62, -.1, 0)) @ R(a, 4, 'Z')): [F.bloc((-q*(.2+i*.38), 0, 1.55), (.36, .09, 2.95), 'Bois clair', .012, ton=F.ton(.6, .9)) for i in range(4)]; F.poutre((-q*.1, -.08, .5), (-q*1.5, -.08, 2.6), .14, .08)
    return F
def voisin(b): return maison(b, porte=1.3, volets='Volet vert', chem=-1.6, fen=[-1.1])
def silas(b):
    F = maison(b, porte=-1.2, volets='Volet bleu', chem=2, fen=[1.3])
    with F.dans(F.face('a', b['w'], b['d'])): lanterne(F, -.35, -.35, 2.0)
    return F
def ordinaire(b):
    i = int(b['id'][1]); return maison(b, etage=i in (2, 4, 6), bas='Pierre' if i in (3, 4) else 'Torchis', porte=[-1.6, 1.5, 0, 1.6, -1.5, 1.4][i-1], volets=['Volet vert', 'Volet bleu', 'Volet rouge'][i % 3], chem=[2.2, -2, 2.6, -2.3, 2, -2.2][i-1], toit='chaume', lum=(0,) if i in (2, 5) else ())
FAIRE = {k:v for k, v in dict(mairie=mairie, cirier=cirier, boulangerie=boulangerie, taverne=taverne, boucherie=boucherie, halle=h_marche, poste=poste, ecurie=ecurie, forge=forge, couture=couture, potier=potier, herboristerie=herboristerie, ecole=ecole, odette=odette, tim=tim, basile=basile, bastien=bastien, barde=barde, eglise=eglise, citerne=citerne, sage=sage, alchimiste=alchimiste, pisteur=pisteur, bois=bois, moulin=moulin, scierie=scierie, tannerie=tannerie, ferme=ferme, grange=grange, voisin=voisin, silas=silas, m1=ordinaire, m2=ordinaire, m3=ordinaire, m4=ordinaire, m5=ordinaire, m6=ordinaire).items()}
import devantures      # les enseignes, les auvents et les devantures : elles remplacent les anciennes façades
