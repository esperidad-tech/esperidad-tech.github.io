"""Où le héros est-il bloqué ? python3 ou_passe.py taverne [0|1]"""
import sys, json, subprocess, os; sys.path.insert(0,'/home/claude/village3d'); os.chdir('/home/claude/village3d')
import batiments, interieurs, salles; from shapely.geometry import Point; from shapely.ops import unary_union
q = sys.argv[1]; b = next(x for x in json.loads(subprocess.run(['node','hauteurs.js'],input='{"plan":1}',capture_output=True,text=True).stdout)['lieux'] if x['id']==q); b.update(colle_g=False,colle_d=False,bas=.3); F = batiments.FAIRE[q](b); L, P = interieurs.meubler(b, F.I)
for p in P:
    lib = p.c.buffer(-.33).difference(unary_union([o[0].buffer(.33) for o in p.b if o[1] < 1.75 and o[2] > .3])); G = sorted(getattr(lib,'geoms',[lib]), key=lambda g:-g.area); print(p.nom, 'zones libres', [round(g.area,1) for g in G][:6])
    for c in p.cibles: k = [i for i,g in enumerate(G) if g.buffer(.05).contains(Point(c))]; print('   cible', c, 'zone', k, '' if k else [o[3] for o in p.b if o[0].buffer(.33).contains(Point(c)) and o[2] > .3])
