# -*- coding: utf-8 -*-
"""ASSEMBLE LE VILLAGE DE BRUMEVAL DANS UNREAL. Ce fichier s'exécute DANS l'éditeur Unreal (Python de l'éditeur), jamais avec un Python ordinaire.
Il a été écrit sans Unreal sous la main : les noms des fonctions ont été vérifiés dans la documentation Python (5.5 et plus), mais rien n'a encore tourné pour de vrai.
Chaque étape peut être relancée seule ; elle saute ce qui est déjà fait.

    BRUMEVAL_ETAPES="verifier,textures,matieres,modeles,niveau,semis,lumiere,cameras" UnrealEditor-Cmd <projet>.uproject -run=pythonscript -script="<ce fichier>"
    (ou, dans l'éditeur ouvert : py "<ce fichier>" semis,lumiere )
"""
import unreal, json, os, sys, math, array, time, traceback, zlib

ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.environ.get('BRUMEVAL_DONNEES') or os.path.normpath(os.path.join(ICI, '..', 'donnees'))
JEU = '/Game/Brumeval'; NIVEAU = JEU+'/Niveaux/Village'
SC = json.load(open(os.path.join(RACINE, 'scene.json'), encoding='utf-8'))
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
ETAT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), 'brumeval_etat.json')
def fichier(nom): return os.path.join(RACINE, 'modeles', *nom.split('/'))+'.glb'          # (l'ancien dossier « corrections » ne sert plus)
def empreinte(f):
    """dit si un fichier a changé depuis la dernière fois : un nouveau paquet posé par-dessus l'ancien ne refait que ce qui a changé"""
    try: return zlib.crc32(open(f, 'rb').read())
    except OSError: return 0
def dit(*a): unreal.log('BRUMEVAL | '+' '.join(str(x) for x in a))
def alerte(*a): unreal.log_warning('BRUMEVAL | '+' '.join(str(x) for x in a))
def etat():
    try: return json.load(open(ETAT, encoding='utf-8'))
    except Exception: return {}
