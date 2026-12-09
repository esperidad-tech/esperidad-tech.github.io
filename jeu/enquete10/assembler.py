# assembler.py — l'enquête 10 en vrai (Romain, 8 déc., 16 h 41 : « tout mettre en réel, comme si c'était vraiment le jeu final »).
#
#   python3 jeu/enquete10/assembler.py            → jeu/enquete10/site/ (pas gardé dans les sources : il se refait d'ici)
#
# Le site = la coquille (src/ : choix du héros, chargement en %, cinématiques 2D, le « service worker » qui garde tout dans la tablette)
# + une COPIE de chaque page de combat, telle qu'elle est en ligne dans les pages Claude (les conversations de chaque combat continuent
# de travailler dans leurs dossiers ; on recopie ici quand elles ont fini). Dans chaque copie, deux lignes au début de <head> :
#   <script src="../pont.js"></script><script src="../ponts/<page>.js"></script>
# Le pont parle à la coquille (pourcentage, « prêt », « fini ») et montre l'écran « Attends tes amis » + GO DANS la page (le toucher sur GO
# est alors un vrai toucher de la page : son, films, tout est permis sur iPad).
# Les fichiers des pages viennent des dossiers des maquettes ; ceux que la page en ligne a reçus d'autres pages (modèles, sons) sont
# retrouvés par leur empreinte (sha256) dans tout le dépôt. Un fichier introuvable arrête tout (on ne met pas en ligne une page trouée).
import hashlib, json, os, re, shutil, sys

ICI = os.path.dirname(os.path.abspath(__file__))
JEU = os.path.dirname(ICI)
MAQ = os.path.join(JEU, 'maquettes')
SITE = os.path.join(ICI, 'site')

# ---------- les pages : (dossier d'arrivée, dossier de départ, index.html de départ, fichiers attendus {chemin: sha256 (début)}) ----------
# Les empreintes : celles des pages en ligne (list_files des pages Claude, 8 déc., 17 h). index.html : celui du dossier (la page en ligne y
# ajoute 546 octets à elle, pour l'afficher chez Claude).
P1_PISTEUR = dict(dalle='1c026b89eee3', **{
  'g-belier': '7e49e1e32de7', 'g-boule': '648dc5e12d47', 'g-colosse': '24c68b6bdb08', 'g-cuirasse': '3bd47afa3ee8', 'g-faucheur': '7b93a4c6cfc9',
  'g-javelot': 'bb7659d0f431', 'g-mortier': '4eb57c225fec', 'g-porte-dalle': 'c58e477476fc', 'g-reparateur': '014bd7382754',
  'p-assomme': '232985996099', 'p-coup1': '9ca4aa0d8992', 'p-coup2': 'e758ba1a6c14', 'p-coup3': '208a1ed8cfb6', 'p-course': 'a7a333b45933',
  'p-dague1': '4ab1e9969750', 'p-dague2': 'cf157e9ca20d', 'p-dague3': '4dc9126dcbe7', 'p-embuscade': 'b19636581a5c', 'p-furtif': 'db22078c5312',
  'p-guet': '5bd9a4a262a3', 'p-marche': '9e0a09e02e1b', 'p-saut': 'f85b8a1f7c04', 'pisteur': '2c9d3221bc62', 'rodeur': '2243118faeb0'})
P1_PISTEUR = {k + '.json': v for k, v in P1_PISTEUR.items()}
# (9 déc., 12 h 57 : les bruits de pas du Pisteur — jeu.js refait avec src/pas.js, combat3d.js inchangé ; ses quatre vrais pas : combat-pisteur-3d/sons)
PAS_PISTEUR = {'sons/pas-1.mp3': '070430163b1b', 'sons/pas-2.mp3': 'f7eb58659726', 'sons/pas-3.mp3': 'a7ce84f22db0', 'sons/pas-4.mp3': 'f4c3d446cbc1'}
# (9 déc., 19 h 53 : ses pas sur le tapis (pas-t) et ses chaussons du mode furtif (pas-c) ; jeu.js refait avec le nouveau src/pas.js, combat3d.js inchangé)
PAS_PISTEUR.update({'sons/pas-t1.mp3': 'e1594ad1406d', 'sons/pas-t2.mp3': '23d30a2b94d9', 'sons/pas-t3.mp3': '18636a2c4b27', 'sons/pas-t4.mp3': 'b73a53d31aac',
  'sons/pas-c1.mp3': 'c74ec2c2d6d9', 'sons/pas-c2.mp3': '6130a80019e3', 'sons/pas-c3.mp3': 'db6668bbbaad', 'sons/pas-c4.mp3': '4a015d4e35b0'})
