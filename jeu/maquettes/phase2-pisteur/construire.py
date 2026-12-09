#!/usr/bin/env python3
# Fabrique LA PHASE 2 DU PISTEUR (enquête 10) dans site/ — 6 décembre.
#   - la salle : le temple PROVISOIRE (salle/ : temple.py, modele.py → Blender, generer.py → salle/site/) ;
#   - les règles : celles du combat du Pisteur de la phase 1 (combat-pisteur/src), recopiées avec les mêmes retouches que le combat en 3D
#     (combat-pisteur-3d/construire.py), plus src/phase2.js (les tiers, la console, l'aura, le dos de l'armure, la vague de flammes,
#     les orbes, la danse des anneaux, la mort) ;
#   - la 3D : le moteur de l'essai en vraie 3D (essai-3d/src/main.js), recopié ici avec le temple à la place de la salle de la phase 1,
#     + combat-pisteur-3d/src/rendu3d.js (le Pisteur, les golems) + src/rendu-p2.js (Grosbec de dos, son aura, le rayon d'Elyra…).
#   python3 construire.py      (il faut essai-3d/outils/node_modules : esbuild, three ; et salle/site/, fait par salle/generer.py)
import os, re, json, base64, shutil, subprocess
import numpy as np, cv2
from scipy import ndimage
ici = os.path.dirname(os.path.abspath(__file__))
MAQ = os.path.join(ici, '..')
C2 = os.path.join(MAQ, 'combat-pisteur', 'src')
C3D = os.path.join(MAQ, 'combat-pisteur-3d')
E3 = os.path.join(MAQ, 'essai-3d')
SALLE = os.path.join(ici, 'salle', 'site')
SITE = os.path.join(ici, 'site'); BUILD = os.path.join(ici, 'build')
for d in (SITE, BUILD, os.path.join(SITE, 'temple')): os.makedirs(d, exist_ok=True)
lire = lambda p: open(p, encoding='utf8').read()
def rep(t, a, b, n=1):
    assert t.count(a) == n, (a[:90], t.count(a)); return t.replace(a, b)
def couper(t, debut, fin):
    i = t.index(debut); j = t.index(fin, i); return t[:i] + t[j:]

# ---------- le temple : monde.json + les champs (au dixième de pas), comme la salle peinte de la phase 1 ----------
MO = json.load(open(os.path.join(SALLE, 'monde.json')))
SJ = json.load(open(os.path.join(SALLE, 'salle.json')))
ch = cv2.imread(os.path.join(SALLE, 'champs.png'), cv2.IMREAD_UNCHANGED)[:, :, ::-1].astype(np.int32)
assert ch.shape[1] == MO['nx'] and ch.shape[0] == MO['ny']
k = 2; ny, nx = ch.shape[0] // k, ch.shape[1] // k
bl = ch[:ny * k, :nx * k].reshape(ny, k, nx, k, 3).transpose(0, 2, 1, 3, 4).reshape(ny, nx, k * k, 3)
mur = bl[:, :, :, 0].min(2); im = bl[:, :, :, 1].argmin(2); dobs = bl[:, :, :, 1].min(2)
ido = np.take_along_axis(bl[:, :, :, 2], im[:, :, None], 2)[:, :, 0]
b64 = lambda a: base64.b64encode(a.astype(np.uint8).tobytes()).decode()
# la distance au bord du sol où le Pisteur marche (sol.png, lu comme le moteur), au dixième de pas
SOLV = cv2.imread(os.path.join(SALLE, 'sol.png'))[:, :, ::-1]
fin = 0.025; kf = int(round(MO['pas'] * k / fin))
xs = MO['x0'] - MO['dx'] + (np.arange(nx * kf) + 0.5) * fin; ys = MO['y0'] + (np.arange(ny * kf) + 0.5) * fin
XX, YY = np.meshgrid(xs, ys)
DD = SJ['dmax'] - YY; okd = DD > 0.5; DDs = np.where(okd, DD, 1)
UU = np.floor(((XX - SJ['xoff']) * SJ['f'] / DDs + SJ['cx']) * SOLV.shape[1] / SJ['image'][0]).astype(int)
VV = np.floor((SJ['cy'] + SJ['camH'] * SJ['f'] / DDs) * SOLV.shape[0] / SJ['image'][1]).astype(int)
okp = okd & (UU >= 0) & (VV >= 0) & (UU < SOLV.shape[1]) & (VV < SOLV.shape[0])
VERT = np.zeros(XX.shape, bool); VERT[okp] = SOLV[VV[okp], UU[okp], 0] > 127
dv = ndimage.distance_transform_edt(VERT) * fin
dv = dv.reshape(ny, kf, nx, kf).min(axis=(1, 3))
vert = np.clip(np.round(dv * 100), 0, 255)
DATA = {'dx': MO['dx'], 'cpas': MO['pas'] * k, 'cnx': nx, 'cny': ny, 'x0': MO['x0'], 'y0': MO['y0'], 'mur': b64(mur), 'dobs': b64(dobs), 'idobs': b64(ido), 'vert': b64(vert),
        'obs': MO['obs'], 'rondes': MO['rondes'], 'routes': MO['routes'], 'postes': MO['postes'], 'portes': MO['portes'], 'temple': SJ['temple'],
        'feu': (lambda f: {k: v for k, v in json.load(open(f)).items() if k != 'source'} if os.path.exists(f) else None)(os.path.join(SALLE, 'feu', 'feu.json'))}   # (la nappe de feu : quand le feu arrive et s'éteint, case par case — salle/feu/preparer_feu.py)
