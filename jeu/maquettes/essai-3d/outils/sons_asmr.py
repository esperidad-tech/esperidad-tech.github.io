#!/usr/bin/env python3
# sons_asmr.py — les bruitages de la phase 2 RECOMPOSÉS en sons doux, façon ASMR (Romain, 9 déc., 8 h 38) :
#   « Mais j'ai l'impression que tu as tout rendu sourd. C'est les mêmes sons un peu pourris, mais tu les as rendus sourds. C'est pas ça
#     que je veux. Moi, je veux des sons ASMR, des sons agréables. Va regarder des listes de sons ASMR. Et mets-moi ce genre de son, quoi.
#     Par exemple, Gros Bec, quand tu fais ses sorts, c'est toujours un son strident, mais […] t'as enlevé la partie aiguë. »
#
# Donc on ne filtre plus les anciens sons : chacun des 69 bruitages est REFAIT avec les sons des listes ASMR (asmr_kit.py) — souffles,
# tapotements sur du bois et du verre, glaçons, gouttes et bulles, feu de cheminée, froissement, petits cailloux, ronronnement, bourdon
# chaud, bol chantant, kalimba, battement de cœur, bouchon, gorgées, brosse. Ce que fait le son dans le jeu ne change pas :
#   - même durée ; les sons qui montent jusqu'à un moment (cristauxAppel, coupAnnonce, coupFissures, doigts) gardent ce moment (`pic`) ;
#   - les sons d'un événement (un coup, un impact, une explosion) frappent tout de suite (le jeu les lance au moment même) ;
#   - les sons de charge (les sorts du Sage, de l'Alchimiste) montent jusqu'au bout (le jeu les coupe en fondu quand le sort part) ;
#   - les boucles (givre, pierre brûlante, rayon) bouclent sans couture.
# Pas touchés (Romain les aime, ou déjà refaits doux) : les cristaux, les rochers, l'atterrissage, la vague et son feu, le saut, les
# chutes, le tic, le début et la fin du combat ; les voix ; la musique.
# Force : celle de l'original (origine/sons-avant-asmr/) moins 4 dB, comme le tour d'avant. Les sons du deuxième tour sont gardés dans
# origine/sons-adoucis2/ (pour revenir en arrière : les recopier dans site/sons/).
#   python3 outils/sons_asmr.py            → tous
#   python3 outils/sons_asmr.py soin bulle → seulement ceux-là
import os, sys, json, shutil, zlib, numpy as np
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asmr_kit as K
from asmr_kit import (SR, petillement, souffle, bois, bambou, kalimba, bol, glacon, gong, goutte, pop, bouchon, glou, crepitement, froissement, gravier,
                      ronron, bourdon, grince, thump, whoomp, coeur, bouffee, brosse, salle, courbe, brun, rose, blanc, bas, bande, Piste, n_)
from adoucir_sons2 import lire, ecrire, mesure

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SONS = os.path.join(ICI, 'site', 'sons'); AVANT = os.path.join(ICI, 'origine', 'sons-avant-asmr'); TOUR2 = os.path.join(ICI, 'origine', 'sons-adoucis2')
G3, A3, B3, C4, D4, E4, G4, A4, B4, C5, D5, E5, G5 = 196, 220, 247, 262, 294, 330, 392, 440, 494, 523, 587, 659, 784

def N(x): return x / (np.abs(x).max() + 1e-12)
def lu(a, b): return float(np.exp(K.RNG.uniform(np.log(a), np.log(b))))
def env(d, pts): return courbe(d, pts)
def S(d, centre, larg, pts, air=0.0): return souffle(d, centre, larg, air) * env(d, pts)
def tex(x, pts): return N(x) * env(len(x) / SR, pts)

R = {}
def son(*noms, rev=(1.0, 0.18), boucle=False):
    def f(fn):
        for n in noms: R[n] = (fn, rev, boucle)
        return fn
    return f

# ======================= les héros =======================
@son('soin', rev=(1.4, 0.26))
def _(p, D, P):   # un héros est soigné : quatre lames de kalimba qui montent, un bol chaud, un souffle doux, deux petites bulles
    for t, f, g in [(0.03, G4, 0.7), (0.10, B4, 0.62), (0.17, D5, 0.66), (0.26, G5, 0.55)]: p.mettre(N(kalimba(f)), t, g)
    p.mettre(N(bol(G3)), 0.03, 0.4); p.mettre(S(1.2, lambda u: 500 + 400 * u, 0.9, [(0, 0), (0.1, 1), (1.2, 0)]), 0.0, 0.5)
    p.mettre(N(goutte(620, 1.6, 0.05)), 0.38, 0.22); p.mettre(N(goutte(820, 1.5, 0.045)), 0.52, 0.18)
    p.mettre(tex(petillement(1.4, lambda u: 50 * (1 - u) + 4), [(0, 0), (0.05, 1), (1.4, 0)]), 0.03, 0.22)

@son('sageSoin', rev=(1.4, 0.26))
def _(p, D, P):   # le Sage prépare un soin (ça dure le temps du sort) : un bourdon chaud qui enfle, des lames de kalimba de plus en plus présentes
    p.mettre(N(bol(G3, long=0.8)), 0.04, 0.3)
    p.mettre(N(bourdon(D, G3 / 2, 5, 900)) * env(D, [(0, 0), (D * 0.8, 0.6), (D, 0.4)]), 0, 0.5)
    p.mettre(S(D, lambda u: 380 + 420 * u, 0.9, [(0, 0), (D * 0.85, 0.8), (D, 0.5)]), 0, 0.45)
    for i, (t, f) in enumerate([(0.2, G4), (0.6, B4), (0.95, D5), (1.3, G4), (1.6, B4), (1.9, D5), (2.2, G5), (2.45, D5)]):
        if t < D - 0.1: p.mettre(N(kalimba(f, long=0.7)), t, 0.28 + 0.05 * i)
    p.mettre(tex(petillement(D, lambda u: 8 + 40 * u), [(0, 0), (D * 0.85, 1), (D, 0.7)]), 0, 0.22)

@son('alchSoin', rev=(1.1, 0.2))
def _(p, D, P):   # l'Alchimiste boit sa potion : le bouchon, deux gorgées, des bulles qui montent et deux lames de kalimba
    p.mettre(N(bouchon()), 0.12, 0.7); p.mettre(N(glou(165)), 0.65, 0.75); p.mettre(N(glou(150)), 1.0, 0.7)
    for i, f in enumerate([560, 700, 860, 1000]): p.mettre(N(goutte(f, 1.6, 0.045)), 1.45 + i * 0.07, 0.25)
    p.mettre(N(kalimba(D5)), 1.72, 0.6); p.mettre(N(kalimba(G5)), 1.8, 0.5); p.mettre(N(bol(G3, long=0.6)), 1.72, 0.4)
    p.mettre(S(1.1, 600, 0.9, [(0, 0), (0.3, 0.6), (1.1, 0)]), 1.45, 0.35)
    p.mettre(tex(petillement(1.0, lambda u: 60 * (1 - u) + 4), [(0, 0), (0.05, 1), (1.0, 0)]), 1.45, 0.22)

