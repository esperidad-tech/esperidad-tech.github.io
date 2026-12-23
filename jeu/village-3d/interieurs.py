"""Une recette par maison : qui y vit, ce qu'on y fait, et donc ce qui traîne partout."""
import math
from mathutils import Matrix, Vector
from shapely.geometry import Polygon, Point
from shapely.geometry.polygon import orient
from batiments import SALLES
from remplir import Piece, pieces_de, murs_rect, rect, MANQUE, boiseries
T, R = Matrix.Translation, Matrix.Rotation
CUISINE = ('bol', 'pot', 'pain', 'miche', 'fromage', 'chope', 'bouteille', 'pommes', 'legumes', 'bougie', 'panier', 'assiette garnie', 'bocal', 'oeufs')
VAISSELLE = ('bol', 'pot', 'chope', 'assiette garnie', 'bouteille', 'bocal', 'bol', 'chope')
LECTURE = ('livres', 'livres', 'livre ouvert', 'papiers', 'encrier et plume', 'parchemin', 'bougie', 'sablier')
CHAMBRE = ('bougie', 'livres', 'boite', 'bol', 'pot', 'pelotes', 'papiers')
feu = lambda P, b: P.I and None
def cuisine(P, coin=True, table='table et chaises'):
    P.mur('buffet'); P.mur('evier'); P.milieu(table) if table else None; P.mural('casseroles'); P.pendu('tresse d ail', 2); P.pendu('jambon')
def chambre(P, grand=1, petits=0, enfants=0):
    P.mur('grand lit', grand); P.mur('lit', petits); P.mur('lit d enfant', enfants); P.mur('armoire'); P.mur('coffre'); P.mur('commode')
def vie(P, quoi, n): P.desordre(quoi, n)
MAISON = ('seau', 'corbeille', 'cruche', 'bottes au sol', 'buches', 'tabouret', 'coussin')

def mairie(p, b):
    A, U = p
    # en bas : l'accueil du village, où tout le monde attend
    A.mur('casiers a lettres', sur='v'); A.mur('bibliotheque', 2, sur='vgd'); A.mur('horloge', sur='vgd'); A.milieu('comptoir', x=-2.6, y=.9, a=0); A.mur('banc', 3); A.mur('coffre', 2); A.mur('armoire'); A.milieu('longue table', x=2.4, y=-1.2, a=0); A.tapis(2.6, 1.7, 0, -1.6, 90, 'Volet rouge'); A.mur('table contre le mur'); A.mur('tableau de cles')
    A.mural('portrait', 3); A.mural('carte', 1); A.mural('affiche', 5); A.mural('tapisserie', 1); A.mural('lanterne murale', 2); A.pendu('lustre', 2); A.garnir(LECTURE+('lettres', 'boite', 'cloche'), 1.1); vie(A, ('pile de livres', 'caisse', 'corbeille', 'boulette de papier', 'boulette de papier', 'cruche', 'tabouret', 'sac'), 26)
    # en haut : le bureau de Grosbec et ses archives mal rangées
    U.mur('bureau', sur='av'); U.mur('bibliotheque', 5); U.milieu('longue table', a=90); U.milieu('globe'); U.milieu('fauteuil', 2); U.mur('etagere', 2); U.mur('commode'); U.mur('coffre', 2); U.mur('armoire'); U.mur('lit'); U.mur('petite etagere'); U.tapis(3, 2, -1, -.6, 0, 'Volet bleu')
    U.mural('carte', 2); U.mural('portrait', 3); U.mural('miroir'); U.mural('tapisserie'); U.pendu('lustre', 2); U.garnir(LECTURE+('boite', 'fiole', 'balance', 'cristal', 'lanterne'), 1.2); vie(U, ('pile de livres', 'pile de livres', 'caisse', 'boulette de papier', 'boulette de papier', 'corbeille', 'coussin', 'bottes au sol'), 34)
def cirier(p, b):
    A, U = p
    A.mur('cuve', 2, sur='vgd'); A.mur('etabli', sur='avgd'); A.milieu('comptoir', x=.6, y=-.6, a=0); A.mur('etagere', 2); A.mur('petite etagere'); A.mur('sacs'); A.mur('coffre'); A.pendu('chandelles', 9, bas=1.8); A.pendu('lampion', 4); A.mural('etagere murale', 2); A.mural('outils'); A.mural('lanterne murale', 2)
    A.garnir(('bougie', 'bougie', 'bougie', 'lanterne', 'bobines', 'bocal', 'outils poses', 'pot'), 1.2); vie(A, ('seau', 'caisse', 'sac', 'tabouret', 'corbeille', 'buches', 'tonnelet'), 14)
    chambre(U); U.milieu('petite table'); U.mur('petite etagere'); U.mur('coffre'); U.tapis(1.6, 1.1, 0, -.4); U.mural('tableau', 2); U.mural('pateres et manteaux'); U.mural('miroir'); U.pendu('lampion', 3); U.garnir(CHAMBRE+('bougie', 'bougie', 'lanterne'), 1); vie(U, ('bottes au sol', 'tas de linge', 'coussin', 'caisse', 'corbeille', 'pile de livres'), 11)
def boulangerie(p, b):
    A, U = p
    A.mur('four a pain', sur='vg'); A.mur('petrin'); A.mur('sacs'); A.milieu('comptoir', x=.9, y=-.7, a=0); A.mur('etagere', 2); A.mur('petite etagere'); A.mur('tas de bois'); A.mur('evier'); A.mural('etagere murale', 2); A.mural('casseroles'); A.mural('lanterne murale'); A.pendu('tresse d ail'); A.pendu('panier pendu', 3)
    A.garnir(('pain', 'pain', 'miche', 'miche', 'gateau', 'panier', 'oeufs', 'bol'), 1.25); vie(A, ('sac ouvert', 'sac', 'corbeille', 'seau', 'buches', 'caisse', 'tabouret'), 14)
    chambre(U, 1, 0, 1); U.milieu('table et chaises'); U.mur('petite etagere'); U.mural('tableau', 2); U.mural('pateres et manteaux'); U.garnir(CHAMBRE+('pain', 'jouet', 'chope'), 1); vie(U, ('jouet au sol', 'tas de linge', 'bottes au sol', 'coussin', 'corbeille', 'caisse'), 12)
def taverne(p, b):
    A, U = p
    A.mur('tonneaux en perce', 2, sur='v'); A.mur('etagere', 2, sur='v'); A.milieu('comptoir', x=-1.2, y=1.75, a=0); [A.milieu('longue table', x=x, y=y, a=a) for x, y, a in ((3.8, -2.6, 0), (4.0, .1, 0), (-3.6, -2.9, 0))]; A.milieu('petite table', 2); A.mur('tonneaux', 2); A.mur('buffet'); A.mur('banc', 2); A.mur('tas de bois'); A.mur('jarres')
    A.mural('trophee', 2); A.mural('casseroles'); A.mural('tableau', 2); A.mural('instruments'); A.mural('affiche', 3); A.mural('lanterne murale', 3); A.pendu('lustre', 2); A.pendu('jambon', 5); A.pendu('saucisses', 5); A.pendu('tresse d ail', 4); A.pendu('herbes', 2)
    A.garnir(('chope', 'chope', 'chope', 'assiette garnie', 'bouteille', 'pain', 'fromage', 'bougie', 'bol'), 1.05); vie(A, ('tabouret', 'tonnelet', 'caisse', 'sac', 'buches', 'cruche', 'corbeille', 'chat'), 26)
    # à l'étage : les lits des voyageurs
    U.mur('lit', 9); U.mur('coffre', 4); U.mur('armoire'); U.mur('commode', 2); U.milieu('petite table', 2); U.mur('table contre le mur', 2); U.mur('banc'); U.tapis(2.4, 1.4, 0, -.6, 0, 'Volet vert'); U.mural('miroir', 2); U.mural('tableau', 2); U.mural('pateres et manteaux', 2); U.pendu('lustre'); U.garnir(CHAMBRE+('chope', 'lanterne', 'bouteille'), 1); vie(U, ('sac', 'bottes au sol', 'bottes au sol', 'tas de linge', 'coussin', 'caisse', 'tabouret', 'cruche', 'pile de livres'), 26)
