# transcrire.py fichier… : ce que dit chaque fichier (faster-whisper, français), pour vérifier les répliques mot à mot.
import sys, librosa
from faster_whisper import WhisperModel
m = WhisperModel('small', device='cpu', compute_type='int8')
for f in sys.argv[1:]:
    x, _ = librosa.load(f, sr=16000, mono=True)
    segs, _ = m.transcribe(x, language='fr', beam_size=5)
    print(f.split('/')[-1], '|', ' '.join(s.text.strip() for s in segs), flush=True)