DEP = (round(SJ['depart']['x'] + MO['dx'], 2), round(SJ['depart']['y'], 2))

# ---------- les règles du combat de la phase 1, recopiées, avec les retouches du combat en 3D (combat-pisteur-3d/construire.py) ----------
base = rep(lire(os.path.join(C2, 'base.js')), 'RW=26,RD=18,Y0=1.3', 'RW=37.8,RD=22.6,Y0=0.25')
golems = lire(os.path.join(C2, 'golems.js'))
golems = couper(golems, 'function margeEcran(x,y){', 'function voitBrut(g){')
golems = couper(golems, 'function porteeRegard(x,y,a,max){', 'let dernierVuT=-9;')
golems = rep(golems, "colosse:{nom:'colosse',hp:250,r:1.05,vit:1.5,tour:1.6,h:2.6,cone:1.0,reac:1.1,m:'gros',sc:0.86,pas:1.6}", "colosse:{nom:'colosse',hp:250,r:1.05,vit:1.5,tour:1.6,h:2.6,cone:1.0,reac:1.1,m:'gros',sc:0.86,pas:1.734}")
golems = rep(golems, 'function allerBut(g,x,y,v,dt,tol){', 'function allerBut(g,x,y,v,dt,tol){grilleDe(g);try{return allerBut0(g,x,y,v,dt,tol);}finally{bloque=GRILLES[0];}}\nfunction allerBut0(g,x,y,v,dt,tol){')
golems = rep(golems, 'function versLeP(g,v,dt){allerVers(g,P.x,P.y,v,dt);}', 'function versLeP(g,v,dt){suivreP(g,v,dt);}')
golems = rep(golems, "function chasseSansVue(g,dt){\n  g.regC=g.fa;\n",
  "function suivreTrace(g,dt){\n"
  "  const fin=pisteBase+piste.length-1;if(g.pi==null||g.pi<pisteBase||g.pi>fin)return false;\n"
  "  let c=piste[g.pi-pisteBase];\n"
  "  while(g.pi<fin&&(hyp(g.x-c.x,g.y-c.y)<0.6||bloque[cel(c.x,c.y)]||tReel-g.piT>3)){g.pi++;c=piste[g.pi-pisteBase];g.piT=tReel;}\n"
  "  if(g.pi>=fin&&hyp(g.x-c.x,g.y-c.y)<0.6)return false;\n"
  "  g.su.x=c.x;g.su.y=c.y;allerBut(g,c.x,c.y,g.vit*fV(g),dt,0.3);g.regC=g.fa+Math.sin(tReel*3+g.id*7)*0.3;\n"
  "  return true;\n}\n"
  "function chasseSansVue(g,dt){\n  g.regC=g.fa;\n"
  "  if(g.type==='chien'&&!P.ombre&&!g.bruit&&tReel-g.suT<12&&suivreTrace(g,dt))return;\n")
