# sol.py <mouvement> <instant 0…1> : le point le plus bas de chaque pièce (pour régler une pose : rien ne doit passer sous le sol)
import sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import mouvements as M, apercu as A
Cw, loc, W = A.F[sys.argv[1]](float(sys.argv[2])); Q = A.peau(Cw, W)
print(' '.join('%s:%.3f' % (n, Q[A.J0 == b][:, 1].min()) for b, n in enumerate(M.nom)))
