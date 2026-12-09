# essais/parcours.py — l'enquête 10 d'un bout à l'autre, sur la machine (Chrome, sans écran) :
#   python3 essais/parcours.py [heros] [quatre|seul] [phase de départ]
# Il faut le serveur d'essai (serveur_essai.py) sur le port 8777, qui note chaque demande dans /tmp/e10-journal.txt.
# Vérifie : le téléchargement (pourcentage), l'écran GO de chaque phase, le combat qui part au GO, AUCUNE demande au serveur après GO,
# les cinématiques (images dans /tmp/e10-captures/), la fin : « Attends tes amis » + GO → écran noir.
import os, sys, time, json
from playwright.sync_api import sync_playwright
HEROS = sys.argv[1] if len(sys.argv) > 1 else 'barde'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'seul'
DEPART = int(sys.argv[3]) if len(sys.argv) > 3 else 1
IPAD = 'ipad' in sys.argv          # (comme un iPad : un film ne part que s'il a été lancé une fois pendant un toucher)
VICTOIRE = 'victoire' in sys.argv  # (la fin de la phase 1 « pour de vrai » : l'écran de victoire de la page, puis ▶)
REGLE = """(() => { const o = HTMLMediaElement.prototype.play; window.__geste = false;
  for (const ev of ['pointerdown', 'pointerup', 'click', 'touchend', 'keydown']) addEventListener(ev, () => { window.__geste = true; setTimeout(() => { window.__geste = false; }, 0); }, true);
  HTMLMediaElement.prototype.play = function () { if (!this.__debloqueIPAD && !window.__geste) return Promise.reject(new DOMException('refusé hors toucher', 'NotAllowedError'));
    this.__debloqueIPAD = true; const r = o.call(this); r.then(() => { this.__aJoue = true; }).catch(() => {}); return r; };
  const d = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, 'readyState');
  Object.defineProperty(HTMLMediaElement.prototype, 'readyState', { get() { const v = d.get.call(this); return this.__aJoue ? v : Math.min(v, 1); } }); })();"""
FAUX_GAIN = {   # (l'écran de victoire de chaque page de la phase 1, posé à la main)
  'barde': "document.getElementById('finTitre').textContent = 'Grosbec a mal à la tête !'; document.getElementById('fin').classList.remove('cache')",
  'sage': "document.getElementById('endTitle').textContent = 'Tu as tenu 10 minutes !'; document.getElementById('ovEnd').hidden = false",
  'alchimiste': "document.getElementById('fin-titre').textContent = 'Gagné !'; document.getElementById('fin').hidden = false",
  'pisteur': "document.getElementById('finCarte').innerHTML = '<h1>La garde est en miettes !</h1><button>Rejouer</button>'; document.getElementById('fin').classList.add('on')"}
URL = 'http://localhost:8777/brumeval/enquete10/?essai=1'
CAP = '/tmp/e10-captures'; os.makedirs(CAP, exist_ok=True)
JOURNAL = '/tmp/e10-journal.txt'
ok = []
def note(bon, quoi, detail=''):
    ok.append(bon); print(('   OK  ' if bon else '  RATÉ ') + quoi + ((' — ' + str(detail)) if detail != '' else ''), flush=True)
