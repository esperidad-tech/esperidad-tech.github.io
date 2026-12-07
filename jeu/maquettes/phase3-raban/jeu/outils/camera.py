# La caméra de la peinture de la phase 3 (salle-phase3.jpg, 6348 x 2688) — estimée sur le sol peint :
# la bande d'or du milieu est verticale (pas de lacet), les lignes d'or de côté fuient vers l'horizon à y ≈ -1000 px,
# le cercle d'or (un rond sur le sol) paraît 0,46 fois moins haut que large → le regard plonge de 27,5° à son centre.
import numpy as np, math
IW, IH = 6348, 2688
F = 4800.0                 # focale en pixels de la peinture
CX, CY = IW / 2, IH / 2
PITCH = math.radians(26.0) # le regard plonge de 26° au centre de l'image
HC = 6.8                   # hauteur de la caméra (m) : une statue de 1,8 m fait 535 px, un héros de 1,5 m ~ 490 px au cercle
# repère du monde : X à droite, Y en haut, Z vers la caméra ; la caméra est en (0, HC, 0) et regarde vers -Z, plongée de PITCH
def proj(X, Y, Z):
    # dans le repère caméra : x à droite, y en haut, z vers l'arrière (on regarde -z)
    y0 = Y - HC; z0 = Z
    c, s = math.cos(PITCH), math.sin(PITCH)
    yc = c * y0 - s * z0 * (-1) * -1   # rotation autour de X d'angle +PITCH (regard vers le bas)
    # rotation : un point devant (z0<0) et plus bas (y0<0) doit être au centre si y0/z0 = tan(pitch)
    yc = c * y0 - s * z0
    zc = s * y0 + c * z0
    u = CX + F * X / (-zc); v = CY - F * yc / (-zc)
    return u, v
def sol(u, v):   # pixel → point du sol (Y = 0)
    c, s = math.cos(PITCH), math.sin(PITCH)
    dx, dy, dz = (u - CX) / F, -(v - CY) / F, -1.0
    # retour au monde : inverse de la rotation
    wy = c * dy + s * dz; wz = -s * dy + c * dz; wx = dx
    t = -HC / wy
    return wx * t, wz * t
if __name__ == '__main__':
    for nom, (u, v) in {'cristal': (3174, 734), 'cercle': (3197, 1466), 'statue': (4255, 1275), 'fontaine': (5435, 1865), 'bas': (3174, 2688), 'arbre': (700, 1650)}.items():
        X, Z = sol(u, v); print(nom, round(X, 2), round(Z, 2), [round(a) for a in proj(X, 0, Z)])
