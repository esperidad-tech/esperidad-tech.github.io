import json
CAM = ("Locked-off static camera on a tripod: the framing never moves, no zoom, no pan, no shake; every object of this painted fantasy "
       "courtyard at night stays exactly in place. ")
STYLE = ("The magic is pure liquid energy, not electricity and not fire: thick glowing crimson-red plasma that flows like a fluid, with bright "
         "pink-white crests, glowing droplets and deep dark-red shadows, beautiful hand-animated fantasy VFX. The image stays rich, dark and "
         "contrasted: no fog, no mist, no smoke, no white haze, no glow veil over the whole picture, never washed out. ")
TEMPS = ("Timeline: from 0 to 1.5 seconds nothing moves except a faint red pulse inside the shattered crystal crater in the center; at 1.5 "
         "seconds the energy erupts; from 2 to 6 seconds it surges over the entire marble floor; after 6 seconds it drains back into the "
         "cracks and the courtyard returns exactly to its original calm state.")
EFFETS = {
 'lanterne': ("A colossal ring-shaped tidal wave of liquid crimson energy bursts out of the shattered crystal crater in the center and rolls "
              "outward over the whole marble floor, wave after wave, like a glowing ocean swell breaking across the courtyard; the waves "
              "curl, crash and ripple, splashing glowing droplets. ",
              "The tall black iron lamp post standing on the left part of the upper platform, to the left of the crater, and the marble "
              "floor around its base stay completely calm and untouched: the waves split and flow around it, leaving a clean intact circle "
              "about two meters wide around the lamp post. "),
 'statue': ("All the cracks in the marble floor split open and hundreds of geysers of liquid crimson energy shoot up everywhere across the "
            "floor, arc through the air and rain back down, forming flowing rivers and swirling pools of glowing red plasma. ",
            "The white marble statue of a kneeling woman, to the right of the crater, and the floor around its pedestal stay completely "
            "calm and untouched: no geyser rises there and the rivers flow around it, leaving a clean intact circle about three meters "
            "wide around the statue. "),
 'fontaine': ("A vortex of liquid crimson energy spins out of the shattered crystal crater: thick spiralling streams of glowing red plasma "
              "whirl outward in huge curved arms like a galaxy, sweeping across the entire floor in rotating rivers of light. ",
              "The large white fountain in the bottom right corner and the round paved plaza around it stay completely calm and "
              "untouched: the spiralling streams stop at the edge of the fountain's plaza and curve around it. "),
}
NOIR = ("Pure black void background, nothing else in the image. Static camera. The effect stays small in the very center of the frame, "
        "inside the central third, surrounded by wide pure black margins: nothing ever touches or crosses the edges of the frame. "
        "No character, no hands, no ground, no smoke, no text. ")
BOULE = ("A ball of crimson energy is being formed by a sorcerer's magic, in slow stages. First, two or three thin glowing wisps of red "
         "light circle slowly around an empty point; then they spiral inward, faster and faster, and concentrate; a tiny white-hot core "
         "ignites; the core swells into a ball of swirling liquid red plasma with dark crimson streaks flowing on its surface; finally the "
         "ball becomes intensely bright, pulsing and radiating thin rays of red light outward, ready to be thrown. Beautiful hand-animated "
         "fantasy VFX, fluid energy, not fire, not electricity. ")
EXPLO = ("At the very first frame, a ball of liquid crimson energy hits the center and explodes: a violent bright pink-white flash, a "
         "shockwave ring expanding flat on an invisible floor seen slightly from above, splashes of glowing red energy fluid flying out "
         "and falling back, then glowing embers fading out into black. Beautiful hand-animated fantasy VFX, fluid energy. ")
BOUCLIER = ("At the very first frame, a ball of liquid crimson energy crashes into a glowing blue magic dome shield standing in the "
            "center, seen slightly from above: the red energy splashes and splatters all over the curved surface of the blue dome like a "
            "wave breaking on glass, blue runes flare on the dome, cracks spread across it, the dome holds, then shatters into glittering "
            "blue shards that fade away. Beautiful hand-animated fantasy VFX. ")
req = []
SALLE = 'fc6282a0-757d-4b45-bb4c-97d38fb640a3'
for i, (n, (e, s)) in enumerate(EFFETS.items()):
    req.append({'index': i, 'params': {'model': 'seedance_2_5', 'mode': 'omni_reference', 'duration': 8, 'resolution': '1080p', 'aspect_ratio': '21:9',
        'generate_audio': False, 'prompt': CAM + e + STYLE + s + TEMPS,
        'medias': [{'value': SALLE, 'role': 'start_image'}, {'value': SALLE, 'role': 'end_image'}]}})
req.append({'index': 3, 'params': {'model': 'seedance_2_5', 'mode': 't2v', 'duration': 8, 'resolution': '720p', 'aspect_ratio': '1:1', 'generate_audio': False, 'prompt': NOIR + BOULE}})
req.append({'index': 4, 'params': {'model': 'seedance_2_5', 'mode': 't2v', 'duration': 5, 'resolution': '720p', 'aspect_ratio': '1:1', 'generate_audio': False, 'prompt': NOIR + EXPLO}})
req.append({'index': 5, 'params': {'model': 'seedance_2_5', 'mode': 't2v', 'duration': 5, 'resolution': '720p', 'aspect_ratio': '1:1', 'generate_audio': False, 'prompt': NOIR + BOUCLIER}})
for r in req: print(r['index'], len(r['params']['prompt']))
json.dump({'requests': req}, open('/home/claude/p3r/v3/requetes.json', 'w'), ensure_ascii=False, indent=1)
