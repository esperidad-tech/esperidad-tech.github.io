# voix_grosbec.py <dossier des voix brutes> <dossier de sortie> : les cris de Grosbec, prêts pour le jeu.
# Romain, 7 décembre, 13 h 56 : « j'aimerais bien que Grosbec, il annonce un petit peu ses attaques, quoi. Donc tu peux me faire quelques lignes
# de dialogue et je ne sais pas si tu arrives à générer des voix d'un vieillard en train de crier à travers une sorte de casque. Mais que ça soit
# harmonieux, quoi, que ça fasse pas criard. »
# Les phrases sont dites par une voix d'homme de Higgsfield (ElevenLabs v4, « Desmond » : la plus sombre des voix essayées), d'une voix forte mais
# sans hurler (crié, toutes montaient à 280 Hz : criard). Ici on en fait un vieil homme dans son armure :
#  - un ton plus bas (2 demi-tons), sans changer la vitesse ;
#  - un léger chevrotement (5,5 fois par seconde) : la voix d'un vieillard ;
#  - le casque : le très grave et l'aigu coupés (130 Hz – 4,2 kHz : jamais criard), une bosse vers 900 Hz (le métal qui résonne), trois échos
#    très courts (7, 13 et 19 ms : l'intérieur du casque), puis un peu de la place (60 et 110 ms) ;
#  - doucement comprimé, une fin fondue, la même force pour toutes.
# Les phrases, leurs noms et le moment du jeu où il les dit : VOIX, plus bas (le jeu : sons.js, sonVoix).
import sys, os, glob, subprocess, numpy as np
VOIX = {   # nom : (phrase, quand)
    'approchez': ('Approchez, petits héros !', 'le combat commence'),
    'ciel': ('Que le ciel vous écrase !', 'les cristaux'),
    'brulez': ('Brûlez !', 'la vague de lave'),
    'genoux': ('À genoux !', 'le coup de poing'),
    'gelez': ('Gelez sur place !', 'la main de glace'),
    'chaleur': ('Sentez la chaleur !', 'la main de feu'),
    'reparez': ('Mes petits, réparez-moi !', 'les robots réparateurs'),
    'bulle': ('Vous ne m’aurez pas !', 'il se met sous sa bulle'),
    'assez': ('Assez !', 'le deuxième tiers'),
    'payer': ('Vous allez me le payer !', 'le troisième tiers'),
    'geste': ('Plus un geste !', 'les doigts'),
    'lanterne': ('Lanterne, à moi !', 'le rayon d’une lanterne'),
    'toucher': ('Essayez donc de me toucher !', 'la coque'),
    'dansez': ('Dansez !', 'la danse des anneaux'),
    'fin': ('Non… pas mon armure…', 'l’armure tombe'),
}
SR = 44100
CHAINE = ('asetrate=44100*0.891,aresample=44100,atempo=1.1224,'      # (un ton plus bas, même vitesse)
          'vibrato=f=5.5:d=0.10,'                                    # (le chevrotement)
          'highpass=f=130,lowpass=f=4200,equalizer=f=900:t=q:w=1.3:g=5,equalizer=f=2600:t=q:w=1.5:g=-3,'
          'aecho=0.85:0.55:7|13|19:0.32|0.22|0.14,'                  # (l'intérieur du casque)
          'aecho=0.9:0.4:60|110:0.18|0.1,'                           # (un peu de la place)
          'acompressor=threshold=-18dB:ratio=3:attack=8:release=120')
def lire(f, filtre):
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f, '-af', filtre, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
for nom in VOIX:
    f = os.path.join(src, nom + '.mp3')
    if not os.path.exists(f): print('manque', nom); continue
    x = lire(f, CHAINE); e = np.convolve(np.abs(x), np.ones(441) / 441, 'same'); ok = np.where(e > 0.02 * e.max())[0]
    x = x[max(0, ok[0] - 441):min(len(x), ok[-1] + int(0.35 * SR))].copy()   # (le silence d'avant enlevé ; on garde la queue de l'écho)
    n = int(0.25 * SR); x[-n:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n)); x[:220] *= np.linspace(0, 1, 220)
    w = int(0.3 * SR); r = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'valid').max()); x *= min(0.16 / r, 0.9 / np.abs(x).max())
    g = os.path.join(out, 'voix-' + nom + '.mp3')
    subprocess.run(['ffmpeg', '-v', 'quiet', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '80k', g], input=np.clip(x, -1, 1).astype(np.float32).tobytes(), check=True)
    print('%-10s %.2f s  %3d ko  « %s »  (%s)' % (nom, len(x) / SR, os.path.getsize(g) // 1024, VOIX[nom][0], VOIX[nom][1]))
