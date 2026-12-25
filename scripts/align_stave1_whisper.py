"""
Generates exact acoustic word-level karaoke timestamps from LibriVox dramatic reading MP3s
using faster-whisper (already installed in this environment).
Outputs: data/sync_stave{N}.json
"""
import os
import sys
import json
import re
from faster_whisper import WhisperModel

PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
AUDIO_DIR = os.path.join(PROJ, "audio")
DATA_DIR = os.path.join(PROJ, "data")

def align_stave(stave_num=1, model_size="base.en"):
    mp3 = os.path.join(AUDIO_DIR, f"stave{stave_num}.mp3")
    if not os.path.exists(mp3):
        raise FileNotFoundError(f"Audio file missing: {mp3}")
    print(f"Loading faster-whisper '{model_size}' (CPU int8)...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    print(f"Transcribing & extracting word timestamps for Stave {stave_num}...")
    segments, info = model.transcribe(mp3, word_timestamps=True, language="en", vad_filter=True)
    words = []
    for seg in segments:
        if not seg.words:
            continue
        for w in seg.words:
            tok = w.word.strip()
            if tok:
                words.append([round(w.start, 2), round(w.end, 2), tok])
    out = os.path.join(DATA_DIR, f"sync_stave{stave_num}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({
            "stave": stave_num,
            "duration": round(info.duration, 2),
            "model": model_size,
            "format": "[startSec, endSec, word]",
            "wordCount": len(words),
            "words": words,
        }, f, ensure_ascii=False)
    print(f"Saved {out}: {len(words)} timed words ({info.duration:.1f}s)")

if __name__ == "__main__":
    st = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    ms = sys.argv[2] if len(sys.argv) > 2 else "tiny.en"
    align_stave(st, ms)
