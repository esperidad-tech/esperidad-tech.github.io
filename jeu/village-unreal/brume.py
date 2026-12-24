"""La brume, calculée après coup à partir de la distance de chaque point : la même formule que la brume de hauteur d'Unreal."""
import numpy as np, bpy, sys, os
def lire(f):
    import OpenEXR
    with OpenEXR.File(f) as e:
        ch = {}
        for p in e.parts: ch.update({k:v.pixels for k, v in p.channels.items()})
    return ch
def faire(f, sc=None, expo=None, dens=.0036, tour=.075, sortie=None):
    ch = lire(f+'.exr')
    def q(n, L):
        for k, v in ch.items():
            if n in k and v.ndim == 3: return np.asarray(v[..., :3], np.float32).copy()
        return np.stack([next(np.asarray(v, np.float32) for k, v in ch.items() if k.endswith(n+'.'+l)) for l in L], -1)
    C, X = q('Combined', 'RGB'), q('Position', 'XYZ'); m = np.load(f+'.npy'); P, SU = m[:3], m[3:6]
    h, w = C.shape[:2]; ciel = np.abs(X).sum(-1) < 1e-6; d = X-P; L = np.linalg.norm(d, axis=-1)
    cam = sc.camera if sc else None
    if ciel.any():          # le ciel : on suit le rayon très loin
        o = cam.data; M = np.array(cam.matrix_world.to_3x3()); fx = o.lens/o.sensor_width*max(w, h) if o.type == 'PERSP' else None; j, i = np.mgrid[0:h, 0:w]; v = np.stack([(i+.5-w/2)/fx, -(j+.5-h/2)/fx, -np.ones((h, w))], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); v = v @ M.T; d = np.where(ciel[..., None], v*420, d); L = np.where(ciel, 420, L)
    N = 22; T = np.zeros((h, w), np.float32); u = d/np.maximum(L, 1e-6)[..., None]
    for k in range(N):
        a, b = (k/N)**1.8, ((k+1)/N)**1.8; p = P+d*((a+b)/2)[..., None] if False else P+d*((a+b)/2); r = np.hypot(p[..., 0], p[..., 1]); z = p[..., 2]; g = np.clip((r-74)/40, 0, 1); g = g*g*(3-2*g); T += (dens*np.exp(-np.maximum(0, z-0)*.07)+tour*g*np.exp(-np.maximum(0, z-4)*.055))*L*(b-a)
    T = 1-np.exp(-T); c = np.clip(u @ SU, 0, 1); base = np.array([.80, .84, .90])*.8; chaud = np.array([1.0, .74, .46])*.95; I = base+chaud*(c**5)[..., None]*.75+np.array([.9, .7, .5])*(c**1.5)[..., None]*.16; C = C*(1-T[..., None])+I*T[..., None]
    lg = C @ np.array([.21, .72, .07]); moy = float(np.exp(np.mean(np.log(np.clip(lg[~ciel], .004, 4))))) if (~ciel).any() else .2; gain = float(np.clip((.165/moy)**.5, .72, 2.3)); C = C*np.where(ciel[..., None], min(1.15, gain**.3), gain)          # l'œil s'habitue, comme dans Unreal
    C = C*np.array(eval(os.environ.get('BAL', '(.98, 1.01, 1.08)')), np.float32); g = C @ np.array([.21, .72, .07]); C = np.maximum(0, g[..., None]+(C-g[..., None])*float(os.environ.get('SAT', 1.12)))
    A = np.ones((h, w, 4), np.float32); A[..., :3] = C; im = bpy.data.images.new('fin', w, h, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(A[::-1].ravel()); sc = sc or bpy.context.scene; vs = sc.view_settings; vs.view_transform = os.environ.get('VUE', 'Khronos PBR Neutral'); vs.look = os.environ.get('LOOK', 'AgX - Medium High Contrast') if vs.view_transform == 'AgX' else 'None'; vs.exposure = float(os.environ.get('EXPO', .35) if expo is None else expo); vs.gamma = 1; s = sc.render.image_settings; s.media_type = 'IMAGE'; s.file_format = 'JPEG'; s.quality = 93; sc.render.use_compositing = False; im.save_render(sortie or f+'.jpg', scene=sc)
