# Version 30 [Romain, 5 déc., 23 h 33 : « refais le combat du sage avec, comme pour tous les autres, la même salle […] les mêmes modèles
# que la discussion qui fait en ce moment le combat de l'alchimiste. Et il faut l'adapter au sage. »]
# Fabrique logic30.js à partir de logic28.js. LA FAÇON DE JOUER NE CHANGE PAS (runes, pages, builds, 10 minutes). Une seule règle bouge,
# à cause des nouveaux modèles : les golems filmés n'existent que DE FACE (ils marchent vers nous). Ils ne peuvent donc plus arriver par
# le bas de l'écran (ils marcheraient à reculons). Dans le temple, ils sortent de PORTAILS :
#   - côté 0 (« le fond ») : deux portails au fond du parvis, à gauche et à droite de Grosbec (les deux portes de bronze d'avant) ;
#   - côté 2 (avant : « le bas ») : au fond, devant Grosbec — depuis la version 31, DEUX portails, à sa gauche et à sa droite (un seul,
#     au milieu, le cachait : il est maintenant plus petit, juste au-dessus de la salle) ;
#   - côtés 1 et 3 (la droite, la gauche) : deux portails de chaque côté, un vers le fond, un vers nous (avant : tout le long du bord).
# Le nombre de golems, leurs vies, les vagues, les pages : rien d'autre ne change.
import os
ici = os.path.dirname(os.path.abspath(__file__)); base = os.path.dirname(ici)
s = open(os.path.join(base, 'logic28.js'), encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a)); s = s.replace(a, b)

rep("// Le Sage contre Grosbec — maquette 19 :", "// Le Sage contre Grosbec — maquette 30 (le temple : les golems sortent de portails, au fond et sur les côtés ; plus par le bas) ; avant, maquette 19 :")
# les portails
rep("""  function spawn(s, type, side, twin) {
    const T = TYPES[type], sd = side ?? Math.floor(rng(s) * 4), p = twin ?? rng(s) * 820 + 40, m = -30;
    const xy = [[porte(p), 30], [W - m, p], [p, H - m], [m, p]][sd], hp = T.hp + bonusHp(s, type);""",
"""  // version 30 (le temple) : les portails. fond : les deux du fond (x) ; milieu : les deux de devant Grosbec, à sa gauche et à sa droite (x) ; cote : les deux de chaque
  // côté (y) ; large : jusqu'où un golem sort à côté du milieu de son portail
  const PORTAILS = { fond: [150, 750], milieu: [315, 585], cote: [230, 640], large: 70, y: 30 };
  const coteY = p => { const i = p < 450 ? 0 : 1, v = Math.max(0, Math.min(1, (p - (i ? 450 : 40)) / 410)); return PORTAILS.cote[i] - PORTAILS.large + v * 2 * PORTAILS.large; };
  function spawn(s, type, side, twin) {
    const T = TYPES[type], sd = side ?? Math.floor(rng(s) * 4), p = twin ?? rng(s) * 820 + 40, m = -30;
    const xy = [[porte(p), PORTAILS.y], [W - m, coteY(p)], [PORTAILS.milieu[p < 450 ? 0 : 1] - 30 + (Math.max(0, Math.min(1, (p - 40) / 820)) * 2 % 1) * 60, PORTAILS.y], [m, coteY(p)]][sd], hp = T.hp + bonusHp(s, type);""")
rep("const NOMS = ['par le haut', 'par la droite', 'par le bas', 'par la gauche'];", "const NOMS = ['par le fond', 'par la droite', 'devant Grosbec', 'par la gauche'];")
rep("k === 4 ? `Grosses vagues de tous les côtés : ${n} golems chacune !`", "k === 4 ? `Tous les portails s’ouvrent : ${n} golems chacun !`")
rep("return { W, H, CFG, TYPES, GROS, SYMS, CODES, ORDER, POSTE, HEART, PORTES, CARDS,", "return { W, H, CFG, TYPES, GROS, SYMS, CODES, ORDER, POSTE, HEART, PORTES, PORTAILS, CARDS,")
# les mots : le frondeur est devenu le mortier (les golems filmés) ; le parvis du temple n'a pas de murs
s = s.replace('frondeurs', 'mortiers').replace('frondeur', 'mortier')
rep("say(s, 'Le triangle d’or ! Tous contre les murs !', 2.5);", "say(s, 'Le triangle d’or ! Tous au bord du parvis !', 2.5);")
open(os.path.join(base, 'logic30.js'), 'w', encoding='utf8').write(s)
print('logic30.js écrit :', len(s), 'caractères')
