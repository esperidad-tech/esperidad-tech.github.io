# ce que dit Raban, mot par mot avec les temps (faster-whisper, modèle « medium », en français)
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8')
for f in sys.argv[1:]:
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout, np.float32)
    segs, info = m.transcribe(a, language='fr', word_timestamps=True, vad_filter=False, beam_size=5)
    print('==', f)
    out = []
    for s in segs:
        print(f'  {s.start:6.2f}–{s.end:6.2f}  {s.text.strip()}')
        out.append({'d': s.start, 'f': s.end, 't': s.text.strip(), 'mots': [(w.start, w.end, w.word) for w in s.words]})
    json.dump(out, open(f + '.json', 'w'), ensure_ascii=False, indent=0)
