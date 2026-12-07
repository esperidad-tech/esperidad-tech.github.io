import subprocess, numpy as np, os, sys
SR = 48000
def lire(f):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()
if __name__ == '__main__':
    for f in sorted(os.listdir('brut')):
        x = lire('brut/' + f); m = np.abs(x).max(1); n = len(x) / SR
        w = int(SR * 0.1); env = np.sqrt(np.convolve(m ** 2, np.ones(w) / w, 'same'))[::w]
        db = 20 * np.log10(env + 1e-6); pk = db.max()
        # moments forts : pics > pk-6 dB, séparés
        pics = [round(i * 0.1, 1) for i in range(1, len(db) - 1) if db[i] > pk - 8 and db[i] >= db[i - 1] and db[i] >= db[i + 1]]
        deb = next((i * 0.1 for i, d in enumerate(db) if d > pk - 30), 0)
        print(f'{f[:-4]:18s} {n:6.1f}s pic {20*np.log10(m.max()+1e-9):5.1f}dB  début {deb:4.1f}  pics {pics[:10]}')
