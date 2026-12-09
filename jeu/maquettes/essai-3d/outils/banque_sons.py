# banque_sons.py : les sons pris dans une BANQUE de vrais sons (enregistrés), prêts pour le jeu.
# Romain, 9 décembre, 9 h 42 : « à chaque fois, tu me fais de la merde. Il y a vraiment un problème avec les sons. Est-ce qu'on peut aller
# chercher des sons dans une banque de données gratuite ou alors […] payante mais libre de droit, […] avec de la bonne qualité ? » ; 9 h 45 :
# « tous les sons que tu me fabriques, ils correspondent pas. Par exemple, quand le sage il balance sa rune de feu, […] un petit bruit de feu
# et après un bruit de lancement de sort. […] en fonction du trajet, il faut couper le son. Si le trajet est long, le son il est long. Si le
# trajet est court, le son il est court. Il faut que ce soit un son qu'on puisse couper. Et ensuite, quand il s'écrase sur Grosbec ou sur
# n'importe quoi, il fait un son de feu qui s'écrase » ; go à 10 h 02 : « Ok, vas-y, fais un essai. »
#
# Plus rien de fabriqué ici : chaque son est un morceau d'un vrai enregistrement (origine/sons-banque/, la liste et les licences dans
# SOURCES.md), seulement COUPÉ, fondu et mis à la bonne force. Aucun filtre, aucun mélange.
# L'essai : la rune de feu du Sage en morceaux —
#   sageFeuCharge  : pendant qu'il prépare (3 s) : un feu qui grandit ; le jeu le fond quand le sort part ou qu'il est coupé ;
#   sageFeuAllume  : le sort part : un « fwouf » court ;
#   sageFeuVol     : le vol : un souffle de feu TENU, en boucle sans couture (un WAV : un MP3 ajouterait un blanc) — le jeu le coupe à
#                    l'arrivée, en fondu très court (src/sons.js : sonVol, sonVolFin) : trajet court, son court ; trajet long, son long ;
#   sageFeuImpact  : il s'écrase : le coup tombe tout de suite.
# Ces quatre-là (les « titres ») vont dans site/sons/ et dans sons.json : le jeu les joue.
# Les AUTRES VERSIONS de chaque morceau (B, C, D…) ne vont PAS dans le jeu : elles vont dans choix-sons/, pour la feuille des sons, où Romain
# choisit à l'oreille (je n'entends pas). Pour en prendre une : échanger sa ligne avec celle du titre dans RECETTES, relancer, reconstruire.
# ⚠ Les versions venues de Mixkit (brut-mixkit/, choix-sons/mixkit/) ne sont PAS dans git : leur licence permet de s'en servir dans un jeu,
#   pas de les redonner seules ni avec des sources (SOURCES.md). Si Romain en choisit une, elle entre dans le jeu (site/sons/), sans son brut.
# Force : même règle pour tous — la force du moment le plus fort (0,4 s), mesurée au-dessus de 300 Hz (ce qu'un téléphone fait entendre : ces
# feux ont beaucoup de grave, qu'un petit haut-parleur ne rend pas), amenée à CIBLE ; les claquements arrondis au-dessus de 0,6.
# À relancer après preparer_sons.py ou sons_asmr.py, qui réécrivent sons.json.
import sys, os, json, subprocess, numpy as np, wave
from scipy.signal import butter, sosfilt
ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.dirname(ICI)
ORI = os.path.join(RAC, 'origine/sons-banque'); JEU = os.path.join(RAC, 'site/sons'); CHOIX = os.path.join(RAC, 'choix-sons')
SR = 44100; CIBLE = 0.10
S = 'brut/legit-fire-staff-%02d'; M = 'brut-mixkit/mixkit-%s'; W = 'brut/rubberduck-rpg-wood-%02d'
#  nom : (source, début, durée, genre, ce qu'on en dit dans la feuille des sons)
#  genres : choc (commence au coup), monte (grandit jusqu'à 3 s), nature (tel quel), boucle (tenu, sans couture)
MORCEAUX = [   # (le premier de chaque morceau est le titre : celui que le jeu joue)
    # (10 h 46 : « un petit bruit quand on appuie, un petit bruit vraiment léger, un peu ASMR, quand on appuie sur les icônes » : un vrai tapotement sur du bois)
    ('Quand on touche une icône de sort (très doux dans le jeu)', 'Toucher', [
        # (11 h 14 : « j'aime pas le petit son que t'as mis quand on appuie sur les icônes. Je trouve qu'il est pas agréable. Mets-moi un son un
        #  peu plus agréable. » — c'était le « toc » sur du bois, maintenant en D ; à la place : une petite bulle)
        # (11 h 19 : « c'est un son de bulle sur les icônes. […] tu me mets un son d'icône comme dans World of Warcraft. C'est un petit son d'icône,
        #  quoi, un petit tic. » : de vrais petits clics de bouton — lot « UI SFX » de Kenney, CC0)
        ('icone',  'brut/kenney-ui-click4', 0.0, 0.06, 'clic', 'Un petit « tic » net.'),
        ('iconeB', 'brut/kenney-ui-rollover2', 0.0, 0.08, 'clic', 'Un « tic » plus doux, plus rond.'),
        ('iconeC', 'brut/kenney-ui-click5', 0.0, 0.05, 'clic', 'Un « tic » encore plus court.'),
        ('iconeD', 'brut/kenney-ui-click3', 0.0, 0.09, 'clic', 'Un « clic » un peu plus marqué.'),
        ('iconeE', 'brut/bmaczero-bubbles-single2', 0.0, 0.26, 'choc', 'La bulle d’avant (pas aimée).')]),
    ('Rune de feu du Sage — il la prépare (3 secondes)', 'Feu, préparation', [
        ('sageFeuCharge',  S % 22, 2.0, 3.6, 'monte',  'Un vrai feu qui brûle, de plus en plus fort.'),
        ('sageFeuChargeB', S % 25, 0.0, 3.6, 'nature', 'Un bâton de feu qu’on fait tourner : des souffles qui reviennent, de plus en plus forts.'),
        ('sageFeuChargeC', S % 5, 1.0, 3.6, 'nature',  'Un feu plus calme, qui s’agite sur la fin.')]),
    ('Rune de feu — elle part', 'Feu, départ', [
        ('sageFeuAllume',  S % 8, 0.0, 0.95, 'choc', 'Un souffle de feu court.'),
        ('sageFeuAllumeB', S % 11, 0.0, 0.60, 'choc', 'Plus court et plus clair.'),
        ('sageFeuAllumeC', S % 6, 0.0, 0.60, 'choc', 'Court et sec.'),
        ('sageFeuAllumeD', M % 'wizard-fire-woosh-1326', 0.0, 0.70, 'choc', 'Mixkit, « Wizard fire woosh ».')]),
    ('Rune de feu — le vol (dans le jeu, il est coupé quand la rune arrive)', 'Feu, vol', [
        ('sageFeuVol',     S % 24, 1.0, 4.0, 'boucle', 'Un souffle de feu tenu, assez clair. Ici tu l’entends en entier.'),
        ('sageFeuVolB',    S % 22, 6.0, 4.0, 'boucle', 'Un souffle de feu tenu, plus grave.'),
        ('sageFeuVolC',    S % 17, 0.0, 2.1, 'choc',   'Un seul long souffle qui retombe tout seul (trop court pour un très long trajet).'),
        ('sageFeuVolD',    M % 'long-fire-beam-1336', 2.0, 4.0, 'boucle', 'Mixkit, « Long fire beam » : un jet de feu tenu.')]),
    ('Rune de feu — elle s’écrase', 'Feu, écrasement', [
        ('sageFeuImpact',  S % 1, 0.0, 1.3, 'choc', 'Un gros souffle de flammes, d’un coup.'),
        ('sageFeuImpactB', S % 18, 0.0, 2.4, 'choc', 'Un coup de feu, puis ça brûle encore deux secondes.'),
        ('sageFeuImpactC', S % 3, 0.0, 1.8, 'choc', 'Un coup de feu en deux temps.'),
        ('sageFeuImpactD', M % 'fuel-explosion-1705', 0.0, 2.0, 'choc', 'Mixkit, « Fuel explosion » : de l’essence qui s’enflamme d’un coup.'),
        ('sageFeuImpactE', M % 'big-fire-magic-swoosh-1327', 0.0, 1.5, 'choc', 'Mixkit, « Big fire magic swoosh ».')]),
    # (10 h 44 : « tu fais le soin et le sort de glace à peu près dans le même style […] pour les deux autres [le Sage, l'Alchimiste], je veux pas
    #  qu'il y ait des musiques. Je veux que ça soit vraiment des sons. »)
    ('Glace du Sage — il la prépare (1,5 seconde)', 'Glace, préparation', [
        ('glaceCharge',  'brut/artisticdude-freeze', 0.0, 2.13, 'nature', 'De la glace qui se forme, de plus en plus fort.'),
        ('glaceChargeB', 'brut/sketchman3-wind-woosh-loop', 0.5, 2.1, 'monte1.5', 'Un vent froid qui grandit.')]),
    ('Glace — elle part', 'Glace, départ', [
        ('glaceAllume',  'brut/ignasd-ice-shatter-1', 0.0, 0.42, 'choc', 'Un craquement de glace, court.'),
        ('glaceAllumeB', 'brut/artisticdude-swish-10', 0.0, 0.12, 'choc', 'Un petit sifflement d’air (un bâton qui fend l’air).')]),
    ('Glace — le vol (coupé à l’arrivée)', 'Glace, vol', [
        ('glaceVol',     'brut/sketchman3-wind-woosh-loop', 0.5, 4.0, 'boucle', 'Un souffle de vent tenu.')]),
    ('Glace — elle s’écrase', 'Glace, écrasement', [
        ('glaceImpact',  'brut/ignasd-ice-shatter-33', 0.0, 1.2, 'choc', 'De la glace qui éclate.'),
        ('glaceImpactB', 'brut/tillbehrend-glass-breaking', 0.0, 1.1, 'choc', 'Du verre qui se brise.'),
        ('glaceImpactC', 'brut/ignasd-ice-shatter-4', 0.0, 0.9, 'choc', 'De la glace qui éclate, en deux temps.')]),
    # (11 h 13 : « le son de soin du sage, il est pas terrible parce que là, on sent vraiment que c'est de l'eau. Alors que le sage, lui, il fait
    #  des runes. C'est plus un peu de la magie. » — pour lui : un souffle d'énergie, sans notes ; l'eau et les bulles restent à l'Alchimiste)
    ('Soin du Sage — il trace sa rune (2 secondes)', 'Soin du Sage, préparation', [
        ('soinRuneCharge',  'brut/qubodup-ghost-breath', 0.5, 2.6, 'monte2', 'Un souffle d’énergie, tout bas au début, qui monte petit à petit.'),
        ('soinRuneChargeB', 'brut/qubodup-earth-magic-spell', 0.0, 1.89, 'nature', 'Une magie plus grave, qui gronde un peu.'),
        ('soinRuneChargeC', 'brut/rubberduck-loop-water-01', 0.3, 2.6, 'monte2', 'De l’eau qui coule (la version d’avant).')]),
    ('Soin du Sage — le soin arrive', 'Soin du Sage', [
        # (11 h 21 : « le son final, il est pas terrible, il faut un truc un peu plus sympathique, un peu plus agréable à entendre. Là, ça fait un
        #  bruit bizarre » — c'était la vague d'énergie, maintenant en C ; à la place : un souffle de vent doux, qui enfle et retombe)
        ('soinRune',     'brut/sketchman3-wind-woosh-loop', 1.0, 1.3, 'souffle', 'Un souffle doux, qui enfle et retombe.'),
        ('soinRuneB',    'brut/ogrebane-teleport', 0.0, 1.4, 'choc', 'Un souffle de magie plus grave.'),
        ('soinRuneC',    'brut/qubodup-power-drain', 0.0, 1.7, 'choc', 'La vague d’énergie d’avant (« un bruit bizarre »).')]),
    ('Soin — un héros est soigné (Alchimiste ; le Barde garde sa musique)', 'Soin', [
        ('soinEau',      'brut/rubberduck-bubble-01', 0.0, 0.6, 'choc', 'Quelques bulles douces.'),
        ('soinEauB',     'brut/rubberduck-splash-04', 0.0, 0.9, 'choc', 'Un « plouf » rond, feutré.'),
        ('soinEauC',     'brut/bmaczero-bubbles-single2', 0.0, 0.44, 'choc', 'Une seule bulle.')]),
    # (11 h 18 : « pour l'alchimiste, tu avais mis les mêmes sons de bulles exactement pareil pour le feu, le givre et le soin. Ce serait cool
    #  que tu mettes des sons un petit peu différents » : trois bouillonnements, de trois enregistrements)
    # (11 h 22 : « tu peux mettre des bulles, mais il faut que ça soit des bulles liées un petit peu au sort. Donc pour le gel, ce serait des bulles
    #  avec un bruit de gel aussi. Pour le feu, pareil. Et pour le soin, pareil. » : des MÉLANGES de deux vrais sons — les bulles, et le son du sort)
    ('Alchimiste — sa fiole de feu (3 secondes)', 'Fiole de feu', [
        ('alchFioleFeu', 'mix:brut/tinyworlds-boiling-water@1.0+brut/legit-fire-staff-22@2.0*0.8', 0.0, 3.6, 'monte', 'De l’eau qui bout, avec le feu qui grandit.'),
        ('alchFioleFeuB','brut/tinyworlds-boiling-water', 1.0, 3.6, 'monte', 'L’eau qui bout, seule (la version d’avant).')]),
    ('Alchimiste — sa fiole de glace (1,5 seconde)', 'Fiole de glace', [
        ('alchFioleGlace','mix:brut/rubberduck-loop-bubbles-02@1.0+brut/artisticdude-freeze@0.0*0.9', 0.0, 2.1, 'nature', 'Des bulles, avec la glace qui se forme.')]),
    ('Alchimiste — sa fiole d’acide (1,5 seconde)', 'Fiole d’acide', [
        ('alchFiole',    'brut/rubberduck-loop-bubbles-02', 1.0, 2.1, 'nature', 'Une potion qui bouillonne, serré.')]),
    ('Alchimiste — il boit sa potion de soin (2 secondes)', 'Potion de soin', [
        ('alchFioleSoin','mix:brut/rubberduck-loop-bubbles-01@0.1+brut/sketchman3-wind-woosh-loop@1.0*0.5', 0.0, 2.6, 'nature', 'De grosses bulles calmes, avec un souffle doux.'),
        ('alchFioleSoinB','brut/rubberduck-loop-bubbles-01', 0.1, 2.6, 'nature', 'Les bulles seules (la version d’avant).')]),
    ('Alchimiste — il lance sa fiole', 'Lancer', [
        ('alchLance',    'brut/artisticdude-swish-09', 0.0, 0.2, 'choc', 'Un sifflement d’air court.'),
        ('alchLanceB',   'brut/artisticdude-swish-10', 0.0, 0.12, 'choc', 'Plus court encore.')]),
    ('Alchimiste — la fiole se brise (glace, acide)', 'Fiole brisée', [
        ('alchVerre',    'brut/tillbehrend-glass-breaking', 0.0, 1.1, 'choc', 'Du verre qui se brise.'),
        ('alchVerreB',   'brut/ignasd-ice-shatter-33', 0.0, 1.2, 'choc', 'De la glace qui éclate.')]),
    # (10 h 48 : « le coup, […] il y a des sortes de bruits de carillon affreux […] quand il met sa main au sol avec l'animation, là, ça fait un
    #  gros bruit, et après, […] un bruit de craquement au sol parce qu'il y a les fêlures qui apparaissent, et après, un bruit d'explosion
    #  quand ça explose. Il faut vraiment que le son soit calé sur ce qui se passe sur la vidéo. »)
    ('Coup de poing de Grosbec — sa main touche le sol', 'Choc', [
        ('coupImpact',   'brut/rubberduck-cannon-02', 0.0, 0.9, 'choc', 'Un gros coup sourd, d’un seul bloc.'),
        ('coupImpactB',  'brut/rubberduck-bang-03', 0.0, 0.9, 'choc', 'Un coup plus grave.'),
        ('coupImpactC',  'brut/themightyglider-boulder-drop', 0.0, 0.65, 'choc', 'Un rocher qui tombe (très grave : peu audible sur un téléphone).')]),
    ('Coup de poing — les fêlures (le son finit pile à l’explosion)', 'Fêlures', [
        # (11 h 09 : « je veux vraiment des craquelures, des bruits de craquelures […] c'est d'abord des craquelures et après l'explosion. Et les
        #  craquelures, elles sont importantes. Donc je veux vraiment des bruits de craquelures de terre. ») : un MONTAGE — de vrais craquements
        #  de pierre mis bout à bout, de plus en plus serrés jusqu'à l'explosion, sur un fond d'éboulement très bas (craquelures(), plus bas)
        # (11 h 23 : « le son de craquelure que t'as mis, […] il est pas terrible. Je préfère un son un peu plus... ASMR, quoi. Un son vraiment de
        #  craquement sourd. » — le montage de craquements secs passe en C ; à la place : la terre qui tremble, sourde, avec la roche qui craque dessous)
        ('coupFissures', 'mix:brut/mieki256-earthquake-shake@0.4+brut/starninjas-cave-in@0.3*0.55', 0.0, 2.0, 'versfin', 'Un craquement sourd : la terre qui tremble, la roche qui craque dessous.'),
        ('coupFissuresB','brut/starninjas-cave-in', 0.3, 2.6, 'versfin', 'De la roche qui s’éboule, en continu.'),
        ('coupFissuresD','montage:craquelures', 0.0, 2.0, 'versfin', 'Des craquements secs, de plus en plus serrés (pas aimé : « pas terrible »).'),
        ('coupFissuresC','brut/rubberduck-bfh-falling-04', 0.0, 1.2, 'versfin', 'Des débris qui tombent.')]),
    # (11 h 25 : « Pour le bruit des fissures, là, c'est pareil, c'est un gros tremblement de terre assez violent. Il n'y a pas de carillon ou de
    #  trucs bizarres. » : les crevasses qui s'ouvrent sur la place — la terre qui tremble, et l'éboulement par-dessus)
    ('Les crevasses s’ouvrent sur la place', 'Crevasses', [
        ('crevasses',    'mix:brut/mieki256-earthquake-shake@0.2+brut/starninjas-cave-in@0.3*0.8', 0.0, 3.6, 'choc', 'Un gros tremblement de terre, avec la roche qui s’éboule.'),
        ('crevassesB',   'brut/mieki256-earthquake-shake', 0.2, 3.6, 'choc', 'Le tremblement de terre seul.')]),
    ('Coup de poing — l’explosion', 'Explosion', [
        ('coupBoum',     'brut/joth-chunky-explosion', 0.0, 3.2, 'choc', 'Une grosse explosion, qui roule encore après.'),
        ('coupBoumC',    'brut/rubberduck-bang-04', 0.0, 0.9, 'choc', 'Une détonation sèche.')]),
    ('Coup de poing — l’explosion, l’autre version (le jeu tire l’une ou l’autre)', 'Explosion 2', [
        ('coupBoum2',    'brut/tinyworlds-explosion', 0.0, 0.98, 'choc', 'Une explosion plus courte.')]),
]
# (les sons d'avant que plus rien ne remplace : le jeu se tait à leur place — « enleve », comme pour les sons que Romain avait retirés)
ENLEVES = ['coupAnnonce']   # (la montée à carillons avant que son poing touche : il n'a demandé que le choc, les fêlures, l'explosion)
HP = butter(2, 300, 'highpass', fs=SR, output='sos')
def lire(f):
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
def enveloppe(x, w=0.01): n = max(1, int(SR * w)); return np.convolve(np.abs(x), np.ones(n) / n, 'same')
def fort(x, w=0.4): n = int(w * SR); return float(np.sqrt(np.convolve(x ** 2, np.ones(n) / n, 'valid').max())) if len(x) > n else float(np.sqrt((x ** 2).mean()))
def force(x):   # (un feu a des claquements secs, bien plus hauts que le reste : on les arrondit au-dessus de 0,6 — sans ça, un seul claquement tient tout le son trop bas)
    k = CIBLE / max(fort(sosfilt(HP, x)), 1e-6); k = min(k, 2.2 / max(np.abs(x).max(), 1e-6)); y = x * k; a = np.abs(y); T = 0.6
    return np.where(a > T, np.sign(y) * (T + (0.95 - T) * np.tanh((a - T) / (0.95 - T))), y)
