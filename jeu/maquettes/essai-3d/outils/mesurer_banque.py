# mesurer2.py <fichiers…> : court — durée, attaque, centre, grave/aigu, part de « notes » (raies nettes au spectre : un son musical ou fabriqué), forme
import sys, subprocess, numpy as np, os
from scipy.ndimage import median_filter
SR = 44100
def lire(f):
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
for f in sys.argv[1:]:
    x = lire(f)
    if len(x) < 400: continue
    n = int(0.01 * SR); e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, 'same')); mx = e.max() + 1e-12
    demi = np.argmax(e > 0.5 * mx) / SR; fin = (len(e) - np.argmax(e[::-1] > 0.03 * mx)) / SR
    N = 1 << 14; P = np.zeros(N // 2 + 1); k = 0; L = len(x)
    if len(x) < N + 2: x = np.pad(x, (0, N + 2 - len(x)))
    for i in range(0, max(1, len(x) - N), N // 2):
        P += np.abs(np.fft.rfft(x[i:i + N] * np.hanning(N))) ** 2; k += 1
    if k == 0: P = np.abs(np.fft.rfft(x, N)) ** 2
    fr = np.fft.rfftfreq(N, 1 / SR); centre = (P * fr).sum() / P.sum(); bas = P[fr < 250].sum() / P.sum(); haut = P[fr > 4000].sum() / P.sum()
    m = (fr > 150) & (fr < 8000); med = median_filter(P, 61) + 1e-18; raies = P[m][P[m] > 12 * med[m]].sum() / P[m].sum()
    x = x[:L]; pas = max(1, len(x) // 24); forme = [np.sqrt((x[i:i + pas] ** 2).mean()) for i in range(0, len(x) - pas + 1, pas)][:24]; fm = max(forme)
    print(f"{os.path.basename(f)[:34]:34s} {L/SR:5.2f}s att {demi:4.2f} fin {fin:5.2f} ctr {centre:5.0f} gr {bas*100:3.0f}% ai {haut*100:3.0f}% notes {raies*100:3.0f}% {''.join(' ▁▂▃▄▅▆▇█'[min(8, int(8 * v / fm + 0.5))] for v in forme)}")