def note(**k): e = etat(); e.update(k); json.dump(e, open(ETAT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
def net(s):
    import unicodedata, re
    return re.sub(r'_+', '_', re.sub(r'[^A-Za-z0-9]', '_', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode())).strip('_')
def regle(o, **k):
    """set_editor_property, sans s'arrêter si une version d'Unreal a renommé une propriété (mais en le disant)"""
    for n, v in k.items():
        try: o.set_editor_property(n, v)
        except Exception as e: alerte('réglage refusé :', type(o).__name__, n, '->', str(e)[:140])
    return o
class Barre:
    def __init__(s, n, t): s.b = unreal.ScopedSlowTask(max(1, n), t); s.b.make_dialog(True); s.t = time.time(); s.i = 0; s.n = n; s.nom = t
    def pas(s, m=''):
        s.i += 1; s.b.enter_progress_frame(1, m)
        if s.i % 50 == 0: dit(s.nom, s.i, '/', s.n, round(time.time()-s.t), 's')
        if s.i % 200 == 0: unreal.SystemLibrary.collect_garbage()

# ---------------------------------------------------------------------------------------------- 0. vérifier
def verifier():
    v = unreal.SystemLibrary.get_engine_version(); dit('Unreal', v); m = [x['nom'] for x in SC['modeles'] if not os.path.exists(fichier(x['nom']))]
    dit(len(SC['modeles']), 'modèles attendus,', len(m), 'fichiers manquants', m[:5]); note(version=v, manquants=len(m))
    # la mire : 1 m vers x, 2 m vers -y (Blender +y), 3 m vers z. Elle dit si l'import garde le bon repère.
    s = importe(os.path.join(RACINE, 'mire.glb'), JEU+'/Essais/mire'); b = s.get_bounding_box(); L = [round(q, 1) for q in (b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z)]; ok = all(abs(p-q) < 2 for p, q in zip(L, (0, -200, 0, 100, 0, 300)))
    dit('mire', L, 'REPERE BON' if ok else 'REPERE FAUX : attendu [0, -200, 0, 100, 0, 300]. Corriger dans importe() (rotation ou échelle) avant de continuer.'); note(mire=L, repere_bon=ok)

# ---------------------------------------------------------------------------------------------- 1. les images
def textures():
    D = os.path.join(RACINE, 'textures'); F = sorted(f for f in os.listdir(D) if f.lower().endswith('.png')); T = []; ch = JEU+'/Textures'; E = etat().get('empreintes_images', {})
    for f in F:
        n = 'T_'+f[:-4]; e = empreinte(os.path.join(D, f))
        if EAL.does_asset_exist(ch+'/'+n) and E.get(f) == e: continue
        E[f] = e
        t = unreal.AssetImportTask(); regle(t, filename=os.path.join(D, f), destination_path=ch, destination_name=n, automated=True, replace_existing=True, save=False); T.append(t)
    for i in range(0, len(T), 20): AT.import_asset_tasks(T[i:i+20]); dit('images', min(i+20, len(T)), '/', len(T))
    TC = unreal.TextureCompressionSettings
    for f in F:
        n = 'T_'+f[:-4]; t = EAL.load_asset(ch+'/'+n)
        if not t: alerte('image absente', n); continue
        if f.startswith('SOL_') and f.endswith('_CH.png'): regle(t, srgb=True, compression_settings=TC.TC_BC7)
        elif f.startswith('SOL_') or f == 'BRUIT.png': regle(t, srgb=False, compression_settings=TC.TC_BC7)
        elif f.startswith('N_') and f.endswith('_N.png'): regle(t, srgb=False, compression_settings=TC.TC_NORMALMAP, lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
        elif f.startswith('N_'): regle(t, srgb=True, compression_settings=TC.TC_BC7 if f.endswith('_C.png') else TC.TC_DEFAULT)
        elif f.startswith('VITRAIL_'): regle(t, srgb=True, compression_settings=TC.TC_BC7)
        else: regle(t, srgb=False, compression_settings=TC.TC_BC7)          # M_... : dessins et reliefs des maisons, lus tels quels
        EAL.save_loaded_asset(t, False)
    note(textures=len(F), empreintes_images=E)

# ---------------------------------------------------------------------------------------------- 2. les matières
class Graphe:
    """Fabrique une matière mère : des entrées, un bloc de calcul (HLSL), des sorties."""
    def __init__(s, nom, **k):
        s.p = JEU+'/Matieres/'+nom
        if EAL.does_asset_exist(s.p): EAL.delete_asset(s.p)
        s.m = AT.create_asset(nom, JEU+'/Matieres', unreal.Material, unreal.MaterialFactoryNew()); regle(s.m, **k); s.y = -600
    def noeud(s, c, x=-900, **k): n = MEL.create_material_expression(s.m, c, x, s.y); s.y += 130; regle(n, **k); return n
    def tex(s, nom, image): return s.noeud(unreal.MaterialExpressionTextureObjectParameter, parameter_name=nom, texture=image, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if image.get_editor_property('srgb') else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    def nb(s, nom, v): return s.noeud(unreal.MaterialExpressionScalarParameter, parameter_name=nom, default_value=float(v))
    def coul(s, nom, v): return s.noeud(unreal.MaterialExpressionVectorParameter, parameter_name=nom, default_value=unreal.LinearColor(*v, 1.0))
    def calcul(s, code, entrees, sorties):
        """entrees : {nom: (noeud, sortie)} ; la première sortie est un float3, les autres : {nom: taille}"""
        CT = {1:unreal.CustomMaterialOutputType.CMOT_FLOAT1, 2:unreal.CustomMaterialOutputType.CMOT_FLOAT2, 3:unreal.CustomMaterialOutputType.CMOT_FLOAT3, 4:unreal.CustomMaterialOutputType.CMOT_FLOAT4}
        c = MEL.create_material_expression(s.m, unreal.MaterialExpressionCustom, -350, -200); I = []
        for n in entrees: q = unreal.CustomInput(); q.set_editor_property('input_name', n); I.append(q)
        O = []
        for n, t in sorties.items(): q = unreal.CustomOutput(); q.set_editor_property('output_name', n); q.set_editor_property('output_type', CT[t]); O.append(q)
        regle(c, inputs=I, additional_outputs=O, output_type=CT[3], code=code, description='Brumeval')
        for n, (no, so) in entrees.items():
            if not MEL.connect_material_expressions(no, so, c, n): alerte('lien refusé', n, 'dans', s.p)
        return c
    def sort(s, n, so, prop):
        if not MEL.connect_material_property(n, so, prop): alerte('sortie refusée', so, prop, 'dans', s.p)
    def fini(s, usages=()):
        for u in usages: MEL.set_material_usage(s.m, u)
        MEL.recompile_material(s.m); EAL.save_loaded_asset(s.m, False); return s.m
MP = unreal.MaterialProperty; US = unreal.MaterialUsage
def img(n): t = EAL.load_asset(JEU+'/Textures/T_'+n.replace('.png', '')); return t or EAL.load_asset('/Engine/EngineResources/DefaultTexture')
def param_global():
    """un seul interrupteur : si les couleurs des maisons paraissent toutes trop claires ou trop sombres, changer DecodeCouleur (1 ou 0)"""
    p = JEU+'/Matieres/MPC_Brumeval'
    if EAL.does_asset_exist(p): return EAL.load_asset(p)
    c = AT.create_asset('MPC_Brumeval', JEU+'/Matieres', unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew()); q = unreal.CollectionScalarParameter(); q.set_editor_property('parameter_name', 'DecodeCouleur'); q.set_editor_property('default_value', 1.0); regle(c, scalar_parameters=[q]); EAL.save_loaded_asset(c, False); return c
SRGB = 'float3 v = VC.rgb; if (Dec > 0.5) v = lerp(v/12.92, pow((v+0.055)/1.055, 2.4), step(0.04045, v)); '
def base(g, uv=False, coul=True):
    """les entrées communes : la place dans le monde, sa pente (pour lire les images sans scintiller), la normale, la couleur des points"""
    wp = g.noeud(unreal.MaterialExpressionWorldPosition); dx = g.noeud(unreal.MaterialExpressionDDX, -700); dy = g.noeud(unreal.MaterialExpressionDDY, -700); [MEL.connect_material_expressions(wp, '', d, '') for d in (dx, dy)]
    E = {'WP':(wp, ''), 'DX':(dx, ''), 'DY':(dy, ''), 'VN':(g.noeud(unreal.MaterialExpressionVertexNormalWS), '')}
    if coul: E['VC'] = (g.noeud(unreal.MaterialExpressionVertexColor), ''); mpc = g.noeud(unreal.MaterialExpressionCollectionParameter, collection=param_global(), parameter_name='DecodeCouleur'); E['Dec'] = (mpc, '')
    if uv: t = g.noeud(unreal.MaterialExpressionTextureCoordinate); ux, uy = g.noeud(unreal.MaterialExpressionDDX, -700), g.noeud(unreal.MaterialExpressionDDY, -700); [MEL.connect_material_expressions(t, '', d, '') for d in (ux, uy)]; E.update(UV=(t, ''), UX=(ux, ''), UY=(uy, ''))
    return E
HLSL_MAISON = SRGB+'''
v = v*v*2.0;                                                   // les couleurs sont rangées en racine de la moitié
float2 u = float2(UV.x, 1.0-UV.y), ux = float2(UX.x, -UX.y), uy = float2(UY.x, -UY.y);
if (Tourne > 0.5) { u = float2(u.y, -u.x); ux = float2(ux.y, -ux.x); uy = float2(uy.y, -uy.x); }
u /= Ech.xy; ux /= Ech.xy; uy /= Ech.xy; u.y = 1.0-u.y; ux.y = -ux.y; uy.y = -uy.y;
float3 d = lerp(float3(1,1,1), Dessin.SampleGrad(DessinSampler, u, ux, uy).rgb, AvecDessin);
float3 c = Couleur.rgb*v*d; float g = dot(c, float3(0.2126, 0.7152, 0.0722)); c = max(0, lerp(g.xxx, c, Sat))*Val;
float2 p = (WP.xy+WP.zz*float2(0.7, 0.45))*0.01, px = (DX.xy+DX.zz*float2(0.7, 0.45))*0.01, py = (DY.xy+DY.zz*float2(0.7, 0.45))*0.01;
float n1 = Bruit.SampleGrad(BruitSampler, p*0.16, px*0.16, py*0.16).g, n2 = Bruit.SampleGrad(BruitSampler, p*0.23, px*0.23, py*0.23).b;
c *= lerp(float3(1,1,1), lerp(float3(0.55, 0.50, 0.44), float3(1.12, 1.10, 1.06), smoothstep(0.35, 0.70, n1)), Sale);     // un peu d'usure
c = lerp(c, float3(0.09, 0.115, 0.03), smoothstep(0.15, 0.80, VN.z)*smoothstep(0.52, 0.72, n2)*Mousse);                     // la mousse, sur ce qui regarde le ciel
float3 r = Relief.SampleGrad(ReliefSampler, u, ux, uy).rgb*2.0-1.0; r.y = -r.y; if (Tourne > 0.5) r.xy = float2(-r.y, r.x); r.xy *= Force*AvecDessin; r.z = max(r.z, 0.2); Normale = normalize(r); Lum = c*Lueur; return c;'''
HLSL_SOL = SRGB.replace('VC.rgb; if', 'VC.rgb; if')+'''
float4 m = float4(v, VC.a);                                    // r terre, g forêt, b berge, a pavés
struct L { float2 p, x, y; float4 l(Texture2D T, SamplerState S, float e, float a) { float s = sin(a), c = cos(a); float2x2 R = float2x2(c, -s, s, c); return T.SampleGrad(S, mul(R, p)/e, mul(R, x)/e, mul(R, y)/e); } };
L q; q.p = WP.xy*0.01; q.x = DX.xy*0.01; q.y = DY.xy*0.01;
float4 b0 = Bruit.SampleGrad(BruitSampler, q.p*0.045, q.x*0.045, q.y*0.045), b1 = Bruit.SampleGrad(BruitSampler, q.p*0.21, q.x*0.21, q.y*0.21), b2 = Bruit.SampleGrad(BruitSampler, q.p*0.9, q.x*0.9, q.y*0.9);
float n = b1.b-0.5, n3 = b2.b-0.5, f, w, de = smoothstep(0.42, 0.58, b1.r);
float4 C = lerp(HerbeC.SampleGrad(HerbeCSampler, q.p/2.0, q.x/2.0, q.y/2.0), q.l(HerbeC, HerbeCSampler, 3.46, 0.7), de), N = HerbeN.SampleGrad(HerbeNSampler, q.p/2.0, q.x/2.0, q.y/2.0);
#define COUCHE(TC, TN, E, M, D) { float4 cc = lerp(TC.SampleGrad(TC##Sampler, q.p/E, q.x/E, q.y/E), q.l(TC, TC##Sampler, E*1.73, 1.1), de); float4 nn = TN.SampleGrad(TN##Sampler, q.p/E, q.x/E, q.y/E); w = M+n*D*1.6+n3*D*0.8+(cc.a-0.5)*0.35*step(0.001, D); f = smoothstep(0.38, 0.62, w); C = lerp(C, cc, f); N = lerp(N, nn, f); }
COUCHE(ForetC, ForetN, 2.4, m.g, 0.5)
COUCHE(TerreC, TerreN, 2.2, m.r, 0.8)
COUCHE(BergeC, BergeN, 2.0, m.b, 0.7)
COUCHE(TerreC, TerreN, 1.1, m.a, 0.35)
float3 c = C.rgb*lerp(float3(0.78, 0.80, 0.82), float3(1.12, 1.08, 1.0), smoothstep(0.30, 0.72, b0.g));
float3 r = N.rgb*2.0-1.0; Normale = normalize(VN+float3(r.x, -r.y, 0)*Force); Rug = lerp(0.75, 0.95, N.a); return c;'''
HLSL_PAVE = SRGB+'''
v = v*v*2.0; float3 P = WP*0.01, X = DX*0.01, Y = DY*0.01, a = pow(abs(VN), 6.0); a /= a.x+a.y+a.z; float4 C = 0, N1 = 0; float3 N = 0; float4 b = Bruit.SampleGrad(BruitSampler, P.xy*0.33, X.xy*0.33, Y.xy*0.33); float de = smoothstep(0.40, 0.60, b.g);
#define FACE(U, W, ax, ay) { float2 u = P.U, x = X.U, y = Y.U; float4 c1 = Pierre1C.SampleGrad(Pierre1CSampler, u/1.3, x/1.3, y/1.3), c2 = Pierre2C.SampleGrad(Pierre2CSampler, u/0.8, x/0.8, y/0.8); float4 n1 = Pierre1N.SampleGrad(Pierre1NSampler, u/1.3, x/1.3, y/1.3), n2 = Pierre2N.SampleGrad(Pierre2NSampler, u/0.8, x/0.8, y/0.8); C += lerp(c1, c2, de)*W; float3 r = lerp(n1, n2, de).rgb*2.0-1.0; N += (ax*r.x-ay*r.y)*W; }
FACE(xy, a.z, float3(1,0,0), float3(0,1,0))
if (a.x > 0.02) FACE(yz, a.x, float3(0,1,0), float3(0,0,1))
if (a.y > 0.02) FACE(xz, a.y, float3(1,0,0), float3(0,0,1))
float n = Bruit.SampleGrad(BruitSampler, P.xy*0.11, X.xy*0.11, Y.xy*0.11).b; float3 c = C.rgb*v; c = lerp(c, float3(0.085, 0.10, 0.035), smoothstep(0.56, 0.72, n)*0.45*saturate(VN.z)); Normale = normalize(VN+N*Force); Rug = 0.68; return c;'''
def matieres():
    f = JEU+'/Matieres'; EAL.make_directory(f); param_global(); T1 = lambda n: img(n)
    # --- les maisons : simples, comme un dessin animé
    for nom, deux in (('M_Maison', False), ('M_Maison_Deux_Faces', True)):
        g = Graphe(nom, two_sided=deux); E = base(g, uv=True); E.update({'Dessin':(g.tex('Dessin', T1('M_bois')), ''), 'Relief':(g.tex('Relief', T1('M_bois_relief')), ''), 'Bruit':(g.tex('Bruit', T1('BRUIT')), ''), 'Couleur':(g.coul('Couleur', (1, 1, 1)), ''), 'Ech':(g.coul('Ech', (1, 1, 1)), '')})
        for n, v in (('AvecDessin', 1), ('Tourne', 0), ('Sat', 1), ('Val', 1), ('Sale', 0), ('Mousse', 0), ('Force', .5), ('Lueur', 0)): E[n] = (g.nb(n, v), '')
        c = g.calcul(HLSL_MAISON, E, {'Normale':3, 'Lum':3}); g.sort(c, '', MP.MP_BASE_COLOR); g.sort(c, 'Normale', MP.MP_NORMAL); g.sort(c, 'Lum', MP.MP_EMISSIVE_COLOR); g.sort(g.nb('Rugosite', .8), '', MP.MP_ROUGHNESS); g.sort(g.nb('Metal', 0), '', MP.MP_METALLIC); g.sort(g.nb('Reflet', .35), '', MP.MP_SPECULAR); g.fini([US.MATUSAGE_NANITE, US.MATUSAGE_INSTANCED_STATIC_MESHES])
    # --- la terre, la forêt, la berge : des photos de vrais sols, mélangées selon la hauteur
    g = Graphe('M_Sol', tangent_space_normal=False); E = base(g); E['Bruit'] = (g.tex('Bruit', T1('BRUIT')), '')
    for n, k in (('Herbe', 'herbe'), ('Foret', 'foret'), ('Terre', 'terre'), ('Berge', 'berge')): E[n+'C'] = (g.tex(n+'C', T1('SOL_%s_CH' % k)), ''); E[n+'N'] = (g.tex(n+'N', T1('SOL_%s_NR' % k)), '')
    E['Force'] = (g.nb('Force', .9), ''); c = g.calcul(HLSL_SOL, E, {'Normale':3, 'Rug':1}); g.sort(c, '', MP.MP_BASE_COLOR); g.sort(c, 'Normale', MP.MP_NORMAL); g.sort(c, 'Rug', MP.MP_ROUGHNESS); g.sort(g.nb('Reflet', .25), '', MP.MP_SPECULAR); g.fini([US.MATUSAGE_NANITE])
    # --- la terre du potager : la même recette, une seule couche
    g = Graphe('M_Potager', tangent_space_normal=False); E = base(g, coul=False); E.update({'TC':(g.tex('TC', T1('SOL_potager_CH')), ''), 'TN':(g.tex('TN', T1('SOL_potager_NR')), '')}); c = g.calcul('float2 p = WP.xy/150.0, x = DX.xy/150.0, y = DY.xy/150.0; float3 r = TN.SampleGrad(TNSampler, p, x, y).rgb*2.0-1.0; Normale = normalize(VN+float3(r.x, -r.y, 0)); return TC.SampleGrad(TCSampler, p, x, y).rgb;', E, {'Normale':3}); g.sort(c, '', MP.MP_BASE_COLOR); g.sort(c, 'Normale', MP.MP_NORMAL); g.sort(g.nb('Rugosite', .92), '', MP.MP_ROUGHNESS); g.fini([US.MATUSAGE_NANITE])
    # --- les pavés, le pont, les marches : de la vraie pierre
    g = Graphe('M_Pave', tangent_space_normal=False); E = base(g); E.update({'Bruit':(g.tex('Bruit', T1('BRUIT')), ''), 'Pierre1C':(g.tex('Pierre1C', T1('SOL_pierre1_CH')), ''), 'Pierre2C':(g.tex('Pierre2C', T1('SOL_pierre2_CH')), ''), 'Pierre1N':(g.tex('Pierre1N', T1('SOL_pierre1_NR')), ''), 'Pierre2N':(g.tex('Pierre2N', T1('SOL_pierre2_NR')), ''), 'Force':(g.nb('Force', .8), '')}); c = g.calcul(HLSL_PAVE, E, {'Normale':3, 'Rug':1}); g.sort(c, '', MP.MP_BASE_COLOR); g.sort(c, 'Normale', MP.MP_NORMAL); g.sort(c, 'Rug', MP.MP_ROUGHNESS); g.fini([US.MATUSAGE_NANITE])
    # --- les plantes : feuilles découpées, lumière qui passe à travers ; et leur version pleine (troncs, pierres)
    ST = unreal.MaterialSamplerType; plate = EAL.load_asset('/Engine/EngineMaterials/DefaultNormal')
    for nom, feuille in (('M_Feuille', True), ('M_Nature', False)):
        k = dict(two_sided=True, blend_mode=unreal.BlendMode.BLEND_MASKED, shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE, opacity_mask_clip_value=.4, dithered_lod_transition=True) if feuille else {}
        g = Graphe(nom, **k); c = g.noeud(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name='Couleur', texture=img('N_'+next(iter([v['couleur'][2:-4] for v in SC['matieres'].values() if v.get('genre') == 'nature' and v.get('couleur') and bool(v.get('masque')) == feuille]), 'x')), sampler_type=ST.SAMPLERTYPE_COLOR); n = g.noeud(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name='Normale', texture=plate, sampler_type=ST.SAMPLERTYPE_NORMAL); cl = g.nb('Clarte', 1); mu = g.noeud(unreal.MaterialExpressionMultiply, -500); MEL.connect_material_expressions(c, 'RGB', mu, 'A'); MEL.connect_material_expressions(cl, '', mu, 'B'); g.sort(mu, '', MP.MP_BASE_COLOR); g.sort(n, 'RGB', MP.MP_NORMAL); g.sort(g.nb('Rugosite', .75), '', MP.MP_ROUGHNESS); g.sort(g.nb('Reflet', .2), '', MP.MP_SPECULAR)
        if feuille: g.sort(c, 'A', MP.MP_OPACITY_MASK); tr = g.nb('Transparence', .7); m2 = g.noeud(unreal.MaterialExpressionMultiply, -500); MEL.connect_material_expressions(mu, '', m2, 'A'); MEL.connect_material_expressions(tr, '', m2, 'B'); g.sort(m2, '', MP.MP_SUBSURFACE_COLOR)
        g.fini([US.MATUSAGE_NANITE, US.MATUSAGE_INSTANCED_STATIC_MESHES])
    # --- les arbres ronds, façon dessin animé : la couleur de chaque feuille est dans ses points ; et les aiguilles des sapins
    for nom, image in (('M_Feuille_Ronde', False), ('M_Aiguille', True)):
        g = Graphe(nom, two_sided=True, shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE, **(dict(blend_mode=unreal.BlendMode.BLEND_MASKED, opacity_mask_clip_value=.4, dithered_lod_transition=True) if image else {})); E = {'VC':(g.noeud(unreal.MaterialExpressionVertexColor), ''), 'Dec':(g.noeud(unreal.MaterialExpressionCollectionParameter, collection=param_global(), parameter_name='DecodeCouleur'), ''), 'Passe':(g.nb('Transparence', .6), ''), 'Eclat':(g.nb('Eclat', 1.0), '')}
        if image: t = g.noeud(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name='Couleur', texture=img('N_Aiguilles_rondes_C'), sampler_type=ST.SAMPLERTYPE_COLOR); E['Image'] = (t, 'RGB'); g.sort(t, 'A', MP.MP_OPACITY_MASK)
        c = g.calcul(SRGB+'float3 c = v*v*2.0*Eclat'+('*Image' if image else '')+'; Travers = c*Passe; return c;', E, {'Travers':3}); g.sort(c, '', MP.MP_BASE_COLOR); g.sort(c, 'Travers', MP.MP_SUBSURFACE_COLOR); g.sort(g.nb('Rugosite', .6), '', MP.MP_ROUGHNESS); g.sort(g.nb('Reflet', .25), '', MP.MP_SPECULAR); g.fini([US.MATUSAGE_NANITE, US.MATUSAGE_INSTANCED_STATIC_MESHES])
    # --- le verre (le soleil passe : une matière transparente ne fait pas d'ombre) et l'eau
    g = Graphe('M_Verre', blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE); q = g.coul('Couleur', (.8, .86, .76)); g.sort(q, '', MP.MP_BASE_COLOR); g.sort(g.nb('Opacite', .16), '', MP.MP_OPACITY); g.sort(g.nb('Rugosite', .06), '', MP.MP_ROUGHNESS); lu = g.nb('Lueur', 0); mu = g.noeud(unreal.MaterialExpressionMultiply, -500); MEL.connect_material_expressions(q, '', mu, 'A'); MEL.connect_material_expressions(lu, '', mu, 'B'); g.sort(mu, '', MP.MP_EMISSIVE_COLOR); g.fini()
    g = Graphe('M_Eau', tangent_space_normal=False); E = base(g, coul=False); ti = g.noeud(unreal.MaterialExpressionTime); E.update({'Bruit':(g.tex('Bruit', T1('BRUIT')), ''), 'T':(ti, '')}); c = g.calcul('''float2 p = WP.xy*0.01, x = DX.xy*0.01, y = DY.xy*0.01; float2 h = 0; float e = 0.004;
#define VAGUE(S, V) { float2 u = p*S+V*T; float a = Bruit.SampleGrad(BruitSampler, u, x*S, y*S).b; h += float2(Bruit.SampleGrad(BruitSampler, u+float2(e, 0), x*S, y*S).b-a, Bruit.SampleGrad(BruitSampler, u+float2(0, e), x*S, y*S).b-a); }
VAGUE(0.35, float2(0.010, 0.016))
VAGUE(0.9, float2(-0.014, 0.022))
Normale = normalize(VN+float3(-h*1.6, 0)); return float3(0.016, 0.034, 0.030);''', E, {'Normale':3}); g.sort(c, '', MP.MP_BASE_COLOR); g.sort(c, 'Normale', MP.MP_NORMAL); g.sort(g.nb('Rugosite', .04), '', MP.MP_ROUGHNESS); g.sort(g.nb('Reflet', .5), '', MP.MP_SPECULAR); g.fini([US.MATUSAGE_NANITE])
    # --- le verre des vitraux : chaque morceau a sa couleur dans ses points ; il luit un peu, comme un vitrail devant le jour
    g = Graphe('M_Vitrail', blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE); E = {'VC':(g.noeud(unreal.MaterialExpressionVertexColor), ''), 'Dec':(g.noeud(unreal.MaterialExpressionCollectionParameter, collection=param_global(), parameter_name='DecodeCouleur'), ''), 'Lueur':(g.nb('Lueur', .35), '')}
    c = g.calcul(SRGB+'float3 c = v*v*2.0; Lum = c*Lueur; return c;', E, {'Lum':3}); g.sort(c, '', MP.MP_BASE_COLOR); g.sort(c, 'Lum', MP.MP_EMISSIVE_COLOR); g.sort(g.nb('Opacite', .82), '', MP.MP_OPACITY); g.sort(g.nb('Rugosite', .15), '', MP.MP_ROUGHNESS); g.fini()
    # --- la couleur que le soleil leur prend : une image projetée au sol par une décalcomanie (une par fenêtre au soleil)
    for v in SC.get('vitraux', []):
        n = v['image'][:-4]; g = Graphe('M_'+n, material_domain=unreal.MaterialDomain.MD_DEFERRED_DECAL, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT); t = g.noeud(unreal.MaterialExpressionTextureSample, texture=img(v['image']), sampler_type=ST.SAMPLERTYPE_COLOR); fo = g.nb('Force', .8); m = g.noeud(unreal.MaterialExpressionMultiply, -500); MEL.connect_material_expressions(t, 'A', m, 'A'); MEL.connect_material_expressions(fo, '', m, 'B'); g.sort(t, 'RGB', MP.MP_BASE_COLOR); g.sort(m, '', MP.MP_OPACITY); g.fini()
    # --- une instance par matière de la scène
    mere = {n:EAL.load_asset(f+'/'+n) for n in ('M_Maison', 'M_Maison_Deux_Faces', 'M_Feuille', 'M_Nature', 'M_Verre', 'M_Feuille_Ronde', 'M_Aiguille')}; b = Barre(len(SC['matieres']), 'Matières')
    for nom, e in SC['matieres'].items():
        b.pas(nom); g = e['genre']
        if g in ('sol', 'potager', 'pave', 'eau', 'vitrail'): continue
        n = 'MI_'+net(nom); p = f+'/Instances/'+n; i = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, f+'/Instances', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); S = lambda k, v: MEL.set_material_instance_scalar_parameter_value(i, k, float(v)); V = lambda k, v: MEL.set_material_instance_vector_parameter_value(i, k, unreal.LinearColor(*v, 1.0)); X = lambda k, v: MEL.set_material_instance_texture_parameter_value(i, k, img(v))
        if g == 'maison':
            MEL.set_material_instance_parent(i, mere['M_Maison_Deux_Faces' if e['deux_faces'] else 'M_Maison']); V('Couleur', e['couleur']); V('Ech', (e['ech'][0], e['ech'][1], 1)); [S(k, e[c]) for k, c in (('Tourne', 'tourne'), ('Sat', 'sat'), ('Val', 'val'), ('Sale', 'sale'), ('Mousse', 'mousse'), ('Force', 'relief'), ('Lueur', 'lueur'), ('Rugosite', 'rugosite'), ('Metal', 'metal'))]; S('AvecDessin', 1 if e.get('dessin') else 0)
            if e.get('dessin'): X('Dessin', e['dessin']); X('Relief', e['normale'])
        elif g == 'feuille': MEL.set_material_instance_parent(i, mere['M_Feuille_Ronde'])
        elif g == 'nature':
            MEL.set_material_instance_parent(i, mere['M_Aiguille' if e.get('points') else 'M_Feuille' if e.get('masque') else 'M_Nature'])
            if e.get('couleur'): X('Couleur', e['couleur'])
            if e.get('normale') and not e.get('points'): X('Normale', e['normale'])
        elif g == 'verre': MEL.set_material_instance_parent(i, mere['M_Verre']); V('Couleur', e['couleur']); S('Opacite', e['opacite']); S('Rugosite', e['rugosite']); S('Lueur', e.get('lueur', 0))
        MEL.update_material_instance(i); EAL.save_loaded_asset(i, False)
    note(matieres=len(SC['matieres']))
def matiere_de(nom):
    e = SC['matieres'].get(nom); g = e['genre'] if e else None; f = JEU+'/Matieres/'
    return EAL.load_asset({'sol':f+'M_Sol', 'potager':f+'M_Potager', 'pave':f+'M_Pave', 'eau':f+'M_Eau', 'vitrail':f+'M_Vitrail'}.get(g, f+'Instances/MI_'+net(nom)))

# ---------------------------------------------------------------------------------------------- 3. les modèles
def importe(fichier, dossier):
    """importe un .glb (un seul modèle dedans) et rend le StaticMesh"""
    t = unreal.AssetImportTask(); regle(t, filename=fichier, destination_path=dossier, automated=True, replace_existing=True, save=False)
    try:
        p = unreal.InterchangeGenericAssetsPipeline(); regle(p, use_source_name_for_asset=True); regle(p.get_editor_property('material_pipeline'), import_materials=False); me = p.get_editor_property('mesh_pipeline'); regle(me, import_static_meshes=True, combine_static_meshes=True, build_nanite=False, collision=False, generate_lightmap_u_vs=False); regle(p.get_editor_property('common_meshes_properties'), recompute_normals=False, recompute_tangents=True, bake_meshes=True); o = unreal.InterchangePipelineStackOverride(); o.add_pipeline(p); regle(t, options=o)
    except Exception as e: alerte('import avec les réglages par défaut :', str(e)[:160])
    AT.import_asset_tasks([t]); R = [EAL.load_asset(p) for p in EAL.list_assets(dossier, recursive=True, include_folder=False)]; R = [a for a in R if isinstance(a, unreal.StaticMesh)]
    return R[0] if R else None
def modele(nom): p = JEU+'/Modeles/'+nom; L = [a for a in EAL.list_assets(p, recursive=True, include_folder=False)] if EAL.does_directory_exist(p) else []; L = [EAL.load_asset(a) for a in L]; return next((a for a in L if isinstance(a, unreal.StaticMesh)), None)
def prepare(m, x):
    """matières, Nanite, collision d'un modèle qu'on vient d'importer"""
    S = m.get_editor_property('static_materials'); noms = [str(s.get_editor_property('material_slot_name')) for s in S]; au = {net(n):n for n in x['matieres']}
    for i, n in enumerate(noms):
        q = au.get(net(n)) or (x['matieres'][i] if i < len(x['matieres']) else x['matieres'][0]); a = matiere_de(q)
        if a: m.set_material(i, a)
        else: alerte('matière absente', q, 'pour', x['nom'])
    ss = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); nat = x['nom'].startswith('nature/'); feu = nat and any(SC['matieres'].get(q, {}).get('masque') for q in x['matieres'])
    if not x['verre']:
        s = unreal.MeshNaniteSettings(); regle(s, enabled=True, fallback_relative_error=1.0 if not feu else 0.0)
        if feu: regle(s, preserve_area=True)          # sans cela, les feuillages maigrissent au loin
        ss.set_nanite_settings(m, s, True)
    b = m.get_editor_property('body_setup')
    if b: regle(b, collision_trace_flag=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)          # on marche sur la vraie forme, on entre dans les maisons
def modeles():
    T = [x for x in SC['modeles']]; b = Barre(len(T), 'Modèles'); rate = []; E = etat().get('empreintes', {}); k = 0
    for x in T:
        b.pas(x['nom']); d = JEU+'/Modeles/'+x['nom']; e = empreinte(fichier(x['nom']))
        if modele(x['nom']) and E.get(x['nom']) == e: continue
        try:
            m = importe(fichier(x['nom']), d)
            if not m: rate.append(x['nom']); continue
            prepare(m, x); EAL.save_directory(d, only_if_is_dirty=True, recursive=True); E[x['nom']] = e; k += 1
            if k % 25 == 0: note(empreintes=E)
        except Exception: rate.append(x['nom']); alerte(x['nom'], traceback.format_exc()[-300:])
    dit('modèles prêts', len(T)-len(rate), 'ratés', rate[:10]); note(modeles=len(T)-len(rate), modeles_rates=rate, empreintes=E)

# ---------------------------------------------------------------------------------------------- 4. le niveau
def ouvre():
    L = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if EAL.does_asset_exist(NIVEAU): L.load_level(NIVEAU)
    else: L.new_level(NIVEAU, False)
    return L
def acteurs(): return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def vide(prefixe):          # refaire une étape sans doubler ce qu'elle avait posé
    A = acteurs(); L = [a for a in A.get_all_level_actors() if str(a.get_folder_path()).startswith(prefixe)]
    if L: A.destroy_actors(L); dit('enlevés', len(L), 'dans', prefixe)
def niveau():
    L = ouvre(); vide('Village'); vide('Maisons'); A = acteurs(); b = Barre(len(SC['places']), 'Le village et les maisons'); C = {}; n = 0
    for p in SC['places']:
        b.pas(p['acteur']); m = C.get(p['modele'])
        if m is None: m = C[p['modele']] = modele(p['modele'])
        if not m: continue
        t = p['t']; a = A.spawn_actor_from_object(m, unreal.Vector(t[0], t[1], t[2]), unreal.Rotator(0, 0, 0)); q = unreal.Quat(t[3], t[4], t[5], t[6]); a.set_actor_transform(unreal.Transform(unreal.Vector(t[0], t[1], t[2]), q.rotator(), unreal.Vector(t[7], t[8], t[9])), False, True); a.set_actor_label(p['acteur']); a.set_folder_path(p['dossier']); c = a.get_component_by_class(unreal.StaticMeshComponent); n += 1
        if p['modele'].endswith('__verre'): c.set_cast_shadow(False)          # le soleil doit entrer par les fenêtres
        if p.get('porte'): c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); a.set_editor_property('tags', ['porte'])          # fermées (la lumière n'entre que par les fenêtres), mais on passe à travers : c'est une maquette
        else: c.set_mobility(unreal.ComponentMobility.STATIC)
    L.save_current_level(); dit('posés', n); note(places=n)

# ---------------------------------------------------------------------------------------------- 5. les plantes, les arbres, les cailloux
def ajoute_composant(acteur, classe):
    s = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); h = s.k2_gather_subobject_data_for_instance(acteur); p = unreal.AddNewSubobjectParams(); regle(p, parent_handle=h[0], new_class=classe); r = s.add_new_subobject(p); d = s.k2_find_subobject_data_from_handle(r[0] if isinstance(r, tuple) else r); return unreal.SubobjectDataBlueprintFunctionLibrary.get_object(d)
