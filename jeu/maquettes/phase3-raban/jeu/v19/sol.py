# (v19) le passage entre une image des vidéos (calées sur la peinture : 2206 × 946, puis 1920 × 824) et le sol de la salle (x, y en mètres, regles.js)
# — les mêmes formules que monde.js : peint() / versSol() et le calage uVidA du fond.
import math
IW, IH, F = 6348, 2688, 4800; CX, CY = IW / 2, IH / 2; PITCH = math.radians(26); HC = 6.8; OXP, OYP = 12, 24
A = (0.3456743, 0.0019105, -12.8444619, -1.2971751); VW, VH = 2206, 946
def peint(x, y, z=0.0):
    X, Y, Z = x - OXP, z - HC, y - OYP; c, s = math.cos(PITCH), math.sin(PITCH)
    yc, zc = Y * c - Z * s, Y * s + Z * c
    return CX + F * X / (-zc), CY - F * yc / (-zc)
def versVideo(u, v):   # peinture → vidéo (0..1)
    ax, ay, tx, ty = A
    return (ax * u + ay * v + tx) / VW, (-ay * u + ax * v + ty) / VH
def depuisVideo(a, b):   # vidéo (0..1) → peinture
    ax, ay, tx, ty = A; X, Y = a * VW - tx, b * VH - ty; d = ax * ax + ay * ay
    return (ax * X - ay * Y) / d, (ay * X + ax * Y) / d
def versSol(u, v):
    dx, dy = (u - CX) / F, -(v - CY) / F; c, s = math.cos(PITCH), math.sin(PITCH)
    wy, wz = c * dy - s, -s * dy - c
    if wy >= -1e-4: return None
    t = -HC / wy; return dx * t + OXP, wz * t + OYP
def solDeVideo(a, b): u, v = depuisVideo(a, b); return versSol(u, v)
def videoDeSol(x, y, z=0.0): return versVideo(*peint(x, y, z))