def boucherie(p, b):
    A = p[0]; A.milieu('comptoir', x=1.2, y=-.9, a=0); A.milieu('billot'); A.mur('lit'); A.mur('etabli'); A.mur('etagere'); A.mur('tonneaux'); A.mur('coffre'); A.mur('sacs'); A.mural('casseroles'); A.mural('outils'); A.mural('lanterne murale'); A.mural('etagere murale'); A.pendu('jambon', 7, bas=1.8); A.pendu('saucisses', 6, bas=1.8); A.pendu('tresse d ail', 2)
    A.garnir(('fromage', 'assiette garnie', 'bol', 'pot', 'bouteille', 'bocal', 'balance', 'pain'), 1); vie(A, ('seau', 'tonnelet', 'caisse', 'sac', 'bottes au sol', 'tabouret', 'corbeille'), 14)
def poste(p, b):
    A, U = p
    A.mur('casiers a lettres', 2, sur='vgd'); A.milieu('comptoir', x=.4, y=-.4, a=0); A.mur('table contre le mur'); A.mur('etagere', 2); A.mur('coffre'); A.mur('banc'); A.mur('horloge'); A.mural('carte'); A.mural('affiche', 4); A.mural('lanterne murale', 2); A.mural('pateres et manteaux')
    A.garnir(('lettres', 'lettres', 'boite', 'parchemin', 'papiers', 'encrier et plume', 'boite', 'cloche', 'balance'), 1.25); vie(A, ('caisse', 'sac', 'sac', 'pile de livres', 'boulette de papier', 'corbeille', 'bottes au sol'), 20)
    chambre(U); U.mur('bureau'); U.mur('petite etagere'); U.mural('carte'); U.mural('tableau'); U.mural('miroir'); U.garnir(CHAMBRE+('lettres', 'papiers'), 1); vie(U, ('bottes au sol', 'bottes au sol', 'sac', 'tas de linge', 'caisse', 'boulette de papier', 'coussin'), 12)
def couture(p, b):
    A, U = p
    A.milieu('metier et rouleaux'); A.mur('mannequin', 3); A.mur('etagere', 2); A.mur('commode'); A.mur('petite etagere'); A.mural('miroir'); A.mural('tapisserie'); A.mural('pateres et manteaux'); A.mural('etagere murale'); A.pendu('echarpes', 5, bas=1.75); A.tapis(1.7, 1.2, 1, -.9, 0, 'Lavande')
    A.garnir(('bobines', 'bobines', 'pelotes', 'pelotes', 'boite', 'bougie', 'papiers', 'panier'), 1.2); vie(A, ('corbeille', 'corbeille', 'tas de linge', 'pelote', 'pelote', 'tabouret', 'coussin', 'caisse'), 20)
    chambre(U); U.milieu('petite table'); U.mur('mannequin'); U.mur('petite etagere'); U.mural('tapisserie'); U.mural('tableau', 2); U.pendu('echarpes', 2); U.garnir(CHAMBRE+('bobines', 'pelotes'), 1); vie(U, ('tas de linge', 'pelote', 'coussin', 'corbeille', 'bottes au sol'), 12)
def potier(p, b):
    A = p[0]; A.milieu('tour de potier', 1); A.mur('lit'); A.mur('etabli'); A.mur('etagere', 3); A.mur('jarres', 2); A.mur('cuve'); A.mur('coffre'); A.mur('petite etagere'); A.mural('etagere murale', 3); A.mural('outils'); A.mural('lanterne murale'); A.pendu('herbes', 2); A.pendu('panier pendu', 2)
    A.garnir(('pot', 'pot', 'pot', 'bol', 'bol', 'bouteille', 'outils poses', 'bougie'), 1.3); vie(A, ('cruche', 'cruche', 'pot casse', 'pot casse', 'seau', 'sac', 'caisse', 'tabouret', 'bottes au sol'), 18)
def herboristerie(p, b):
    A, U = p
    A.milieu('comptoir', x=.5, y=-.5, a=0); A.mur('etagere', 3, sur='vgd'); A.mur('gradins de plantes', 2); A.milieu('alambic'); A.mur('petite etagere', 2); A.mur('jarres'); A.mur('table contre le mur'); A.pendu('herbes', 60, bas=1.78); A.pendu('tresse d ail', 3); A.pendu('panier pendu', 2); A.mural('couronnes sechees', 2); A.mural('etagere murale', 2); A.mural('lanterne murale')
    A.garnir(('plante en pot', 'plante en pot', 'bocal', 'bocal', 'fiole', 'mortier', 'plante en pot', 'balance', 'bouteille', 'panier'), 1.35); vie(A, ('grande plante', 'grande plante', 'sac ouvert', 'corbeille', 'arrosoir', 'cruche', 'caisse', 'seau'), 20)
    chambre(U); U.mur('gradins de plantes'); U.mur('petite etagere'); U.milieu('petite table'); U.pendu('herbes', 24); U.mural('couronnes sechees'); U.mural('tableau'); U.garnir(CHAMBRE+('plante en pot', 'plante en pot', 'bocal', 'mortier'), 1.1); vie(U, ('grande plante', 'arrosoir', 'coussin', 'tas de linge', 'corbeille', 'pile de livres'), 13)
def ecurie(p, b):
    A = p[0]; A.mur('mangeoire', 2, sur='vgd'); A.mur('foin', 2); A.mur('paillasse'); A.mur('tonneaux'); A.mur('sacs'); A.mur('coffre'); A.mur('etabli'); A.mur('banc'); A.mural('harnais', 3); A.mural('fers a cheval', 2); A.mural('outils'); A.mural('lanterne murale', 2); A.pendu('panier pendu', 2)
    A.garnir(('lanterne', 'outils poses', 'pommes', 'pot', 'chope', 'bottes', 'panier'), 1); vie(A, ('paille', 'paille', 'paille', 'seau', 'seau', 'sac ouvert', 'caisse', 'bottes au sol', 'tabouret'), 30)
def forge(p, b):
    A = p[0]; A.milieu('enclume', x=-.3, y=-.2, a=0); A.mur('etabli', 2); A.mur('ratelier'); A.mur('cuve'); A.mur('tonneaux'); A.mur('etagere'); A.mur('coffre'); A.mur('tas de bois'); A.mural('outils', 3); A.mural('fers a cheval', 2); A.mural('lanterne murale'); A.pendu('panier pendu')
    A.garnir(('outils poses', 'outils poses', 'lanterne', 'boite', 'pot', 'chope', 'cloche'), 1.15); vie(A, ('charbon', 'lingots', 'lingots', 'seau', 'caisse', 'tabouret', 'bottes au sol', 'buches', 'tonnelet'), 20)