def demandes_depuis(t):
    L = []
    for l in open(JOURNAL):
        a, b = l.split(' ', 1)
        if float(a) >= t: L.append(b.strip())
    return L

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = b.new_context(viewport={'width': 900, 'height': 420})
    if IPAD: ctx.add_init_script(REGLE)
    pg = ctx.new_page(); err = []
    pg.on('pageerror', lambda e: err.append('page : ' + str(e)[:300]))
    pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' and 'favicon' not in m.text else None)
    E = pg.evaluate
    pg.goto(URL)
    pg.click('#heros [data-h="%s"]' % HEROS); pg.click('#modes [data-m="%s"]' % MODE)
    if DEPART != 1: pg.click('#phases [data-p="%d"]' % DEPART)
    t0 = time.time(); pg.click('#bJouer')
    vus = []
    def cadre():
        for f in pg.frames:
            if '/p1-' in f.url or '/p2' in f.url or '/p3/' in f.url: return f
        return None
    def attendre_go(n, limite=300):
        t = time.time(); dernier = None
        while time.time() - t < limite:
            f = cadre()
            if f:
                try:
                    v = f.evaluate("window.E10P ? [E10P.vue || '', E10P.progres(), E10P.etat()] : null")
                except Exception: v = None
                if v and v != dernier:
                    dernier = v
                if v and v[0] in ('go', 'tourne'): return f, v, time.time() - t
            pct = E("document.getElementById('nombre').textContent")
            if pct not in vus: vus.append(pct)
            time.sleep(0.25)
        return None, dernier, time.time() - t
    for n in range(DEPART, 4):
        f, v, d = attendre_go(n)
        note(f is not None, 'phase %d : l\'écran GO (%s)' % (n, v[0] if v else '?'), '%.1f s' % d)
        if n == DEPART: note(len(vus) > 3, 'le pourcentage avance pendant le chargement', ' '.join(vus[:6]) + ' … ' + ' '.join(vus[-3:]))
        if not f: break
        pg.screenshot(path='%s/phase%d-go.jpg' % (CAP, n), quality=70)
        # (9 déc.) un seul bouton, GO — sauf sur un appareil qui refuse de préparer ses films sans toucher (« ipad » : un premier ▶ jaune, puis GO)
        note(v[0] == 'go' or (IPAD and n > 1), 'phase %d : un seul bouton, GO%s' % (n, ' (ici : d\'abord le ▶ qui débloque les films)' if v[0] == 'tourne' else ''), v[0])
        if v[0] == 'tourne':
            f.click('#e10gobt'); t = time.time()
            while n > 1 and time.time() - t < 60 and f.evaluate('E10P.vue') != 'go': time.sleep(0.2)
        time.sleep(1)
        # (9 déc., Romain : « dès qu'on appuie, il y ait 0 seconde d'attente ») le jeu est-il déjà lancé derrière l'écran GO ? et combien de
        # temps le toucher de GO occupe-t-il la page (tout ce qui se fait d'un bloc dans ce toucher, avant qu'elle puisse redessiner) ?
        if v[0] != 'tourne' or n > 1:
            avant = f.evaluate("""(() => { const P = E10P; window.__goMs = null;
              const b = document.getElementById('e10gobt'); let t0 = 0;
              addEventListener('click', e => { if (e.target === b) { t0 = performance.now(); setTimeout(() => { window.__goMs = Math.round(performance.now() - t0); }, 0); } }, true);
              return { lance: !!P.arme, journal: P.journal.slice(-4) }; })()""")
            if n > 1 and n < 4: note(avant['lance'], 'phase %d : le jeu est déjà lancé derrière l\'écran GO' % n, avant['journal'])
            relus = f.evaluate("[E10P.relus || 0, E10P.journal.filter(l => /relu|redemand/.test(l)).slice(0, 4)]")
            note(relus[0] == 0, 'phase %d : aucun fichier relu pendant son chargement (rien n\'a traîné)' % n, relus if relus[0] else '')
            tgo = time.time(); f.click('#e10gobt')
            time.sleep(0.5)
            try: print('      le toucher de GO a occupé la page %s ms' % f.evaluate('window.__goMs'), flush=True)
            except Exception: pass
        else: tgo = time.time()
        time.sleep(7.5)
        etat = f.evaluate("""(() => { try {
          if (window.PH2) return { p2: PH2.etat, go: !!PH2.go, pause: enPause, heure: +(PH2.hor || 0).toFixed(1) };
          if (window.__essai && __essai.DEP) return { actif: __essai.P2.actif, phase: __essai.P2.phase, dep: __essai.DEP.ouvert, attente: !!__essai.P2.attente, heure: +(__essai.P2.hor || 0).toFixed(1) };
          if (window.__p3) return { etat: __p3.S && __p3.S.etat, combat: __p3.S && __p3.S.combat, reel: +(__p3.S && __p3.S.reel || 0).toFixed(1) };
          if (typeof G !== 'undefined' && G.etat) return { barde: G.etat };
          var b = document.getElementById('btnGo'); if (b) return { regles: document.getElementById('regles').className };
          return { autre: document.title }; } catch (e) { return { erreur: String(e) }; } })()""")
        bon = True
        if n == 2 and HEROS != 'pisteur': bon = bool(etat.get('actif')) and not etat.get('dep') and not etat.get('attente')   # (un seul GO : le combat est parti, l'écran de départ ne revient pas)
        if n == 2 and HEROS == 'pisteur': bon = etat.get('p2') not in (None, '', 'attente') and not etat.get('pause')
        if n == 3: bon = etat.get('etat') == 'combat'
        note(bon, 'phase %d : la page après GO (le combat est parti)' % n, etat)
        apres = [x for x in demandes_depuis(tgo) if not x.startswith('/brumeval/enquete10/sw.js')]   # (sauf la petite vérification du navigateur : sw.js a-t-il changé ?)
        note(len(apres) == 0, 'phase %d : aucune demande au serveur après GO' % n, apres[:8])
        pg.screenshot(path='%s/phase%d-jeu.jpg' % (CAP, n), quality=70)
        if VICTOIRE and n == 1:
            f.evaluate(FAUX_GAIN[HEROS]); time.sleep(2.6)
            vu = f.evaluate("!!document.querySelector('#e10suite.on')")
            note(vu, 'phase 1 : la victoire de la page, puis le bouton jaune ▶')
            pg.screenshot(path='%s/phase1-victoire.jpg' % CAP, quality=70)
            if vu: f.click('#e10suite', force=True)
        elif n == 2 and HEROS != 'pisteur':   # (8 déc. 19 h 52) la fin de la phase 2 pour de vrai : les explosions de l'armure, et à la grosse, la cinématique tout de suite
            E("(() => { const c = document.getElementById('cine'); new MutationObserver(() => { if (c.classList.contains('on') && !window.__tCine) window.__tCine = Date.now(); }).observe(c, { attributes: true }); })()")
            f.evaluate("(() => { const w = () => { if (__essai.P2.coupe) { top.__tCoupe = Date.now(); return; } requestAnimationFrame(w); }; w(); })()")
            f.evaluate("(() => { const P2 = __essai.P2; P2.tiers = 3; P2.phase = 'explose'; P2.transfoT = 0; })()")
            time.sleep(0.6); pg.screenshot(path='%s/phase2-explosions.jpg' % CAP, quality=70)
            # (le navigateur d'essai fait 3 images/s : les 1,5 s d'explosions y durent bien plus ; on mesure ce qui compte, le temps entre la
            # grosse explosion de la page — P2.coupe — et la cinématique de l'interface)
            t = time.time(); tc = None
            while time.time() - t < 40 and not E("document.getElementById('cine').classList.contains('on')"):
                if tc is None:
                    try:
                        if f.evaluate('!!(window.__essai && __essai.P2.coupe)'): tc = time.time()
                    except Exception: pass
                time.sleep(0.05)
            vu = E("document.getElementById('cine').classList.contains('on')")
            dms = E('window.__tCine && window.__tCoupe ? __tCine - __tCoupe : null')   # (mesuré dans le navigateur : la grosse explosion → la cinématique)
            # (le navigateur d'essai fait 1 à 3 images par seconde : chaque tâche attend la fin d'une image de 300 à 900 ms ; sur une tablette
            #  à 30-60 images/s, ce même chemin — le pont regarde toutes les 100 ms, puis prévient la coquille — prend une image ou deux)
            note(vu and dms is not None and dms < 1500, 'phase 2 : les explosions, puis la cinématique tout de suite', 'coupe → cinématique : %s ms (vu d\'ici : %s)' % (dms, '%.2f s' % (time.time() - tc) if tc else '?'))
        elif n == 2 and HEROS == 'pisteur':   # (8 déc. 21 h 08) le Pisteur : Grosbec vaincu, la rafale d'explosions dans son dos, puis la cinématique
            E("(() => { const c = document.getElementById('cine'); new MutationObserver(() => { if (c.classList.contains('on') && !window.__tCine) window.__tCine = Date.now(); }).observe(c, { attributes: true }); })()")
            print('      moteur :', f.evaluate("(() => { const M = window.__moteur; return M ? { SJ: !!(M.SJ && M.SJ.temple), tex: !!M.T_LUEUR, enfants: M.monde.children.length, son: typeof son, secousse: typeof secousse } : null; })()"))
            f.evaluate("(() => { const J = window.JEU, g = __moteur.SJ.temple.grosbec; J.P.x = g.x + J.DX; J.P.y = g.y + 2.6; })()"); time.sleep(2.5)   # (le Pisteur juste derrière lui, comme quand il vient de frapper)
            pg.screenshot(path='%s/phase2-explosions-avant.jpg' % CAP, quality=70)
            f.evaluate("(() => { top.__tFin = Date.now(); p2Victoire(); })()")
            vus = []
            for k in range(3):
                time.sleep(0.15); pg.screenshot(path='%s/phase2-explosions-%d.jpg' % (CAP, k), quality=70)
                try: vus.append(f.evaluate('__moteur.monde.children.length'))
                except Exception: break
            print('      objets dans la 3D, après chaque photo :', vus)
            t = time.time()
            while time.time() - t < 40 and not E("document.getElementById('cine').classList.contains('on')"): time.sleep(0.1)
            dms = E('window.__tCine && window.__tFin ? __tCine - __tFin : null')
            note(dms is not None and 2000 < dms < 6000, 'phase 2 (Pisteur) : la rafale d\'explosions, puis la cinématique', 'victoire → cinématique : %s ms' % dms)
        else: pg.click('#passer')
        time.sleep(0.8)
        for k, s in enumerate((1.5, 3.5, 5.5, 7.5)):
            time.sleep(s - (0 if k == 0 else (1.5, 3.5, 5.5, 7.5)[k - 1]))
            pg.screenshot(path='%s/cine%d-%d.jpg' % (CAP, n, k), quality=70)
    if all(ok):   # (22 h 35) la phase 4 : la maquette « Raban dans vos têtes », son chargement, le GO, la suite qui part
        t = time.time(); f4 = None
        while time.time() - t < 120:
            f4 = next((x for x in pg.frames if '/p4/' in x.url), None)
            try:
                if f4 and f4.evaluate("window.E10P && E10P.vue") == 'go': break
            except Exception as x: print('      (p4 :', str(x)[:120], ')')
            if int(time.time() - t) % 15 == 0: print('      (cadres :', [x.url[-50:] for x in pg.frames], E("document.getElementById('nombre').textContent"), ')')
            time.sleep(0.5)
        note(bool(f4) and f4.evaluate("E10P.vue") == 'go', 'la fin : la maquette « Raban dans vos têtes », son écran GO', '%.1f s' % (time.time() - t))
        pg.screenshot(path=CAP + '/fin-go.jpg', quality=70)
        tgo = time.time(); f4.click('#e10gobt'); time.sleep(4)
        st = f4.evaluate("(() => ({ tablettes: __fin.S.tabs.length, role: __fin.S.tabs[0] && __fin.S.tabs[0].role, scene: document.getElementById('scene').className, son: __fin.Son.ctx && __fin.Son.ctx.state, i: __fin.S.i }))()")
        note(st['tablettes'] == 1 and st['role'] == HEROS and 'on' in st['scene'], 'la fin : GO → la suite part (une tablette, mon héros)', st)
        apres = [x for x in demandes_depuis(tgo) if not x.startswith('/brumeval/enquete10/sw.js')]
        note(len(apres) == 0, 'la fin : aucune demande au serveur après GO', apres[:8])
        pg.screenshot(path=CAP + '/fin-noir.jpg', quality=70)
    note(not err, 'aucune erreur', err[:6])
    print('TOUT BON' if all(ok) else 'À REVOIR', '(%.0f s)' % (time.time() - t0))
    b.close()
