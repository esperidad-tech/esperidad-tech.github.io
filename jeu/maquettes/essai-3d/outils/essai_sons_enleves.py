# essai_sons_enleves.py : les sons que Romain a marqués « à refaire » sont enlevés (7 déc., 23 h 08 : « tu refais pas, c'est moi qui vais
# refaire, mais par contre tu les enlèves »). Chaque moment du combat est joué : ceux dont le son est enlevé doivent se taire (pas d'ancien son
# fabriqué à leur place) ; ceux qu'il a gardés jouent leur vrai son.
import time, json
from playwright.sync_api import sync_playwright
MOMENTS = [('saut', '{}'), ('atterrir', '{}'), ('soin', '{}'), ('blesse', '{}'), ('mort', '{}'), ('releve', '{}'), ('combat', '{}'), ('victoire', '{}'), ('tiers2', '{}'), ('tiers3', '{}'),
  ('orbe', '{}'), ('orbePrise', '{}'), ('orbePose', '{}'), ('orbeBonne', '{}'), ('orbeMauvaise', '{}'), ('impulsion', '{}'), ('reparateur', '{}'), ('reparateurRayon', '{}'), ('reparateurCasse', '{}'),
  ('servo', '{}'), ('coque', '{}'), ('coqueAnnonce', '{}'), ('coqueBat', '{u:0.5}'), ('coqueCasse', '{}'), ('coqueExplose', '{}'), ('doigts', '{}'), ('doigtsBoum', '{}'), ('danse', '{}'), ('anneaux', '{}'),
  ('bulle', '{}'), ('contre', '{}'), ('coupAnnonce', '{}'), ('coupImpact', '{}'), ('coupFissures', '{jusqua:1}'), ('coupBoum', '{}'), ('cristauxAppel', '{}'), ('cristalChute', '{}'), ('cristalCraque', '{}'),
  ('cristalBrise', '{}'), ('rocheImpact', '{}'), ('chuteSiffle', '{jusqua:0.5}'), ('pasRobot', '{}'), ('vague', '{}'), ('vagueAnnonce', '{}'), ('crevasses', '{}'), ('tic', '{}'), ('fin', '{}'),
  ('rayonCoupe', '{}'), ('soinArmure', '{}'), ('main', "{q:'glace'}"), ('main', "{q:'feu'}"), ('eclate', "{q:'glace'}"), ('eclate', "{q:'feu'}"),
  ('impact', "{q:'glace',sur:'armure'}"), ('impact', "{q:'feu',sur:'armure'}"), ('impact', "{q:'feu',sur:'bulle'}"), ('impact', "{q:'glace',sur:'cristal'}"),
  ('charge', "{q:'feu',d:1.5}"), ('part', "{q:'feu'}"), ('charge', "{q:'glace',d:1.5}"), ('part', "{q:'glace'}"), ('coupe', '{}')]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    err = []
    for q in ('barde', 'sage', 'alchimiste'):
        pg = b.new_page(viewport={'width': 844, 'height': 390}); pg.on('pageerror', lambda e: err.append(str(e)[:300]))
        pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('%s')" % q); E = pg.evaluate
        for i in range(300):
            if E('!!(window.__essai&&window.__essai.pret)'): break
            time.sleep(0.5)
        E('window.__pilote = true; __essai.sonInit()')
        for i in range(500):
            if E('__essai.SONS.aCharger > 0 && __essai.SONS.charges >= __essai.SONS.aCharger'): break
            time.sleep(0.5)
        print('==', q, 'sons chargés :', E('[__essai.SONS.charges, __essai.SONS.aCharger]'), flush=True)
        for nom, o in MOMENTS: E("__essai.son('%s', %s)" % (nom, o)); time.sleep(0.12)
        E("__essai.sonBoucle && __essai.sonBoucle('rayon', {d: 2})"); time.sleep(0.1)
        r = E('({ vrais: __essai.SONS.vrais, enleves: __essai.SONS.enleves, fabriques: __essai.SONS.fabriques })')
        print('   joués (vrais sons) :', ' '.join(sorted(r['vrais'])))
        print('   tus (enlevés)      :', ' '.join(sorted(r['enleves'])))
        print('   fabriqués          :', ' '.join(sorted(r['fabriques'])) or '(aucun)', flush=True)
        pg.close()
    print('erreurs', err[:6]); b.close()