@son('releve', rev=(1.4, 0.28))
def _(p, D, P):   # le héros se relève : une gamme de kalimba qui monte, un bol, un souffle qui monte avec
    for i, (t, f) in enumerate([(0.04, G4), (0.16, A4), (0.28, B4), (0.40, D5), (0.52, E5), (0.68, G5)]): p.mettre(N(kalimba(f)), t, 0.42 + 0.06 * i)
    p.mettre(N(bol(G3)), 0.68, 0.45); p.mettre(S(1.3, lambda u: 350 + 600 * u, 0.9, [(0, 0), (0.7, 0.8), (1.3, 0)]), 0.0, 0.45)
    p.mettre(tex(petillement(1.4, lambda u: 10 + 50 * np.sin(np.pi * u)), [(0, 0), (0.7, 1), (1.4, 0)]), 0.0, 0.22)

@son('bardePart', rev=(1.2, 0.25))
def _(p, D, P):   # un souffle musical : un whoosh doux et deux notes
    p.mettre(S(1.3, lambda u: 450 + 400 * np.sin(np.pi * u), 0.85, [(0, 0), (0.25, 1), (1.3, 0)]), 0.0, 0.6)
    p.mettre(N(kalimba(B4)), 0.18, 0.5); p.mettre(N(kalimba(D5)), 0.28, 0.6)
    p.mettre(tex(petillement(1.0, lambda u: 40 * (1 - u) + 4), [(0, 0), (0.05, 1), (1.0, 0)]), 0.15, 0.22)

@son('sageChargeFeu', rev=(0.9, 0.15))
def _(p, D, P):   # le Sage trace une rune de feu : un feu de cheminée qui prend, de plus en plus vif, et son souffle chaud
    p.mettre(tex(crepitement(D, lambda u: 6 + 70 * u ** 1.5, braises=0.6), [(0, 0.3), (D * 0.85, 1), (D, 0.8)]), 0, 0.8)
    p.mettre(S(D, lambda u: 280 + 240 * u, 0.9, [(0, 0), (D * 0.9, 0.9), (D, 0.6)]), 0, 0.5)
    p.mettre(N(bourdon(D, lambda u: 82 + 20 * u, 5, 700)) * env(D, [(0, 0), (D, 0.6)]), 0, 0.3)

@son('sageChargeGlace', rev=(1.1, 0.2))
def _(p, D, P):   # le Sage trace une rune de glace : des glaçons qui tintent doucement dans un verre, du givre, un petit vent froid
    p.mettre(N(bol(E4, long=0.6)), 0.04, 0.3)
    ts = [0.05, 0.3, 0.52, 0.72, 0.9, 1.06, 1.22, 1.38, 1.52, 1.66, 1.8, 1.93]
    for i, t in enumerate(ts):
        if t < D - 0.05: p.mettre(N(glacon(lu(650, 1050))), t, 0.28 + 0.035 * i)
    p.mettre(tex(froissement(D, lambda u: 8 + 30 * u, ((600, 1600), (1200, 3200), (2400, 6000)), (0.3, 0.4, 0.3)), [(0, 0.2), (D, 1)]), 0, 0.25)
    p.mettre(S(D, lambda u: 700 + 300 * u, 0.9, [(0, 0), (D * 0.9, 0.8), (D, 0.6)]), 0, 0.4)

@son('alchChargeFeu', rev=(1.0, 0.16))
def _(p, D, P):   # l'Alchimiste prépare une bombe de feu : le bouchon, le liquide qu'on verse, l'allumette, la flamme qui prend
    p.mettre(N(bouchon()), 0.22, 0.6)
    L = 1.3; y = np.zeros(n_(L))
    for t in np.cumsum(K.RNG.exponential(1 / 32, 60)):
        if t < L - 0.1: g = N(goutte(lu(320, 820), 1.5, lu(0.03, 0.06))) * np.exp(K.RNG.normal(0, 0.35)); i = n_(t); y[i:i + len(g)] += g[:len(y) - i]
    y = N(y) * env(L, [(0, 0), (0.15, 1), (1.1, 0.9), (L, 0)]) * 0.5 + tex(bande(brun(n_(L)), 180, 600), [(0, 0), (0.2, 0.3), (1.1, 0.3), (L, 0)]) * 0.25
    p.mettre(y, 0.6, 0.8)
    p.mettre(tex(froissement(0.14, 90, ((1200, 3200), (2200, 6000)), (0.6, 0.4), (6, 16)), [(0, 1), (0.14, 0.2)]), 2.3, 0.45)   # (l'allumette qu'on frotte)
    p.mettre(S(1.25, lambda u: 430 - 120 * u, 1.0, [(0, 0), (0.08, 1), (0.9, 0.7), (1.25, 0.6)]), 2.36, 0.7)
    p.mettre(tex(crepitement(1.2, 30, braises=0.4), [(0, 0), (0.15, 0.8), (1.2, 1)]), 2.4, 0.45)

@son('alchChargeGlace', rev=(1.0, 0.16))
def _(p, D, P):   # l'Alchimiste prépare une fiole de glace : la fiole qu'on secoue (le liquide qui clapote), puis un tintement
    for k, t in enumerate([0.25, 0.65, 1.05, 1.42]):
        for j in range(6):
            p.mettre(N(goutte(lu(240, 560), 1.5, lu(0.03, 0.05))), t + K.RNG.uniform(0, 0.13), 0.25 + 0.04 * k)
        p.mettre(brosse(0.18, 800), t, 0.35)
    p.mettre(N(glacon(lu(820, 950))), 1.8, 0.55); p.mettre(N(glacon(lu(650, 760))), 1.86, 0.35)
    p.mettre(tex(froissement(0.5, 25, ((600, 1600), (1200, 3200))), [(0, 0), (0.1, 1), (0.5, 0)]), 1.6, 0.2)

@son('alchPart', rev=(1.0, 0.15))
def _(p, D, P):   # la fiole lancée : un whoosh qui s'éloigne
    p.mettre(S(D, lambda u: 650 - 300 * u, 0.9, [(0, 0), (0.12, 1), (D, 0)]), 0, 0.8); p.mettre(N(glacon(780)), 0.0, 0.12)

@son('alchImpactFeu', rev=(1.0, 0.2))
def _(p, D, P):   # la bombe éclate : la fiole qui tinte en se cassant, la bouffée de feu, les braises qui crépitent
    for k in range(5): p.mettre(N(glacon(lu(700, 1100))), 0.03 + k * 0.014, 0.42 - 0.06 * k)
    p.mettre(N(whoomp(1.0, 88, 40, 480)), 0.02, 0.85)
    p.mettre(tex(crepitement(D - 0.1, lambda u: 45 * (1 - u) + 4, braises=0.5), [(0, 1), (D - 0.1, 0)]), 0.08, 0.4)
    for t in (0.26, 0.42, 0.61): p.mettre(N(glacon(lu(650, 950))), t, 0.12)

