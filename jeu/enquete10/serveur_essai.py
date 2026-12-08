# serveur_essai.py — pour essayer l'enquête 10 sur la machine : sert un dossier racine (où brumeval/enquete10 → site/), comme GitHub Pages,
# et note chaque demande (heure, chemin) dans un journal : après GO, il ne doit plus rien y avoir (tout vient de la boîte de la tablette).
#   python3 serveur_essai.py <racine> <port> <journal>
import sys, time, http.server, socketserver
racine, port, journal = sys.argv[1], int(sys.argv[2]), sys.argv[3]
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=racine, **k)
    def log_message(self, *a): pass
    def do_GET(self):
        with open(journal, 'a') as f: f.write('%.3f %s\n' % (time.time(), self.path))
        super().do_GET()
class S(socketserver.ThreadingMixIn, http.server.HTTPServer): daemon_threads = True; allow_reuse_address = True
S(('127.0.0.1', port), H).serve_forever()
