# essai_bris_reel.py [tours] : le bris des cristaux EN TEMPS RÉEL (les vidéos jouent vraiment, comme sur la tablette de Romain).
# À chaque image dessinée, on lit la couleur de l'écran au milieu de chaque cristal : on voit tout de suite s'il disparaît une image
# (Romain, 5 déc. : « il y a une image où le cristal disparaît »). On enchaîne plusieurs tours (cristaux, vague, bris) : le défaut ne vient
# qu'à partir du deuxième, quand le film du bris a déjà servi.
import sys, time, json
from playwright.sync_api import sync_playwright
tours = int(sys.argv[1]) if len(sys.argv) > 1 else 2
TIRAGE = [[5.0, 9.0], [8.6, 13.2], [12.6, 8.2], [15.8, 12.6], [10.4, 16.2], [17.6, 6.6]]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 520, 'height': 240}, device_scale_factor=1); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:200]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("window.__sansImage0 = %s; window.__tirage = %s; choisir('barde')" % ('true' if 'sans' in sys.argv else 'false', json.dumps(TIRAGE)))
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret)'): break
        time.sleep(0.5)
    time.sleep(1.5)
    pg.evaluate("""(() => { const E = __essai, r = E.rendu, gl = r.getContext(), T3 = E.THREE, v = new T3.Vector3(), px = new Uint8Array(4), o = r.render.bind(r); window.__sonde = []; window.__tour = 0;
      r.render = (s, c) => { o(s, c); if (s !== E.scene) return; const vg = E.vague, W = gl.drawingBufferWidth, H = gl.drawingBufferHeight, t = performance.now();
        for (const k of vg.actifs) { if (k.etat === 'tache' || k.etat === 'chute' || k.etat === 'fini') continue; const u = k.mesh.material.uniforms;
          k.mesh.updateWorldMatrix(true, false); v.set(0, 1.25, 0).applyMatrix4(k.mesh.matrixWorld).project(E.cam); const x = Math.round((v.x + 1) / 2 * W), y = Math.round((v.y + 1) / 2 * H);
          gl.readPixels(x, y, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const im = u.t.value.image;
          __sonde.push([__tour, Math.round(t), k.k, k.etat, +k.tb.toFixed(3), im && im.tagName === 'VIDEO' ? 'film ' + im.currentTime.toFixed(3) + (im.seeking ? ' (cherche)' : '') : 'image', +u.op.value.toFixed(2), px[0], px[1], px[2]]); } }; })()""")
    four = {}
    for tour in range(tours):
        pg.evaluate('window.__tour = %d' % tour); pg.click('#bEnchaine'); t0 = time.time(); parti = False
        while time.time() - t0 < 60:
            n, t = pg.evaluate('[__essai.vague.actifs.length, __essai.vague.t]')
            if n > 0: parti = True
            if parti and n == 0: break
            if t > 1.6 and t < 4.5: four[tour] = max(four.get(tour, 0), pg.evaluate('(() => { let n = 0; __essai.scene.traverse(o => { if (o.visible && o.material && o.material.uniforms && o.material.uniforms.cache) n++; }); return n; })()'))
            time.sleep(0.25)
        time.sleep(4.5)   # (le coup de poing qui suit)
    S = pg.evaluate('__sonde'); print(len(S), 'mesures ; erreurs', err[:4], '; panneaux de la fournaise vus par tour :', four); b.close()
json.dump(S, open('/tmp/v6/sonde.json', 'w'))
# pour chaque tour et chaque cristal : les images autour du début du bris, et les « trous » (le cristal qui n'est plus là, puis revient)
def clair(r, g, b): return max(r, g, b)
for tour in range(tours):
    for k in range(6):
        L = [m for m in S if m[0] == tour and m[2] == k]
        if not L: continue
        i0 = next((i for i, m in enumerate(L) if m[3] == 'brise'), None)
        if i0 is None: print('tour', tour, 'cristal', k, ': pas de bris vu'); continue
        ref = [m[7:10] for m in L[max(0, i0 - 6):i0]]; rm = [sum(c[j] for c in ref) / max(1, len(ref)) for j in range(3)]
        trous = [(i - i0, m[4], m[5], m[7:10]) for i, m in enumerate(L[i0:i0 + 12], i0) if (m[5] == 'image' or float(m[5].split(' ')[1]) < 0.9) and sum(abs(m[7 + j] - rm[j]) for j in range(3)) > 30]
        ips = 1000 * (len(L) - 1) / max(1, L[-1][1] - L[0][1])
        print("tour %d cristal %d : planté %s ; %d image(s) où il n'est plus là dans les 12 premières du bris %s ; %.0f images/s" % (tour, k, [round(x) for x in rm], len(trous), trous[:3], ips))
        if k == 0 and tour > 0: [print('      ', m[1] - L[i0][1], 'ms', m[3], 'tb', m[4], m[5], 'op', m[6], m[7:10]) for m in L[max(0, i0 - 3):i0 + 8]]