def source(src):
    if src.startswith('montage:') or src.startswith('mix:'): return src
    for ext in ('.flac', '.mp3', '.wav'):
        if os.path.exists(os.path.join(ORI, src + ext)): return os.path.join(ORI, src + ext)
    return None
def craquelures(duree):   # (un montage : des craquements secs, de vrais sons, de plus en plus rapprochés ; dessous, l'éboulement, quatre fois moins fort)
    rng = np.random.default_rng(7); n = int(duree * SR); y = np.zeros(n + SR)
    C = [lire(os.path.join(ORI, 'brut', f + '.flac')) for f in ('themightyglider-rock-break', 'rubberduck-bfh-breaking-03', 'rubberduck-bfh-breaking-02', 'rubberduck-bfh-falling-05', 'rubberduck-bfh-breaking-01')]
    C = [c[max(0, int(np.argmax(enveloppe(c) > 0.3 * enveloppe(c).max())) - 200):][:int(0.6 * SR)] for c in C]; C = [c / (np.abs(c).max() + 1e-9) for c in C]
    for k, t in enumerate([0.05, 0.42, 0.72, 0.98, 1.2, 1.38, 1.53, 1.65, 1.75, 1.83, 1.9]):   # (les écarts se resserrent : 0,37 s au début, 0,07 s à la fin)
        c = C[k % len(C)]; v = rng.uniform(0.9, 1.12); c = np.interp(np.arange(0, len(c) - 1, v), np.arange(len(c)), c)   # (un rien plus aigu ou plus grave à chaque fois)
        i = int(t * SR); g = (0.55 + 0.45 * t / duree) * rng.uniform(0.85, 1.0); y[i:i + len(c)] += c * g
    lit = lire(os.path.join(ORI, 'brut', 'starninjas-cave-in.flac'))[int(0.3 * SR):][:n]; y[:len(lit)] += lit / (np.abs(lit).max() + 1e-9) * 0.22
    return y[:n]
