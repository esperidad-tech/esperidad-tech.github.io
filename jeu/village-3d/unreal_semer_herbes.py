"""À lancer dans Unreal (menu Outils > Exécuter un script Python), une fois les modèles d'herbe importés.
Il lit « Brumeval herbes (positions).csv » et sème chaque modèle en copies légères (Hierarchical Instanced Static Mesh), qui disparaissent au loin.
Les coordonnées du fichier sont déjà en centimètres et dans le sens d'Unreal (Y inversé par rapport à Blender).
PAS ENCORE ESSAYÉ DANS UNREAL : écrit d'après la documentation, à vérifier au premier import."""
import csv, unreal
CSV = r"C:/Brumeval/Brumeval herbes (positions).csv"      # à adapter
DOSSIER = "/Game/Brumeval/Herbes"                          # le dossier où sont les modèles importés
LOIN = {"Herbe": 3500, "Fleurs": 3000, "Fougere": 5000, "Feuilles": 2500, "Branches": 3000}   # en cm ; les autres : 9000
rangs = {}
with open(CSV, newline="") as f:
    for l in csv.DictReader(f):
        rangs.setdefault(l["modele"], []).append(l)
sous = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
for nom, pts in rangs.items():
    chemin = DOSSIER + "/" + nom.replace(" ", "_").replace("-", "_")
    mesh = unreal.EditorAssetLibrary.load_asset(chemin)
    if not mesh:
        unreal.log_warning("modèle absent : " + chemin); continue
    acteur = sous.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0)); acteur.set_actor_label("Semis " + nom)
    racine = so.k2_gather_subobject_data_for_instance(acteur)[0]
    p = unreal.AddNewSubobjectParams(parent_handle=racine, new_class=unreal.HierarchicalInstancedStaticMeshComponent)
    h, _ = so.add_new_subobject(p)
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(h)) if hasattr(so, "k2_find_subobject_data_from_handle") else acteur.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    comp.set_static_mesh(mesh); loin = next((v for k, v in LOIN.items() if nom.startswith(k)), 9000); comp.set_cull_distances(int(loin * .7), loin); comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    comp.add_instances([unreal.Transform(unreal.Vector(float(l["x_cm"]), float(l["y_cm"]), float(l["z_cm"])), unreal.Rotator(0, 0, float(l["rotation_degres"])), unreal.Vector(*[float(l["echelle"])] * 3)) for l in pts], False)
    unreal.log("%s : %d copies" % (nom, len(pts)))