@son('alchImpactGlace', rev=(1.0, 0.2))
def _(p, D, P):   # la fiole de glace éclate : le verre qui tinte, un petit choc, le givre qui crisse et s'étend
    for k in range(5): p.mettre(N(glacon(lu(680, 1100))), 0.03 + k * 0.013, 0.45 - 0.06 * k)
    p.mettre(N(thump(130, 60, 0.3)), 0.02, 0.45); p.mettre(bouffee(0.3, 900), 0.02, 0.35)
    p.mettre(tex(froissement(1.7, lambda u: 70 * (1 - u) + 4, ((600, 1600), (1200, 3200), (2400, 6000)), (0.3, 0.4, 0.3)), [(0, 1), (1.7, 0)]), 0.04, 0.55)
    for t in (0.35, 0.55, 0.8, 1.05): p.mettre(N(glacon(lu(650, 950))), t, 0.13)

@son('partFeu', rev=(1.0, 0.16))
def _(p, D, P):   # une boule de feu qui file : un souffle chaud qui s'éloigne, quelques braises
    p.mettre(N(thump(100, 50, 0.3)), 0.02, 0.25)
    p.mettre(S(D, lambda u: 430 - 130 * u, 0.9, [(0, 0), (0.15, 1), (D, 0)]), 0, 0.8)
    p.mettre(tex(crepitement(D, lambda u: 30 * (1 - u) + 3, braises=0.5), [(0, 1), (D, 0)]), 0, 0.3)

@son('partGlace', rev=(1.0, 0.16))
def _(p, D, P):   # un éclat de glace qui part : un souffle frais qui s'éloigne, un tintement
    p.mettre(S(D, lambda u: 900 - 350 * u, 0.8, [(0, 0), (0.1, 1), (D, 0)]), 0, 0.8); p.mettre(N(glacon(850)), 0.02, 0.3)
    p.mettre(tex(froissement(D, lambda u: 20 * (1 - u), ((600, 1600), (1200, 3200))), [(0, 1), (D, 0)]), 0, 0.15)

@son('sagePartFeu', rev=(1.0, 0.16))
def _(p, D, P):   # la roue de feu du Sage : un souffle chaud qui tourne (« wouf wouf wouf ») et s'éloigne
    s = souffle(D, lambda u: 480 - 150 * u, 0.9); t = np.arange(len(s)) / SR; am = 1 - 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * (7 - 2 * t / D) * t))
    p.mettre(s * am * env(D, [(0, 0), (0.12, 1), (D, 0)]), 0, 0.85)
    p.mettre(tex(crepitement(D, lambda u: 35 * (1 - u) + 3, braises=0.4), [(0, 1), (D, 0)]), 0, 0.35)

@son('sagePartGlace', rev=(1.0, 0.16))
def _(p, D, P):   # l'éclat de glace du Sage : deux glaçons qui tintent, un souffle frais qui s'éloigne
    p.mettre(N(glacon(760)), 0.02, 0.38); p.mettre(N(glacon(960)), 0.07, 0.3)
    p.mettre(S(D, lambda u: 850 - 330 * u, 0.85, [(0, 0), (0.1, 1), (D, 0)]), 0, 0.75)

@son('impactFeu', rev=(1.1, 0.2))
def _(p, D, P):   # le sort de feu touche l'armure : une grosse bouffée ronde, un « dong » feutré, les braises
    p.mettre(N(whoomp(1.1, 90, 40, 450)), 0.02, 0.9); p.mettre(N(gong(110, long=0.6)), 0.02, 0.32)
    p.mettre(tex(crepitement(D - 0.1, lambda u: 45 * (1 - u) + 3, braises=0.5), [(0, 1), (D - 0.1, 0)]), 0.05, 0.35)

@son('impactGlace', rev=(1.1, 0.2))
def _(p, D, P):   # le sort de glace touche l'armure : des glaçons qui tintent, un « dong » feutré, le givre qui crisse
    for k in range(4): p.mettre(N(glacon(lu(680, 1050))), 0.02 + k * 0.016, 0.45 - 0.07 * k)
    p.mettre(N(gong(147, long=0.5)), 0.02, 0.3); p.mettre(N(thump(120, 60, 0.25)), 0.02, 0.4)
    p.mettre(tex(froissement(1.4, lambda u: 60 * (1 - u) + 3, ((600, 1600), (1200, 3200), (2400, 6000)), (0.3, 0.4, 0.3)), [(0, 1), (1.4, 0)]), 0.03, 0.42)

@son('blesse', rev=(0.8, 0.14))
def _(p, D, P):   # le héros est touché : un coup sourd (un coussin), une bouffée, un petit grésillement doux
    p.mettre(N(thump(120, 55, 0.4)), 0.02, 1.0); p.mettre(bouffee(0.25, 700), 0.02, 0.35)
    p.mettre(tex(crepitement(0.6, lambda u: 30 * (1 - u), braises=0.2), [(0, 1), (0.6, 0)]), 0.05, 0.25)

@son('mort', rev=(1.4, 0.24))
def _(p, D, P):   # le héros tombe : un froissement d'habits, une chute lourde et douce, un bol grave
    p.mettre(brosse(0.3, 600), 0.0, 0.4); p.mettre(N(thump(95, 40, 0.7)), 0.12, 1.0); p.mettre(N(bol(98, long=0.8)), 0.12, 0.35)
    p.mettre(tex(gravier(0.6, lambda u: 30 * (1 - u), (350, 1000)), [(0, 1), (0.6, 0)]), 0.15, 0.2)

@son('contre', rev=(1.1, 0.2))
def _(p, D, P):   # un héros contre le sort : un « pouf » d'air, un « tok » de bambou, un bol qui chante doucement, une bulle
    p.mettre(bouffee(0.4, 850), 0.02, 0.8); p.mettre(N(bambou(440)), 0.02, 0.5); p.mettre(N(bol(D4, long=0.6)), 0.04, 0.35)
    p.mettre(N(goutte(500, 1.8, 0.07)), 0.15, 0.3)

# ======================= Grosbec : les cristaux, la vague, le coup de poing =======================
@son('cristauxAppel', rev=(1.4, 0.24))
def _(p, D, P):   # il lève les mains au ciel (monte jusqu'à P) : un souffle qui monte, des tintements de verre de plus en plus serrés, deux bols
    p.mettre(S(D, lambda u: 250 + 650 * np.minimum(1, u * D / P), 0.9, [(0, 0), (P, 1), (P + 0.3, 0.3), (D, 0)]), 0, 0.55)
    ts = P - 1.5 * (0.72 ** np.arange(12)); ts = ts[ts > 0.15]
    for i, t in enumerate(ts): p.mettre(N(glacon(700 + 400 * i / len(ts))), t, 0.15 + 0.4 * i / len(ts))
    p.mettre(N(bol(A3)), P, 0.6); p.mettre(N(bol(E4)), P, 0.4); p.mettre(N(glacon(1050)), P, 0.5)

@son('vagueAnnonce', rev=(1.0, 0.2))
def _(p, D, P):   # il lève sa grosse jambe : un frottement grave qui force, un souffle de vérin, un gros « toc » de bois
    p.mettre(N(grince(1.2, lambda u: 25 + 30 * u, (160, 380, 700))) * env(1.2, [(0, 0), (0.9, 1), (1.2, 0)]), 0.0, 0.45)
    p.mettre(S(1.5, 420, 1.0, [(0, 0), (0.6, 0.5), (1.2, 0.8), (1.5, 0)]), 0.0, 0.5); p.mettre(N(bois(220, sec=1.6)), P, 0.65)

