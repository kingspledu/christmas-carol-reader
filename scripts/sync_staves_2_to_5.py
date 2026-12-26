"""
Downloads LibriVox MP3s for Staves 2-5, runs faster-whisper (tiny.en) for exact word timestamps,
and runs exact global DP alignment (align_book_exact.py) to produce data/aligned_stave2..5.json.
"""
import os
import json
import urllib.request
import sys

PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
sys.path.insert(0, os.path.join(PROJ, "scripts"))
import align_stave1_whisper
import align_book_exact

AUDIO_DIR = os.path.join(PROJ, "audio")
DATA_DIR = os.path.join(PROJ, "data")
os.makedirs(AUDIO_DIR, exist_ok=True)

manifest = json.load(open(os.path.join(DATA_DIR, "audio_manifest.json"), encoding="utf-8"))

for n in (2, 3, 4, 5):
    aligned_path = os.path.join(DATA_DIR, f"aligned_stave{n}.json")
    if os.path.exists(aligned_path):
        print(f"[Stave {n}] Already aligned: {aligned_path}")
        continue
    mp3_path = os.path.join(AUDIO_DIR, f"stave{n}.mp3")
    if not os.path.exists(mp3_path) or os.path.getsize(mp3_path) < 1_000_000:
        url = manifest["staves"][str(n)]["url"]
        print(f"[Stave {n}] Downloading {url} ...")
        urllib.request.urlretrieve(url, mp3_path)
        print(f"[Stave {n}] Downloaded {os.path.getsize(mp3_path)//1024} KB")
    sync_path = os.path.join(DATA_DIR, f"sync_stave{n}.json")
    if not os.path.exists(sync_path):
        align_stave1_whisper.align_stave(n, "tiny.en")
    align_book_exact.align_stave(n)
    print(f"[Stave {n}] Exact alignment COMPLETE!")

print("ALL STAVES 2-5 AUDIO SYNC COMPLETE!")
