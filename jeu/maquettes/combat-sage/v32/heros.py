#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# VERSION 32 du combat du Sage (6 décembre) — LES PLANCHES DES TROIS HÉROS EN VOLUME.
# Romain (6 déc., 9 h 30) : « tu peux refaire les 3 petits personnages avec les bons skins ».
# Les trois héros sont ceux du jeu (le moteur des héros en volume, jeu/heros-vues/src), en tenue de combat, avec l'allure du donjon :
#   - le Sage (la tresse à perles, la robe bleue, le bâton à cristal) : c'est lui qu'on promène → HUIT directions, sans jamais retourner
#     une image (règle de Romain du 18 novembre : jamais de fausse 3D) ; en garde, en course (8 images par direction), le bâton levé ;
#   - le Barde, de dos : EXACTEMENT celui de son combat (combat-barde/src/barde.js : le chapeau à plume, le luth, le clavier dans le dos) ;
#     il bat la mesure, gratte quand il tire sur Grosbec, prend un coup ;
#   - l'Alchimiste, de dos : celui de son combat (ses fioles, ses sacoches, son chignon) ; en garde, il lance, prend un coup, regarde autour.
# Le dessin en volume coûte cher (5 à 9 ms par image, 150 Ko de SVG) : ici on dessine chaque image UNE fois, hors du jeu, et on la
# range dans une planche (comme les golems filmés). Le jeu ne charge que les planches.
#
# Pour refaire les planches (il faut Chrome et Playwright ; ce n'est PAS relancé par construire.py) :
#   cd jeu && python3 -m http.server 8770 &      puis      python3 maquettes/combat-sage/v32/heros.py
# Sorties : temple/images/heros/h-<héros>.webp et v32/heros-sage.js (HFILMS : les mesures).
import asyncio, base64, io, json, math, os, sys
from playwright.async_api import async_playwright
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.dirname(ICI)
SORTIE = os.path.join(RAC, 'temple', 'images', 'heros'); os.makedirs(SORTIE, exist_ok=True)
PAGE = (sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8770') + '/maquettes/combat-sage/v32/heros-rendu.html'
K = 0.56                      # points d'image par mesure du héros (il mesure 374 de haut : 209 points)
CORPS = 374                   # la hauteur du héros dans ses mesures (des semelles au haut du crâne)
CAPS = [0, 45, 90, 135, 180, 225, 270, 315]      # 0 : face à nous ; 90 : il regarde vers la droite de l'écran ; 180 : de dos
LARGE = 2000                  # largeur maxi d'une planche

# ce que chaque image demande à la page (du JavaScript : rend une toile)
SAGE_TENU = "{ mainG: [-50, 232, 30], relG: 1, coudeG: g.coudeG, pouceG: [0.04, -1, 0.42], mdirG: g.mdirG, poingG: 0.95 }"   # en courant : le bâton tenu devant elle, un peu penché
JS_HV = """async ([qui, quoi, cap, a, K]) => {
  const HV = HR.HV, g = HV.pose(qui === 'sage' ? 'sGarde' : 'aGarde'); let P;
  if (quoi === 'garde') P = g;
  else if (quoi === 'course') P = HV.avec(HV.course(a * HV.COURSE.cycle), %s);
  else if (quoi === 'leve') P = HV.gesteImage(g, HV.SAGE.sort, 0.3);
  else if (quoi === 'lancer') P = HV.gesteImage(g, HV.ALCHI.lancer, Math.min(HV.ALCHI.lancer[HV.ALCHI.lancer.length - 1][0], a));
  else if (quoi === 'coup') P = HV.gesteImage(g, HV.DONJON.coup, Math.min(HV.DONJON.coup[HV.DONJON.coup.length - 1][0], a));
  else if (quoi === 'scrute') { const s = HV.attentes('alchimiste', g).scrute; P = HV.gesteImage(g, s, Math.min(s[s.length - 1][0], a)); }
  return (await HR.image(qui, P, cap, K)).toDataURL('image/png');
}""" % SAGE_TENU
JS_BARDE = """async ([E, now, jouer, K]) => {
  const c = document.createElement('canvas'); c.width = Math.round(HR.CADRE[2] * K); c.height = Math.round(HR.CADRE[3] * K); const g = c.getContext('2d');
  if (jouer) Barde.jouer(jouer, 100);
  Barde.dessiner(g, (HR.MILIEU - HR.CADRE[0]) * K, (HR.SOL - HR.CADRE[1]) * K, K / (Barde.HAUT / 380), now, E); return c.toDataURL('image/png');
}"""

def dec(d): return Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGBA')

def cristal(im):
    """le milieu du cristal du bâton (des points bleu très clair), dans l'image entière ; None si on ne le voit pas"""
    px = im.load(); w, h = im.size; sx = sy = n = 0
    for y in range(0, h):
        for x in range(0, w):
            r, g, b, a = px[x, y]
            if a > 200 and b > 235 and g > 215 and r < 225 and r < b - 25: sx += x; sy += y; n += 1
    return (sx / n, sy / n) if n >= 6 else None

async def main():
    async with async_playwright() as p:
        nav = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await nav.new_page(); fautes = []
        pg.on('pageerror', lambda e: fautes.append(str(e)[:300]))
        await pg.goto(PAGE); await pg.wait_for_timeout(600)
        I = json.loads(await pg.evaluate("JSON.stringify({ cadre: HR.CADRE, sol: HR.SOL, milieu: HR.MILIEU, lache: HR.HV.ALCHI.LACHE, lancer: HR.HV.ALCHI.lancer[HR.HV.ALCHI.lancer.length - 1][0], coup: HR.HV.DONJON.coup[HR.HV.DONJON.coup.length - 1][0], scrute: (s => s[s.length - 1][0])(HR.HV.attentes('alchimiste', HR.HV.pose('aGarde')).scrute) })"))
        await pg.evaluate("Barde.construire(2.2)")
        for _ in range(200):
            await pg.wait_for_timeout(250)
            if await pg.evaluate("Barde.pret && Barde.reste === 0"): break
        else: raise SystemExit('le Barde ne se dessine pas')
        PX, PY = (I['milieu'] - I['cadre'][0]) * K, (I['sol'] - I['cadre'][1]) * K        # ses pieds, dans l'image entière

        async def hv(qui, quoi, cap=180, a=0): return dec(await pg.evaluate(JS_HV, [qui, quoi, cap, a, K]))
        async def barde(E, now=0, jouer=None): return dec(await pg.evaluate(JS_BARDE, [E, now, jouer, K]))

        H = {}
        # ----- le Sage : huit directions
        F = {}
        for cap in CAPS:
            F['g%d' % cap] = [await hv('sage', 'garde', cap)]
            F['c%d' % cap] = [await hv('sage', 'course', cap, i / 8) for i in range(8)]
            F['l%d' % cap] = [await hv('sage', 'leve', cap)]
        H['sage'] = F
        # ----- le Barde, de dos : il bat la mesure (6 images), il gratte (5), il prend un coup (10)
        F = {'attente': [await barde({'phase': (j + 0.5) / 6}) for j in range(6)]}
        F['tir'] = [await barde({'fixe': True}, 100 + (j + 0.5) / 16, 'gratte' if j == 0 else None) for j in range(5)]
        F['coup'] = [await barde({'fixe': True}, 100 + (j + 0.5) / 12, 'coup' if j == 0 else None) for j in range(10)]
        H['barde'] = F
        # ----- l'Alchimiste, de dos : en garde ; il lance (à partir du lâcher, comme dans son combat) ; un coup ; il regarde autour
        u0 = max(0, I['lache'] - 0.12); n = math.ceil((I['lancer'] - u0) / 1.5 * 20)
        F = {'attente': [await hv('alchimiste', 'garde')]}
        F['tir'] = [await hv('alchimiste', 'lancer', 180, u0 + i / 20 * 1.5) for i in range(n)]
        n = math.ceil(I['coup'] / 1.3 * 12); F['coup'] = [await hv('alchimiste', 'coup', 180, (i + 0.5) / 12 * 1.3) for i in range(n)]
        n = math.ceil(I['scrute'] / 1.15 * 8); F['scrute'] = [await hv('alchimiste', 'scrute', 180, (i + 0.5) / 8 * 1.15) for i in range(n)]
        H['alchimiste'] = F
        await nav.close()
        if fautes: print('FAUTES DE LA PAGE :', fautes[:5])

    # ----- ranger chaque héros dans sa planche
    sortie = {}
    for qui, F in H.items():
        cases = []
        for film, ims in F.items():
            for i, im in enumerate(ims):
                bb = im.split()[3].point(lambda v: 255 if v > 10 else 0).getbbox()
                if not bb: raise SystemExit('image vide : %s %s %d' % (qui, film, i))
                bb = (max(0, bb[0] - 2), max(0, bb[1] - 2), min(im.size[0], bb[2] + 2), min(im.size[1], bb[3] + 2))
                c = cristal(im) if qui == 'sage' else None
                cases.append(dict(film=film, i=i, im=im.crop(bb), ox=bb[0] - PX, oy=bb[1] - PY, c=c and (c[0] - PX, c[1] - PY)))
        ordre = sorted(range(len(cases)), key=lambda n: -cases[n]['im'].size[1]); x = y = rang = 0; larg = 0
        for n in ordre:
            w, h = cases[n]['im'].size
            if x + w > LARGE: x = 0; y += rang + 2; rang = 0
            cases[n]['sx'], cases[n]['sy'] = x, y; x += w + 2; rang = max(rang, h); larg = max(larg, x)
        pl = Image.new('RGBA', (larg, y + rang), (0, 0, 0, 0))
        films = {}
        for c in cases:
            pl.paste(c['im'], (c['sx'], c['sy'])); w, h = c['im'].size
            fr = [c['sx'], c['sy'], w, h, round(c['ox'], 1), round(c['oy'], 1)]
            if qui == 'sage': fr += [round(c['c'][0], 1), round(c['c'][1], 1)] if c['c'] else [0, 0]
            films.setdefault(c['film'], []).append(fr)
        nom = 'h-%s.webp' % qui; pl.save(os.path.join(SORTIE, nom), quality=90, method=6)
        sortie[qui] = dict(img=nom, haut=round(CORPS * K, 1), films=films)
        print('%-11s %3d images, planche %d × %d, %d Ko' % (qui, len(cases), pl.size[0], pl.size[1], os.path.getsize(os.path.join(SORTIE, nom)) // 1024))
    js = ("// LES TROIS HÉROS EN VOLUME du combat du Sage (version 32) : les mesures de leurs planches — fabriqué par v32/heros.py, ne pas retoucher.\n"
          "// haut : la hauteur du héros dans sa planche (des semelles au haut du crâne) ; une image : [où dans la planche x, y, largeur, hauteur,\n"
          "// décalage x, y depuis ses pieds] ; pour le Sage, en plus : où est le cristal de son bâton (depuis ses pieds ; 0, 0 : caché).\n"
          "// Les films du Sage : g = en garde, c = il court (8 images), l = le bâton levé ; le nombre = la direction (0 : face à nous, 90 :\n"
          "// vers la droite, 180 : de dos, 270 : vers la gauche).\n"
          "const HFILMS = " + json.dumps(sortie, separators=(',', ':')) + ";\n")
    open(os.path.join(ICI, 'heros-sage.js'), 'w', encoding='utf8').write(js)
    print('heros-sage.js : %d Ko' % (len(js) // 1024))

asyncio.run(main())
