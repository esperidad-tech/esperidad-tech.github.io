# table_des_sons.py <dossier de sortie> : la feuille des sons à valider (Romain, 7 déc., 15 h 29 : « tu pourrais me faire une sorte de tableau
# récapitulatif où il y a tous les sons et tu me décris ce qu'ils font rapidement. Et moi, je te mets soit refusé à refaire, soit validé »).
# Prend les sons prêts (site/sons, sons.json), leurs descriptions (outils/catalogue_sons.json) et les répliques de Grosbec
# (origine/voix-grosbec/repliques.json) ; écrit <sortie>/index.html et <sortie>/sons/ (copie des fichiers). Ses réponses vont dans la base
# de la page (collection « avis », un document par son : etat « ok » ou « refaire », note) : je les lis avec db_list.
import sys, os, json, shutil
ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.dirname(ICI)
out = sys.argv[1]; os.makedirs(os.path.join(out, 'sons'), exist_ok=True)
I = json.load(open(os.path.join(RAC, 'site/sons/sons.json'))); C = json.load(open(os.path.join(ICI, 'catalogue_sons.json')))
R = json.load(open(os.path.join(RAC, 'origine/voix-grosbec/repliques.json')))
def fichier(n): return n + ('.wav' if I[n].get('boucle') else '.mp3')
# (8 déc.) les sons refaits (ceux que Romain avait mis « à refaire ») prennent un nouveau nom dans la feuille (nom@8dec) : son ancien avis ne
# s'y colle pas, ils reviennent « à écouter », marqués « nouveau »
CHOIX = json.load(open(os.path.join(RAC, 'origine/sons-higgsfield/choix.json')))
NEUFS = {n for n, v in CHOIX.items() if v == 8}
# (9 déc.) les 69 bruitages recomposés façon ASMR (outils/sons_asmr.py) : encore un nouveau nom (nom@asmr), « nouveau »
try: ASMR = set(json.load(open(os.path.join(RAC, 'sons-asmr.json'))))
except Exception: ASMR = set()
def ligne(n, t, q):
    e = {'id': n, 'f': fichier(n), 't': t, 'q': q, 'd': I[n]['d']}
    if n in ASMR: e['id'] = n + '@asmr'; e['neuf'] = True
    elif n in NEUFS: e['id'] = n + '@8dec'   # (9 déc. : plus marqués « nouveau » ; leur nom reste, pour garder l'avis de Romain)
    return e
groupes = []
# (9 déc.) L'ESSAI DES SONS DE BANQUE (outils/banque_sons.py → choix-sons/feuille.json) : en tête de la feuille, chaque morceau de la rune de
# feu du Sage avec ses versions A (celle du jeu), B, C… — Romain choisit à l'oreille. Les versions de Mixkit ne sont pas dans git : s'il
# manque leurs fichiers (une autre session), elles ne sont pas listées.
BANQUE = {}
try:
    F = json.load(open(os.path.join(RAC, 'choix-sons/feuille.json'))); B = [s for s in F['sons'] if os.path.exists(os.path.join(RAC, s['de']))]
    for s in B: BANQUE[s['f']] = os.path.join(RAC, s['de'])
    groupes.append({'titre': F['titre'], 'sons': [{k: v for k, v in s.items() if k != 'de'} for s in B]})
except Exception: pass
for g in C['groupes']:
    groupes.append({'titre': g['titre'], 'sons': [ligne(n, t, q) for n, t, q in g['sons'] if n in I and not I[n].get('enleve')]})
voix = []
for groupe, L in R.items():
    for k, (nom, texte, jeu) in enumerate(L):
        n = 'voix-' + nom
        if n not in I or I[n].get('enleve'): continue
        e = {'id': n, 'f': n + '.mp3', 't': '« ' + texte + ' »', 'q': jeu[:1].upper() + jeu[1:] + '.', 'd': I[n]['d']}
        if k == 0: e['sous'] = C['voix'].get(groupe, groupe)
        voix.append(e)
# (8 déc. matin) sa nouvelle réplique, quand il revient après une minute de réparation (outils/voix_neuf.py)
for j, n in enumerate(k for k in ('voix-neuf1', 'voix-neuf2') if k in I):
    e = {'id': n, 'f': n + '.mp3', 't': '« Hop là ! Tout neuf… enfin, presque ! Hé hé. » (prise %d)' % (j + 1), 'q': '', 'd': I[n]['d']}
    if j == 0: e['sous'] = 'Il revient après une minute de réparation'
    voix.append(e)
groupes.append({'titre': 'La voix de Grosbec', 'sons': voix})   # (9 déc. : les bruitages d'abord, les voix après)
# (8 déc.) les cris sans paroles (outils/onomatopees.py) : une famille par sous-titre ; ce qu'on entend (à peu près) en gras
M = json.load(open(os.path.join(RAC, 'origine/voix-grosbec/onomatopees/morceaux.json')))
cris = []
for fam, (sous, quand) in C['cris'].items():
    ks = sorted((n for n in I if n.startswith('voix-' + fam) and n[5 + len(fam):].isdigit()), key=lambda n: int(n[5 + len(fam):]))
    for j, n in enumerate(ks):
        e = {'id': n, 'f': n + '.mp3', 't': C['crisEntendus'].get(n) or (sous + ' ' + n[5 + len(fam):]), 'q': '', 'd': I[n]['d']}
        if j == 0: e['sous'] = sous + ' — ' + quand[:1].lower() + quand[1:]   # (le moment, une fois par famille : pas répété sur chaque ligne)
        cris.append(e)
groupes.append({'titre': 'Les cris de Grosbec', 'sons': cris})
for g in groupes:
    for s in g['sons']: shutil.copy(BANQUE.get(s['f']) or os.path.join(RAC, 'site/sons', s['f']), os.path.join(out, 'sons', s['f']))
html = open(os.path.join(ICI, 'table-des-sons.html')).read().replace('/*DONNEES*/null', json.dumps({'groupes': groupes}, ensure_ascii=False).replace('<', '\\u003c'))
open(os.path.join(out, 'index.html'), 'w').write(html)
print(sum(len(g['sons']) for g in groupes), 'sons dans la feuille ;', sum(os.path.getsize(os.path.join(out, 'sons', f)) for f in os.listdir(os.path.join(out, 'sons'))) // 1024, 'ko')
