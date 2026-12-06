# mesure_acoups.py : les à-coups (une image bien plus longue que les autres) quand quelque chose apparaît pour la première fois.
# Romain, 5 déc., 18 h 59 : « des ralentissements quand les robots réparateurs arrivent ».
# Le jeu avance pas à pas (1/30 s), chaque image est vraiment dessinée, processeur ralenti ×6 ; on note les images longues, et ce que la carte
# graphique a dû préparer à ce moment-là (programmes de dessin, images envoyées). Une image longue = un gel à l'écran.
import sys, time
from playwright.sync_api import sync_playwright
SEUIL = 60.0   # (ms, processeur ÷6 : au-dessus, ça se voit)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1024, 'height': 768}, device_scale_factor=1); err = []
    pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.REP&&window.__essai.REP.modele&&window.__essai.armure.coup&&window.__essai.peutMain())'): break
        time.sleep(0.5)
    # (la page prépare d'avance ce qui apparaîtra plus tard, un morceau par tour d'écran : ici, sans carte graphique, elle ne fait que
    #  deux tours par seconde, il faut donc attendre qu'elle ait fini — sur un téléphone, c'est moins d'une seconde)
    for i in range(120):
        if pg.evaluate('!!(window.__essai.pretAChaud ? window.__essai.pretAChaud() : window.__essai.REP.chaud)'): break
        time.sleep(0.5)
    else: print('*** la préparation d\'avance n\'a pas fini en 60 s')
    time.sleep(1.0)
    pg.evaluate('window.__pilote = true; __essai.h.x = 12.6; __essai.h.y = 11.4; __essai.avancer(0.3)')
    cdp = pg.context.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 6})
    # (la préparation se fait DANS la même exécution que la mesure : entre deux exécutions la page se redessine toute seule, et ce qui
    #  vient d'apparaître serait préparé par la carte graphique sans être mesuré)
    suivre = """([prep, duree]) => { const E = __essai, r = E.rendu, gl = r.getContext(), out = []; let pire = 0, som = 0, n = 0; if (prep) (0, eval)(prep);
      for (let k = 0; k < Math.round(duree * 30); k++) { gl.finish(); const p0 = r.info.programs.length, x0 = r.info.memory.textures, a = performance.now(); E.avancer(1/30); r.render(E.scene, E.cam); gl.finish(); const d = performance.now() - a;
        som += d; n++; if (d > pire) pire = d; if (d > %f) out.push([+(k / 30).toFixed(2), Math.round(d), r.info.programs.length - p0, r.info.memory.textures - x0]); }
      return { moy: +(som / n).toFixed(1), pire: Math.round(pire), longues: out, prog: r.info.programs.length, tex: r.info.memory.textures }; }""" % SEUIL
    total = 0
    def scene(nom, prep, duree):
        global total
        m = pg.evaluate(suivre, [prep, duree]); total += len(m['longues'])
        print('%-44s moyenne %5.1f ms, pire %4d ms ; programmes %d, images %d' % (nom, m['moy'], m['pire'], m['prog'], m['tex']), flush=True)
        for L in m['longues']: print('      à %5.2f s : %4d ms (+%d programme, +%d image)' % tuple(L), flush=True)
    QUOI = sys.argv[1] if len(sys.argv) > 1 else 'tout'   # ('rep' : seulement les réparateurs ; 'tiers2' : mains, orbe, cristaux, vague, coup ; 'tiers3' : le troisième tiers et le sort)
    scene('rien de spécial', '', 1)
    if QUOI in ('rep', 'tout'):
        scene('RÉPARATEURS : la première arrivée (1)', '__essai.lancerReparateurs(1)', 2)
        scene('réparateurs : deux de plus', '__essai.lancerReparateurs(2)', 2.5)
        scene('réparateurs : ils lèvent la lanterne, le rayon', "for (let k = 0; k < 900 && !__essai.REP.actifs.some(r => r.etat === 'leve'); k++) __essai.avancer(1/30)", 3)
        scene('réparateurs : on en casse un', '__essai.casserReparateur(__essai.REP.actifs[0])', 4)
        scene('réparateurs : un remplaçant', '__essai.lancerReparateurs(1)', 3)
        scene('réparateurs : tous cassés', '__essai.REP.actifs.slice().forEach(r => __essai.casserReparateur(r))', 4)
        scene('réparateurs : trois nouveaux', '__essai.lancerReparateurs(2); __essai.lancerReparateurs(1)', 2.5)
        pg.evaluate('__essai.REP.actifs.slice().forEach(r => __essai.casserReparateur(r)); __essai.avancer(3.5)')
    if QUOI in ('tiers2', 'tout'):
        scene('MAIN GLACÉE : la première', "__essai.lancerMain('glace')", 5)
        scene('note de feu : contré', "__essai.lancer('feu')", 6)
        scene('MAIN BRÛLANTE jusqu\'à l\'explosion', "__essai.lancerMain('feu')", 11)
        scene('ORBE : elle tombe, on la laisse exploser', "__essai.lancerOrbe('or')", 12)
        scene('note glacée sur l\'armure', "__essai.lancer('glace')", 4)
        scene('CRISTAUX', "window.__tirage = [[4,6],[9,4.5],[15.5,6],[6,11],[12.5,10],[17,13]]; __essai.lancerCristaux()", 6)
        scene('VAGUE', "__essai.lancerVague && __essai.lancerVague()", 8)
        scene('COUP DE POING', "__essai.coupDePoing()", 5)
    if QUOI in ('tiers3', 'tout'):   # (6 décembre, 14 h : ce qui a été ajouté après l'essai de Romain — rubans de lumière, étincelles, cercle de l'orbe, bouclier à jauge)
        scene('SORT : la barre et le cercle de lancement', "__essai.lancer('feu')", 3)
        scene('TROISIÈME TIERS : les crevasses s\'ouvrent', "__essai.P2.reg.pisteur = 0; __essai.demarrerCombat(3, true); __essai.P2.prochaine = 999; __essai.T3.tR = __essai.T3.tC = __essai.T3.tD = 9999; __essai.h.protege = 999", 5)
        scene('LASER d\'une lanterne : le répit, puis il soigne', "__essai.armure.vie = 500; __essai.lancerRayon('or')", 6)
        scene('laser : on le coupe', "__essai.h.x = 4.4; __essai.h.y = 8.5", 6)
        scene('BOUCLIER : annoncé, il se remplit, il explose', "__essai.h.x = 12.6; __essai.h.y = 11.4; __essai.lancerCoque()", 10)
        scene('MAIN AU SOL', "__essai.lancerDoigts()", 4)
        scene('DANSE : trois explosions', "__essai.lancerDanse()", 7.5)
    print('images longues (plus de %d ms) : %d' % (SEUIL, total)); print('erreurs', err[:4]); b.close()
