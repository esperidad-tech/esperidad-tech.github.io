# Les découpes FAITES À LA MAIN PAR ROMAIN dans Photoshop (28 novembre, 17 h 57 ; la cage de gauche ajoutée à 18 h 20 :
# salle-pisteur-a-detourer_1.psd ; le sol où il marche, en vert, à 19 h 01 : salle-pisteur-a-detourer_2.psd).
# Un calque par objet, posé pile sur la peinture redressée (nuit2-droite.png, 4384 x 1872).
# Ce script range chaque calque dans origine/salle-pisteur/detourages/<objet>.png (la transparence du calque, en gris).
#   python3 detourages.py chemin/vers/salle-pisteur-a-detourer.psd        (à lancer depuis outils/salle-pisteur)
# (il faut psd-tools : pip install psd-tools)
import sys, os, numpy as np, cv2
from psd_tools import PSDImage

CALQUES = {
 'Calque 1': 'mur_bas_gauche',      # le mur du bas à gauche : baignoire, poteau et brasero, blocs, côté de l'escalier
 'Calque 2': 'mur_bas_droite',      # le mur du bas à droite : côté de l'escalier, blocs, brasero, caisse du coin, baignoire
 'Calque 3': 'cage_d', 'Calque 4': 'fontaine_d', 'Calque 5': 'gravats_d_vase', 'Calque 6': 'comptoir_d',
 'Calque 7': 'pilier_fd_d', 'Calque 8': 'pilier_av_d', 'Calque 9': 'chariot', 'Calque 10': 'caisse_av_d',
 'Calque 11': 'muret_d', 'Calque 12': 'pan_d', 'Calque 13': 'muret_g', 'Calque 14': 'caisse_av_g',
 'Calque 15': 'pilier_av_g', 'Calque 16': 'pan_g', 'Calque 17': 'gravats_pan_g', 'Calque 18': 'tonneaux',
 'Calque 19': 'pilier_fd_g_caisse', 'Calque 20': 'bric_a_brac', 'Calque 21': 'comptoir_g', 'Calque 22': 'tonneaux_fd_d',
 'Calque 23': 'gravats', 'Calque 24': 'fontaine_g',
 'Calque 25': 'fleurs_jardiniere_g', 'Calque 26': 'fleurs_jardiniere_d',   # le haut des fleurs des deux jardinières
 'Calque 27': 'cage_g',             # ajouté par Romain à 18 h 20 (salle-pisteur-a-detourer_1.psd)
 'Calque 28': 'sol_marche',         # le sol où il marche, peint en vert par Romain à 19 h 01 (salle-pisteur-a-detourer_2.psd)
}
if __name__ == '__main__':
    psd = PSDImage.open(sys.argv[1]); W, H = psd.width, psd.height
    OUT = '../../origine/salle-pisteur/detourages/'; os.makedirs(OUT, exist_ok=True)
    for c in psd:
        if c.name not in CALQUES: continue
        a = np.zeros((H, W), np.uint8)
        im = np.array(c.topil().convert('RGBA'))[..., 3]
        x0, y0 = c.left, c.top
        a[max(y0, 0):y0 + im.shape[0], max(x0, 0):x0 + im.shape[1]] = im[max(-y0, 0):H - y0, max(-x0, 0):W - x0]
        cv2.imwrite(OUT + CALQUES[c.name] + '.png', a, [cv2.IMWRITE_PNG_COMPRESSION, 9])
        print(c.name, '->', CALQUES[c.name])