# (phase 2) les coups sur le dos de l'armure passent par blesserG (src/phase2.js) ; la danse des anneaux mène les golems
golems = rep(golems, 'function blesserG(g,dmg,src,opt){', 'function blesserG0(g,dmg,src,opt){')
golems = rep(golems, "    if(g.etat!=='normal')IA[g.type](g,dt,d);", "    if(PH2.danse&&p2Danse(g,dt)){}   /* (phase 2, tiers 3 : la danse des anneaux) */\n    else if((PH2.avert||PH2.vg)&&p2Abri(g,dt)){}   /* (phase 2 : la nappe de feu arrive, il s'abrite) */\n    else if(g.etat!=='normal')IA[g.type](g,dt,d);")
golems = rep(golems, "    /* le regard : il rattrape la direction voulue en douceur", "    p2Garder(g);   /* (phase 2 : il se battait dans son abri, il n'en sort pas tant que le feu court) */\n    /* le regard : il rattrape la direction voulue en douceur")
vagues = lire(os.path.join(C2, 'vagues.js'))
i = vagues.index('const ROUTES={'); j = vagues.index('};', i) + 2
vagues = vagues[:i] + 'const ROUTES=MO.routes;   /* (le temple : salle/generer.py) */' + vagues[j:]
vagues = rep(vagues, "else{const px0=ou==='p1'?8:18;x=px0+rnd(-0.3,0.3);y=0.2;tx=px0+(i%3-1)*0.9;ty=3.0+Math.floor(i/3)*0.7;",
             "else{const pt=MO.portes[ou==='p1'?0:1],px0=pt[0];x=px0+rnd(-0.3,0.3);y=pt[1];tx=px0+(i%3-1)*0.9;ty=pt[1]+2.8+Math.floor(i/3)*0.7;")
vagues = rep(vagues, "son('renfort',pi===0?8:pi===1?18:13,1.3)", "son('renfort',pi>=0?MO.portes[pi][0]:RW/2,1.3)")
for f in ('demarrerVague(i)', 'majVagues(dt)', 'passerVague()'):   # (remplacées par src/phase2.js)
    vagues = rep(vagues, 'function ' + f + '{', 'function ' + f.replace('(', '0(') + '{')
pisteur = lire(os.path.join(C2, 'pisteur.js'))
pisteur = rep(pisteur, "Object.assign(P,{x:13,y:16.4,", "Object.assign(P,{x:%s,y:%s," % DEP)
pisteur = rep(pisteur, "lx:13,ly:16.4,", "lx:%s,ly:%s," % DEP)
pisteur = rep(pisteur, "embuscade:{dmg:30,portee:2.2,", "embuscade:{dmg:30,portee:3.3,")   # (Romain, 6 décembre, sur le combat 3D : de 50 % plus loin)
pisteur = rep(pisteur, "bandage:{nb:5,soin:20,dur:3},", "bandage:{nb:99,soin:20,dur:3},")   # (Bible § 18.4 : bandages illimités)
for f in ('tomber()', 'cibleDague(marge)', 'cibleProche(R)'):
    pisteur = rep(pisteur, 'function ' + f + '{', 'function ' + f.replace('(', '0(') + '{')