def ecole(p, b):
    A = p[0]; A.mural('tableau noir', sur='vgd'); A.zone(rect(-4.6, -2.4, 1.3, 2.4)) if False else None; [A.milieu('pupitres', x=x, y=y, a=0) for x in (-3.3, -1.9, 1.3) for y in (-1.7, -.4)]; A.mur('etagere'); A.mur('petite etagere', 2); A.milieu('globe'); A.mur('coffre'); A.mur('banc'); A.mur('horloge'); A.mur('gradins de plantes')
    A.mural('carte', 2); A.mural('affiche', 6); A.mural('pateres et manteaux', 2); A.pendu('lampion', 5); A.garnir(LECTURE+('jouet', 'pommes', 'plante en pot', 'boite', 'cloche'), 1.1); vie(A, ('pile de livres', 'pile de livres', 'jouet au sol', 'boulette de papier', 'boulette de papier', 'corbeille', 'bottes au sol', 'coussin', 'sac'), 30)
def odette(p, b):
    A = p[0]; A.mur('lit'); A.mur('buffet'); A.mur('evier'); A.milieu('petite table'); A.milieu('fauteuil', a=-60); A.mur('commode'); A.mur('rouet'); A.mur('coffre'); A.mur('petite etagere'); A.mural('portrait', 2); A.mural('tableau'); A.mural('casseroles'); A.mural('etagere murale', 2); A.pendu('herbes', 3); A.tapis(1.8, 1.3, 0, -.2, 0, 'Lavande')
    A.desordre(('chat',), 5); A.desordre(('gamelle',), 7); A.garnir(('pelotes', 'pelotes', 'livre ouvert', 'bol', 'pot', 'bougie', 'plante en pot', 'gateau', 'boite'), 1.1); vie(A, ('pelote', 'pelote', 'pelote', 'corbeille', 'coussin', 'coussin', 'seau', 'buches'), 15)
def tim(p, b):
    A = p[0]; A.mur('coin du chien'); A.mur('lit'); A.mur('etabli'); A.mur('evier'); A.milieu('petite table'); A.mur('petite etagere'); A.mur('tas de bois'); A.mur('coffre'); A.mur('tonneaux'); A.mural('outils', 2); A.mural('pateres et manteaux'); A.mural('casseroles'); A.mural('lanterne murale'); A.pendu('jambon'); A.pendu('tresse d ail')
    A.garnir(CUISINE+('outils poses', 'lanterne', 'jouet'), 1); vie(A, ('gamelle', 'gamelle', 'bottes au sol', 'bottes au sol', 'charbon', 'seau', 'buches', 'tas de linge', 'caisse', 'pot casse'), 18)
def basile(p, b):
    A = p[0]; A.mur('lit'); A.mur('etabli'); A.mur('gradins de plantes', 2); A.milieu('petite table'); A.mur('buffet'); A.mur('sacs'); A.mur('coffre'); A.mural('outils', 2); A.mural('casseroles'); A.mural('couronnes sechees'); A.pendu('lampion', 5); A.pendu('herbes', 5); A.pendu('tresse d ail', 3)
    A.garnir(('courge', 'courge', 'legumes', 'plante en pot', 'pot', 'bol', 'pommes', 'bougie', 'bocal'), 1.1); vie(A, ('citrouille', 'citrouille', 'arrosoir', 'sac ouvert', 'grande plante', 'corbeille', 'seau', 'bottes au sol', 'caisse'), 20)
def bastien(p, b):
    A = p[0]; A.mur('roues de charrette', 2); A.mur('etabli'); A.mur('lit'); A.milieu('petite table'); A.mur('etagere'); A.mur('coffre'); A.mur('evier'); A.mur('tonneaux'); A.mural('outils', 2); A.mural('harnais', 2); A.mural('lanterne murale'); A.mural('pateres et manteaux'); A.pendu('jambon'); A.pendu('saucisses', 2)
    A.garnir(CUISINE+('outils poses', 'outils poses', 'lanterne'), 1); vie(A, ('caisse', 'caisse', 'seau', 'bottes au sol', 'tonnelet', 'sac', 'buches', 'tabouret'), 18)
def barde(p, b):
    A = p[0]; A.milieu('petite table'); A.mur('coffre'); A.mur('petite etagere'); A.mur('banc'); A.mur('table contre le mur'); A.mur('tonneaux'); A.milieu('fauteuil'); A.tapis(1.7, 1.2, 0, -.5, 0, 'Volet bleu'); A.mural('affiche', 4); A.mural('pateres et manteaux'); A.mural('tableau')
    A.garnir(('partition', 'partition', 'flute', 'chope', 'encrier et plume', 'bougie', 'bouteille', 'papiers', 'pain'), 1.15); vie(A, ('boulette de papier', 'boulette de papier', 'boulette de papier', 'tas de linge', 'bottes au sol', 'coussin', 'pile de livres', 'cruche', 'tabouret', 'buches'), 26)
def voisin(p, b):
    A = p[0]; A.mur('buffet'); A.mur('evier'); A.mur('armoire'); A.milieu('petite table'); A.milieu('fauteuil', a=180); A.mur('coffre'); A.mural('affiche', 7); A.mural('portrait', 2); A.mural('carte'); A.mural('miroir'); A.pendu('herbes', 2); A.pendu('tresse d ail')
    A.garnir(('papiers', 'papiers', 'livre ouvert', 'encrier et plume', 'bol', 'chope', 'lanterne', 'boite', 'bougie'), 1.15); vie(A, ('pile de livres', 'pile de livres', 'boulette de papier', 'boulette de papier', 'coussin', 'bottes au sol', 'cruche', 'buches', 'caisse'), 20)
def silas(p, b):
    A = p[0]; A.mur('bureau'); A.mur('coffre', 2); A.mur('banc'); A.mur('petite etagere'); A.mur('tas de bois'); A.mural('carte'); A.mural('affiche', 4); A.mural('pateres et manteaux'); A.mural('lanterne murale', 2); A.pendu('jambon')
    A.garnir(('lanterne', 'papiers', 'encrier et plume', 'chope', 'boite', 'bottes', 'pain', 'bol', 'bougie'), .95); vie(A, ('bottes au sol', 'seau', 'buches', 'caisse', 'tabouret', 'corbeille', 'cruche'), 13)
def moulin(p, b):
    A, U = p
    A.milieu('meules', x=2.2, y=-.2, a=0); A.mur('sacs', 4); A.mur('etabli'); A.mur('tonneaux'); A.mur('petrin'); A.mur('lit'); A.mur('buffet'); A.milieu('petite table'); A.mur('coffre'); A.mur('jarres'); A.mural('outils', 2); A.mural('casseroles'); A.mural('lanterne murale', 2); A.mural('pateres et manteaux'); A.pendu('panier pendu', 3); A.pendu('tresse d ail', 2)
    A.garnir(('miche', 'pain', 'bol', 'pot', 'balance', 'chope', 'outils poses', 'lanterne'), 1.05); vie(A, ('sac', 'sac', 'sac ouvert', 'sac ouvert', 'seau', 'corbeille', 'caisse', 'tonnelet', 'chat'), 26)
    U.mur('sacs', 7); U.mur('coffre', 2); U.mur('etagere', 2); U.mur('etabli'); U.milieu('tour de potier') if False else None; U.milieu('petite table'); U.mur('lit'); U.mur('tonneaux', 2); U.mural('outils', 2); U.mural('lanterne murale'); U.garnir(('bol', 'pot', 'panier', 'lanterne', 'outils poses', 'chope'), 1); vie(U, ('sac', 'sac', 'sac ouvert', 'sac ouvert', 'corbeille', 'caisse', 'paille', 'seau', 'chat'), 40)
