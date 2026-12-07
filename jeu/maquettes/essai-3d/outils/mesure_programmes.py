# Combien de « programmes de dessin » la carte graphique doit-elle préparer EN COURS DE JEU pour ce qui a été ajouté le 6 décembre à 14 h ?
# (un programme préparé en plein jeu = un gel de l'image ; il doit y en avoir zéro : tout est préparé au chargement)
import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:200]))
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(300):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.coup&&window.__essai.CP.zones&&window.__essai.pretAChaud())'): break
        time.sleep(0.5)
    time.sleep(2)
    E = pg.evaluate
    E("window.__pilote = true; __essai.avancer(0.3)")
    voir = """([prep, duree]) => { const E = __essai, r = E.rendu; r.render(E.scene, E.cam); const p0 = r.info.programs.length; (0, eval)(prep); for (let k = 0; k < Math.round(duree * 10); k++) { E.avancer(0.1); r.render(E.scene, E.cam); } return [p0, r.info.programs.length]; }"""
    total = 0
    def scene(nom, prep, duree):
        global total
        a, z = E(voir, [prep, duree]); total += z - a; print('%-62s programmes : %d → %d %s' % (nom, a, z, '' if z == a else '   *** %d de plus' % (z - a)), flush=True)
    scene('un sort (barre, bouton, cercle sous le héros)', "__essai.lancer('feu')", 3)
    scene('les cristaux de trois couleurs et les rochers (7 déc. après-midi) ; le héros sonné', "__essai.h.protege = 99; __essai.lancerCristaux(); __essai.avancer(2.4); __essai.etourdir(1.8)", 6)
    scene('le coup de poing au centre (7 déc. : l\'explosion redessinée devant le héros)', "__essai.h.x = 10.4; __essai.h.y = 13; __essai.h.protege = 99; __essai.coupDePoing('centre')", 6)
    scene('deuxième tiers : une orbe (ombre, anneau, fil, colonne), deux impulsions', "__essai.demarrerCombat(2, true); __essai.P2.prochaine = 999; __essai.h.protege = 999; __essai.lancerOrbe('or')", 12)
    scene('une deuxième orbe, rouge, portée ; la mauvaise lanterne', "window.__orbe = [8, 5]; __essai.lancerOrbe('rouge'); __essai.avancer(1.2); __essai.h.x = 8; __essai.h.y = 5; __essai.avancer(0.3); __essai.h.x = 2.6; __essai.h.y = 15.4", 4)
    scene('troisième tiers', "__essai.retirerOrbe(); __essai.avancer(0.5); __essai.P2.tiers = 2; __essai.tiersSuivant(); __essai.P2.prochaine = 999; __essai.T3.tR = __essai.T3.tC = __essai.T3.tD = 9999", 5)
    scene('le laser : répit, soin (lumière verte, étincelles, « + »)', "__essai.h.x = 14; __essai.h.y = 12; __essai.armure.vie = 400; __essai.lancerRayon('or')", 7)
    scene('le laser coupé', "__essai.h.x = 4.4; __essai.h.y = 8.5", 5)
    scene('le bouclier : annonce, jauge, fissures, explosion', "__essai.h.x = 12.6; __essai.h.y = 11.4; __essai.lancerCoque(); __essai.avancer(2); __essai.blesserArmure(20)", 8)
    scene('la main au sol', "__essai.lancerDoigts()", 4)
    scene('la danse (trois explosions)', "__essai.lancerDanse()", 7.5)
    print('programmes préparés en cours de jeu : %d' % total, '| erreurs', err[:3]); b.close()