ecrans = lire(os.path.join(C2, 'ecrans.js'))
ecrans = rep(ecrans, "  dessiner(dt);\n}", "  dessiner(dt);\n  if(window.V3TICK)window.V3TICK();\n}")
ecrans = rep(ecrans, "if(P.bandages!==nbVu){nbVu=P.bandages;nb4.textContent=nbVu;}", "if(nbVu!==-2){nbVu=-2;nb4.textContent='∞';}")
ecrans = rep(ecrans, 'function montrerVictoire(){', 'function montrerVictoire0(){')
# (8 déc.) l'horloge commune des quatre phases 2 (src/phase2.js, p2Horloge) ; l'armure cassée : tout s'arrête jusqu'au GO
ecrans = rep(ecrans, "  tReel+=dt;\n  if(prepare<3)chargement();", "  tReel+=dt;p2Horloge(now);\n  if(prepare<3)chargement();")
ecrans = rep(ecrans, "function pasDeJeu(dt){\n", "function pasDeJeu(dt){\n  if(PH2.etat==='amis')return;   /* (phase 2 : on attend le GO de tout le monde) */\n")
ecrans = rep(ecrans, "$('pMesures').textContent=`Mesures (version 15) :", "$('pMesures').textContent=`Mesures (phase 2) :")
monde2 = lire(os.path.join(C2, 'monde.js')); monde2 = monde2[monde2.index('function cel(x,y)'):]
monde2 = rep(monde2, "return [((best%GW)+0.5)*CEL,(((best/GW)|0)+0.5)*CEL];", "return ptCel(best);")
monde2 = rep(monde2, "if(bloque[s]){let bd=1e9,bs=s;",
  "if(bloque[s]){const vu=new Uint8Array(GW*GH),fi=[s];vu[s]=1;let tr=-1;for(let q=0;q<fi.length&&tr<0&&q<4000;q++){const n=fi[q],i=n%GW,j=(n/GW)|0;for(const [di,dj] of DIRS){const ni=i+di,nj=j+dj;if(ni<0||nj<0||ni>=GW||nj>=GH)continue;const m=nj*GW+ni;if(vu[m]||dur[m])continue;vu[m]=1;if(!bloque[m]){tr=m;break;}fi.push(m);}}if(tr>=0)s=tr;}\n  if(bloque[s]){let bd=1e9,bs=s;")
V3 = lambda f: lire(os.path.join(C3D, 'src', f))
monde3d = V3('monde3d.js').replace('const SERRES=[[10.95,12.15,18.15,19.15,0.24]];', 'const SERRES=[];   /* (le temple : pas de passage serré connu) */')
vue = V3('vue.js')
vue = rep(vue, "    cx.fillStyle='rgba(241,231,208,.85)';cx.fillText(`Vague ${vague+1} / ${VAGUES.length}`,L,32);\n    if(phase==='vague'){cx.font='900 15px Nunito,sans-serif';cx.fillStyle=P.ombre?'#c8b6ff':nVoient>0?'#ff7a6a':'#9fe6c0';cx.fillText(P.ombre?'◐':nVoient>0?'◉':'○',L+88,30);}",
          "    p2Interface(L);   /* (phase 2 : le tiers, ce qui se passe, l'orbe) */")
