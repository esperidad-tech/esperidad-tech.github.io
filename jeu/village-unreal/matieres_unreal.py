"""Les réglages des matières simples (les maisons) pour Unreal, lus dans scene.json par le script d'assemblage."""
def lin(h): h = h.lstrip('#'); return [round(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4, 4) for c in (int(h[i:i+2], 16)/255 for i in (0, 2, 4))]
COUL = {'Luit bleu':'#7fb4d8', 'Pelage':'#ffffff', 'Pierre':'#a69b88', 'Torchis':'#d8c6a0', 'Bois':'#6d4b30', 'Bois clair':'#9d7449', 'Chaume':'#a48a5c', 'Tuile':'#9c5b45', 'Terre battue':'#b0946c', 'Herbe':'#7f8b52', 'Terre':'#7d5d3f', 'Berge':'#a08a63', 'Feuillage':'#657d42', 'Sapin':'#45654a', 'Automne':'#b0833f', 'Metal':'#4a4a4c', 'Volet bleu':'#5b7d8c', 'Volet vert':'#6f8058', 'Volet rouge':'#8c5a49', 'Tissu':'#cdb893', 'Ble':'#c9ab5c', 'Lavande':'#857aa0', 'Lumiere':'#ffc865', 'Creux':'#1c1a18', 'Rouille':'#80502f', 'Roche':'#7b746b', 'Os':'#d9ceb2', 'Braise':'#ff7a2a', 'Toile':'#d9dcdf'}
#        dessin, rugosité, métal, relief
SURF = {'Bois peint':('bois', .68, 0, .55), 'Pierre peinte':('pierre', .85, 0, .8), 'Pierre peinte dedans':('pierre', .85, 0, .8), 'Paille dedans':('paille', .92, 0, .9), 'Enduit':('enduit', .93, 0, .5), 'Cuir':('cuir', .55, 0, .5), 'Tissu peint':('tissu', .95, 0, .35), 'Osier':('osier', .72, 0, 1.0), 'Metal peint':('metal', .42, .7, .4), 'Papier':('papier', .9, 0, .15), 'Paille':('paille', .92, 0, .9), 'Mat':(None, .85, 0, 0), 'Email':(None, .2, 0, 0), 'Cire':(None, .45, 0, 0), 'Miroir':(None, .03, 1, 0), 'Feu':(None, .25, 0, 0)}
VIEUX = {'Bois':('bois', .7, (1.7, .62), 1), 'Bois clair':('bois', .7, (1.7, .62), 1), 'Volet bleu':('bois', .5, (1.7, .62), 1), 'Volet vert':('bois', .5, (1.7, .62), 1), 'Volet rouge':('bois', .5, (1.7, .62), 1), 'Pierre':('pierre', .9, (1.1, 1.1), 0), 'Tuile':('pierre', .7, (.9, .9), 0), 'Chaume':('paille', 1, (.8, 1.5), 0)}
SALE = {'Pierre peinte':(.5, .3), 'Pierre peinte dedans':(0, .15), 'Paille dedans':(0, .2), 'Enduit':(0, .17), 'Bois peint':(0, .3), 'Paille':(.55, .4), 'Bois':(0, .3), 'Bois clair':(0, .3), 'Pierre':(.5, .35), 'Tuile':(.4, .3)}
DEUX = {'Tissu peint', 'Mat', 'Papier', 'Cuir', 'Ble', 'Tissu', 'Toile'}
VITRAIL = {'Vitrail clair':'#c6c8a6', 'Vitrail rouge':'#8f4a3c', 'Vitrail bleu':'#6f8794', 'Vitrail or':'#c7a45c', 'Vitrail vert':'#7c8759'}
def simples():
    M = {}
    for n in set(COUL) | set(SURF):
        mo, sa = SALE.get(n, (0, 0)); e = {'genre':'maison', 'couleur':lin(COUL[n]) if n in COUL and n not in SURF else [1, 1, 1], 'rugosite':.85, 'metal':0, 'relief':0, 'ech':[1, 1], 'tourne':0, 'sat':1, 'val':1, 'mousse':mo, 'sale':sa, 'deux_faces':n in DEUX, 'lueur':0}
        if n in SURF:
            d, r, m, f = SURF[n]; e.update(rugosite=r, metal=m, relief=f)
            if d: e.update(dessin='M_%s.png' % d, normale='M_%s_relief.png' % d)
            if n == 'Bois peint': e.update(sat=.82, val=.92)
        if n in VIEUX: d, f, ec, t = VIEUX[n]; e.update(dessin='M_%s.png' % d, normale='M_%s_relief.png' % d, relief=f, ech=list(ec), tourne=t, sat=.72 if 'Bois' in n else .95, val=.9, rugosite=.75)
        if n in ('Lumiere', 'Feu'): e['lueur'] = .35          # le verre jaune des lanternes : éteintes, c'est le matin
        if n == 'Metal': e['rugosite'] = .5; e['metal'] = .6
        M[n] = e
    M['Sol vrai'] = {'genre':'sol'}; M['Terre du potager'] = {'genre':'potager'}; M['Pave'] = {'genre':'pave'}
    M['Vitre'] = {'genre':'verre', 'couleur':[.8, .86, .76], 'opacite':.16, 'rugosite':.06}; M['Verre'] = {'genre':'verre', 'couleur':[.75, .85, .8], 'opacite':.2, 'rugosite':.06}; M['Liquide'] = {'genre':'verre', 'couleur':[.5, .3, .15], 'opacite':.75, 'rugosite':.05, 'teinte_points':1}; M['Papier huile'] = {'genre':'verre', 'couleur':[.72, .58, .34], 'opacite':.72, 'rugosite':.7, 'lueur':.12}; M['Jet'] = {'genre':'verre', 'couleur':lin('#c4d4d0'), 'opacite':.55, 'rugosite':.1}
    M['Vitrail peint'] = {'genre':'vitrail', 'opacite':.82, 'lueur':.35}; M['Eau claire'] = {'genre':'verre', 'couleur':[.3, .56, .52], 'opacite':.42, 'rugosite':.03}
    for n in ('Eau', 'Eau vraie'): M[n] = {'genre':'eau', 'couleur':[.02, .05, .045]}
    for n, h in VITRAIL.items(): M[n] = {'genre':'verre', 'couleur':lin(h), 'opacite':.7, 'rugosite':.3, 'lueur':.5}
    return M
