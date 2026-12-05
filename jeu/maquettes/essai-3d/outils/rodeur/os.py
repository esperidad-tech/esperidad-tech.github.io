# le squelette du rôdeur (repère du modèle Tripo : la tête vers -z, y en haut), placé à la main sur ses vues
import numpy as np, json
OS = [  # nom, parent, position de l'articulation, bout (pour le dernier os d'une chaîne), rayon (gras = attire plus loin)
 ('Bassin', None, (0, 0.06, 0.16), None, 0.11),
 ('Poitrine', 'Bassin', (0, 0.05, 0.0), None, 0.12),
 ('Cou', 'Poitrine', (0, 0.076, -0.215), None, 0.06),
 ('Tete', 'Cou', (0, 0.04, -0.33), (0, -0.03, -0.5), 0.07),
 ('Machoire', 'Tete', (0, -0.063, -0.39), (0, -0.11, -0.46), 0.03),
 ('Queue1', 'Bassin', (0, 0.059, 0.283), None, 0.035),
 ('Queue2', 'Queue1', (0.03, 0.048, 0.36), None, 0.035),
 ('Queue3', 'Queue2', (0.05, 0.083, 0.445), None, 0.035),
 ('Queue4', 'Queue3', (0.0, 0.131, 0.489), (-0.08, 0.215, 0.44), 0.03),
]
def jambe(nom, s, pts, bout):
    a, b, c, d = pts
    return [(nom + '1', 'Poitrine' if nom.startswith('Av') else 'Bassin', a, None, 0.035),
            (nom + '2', nom + '1', b, None, 0.03), (nom + '3', nom + '2', c, None, 0.03), (nom + '4', nom + '3', d, bout, 0.03)]
OS += jambe('AvD', 1, [(0.10, 0.0, -0.11), (0.11, -0.069, -0.087), (0.14, -0.169, -0.222), (0.17, -0.224, -0.278)], (0.18, -0.255, -0.34))
OS += jambe('AvG', -1, [(-0.10, 0.0, -0.13), (-0.11, -0.097, -0.161), (-0.14, -0.191, -0.317), (-0.15, -0.236, -0.40)], (-0.15, -0.26, -0.45))
OS += jambe('ArD', 1, [(0.09, 0.037, 0.178), (0.11, -0.036, 0.172), (0.13, -0.074, 0.286), (0.17, -0.202, 0.30)], (0.17, -0.255, 0.22))
OS += jambe('ArG', -1, [(-0.09, 0.07, 0.194), (-0.11, -0.047, 0.178), (-0.13, -0.102, 0.283), (-0.17, -0.202, 0.267)], (-0.17, -0.258, 0.156))
json.dump([{'nom': n, 'parent': p, 'pos': list(a), 'bout': list(b) if b else None, 'r': r} for n, p, a, b, r in OS], open('/tmp/rod/os.json', 'w'), indent=1)
print(len(OS), 'os')