def semis():
    L = ouvre(); vide('Nature'); A = acteurs(); b = Barre(len(SC['semis']), 'La nature'); tot = 0
    for x in SC['semis']:
        b.pas(x['modele']); m = modele(x['modele'])
        if not m: alerte('modèle absent', x['modele']); continue
        v = array.array('f'); f = open(os.path.join(RACINE, *x['fichier'].split('/')), 'rb'); v.frombytes(f.read()); f.close(); n = len(v)//8; a = A.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0)); a.set_actor_label('Nature '+x['modele'].split('/')[-1]); a.set_folder_path('Nature/'+x['sorte']); c = ajoute_composant(a, unreal.HierarchicalInstancedStaticMeshComponent); c.set_static_mesh(m); c.set_mobility(unreal.ComponentMobility.STATIC); petit = x['disparait_cm'] and x['disparait_cm'] <= 9000
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION if x['sorte'] not in ('Sapin grand', 'Sapin moyen', 'Arbre', 'Arbre dore', 'Rocher moussu', 'Rocher', 'Tronc couche', 'Souche') else unreal.CollisionEnabled.QUERY_AND_PHYSICS)
        if x['disparait_cm']: c.set_cull_distances(int(x['disparait_cm']*.8), int(x['disparait_cm']))
        if x['sorte'] in ('Gravier', 'Mousse', 'Herbe joint'): c.set_cast_shadow(False)          # trop petits pour que leur ombre se voie
        for i in range(0, n, 4000):
            T = []
            for k in range(i, min(n, i+4000)): p = v[k*8:k*8+8]; T.append(unreal.Transform(unreal.Vector(p[0], p[1], p[2]), unreal.Quat(p[3], p[4], p[5], p[6]).rotator(), unreal.Vector(p[7], p[7], p[7])))
            c.add_instances(T, False, True)
        tot += n
    L.save_current_level(); dit('plantes et cailloux', tot); note(plantes=tot)

