# construire.py : fabrique site/index.html depuis src/index.html (les durées des répliques, mesurées par voix.py, y sont recopiées).
# Ordre pour tout refaire : ./telecharger.sh (les répliques brutes de urls.txt) → python3 voix.py → python3 ambiance.py → python3 construire.py
import os, json
ICI = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(ICI, 'site', 'durees.json')))
h = open(os.path.join(ICI, 'src', 'index.html'), encoding='utf-8').read().replace('__DUREES__', json.dumps(d, sort_keys=True))
open(os.path.join(ICI, 'site', 'index.html'), 'w', encoding='utf-8').write(h)
manque = [n for n in list('v-' + k for k in d) + ['s-grave', 's-coeur', 's-souffle', 's-craque', 'son-v-defaite', 'son-explosion']
          if not os.path.exists(os.path.join(ICI, 'site', n + '.mp3'))]
print('site/index.html :', len(h) // 1024, 'Ko ;', len(d), 'répliques', '; MANQUE : ' + ', '.join(manque) if manque else '; rien ne manque')
