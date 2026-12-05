#!/bin/bash
# encoder.sh <dossier d'images f%03d.png> <sortie sans extension> : le film du jeu (couleur | opacité), en .mp4 et en .webm.
# Romain, 5 déc. : « il faut qu'il ait la même teinte, exactement pareil ». Avant, les films n'avaient pas d'étiquette de couleur : chaque
# navigateur devinait comment relire les couleurs, et Chrome devinait mal (le violet du cristal sortait plus gris dans le film que dans
# l'image fixe : + 6 de vert). Maintenant les couleurs sont écrites selon la norme BT.709 ET le film le dit (couleurs BT.709, courbe sRGB comme une image) : tous le relisent pareil.
# Mesuré sous Chrome (outils/essai_teinte.py) : sans étiquette, + 2 de rouge et + 6 de vert sur le cristal ; avec, moins de 2 d'écart.
set -e
F="scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p"
T="-color_primaries bt709 -color_trc iec61966-2-1 -colorspace bt709 -color_range tv"
ffmpeg -v error -y -framerate 24 -i "$1/f%03d.png" -vf "$F" -c:v libx264 -profile:v main -level 4.0 -crf 18 -maxrate 4M -bufsize 8M $T -movflags +faststart "$2.mp4"
ffmpeg -v error -y -framerate 24 -i "$1/f%03d.png" -vf "$F" -c:v libvpx-vp9 -b:v 0 -crf 29 -row-mt 1 $T "$2.webm"
for f in "$2.mp4" "$2.webm"; do echo "$f : $(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,color_range,color_space,color_transfer,color_primaries,nb_frames -of csv=p=0 "$f") ; $(stat -c %s "$f") octets"; done