vue = rep(vue, "    const nbB=REG.bandage.nb;", "    const nbB=1;cx.font='900 14px Nunito,sans-serif';cx.textAlign='left';cx.textBaseline='middle';cx.fillStyle='#f1e7d0';cx.fillText('∞',x+w+26,y+h/2+1);   /* (bandages illimités) */")
vue = rep(vue, "      const bx=x+w+12+i*15,plein=i<P.bandages;", "      const bx=x+w+12+i*15,plein=true;")
vue = rep(vue, "    for(let i=0;i<P.saigne.length&&i<6;i++){const gx=x+w+22+nbB*15+i*11,", "    for(let i=0;i<P.saigne.length&&i<6;i++){const gx=x+w+44+i*11,")
vue = rep(vue, "  window.SOLMAJ=(window.SOLMAJ||0)+1;\n}", "  p2Sol();   /* (phase 2 : l'aura, la vague de flammes, les anneaux, l'orbe, la console) */\n  window.SOLMAJ=(window.SOLMAJ||0)+1;\n}")
vue = rep(vue, "  dessinerAir();dessinerParts();", "  dessinerAir();dessinerParts();p2Air();")
phase2 = lire(os.path.join(ici, 'src', 'phase2.js'))
son_js = rep(lire(os.path.join(C2, 'son.js')), "A=window.Moteur(AC,{volume:sonOn?VOL:0});", "A=window.Moteur(AC,{volume:sonOn?VOL:0});window.P2AC=AC;   /* (phase 2 : la bataille dehors s'en sert aussi — src/phase2.js, DEHORS) */")
# (9 déc.) les bruits de pas du Pisteur : les mêmes que dans son combat de la phase 1 (combat-pisteur-3d/src/pas.js, sons/pas-1…4.mp3)
son_js = rep(son_js, "return {initSon,son,sonColere,majSon,musique,couperSon};", "return {initSon,son,sonColere,majSon,musique,couperSon,pour:()=>({AC,A})};   /* (pour : pas.js, les bruits de pas) */")
morceaux = [('la partition commune des quatre phases 2', lire(os.path.join(E3, 'src', 'partition.js'))), ('base', base), ('son', son_js), ('monde3d', 'const MONDE_DATA=' + json.dumps(DATA, separators=(',', ':')) + ';\n' + monde3d),
            ('grille3d', V3('grille3d.js')), ('monde (le chemin)', monde2), ('pisteur', pisteur), ('golems', golems), ('vagues', vagues), ('vue', vue),
            ('phase 2', phase2), ('ecrans', ecrans), ('les pas du Pisteur', V3('pas.js'))]
jeu = ''.join('/* ===== ' + n + ' ===== */\n' + t + '\n' for n, t in morceaux)
moteur_sons = lire(os.path.join(MAQ, '..', 'donjon', 'essai', 'sons', 'moteur.js'))
open(os.path.join(SITE, 'jeu.js'), 'w', encoding='utf8').write('/* Atelier des sons : jeu/donjon/essai/sons/moteur.js */\n' + moteur_sons + '\n{\n' + jeu + '\n}\n')

# ---------- la page ----------
s = lire(os.path.join(C2, 'page.html'))
s = rep(s, '<title>Le combat du Pisteur</title>', '<title>Phase 2 — Le Pisteur</title>')
s = rep(s, '#jeu{position:fixed;inset:0;width:100vw;height:100vh;display:block;touch-action:none}',
        '#jeu3d{position:fixed;inset:0;width:100vw;height:100vh;display:block;background:#030406}\n#jeu{position:fixed;inset:0;width:100vw;height:100vh;display:block;touch-action:none;background:transparent;z-index:1}')
s = rep(s, '<canvas id="jeu"></canvas>', '<canvas id="jeu3d"></canvas>\n<canvas id="jeu"></canvas>')
s = rep(s, '</style>', lire(os.path.join(ici, 'src', 'page-p2.css')) + '\n</style>')
s = rep(s, '<button class="gris" id="pVague">Repartir d\'une vague</button>', '<button class="gris" id="pVague" hidden>Repartir d\'une vague</button>\n    <button class="gris" id="p2reg">Devant : 1 min 30</button>')
s = rep(s, '<button class="gris" id="pSuivant">Essai : vague suivante</button>', '<button class="gris" id="pSuivant">Essai : tiers suivant</button>')
s = rep(s, '<div id="doigt"></div>', '<div id="doigt"></div>\n' + lire(os.path.join(ici, 'src', 'page-p2.html')))
s = rep(s, '<div class="bas"><button class="jaune" id="btnGo" disabled>Démarrer</button></div>', '<div class="bas"><button class="jaune" id="btnGo" disabled>Démarrer</button><button class="gris" id="p2mode">👥 À quatre</button></div>')
fin_ = ('<script>/* la 3D : le moteur de l\'essai en vraie 3D, dans le temple ; le jeu le mène (window.JEU) */\n'
        "window.COMBAT = {}; window.QUI = 'pisteur'; window.P2PISTEUR = true;\n"
        "window.ANIMS = { marche: 'p-marche.json', course: 'p-course.json', furtif: 'p-furtif.json', guet: 'p-guet.json', saut: 'p-saut.json', d1: 'p-coup1.json', d2: 'p-coup2.json', d3: 'p-coup3.json', emb: 'p-embuscade.json', assomme: 'p-assomme.json' };\n"
        '</script>\n<script src="jeu.js"></script>\n<script src="combat3d.js"></script>\n</body>\n</html>\n')