def tannerie(p, b):
    A = p[0]; A.mur('cuve', 2); A.mur('peaux en pile', 2); A.mur('etabli', 2); A.mur('lit'); A.mur('etagere', 2); A.mur('buffet'); A.milieu('petite table'); A.mur('coffre'); A.mur('sacs'); A.mural('peau tendue', 3); A.mural('outils', 2); A.mural('harnais', 2); A.mural('lanterne murale'); A.pendu('herbes', 3)
    A.garnir(('forme a chaussure', 'forme a chaussure', 'bottes', 'outils poses', 'bobines', 'bol', 'chope', 'pot'), 1.1); vie(A, ('bottes au sol', 'bottes au sol', 'seau', 'sac', 'caisse', 'tabouret', 'corbeille', 'tonnelet'), 24)
def ferme(p, b):
    A, U, E = p
    cuisine(A); A.mur('presse a fromage'); A.mur('coffre'); A.mur('petite etagere'); A.mur('banc'); A.mur('tas de bois'); A.mural('lanterne murale'); A.mural('etagere murale'); A.pendu('herbes', 3); A.pendu('saucisses', 3); A.garnir(CUISINE+('fromage', 'oeufs', 'fromage'), 1.1); vie(A, MAISON+('sac', 'gamelle', 'panier') if False else MAISON+('sac', 'gamelle', 'chat'), 17)
    chambre(U, 1, 1, 1); U.mur('berceau'); U.milieu('petite table'); U.mural('pateres et manteaux'); U.mural('tableau', 2); U.garnir(CHAMBRE+('jouet', 'jouet'), 1); vie(U, ('jouet au sol', 'tas de linge', 'bottes au sol', 'coussin', 'corbeille', 'sac'), 14)
    E.mur('mangeoire', 2, sur='vgd'); E.mur('foin', 2); E.mur('tonneaux'); E.mur('sacs'); E.mur('coffre'); E.mur('tas de bois'); E.mural('harnais', 2); E.mural('outils', 2); E.mural('lanterne murale'); E.garnir(('lanterne', 'pot', 'oeufs', 'panier'), 1); vie(E, ('paille', 'paille', 'paille', 'seau', 'seau', 'sac ouvert', 'caisse', 'bottes au sol', 'corbeille'), 24)
def grange(p, b):
    A = p[0]; A.mur('foin', 5); A.mur('sacs', 4); A.mur('roues de charrette'); A.mur('tonneaux', 2); A.mur('etabli'); A.mur('mangeoire'); A.mur('tas de bois', 2); A.mur('coffre'); A.mural('outils', 3); A.mural('harnais', 2); A.mural('lanterne murale', 2); A.garnir(('outils poses', 'lanterne', 'pot', 'panier', 'courge'), 1); vie(A, ('paille', 'paille', 'paille', 'sac', 'sac ouvert', 'caisse', 'caisse', 'citrouille', 'seau', 'corbeille', 'tonnelet'), 50)
def m1(p, b):       # le pêcheur
    A = p[0]; A.mur('lit'); cuisine(A, table='petite table'); A.mur('tonneaux'); A.mur('coffre'); A.mur('etabli'); A.mural('filet et flotteurs', 3); A.mural('lanterne murale'); A.garnir(CUISINE+('lanterne', 'bobines', 'bottes'), 1); vie(A, ('seau', 'seau', 'bottes au sol', 'corbeille', 'caisse', 'cruche', 'buches', 'chat'), 17)
def m2(p, b):       # la famille nombreuse
    A, U = p; cuisine(A, table='longue table'); A.mur('banc'); A.mur('petite etagere'); A.mur('coffre'); A.mur('tas de bois'); A.mur('berceau'); A.mural('pateres et manteaux', 2); A.mural('tableau'); A.garnir(CUISINE+('jouet',), 1.1); vie(A, MAISON+('jouet au sol', 'jouet au sol', 'gamelle'), 17)
    U.mur('grand lit'); U.mur('lit d enfant', 4); U.mur('armoire'); U.mur('coffre', 2); U.mur('commode'); U.tapis(1.6, 1.1, 0, -.5, 0, 'Volet vert'); U.mural('tableau', 2); U.mural('affiche', 3); U.garnir(CHAMBRE+('jouet', 'jouet'), 1); vie(U, ('jouet au sol', 'jouet au sol', 'jouet au sol', 'tas de linge', 'tas de linge', 'coussin', 'bottes au sol', 'pelote'), 20)
def m3(p, b):       # les deux vieux
    A = p[0]; cuisine(A, table='petite table'); A.milieu('fauteuil', 2); A.mur('horloge'); A.mur('rouet'); A.mur('commode'); A.mural('portrait', 3); A.mural('etagere murale'); A.tapis(1.7, 1.2, 0, -.4, 0, 'Automne'); A.garnir(CUISINE+('pelotes', 'livre ouvert', 'plante en pot'), 1.1); vie(A, MAISON+('pelote', 'chat', 'coussin'), 16)
def m4(p, b):       # le tonnelier-vannier
    A, U = p; A.mur('etabli'); A.mur('tonneaux', 3); A.mur('cuve'); cuisine(A, table='petite table'); A.mur('tas de bois'); A.mural('outils', 2); A.pendu('panier pendu', 4); A.garnir(CUISINE+('panier', 'panier', 'outils poses'), 1.1); vie(A, ('corbeille', 'corbeille', 'tonnelet', 'tonnelet', 'caisse', 'seau', 'tabouret', 'buches'), 18)
    chambre(U, 1, 1); U.milieu('petite table'); U.mur('petite etagere'); U.mural('pateres et manteaux'); U.mural('tableau'); U.garnir(CHAMBRE+('panier', 'panier'), 1); vie(U, ('corbeille', 'corbeille', 'tas de linge', 'bottes au sol', 'coussin', 'caisse'), 14)
def m5(p, b):       # l'apicultrice
    A = p[0]; A.mur('ruche', 3); A.mur('lit'); cuisine(A, table='petite table'); A.mur('etagere', 2); A.mur('coffre'); A.mur('jarres'); A.mural('etagere murale', 2); A.mural('pateres et manteaux'); A.pendu('herbes', 5); A.pendu('chandelles', 2); A.garnir(('bocal', 'bocal', 'bocal', 'bougie', 'pot', 'pain', 'bol', 'plante en pot'), 1.2); vie(A, MAISON+('caisse', 'caisse', 'grande plante'), 16)