@son('pasRobot', rev=(1.2, 0.22))
def _(p, D, P):   # il tape du pied : un gros coup sourd, une bouffée, des petits cailloux qui roulent
    p.mettre(N(thump(85, 35, 0.8)), 0.02, 1.0); p.mettre(bouffee(0.5, 320), 0.02, 0.4)
    p.mettre(tex(gravier(1.3, lambda u: 70 * (1 - u), (350, 1100)), [(0, 1), (1.3, 0)]), 0.05, 0.35)

@son('coupAnnonce', rev=(0.9, 0.15))
def _(p, D, P):   # son gant se charge (monte jusqu'à P, le poing qui touche) : un feu qui crépite de plus en plus vite, un souffle et un bourdon qui montent
    p.mettre(tex(crepitement(D, lambda u: 5 + 110 * np.minimum(1, u * D / P) ** 1.6, braises=0.6), [(0, 0.2), (P, 1), (D, 0.3)]), 0, 0.7)
    p.mettre(S(D, lambda u: 250 + 550 * np.minimum(1, u * D / P), 0.9, [(0, 0), (P, 1), (D, 0.2)]), 0, 0.6)
    p.mettre(N(bourdon(D, lambda u: 55 + 30 * np.minimum(1, u * D / P), 6, 800)) * env(D, [(0, 0), (P, 1), (D, 0.2)]), 0, 0.45)

@son('coupImpact', rev=(1.6, 0.24))
def _(p, D, P):   # le poing frappe le sol : une énorme bouffée ronde, un « dong » très grave et feutré, des cailloux, le sol qui gronde
    p.mettre(N(whoomp(1.6, 70, 28, 380)), 0.02, 1.0); p.mettre(N(thump(60, 30, 1.0)), 0.02, 0.6); p.mettre(N(gong(73, long=0.7)), 0.02, 0.2)
    p.mettre(tex(gravier(2.2, lambda u: 80 * (1 - u), (350, 1200)), [(0, 1), (2.2, 0)]), 0.08, 0.35)
    p.mettre(tex(bas(brun(n_(D)), 150), [(0, 0), (0.05, 1), (D, 0)]), 0, 0.35)

@son('coupFissures', rev=(1.1, 0.2))
def _(p, D, P):   # le sol se fend (monte jusqu'à P, l'explosion) : des craquements graves de plus en plus serrés, un grondement qui enfle
    ts = []; t = 0.08
    while t < P - 0.02: ts.append(t); t += max(0.035, 0.35 * (1 - t / P) ** 1.3)
    for i, t in enumerate(ts): p.mettre(N(bois(lu(300, 600), sec=0.5)), t, 0.15 + 0.3 * t / P)
    p.mettre(tex(froissement(D, lambda u: 4 + 40 * np.minimum(1, u * D / P)), [(0, 0.25), (P, 1), (D, 0.3)]), 0, 0.85)
    p.mettre(tex(bas(brun(n_(D)), 180), [(0, 0.1), (P, 1), (D, 0.3)]), 0, 0.2)   # (le jeu ajoute son propre grondement)

@son('coupBoum', rev=(1.6, 0.25))
def _(p, D, P):   # l'explosion qui sort du sol : une grosse bouffée ronde, l'air qui s'étend, les débris (des cailloux) qui retombent
    p.mettre(N(whoomp(1.8, 65, 26, 400)), 0.02, 1.0)
    p.mettre(S(2.0, lambda u: 600 - 350 * u, 1.0, [(0, 0), (0.04, 1), (2.0, 0)]), 0.02, 0.5)
    p.mettre(tex(gravier(3.5, lambda u: 50 * (1 - u) ** 1.5, (350, 1200)), [(0, 1), (3.5, 0)]), 0.25, 0.3)
    p.mettre(tex(bas(brun(n_(D)), 140), [(0, 0), (0.05, 1), (D, 0)]), 0, 0.35)

@son('coupBoum2', rev=(1.6, 0.25))
def _(p, D, P):   # (deuxième version : plus grave, plus grondante, des braises)
    p.mettre(N(whoomp(1.9, 58, 24, 340)), 0.02, 1.0)
    p.mettre(S(2.2, lambda u: 520 - 300 * u, 1.0, [(0, 0), (0.05, 1), (2.2, 0)]), 0.02, 0.45)
    p.mettre(tex(bas(brun(n_(D)), 120), [(0, 0), (0.08, 1), (D * 0.6, 0.6), (D, 0)]), 0, 0.5)
    p.mettre(tex(crepitement(D - 0.3, lambda u: 35 * (1 - u) + 2, braises=0.6), [(0, 1), (D - 0.3, 0)]), 0.2, 0.3)
    p.mettre(tex(gravier(2.5, lambda u: 35 * (1 - u), (300, 1000)), [(0, 1), (2.5, 0)]), 0.3, 0.25)

# ======================= Grosbec : les mains =======================
@son('mainGlace', rev=(1.3, 0.22))
def _(p, D, P):   # une main de glace : un souffle froid, un bol, des glaçons qui tintent çà et là, du givre
    p.mettre(S(D, lambda u: 650 + 350 * u, 0.85, [(0, 0), (0.5, 0.9), (2.2, 0.6), (D, 0)]), 0, 0.6); p.mettre(N(bol(E4)), 0.35, 0.35)
    for t in (0.3, 0.55, 0.9, 1.2, 1.55, 1.9, 2.25): p.mettre(N(glacon(lu(700, 1050))), t, lu(0.25, 0.45))
    p.mettre(tex(froissement(D, 15, ((600, 1600), (1200, 3200), (2400, 6000)), (0.3, 0.4, 0.3)), [(0, 0), (0.5, 1), (2.4, 0.6), (D, 0)]), 0, 0.2)

@son('mainFeu', rev=(1.3, 0.22))
def _(p, D, P):   # une main de feu : la flamme qui prend (« fwoosh »), un feu qui crépite, un grondement grave
    p.mettre(S(D, lambda u: 300 + 150 * u, 1.0, [(0, 0), (0.35, 1), (2.2, 0.6), (D, 0)]), 0, 0.7); p.mettre(N(thump(80, 45, 0.5)), 0.3, 0.35)
    p.mettre(tex(crepitement(D, lambda u: 15 + 30 * np.sin(np.pi * u), braises=0.6), [(0, 0), (0.4, 1), (2.4, 0.7), (D, 0)]), 0, 0.42)
    p.mettre(N(bourdon(D, 65, 4, 500)) * env(D, [(0, 0), (0.5, 0.7), (2.4, 0.5), (D, 0)]), 0, 0.15)

