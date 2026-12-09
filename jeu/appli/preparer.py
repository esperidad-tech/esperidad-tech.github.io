#!/usr/bin/env python3
# preparer.py — le jeu pour l'appli (jeu/appli ; Romain, 9 décembre 2026, 23 h 22 : « Ok, vas-y, crée-moi l'application »).
#
#   python3 jeu/appli/preparer.py <le site de l'enquête 10> <www>
#
# <le site> : le dossier brumeval/enquete10 de la branche main (ce qui est en ligne), ou jeu/enquete10/site (assembler.py) — c'est le
# MÊME jeu. <www> : ce que l'appli emporte (refait à chaque fois). Le site n'est jamais changé : seule la copie de l'appli est retouchée.
#
# Les retouches (chacune doit trouver sa place exactement une fois, sinon on s'arrête : la page a changé, revoir la retouche ici) :
#  1. appli.js en tête de la coquille et de chaque page de combat (voir web/appli.js : fetch, retour d'une pause, sens de l'écran) ;
#  2. la coquille ne télécharge plus rien : tous les fichiers sont dans le téléphone (demarrer() ouvre la phase tout de suite) ;
#  3. la phase 3 lit ses films directement depuis le téléphone, sans les garder en mémoire (avant : ses 33 films, 155 Mo, en entier
#     dans la mémoire de la page, pour ne rien attendre du réseau — sans objet dans l'appli, et sans doute ce qui faisait lâcher l'iPhone) ;
#  4. les polices sont dans l'appli (plus rien n'est demandé à Google : sans internet, une page ne reste pas bloquée sur sa police).
import os, re, shutil, sys

ICI = os.path.dirname(os.path.abspath(__file__))
POLICES = os.path.join(ICI, 'polices')   # (les mêmes que la branche brumeval-e10-chargement : @fontsource, licence OFL)

def une_fois(texte, avant, apres, ou):
    n = texte.count(avant)
    if n != 1: raise SystemExit('RETOUCHE IMPOSSIBLE dans %s : « %s » s\'y trouve %d fois (il en faut une) — la page a changé, revoir preparer.py' % (ou, avant[:80], n))
    return texte.replace(avant, apres)

def une_fois_re(texte, motif, remplace, ou):
    l = list(re.finditer(motif, texte))
    if len(l) != 1: raise SystemExit('RETOUCHE IMPOSSIBLE dans %s : le motif « %s » s\'y trouve %d fois (il en faut une) — revoir preparer.py' % (ou, motif[:80], len(l)))
    m = l[0]
    return texte[:m.start()] + m.expand(remplace) + texte[m.end():], m

# ---------- les polices (comme sur la branche brumeval-e10-chargement, assembler.py) ----------
LATIN = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'
ECRAN_GO = {'Cinzel': {900}, 'Nunito': {400, 900}}   # (ce qu'écrit l'écran « Attends tes amis ! » du pont, dans chaque page)
def style_polices(familles, prefixe):
    r = []
    for fam in sorted(familles):
        for poids in sorted(familles[fam]):
            f = '%s-latin-%d-normal.woff2' % (fam.lower().replace(' ', '-'), poids)
            if not os.path.isfile(os.path.join(POLICES, f)): raise SystemExit('POLICE MANQUANTE : %s (jeu/appli/polices/)' % f)
            r.append("@font-face{font-family:'%s';font-style:normal;font-weight:%d;font-display:swap;src:url(%s%s) format('woff2');unicode-range:%s}" % (fam, poids, prefixe, f, LATIN))
    return '<style>/* les polices, dans l\'appli (preparer.py) */\n' + '\n'.join(r) + '\n</style>'
def familles_google(href):
    F = {}
    for m in re.finditer(r'family=([^&:"\']+)(?::wght@([0-9;]+))?', href.replace('&amp;', '&')):
        F.setdefault(m.group(1).replace('+', ' '), set()).update(int(x) for x in (m.group(2) or '400').split(';'))
    return F
def polices_locales(html, prefixe, apres=None):
    F = {k: set(v) for k, v in ECRAN_GO.items()}
    liens = list(re.finditer(r'<link\b[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>\s*', html))
    for m in liens:
        if 'stylesheet' in m.group(0):
            for fam, poids in familles_google(m.group(0)).items(): F.setdefault(fam, set()).update(poids)
    style = style_polices(F, prefixe)
    if not liens:
        if apres and apres in html: return html.replace(apres, apres + style, 1)
        return html
    for k, m in enumerate(reversed(liens)): html = html[:m.start()] + (style + '\n' if k == len(liens) - 1 else '') + html[m.end():]
    if 'fonts.googleapis.com' in html or 'fonts.gstatic.com' in html: raise SystemExit('une police de Google reste dans une page')
    return html

# ---------- les retouches ----------
TETE_COQUILLE = '<script>window.E10_APPLI = true;</script><script src="appli.js"></script>'