def m6(p, b):       # la lavandière
    A, U = p; A.mur('cuve', 2); cuisine(A, table='petite table'); A.mur('etagere'); A.mur('banc'); A.mur('coffre'); A.pendu('echarpes', 4, bas=1.75); A.mural('pateres et manteaux', 2); A.mural('etagere murale'); A.garnir(CUISINE+('pelotes',), 1); vie(A, ('tas de linge', 'tas de linge', 'corbeille', 'corbeille', 'seau', 'seau', 'cruche', 'buches'), 18)
    chambre(U, 1, 1); U.mur('mannequin'); U.milieu('petite table'); U.pendu('echarpes', 2); U.mural('miroir'); U.mural('tapisserie'); U.garnir(CHAMBRE, 1); vie(U, ('tas de linge', 'tas de linge', 'corbeille', 'coussin', 'bottes au sol'), 14)

# ---------------------------------------- les pièces qui ne sont pas de simples rectangles
def murs_ronds(c, r, n, a0=0, trous={}):
    """n pans autour de c ; r = distance du centre au pan"""
    L = 2*r*math.tan(math.pi/n); return [dict(nom=str(i), L=L, M=T((c[0], c[1], 0)) @ R(i/n*math.tau+a0, 4, 'Z') @ T((0, -r, 0)) @ R(math.pi, 4, 'Z'), trous=trous.get(i, [])) for i in range(n)]
def poly(c, r, n, a0=0): q = r/math.cos(math.pi/n); return Polygon([(c[0]+math.sin((i+.5)/n*math.tau+a0)*q, c[1]-math.cos((i+.5)/n*math.tau+a0)*q) for i in range(n)])
def eglise(b, I):
    w, d = b['w'], b['d']; nef = d-5.4; yc = (d-nef)/2; ep = .4; lx, ly = w-2*ep, nef-2*ep; I.T = T((0, yc, 0)); fx = [-nef/2+(i+.5)*nef/4 for i in range(4)]
    F = [(y-.55, y+.55, 1.55, 4) for y in fx]; O = {k:[(y, 1.6, 1.1, 2.4) for y in fx] for k in 'gd'}; O['a'] = [(0, -.2, 2.3, 3.4)]
    N = Piece(I, 'Nef', rect(-lx/2, lx/2, -ly/2, ly/2), murs_rect(lx, ly, O), 0, 4.8, [(x, -ly/2+.4, ly/2-.4, 4.62) for x in (-1.8, 1.8)], 'nef'); N.zone(rect(-.85, .85, -ly/2, ly/2-2.6)); N.cibles += [(0, -ly/2+.6), (0, ly/2-2.9)]
    N.mur('autel', sur='v', x=0); N.milieu('fonts baptismaux', x=-2.6, y=-ly/2+1.2) if False else None; N.milieu('chaire', x=3.1, y=ly/2-3.6, a=0); N.mur('stalles', 2, sur='gd'); [N.milieu('porte cierges', x=q*1.9, y=ly/2-1.6, a=0) for q in (-1, 1)]; [N.milieu('statue', x=q*3.6, y=ly/2-.75, a=0) for q in (-1, 1)]; N.mur('orgue', sur='gda'); N.mural('banniere', 7); N.pendu('roue lustre', 6, bas=2.6); N.milieu('fauteuil') if False else None; [N.milieu('bancs d eglise', x=q*2.25, y=-ly/2+1.3+i*1.12, a=0) for i in range(max(2, int((ly-4.6)/1.12))) for q in (-1, 1)]; N.milieu('fonts baptismaux', y=-ly/2+1.6); N.mur('lutrin'); N.mur('armoire'); N.mur('coffre', 2); N.mur('banc', 2); N.mur('table contre le mur', 2); N.mur('petite etagere'); N.mural('tapisserie', 2); N.mural('tableau', 2); N.mural('lanterne murale', 5)
    N.garnir(('bougie', 'bougie', 'bougie', 'livres', 'livre ouvert', 'plante en pot', 'bol', 'cloche'), 1); N.desordre(('pile de livres', 'coussin', 'coussin', 'grande plante', 'corbeille', 'cruche', 'seau', 'sac'), 22)
    ty, ti = -d/2+2.75, 4.3; I.T = T((0, ty, 0)); ech = rect(-ti/2, -ti/2+1.2, ti/2-1.45, ti/2); r = [N]
    B = Piece(I, 'Clocher, en bas', rect(-ti/2, ti/2, -ti/2, ti/2), murs_rect(ti, ti, {'a':[(0, -.1, 1.7, 2.8)], 'v':[(0, -.2, 2.3, 3.3)]}), 0, 4.6, [(0, -1.4, 1.4, 4.45)], 'cb'); B.zone(rect(-.95, .95, -ti/2, ti/2)); B.bloque(ech, 0, 4.7, 'echelle'); B.zone(rect(-ti/2, -ti/2+1.2, ti/2-2.1, ti/2-1.45)); B.cibles += [(0, -1.5), (0, 1.5), (-1.5, .35)]
    B.mur('coffre'); B.mur('banc'); B.mur('petite etagere'); B.mur('tonneaux'); B.mural('affiche', 3); B.mural('lanterne murale', 2); B.mural('pateres et manteaux'); B.garnir(('bougie', 'livres', 'lanterne', 'boite'), 1); B.desordre(('seau', 'sac', 'cruche', 'corbeille', 'bottes au sol'), 7); r.append(B)
    # le coin d'Anselme, le sonneur, au premier plancher
    C = Piece(I, 'Clocher, chez Anselme', rect(-ti/2, ti/2, -ti/2, ti/2), murs_rect(ti, ti, {k:[(0, .6, .8, 1.1)] for k in 'agd'}), 4.755, 3.3, [(0, -1.2, 1.0, 3.2)], 'ca'); C.bloque(rect(-ti/2, -ti/2+1.2, ti/2-1.35, ti/2), 0, 3.4, 'echelle'); C.zone(rect(-ti/2, -ti/2+1.6, ti/2-2.0, ti/2-1.35)); C.cibles += [(-1.3, .4), (.4, 0)]
    C.mur('lit'); C.mur('coffre'); C.mur('petite etagere'); C.milieu('petite table'); C.mur('tableau de cles'); C.mural('tableau'); C.mural('pateres et manteaux'); C.mural('lanterne murale'); C.garnir(('cloche', 'cloche', 'livres', 'chope', 'bougie', 'pain'), 1.1); C.desordre(('bottes au sol', 'tas de linge', 'buches', 'coussin', 'pile de livres', 'seau'), 9); r.append(C); I.T = Matrix.Identity(4); return r