def melange(spec, duree):   # « mix:A@début+B@début*force » : deux vrais sons l'un sur l'autre (chacun ramené à la même force d'abord)
    n = int(duree * SR); y = np.zeros(n)
    for k, part in enumerate(spec[4:].split('+')):
        src, reste = part.split('@'); deb, g = (reste.split('*') + ['1'])[:2] if '*' in reste else (reste, '1')
        x = lire(os.path.join(ORI, src + '.flac'))[int(float(deb) * SR):][:n]; x = x / max(fort(sosfilt(HP, x)), 1e-6) * float(g)
        if k: x *= np.clip(np.arange(len(x)) / SR / (0.75 * duree), 0, 1) ** 1.5   # (le son du sort arrive petit à petit sous les bulles)
        y[:len(x)] += x
    return y
def preparer(f, debut, duree, genre):
    x = craquelures(duree) if f == 'montage:craquelures' else melange(f, duree) if f.startswith('mix:') else lire(f); x = x[int(debut * SR):]
    if genre == 'clic':   # (un clic : dès son tout premier bruit)
        a = np.abs(x); x = x[max(0, int(np.argmax(a > 0.05 * a.max())) - 40):]
    if genre == 'choc':   # (le coup tombe tout de suite : 20 ms avant qu'il soit à moitié de sa force)
        e = enveloppe(x[:int(1.0 * SR)]); x = x[max(0, int(np.argmax(e > 0.5 * e.max())) - int(0.02 * SR)):]
    x = x[:int(duree * SR)].copy(); n = len(x)
    if genre == 'boucle':   # (la fin fondue dans le début, 0,8 s, à puissance égale : aucune couture)
        c = int(0.8 * SR); t = np.linspace(0, np.pi / 2, c); tete = x[:c].copy(); x = x[c:]; x[-c:] = x[-c:] * np.cos(t) + tete * np.sin(t)
        return force(x)
    n1 = int(0.004 * SR); x[:n1] *= np.linspace(0, 1, n1)
    if genre.startswith('monte'):   # (un son qui grandit : du quart de sa force à toute sa force, le temps de préparer le sort — monte = 3 s, monte1.5, monte2… ; le jeu le joue à sa vitesse)
        T = float(genre[5:] or 3.0); u = np.clip(np.arange(n) / SR / T, 0, 1); x *= 0.03 + 0.97 * u ** 1.7   # (11 h 21, Romain : « très très bas et petit à petit ça monte […] Pour le feu, c'est pareil, tu fais démarrer très très très bas. Et après, tu le fais arriver jusqu'au niveau actuel » : de presque rien — 3 % — à toute sa force)
    elif genre in ('nature', 'versfin'): n3 = int((0.25 if genre == 'nature' else 0.12) * SR); x[:n3] *= np.linspace(0, 1, n3)
    elif genre == 'souffle': n3 = int(0.35 * SR); x[:n3] *= np.sin(np.linspace(0, np.pi / 2, n3)) ** 2   # (il enfle en un tiers de seconde, puis retombe sur tout le reste)
    n2 = min(n - n1, max(int(0.3 * SR), n // 3)) if genre == 'choc' else int((0.12 if genre == 'versfin' else 0.3) * SR)
    if genre == 'souffle': n2 = n - int(0.4 * SR)
    if genre == 'clic': n2 = max(1, n // 4)   # (un clic : tel quel, juste sa toute fin adoucie)
    elif n < int(0.5 * SR): n2 = n // 3   # (un son très court — le toucher d'une icône : on ne fond que son dernier tiers)
    x[-n2:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n2))
    x = force(x)
    if len(x) < int(0.09 * SR): x = np.concatenate([x, np.zeros(int(0.09 * SR) - len(x))])   # (le jeu ne joue pas un son de moins de 5 centièmes : un clic est allongé d'un silence)
    return x
def ecrire(x, dossier, nom, boucle):
    os.makedirs(dossier, exist_ok=True); pcm = (np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()
    for ext in ('.mp3', '.wav'):
        if os.path.exists(os.path.join(dossier, nom + ext)): os.remove(os.path.join(dossier, nom + ext))
    if boucle:
        with wave.open(os.path.join(dossier, nom + '.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)
        return nom + '.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', os.path.join(dossier, nom + '.mp3')], input=pcm, check=True)
    return nom + '.mp3'
infos_f = os.path.join(JEU, 'sons.json'); infos = json.load(open(infos_f)); feuille = []; manque = []
for n in [k for k in infos if infos[k].get('banque')]: del infos[n]   # (les lignes d'un tour d'avant : on repart de la liste)
for sous, mot, versions in MORCEAUX:
    for k, (nom, src, debut, duree, genre, dit) in enumerate(versions):
        f = source(src); lettre = 'ABCDEFGH'[k]; mixkit = src.startswith('brut-mixkit/')
        if not f: manque.append(nom + ' ← ' + src); continue
        x = preparer(f, debut, duree, genre); titre = k == 0
        dossier = JEU if titre else os.path.join(CHOIX, 'mixkit') if mixkit else CHOIX
        fichier = ecrire(x, dossier, nom, genre == 'boucle'); e8 = enveloppe(x, 0.08); pic = float(np.argmax(e8) / SR)
        if genre == 'versfin': pic = len(x) / SR - 0.1   # (il finit sur le moment — l'explosion : le jeu le fait partir pour ça, et le fond lui-même)
        if titre: infos[nom] = dict({'d': round(len(x) / SR, 3), 'pic': round(pic, 3), 'banque': os.path.basename(src)}, **({'boucle': True} if genre == 'boucle' else {}))
        e = {'id': nom + '@banque', 'f': fichier, 'de': os.path.relpath(os.path.join(dossier, fichier), RAC), 't': mot + ' ' + lettre + (' — dans le jeu' if titre else ''), 'q': dit, 'd': round(len(x) / SR, 3), 'neuf': True}
        if titre: e['sous'] = sous
        feuille.append(e)
        print('%-15s %-32s %-6s %4.2f s  pic %4.2f  force %.3f (>300 Hz %.3f)  crête %.2f  %s' % (nom, os.path.basename(src), genre, len(x) / SR, pic, fort(x), fort(sosfilt(HP, x)), np.abs(x).max(), 'LE JEU' if titre else 'au choix' + (' (Mixkit : pas dans git)' if mixkit else '')))
for n in ENLEVES:
    if n in infos: infos[n]['enleve'] = True
json.dump(infos, open(infos_f, 'w'), ensure_ascii=False, separators=(',', ':'))   # (même écriture que preparer_sons.py)
os.makedirs(CHOIX, exist_ok=True)
json.dump({'titre': 'LES VRAIS SONS (enregistrés, pris dans des banques) — à choisir à l’oreille', 'sons': feuille}, open(os.path.join(CHOIX, 'feuille.json'), 'w'), ensure_ascii=False, indent=1)
print(len(feuille), 'sons de banque ; dans le jeu :', ', '.join(v[0][0] for _, _, v in MORCEAUX))
if manque: print('⚠ PAS FAITS (source absente — Mixkit n’est pas dans git : SOURCES.md) :', '; '.join(manque))