P1_PISTEUR.update(PAS_PISTEUR)
P1_PISTEUR.update({'combat3d.js': '2c21034e0f1b', 'jeu.js': '17f55b96cd32', 'pisteur/anim.png': '3130e86c843e', 'pisteur/fond.jpg': 'b71c88660aa2',
  'pisteur/portes.png': '82156f1c8e2a', 'pisteur/prof.png': '8e1a0b6da3f1', 'pisteur/sol.png': '0d95fd2ca04f'})

# (Le Barde, le Sage, l'Alchimiste : toute leur page est dans leur dossier — on le recopie en entier, dans sa dernière version gardée
#  par leur conversation. Le 8 décembre à 17 h 38, le Sage est passé en version 34 avec de nouvelles images : rien à changer ici.)

P2_PISTEUR = {k: v for k, v in P1_PISTEUR.items() if k.endswith('.json') and not k.startswith('p-coup') and k not in ('p-embuscade.json', 'dalle.json')}
P2_PISTEUR.update({'dalle.json': '1c026b89eee3', 'p-coup1.json': '9ca4aa0d8992', 'p-coup2.json': 'e758ba1a6c14', 'p-coup3.json': '208a1ed8cfb6',
  'p-embuscade.json': 'b19636581a5c', 'p-dague1.json': '4ab1e9969750',
  'armure-coup.json': 'a9498bb92ae6', 'armure-main-d.json': '4f42ede57fba', 'armure-parle.json': '815191802d41', 'armure-pied.json': '7d7290add13f',
  'armure-sort.json': '800081901eae', 'armure.json': '006f5eac92f5', 'armure2.json': '40e576d4aa9f', 'armure3.json': 'f7c4f853886b',
  'combat3d.js': '103e5f21d917', 'jeu.js': '8749acae1fda',
  'temple/anim.png': '0fa09e796753', 'temple/feu/feu-ref.jpg': '510765ea0ddf', 'temple/feu/feu.mp4': '990a454ebdf3', 'temple/feu/feu.webm': '7e2e15056b69',
  'temple/fond.jpg': '36fa41096972', 'temple/portes.png': 'f6b8b91241c3', 'temple/prof.png': 'ad1cfa4389bc', 'temple/sol.png': 'e2c6e86e7b8a'})
P2_PISTEUR.update(PAS_PISTEUR)
SONS_P2 = ('alchImpactFeu alchImpactGlace bardePart coupBoum coupBoum2 cristalBrise cristalBrise2 cristalChute cristauxAppel doigtsBoum eclateFeu eclateGlace '
           'impactFeu impactGlace partFeu partGlace rocheImpact rocheImpact2 rocheImpact3 sagePartFeu sagePartGlace vague vagueAnnonce voix-aie1 voix-aie2 '
           'voix-aie3 voix-aie4 voix-approchez1 voix-approchez2 voix-approchez3 voix-assez1 voix-brulez1 voix-brulez2 voix-ciel1 voix-dansez1 voix-dansez2 '
           'voix-dansez3 voix-effort1 voix-effort2 voix-effort3 voix-effort4 voix-enerve1 voix-enerve2 voix-enerve3 voix-fin1 voix-moque1 voix-moque2 voix-moque3 '
           'voix-moque4 voix-payer1 voix-rire1 voix-rire2 voix-rire3 voix-rire4 voix-rire5 voix-rire7 voix-rireFort1 voix-rireFort2 voix-rireFort3').split()

