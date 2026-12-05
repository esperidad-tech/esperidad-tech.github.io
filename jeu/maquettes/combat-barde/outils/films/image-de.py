# Une image d'une vidéo, en PNG (l'image de départ des attaques et des morts, prise dans la vidéo où le golem s'est tourné vers nous)
# usage : image-de.py <vidéo> <numéro d'image> <sortie.png>
import sys, cv2
cap = cv2.VideoCapture(sys.argv[1]); cap.set(cv2.CAP_PROP_POS_FRAMES, int(sys.argv[2])); ok, im = cap.read()
assert ok; cv2.imwrite(sys.argv[3], im); print(sys.argv[3], im.shape)