@son('givreBoucle', boucle=True, rev=(1.0, 0.15))
def _(p, D, P):   # le sol gèle (en boucle) : la neige qui crisse doucement, un petit vent froid, un glaçon de temps en temps
    p.mettre(bas(tex(froissement(D, 14, ((600, 1600), (1200, 3200), (2400, 6000)), (0.3, 0.4, 0.3)), [(0, 1), (D, 1)]), 6000), 0, 0.3)
    p.mettre(souffle(D, lambda u: 650 + 150 * np.sin(2 * np.pi * 3 * u), 1.0, 0.25) * (0.75 + 0.25 * np.sin(2 * np.pi * np.arange(n_(D)) / SR / 2.3)), 0, 0.42)
    t = 0.4
    while t < D - 0.3: p.mettre(N(glacon(lu(700, 1000))), t, lu(0.1, 0.18)); t += lu(0.8, 1.6)

@son('pierreBoucle', boucle=True, rev=(1.0, 0.15))
def _(p, D, P):   # le sol brûlant (en boucle) : une marmite qui mijote (des bulles graves), un pétillement très doux, un grondement chaud
    t = 0.05
    while t < D - 0.2: p.mettre(N(goutte(lu(240, 600), 1.5, lu(0.04, 0.08))), t, lu(0.15, 0.35)); t += K.RNG.exponential(1 / 7)
    p.mettre(tex(petillement(D, 30), [(0, 1), (D, 1)]), 0, 0.35)
    p.mettre(tex(bas(brun(n_(D)), 200), [(0, 1), (D, 1)]), 0, 0.15)
    p.mettre(tex(crepitement(D, 8, braises=0.3), [(0, 1), (D, 1)]), 0, 0.4)

@son('eclateGlace', rev=(1.3, 0.24))
def _(p, D, P):   # la zone de glace éclate : une bouffée froide, un coup, une pluie de glaçons qui tintent et retombent, le givre
    p.mettre(bouffee(0.4, 900), 0.02, 0.6); p.mettre(N(thump(110, 50, 0.35)), 0.02, 0.5)
    ts = 0.03 + np.cumsum(K.RNG.exponential(0.09, 16)) * np.linspace(0.6, 1.6, 16)
    for i, t in enumerate(ts):
        if t < D - 0.3: p.mettre(N(glacon(lu(650, 1150))), t, 0.6 * np.exp(-i / 6) + 0.08)
    p.mettre(tex(froissement(1.6, lambda u: 60 * (1 - u) + 3, ((600, 1600), (1200, 3200), (2400, 6000)), (0.3, 0.4, 0.3)), [(0, 1), (1.6, 0)]), 0.03, 0.4)

@son('eclateFeu', rev=(1.2, 0.22))
def _(p, D, P):   # la zone de feu éclate : une bouffée de flammes, les braises
    p.mettre(N(whoomp(0.9, 85, 40, 460)), 0.02, 0.9)
    p.mettre(tex(crepitement(D - 0.05, lambda u: 60 * (1 - u) + 5, braises=0.5), [(0, 1), (D - 0.05, 0)]), 0.04, 0.45)

@son('contreMain')   # (pas utilisé : réserve)
def _(p, D, P): pass

# ======================= l'armure : bulle, orbes, réparateurs =======================
@son('bulle', rev=(1.4, 0.24))
def _(p, D, P):   # il se met dans sa bulle : des bulles qui montent, un gros « bloup », un « mmm » qui tient
    for i in range(8): p.mettre(N(goutte(420 + 110 * i, 1.6, 0.05)), 0.02 + i * 0.04, 0.28)
    p.mettre(tex(petillement(1.0, lambda u: 50 * (1 - u) + 4), [(0, 0), (0.05, 1), (1.0, 0)]), 0.02, 0.22)
    p.mettre(N(goutte(170, 2.0, 0.2)), 0.32, 0.8)
    p.mettre(N(bourdon(D, 110, 6, 900)) * env(D, [(0, 0), (0.4, 0.7), (D - 0.5, 0.55), (D, 0)]), 0, 0.45)
    p.mettre(S(D, 420, 0.9, [(0, 0), (0.4, 0.4), (D, 0)]), 0, 0.2)

@son('impactBulle', rev=(1.2, 0.22))
def _(p, D, P):   # un sort touche la bulle : un gros « bloup » d'eau, un bol qui ondule, des petites bulles
    p.mettre(N(goutte(240, 2.2, 0.12)), 0.02, 0.9); p.mettre(N(goutte(380, 1.8, 0.06)), 0.06, 0.4); p.mettre(N(bol(A3, long=0.4)), 0.02, 0.3)
    for t in (0.12, 0.22, 0.3, 0.42, 0.55, 0.7, 0.85): p.mettre(N(goutte(lu(600, 1300), 1.6, 0.035)), t, 0.18)
    p.mettre(bouffee(0.3, 700), 0.02, 0.35)
    p.mettre(tex(petillement(0.9, lambda u: 50 * (1 - u) + 4), [(0, 0), (0.05, 1), (0.9, 0)]), 0.03, 0.22)

@son('impactCristal', rev=(1.2, 0.24))
def _(p, D, P):   # un sort touche un cristal : un « cling » de verre rond, un bol, quelques petits éclats
    p.mettre(N(glacon(880)), 0.02, 0.8); p.mettre(N(glacon(1180)), 0.03, 0.38); p.mettre(N(bol(C5, long=0.35)), 0.02, 0.3)
    for t in (0.16, 0.3, 0.47): p.mettre(N(glacon(lu(700, 1100))), t, 0.15)

@son('orbe', rev=(1.1, 0.2))
def _(p, D, P):   # une orbe tombe de l'armure : un petit « bloup », elle file, et rebondit (« tok… tok… tok »)
    p.mettre(N(goutte(300, 1.8, 0.08)), 0.03, 0.5); p.mettre(S(0.9, lambda u: 500 + 250 * np.sin(np.pi * u), 0.9, [(0, 0), (0.3, 1), (0.9, 0)]), 0, 0.45)
    for t, g in [(0.8, 0.7), (1.15, 0.42), (1.4, 0.26), (1.57, 0.16), (1.68, 0.1)]: p.mettre(N(bambou(480)), t, g); p.mettre(N(thump(140, 70, 0.15)), t, g * 0.5)
    p.mettre(tex(petillement(0.8, lambda u: 40 * (1 - u) + 4), [(0, 0), (0.05, 1), (0.8, 0)]), 0.02, 0.22)

@son('orbePrise', rev=(1.1, 0.22))
def _(p, D, P):   # le héros ramasse une orbe : une bulle et deux lames de kalimba
    p.mettre(N(goutte(450, 1.8, 0.05)), 0.02, 0.55); p.mettre(N(kalimba(D5)), 0.03, 0.6); p.mettre(N(kalimba(G5)), 0.12, 0.45)
    p.mettre(tex(petillement(0.7, lambda u: 50 * (1 - u) + 4), [(0, 0), (0.05, 1), (0.7, 0)]), 0.02, 0.22)

@son('orbePose', rev=(1.3, 0.24))
def _(p, D, P):   # l'orbe dans la lanterne : un « tok » creux, un bol qui chante, une lame de kalimba, un petit souffle
    p.mettre(N(bambou(300)), 0.02, 0.6); p.mettre(N(thump(150, 70, 0.2)), 0.02, 0.35); p.mettre(N(bol(G4, long=0.5)), 0.02, 0.45)
    p.mettre(N(kalimba(G4)), 0.04, 0.35); p.mettre(S(0.7, 500, 0.9, [(0, 0), (0.08, 1), (0.7, 0)]), 0, 0.35)
    p.mettre(tex(petillement(0.9, lambda u: 45 * (1 - u) + 4), [(0, 0), (0.05, 1), (0.9, 0)]), 0.02, 0.22)

