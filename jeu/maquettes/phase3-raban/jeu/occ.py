# Les objets du décor qui passent DEVANT les personnages : la statue d'Elyra, la fontaine, la lanterne.
# Contours tracés à la main sur la peinture (salle-phase3.jpg, 6348 x 2688), bord adouci de 1,5 px.
# Sortie : occ/<nom>.png (la peinture + alpha, rognée) et occ/occ.json (le rectangle, le point de pose au sol).
import numpy as np, json, math
from PIL import Image, ImageDraw, ImageFilter
im = Image.open('/home/claude/salle-phase3.jpg').convert('RGB'); W, H = im.size
statue = [(4055,820),(4080,810),(4120,825),(4155,835),(4190,835),(4192,800),(4198,760),(4220,742),(4255,738),(4285,750),(4305,780),(4315,810),(4305,835),(4310,865),(4325,920),(4330,970),(4335,1040),(4330,1090),(4370,1090),(4385,1130),(4425,1165),(4425,1220),(4410,1260),(4330,1285),(4230,1288),(4140,1270),(4090,1240),(4080,1210),(4100,1180),(4135,1140),(4125,1090),(4110,1050),(4120,1015),(4145,980),(4140,950),(4110,920),(4085,880),(4060,840)]
lanterne = [(1916,652),(1922,652),(1928,682),(1950,692),(1960,705),(1950,712),(1945,770),(1935,782),(1928,790),(1928,890),(1958,898),(1966,912),(1950,925),(1920,930),(1888,925),(1874,912),(1882,898),(1912,890),(1912,790),(1903,782),(1893,770),(1888,712),(1878,705),(1888,692),(1910,682)]
def font(d): return [(4740 + x / 0.62, 1280 + y / 0.62) for (x, y) in d]
tiers = font([(430,30),(442,30),(452,80),(518,118),(522,148),(500,160),(588,205),(596,245),(575,268),(570,300),(270,300),(262,265),(252,240),(262,205),(350,160),(343,140),(350,118),(420,80)])
def ellipse(cx, cy, a, b, n=72): return font([(cx + a * math.cos(t), cy + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])
OBJ = {'statue': ([statue], (4335, 1240)), 'lanterne': ([lanterne], (1920, 925)),
       'fontaine': ([tiers, ellipse(418, 425, 345, 128), ellipse(418, 545, 345, 128), font([(73, 425), (763, 425), (763, 545), (73, 545)])], (5420, 2140))}
out = {}
for n, (polys, pose) in OBJ.items():
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for p in polys: d.polygon(p, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.5))
    bb = m.getbbox(); x0, y0, x1, y1 = bb[0] - 4, bb[1] - 4, bb[2] + 4, bb[3] + 4
    rgba = im.crop((x0, y0, x1, y1)).copy(); rgba.putalpha(m.crop((x0, y0, x1, y1)))
    rgba.save(f'occ/{n}.png', optimize=True)
    out[n] = {'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 'pose': pose}
    ctrl = Image.new('RGB', rgba.size, (255, 0, 255)); ctrl.paste(rgba, (0, 0), rgba); ctrl.save(f'/tmp/occ-{n}.jpg', quality=85)
json.dump(out, open('occ/occ.json', 'w'), indent=1); print(out)