# ---------------------------------------------------------------------------------------------- 6. le soleil du matin, le ciel, la brume
def lumiere():
    L = ouvre(); vide('Lumiere'); A = acteurs(); V = unreal.Vector
    def pose(classe, nom, l=V(0, 0, 0), r=unreal.Rotator(0, 0, 0)): a = A.spawn_actor_from_class(classe, l, r); a.set_actor_label(nom); a.set_folder_path('Lumiere'); return a
    # le soleil vient de l'est-sud-est, assez bas (26 degrés) : direction Blender (-.80, .42, -.45)
    s = pose(unreal.DirectionalLight, 'Soleil du matin'); d = V(-.80, -.42, -.45); s.set_actor_rotation(unreal.MathLibrary.make_rot_from_x(d), False); c = s.get_component_by_class(unreal.DirectionalLightComponent); regle(c, mobility=unreal.ComponentMobility.MOVABLE, intensity=10.0, use_temperature=True, temperature=4700.0, atmosphere_sun_light=True, light_source_angle=.7, volumetric_scattering_intensity=1.6, dynamic_shadow_distance_movable_light=20000.0, enable_light_shaft_bloom=True, bloom_scale=.05, cast_volumetric_shadow=True)
    pose(unreal.SkyAtmosphere, 'Ciel'); k = pose(unreal.SkyLight, 'Lumiere du ciel').get_component_by_class(unreal.SkyLightComponent); regle(k, mobility=unreal.ComponentMobility.MOVABLE, real_time_capture=True, intensity=1.25, light_color=unreal.Color(r=255, g=240, b=214, a=255))          # des ombres douces, pas bleues (Romain, 24 décembre : « ce côté froid, un peu triste »)
    # la brume : une nappe légère au sol partout, et de gros nuages bas posés en rond autour du village
    b = pose(unreal.ExponentialHeightFog, 'Brume', V(0, 0, 200)).get_component_by_class(unreal.ExponentialHeightFogComponent); regle(b, fog_density=.012, fog_height_falloff=.12, fog_max_opacity=.97, start_distance=1500.0, enable_volumetric_fog=True, volumetric_fog_scattering_distribution=.55, volumetric_fog_extinction_scale=1.0, volumetric_fog_distance=9000.0, directional_inscattering_exponent=6.0, fog_inscattering_luminance=unreal.LinearColor(.31, .37, .43, 1), directional_inscattering_luminance=unreal.LinearColor(.95, .62, .32, 1))
    if hasattr(unreal, 'LocalFogVolume'):
        for i in range(18):
            a = i/18*2*math.pi; r = 12500+900*math.sin(i*2.4); q = pose(unreal.LocalFogVolume, 'Brume autour %02d' % (i+1), V(math.cos(a)*r, math.sin(a)*r, 500)); q.set_actor_scale3d(V(8.5, 8.5, 4.5)); w = q.get_component_by_class(unreal.LocalFogVolumeComponent); regle(w, radial_fog_extinction=.55, height_fog_extinction=.9, height_fog_falloff=700.0, height_fog_offset=-.1, fog_phase_g=.35, fog_albedo=unreal.LinearColor(.93, .95, 1, 1))
    else: alerte('LocalFogVolume absent dans cette version : la brume tout autour devra se faire avec une matière de volume')
    # les couleurs des vitraux, posées par le soleil sur les bancs et le sol de l'église
    for v in SC.get('vitraux', []):
        d = unreal.Vector(*v['direction']); q = pose(unreal.DecalActor, 'Soleil du '+v['image'][:-4].lower(), unreal.Vector(*[c_+d_*620.0 for c_, d_ in zip(v['centre'], v['direction'])])); q.set_actor_rotation(unreal.MathLibrary.make_rot_from_xz(d, V(0, 0, 1)), False); k = q.get_component_by_class(unreal.DecalComponent); regle(k, decal_size=V(560.0, v['largeur']/2, v['hauteur']/2)); k.set_decal_material(EAL.load_asset(JEU+'/Matieres/M_'+v['image'][:-4]))
    # l'image : Lumen, et l'œil qui s'habitue (dans une maison sombre, il s'ouvre un peu, pas trop)
    p = pose(unreal.PostProcessVolume, 'Image'); regle(p, unbound=True); z = p.get_editor_property('settings')
    for n, v in dict(dynamic_global_illumination_method=unreal.DynamicGlobalIlluminationMethod.LUMEN, reflection_method=unreal.ReflectionMethod.LUMEN, lumen_final_gather_quality=1.5, lumen_scene_detail=1.5, auto_exposure_bias=.6, auto_exposure_min_brightness=-1.0, auto_exposure_max_brightness=4.0, auto_exposure_speed_up=2.0, auto_exposure_speed_down=1.0, bloom_intensity=.45, vignette_intensity=.25, color_saturation=unreal.Vector4(1.22, 1.22, 1.22, 1.0), color_contrast=unreal.Vector4(1.02, 1.02, 1.02, 1.0), tone_curve_amount=.8, motion_blur_amount=0.0).items():
        try: z.set_editor_property('override_'+n, True); z.set_editor_property(n, v)
        except Exception as e: alerte('image :', n, str(e)[:120])
    p.set_editor_property('settings', z)
    q = pose(unreal.PlayerStart, 'Depart', V(970, 870, 1030)); q.set_folder_path('Reperes'); L.save_current_level(); note(lumiere=True)