def coquille(html):
    m = re.search(r'<meta\s+charset[^>]*>', html, re.I)
    if not m: raise SystemExit('la coquille n\'a plus son <meta charset>')
    html = html[:m.end()] + '\n' + TETE_COQUILLE + html[m.end():]
    # 2. plus de téléchargement : la phase s'ouvre tout de suite (son propre pourcentage, de 0 à 100 %)
    html = une_fois(html, '  preparerBoite().then(function (sw) {',
                    '  if (window.E10_APPLI) { Cine.charger(); ouvrirPhase(E.phase, false); return; }   // (l\'appli : tout est déjà dans le téléphone — jeu/appli/preparer.py)\n'
                    '  preparerBoite().then(function (sw) {', 'la coquille (demarrer)')
    return polices_locales(html, 'polices/')

def page(html, nom):
    # 1. appli.js juste après le pont et l'adaptateur de la page
    html, m = une_fois_re(html, r'<script src="\.\./ponts/[a-z0-9-]+\.js"></script>', r'\g<0><script src="../appli.js"></script>', nom)
    if nom == 'p3':
        # 3. les films de la phase 3 : l'adresse du fichier, plus le fichier entier en mémoire. Le code est compacté (les noms changent à
        #    chaque refonte de la page) : on retrouve les morceaux par leur forme. video(src, boucle, …) lisait le film par lire(src, 'video/mp4'),
        #    puis s.src = URL.createObjectURL(le film) ; maintenant, dans l'appli : s.src = src, et le film compte comme reçu (le pourcentage).
        html, m1 = une_fois_re(html, r'([\w$]+)\(([\w$]+),"video/mp4"\)\.then\(([\w$]+)=>\{', r'(window.E10_APPLI?Promise.resolve(null):\1(\2,"video/mp4")).then(\3=>{', nom + ' (lecture des films)')
        src, film = m1.group(2), m1.group(3)
        _, m2 = une_fois_re(html, r'([\w$]+)=\{recu:\{\},total:window\.TAILLES\|\|\{\}\}', r'\g<0>', nom + ' (le pourcentage)')
        prog = m2.group(1)
        html, _ = une_fois_re(html, r'([\w$]+)\.src=URL\.createObjectURL\(' + re.escape(film) + r'\),\1\.load\(\)',
                              r'\1.src=' + film + r'?URL.createObjectURL(' + film + r'):(' + prog + r'.recu[' + src + r']=' + prog + r'.total[' + src + r']||0,' + src + r'),\1.load()', nom + ' (le film dans sa vidéo)')
    return polices_locales(html, '../polices/', apres='<script src="../appli.js"></script>')

def preparer(site, www):
    if not os.path.isfile(os.path.join(site, 'index.html')) or not os.path.isfile(os.path.join(site, 'pont.js')):
        raise SystemExit('%s n\'est pas le site de l\'enquête 10 (index.html, pont.js)' % site)
    if os.path.isdir(www): shutil.rmtree(www)
    shutil.copytree(site, www, ignore=shutil.ignore_patterns('.git', 'sw.js'))   # (pas de « service worker » dans l'appli)
    shutil.copy2(os.path.join(ICI, 'web', 'appli.js'), os.path.join(www, 'appli.js'))
    os.makedirs(os.path.join(www, 'polices'), exist_ok=True)
    for f in os.listdir(POLICES):
        if f.endswith('.woff2'): shutil.copy2(os.path.join(POLICES, f), os.path.join(www, 'polices', f))
    p = os.path.join(www, 'index.html')
    h = coquille(open(p, encoding='utf8').read()); open(p, 'w', encoding='utf8').write(h)   # (lire d'abord : ouvrir en écriture vide le fichier)
    pages = []
    for d in sorted(os.listdir(www)):
        p = os.path.join(www, d, 'index.html')
        if os.path.isfile(p):
            h = open(p, encoding='utf8').read()
            if '../pont.js' not in h: continue
            h = page(h, d); open(p, 'w', encoding='utf8').write(h); pages.append(d)
    if 'p3' not in pages: raise SystemExit('la phase 3 (p3) n\'a pas été retouchée')
    # plus rien ne doit être demandé à Google
    for rac, _, fs in os.walk(www):
        for f in fs:
            if f.endswith('.html') and 'fonts.googleapis.com' in open(os.path.join(rac, f), encoding='utf8', errors='replace').read():
                raise SystemExit('une police de Google reste dans ' + os.path.join(rac, f))
    taille = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(www) for f in fs)
    print('www prêt : la coquille + %d pages (%s) — %.1f Mo' % (len(pages), ', '.join(pages), taille / 1e6))

if __name__ == '__main__':
    if len(sys.argv) != 3: raise SystemExit(__doc__ or 'preparer.py <site> <www>')
    preparer(sys.argv[1], sys.argv[2])
