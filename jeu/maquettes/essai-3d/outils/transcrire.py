import sys, json
from faster_whisper import WhisperModel
m = WhisperModel('small', device='cpu', compute_type='int8')
out = {}
for f in sys.argv[2:]:
    import wave, numpy as np
    w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(a, language='fr', word_timestamps=True, vad_filter=False)
    mots = []
    for s in segs:
        for w in s.words: mots.append([round(w.start, 2), round(w.end, 2), w.word.strip()])
    out[f.split('/')[-1]] = mots
    print(f.split('/')[-1], ' '.join('%s[%.1f]' % (w[2], w[0]) for w in mots), flush=True)
json.dump(out, open(sys.argv[1], 'w'), ensure_ascii=False, indent=0)