def sage(b, I):
    P = pieces_de(b, I, 'sage'); A = P[0]; A.reste = RESTE['sage']; A.mur('bibliotheque', 3); A.mur('buffet'); A.mur('evier'); A.mur('bureau'); A.milieu('petite table'); A.milieu('fauteuil'); A.mur('lutrin'); A.mur('coffre'); A.mural('carte'); A.mural('tableau'); A.mural('etagere murale', 2); A.pendu('herbes', 3); A.pendu('fioles pendues', 2); A.tapis(1.7, 1.2, .3, -.6, 0, 'Volet bleu'); A.garnir(LECTURE+('rune', 'rune', 'fiole', 'bol'), 1.2); A.desordre(('pile de livres', 'pile de livres', 'pile de livres', 'boulette de papier', 'coussin', 'buches', 'cruche', 'corbeille'), 22)
    w = b['w']; x, y, r = -w/2-1.75, 1.6, 2.05; ri = r-.33; Z = 4.75; a0 = 1.9; n = 16; I.T = Matrix.Identity(4); tr = {i:[(-.42, .42, .62, 1.9)] for i in range(n) if i % 3 == 1}
    H = Piece(I, 'Tour du Sage, en haut', poly((x, y), ri, n), murs_ronds((x, y), ri, n, 0, tr), Z+.004, 2.45, [(x, y-.9, y+.9, 2.42)], 'tour'); vide = Polygon([(x, y)]+[(x+math.sin(a0+1.22*math.tau-.05-k/12*1.8)*0+math.cos(a0+1.22*math.tau+.2-k/12*1.95)*ri*1.05, y+math.sin(a0+1.22*math.tau+.2-k/12*1.95)*ri*1.05) for k in range(13)]); H.bloque(vide.buffer(.05), 0, 3, 'trou de l escalier'); H.bloque(Point(x, y).buffer(.2), 0, 1.1, 'pilier'); H.cibles += []
    for i in range(n):          # un anneau de livres tout autour, sous les fenêtres
        m = H.murs[i]; q = H.emprise(m['M'], -.27, .27, -.24, 0)
        if H.libre(q, 0, .62): 
            H.bloque(q, 0, .62, 'rayon'); 
            with I.dans(m['M'] @ T((0, 0, H.z))), I.obj('rayon'):
                [I.bloc((0, -.13, z), (.5, .22, .03), 'Bois clair', .005, ton=.8) for z in (.024, .32, .596)]; [I.bloc((s*.265, -.13, .31), (.03, .21, .61), 'Bois', .005) for s in (-1, 1)]
                from catalogue import livres; [livres(I, H.r, -.22, .22, -.13, z, .25) for z in (.036, .336)]
            H.tops.append((m['M'], -.22, .22, -.22, -.03, .618, .35))
    H.rebord = False; H.milieu('globe'); H.garnir(('rune', 'fiole', 'cristal', 'bougie', 'sablier', 'livres'), 1.4); H.desordre(('pile de livres', 'coussin', 'boulette de papier', 'chat'), 9); return P+[H]
def alchimiste(b, I):
    n = 8; ap = 3.32; I.T = Matrix.Identity(4); tr = {i:[(-.68, .68, 1.0, 2.45)] for i in range(1, n, 2)}; tr[0] = [(-.65, .65, -.1, 2.4)]
    A = Piece(I, 'Chez l Alchimiste', poly((0, 0), ap, n), murs_ronds((0, 0), ap, n, 0, tr), .002, 3.0, [(x, y-.07, y+.07, 2.75) for x in [-2.7+.3*i for i in range(19)] for y in (-1.6, 0, 1.6)], 'alchi'); A.reste = RESTE['alchimiste']; A.zone(rect(-1, 1, -ap, -ap+1.5)); A.cibles += [(0, -ap+.9), (0, -.6)]
    A.milieu('alambic', x=1.2, y=.6); A.milieu('longue table', x=-1.1, y=.9); A.mur('etagere', 3); A.mur('bibliotheque'); A.mur('lit'); A.mur('etabli'); A.mur('jarres'); A.mur('marmites', 2); A.mur('coffre'); A.mur('petite etagere', 2); A.milieu('alambic'); A.tapis(1.8, 1.3, 0, -1.2, 0, 'Lavande'); A.mural('etagere murale', 2); A.mural('carte'); A.pendu('fioles pendues', 14, bas=1.85); A.pendu('herbes', 12, bas=1.85); A.pendu('lampion', 2)
    A.garnir(('fiole', 'fiole', 'fiole', 'cristal', 'bocal', 'bouteille', 'mortier', 'balance', 'livre ouvert', 'sablier'), 1.45); A.desordre(('pile de livres', 'cruche', 'corbeille', 'pot casse', 'caisse', 'seau', 'sac ouvert', 'boulette de papier', 'tonnelet'), 26); return [A]
def pisteur(b, I):
    w, d = b['w']-.5-.4, b['d']-1.4-.4; y0 = .6; z0 = .35; I.T = T((0, y0, z0)); px = -1.2
    A = Piece(I, 'Cabane du Pisteur', rect(-w/2+.02, w/2-.02, -d/2+.02, d/2-.02), murs_rect(w-.04, d-.04, {'a':[(px, -.1, 1.25, 2.4), (1.4, .9, .95, 1.0)]}), 0, 2.8, [(x, -d/2+.3, d/2-.3, 2.69) for x in (-(w+.4)/6, (w+.4)/6)], 'pisteur'); A.reste = RESTE['pisteur']; A.rebord = False; A.zone(rect(px-.95, px+.95, -d/2, -d/2+1.4)); A.cibles += [(px, -d/2+.8), (w/2-1.55, .1)]; A.bloque(rect(w/2-1.18, w/2, .1-.82, .1+.82), 0, 6, 'atre'); A.zone(rect(w/2-1.6, w/2-1.18, -.3, .5))
    A.mur('paillasse'); A.mur('peaux en pile'); A.mur('etabli'); A.mur('coffre'); A.mur('tas de bois'); A.milieu('petite table'); A.mur('petite etagere'); A.mur('tonneaux'); A.tapis(1.5, 1.1, -.4, -.2, 0, 'Bois clair'); A.mural('arcs et fleches', 2); A.mural('peau tendue', 2); A.mural('trophee', 3); A.mural('lanterne murale'); A.mural('carte'); A.pendu('jambon', 3); A.pendu('saucisses', 2); A.pendu('herbes', 3)
    A.garnir(('outils poses', 'lanterne', 'chope', 'pain', 'bol', 'bobines', 'bouteille', 'bottes'), 1.1); A.desordre(('bottes au sol', 'buches', 'sac', 'seau', 'corbeille', 'caisse', 'cruche', 'tabouret'), 15); I.T = Matrix.Identity(4); return [A]
