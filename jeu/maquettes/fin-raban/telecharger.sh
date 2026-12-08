#!/bin/bash
# telecharger.sh : récupère dans brut/ chaque réplique de urls.txt (id url) qui n'y est pas encore.
cd "$(dirname "$0")"
while read id url; do [ -z "$id" ] && continue; [ -s "brut/$id.wav" ] || curl -s -o "brut/$id.wav" "$url"; done < urls.txt
ls brut | wc -l
