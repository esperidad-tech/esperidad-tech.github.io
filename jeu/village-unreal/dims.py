"""La taille de chaque modèle de la bibliothèque (nom, hauteur, largeur), rangée dans dims.json."""
import json, os
F = '/home/claude/vrai/dims.json'
def lib():
    return {k:[tuple(q) for q in v] for k, v in json.load(open(F)).items()}
if __name__ == '__main__':
    import bpy
    with bpy.data.libraries.load('/home/claude/vrai/Nature.blend') as (a, b): b.collections = [c for c in a.collections if c.startswith('N ')]
    json.dump({c.name[2:]:[(o.name, max(v[2] for v in o.bound_box), max(o.dimensions.x, o.dimensions.y)) for o in sorted(c.objects, key=lambda o: o.name)] for c in b.collections}, open(F, 'w'))
