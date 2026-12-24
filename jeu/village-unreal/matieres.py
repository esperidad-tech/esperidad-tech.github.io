"""Les vraies matières du sol, des pavés et de l'eau (textures Poly Haven, CC0), et un petit coup de neuf aux matières simples des maisons."""
import bpy, os
TEX = '/home/claude/nature/tex/'; D = bpy.data
def im(k, q, couleur=False):
    for e in ('jpg', 'png'):
        p = TEX+'%s/%s_%s.%s' % (k, k, q, e)
        if os.path.exists(p): i = D.images.load(p, check_existing=True); i.colorspace_settings.name = 'sRGB' if couleur else 'Non-Color'; i.name = '%s_%s' % (k, q); return i
class T:
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear(); s.o = s.t.nodes.new('ShaderNodeOutputMaterial'); s.b = s.t.nodes.new('ShaderNodeBsdfPrincipled'); s.l(s.b.outputs[0], s.o.inputs[0])
    def l(s, a, b): s.t.links.new(a, b)
    def n(s, k, **a):
        q = s.t.nodes.new('ShaderNode'+k)
        for u, v in a.items(): setattr(q, u, v)
        return q
    def m(s, op, a, b=0, c=None, clamp=False):
        q = s.n('Math', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: s.l(v, q.inputs[i])
        return q.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        q = s.n('Mix', data_type='RGBA', blend_type=mode); e = [i for i in q.inputs if i.type == 'RGBA']
        for so, v in ((q.inputs[0], f), (e[0], a), (e[1], b)):
            if isinstance(v, (int, float)): so.default_value = v
            elif isinstance(v, tuple): so.default_value = v
            else: s.l(v, so)
        return next(o for o in q.outputs if o.type == 'RGBA')
    def doux(s, v, a, b): q = s.n('MapRange', interpolation_type='SMOOTHSTEP'); s.l(v, q.inputs[0]); q.inputs[1].default_value = a; q.inputs[2].default_value = b; return q.outputs[0]
    def pos(s, ech, rot=0, objet=False):
        c = s.n('NewGeometry').outputs['Position'] if not objet else s.n('TexCoord').outputs['Object']; q = s.n('Mapping'); s.l(c, q.inputs[0]); q.inputs['Scale'].default_value = (1/ech,)*3; q.inputs['Rotation'].default_value = (0, 0, rot); return q.outputs[0]
    def img(s, k, q, v, couleur=False, boite=False):
        e = s.n('TexImage'); e.image = im(k, q, couleur); e.projection = 'BOX' if boite else 'FLAT'; e.projection_blend = .25; s.l(v, e.inputs[0]); return e.outputs[0]
    def bruit(s, ech, det=4, v=None): q = s.n('TexNoise'); s.l(v or s.n('NewGeometry').outputs['Position'], q.inputs['Vector']); q.inputs['Scale'].default_value = ech; q.inputs['Detail'].default_value = det; return q.outputs[0]
    def teinte(s, c, h=.5, sa=1, v=1): q = s.n('HueSaturation'); q.inputs['Hue'].default_value, q.inputs['Saturation'].default_value, q.inputs['Value'].default_value = h, sa, v; s.l(c, q.inputs['Color']); return q.outputs[0]
def sol(m):
    s = T(m); s.b.inputs['Specular IOR Level'].default_value = .25; a = s.n('VertexColor', layer_name='Masque'); sp = s.n('SeparateColor'); s.l(a.outputs['Color'], sp.inputs[0]); terre, foret, berge, pave = sp.outputs[0], sp.outputs[1], sp.outputs[2], a.outputs['Alpha']; po = s.n('Attribute', attribute_name='Potager').outputs['Fac']
    def couche(k, ech, r2, h=.5, sa=1, v=1):          # deux tailles mélangées : on ne voit pas la répétition
        p, q = s.pos(ech), s.pos(ech*1.73, r2); f = s.doux(s.bruit(.35, 3), .42, .58); return s.teinte(s.mix(f, s.img(k, 'diff', p, True), s.img(k, 'diff', q, True)), h, sa, v), s.mix(f, s.img(k, 'disp', p), s.img(k, 'disp', q))
    L = [couche('leafy_grass', 2.0, .7, .56, .95, .82), couche('forest_leaves_02', 2.4, 1.1, .5, 1, .9), couche('stony_dirt_path', 2.2, .5, .495, 1, 1.6), couche('ganges_river_pebbles', 2.0, .9), couche('stony_dirt_path', 1.1, .4, .495, .9, 1.45), couche('farm_soil', 1.5, 1.3, .5, 1, .85)]
    no = s.bruit(1.3, 5); no2 = s.bruit(7, 3); C, H = L[0]
    for (c, h), w, e in ((L[1], foret, .5), (L[2], terre, .8), (L[3], berge, .7), (L[4], pave, .35), (L[5], po, 0)):
        q = s.m('ADD', w, s.m('MULTIPLY', s.m('SUBTRACT', no, .5), e)); q = s.m('ADD', q, s.m('MULTIPLY', s.m('SUBTRACT', no2, .5), e*.5)); q = s.m('ADD', q, s.m('MULTIPLY', s.m('SUBTRACT', h, .5), .35 if e else 0)); f = s.doux(q, .38, .62); C, H = s.mix(f, C, c), s.mix(f, H, h)
    mac = s.doux(s.bruit(.11, 4), .3, .72); C = s.mix(1, C, s.mix(mac, (.78, .8, .82, 1), (1.12, 1.08, 1.0, 1)), 'MULTIPLY'); s.l(C, s.b.inputs['Base Color']); s.b.inputs['Roughness'].default_value = .85
    b = s.n('Bump'); b.inputs['Strength'].default_value = .9; b.inputs['Distance'].default_value = .05; s.l(H, b.inputs['Height']); s.l(b.outputs[0], s.b.inputs['Normal'])
def pave(m):
    s = T(m); c = s.n('VertexColor', layer_name='Col').outputs['Color']; p, q = s.pos(1.3), s.pos(.8, .8); f = s.doux(s.bruit(1.9, 2), .4, .6); a = s.mix(f, s.img('rock_boulder_dry', 'diff', p, True), s.img('worn_rock_natural_01', 'diff', q, True)); a = s.teinte(a, .49, .8, 1.12); a = s.mix(1, a, c, 'MULTIPLY'); mou = s.doux(s.bruit(.6, 5), .56, .72); a = s.mix(s.m('MULTIPLY', mou, .45), a, (.085, .1, .035, 1)); s.l(a, s.b.inputs['Base Color']); h = s.mix(f, s.img('rock_boulder_dry', 'disp', p), s.img('worn_rock_natural_01', 'disp', q)); b = s.n('Bump'); b.inputs['Strength'].default_value = .75; b.inputs['Distance'].default_value = .02; s.l(h, b.inputs['Height']); s.l(b.outputs[0], s.b.inputs['Normal']); s.b.inputs['Roughness'].default_value = .68; s.b.inputs['Specular IOR Level'].default_value = .4
def eau(o):
    m = D.materials.new('Eau vraie'); s = T(m); s.t.nodes.remove(s.b); g = s.n('BsdfGlossy'); g.inputs['Roughness'].default_value = .035; t = s.n('BsdfTransparent'); t.inputs[0].default_value = (.36, .47, .4, 1); fr = s.n('Fresnel'); fr.inputs[0].default_value = 1.33; v = s.pos(1); n1, n2 = s.bruit(1.6, 3, v), s.bruit(6, 2, v); b = s.n('Bump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .05; s.l(s.m('ADD', n1, s.m('MULTIPLY', n2, .3)), b.inputs['Height']); [s.l(b.outputs[0], q.inputs['Normal']) for q in (g, fr)]; x = s.n('MixShader'); s.l(s.m('ADD', fr.outputs[0], .04, clamp=True), x.inputs[0]); s.l(t.outputs[0], x.inputs[1]); s.l(g.outputs[0], x.inputs[2]); s.l(x.outputs[0], s.o.inputs[0]); o.data.materials.clear(); o.data.materials.append(m); return m
def maisons():
    """les maisons restent simples (le côté dessin animé), mais avec de la matière : veines du bois, grain de la pierre, un peu de mousse et d'usure"""
    DOS = '/home/claude/village3d/textures/'
    def peint(n):
        i = D.images.get(n) or D.images.load(DOS+n+'.png', check_existing=True); i.colorspace_settings.name = 'Non-Color'; return i
    for nom, (d, relief, ech) in {'Bois':('bois', .7, (1.7, .62)), 'Bois clair':('bois', .7, (1.7, .62)), 'Volet bleu':('bois', .5, (1.7, .62)), 'Volet vert':('bois', .5, (1.7, .62)), 'Volet rouge':('bois', .5, (1.7, .62)), 'Pierre':('pierre', .9, (1.1, 1.1)), 'Tuile':('pierre', .7, (.9, .9)), 'Chaume':('paille', 1, (.8, 1.5))}.items():
        m = D.materials.get(nom)
        if not m: continue
        t = m.node_tree; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); s = b.inputs['Base Color'].links[0].from_socket; uv = t.nodes.new('ShaderNodeUVMap'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1/ech[0], 1/ech[1], 1); mp.inputs['Rotation'].default_value = (0, 0, 1.5708 if d == 'bois' else 0); t.links.new(uv.outputs[0], mp.inputs[0]); i = t.nodes.new('ShaderNodeTexImage'); i.image = peint(d); j = t.nodes.new('ShaderNodeTexImage'); j.image = peint(d+' relief'); [t.links.new(mp.outputs[0], q.inputs[0]) for q in (i, j)]
        x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; e = [q for q in x.inputs if q.type == 'RGBA']; t.links.new(s, e[0]); t.links.new(i.outputs[0], e[1]); o = next(q for q in x.outputs if q.type == 'RGBA'); h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = .72 if 'Bois' in nom else .95; h.inputs['Value'].default_value = .9; t.links.new(o, h.inputs['Color']); t.links.new(h.outputs[0], b.inputs['Base Color']); nm = t.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = relief; t.links.new(j.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = .75
    for nom, mousse, sale in (('Pierre peinte', .5, .3), ('Pierre peinte dedans', 0, .15), ('Paille dedans', 0, .2), ('Enduit', .0, .17), ('Bois peint', .0, .3), ('Paille', .55, .4), ('Bois', 0, .3), ('Bois clair', 0, .3), ('Pierre', .5, .35), ('Tuile', .4, .3)):
        m = D.materials.get(nom)
        if not m: continue
        s = T.__new__(T); s.t = m.node_tree; b = next(q for q in s.t.nodes if q.type == 'BSDF_PRINCIPLED'); L = b.inputs['Base Color'].links
        if not L: continue
        c = L[0].from_socket
        if nom == 'Bois peint': c = s.teinte(c, .503, .82, .92); b.inputs['Roughness'].default_value = .68          # un bois qui a vécu dehors, moins orange
        n1 = s.doux(s.bruit(.9, 5), .35, .7); c = s.mix(sale, c, s.mix(n1, (.55, .5, .44, 1), (1.12, 1.1, 1.06, 1)), 'MULTIPLY')
        if mousse: g = s.n('NewGeometry'); z = s.n('SeparateXYZ'); s.l(g.outputs['Normal'], z.inputs[0]); f = s.m('MULTIPLY', s.doux(z.outputs[2], .15, .8), s.doux(s.bruit(1.4, 6), .5, .72)); c = s.mix(s.m('MULTIPLY', f, mousse), c, (.09, .115, .03, 1))
        s.l(c, b.inputs['Base Color'])
    m = D.materials.get('Vitre')
    if m: s = T(m); s.t.nodes.remove(s.b); g = s.n('BsdfGlossy'); g.inputs['Roughness'].default_value = .06; t = s.n('BsdfTransparent'); t.inputs[0].default_value = (.8, .86, .76, 1); fr = s.n('Fresnel'); fr.inputs[0].default_value = 1.5; b = s.n('Bump'); b.inputs['Strength'].default_value = .25; b.inputs['Distance'].default_value = .02; s.l(s.bruit(6, 2), b.inputs['Height']); [s.l(b.outputs[0], q.inputs['Normal']) for q in (g, fr)]; x = s.n('MixShader'); s.l(fr.outputs[0], x.inputs[0]); s.l(t.outputs[0], x.inputs[1]); s.l(g.outputs[0], x.inputs[2]); s.l(x.outputs[0], s.o.inputs[0])
def lumieres():
    """le verre laisse passer le soleil ; les vitraux colorent la lumière ; les lanternes sont presque éteintes : c'est le matin"""
    for n, c in {'Vitrail clair':(.85, .84, .6), 'Vitrail rouge':(.75, .12, .07), 'Vitrail bleu':(.2, .42, .7), 'Vitrail or':(.95, .6, .15), 'Vitrail vert':(.3, .5, .14)}.items():
        m = D.materials.get(n)
        if m: s = T(m); s.t.nodes.remove(s.b); a = s.n('BsdfTransparent'); a.inputs[0].default_value = (*c, 1); b = s.n('BsdfGlossy'); b.inputs['Roughness'].default_value = .15; x = s.n('MixShader'); x.inputs[0].default_value = .05; s.l(a.outputs[0], x.inputs[1]); s.l(b.outputs[0], x.inputs[2]); s.l(x.outputs[0], s.o.inputs[0])
    m = D.materials.get('Vitrail peint')          # la couleur de chaque verre est dans ses points : le soleil la porte jusqu'au sol
    if m: s = T(m); s.t.nodes.remove(s.b); v = s.n('VertexColor'); v.layer_name = 'Col'; e = s.n('VectorMath'); e.operation = 'SCALE'; e.inputs['Scale'].default_value = 1.18; s.l(v.outputs[0], e.inputs[0]); a = s.n('BsdfTransparent'); s.l(e.outputs[0], a.inputs[0]); u_ = s.n('BsdfTranslucent'); s.l(e.outputs[0], u_.inputs[0]); b = s.n('BsdfGlossy'); b.inputs['Roughness'].default_value = .12; df_ = s.n('BsdfDiffuse'); s.l(e.outputs[0], df_.inputs[0]); x0_ = s.n('MixShader'); x0_.inputs[0].default_value = .7; s.l(u_.outputs[0], x0_.inputs[1]); s.l(df_.outputs[0], x0_.inputs[2]); x = s.n('MixShader'); x.inputs[0].default_value = .3; s.l(a.outputs[0], x.inputs[1]); s.l(x0_.outputs[0], x.inputs[2]); y = s.n('MixShader'); y.inputs[0].default_value = .04; s.l(x.outputs[0], y.inputs[1]); s.l(b.outputs[0], y.inputs[2]); s.l(y.outputs[0], s.o.inputs[0])
    m = D.materials.get('Eau claire')          # l'eau du lavoir : claire, on voit le fond, elle frissonne
    if m: s = T(m); s.t.nodes.remove(s.b); g = s.n('BsdfGlossy'); g.inputs['Roughness'].default_value = .02; t = s.n('BsdfTransparent'); t.inputs[0].default_value = (.5, .8, .76, 1); fr = s.n('Fresnel'); fr.inputs[0].default_value = 1.33; b = s.n('Bump'); b.inputs['Strength'].default_value = .35; b.inputs['Distance'].default_value = .03; s.l(s.m('ADD', s.bruit(3.2, 3), s.m('MULTIPLY', s.bruit(11, 2), .25)), b.inputs['Height']); [s.l(b.outputs[0], q.inputs['Normal']) for q in (g, fr)]; x = s.n('MixShader'); s.l(s.m('ADD', fr.outputs[0], .02, clamp=True), x.inputs[0]); s.l(t.outputs[0], x.inputs[1]); s.l(g.outputs[0], x.inputs[2]); s.l(x.outputs[0], s.o.inputs[0])
    m = D.materials.get('Papier huile')
    if m: s = T(m); s.t.nodes.remove(s.b); a = s.n('BsdfTransparent'); a.inputs[0].default_value = (.62, .5, .3, 1); b = s.n('BsdfTranslucent'); b.inputs[0].default_value = (.8, .66, .42, 1); x = s.n('MixShader'); x.inputs[0].default_value = .55; s.l(a.outputs[0], x.inputs[1]); s.l(b.outputs[0], x.inputs[2]); s.l(x.outputs[0], s.o.inputs[0])
    m = D.materials.get('Lumiere')
    if m: next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = .5
def tout(ms, mp, riv): sol(ms); pave(mp); eau(riv); maisons(); lumieres()