# ---------------------------------------------------------------------------------------------- 7. les points de vue, les photos, la fluidité
def cameras():
    L = ouvre(); vide('Vues'); A = acteurs()
    for c in SC['cameras']:
        o, v = unreal.Vector(*c['oeil']), unreal.Vector(*c['vise']); a = A.spawn_actor_from_class(unreal.CameraActor, o, unreal.MathLibrary.find_look_at_rotation(o, v)); a.set_actor_label('Vue '+c['titre']); a.set_folder_path('Vues'); k = a.get_component_by_class(unreal.CameraComponent); regle(k, field_of_view=math.degrees(2*math.atan(18.0/c['focale'])), constrain_aspect_ratio=False)
    L.save_current_level(); note(cameras=len(SC['cameras']))
ETAPES = dict(verifier=verifier, textures=textures, matieres=matieres, modeles=modeles, niveau=niveau, semis=semis, lumiere=lumiere, cameras=cameras)
if __name__ == '__main__':
    qui = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get('BRUMEVAL_ETAPES', 'verifier')).split(',')
    for q in qui:
        t = time.time(); dit('====', q); ETAPES[q.strip()](); dit('====', q, 'fini en', round(time.time()-t), 's'); note(**{'fait_'+q.strip():time.strftime('%Y-%m-%d %H:%M')})