SPECIAL = dict(eglise=eglise, sage=sage, alchimiste=alchimiste, pisteur=pisteur)
SIMPLE = {k:v for k, v in globals().items() if callable(v) and k in ('mairie', 'cirier', 'boulangerie', 'taverne', 'boucherie', 'poste', 'couture', 'potier', 'herboristerie', 'ecurie', 'forge', 'ecole', 'odette', 'tim', 'basile', 'bastien', 'barde', 'voisin', 'silas', 'moulin', 'tannerie', 'grange', 'm1', 'm2', 'm3', 'm4', 'm5', 'm6')}
LOGIS = (('coffre', 'petite etagere', 'banc', 'commode', 'table contre le mur', 'tonneaux', 'jarres', 'tas de bois', 'sacs', 'marmites', 'etagere', 'pile de coffres', 'porte bouteilles', 'chaises et manteau'), ('petite table', 'fauteuil', 'longue table', 'coussins et tapis', 'tonneau table'), ('tableau', 'etagere murale', 'casseroles', 'couronnes sechees', 'pateres et manteaux', 'lanterne murale', 'miroir', 'affiche'))
CHAMBRES = (('coffre', 'petite etagere', 'commode', 'banc', 'table contre le mur', 'pile de coffres', 'chaises et manteau', 'echelle a linge', 'coin de toilette'), ('petite table', 'fauteuil', 'coussins et tapis'), ('tableau', 'etagere murale', 'miroir', 'pateres et manteaux', 'lanterne murale', 'tapisserie', 'portrait'))
ETABLE = (('foin', 'sacs', 'tonneaux', 'mangeoire', 'coffre', 'tas de bois', 'banc', 'jarres'), ('bottes de foin',), ('harnais', 'outils', 'fers a cheval', 'lanterne murale'))
RESTE = dict(mairie=(('bibliotheque', 'coffre', 'etagere', 'banc', 'commode', 'table contre le mur', 'casiers a lettres'), ('longue table', 'petite table', 'globe', 'fauteuil'), ('portrait', 'affiche', 'tableau', 'carte', 'tapisserie', 'lanterne murale')),
    cirier=(('etagere', 'cuve', 'sacs', 'coffre', 'petite etagere', 'tas de bois', 'jarres', 'marmites', 'table contre le mur'), ('longue table', 'petite table'), ('etagere murale', 'outils', 'lanterne murale', 'casseroles')),
    boulangerie=(('sacs', 'etagere', 'petite etagere', 'tas de bois', 'petrin', 'table contre le mur', 'jarres', 'coffre'), ('longue table', 'petite table', 'balance et mesures'), ('etagere murale', 'casseroles', 'outils', 'lanterne murale', 'couronnes sechees')),
    taverne=(('tonneaux', 'tonneaux en perce', 'banc', 'jarres', 'tas de bois', 'etagere', 'table contre le mur', 'sacs'), ('longue table', 'petite table', 'table et chaises'), ('trophee', 'tableau', 'casseroles', 'affiche', 'lanterne murale', 'instruments', 'etagere murale')),
    boucherie=(('tonneaux', 'etagere', 'coffre', 'cuve', 'jarres', 'table contre le mur', 'petite etagere', 'tas de bois'), ('billot', 'petite table', 'longue table'), ('casseroles', 'outils', 'etagere murale', 'trophee', 'couronnes sechees')),
    poste=(('casiers a lettres', 'etagere', 'coffre', 'sacs', 'petite etagere', 'banc', 'table contre le mur', 'bibliotheque'), ('longue table', 'petite table'), ('affiche', 'carte', 'lanterne murale', 'etagere murale', 'tableau')),
    ecurie=ETABLE, grange=ETABLE, forge=(('tonneaux', 'coffre', 'etagere', 'tas de bois', 'cuve', 'ratelier', 'etabli', 'marmites'), ('souche a outils', 'caisse de ferraille', 'roue a reparer', 'meule a aiguiser', 'bac de trempe', 'caisse de ferraille', 'souche a outils', 'roue a reparer'), ('outils', 'fers a cheval', 'lanterne murale', 'harnais')),
    couture=(('mannequin', 'etagere', 'petite etagere', 'commode', 'coffre', 'armoire', 'table contre le mur', 'rouet'), ('metier et rouleaux', 'petite table', 'fauteuil'), ('tapisserie', 'etagere murale', 'miroir', 'tableau', 'pateres et manteaux', 'lanterne murale')),
    potier=(('etagere', 'jarres', 'petite etagere', 'cuve', 'table contre le mur', 'sacs', 'tas de bois', 'coffre'), ('petite table', 'tour de potier'), ('etagere murale', 'outils', 'lanterne murale', 'couronnes sechees')),
    herboristerie=(('gradins de plantes', 'etagere', 'jarres', 'petite etagere', 'table contre le mur', 'sacs', 'coffre'), ('longue table', 'alambic', 'petite table'), ('etagere murale', 'couronnes sechees', 'lanterne murale', 'tableau')),
    ecole=(('petite etagere', 'bibliotheque', 'coffre', 'banc', 'gradins de plantes', 'table contre le mur', 'commode'), ('pupitres', 'globe', 'petite table'), ('affiche', 'carte', 'tableau', 'etagere murale', 'couronnes sechees')),
    moulin=(('sacs', 'coffre', 'jarres', 'tonneaux', 'etagere', 'tas de bois', 'petrin', 'table contre le mur'), ('longue table', 'petite table', 'balance et mesures', 'souche a outils'), ('outils', 'etagere murale', 'lanterne murale', 'casseroles', 'harnais')),
    tannerie=(('peaux en pile', 'cuve', 'etagere', 'tonneaux', 'coffre', 'jarres', 'petite etagere', 'banc'), ('longue table', 'petite table', 'chevalet du tanneur', 'souche a outils'), ('peau tendue', 'outils', 'harnais', 'etagere murale', 'lanterne murale')),
    silas=(('coffre', 'banc', 'ratelier', 'petite etagere', 'table contre le mur', 'commode'), ('petite table',), ('affiche', 'carte', 'lanterne murale', 'outils')),
    barde=(('coffre', 'petite etagere', 'tonneaux', 'banc', 'jarres', 'commode', 'lutrin'), ('petite table', 'fauteuil'), ('affiche', 'instruments', 'tableau', 'etagere murale', 'lanterne murale', 'pateres et manteaux')),
    sage=(('bibliotheque', 'petite etagere', 'etagere', 'coffre', 'table contre le mur', 'lutrin'), ('petite table', 'fauteuil', 'globe', 'longue table'), ('carte', 'tableau', 'etagere murale', 'lanterne murale', 'tapisserie')),
    alchimiste=(('etagere', 'petite etagere', 'coffre', 'marmites', 'jarres', 'table contre le mur', 'cuve'), ('petite table',), ('etagere murale', 'affiche', 'lanterne murale')),
    pisteur=(('peaux en pile', 'coffre', 'tonneaux', 'banc', 'tas de bois', 'petite etagere', 'sacs'), ('souche a outils', 'petite table'), ('trophee', 'arcs et fleches', 'peau tendue', 'outils', 'lanterne murale')))
def meubler(b, I):
    """remplit la maison et rend ses quelques lumières"""
    k = b['id']
    if k in SALLES: import salles; return salles.composer(b, I)
    if k not in SPECIAL or k == 'sage':
        for q, M in (((b['parts'][0], T((-b['w']/4, 0, 0))), (b['parts'][1], T((b['w']/4, .5, 0)))) if k == 'ferme' else ((b, Matrix.Identity(4)),)) if 'wi' in b or k == 'ferme' else (): I.T = M; boiseries(q, I, rideau=k not in ('ecurie', 'grange', 'forge') and q.get('sol') != 'Terre battue')
    if k in SPECIAL: P = SPECIAL[k](b, I); L = [((0, 0, 2.6), 40, (1, .82, .58))]
    elif k == 'ferme':
        P = []; w = b['w']
        for (M, q), g in zip(((T((-w/4, 0, 0)), b['parts'][0]), (T((w/4, .5, 0)), b['parts'][1])), ('ferme', 'etable')): I.T = M; q['nom'] = g; P += pieces_de(q, I, g)
        P[0].reste, P[1].reste, P[2].reste = LOGIS, CHAMBRES, ETABLE; P[2].parterre = ('paille', 'paille', 'cagette vide', 'seau')
        for q in P: q.TI = T((-w/4, 0, 0)) if q.nom.startswith('ferme') else T((w/4, .5, 0))
        joue(ferme, P, b, I); L = [((-w/4, 0, 2.3), 30, (1, .8, .55)), ((w/4, .5, 2.3), 24, (1, .8, .55))]
    elif k in SIMPLE:
        I.T = Matrix.Identity(4); P = pieces_de(b, I, k); P[0].reste = RESTE.get(k, LOGIS); [setattr(q, 'reste', CHAMBRES if k not in ('mairie', 'moulin') else RESTE[k]) for q in P[1:]]
        for q in P: q.quoi_plus = FIN.get(k, ())+PLUS; q.rebord = k not in ('ecurie', 'grange', 'forge')
        if k in ('ecurie', 'grange'): P[0].parterre = ('paille', 'paille', 'cagette vide', 'balai et pelle', 'seau')
        if k == 'forge': P[0].parterre = ('lingots', 'charbon', 'petits outils' if False else 'buches', 'cagette vide')
        if k == 'moulin': P[1].parterre = ('paille', 'cagette vide', 'balai et pelle', 'sac ouvert')
        if k in METIERS: [setattr(q, 'muet', False) for q in P]; METIERS[k](*P)
        SIMPLE[k](P, b); L = [((.45, -.35, b['H']-1.05), 30+b['w']*2.5, (1, .8, .56))]+([((0, 0, b['H']+1.9), 24+b['w']*1.5, (1, .82, .6))] if b['etage'] else [])
    else: return [], []
    if b.get('cc') and k in SIMPLE: L.append((((1 if b['cc'] == 'd' else -1)*(b['wi']/2-1.1), .1, 1.0), 45, (1, .48, .18)))
    I.T = Matrix.Identity(4); return L, P
