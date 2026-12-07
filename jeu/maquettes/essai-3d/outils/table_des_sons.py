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
groupes = []
for g in C['groupes']:
    groupes.append({'titre': g['titre'], 'sons': [{'id': n, 'f': fichier(n), 't': t, 'q': q, 'd': I[n]['d']} for n, t, q in g['sons'] if n in I]})
voix = []
for groupe, L in R.items():
    for k, (nom, texte, jeu) in enumerate(L):
        n = 'voix-' + nom
        if n not in I: continue
        e = {'id': n, 'f': n + '.mp3', 't': '« ' + texte + ' »', 'q': jeu[:1].upper() + jeu[1:] + '.', 'd': I[n]['d']}
        if k == 0: e['sous'] = C['voix'].get(groupe, groupe)
        voix.append(e)
groupes.insert(0, {'titre': 'La voix de Grosbec', 'sons': voix})
for g in groupes:
    for s in g['sons']: shutil.copy(os.path.join(RAC, 'site/sons', s['f']), os.path.join(out, 'sons', s['f']))
html = open(os.path.join(ICI, 'table-des-sons.html')).read().replace('/*DONNEES*/null', json.dumps({'groupes': groupes}, ensure_ascii=False).replace('<', '\\u003c'))
open(os.path.join(out, 'index.html'), 'w').write(html)
print(sum(len(g['sons']) for g in groupes), 'sons dans la feuille ;', sum(os.path.getsize(os.path.join(out, 'sons', f)) for f in os.listdir(os.path.join(out, 'sons'))) // 1024, 'ko')
