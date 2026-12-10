# Demande une image à Nano Banana 3 chez Google (Gemini API), avec des images en entrée.
# PAS ENCORE ESSAYÉ (10 décembre) : chaque appel coûte quelques centimes sur le crédit de Romain, il faut son « oui » avant.
# LA CLÉ N'EST JAMAIS DANS CE FICHIER NI DANS LE DÉPÔT : elle est lue dans un fichier à part, donné par --cle (une ligne : la clé).
# python3 peindre_google.py --cle <fichier de la clé> --texte <fichier du texte> --sortie <image.png> [--taille 1K] [--format 16:9] image1 image2 ...
import argparse, base64, io, json, os, subprocess, sys, tempfile, time
from PIL import Image
ap = argparse.ArgumentParser()
ap.add_argument('--cle', required=True); ap.add_argument('--texte', required=True); ap.add_argument('--sortie', required=True)
ap.add_argument('--taille', default='1K'); ap.add_argument('--format', default='16:9'); ap.add_argument('--modele', default='gemini-nano-banana-3')
ap.add_argument('--largeur-max', type=int, default=1600); ap.add_argument('images', nargs='*')
a = ap.parse_args()
parts = []
for p in a.images:
    im = Image.open(p).convert('RGB')
    if im.width > a.largeur_max: im = im.resize((a.largeur_max, round(im.height * a.largeur_max / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); png = p.lower().endswith('.png')
    if png: im.save(buf, 'PNG')
    else: im.save(buf, 'JPEG', quality=92)
    parts.append({'inline_data': {'mime_type': 'image/png' if png else 'image/jpeg', 'data': base64.b64encode(buf.getvalue()).decode()}})
parts.append({'text': open(a.texte).read()})
body = {'contents': [{'role': 'user', 'parts': parts}],
        'generationConfig': {'responseModalities': ['TEXT', 'IMAGE'], 'imageConfig': {'aspectRatio': a.format, 'imageSize': a.taille}}}
with tempfile.TemporaryDirectory() as d:
    open(d + '/corps.json', 'w').write(json.dumps(body))
    fd = os.open(d + '/entete.txt', os.O_WRONLY | os.O_CREAT, 0o600)          # la clé passe par un fichier d'en-tête : elle n'apparaît dans aucune commande
    os.write(fd, ('x-goog-api-key: ' + open(a.cle).read().strip() + '\n').encode()); os.close(fd)
    t = time.time()
    r = subprocess.run(['curl', '-sS', '-m', '300', '-H', '@' + d + '/entete.txt', '-H', 'Content-Type: application/json', '-d', '@' + d + '/corps.json',
                        f'https://generativelanguage.googleapis.com/v1beta/models/{a.modele}:generateContent', '-o', d + '/rep.json', '-w', '%{http_code}'],
                       capture_output=True, text=True)
    print('reponse', r.stdout, 'en', round(time.time() - t), 's', r.stderr[-300:])
    rep = json.load(open(d + '/rep.json'))
if 'error' in rep:
    print('ERREUR', rep['error'].get('status'), rep['error'].get('message', '')[:600]); sys.exit(1)
n = 0
for c in rep.get('candidates', []):
    for p in (c.get('content') or {}).get('parts', []):
        data = p.get('inlineData') or p.get('inline_data')
        if data:
            out = a.sortie if n == 0 else a.sortie.replace('.', f'-{n + 1}.', 1)
            open(out, 'wb').write(base64.b64decode(data['data'])); n += 1
            print('image', out, data.get('mimeType') or data.get('mime_type'), Image.open(out).size)
        elif p.get('text') and not p.get('thought'): print('texte :', p['text'][:400])
    if c.get('finishReason') not in (None, 'STOP'): print('fin :', c.get('finishReason'))
print('compteurs :', json.dumps(rep.get('usageMetadata', {}))[:500])
if n == 0:
    print('AUCUNE IMAGE', json.dumps(rep)[:800]); sys.exit(2)
