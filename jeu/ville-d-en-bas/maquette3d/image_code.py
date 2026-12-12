# LES COULEURS CODES DES BÂTIMENTS — Romain, 11 décembre (à la voix, vers 13 h 11) : « chaque bâtiment ait une identité… la liste des bâtiments… des couleurs
# un peu différentes, parce que Nano Banana va avoir du mal à différencier… ça aidera à la description » ; d'accord pour une couleur code par bâtiment et une
# deuxième image, « l'image code », à donner au peintre à côté de l'image en blocs.
#
# python3 image_code.py <dossier> [camera=Nom de la camera ...] [vue=nom:x,y,z,vx,vy,vz ...] [dessus=x,y,taille_m]
#   Pour chaque vue : <nom>.png, l'image code (chaque bâtiment à plat dans sa couleur, tout le reste en gris, l'eau en bleu sombre).
#   Et toujours : legende.png (les pastilles de couleur et les noms) et couleurs-codes.md (le tableau, pour écrire la demande au peintre).
# La liste BATIMENTS est la référence : le nom, ce qu'on cherche dans le nom des objets de la maquette, la couleur, ce que c'est (pour la demande).
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
BATIMENTS = [
    ("Le temple d'Elyra (le palais)", ("Temple d'Elyra",), '#e6194b', "le grand temple blanc au fond, sur son socle, le cœur de la ville"),
    ("L'observatoire (l'Œil)", ('Observatoire', 'L observatoire'), '#3cb44b', "la tour ronde à coupole et à colonnes, sur son socle à arcades"),
    ('Les thermes', ('Thermes',), '#4363d8', "les bains : colonnes, murs, un bassin chaud"),
    ('La tour des guetteurs', ('Tour des guetteurs', 'Tour socle', 'Tour chemin de ronde'), '#f58231', "la haute tour de garde, avec son chemin de ronde"),
    ("L'arsenal", ('Arsenal',), '#911eb4', "le bâtiment des armes de la garde"),
    ("L'école des apprentis", ('Ecole des apprentis',), '#42d4f4', "l'école où l'on apprenait les runes et la mécanique"),
    ('La maison du conseil', ('Maison du conseil',), '#f032e6', "là où les Fondateurs et Elyra se réunissaient"),
    ("L'atelier des golems et sa grande horloge", ('Atelier des golems',), '#bfef45', "la longue halle, la tour à grande horloge dorée, deux moulins à vent"),
    ('Le grand laboratoire', ('Grand laboratoire', 'Laboratoire'), '#fabed4', "le palais des alchimistes, blanc et or : une galerie d'arches, un étage à fenêtres cintrées, un fronton, un grand dôme sur colonnes, une haute cheminée de marbre à anneaux d'or qui fume, une cour à alambics devant"),
    ("L'auberge", ('Auberge',), '#469990', "l'auberge, près de la sortie de la Lyre"),
    ('La forge', ('Forge',), '#dcbeff', "la forge et sa cheminée"),
    ('La fonderie', ('Fonderie',), '#9a6324', "la fonderie et son grand four"),
    ('Le moulin', ('Moulin',), '#fffac8', "le moulin à eau du canal, sa roue"),
    ("L'horloge des deux roues", ('L horloge des deux roues',), '#800000', "un bâtiment tout en largeur entre les deux ruisseaux, à colonnes et fenêtres cintrées, sa tour à grosse horloge dorée et à engrenages, une roue à eau sur chaque ruisseau, un escalier jusqu'à sa porte"),
    ('La maison ronde aux arcades', ('La maison ronde',), '#aaffc3', "à la place de l'ancien cratère : la maison ronde à dôme, posée sur une terrasse à alcôves au-dessus du marché"),
    ("La tour de l'eau", ('La tour de l eau',), '#ff1493', "contre le mur de la terrasse ouest du temple, au-dessus du canal : un haut bâtiment à fenêtres et une tour ronde à dôme, les pieds dans l'eau"),
    ('La salle des cartes', ('Salle des cartes',), '#808000', "la salle des cartes de la ville"),
    ('La serre', ('Serre',), '#ffd8b1', "la grande serre vitrée"),
    ("L'amphithéâtre de la Lyre", ('Amphitheatre',), '#000075', "les gradins, la scène, le mur du fond"),
    ('Le lavoir', ('Lavoir',), '#bdb76b', "le lavoir couvert, à colonnes"),
    ('Le kiosque à musique', ('Kiosque colonne', 'Kiosque socle'), '#ffe119', "le kiosque du parc de la Lyre"),
    ('Le kiosque du pont', ('Kiosque du pont',), '#0000ff', "le kiosque rond sur la place du pont"),
    ('La citerne', ('Citerne',), '#00b3b3', "la rotonde de la citerne, son puits"),
    ('La halle du marché et le four à pain', ('Halle', 'Four a pain'), '#ff6f00', "le grand marché : la halle à colonnes, le four à pain"),
    ('La rotonde (à côté du temple)', ('Rotonde (a gauche',), '#6a3d9a', "la rotonde à deux étages et à dôme, à côté du temple"),
    ('La rotonde haute', ('Rotonde haute',), '#b15928', "la tour ronde fine, à côté du temple"),
    ('Le palais à arcades', ('Palais a arcades',), '#1f78b4', "le palais à arcades, à côté du temple"),
    ('Le grand temple tourné', ('Grand temple tourne',), '#33a02c', "le petit temple tourné en biais, au bout de la terrasse ouest"),
    ('Le pavillon à colonnes', ('Pavillon a colonnes',), '#fb9a99', "le pavillon à colonnes tourné, sur la terrasse est"),
    ('La haute maison à fenêtres', ('Haute maison a fenetres',), '#cab2d6', "la haute maison aux fenêtres éclairées, sur la terrasse est"),
    ("Les arcades en haut de l'escalier", ("Arcades en haut de l'escalier",), '#00ff00', "le bâtiment à arcades en haut de l'escalier de l'est"),
    ('Le petit kiosque à dôme', ('Petit kiosque a dome',), '#b2df8a', "le petit kiosque rond à dôme"),
    ('Le mémorial', ('Memorial',), '#fdbf6f', "le mémorial : une stèle sur son socle"),
    ("L'entrée du dédale", ('Entree du dedale',), '#8dd3c7', "la porte du dédale"),
    ('Les piliers de la voûte', ('Pilier de la voute',), '#d9d9d9', "les immenses piliers de marbre qui portent la voûte"),
    ('Les maisons', ('Maison ',), '#c8a165', "les maisons d'habitation de la ville"),
]
def hex_rgb(h): return tuple(int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
def lin(c): return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)
if __name__ == '__main__' and 'bpy' in sys.modules and len(sys.argv) > 1 and not sys.argv[-1].endswith('.py'):
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=HERE + '/Brumeval ville d en bas maquette.blend')
    sc = bpy.context.scene
    for c_ in ('07 Voute de la caverne', '08 Arrets (cameras)'):
        if c_ in bpy.data.collections: bpy.data.collections[c_].hide_render = True
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'MATERIAL'; sh.show_shadows = False; sh.show_cavity = False
    sc.view_settings.view_transform = 'Standard'; sc.world.color = (0.02, 0.02, 0.025)
    def mat_(nom, hexa):
        m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom); m.diffuse_color = (*lin(hex_rgb(hexa)), 1.0); return m
    GRIS, SOL, EAU = mat_('code : le reste', '#6e6e6e'), mat_('code : le sol', '#3a3a3a'), mat_('code : l eau', '#1c2f4a')
    compte = {b[0]: 0 for b in BATIMENTS}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        n = o.name; col = o.users_collection[0].name if o.users_collection else ''
        m = None
        for (nom, motifs, hexa, _) in BATIMENTS:
            if any(n.startswith(mo) for mo in motifs): m = mat_('code : ' + nom, hexa); compte[nom] += 1; break
        if m is None: m = EAU if col.startswith('02') or 'eau' in n.lower() or 'Ruisseau' in n or 'canal' in n.lower() else (SOL if col.startswith('01') else GRIS)
        o.data.materials.clear(); o.data.materials.append(m)
        for p in o.data.polygons: p.material_index = 0
    P = lambda x, y: ((x - 340) * 0.2, -(y - 350) * 0.2)
    def rendre(nom, w=1600, h=1000):
        sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = f'{OUT}/{nom}.png'; bpy.ops.render.render(write_still=True); print('image', nom, flush=True)
    for a in sys.argv[2:]:
        if a.startswith('camera='):
            cam = bpy.data.objects[a[7:]]; sc.camera = cam
            rendre(a[7:].replace("'", ' '), 1600, 900 if 'combats' in a else 1000)
        elif a.startswith('vue='):
            nom, v = a[4:].split(':'); x, y, z, vx, vy, vz = map(float, v.split(','))
            cd = bpy.data.cameras.new(nom); cd.lens = 22; cd.clip_end = 3000; ob = bpy.data.objects.new(nom, cd); sc.collection.objects.link(ob)
            ob.location = Vector((*P(x, y), z)); ob.rotation_euler = (Vector((*P(vx, vy), vz)) - ob.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = ob; rendre(nom)
        elif a.startswith('dessus='):
            x, y, t = map(float, a[7:].split(',')); cd = bpy.data.cameras.new('dessus'); cd.type = 'ORTHO'; cd.ortho_scale = t; cd.clip_end = 3000
            ob = bpy.data.objects.new('dessus', cd); sc.collection.objects.link(ob); ob.location = (*P(x, y), 150); sc.camera = ob; rendre('dessus', 1400, 1400)
    # la légende : une image et un tableau
    from PIL import Image, ImageDraw, ImageFont
    try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22); FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    except Exception: F = FB = ImageFont.load_default()
    L = [b for b in BATIMENTS if compte[b[0]] > 0]          # (seulement ceux qui sont dans la maquette : la tour de l'eau est enlevée le 12 décembre)
    H = 70 + 34 * ((len(L) + 1) // 2); im = Image.new('RGB', (1600, H), 'white'); D = ImageDraw.Draw(im)
    D.text((20, 18), "Les couleurs codes des bâtiments (le reste en gris, le sol en gris foncé, l'eau en bleu sombre)", fill='black', font=FB)
    for i, (nom, _, hexa, _) in enumerate(L):
        x = 20 + (i % 2) * 790; y = 64 + 34 * (i // 2); D.rectangle((x, y, x + 46, y + 26), fill=hexa, outline='black'); D.text((x + 58, y), f'{nom}  {hexa}', fill='black', font=F)
    im.save(f'{OUT}/legende.png')
    with open(f'{OUT}/couleurs-codes.md', 'w') as f:
        f.write("# Les couleurs codes des bâtiments de la ville d'en bas\n\n")
        f.write("À donner au peintre avec l'image en blocs et l'image code de la même vue : « sur l'image code, chaque couleur est un bâtiment ; le gris est le "
                "reste de la ville, le gris foncé le sol, le bleu sombre l'eau ». Les dômes, colonnes et balustrades partagées restent en gris.\n\n")
        f.write("| Couleur | Bâtiment | Ce que c'est |\n|---|---|---|\n")
        for (nom, _, hexa, desc) in L: f.write(f"| `{hexa}` | {nom} | {desc} |\n")
    print('les couleurs codes :', {k: v for k, v in compte.items()})