PAGES = [
  # (nom, dossier de départ (copié en entier) ou None, index.html de départ, fichiers attendus en plus, adaptateur)
  ('p1-pisteur', None, 'combat-pisteur-3d/site/index.html', P1_PISTEUR, 'pisteur'),
  ('p1-barde', 'combat-barde/images', 'combat-barde/combat-barde.html', {}, 'barde'),
  ('p1-sage', 'combat-sage/temple', 'combat-sage/temple/index.html', {}, 'sage'),
  ('p1-alchimiste', 'combat-alchimiste/images', 'combat-alchimiste/pieges-alchimiste.html', {}, 'alchimiste'),
  ('p2', 'essai-3d/site', 'essai-3d/site/index.html', {}, 'essai'),
  ('p2-pisteur', None, 'phase2-pisteur/site/index.html', P2_PISTEUR, 'p2pisteur'),
  ('p3', 'phase3-raban/jeu/site', 'phase3-raban/jeu/site/index.html', {}, 'raban'),
  ('p4', 'fin-raban/site', 'fin-raban/site/index.html', {}, 'fin'),   # (R, 8 déc. 22 h 35 : « il y a une maquette pour la fin du combat […] tu me la mets à la fin »)
]
SAUTER = re.compile(r'(^|/)(sources/|\.DS_Store$|.*\.patch\.txt$)')