# ---------------------------------------- les métiers : chaque étape du travail a son outil, dans l'ordre
def _taverne(A, U): [A.mur(n, sur=s) for n, s in (('chaudiere en cuivre', 'gd'), ('cuve de brassage', 'gdv'), ('orge et malt', 'gdv'), ('bac a refroidir', 'gdv'), ('fermentation', 'gdv'))]; A.pendu('houblon', 7); A.mur('porte bouteilles', 2); A.milieu('tonneau table', 2); A.mural('tenture', 2); U.mur('coin de toilette', 2); U.mur('paravent', 2); U.mural('tenture', 2)
def _herbo(A, U): A.mur('claies de sechage', 2); A.mur('meuble a tiroirs', 2); A.milieu('table de pilage'); A.mural('fagots de fleurs', 2); U.mur('claies de sechage'); U.mur('coin de toilette')
def _forge(A, *_): A.mur('soufflet de forge')
def _boul(A, U): A.mur('echelle a pains', 2); A.milieu('grand sac a farine'); U.mur('coin de toilette'); U.mur('pile de coffres')
def _cirier(A, U): A.milieu('roue a chandelles', 1); A.pendu('chandelles', 6, bas=1.8); U.mur('coin de toilette'); U.mural('tenture')
def _couture(A, U): A.mur('metier a tisser', sur='vgd'); A.mur('rouet'); A.mur('laine et cardes'); A.mural('tenture', 3); A.mur('echelle a linge'); A.pendu('draperie', 4); U.mur('paravent'); U.mur('coin de toilette'); U.mural('tenture', 2); U.pendu('draperie', 2)
def _tann(A, *_): A.milieu('chevalet du tanneur')
def _moulin(A, U): A.milieu('grand sac a farine'); A.mural('paniers au mur', 2); U.milieu('grand sac a farine', 2)
def _ferme(A, U, E): A.mur('baratte et lait'); A.mur('porte bouteilles'); A.pendu('mais et piments', 4); A.mural('paniers au mur'); U.mur('coin de toilette'); U.mural('tenture')
def _barde(A, *_): A.mur('lit'); A.mur('lutrin'); A.mural('instruments', 3); A.mural('tenture', 2); A.milieu('coussins et tapis'); A.pendu('draperie', 2); A.pendu('roue lustre'); A.mur('porte bouteilles')
def _voisin(A, *_): A.mur('lit'); A.mur('table contre le mur', sur='a'); A.mur('bibliotheque'); A.mur('chaises et manteau'); A.pendu('roue lustre'); A.mural('assiettes au mur')
def _odette(A, *_): A.milieu('coussins et tapis'); A.mural('assiettes au mur'); A.mural('tenture'); A.pendu('mais et piments', 2); A.pendu('roue lustre')
def _logis(A, U=None):
    A.pendu('roue lustre'); A.pendu('mais et piments', 3); A.mural('assiettes au mur'); A.mural('paniers au mur'); A.mural('tenture'); A.mur('chaises et manteau')
    if U: U.mur('coin de toilette'); U.mur('pile de coffres'); U.mural('tenture'); U.pendu('roue lustre')
def _mairie(A, U): A.mural('tenture', 3); U.mural('tenture', 3); U.mur('pile de coffres', 2); U.milieu('tonneau table') if False else None
def _basile(A, *_): A.mural('fagots de fleurs'); A.mural('paniers au mur', 2); A.pendu('mais et piments', 5); A.pendu('roue lustre')
def _rude(A, *_): A.pendu('roue lustre'); A.mural('paniers au mur'); A.mur('porte bouteilles'); A.mur('chaises et manteau')
METIERS = dict(ecurie=lambda A: ([A.milieu('separation de box', x=x, y=1.55, a=0) for x in (-1.7, 1.2)], A.milieu('bottes de foin', 2)), grange=lambda A: A.milieu('bottes de foin', 5), taverne=_taverne, herboristerie=_herbo, forge=_forge, boulangerie=_boul, cirier=_cirier, couture=_couture, tannerie=_tann, moulin=_moulin, ferme=_ferme, barde=_barde, voisin=_voisin, odette=_odette, mairie=_mairie, basile=_basile, tim=_rude, bastien=_rude, silas=lambda A: (A.mur('tableau de cles'), A.mur('lit'), A.mur('ratelier', 2), A.pendu('roue lustre'), A.mur('evier')), m1=_rude, m2=_logis, m3=lambda A: (A.mur('grand lit'), A.mur('buffet'), _logis(A)), m4=_logis, m5=_logis, m6=_logis, poste=lambda A, U: (A.mural('tenture'), U.mur('coin de toilette'), U.mural('tenture'), U.pendu('roue lustre')), boucherie=lambda A: (A.pendu('roue lustre'), A.mural('assiettes au mur')), potier=lambda A: (A.pendu('roue lustre'), A.mural('assiettes au mur', 2)), ecole=lambda A: (A.mur('bureau', sur='v'), A.mur('bibliotheque', 2), A.milieu('coussins et tapis'), A.mural('tenture')))
PLUS = ('petit coffret', 'theiere', 'petit pot fleuri', 'petit pot fleuri')
FIN = dict(taverne=('des et pieces', 'cartes a jouer', 'petit tonnelet', 'chope'), barde=('des et pieces', 'cartes a jouer'), silas=('grosse cle', 'grosse cle'), couture=('pile de linge', 'pile de linge'), mairie=('grosse cle', 'petit coffret'), poste=('grosse cle',), odette=('theiere', 'theiere'), m6=('pile de linge', 'pile de linge'), voisin=('cartes a jouer', 'theiere'))
def joue(f, P, b, I):
    """la ferme a deux corps décalés : chaque pièce dessine dans son propre repère"""
    for q in P:
        d0 = q.dessine; q.dessine = (lambda q, d0: lambda *a: (setattr(I, 'T', q.TI.copy()), d0(*a)))(q, d0); t0 = q.tapis; q.tapis = (lambda q, t0: lambda *a, **k: (setattr(I, 'T', q.TI.copy()), t0(*a, **k)))(q, t0)
    METIERS['ferme'](*P); f(P, b)