@son('orbeBonne', rev=(1.4, 0.26))
def _(p, D, P):   # la bonne orbe : une gamme joyeuse qui monte, un bol, des bulles qui montent
    for i, (t, f) in enumerate([(0.03, G4), (0.1, B4), (0.17, D5), (0.25, G5)]): p.mettre(N(kalimba(f)), t, 0.5 + 0.06 * i)
    p.mettre(N(bol(G3)), 0.25, 0.5); p.mettre(S(0.9, lambda u: 400 + 500 * u, 0.9, [(0, 0), (0.3, 0.8), (0.9, 0)]), 0, 0.4)
    for i in range(4): p.mettre(N(goutte(600 + 120 * i, 1.6, 0.045)), 0.35 + i * 0.12, 0.2)
    p.mettre(tex(petillement(1.2, lambda u: 55 * (1 - u) + 4), [(0, 0), (0.05, 1), (1.2, 0)]), 0.03, 0.22)

@son('orbeMauvaise', rev=(1.1, 0.2))
def _(p, D, P):   # la mauvaise orbe éclate : une bouffée, plein de petites bulles qui éclatent (du papier bulle), un coup sourd
    p.mettre(N(whoomp(0.8, 100, 45, 550)), 0.03, 0.8)
    for t in 0.03 + np.cumsum(K.RNG.exponential(0.04, 14)): p.mettre(pop(lu(0.3, 0.55)), t, 1.0)
    for t in (0.1, 0.2, 0.33): p.mettre(N(goutte(lu(250, 450), 1.8, 0.06)), t, 0.25)

@son('impulsion', rev=(1.3, 0.22))
def _(p, D, P):   # une onde d'énergie part : une bouffée ronde, l'air qui s'étend, quelques braises
    p.mettre(N(whoomp(1.3, 80, 34, 500)), 0.02, 1.0)
    p.mettre(S(1.8, lambda u: 700 - 450 * u, 1.0, [(0, 0), (0.05, 1), (1.8, 0)]), 0.02, 0.55)
    p.mettre(tex(crepitement(1.5, lambda u: 25 * (1 - u), braises=0.3), [(0, 1), (1.5, 0)]), 0.1, 0.2)

@son('reparateur', rev=(0.9, 0.15))
def _(p, D, P):   # les petits robots arrivent : des petits moteurs qui ronronnent, leurs petits pas (« tic tac » de bois)
    p.mettre(N(ronron(D, 28, 800)) * env(D, [(0, 0), (0.4, 0.8), (1.6, 1), (D, 0)]), 0, 0.5)
    t, k = 0.1, 0
    while t < D - 0.2: p.mettre(N(bois(900 if k % 2 else 1000, sec=0.5)), t, 0.2 + 0.1 * np.sin(np.pi * t / D)); t += 0.12; k += 1

@son('reparateurRayon', rev=(1.0, 0.18))
def _(p, D, P):   # un robot répare : son moteur qui ronronne plus vite, un « mmm » qui monte doucement
    p.mettre(N(ronron(D, lambda u: 20 + 12 * np.minimum(1, u * 2.5), 900)) * env(D, [(0, 0), (0.5, 1), (D - 0.3, 0.9), (D, 0)]), 0, 0.45)
    p.mettre(N(bourdon(D, lambda u: 110 + 40 * np.minimum(1, u * 2.5), 5, 900)) * env(D, [(0, 0), (0.5, 0.7), (D - 0.3, 0.6), (D, 0)]), 0, 0.35)
    p.mettre(S(D, 600, 0.9, [(0, 0), (0.5, 0.5), (D, 0)]), 0, 0.32)

@son('reparateurCasse', rev=(1.0, 0.18))
def _(p, D, P):   # un robot réparateur est cassé : un froissement (du papier qu'on écrase), un coup sourd, ses petits morceaux de bois qui retombent
    p.mettre(tex(froissement(0.35, 70, ((500, 1500), (1100, 3000), (2200, 5500)), (0.35, 0.4, 0.25), (10, 30)), [(0, 1), (0.35, 0)]), 0.02, 0.7)
    p.mettre(N(thump(150, 70, 0.25)), 0.02, 0.5); p.mettre(bouffee(0.3, 700), 0.02, 0.3)
    for t, g in [(0.3, 0.35), (0.47, 0.28), (0.61, 0.22), (0.73, 0.16), (0.82, 0.12), (0.9, 0.08)]: p.mettre(N(bois(lu(500, 900), sec=0.6)), t, g)

@son('soinArmure', rev=(1.2, 0.22))
def _(p, D, P):   # l'armure se répare : un souffle qui rentre, un « dong » feutré, une lame de kalimba
    p.mettre(S(0.45, lambda u: 900 - 450 * u, 0.9, [(0, 0), (0.35, 1), (0.45, 0)]), 0.0, 0.5)
    p.mettre(N(gong(147, long=0.5)), 0.3, 0.4); p.mettre(N(kalimba(D5)), 0.3, 0.45)
    p.mettre(tex(petillement(0.9, lambda u: 45 * (1 - u) + 4), [(0, 0), (0.05, 1), (0.9, 0)]), 0.28, 0.22)

@son('repare', rev=(0.8, 0.14))
def _(p, D, P):   # il répare : la clé (un petit cliquet en bois) puis un « toc »
    for k in range(8): p.mettre(N(bois(850, sec=0.25)), 0.05 + k * 0.055, 0.25 + 0.03 * k)
    p.mettre(N(bois(650)), 0.5, 0.6); p.mettre(N(thump(160, 80, 0.15)), 0.5, 0.25)

@son('repare2', rev=(0.8, 0.14))
def _(p, D, P):   # il répare : deux coups de brosse douce, un petit pétillement
    p.mettre(brosse(0.35, 600), 0.05, 0.6); p.mettre(brosse(0.4, 650), 0.45, 0.7)
    p.mettre(tex(froissement(0.8, 25, ((1200, 3200), (2200, 5500)), (0.7, 0.3), (2, 6)), [(0, 0), (0.2, 1), (0.8, 0)]), 0.1, 0.15)

@son('repare3', rev=(0.8, 0.14))
def _(p, D, P):   # il répare : le petit marteau (« toc, toc, toc » sur du bois)
    for t, g in [(0.03, 0.8), (0.28, 0.55), (0.52, 0.4)]: p.mettre(N(bois(lu(620, 700), sec=1.2)), t, g)

@son('servo', rev=(1.0, 0.16))
def _(p, D, P):   # l'armure bouge ses gros bras : un vérin qui souffle (« pshhh »), un frottement grave, un « toc »
    p.mettre(S(D, lambda u: 500 - 120 * u, 1.0, [(0, 0), (0.12, 1), (0.9, 0.6), (D - 0.1, 0)]), 0, 0.6)
    p.mettre(N(grince(0.8, 30, (150, 340, 640))) * env(0.8, [(0, 0), (0.4, 1), (0.8, 0)]), 0.1, 0.22); p.mettre(N(bois(180, sec=1.2)), 0.7, 0.3)

