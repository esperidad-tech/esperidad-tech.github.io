# planche de vignettes d'une vidéo : python3 planche.py video.mp4 sortie.jpg [n=8] [largeur=440]
import sys, subprocess, json
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 8; L = int(sys.argv[4]) if len(sys.argv) > 4 else 440
info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=nb_frames,width,height', '-of', 'json', src]))['streams'][0]
nf = int(info['nb_frames']); ims = []
for k in range(n):
    f = round(k * (nf - 1) / (n - 1))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'select=eq(n\\,%d),scale=%d:-1' % (f, L), '-vframes', '1', '/tmp/_v.png'], check=True)
    im = Image.open('/tmp/_v.png').convert('RGB'); ims.append((f, im.copy()))
w, h = ims[0][1].size; cols = 2 if w > h * 1.5 else 4; rows = (n + cols - 1) // cols
c = Image.new('RGB', (w * cols, h * rows))
from PIL import ImageDraw
d = ImageDraw.Draw(c)
for i, (f, im) in enumerate(ims):
    x, y = (i % cols) * w, (i // cols) * h; c.paste(im, (x, y)); d.text((x + 6, y + 4), '%d (%.1fs)' % (f, f / 24), fill=(255, 255, 0))
c.save(out, quality=85)
