# zones_psd.py <dossier de l'essai> <dossier des calques (origine/nuit/romain/zones-coup : calque0 à calque3, de bas en haut du PSD, + boites.json)> : les deux zones du coup de poing, peintes par Romain dans Photoshop
# (« salle_combat.psd », envoyé le 28 novembre à 19 h 46 ; 4384 × 1872, la taille de sa peinture) :
#   - Calque 1 (sur l'image de l'explosion de gauche) : en rouge, là où le héros est touché par le coup de GAUCHE ; en vert, là où il ne risque rien ;
#   - Calque 3 (sur l'image des jaillissements de droite) : en rouge, là où il est touché par le coup de DROITE ;
#   - les socles des lanternes sont des trous.
# Chaque case du sol du jeu est regardée à l'endroit où elle tombe dans sa peinture (la caméra de la peinture) : rouge → dans la zone.
# Écrit site/nuit/coup.json (zones.gauche.zone, zones.droite.zone, leurs centres) et deux images de contrôle (le bord de la zone du jeu,
# en blanc, sur son calque).
import cv2, numpy as np, json, base64, math, sys
R, C = sys.argv[1], sys.argv[2]
NJ = json.load(open(f'{R}/site/nuit/nuit.json')); g = NJ['grille']; nx, ny, pas, x0 = g['nx'], g['ny'], g['pas'], g.get('x0', 0)
f, cx, cy, phi, camH, xoff, dmax = NJ['f'], NJ['cx'], NJ['cy'], NJ['phi'], NJ['camH'], NJ['xoff'], NJ['dmax']
s_, c_ = math.sin(phi), math.cos(phi)
def proj(X, Y):   # un point du sol du jeu -> sa place dans la peinture
    D = dmax - Y; Zr = -camH; zc = D * c_ - Zr * s_; yu = D * s_ + Zr * c_
    return cx + f * (X - xoff) / zc, cy - f * yu / zc
dec = lambda b: np.unpackbits(np.frombuffer(base64.b64decode(b), np.uint8))[:nx * ny].reshape(ny, nx)
libre = dec(g['libre'])
J = json.load(open(f'{R}/site/nuit/coup.json'))
for cote, calque, fond in (('gauche', 'calque2', 'calque0'), ('droite', 'calque3', 'calque1')):
    L = cv2.imread(f'{C}/{calque}.png', cv2.IMREAD_UNCHANGED); ox, oy = json.load(open(f'{C}/boites.json'))[calque]
    rouge = (L[..., 2] > 150) & (L[..., 1] < 110) & (L[..., 3] > 128); vert = (L[..., 1] > 150) & (L[..., 2] < 110) & (L[..., 3] > 128)
    z = np.zeros((ny, nx), np.uint8); hors = 0
    for j in range(ny):
        for i in range(nx):
            u, v = proj(x0 + (i + 0.5) * pas, (j + 0.5) * pas); u = int(round(u)) - ox; v = int(round(v)) - oy
            if 0 <= u < L.shape[1] and 0 <= v < L.shape[0]:
                if rouge[v, u]: z[j, i] = 1
                elif not vert[v, u] and libre[j, i]: hors += 1
            elif libre[j, i]: hors += 1
    avant = dec(J['zones'][cote]['zone'])
    print(cote, ': cases rouges', int(z.sum()), '(dont sur le sol libre', int((z & libre).sum()), ') ; avant', int(avant.sum()), '(libres', int((avant & libre).sum()), ') ; communes', int((z & avant & libre).sum()),
          '; cases libres ni rouges ni vertes :', hors)
    J['zones'][cote]['zone'] = base64.b64encode(np.packbits(z.flatten()).tobytes()).decode()
    yy, xx = np.where((z & libre) > 0); J['zones'][cote]['centre'] = [round(float(xx.mean() * pas + x0), 2), round(float(yy.mean() * pas), 2)]
    print('   centre', J['zones'][cote]['centre'], '(avant', json.load(open(f'{R}/site/nuit/coup.json'))['zones'][cote].get('centre'), ')')
    # contrôle : le bord de la zone du jeu (blanc) et l'ancienne (bleu) sur son calque + son image
    import os
    img = cv2.imread(f'{C}/{fond}.png' if os.path.exists(f'{C}/{fond}.png') else f'{C}/{fond}.jpg')[..., :3].copy(); ov = img.copy(); ov[oy:oy + L.shape[0], ox:ox + L.shape[1]][rouge] = (40, 40, 230); ov[oy:oy + L.shape[0], ox:ox + L.shape[1]][vert] = (40, 200, 40)
    img = cv2.addWeighted(img, 0.6, ov, 0.4, 0)
    for Zc, coul, ep in ((avant & libre, (255, 160, 60), 4), (z & libre, (255, 255, 255), 5)):
        m = np.zeros(img.shape[:2], np.uint8)
        for j in range(ny):
            for i in range(nx):
                if Zc[j, i]:
                    X, Y = x0 + i * pas, j * pas
                    cv2.fillConvexPoly(m, np.array([proj(X, Y), proj(X + pas, Y), proj(X + pas, Y + pas), proj(X, Y + pas)], np.int32), 1)
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(img, cs, -1, coul, ep)
    cv2.imwrite(f'/tmp/zone/psd-{cote}.jpg', cv2.resize(img[800:1872], None, fx=0.3, fy=0.3), [cv2.IMWRITE_JPEG_QUALITY, 88])
json.dump(J, open(f'{R}/site/nuit/coup.json', 'w'))
