from PIL import Image, ImageDraw, ImageFont
from camera import *
im = Image.open('/home/claude/salle-phase3.jpg').convert('RGB'); d = ImageDraw.Draw(im)
for X in range(-16, 17):
    pts = [proj(X, 0, Z) for Z in np.linspace(-30, -7.6, 60)]; d.line(pts, fill=(0, 255, 255) if X % 4 == 0 else (0, 160, 160), width=4 if X % 4 == 0 else 2)
for Z in range(-30, -7):
    pts = [proj(X, 0, Z) for X in np.linspace(-16, 16, 60)]; d.line(pts, fill=(255, 255, 0) if Z % 4 == 0 else (160, 160, 0), width=4 if Z % 4 == 0 else 2)
    u, v = proj(0.2, 0, Z); d.text((u, v - 40), str(Z), fill=(255, 255, 0), font=ImageFont.load_default(size=40))
for X in range(-16, 17, 2):
    u, v = proj(X, 0, -8.2); d.text((u + 6, v - 50), str(X), fill=(0, 255, 255), font=ImageFont.load_default(size=40))
# un héros de 1,5 m à quelques endroits
for (X, Z) in [(0, -13), (-5, -10), (5, -16), (0, -9), (6, -12)]:
    a = proj(X, 0, Z); b = proj(X, 1.5, Z); d.line([a, b], fill=(255, 0, 255), width=12)
im.resize((1600, 678)).save('/tmp/grille.jpg', quality=85)
