# (v19) recopie dans regles.js (var CORBEAUX) les vidéos du corbeau de v19/videos.json : leur nom, là où il se pose, les quarts touchés
# (ceux à moins de 1,5 m de là où il se pose : 0 la lanterne, 1 la statue, 2 la fontaine, 3 l'arbre ; la coupe : x = 12, y = 10,3)
import json, os, re
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(ICI, '..', 'src', 'regles.js')
CT = json.load(open(os.path.join(ICI, 'videos.json'))); GARDE = json.load(open(os.path.join(ICI, 'gardees.json')))
def hors(x, y, q):
    dx = max(0, x - 12) if q in (0, 3) else max(0, 12 - x); dy = max(0, y - 10.3) if q in (0, 1) else max(0, 10.3 - y)
    return (dx * dx + dy * dy) ** 0.5
lignes = []
for n in GARDE:
    t = CT['piques'][n]; q = CT.get('quarts', {}).get(n) or [k for k in range(4) if hors(t["x"], t["y"], k) < 1.5]   # (v20) ou les quarts donnés à la main
    lignes.append(f"  {{n: '{n}', x: {t['x']}, y: {t['y']}, q: {q}}}")
s = open(R).read(); a = s.index('var CORBEAUX = [') + len('var CORBEAUX = ['); b = s.index('\n];', a)
s = s[:a] + '\n' + ',\n'.join(lignes) + s[b:]; open(R, 'w').write(s)
print('\n'.join(lignes))
