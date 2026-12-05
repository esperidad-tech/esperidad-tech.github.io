#!/bin/bash
# encoder_coup.sh <dossier du montage> <sortie sans extension> : le film du jeu d'une zone du coup de poing (2192 × 936, 24 images par seconde),
# en .mp4 et .webm, avec son étiquette de couleur (voir outils/cristaux/encoder.sh) ; débit plafonné à 6 Mbit/s (au-delà, le moteur de Safari
# refusait le fichier) ; plus l'image de départ (-ref.jpg : le jeu ne montre du film que ce qui en diffère) et l'image du plus fort (.jpg : si le film ne joue pas).
set -e
F="scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p"
T="-color_primaries bt709 -color_trc iec61966-2-1 -colorspace bt709 -color_range tv"
ffmpeg -v error -y -framerate 24 -i "$1/img/f%03d.png" -vf "$F" -c:v libx264 -profile:v main -level 4.0 -crf 19 -maxrate 6M -bufsize 12M $T -movflags +faststart "$2.mp4"
ffmpeg -v error -y -framerate 24 -i "$1/img/f%03d.png" -vf "$F" -c:v libvpx-vp9 -b:v 0 -crf 31 -row-mt 1 $T "$2.webm"
python3 - "$1" "$2" "${3:-63}" <<'PY'
import cv2, sys
d, s, pic = sys.argv[1], sys.argv[2], int(sys.argv[3])
cv2.imwrite(s + '-ref.jpg', cv2.imread(d + '/ref.png'), [cv2.IMWRITE_JPEG_QUALITY, 93]); cv2.imwrite(s + '.jpg', cv2.imread(d + '/img/f%03d.png' % pic), [cv2.IMWRITE_JPEG_QUALITY, 90])
PY
for f in "$2.mp4" "$2.webm" "$2-ref.jpg" "$2.jpg"; do echo "$f : $(stat -c %s "$f") octets $(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,nb_frames,color_space,color_transfer -of csv=p=0 "$f" 2>/dev/null)"; done