open(os.path.join(SITE, 'index.html'), 'w', encoding='utf8').write(s + fin_)

# ---------- la 3D : le moteur, recopié avec le temple à la place de la salle de la phase 1 ----------
mj = lire(os.path.join(E3, 'src', 'main.js'))
mj = rep(mj, "import NJ from '../site/nuit/nuit.json';", "import NJ from %s;" % json.dumps(os.path.join(E3, 'site', 'nuit', 'nuit.json')))
mj = rep(mj, "import SJ from '../site/pisteur/salle.json';", "import SJ from %s;" % json.dumps(os.path.join(SALLE, 'salle.json')))
for f in ('fond.jpg', 'prof.png', 'portes.png', 'anim.png', 'sol.png'):
    mj = rep(mj, "'pisteur/%s'" % f, "'temple/%s'" % f)
mj = rep(mj, ".concat(COMBAT ? ['golems'] : [])", ".concat(COMBAT ? ['golems', 'grosbec'] : [])")   # (Grosbec de dos : src/rendu-p2.js)
# (8 déc.) les sons de la place de nuit (essai-3d/src/sons.js) ne servent pas ici : le Pisteur a les siens (son.js). Un module vide les remplace.
_m = re.search(r"import \{([^}]*)\} from './sons\.js';", mj)
if _m:
    _noms = [n.strip() for n in _m.group(1).split(',') if n.strip()]
    _vals = {'NOMS_SONS': '[]', 'NOMS_VRAIS': '[]', 'SONS': '{ nappes: {}, charges: 0, total: 0 }'}
    open(os.path.join(BUILD, 'sons-vide.js'), 'w', encoding='utf8').write('/* (phase 2 du Pisteur : les sons de la place de nuit ne servent pas ici) */\n' + ''.join(
        'export const %s = %s;\n' % (n, _vals.get(n, '() => {}')) for n in _noms))
    mj = mj.replace(_m.group(0), "import {%s} from './sons-vide.js';" % _m.group(1))
mj = mj.replace("import './partition.js';", "")   # (la partition commune est déjà dans jeu.js : window.PARTITION)
import importlib.util as _iu
_sp = _iu.spec_from_file_location('fond_p2', os.path.join(ici, 'src', 'fond-p2.py')); _fp = _iu.module_from_spec(_sp); _sp.loader.exec_module(_fp)
mj = _fp.appliquer(mj, rep)   # (les lumières naturelles, la nappe de feu, les abris, la danse : src/fond-p2.py)
open(os.path.join(BUILD, 'main-temple.js'), 'w', encoding='utf8').write(mj)
rd = lire(os.path.join(C3D, 'src', 'rendu3d.js'))
open(os.path.join(BUILD, 'rendu3d.js'), 'w', encoding='utf8').write(rd)
shutil.copy2(os.path.join(ici, 'src', 'rendu-p2.js'), os.path.join(BUILD, 'rendu-p2.js'))
open(os.path.join(BUILD, 'entree.js'), 'w', encoding='utf8').write("import './main-temple.js';\nimport './rendu3d.js';\nimport './rendu-p2.js';\n")
out = os.path.join(E3, 'outils')
subprocess.run(['npx', 'esbuild', os.path.join(BUILD, 'entree.js'), '--bundle', '--format=iife', '--minify', '--outfile=' + os.path.join(SITE, 'combat3d.js')],
               cwd=out, env=dict(os.environ, NODE_PATH=os.path.join(out, 'node_modules')), check=True)

# ---------- les fichiers ----------
LEGER = {'pisteur.json': 14000, 'rodeur.json': 10000, 'g-porte-dalle.json': 10000, 'g-faucheur.json': 10000, 'g-javelot.json': 10000, 'g-belier.json': 10000, 'g-mortier.json': 10000,
         'g-cuirasse.json': 10000, 'g-boule.json': 5000, 'g-colosse.json': 12000, 'g-reparateur.json': 10000, 'dalle.json': 2000}
