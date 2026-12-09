#!/usr/bin/env python3
# mesure_asmr.py <dossier> [noms…] : fabrique les sons de sons_asmr.py SANS toucher au jeu, les mesure et dessine leurs spectres
# (<dossier>/spectres-N.png). Les repères (mesurés sur les sons que Romain aime : le saut, les chutes, la vague, les cristaux) :
#   - « centre » (ce que l'oreille entend, en moyenne) : 1 100 à 2 200 Hz pour un son clair et doux ; en dessous de 900 : sourd ;
#   - part au-dessus de 2 kHz : 0,1 à 0,4 ; au-dessus de 3 kHz : 0,04 à 0,25 (les cristaux qui craquent vont bien plus haut : c'est
#     du bruit doux, pas une note) ;
#   - « note » : la note la plus forte et combien elle dépasse (au-dessus de ×6 c'est une vraie note) — une vraie note au-dessus de
#     1 600 Hz, c'est ce qui siffle : il n'en faut pas.
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sons_asmr as M
from adoucir_sons2 import mesure, pic_tonal
SR = 44100
def env(x, w=0.08): n = int(SR * w); return np.sqrt(np.convolve(x ** 2, np.ones(n) / n, 'same') + 1e-12)
def main(out, noms):
    os.makedirs(out, exist_ok=True); I = json.load(open(os.path.join(M.SONS, 'sons.json'))); res = {}; mauvais = []
    for nom in noms:
        y = M.fabriquer(nom, I[nom]['d'], I[nom].get('pic')); m = mesure(y, SR); f0, ton = pic_tonal(y, SR); e = env(y)
        res[nom] = y; tmax = float(np.argmax(e) / SR)
        alerte = []
        if m['centre'] < 900: alerte.append('sourd')
        if ton > 6 and f0 > 1600: alerte.append('note aiguë')
        if m['pire'] > 0.8 and m['centre'] > 3500: alerte.append('très clair')
        if alerte: mauvais.append(nom)
        print(f"{nom:16s} centre {m['centre']:5d}  >2k {m['p2']:.2f}  >3k {m['p3']:.2f}  pire {m['pire']:.2f}  note {f0:6.0f} Hz ×{ton:5.1f}  "
              f"plus fort à {tmax:4.2f} s (pic du jeu {I[nom].get('pic')})  {' '.join(alerte)}")
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    for p in range(0, len(noms), 24):
        fig, ax = plt.subplots(6, 4, figsize=(16, 13))
        for i, nom in enumerate(noms[p:p + 24]):
            A = ax[i // 4][i % 4]; A.specgram(res[nom], NFFT=1024, Fs=SR, noverlap=768, cmap='magma', vmin=-120); A.set_ylim(0, 9000)
            A.set_title(nom, fontsize=9); A.set_yticks([0, 2000, 4000, 6000, 8000]); A.tick_params(labelsize=6)
        for j in range(i + 1, 24): ax[j // 4][j % 4].axis('off')
        plt.tight_layout(); plt.savefig(os.path.join(out, f'spectres-{p // 24 + 1}.png'), dpi=60); plt.close()
    print('à revoir :', mauvais or 'aucun')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:] or sorted(M.R))
