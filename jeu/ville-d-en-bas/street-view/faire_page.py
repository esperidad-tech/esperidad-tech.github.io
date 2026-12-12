# Les images de la page d'essai (page/) à partir des vues peintes (peint/vue_KK.png ou .jpg) et des blocs (blocs/vue_KK_blocs.png ou page/blocs).
import os, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
for d in ('page/vues', 'page/blocs', 'page/mini'): os.makedirs(d, exist_ok=True)
k = 0
while True:
    p = f'peint/vue_{k:02d}.png'
    if not os.path.exists(p): p = p.replace('.png', '.jpg')
    if not os.path.exists(p): break
    a = cv2.imread(p)
    cv2.imwrite(f'page/vues/vue_{k:02d}.jpg', cv2.resize(a, (2560, 1440), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 82])
    cv2.imwrite(f'page/mini/vue_{k:02d}.jpg', cv2.resize(a, (384, 216), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 80])
    b = f'blocs/vue_{k:02d}_blocs.png'
    b = cv2.imread(b) if os.path.exists(b) else cv2.imread(f'page/blocs/vue_{k:02d}.jpg')
    cv2.imwrite(f'page/blocs/vue_{k:02d}.jpg', b, [cv2.IMWRITE_JPEG_QUALITY, 85])
    cv2.imwrite(f'page/mini/blocs_{k:02d}.jpg', cv2.resize(b, (384, 216), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 80])
    k += 1
print(k, 'vues')
