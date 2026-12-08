# (v12, R 8 déc. 9 h 43 : « des sons qui soient vraiment impressionnants, dignes d'Hollywood à chaque fois. À chaque fois qu'il se pose […]
# un énorme bruit. Et le mec qui est dans le cristal […] un énorme bruit de cristal quand il se fait prendre ») — trois sons montés ici à partir
# de sons Epidemic Sound (pris par Higgsfield, origine/sons/v12/) :
#   son-corbeau-pose.mp3  : le corbeau géant qui pique et se pose (l'impact à 1,5 s) : le souffle du piqué, son cri, deux énormes boums, les
#                           débris, une basse profonde ajoutée ;
#   son-cristal-prise.mp3 : le cristal qui se referme (l'impact à 1,6 s) : la glace qui monte, l'impact de cristal sombre, l'impact de glace, un boum sourd ;
#   son-cristal-casse.mp3 : le cristal qui vole en éclats (l'impact à 0,1 s) : la boule de cristal qui se brise, la pluie de verre, un boum.
import numpy as np, subprocess, os
from scipy import signal
ICI = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(ICI, '..', '..', 'origine', 'sons', 'v12'); SITE = os.path.join(ICI, '..', 'site'); SR = 48000
def lire(n):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(O, n + '.mp3'), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()
def db(g): return 10 ** (g / 20)
def poser(piste, x, t, g=0.0, de=0.0, a=None, fi=0.005, fo=0.05):   # place x (pris de « de » à « a ») à l'instant t de la piste
    x = x[int(de * SR):int(a * SR) if a else len(x)].copy(); n = len(x)
    if fi: k = min(n, int(fi * SR)); x[:k] *= np.linspace(0, 1, k)[:, None]
    if fo: k = min(n, int(fo * SR)); x[n - k:] *= np.linspace(1, 0, k)[:, None]
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    fin = min(len(piste), i + len(x)); piste[i:fin] += x[:fin - i] * db(g)
def basse(duree, f0=42, f1=28, dec=1.6):   # une basse qui tombe (le poids de l'impact)
    t = np.arange(int(duree * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t * 3); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t / dec) * (1 - np.exp(-t * 200)); return np.stack([y, y], 1).astype(np.float32)
def sourd(x, fc): return signal.sosfilt(signal.butter(4, fc, 'lowpass', fs=SR, output='sos'), x, axis=0)
def finir(nom, x, fin=0.6):
    k = int(fin * SR); x[-k:] *= np.linspace(1, 0, k)[:, None]
    x = np.tanh(x / (np.abs(x).max() + 1e-9) * 1.3) / np.tanh(1.3); x *= db(-1.0)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', os.path.join(SITE, 'son-' + nom + '.mp3')], input=x.astype(np.float32).tobytes(), check=True)
    print(nom, round(len(x) / SR, 2), 's')
# le corbeau qui se pose (impact à 1,5 s)
P = np.zeros((int(7.6 * SR), 2), np.float32); I = 1.5
poser(P, lire('whoosh'), I - 2.73 + 0.05, -1, fo=0.08)               # le souffle du piqué (sa crête juste avant l'impact)
poser(P, lire('cri-demon'), I - 1.94 - 0.12, -3, fo=0.06)            # son cri, qui finit sur l'impact
poser(P, lire('boom-rumble-shatter'), I - 0.08, 0)                   # le boum, le grondement, ce qui se brise
poser(P, lire('boom-growl'), I - 0.02, -2)                           # le boum grave qui gronde
poser(P, lire('debris'), I + 0.03, -5)                               # les pierres qui volent
poser(P, basse(4.0), I, -4)
finir('corbeau-pose', P, 1.2)
# le cristal qui se referme (impact à 1,6 s)
P = np.zeros((int(6.6 * SR), 2), np.float32); I = 1.6
poser(P, lire('gel'), -0.85, -2, fi=0.0, fo=1.2, a=6.5)              # la glace qui monte (sa crête sur l'impact)
poser(P, lire('glace-impact'), I - 1.62, -1)                         # l'impact de glace
poser(P, lire('cristal-sombre'), I - 0.03, 0)                        # l'impact de cristal sombre (magie)
poser(P, sourd(lire('boom-rumble-shatter'), 900), I - 0.08, -6)      # un boum sourd
poser(P, basse(3.0, 55, 32, 1.0), I, -7)
finir('cristal-prise', P, 1.0)
# le cristal qui vole en éclats (impact à 0,1 s)
P = np.zeros((int(5.0 * SR), 2), np.float32); I = 0.1
poser(P, lire('cristal-brise'), I - 0.02, 0, de=6.80, a=10.0)        # la boule de cristal qui se brise (la plus forte des trois prises)
poser(P, lire('verre-debris'), I, -3)                                # la pluie de verre
poser(P, sourd(lire('boom-growl'), 1200), I - 0.02, -8)
finir('cristal-casse', P, 1.0)
