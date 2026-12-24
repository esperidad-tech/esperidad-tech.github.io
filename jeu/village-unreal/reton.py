"""refaire le ton d'une photo de dedans déjà calculée : python3 reton.py "dedans taverne a" clé force poussière"""
import sys, numpy as np, bpy, oeil
f, *a = sys.argv[1:]; a = list(map(float, a))+[None]*3; z = np.load('/home/claude/vrai/photos/'+f+'.npz'); C = z['C'].astype(np.float32)/64+np.maximum(z['V'].astype(np.float32), 0)/64*(a[2] if a[2] is not None else 1); print(f, oeil.faire(C, '/home/claude/vrai/photos/'+f+'.jpg', a[0] or .055, a[1] or .72))