@son('tiers2', rev=(1.4, 0.24))
def _(p, D, P):   # l'armure est cabossée : un coup sourd, un « dong » grave, un frottement, des plaques qui tombent (de grosses planches)
    p.mettre(N(thump(100, 45, 0.5)), 0.02, 0.9); p.mettre(N(gong(98, long=0.7)), 0.02, 0.35)
    p.mettre(N(grince(1.2, lambda u: 20 + 25 * u, (150, 340, 640))) * env(1.2, [(0, 0), (0.6, 1), (1.2, 0)]), 0.1, 0.28)
    for t, g in [(0.5, 0.5), (0.75, 0.4), (0.95, 0.32), (1.15, 0.24), (1.3, 0.18)]: p.mettre(N(bois(lu(300, 600), sec=1.5)), t, g)
    p.mettre(tex(gravier(1.2, lambda u: 25 * (1 - u), (500, 1600)), [(0, 1), (1.2, 0)]), 0.5, 0.25); p.mettre(bouffee(0.45, 500), 0.02, 0.45)

@son('tiers3', rev=(1.6, 0.25))
def _(p, D, P):   # l'armure est détruite : une grosse bouffée ronde, un « dong » grave, les plaques et les cailloux qui retombent, des braises
    p.mettre(N(whoomp(1.6, 70, 30, 420)), 0.02, 1.0); p.mettre(N(gong(82, long=0.8)), 0.02, 0.3)
    for t, g in [(0.3, 0.45), (0.5, 0.38), (0.68, 0.3), (0.85, 0.24), (1.05, 0.18), (1.3, 0.12)]: p.mettre(N(bois(lu(170, 330), sec=1.5)), t, g)
    p.mettre(tex(gravier(3.0, lambda u: 60 * (1 - u) ** 1.5, (300, 1100)), [(0, 1), (3.0, 0)]), 0.15, 0.3)
    p.mettre(tex(crepitement(D - 0.3, lambda u: 35 * (1 - u) + 2, braises=0.5), [(0, 1), (D - 0.3, 0)]), 0.2, 0.3)

@son('crevasses', rev=(1.6, 0.24))
def _(p, D, P):   # le sol se fend : un grondement grave, des craquements sourds, des cailloux qui roulent dans les fentes
    m = bas(blanc(n_(D)), 2); m /= m.std() + 1e-9
    p.mettre(N(bas(brun(n_(D)), 140)) * env(D, [(0, 0), (0.3, 1), (3, 0.7), (D, 0)]) * np.clip(1 + 0.3 * m, 0.4, 1.6), 0, 0.5)
    for t in sorted(K.RNG.uniform(0.1, 2.5, 6)): p.mettre(N(bois(lu(110, 200), sec=2)), t, lu(0.3, 0.45))
    p.mettre(tex(gravier(4.2, lambda u: 40 * (1 - u), (500, 1800)), [(0, 0), (0.3, 1), (4.2, 0)]), 0.3, 0.35)
    p.mettre(tex(froissement(3.0, lambda u: 10 * (1 - u) + 1), [(0, 1), (3.0, 0)]), 0.05, 0.45)
    p.mettre(S(D, 250, 1.0, [(0, 0), (0.5, 0.6), (D, 0)]), 0, 0.2)

# ======================= le troisième tiers =======================
@son('doigts', rev=(1.0, 0.18))
def _(p, D, P):   # les doigts d'énergie se chargent (le jeu le fait monter) : un feu qui crépite plus vite, un bourdon et un souffle qui montent
    p.mettre(tex(crepitement(D, lambda u: 8 + 52 * u, braises=0.6), [(0, 0.4), (D * 0.85, 1), (D, 0.7)]), 0, 0.55)
    p.mettre(N(bourdon(D, lambda u: 65 + 33 * u, 6, 800)) * env(D, [(0, 0.2), (D * 0.85, 1), (D, 0.7)]), 0, 0.35)
    p.mettre(S(D, lambda u: 300 + 350 * u, 0.9, [(0, 0.2), (D * 0.85, 1), (D, 0.7)]), 0, 0.4)

@son('doigtsBoum', rev=(1.4, 0.24))
def _(p, D, P):   # les doigts frappent : quatre bouffées rondes en ligne, les braises
    for k, (t, fh, c, g) in enumerate([(0.02, 90, 520, 0.9), (0.1, 86, 480, 0.82), (0.18, 80, 450, 0.76), (0.26, 75, 420, 0.7)]):
        p.mettre(N(whoomp(1.0, fh, fh * 0.45, c)), t, g)
    p.mettre(tex(crepitement(D - 0.3, lambda u: 40 * (1 - u) + 3, braises=0.4), [(0, 1), (D - 0.3, 0)]), 0.2, 0.3)

@son('rayonBoucle', boucle=True, rev=(1.0, 0.15))
def _(p, D, P):   # le rayon d'une lanterne (en boucle) : un « mmm » chaud et grave, un souffle très doux
    p.mettre(N(bourdon(D, 98, 7, 1000)), 0, 0.6); p.mettre(N(bourdon(D, 196, 4, 1200)), 0, 0.2); p.mettre(bas(souffle(D, 400, 1.0, 0.1), 4000), 0, 0.15)

@son('rayonCoupe', rev=(1.0, 0.16))
def _(p, D, P):   # le héros passe dans le rayon : un « fwip », une bulle, un petit « toc »
    p.mettre(S(0.45, lambda u: 700 - 300 * u, 0.9, [(0, 0), (0.06, 1), (0.45, 0)]), 0, 0.7)
    p.mettre(N(goutte(300, 2.0, 0.08)), 0.03, 0.5); p.mettre(N(bois(300)), 0.03, 0.3)

@son('coqueAnnonce', rev=(1.2, 0.2))
def _(p, D, P):   # la coque se prépare : un « mmm » grave qui monte, un souffle, deux battements de cœur
    p.mettre(N(bourdon(D, lambda u: 55 + 18 * u, 6, 700)) * env(D, [(0, 0), (D * 0.9, 1), (D, 0.6)]), 0, 0.6)
    p.mettre(S(D, lambda u: 200 + 250 * u, 1.0, [(0, 0), (D * 0.9, 1), (D, 0.5)]), 0, 0.4)
    p.mettre(N(coeur()), 0.6, 0.3); p.mettre(N(coeur()), 1.2, 0.45)

@son('coque', rev=(1.4, 0.24))
def _(p, D, P):   # la coque se forme : une bouffée profonde, un gros « bloup », un « mmm » qui tient
    p.mettre(N(whoomp(1.4, 70, 30, 350)), 0.02, 1.0); p.mettre(N(goutte(140, 2.0, 0.25)), 0.04, 0.6)
    p.mettre(N(bourdon(D, 73, 6, 700)) * env(D, [(0, 0), (0.3, 0.6), (D - 0.5, 0.4), (D, 0)]), 0, 0.4)

@son('coqueBat', rev=(0.8, 0.12))
def _(p, D, P):   # la coque bat comme un cœur
    p.mettre(N(coeur()), 0.02, 1.0)

