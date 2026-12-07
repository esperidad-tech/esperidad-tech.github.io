# (v7, R 7 déc. 22 h 14 : « l'ordinateur… dès qu'il fait un gros sort, tout rame… il n'arrive plus à rattraper » ; Windows + Chrome ; le flou :
# sur l'ordinateur seulement) les grosses zones en trois finesses, tirées de la même 4K (v6/brut4k) : le jeu prend celle que l'appareil
# tient (essai au chargement, puis pendant les zones). zone-X.mp4 = 2880 px (v6/preparer_zones.py) ; ici zone-X-m.mp4 = 1920 px,
# zone-X-l.mp4 = 1280 px, chacune avec sa première image (zone-X-m-ref.jpg…), une image clé par seconde.
import subprocess, os
ICI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(ICI, '..', 'v6', 'brut4k'); SITE = os.path.join(ICI, '..', 'site')
for n in ['lanterne', 'statue', 'fontaine']:
    for suf, w, h, net, crf in [('-m', 1920, 826, 0.6, 21), ('-l', 1280, 550, 0.5, 22)]:
        out = os.path.join(SITE, f'zone-{n}{suf}.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(B, f'zone-{n}.mp4'), '-an', '-vf', f'scale={w}:{h}:flags=lanczos,unsharp=5:5:{net}:5:5:0',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-g', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-vf', 'select=eq(n\\,0)', '-vframes', '1', '-q:v', '3', os.path.join(SITE, f'zone-{n}{suf}-ref.jpg')], check=True)
print({f: os.path.getsize(os.path.join(SITE, f)) for f in sorted(os.listdir(SITE)) if f.startswith('zone-')})