def copie(a, b):
    n = LEGER.get(os.path.basename(b))
    if n:
        marque = '%d %d %d' % (os.path.getmtime(a), os.path.getsize(a), n); fm = os.path.join(SITE, os.path.basename(b)[:-5] + '.leger')
        if os.path.exists(b) and os.path.exists(fm) and open(fm).read() == marque: return
        subprocess.run(['node', os.path.join(out, 'alleger-anime.mjs'), a, b, str(n)], check=True); open(fm, 'w').write(marque); return
    if not os.path.exists(b) or os.path.getmtime(b) < os.path.getmtime(a) or os.path.getsize(a) != os.path.getsize(b): shutil.copy2(a, b)
for f in ['fond.jpg', 'prof.png', 'anim.png', 'portes.png', 'sol.png']: copie(os.path.join(SALLE, f), os.path.join(SITE, 'temple', f))
os.makedirs(os.path.join(SITE, 'sons'), exist_ok=True)   # (9 déc.) les quatre vrais pas du Pisteur
for p in ('pas-', 'pas-t', 'pas-c'):   # (pierre, tapis — pas de tapis dans le temple, gardé pour que la page ne cherche rien en vain —, chaussons)
    for i in range(1, 5): shutil.copy2(os.path.join(C3D, 'sons', '%s%d.mp3' % (p, i)), os.path.join(SITE, 'sons', '%s%d.mp3' % (p, i)))
os.makedirs(os.path.join(SITE, 'temple', 'feu'), exist_ok=True)
for f in ['feu.mp4', 'feu.webm', 'feu-ref.jpg']: copie(os.path.join(SALLE, 'feu', f), os.path.join(SITE, 'temple', 'feu', f))
# (8 déc.) la bataille dehors : les voix de Grosbec et des sorts de la page de ceux de devant (src/phase2.js, DEHORS : la liste)
os.makedirs(os.path.join(SITE, 'sons'), exist_ok=True)
_p2 = lire(os.path.join(ici, 'src', 'phase2.js'))
for n in sorted(set(re.findall(r"'((?:voix-[a-zA-Z]+[0-9]+)|partFeu|partGlace|eclateFeu|eclateGlace|impactFeu|impactGlace|alchImpactFeu|alchImpactGlace|sagePartFeu|sagePartGlace|bardePart|coupBoum2?|cristauxAppel|vagueAnnonce|vague|rocheImpact[23]?|cristalChute|cristalBrise2?|doigtsBoum)'", _p2))):
    copie(os.path.join(E3, 'site', 'sons', n + '.mp3'), os.path.join(SITE, 'sons', n + '.mp3'))
for f in os.listdir(os.path.join(E3, 'site')):
    if f == 'pisteur.json' or re.match(r'p-.*\.json$', f) or f in ('armure.json', 'armure2.json', 'armure3.json', 'armure-pied.json', 'armure-sort.json', 'armure-main-d.json', 'armure-coup.json', 'armure-parle.json'):
        copie(os.path.join(E3, 'site', f), os.path.join(SITE, f))
copie(os.path.join(MAQ, 'combat-barde-3d', 'site', 'dalle.json'), os.path.join(SITE, 'dalle.json'))
copie(os.path.join(C3D, 'modeles', 'rodeur.json'), os.path.join(SITE, 'rodeur.json'))
for g_ in ('g-porte-dalle', 'g-faucheur', 'g-javelot', 'g-belier', 'g-mortier', 'g-cuirasse', 'g-boule', 'g-colosse'):
    copie(os.path.join(C3D, 'modeles', g_ + '.json'), os.path.join(SITE, g_ + '.json'))
copie(os.path.join(E3, 'site', 'reparateur.json'), os.path.join(SITE, 'g-reparateur.json'))
tot = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(SITE) for f in fs if not f.endswith('.leger'))
print('site :', len(jeu) // 1024, 'Ko de règles ;', round(tot / 1e6, 1), 'Mo en tout')
