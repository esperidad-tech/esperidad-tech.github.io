# voix_neuf.py : la réplique « Hop là ! Tout neuf… enfin, presque ! Hé hé. » (8 déc. matin, Romain à la voix : quand Grosbec revient après
# une minute de réparation). Une vidéo Seedance 2.5 (son image, sa voix ; job b2f6101d…), trois prises ; la troisième est coupée par la fin
# de la vidéo : on garde les deux premières. Même mise en forme que ses cris (outils/onomatopees.py) : fondus, même force, mp3 96k.
import subprocess, numpy as np
SR = 44100
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'quiet', '-i', 'origine/voix-grosbec/neuf/neuf.mp4', '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
PRISES = {'voix-neuf1': (0.45, 3.85), 'voix-neuf2': (4.75, 7.85)}   # (lues sur captures/neuf-8dec/spectre.png)
for nom, (a, b) in PRISES.items():
    s = x[int(a * SR):int(b * SR)].copy()
    fi, fo = int(0.012 * SR), int(0.18 * SR); s[:fi] *= np.linspace(0, 1, fi); s[-fo:] *= np.linspace(1, 0, fo)
    w = int(0.3 * SR); r = np.sqrt(np.convolve(s ** 2, np.ones(w) / w, 'valid').max()); s *= min(0.17 / r, 0.92 / np.abs(s).max())
    subprocess.run(['ffmpeg', '-v', 'quiet', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', f'site/sons/{nom}.mp3'], input=np.clip(s, -1, 1).astype(np.float32).tobytes(), check=True)
    print(nom, round(b - a, 2), 's')
