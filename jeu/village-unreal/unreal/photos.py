# -*- coding: utf-8 -*-
"""Prend une photo de chaque « Vue … » du niveau, dans l'éditeur OUVERT (pas en ligne de commande : il faut l'écran).
  UnrealEditor <projet>.uproject -ExecCmds="py <ce fichier>"        Les images vont dans <projet>/Saved/Screenshots.
Après la dernière photo, l'éditeur se ferme (BRUMEVAL_RESTE=1 pour le laisser ouvert)."""
import unreal, os, time
NIVEAU = '/Game/Brumeval/Niveaux/Village'; W, H = 1920, 1080; ATTENTE = float(os.environ.get('BRUMEVAL_ATTENTE', 12)); SEULES = [s for s in os.environ.get('BRUMEVAL_VUES', '').split(',') if s]
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(NIVEAU)
VUES = sorted([a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(a, unreal.CameraActor) and a.get_actor_label().startswith('Vue ') and (not SEULES or any(s.lower() in a.get_actor_label().lower() for s in SEULES))], key=lambda a: a.get_actor_label()); E = {'i':0, 't':time.time()+60, 'pret':False}
def tic(dt):
    # on place la vue, on laisse la lumière et les ombres se calculer, puis on déclenche
    if time.time() < E['t']: return
    if E['i'] >= len(VUES):
        unreal.log('BRUMEVAL | %d photos' % len(VUES)); unreal.unregister_slate_post_tick_callback(E['h'])
        if not os.environ.get('BRUMEVAL_RESTE'): unreal.SystemLibrary.quit_editor()
        return
    a = VUES[E['i']]
    if not E['pret']: unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(a.get_actor_location(), a.get_actor_rotation()); E.update(pret=True, t=time.time()+ATTENTE); return
    unreal.AutomationLibrary.take_high_res_screenshot(W, H, a.get_actor_label().replace(' ', '_')+'.png', a); E.update(pret=False, i=E['i']+1, t=time.time()+6)
E['h'] = unreal.register_slate_post_tick_callback(tic)