def sha(f):
    h = hashlib.sha256()
    with open(f, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


TOUS = []   # tous les fichiers du dépôt (pour retrouver un fichier par son empreinte)
EMP = {}
def trouver(prefixe, indice):
    """le fichier du dépôt dont l'empreinte commence par prefixe ; d'abord indice, puis les fichiers du même nom, puis tous les autres"""
    if indice and os.path.isfile(indice) and sha(indice).startswith(prefixe): return indice
    if not TOUS:
        for rac, dirs, fs in os.walk(os.path.dirname(JEU)):
            dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules') and os.path.join(rac, d) != SITE]
            TOUS.extend(os.path.join(rac, f) for f in fs)
    nom = os.path.basename(indice)
    for p in sorted(TOUS, key=lambda p: os.path.basename(p) != nom):
        if p not in EMP:
            try: EMP[p] = sha(p)
            except OSError: EMP[p] = ''
        if EMP[p].startswith(prefixe): return p
    return None


# Les modèles « allégés » des deux pages du Pisteur ne sont pas gardés dans git (combat-pisteur-3d/construire.py les refait dans son site/) :
# on les refait ici, de la même façon (essai-3d/outils/alleger-anime.mjs ; il faut `npm install --no-save meshoptimizer` dans essai-3d/outils
# la première fois). Le 8 décembre, les douze refaits avaient exactement l'empreinte de ceux en ligne.
LEGERS = os.path.join(ICI, '.modeles-legers')
ALLEGER = [('essai-3d/site/pisteur.json', 'pisteur.json', 14000), ('combat-pisteur-3d/modeles/rodeur.json', 'rodeur.json', 10000),
  ('combat-pisteur-3d/modeles/g-porte-dalle.json', 'g-porte-dalle.json', 10000), ('combat-pisteur-3d/modeles/g-faucheur.json', 'g-faucheur.json', 10000),
  ('combat-pisteur-3d/modeles/g-javelot.json', 'g-javelot.json', 10000), ('combat-pisteur-3d/modeles/g-belier.json', 'g-belier.json', 10000),
  ('combat-pisteur-3d/modeles/g-mortier.json', 'g-mortier.json', 10000), ('combat-pisteur-3d/modeles/g-cuirasse.json', 'g-cuirasse.json', 10000),
  ('combat-pisteur-3d/modeles/g-boule.json', 'g-boule.json', 5000), ('combat-pisteur-3d/modeles/g-colosse.json', 'g-colosse.json', 12000),
  ('essai-3d/site/reparateur.json', 'g-reparateur.json', 10000), ('combat-barde-3d/site/dalle.json', 'dalle.json', 2000)]
def alleger():
    import subprocess
    os.makedirs(LEGERS, exist_ok=True); outils = os.path.join(MAQ, 'essai-3d', 'outils')
    for src, dst, n in ALLEGER:
        d = os.path.join(LEGERS, dst)
        if os.path.exists(d) and os.path.getmtime(d) >= os.path.getmtime(os.path.join(MAQ, src)): continue
        subprocess.run(['node', 'alleger-anime.mjs', os.path.join(MAQ, src), d, str(n)], cwd=outils, check=True)


# ---------- (9 déc., 18 h 47, Romain : « ça bloque au chargement […] il faut que tu règles vraiment ce souci ») les polices ----------
# Chaque page (et la coquille) demandait ses polices à Google, par une feuille de style posée en tête : tant qu'elle n'a pas répondu, la
# page n'affiche rien et ses programmes attendent — un wifi qui hésite, et le chargement reste figé. Elles sont maintenant DANS le site
# (src/polices/ : les mêmes familles, licence libre OFL, prises dans les paquets « @fontsource »), gardées dans la boîte de la tablette
# comme le reste, et déclarées dans la page même (aucune feuille à attendre).
POLICES = os.path.join(ICI, 'src', 'polices')
LATIN = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'
ECRAN_GO = {'Cinzel': {900}, 'Nunito': {400, 900}}   # (ce qu'écrit l'écran « Attends tes amis ! » du pont, dans chaque page)
def style_polices(familles, prefixe):
    r = []
    for fam in sorted(familles):
        for poids in sorted(familles[fam]):
            f = '%s-latin-%d-normal.woff2' % (fam.lower().replace(' ', '-'), poids)
            if not os.path.isfile(os.path.join(POLICES, f)): raise SystemExit('POLICE MANQUANTE : %s (src/polices/)' % f)
            r.append("@font-face{font-family:'%s';font-style:normal;font-weight:%d;font-display:swap;src:url(%s%s) format('woff2');unicode-range:%s}" % (fam, poids, prefixe, f, LATIN))
    return '<style>/* les polices, gardées dans le site (assembler.py) */\n' + '\n'.join(r) + '\n</style>'
def familles_google(href):
    """« …css2?family=Cinzel:wght@700&family=Nunito:wght@600;800;900&display=swap » → {'Cinzel': {700}, 'Nunito': {600, 800, 900}}"""
    F = {}
    for m in re.finditer(r'family=([^&:"\']+)(?::wght@([0-9;]+))?', href.replace('&amp;', '&')):
        F.setdefault(m.group(1).replace('+', ' '), set()).update(int(x) for x in (m.group(2) or '400').split(';'))
    return F
def polices_locales(html, prefixe):
    """les feuilles de Google de la page → les mêmes polices, déclarées dans la page et servies par le site"""
    F = {k: set(v) for k, v in ECRAN_GO.items()}
    liens = list(re.finditer(r'<link\b[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>\s*', html))
    for m in liens:
        if 'stylesheet' in m.group(0):
            for fam, poids in familles_google(m.group(0)).items(): F.setdefault(fam, set()).update(poids)
    style = style_polices(F, prefixe)
    if not liens:   # (une page sans police de Google : celles de l'écran GO, après le pont)
        m = re.search(r'<script src="\.\./ponts/[^"]+"></script>', html)
        return html[:m.end()] + style + html[m.end():] if m else html
    for k, m in enumerate(reversed(liens)): html = html[:m.start()] + (style + '\n' if k == len(liens) - 1 else '') + html[m.end():]
    assert 'fonts.googleapis.com' not in html and 'fonts.gstatic.com' not in html
    return html

# ---------- (9 déc., 18 h 47, Romain : « j'aimerais qu'on enlève tout ce qui est écriture de tutoriel dans tous les jeux […] tous les
# messages explicatifs […] tous les textes écrits de Gros bec […] Sauf pour les sorts […] à chaque fois qu'on prend un parchemin […] à
# l'enquête 10, ils connaissent tous les jeux ») les retouches de l'enquête 10 ----------
# Les pages des combats ne sont pas changées dans leurs dossiers (leurs conversations y travaillent, et leurs pages d'essai gardent leurs
# textes) : c'est la COPIE mise dans l'enquête 10 qui est retouchée ici, à quelques endroits précis — chaque morceau « avant » doit s'y
# trouver exactement une fois, sinon on s'arrête (la page a changé : revoir la retouche). Ce que chaque retouche laisse passer est décidé
# par l'adaptateur de la page (src/ponts/<page>.js : E10_TEXTE, E10_SANS_TEXTES), où tout est expliqué.
RETOUCHES = {
  'p1-barde': [
    # tout ce qui s'écrit au-dessus du jeu passe par texte() : l'adaptateur ne garde que les petits mots de réaction
    ('function texte(txt, x, y, col, taille, dur, retard = 0) {',
     'function texte(txt, x, y, col, taille, dur, retard = 0) { if (window.E10_TEXTE && !window.E10_TEXTE(txt)) return;'),
  ],
  'p1-sage': [
    # le cadre de texte du haut : seulement le sort choisi sur un parchemin (marqué juste avant) et le résultat d'un code
    ('function say(s, m, d = 1.8) { s.msg = m; s.msgT = d; }',
     'function say(s, m, d = 1.8) { if (window.E10_TEXTE && !window.E10_TEXTE(m)) return; s.msg = m; s.msgT = d; }'),
    ("    say(s, C.fam === 'combo' ? ", "    window.__e10carte = 1; say(s, C.fam === 'combo' ? "),
    ("s.msg = (rune.why || 'Rune pas reconnue.') + ' L’encre n’est pas perdue : essaie encore.'; s.msgT = 1.8;",
     "if (!window.E10_SANS_TEXTES) { s.msg = (rune.why || 'Rune pas reconnue.') + ' L’encre n’est pas perdue : essaie encore.'; s.msgT = 1.8; }"),
    ("{ s.msg = 'Plus d’encre : ramasse des éclats.'; s.msgT = 1.6; return; }",
     "{ if (!window.E10_SANS_TEXTES) { s.msg = 'Plus d’encre : ramasse des éclats.'; s.msgT = 1.6; } return; }"),
    # les mots de Grosbec écrits au-dessus de lui
    ('  if (!GB.mots) return; const u = t - GB.mots.t0;', '  if (!GB.mots || window.E10_SANS_TEXTES) return; const u = t - GB.mots.t0;'),
  ],
  'p1-alchimiste': [
    # la bulle de Grosbec, la phrase sur le muret, « Nouveau combo dans le carnet ! » (le bandeau #msg est caché par l'adaptateur)
    ('function bulleBoss(liste) { S.bulle = {', 'function bulleBoss(liste) { if (window.E10_SANS_TEXTES) return; S.bulle = {'),
    ('c.fillText("tes fioles ne vont pas plus loin", W - 6, yp - 4);', 'if (!window.E10_SANS_TEXTES) c.fillText("tes fioles ne vont pas plus loin", W - 6, yp - 4);'),
    ('if (S.big.neuf) {', 'if (S.big.neuf && !window.E10_SANS_TEXTES) {'),
  ],
}
def retoucher(html, nom):
    for avant, apres in RETOUCHES.get(nom, []):
        n = html.count(avant)
        if n != 1: raise SystemExit('RETOUCHE IMPOSSIBLE dans %s : « %s » s\'y trouve %d fois (il en faut une) — la page a changé, revoir RETOUCHES' % (nom, avant[:70], n))
        html = html.replace(avant, apres)
    return html


def injecter(html, page, adapt):
    tete = '<script src="../pont.js"></script><script src="../ponts/%s.js"></script>' % adapt
    m = re.search(r'<head[^>]*>', html, re.I)
    if not m:   # (une page « morceau », sans début : la page des Pièges de l'Alchimiste — comme sur le site, les quatre lignes de deploy/deployer.sh)
        return ('<!doctype html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n'
                '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n' + tete + '\n</head>\n' + html)
    c = re.compile(r'<meta\s+charset[^>]*>', re.I).search(html, m.end())   # (après le jeu de caractères, s'il est là)
    if c and c.start() < m.end() + 400: m = c
    return html[:m.end()] + '\n' + tete + html[m.end():]


def assembler():
    alleger()
    if os.path.isdir(SITE): shutil.rmtree(SITE)
    os.makedirs(SITE)
    # la coquille
    for rac, _, fs in os.walk(os.path.join(ICI, 'src')):
        for f in fs:
            s = os.path.join(rac, f); d = os.path.join(SITE, os.path.relpath(s, os.path.join(ICI, 'src')))
            os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(s, d)
    manque = []
    for nom, dossier, idx, attendus, adapt in PAGES:
        dest = os.path.join(SITE, nom); os.makedirs(dest)
        if dossier:   # le dossier entier
            src = os.path.join(MAQ, dossier)
            base = src if not dossier.endswith('/images') else os.path.dirname(src)
            for rac, dirs, fs in os.walk(src):
                for f in fs:
                    s = os.path.join(rac, f); rel = os.path.relpath(s, base)
                    if SAUTER.search(rel) or rel == 'index.html': continue
                    d = os.path.join(dest, rel); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(s, d)
        for rel, pre in attendus.items():
            if rel == 'index.html': continue
            if os.path.isfile(os.path.join(dest, rel)) and sha(os.path.join(dest, rel)).startswith(pre): continue
            indice = os.path.join(MAQ, os.path.dirname(idx), rel)
            f = trouver(pre, indice)
            if not f: manque.append(nom + '/' + rel); continue
            d = os.path.join(dest, rel); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(f, d)
        if nom == 'p2-pisteur':   # ses sons : ceux de l'essai (les mêmes noms ; ceux d'aujourd'hui s'ils ont changé depuis)
            for s in SONS_P2:
                f = os.path.join(MAQ, 'essai-3d', 'site', 'sons', s + '.mp3')
                if not os.path.isfile(f): manque.append(nom + '/sons/' + s + '.mp3'); continue
                os.makedirs(os.path.join(dest, 'sons'), exist_ok=True); shutil.copy2(f, os.path.join(dest, 'sons', s + '.mp3'))
        html = open(os.path.join(MAQ, idx), encoding='utf8').read()
        html = polices_locales(injecter(retoucher(html, nom), nom, adapt), '../polices/')
        open(os.path.join(dest, 'index.html'), 'w', encoding='utf8').write(html)
    # la coquille : ses polices aussi (la marque <!--POLICES …--> de src/index.html)
    p = os.path.join(SITE, 'index.html'); html = open(p, encoding='utf8').read()
    m = re.search(r'<!--POLICES ([^>]*?)-->', html)
    if not m: raise SystemExit('la coquille n\'a plus sa marque <!--POLICES …-->')
    F = {}
    for x in m.group(1).split():
        fam, poids = x.split(':'); F[fam.replace('+', ' ')] = set(int(v) for v in poids.split(','))
    open(p, 'w', encoding='utf8').write(html[:m.start()] + style_polices(F, 'polices/') + html[m.end():])
    if manque:
        print('INTROUVABLES :', *manque, sep='\n  '); raise SystemExit(1)
    # le manifeste : chaque fichier, sa taille et son empreinte (la coquille les garde dans la tablette, et sait ce qui a changé)
    man = {'version': None, 'pages': {}}
    tout = hashlib.sha256()
    for rac, _, fs in os.walk(SITE):
        for f in sorted(fs):
            p = os.path.join(rac, f); rel = os.path.relpath(p, SITE).replace(os.sep, '/')
            # (9 déc.) le pont, ses adaptateurs et les polices sont gardés dans la tablette comme les pages (groupes « coquille », « ponts »,
            # « polices ») : une page de combat ne demande plus rien au réseau. La coquille elle-même (index.html, sw.js, vide.html) est
            # toujours redemandée au serveur : une mise en ligne arrive tout de suite.
            if '/' not in rel and rel != 'pont.js': continue
            haut = rel.split('/')[0] if '/' in rel else 'coquille'
            e = sha(p)[:16]; tout.update((rel + e).encode())
            man['pages'].setdefault(haut, []).append([rel, os.path.getsize(p), e])
    man['version'] = tout.hexdigest()[:12]
    for k in man['pages']: man['pages'][k].sort()
    json.dump(man, open(os.path.join(SITE, 'manifeste.json'), 'w'), separators=(',', ':'))
    tot = {k: (len(v), sum(x[1] for x in v)) for k, v in man['pages'].items()}
    for k, (n, o) in sorted(tot.items()): print('%-14s %4d fichiers %7.1f Mo' % (k, n, o / 1e6))
    print('version', man['version'], '— en tout %.1f Mo' % (sum(o for _, o in tot.values()) / 1e6))


if __name__ == '__main__':
    assembler()