@son('coqueCasse', rev=(1.3, 0.24))
def _(p, D, P):   # la coque se fend : un craquement sourd, du verre épais qui tinte (grave), un bol, des petits éclats qui retombent
    p.mettre(tex(froissement(0.25, 80, grappe=(8, 20)), [(0, 1), (0.25, 0)]), 0.02, 0.5)
    p.mettre(N(bois(220, sec=0.8)), 0.02, 0.5)
    for k in range(4): p.mettre(N(glacon(lu(750, 1150))), 0.03 + k * 0.02, 0.4 - 0.05 * k)
    p.mettre(N(bol(A3, long=0.5)), 0.03, 0.35)
    for t in sorted(K.RNG.uniform(0.2, 1.4, 6)): p.mettre(N(glacon(lu(750, 1100))), t, lu(0.12, 0.25))

@son('coqueExplose', rev=(1.6, 0.25))
def _(p, D, P):   # la coque explose : une énorme bouffée ronde, l'air qui s'étend, un gros « bloup », les débris
    p.mettre(N(whoomp(1.8, 65, 26, 380)), 0.02, 1.0)
    p.mettre(S(2.0, lambda u: 600 - 350 * u, 1.0, [(0, 0), (0.04, 1), (2.0, 0)]), 0.02, 0.6)
    p.mettre(N(goutte(120, 2.0, 0.3)), 0.04, 0.3)
    p.mettre(tex(gravier(2.5, lambda u: 50 * (1 - u) ** 1.5, (300, 1100)), [(0, 1), (2.5, 0)]), 0.2, 0.3)

@son('danse', rev=(1.2, 0.2))
def _(p, D, P):   # le sol se charge avant la danse des anneaux : un grondement qui monte, un feu qui prend
    p.mettre(tex(bas(brun(n_(D)), 160), [(0, 0), (P, 1), (D - 0.4, 0.8), (D, 0)]), 0, 0.6)
    p.mettre(tex(crepitement(D, lambda u: 5 + 65 * np.minimum(1, u * D / P), braises=0.5), [(0, 0.2), (P, 1), (D - 0.4, 0.7), (D, 0)]), 0, 0.5)
    p.mettre(S(D, lambda u: 280 + 200 * np.minimum(1, u * D / P), 1.0, [(0, 0), (P, 0.8), (D - 0.4, 0.6), (D, 0)]), 0, 0.4)

def _anneau(fh, c, dur):
    def f(p, D, P):   # un anneau de feu sort du sol : la flamme d'un gros brûleur à gaz qui s'allume (« fwoomp »), des braises
        p.mettre(N(whoomp(dur, fh, fh * 0.45, c)), 0.02, 1.0)
        p.mettre(tex(crepitement(D - 0.1, lambda u: 50 * (1 - u) + 3, braises=0.5), [(0, 1), (D - 0.1, 0)]), 0.04, 0.35)
    return f
son('anneaux', rev=(1.2, 0.2))(_anneau(92, 480, 1.0)); son('anneaux2', rev=(1.2, 0.2))(_anneau(86, 430, 0.9)); son('anneaux3', rev=(1.2, 0.2))(_anneau(80, 520, 1.1))

@son('fin', rev=(1.8, 0.26))
def _(p, D, P):   # l'armure s'effondre : une énorme bouffée ronde, un « dong » très grave, les plaques qui tombent, les cailloux, le grondement, les braises
    p.mettre(N(whoomp(2.0, 60, 24, 360)), 0.03, 1.0); p.mettre(N(gong(65, long=1.0)), 0.03, 0.35)
    for t in sorted(K.RNG.uniform(0.2, 2.6, 10)): p.mettre(N(bois(lu(150, 350), sec=1.6)), t, lu(0.15, 0.4) * (1 - t / 3.2))
    p.mettre(tex(gravier(4.5, lambda u: 70 * (1 - u) ** 1.5, (300, 1100)), [(0, 1), (4.5, 0)]), 0.1, 0.35)
    p.mettre(tex(bas(brun(n_(D)), 130), [(0, 0), (0.05, 1), (D, 0)]), 0, 0.4)
    p.mettre(tex(crepitement(5.2, lambda u: 30 * (1 - u) + 2, braises=0.5), [(0, 1), (5.2, 0)]), 0.3, 0.25)

del R['contreMain']

# ======================= la fabrication =======================
def fabriquer(nom, D, P):
    fn, (rt, mix), boucle = R[nom]; K.graine(zlib.crc32(nom.encode()))
    L = D + (1.0 if boucle else 0.0); p = Piste(L); fn(p, L if boucle else D, P if P is not None else D * 0.5)
    y = p.y
    if mix > 0: y = salle(y, rt, mix)
    if boucle:   # sans couture : la fin se fond dans le début
        n, X = n_(D), n_(1.0); z = y[:n].copy(); a = np.sin(np.linspace(0, np.pi / 2, X)) ** 2
        z[:X] = z[:X] * a + y[n:n + X] * (1 - a); y = z
    else:
        n = n_(D); y = y[:n].copy(); fo = n_(min(0.35, 0.2 * D)); y[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
        fi = n_(0.002); y[:fi] *= np.linspace(0, 1, fi)
    return y - np.mean(y) if boucle else y

def main(noms=None):
    INFOS = json.load(open(os.path.join(SONS, 'sons.json'))); os.makedirs(TOUR2, exist_ok=True); rel = {}
    for nom in sorted(noms or R):
        I = INFOS[nom]; boucle = bool(I.get('boucle')); f = nom + ('.wav' if boucle else '.mp3'); cur = os.path.join(SONS, f)
        if not os.path.exists(os.path.join(TOUR2, f)): shutil.copy2(cur, os.path.join(TOUR2, f))
        ref = os.path.join(AVANT, f) if os.path.exists(os.path.join(AVANT, f)) else os.path.join(TOUR2, f)
        yr, srr = lire(ref); cible = mesure(yr, srr)['force'] - 4.0
        y = fabriquer(nom, I['d'], I.get('pic'))
        sr = 22050 if boucle else 44100
        if boucle: n = len(y); y = signal.resample_poly(np.tile(y, 3), 1, 2)[n // 2:n // 2 + n // 2]
        g = cible - mesure(y, sr)['force']; y = y * 10 ** (np.clip(g, -40, 40) / 20); pk = np.abs(y).max()
        if pk > 0.89: y *= 0.89 / pk
        ecrire(y, sr, cur); y2, _ = lire(cur); m = mesure(y2, sr); rel[nom] = m
        print(f"{nom:16s} {I['d']:5.2f} s  centre {m['centre']:5d} Hz  >2k {m['p2']:.2f}  >3k {m['p3']:.2f}  pire {m['pire']:.2f}  force {m['force']:6.1f} (cible {cible:6.1f})", flush=True)
    old = {}
    try: old = json.load(open(os.path.join(ICI, 'sons-asmr.json')))
    except Exception: pass
    old.update(rel); json.dump(old, open(os.path.join(ICI, 'sons-asmr.json'), 'w'), indent=1, ensure_ascii=False)
    print(len(rel), 'sons recomposés')

if __name__ == '__main__': main(sys.argv[1:] or None)
