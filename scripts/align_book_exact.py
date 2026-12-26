"""
Exact Global Sequence Aligner: aligns book.json Stave N words 1:1 with faster-whisper timestamps.
Cleanly skips LibriVox intro + full Dramatis Personae cast credits!
Outputs: data/aligned_stave{N}.json -> {"stave": N, "storyStartSec": ..., "times": [[start, end], ...]}
"""
import os
import re
import json
from difflib import SequenceMatcher

PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
DATA = os.path.join(PROJ, "data")

def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())

def align_stave(stave_num=1):
    book = json.load(open(os.path.join(DATA, "book.json"), encoding="utf-8"))
    st = [s for s in book["staves"] if s["stave"] == stave_num][0]
    whisper = json.load(open(os.path.join(DATA, f"sync_stave{stave_num}.json"), encoding="utf-8"))
    w_words = whisper["words"]  # [start, end, text]

    # Build exact DOM word sequence (must match index.html split(/\s+/) 1:1!)
    dom_raw = []
    for blk in st["blocks"]:
        if blk["type"] != "paragraph":
            continue
        for s in blk["sentences"]:
            for tok in re.split(r"\s+", s["text"].strip()):
                if tok:
                    dom_raw.append(tok)

    dom_norm = [norm(w) for w in dom_raw]
    wh_norm  = [norm(w[2]) for w in w_words]

    # Locate exact story start in Whisper stream by matching first 10 words ("marley was dead to begin with...")
    head = dom_norm[:10]
    best_idx, best_score = 0, -1
    for i in range(0, min(600, len(wh_norm) - 10)):
        score = sum(1 for a, b in zip(head, wh_norm[i:i+10]) if a == b and a != "")
        if score > best_score:
            best_score = score
            best_idx = i
    print(f"Found exact story start at whisper word #{best_idx} (t={w_words[best_idx][0]:.2f}s, match={best_score}/10):")
    print("  Whisper:", " ".join(w[2] for w in w_words[best_idx:best_idx+14]))
    print("  Book   :", " ".join(dom_raw[:14]))

    # Slice Whisper from exact story start onward
    wh_slice = w_words[best_idx:]
    wh_slice_norm = wh_norm[best_idx:]

    # Global optimal alignment using SequenceMatcher (autojunk=False for exact word alignment)
    sm = SequenceMatcher(None, dom_norm, wh_slice_norm, autojunk=False)
    matched = [None] * len(dom_norm)
    exact_hits = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                w = wh_slice[j1 + k]
                matched[i1 + k] = [w[0], w[1]]
                exact_hits += 1
        elif tag == "replace":
            # Interpolate smoothly across small mismatched spans (e.g., hyphenated words or Whisper typos)
            if j2 > j1:
                t_start = wh_slice[j1][0]
                t_end = wh_slice[j2 - 1][1]
                n = max(1, i2 - i1)
                dt = max(0.05, t_end - t_start) / n
                for k in range(i2 - i1):
                    matched[i1 + k] = [round(t_start + k * dt, 2), round(t_start + (k + 1) * dt, 2)]

    # Fill any remaining None (pure insertions/deletions) by linear interpolation between nearest anchors
    n_dom = len(matched)
    # Forward/backward anchor interpolation
    anchors = [i for i, v in enumerate(matched) if v is not None]
    if not anchors:
        raise RuntimeError("No anchors matched!")
    # Fill leading gaps
    first_a = anchors[0]
    for i in range(first_a):
        t0 = matched[first_a][0]
        matched[i] = [round(max(0.0, t0 - (first_a - i) * 0.25), 2), round(max(0.0, t0 - (first_a - i - 1) * 0.25), 2)]
    # Fill internal gaps
    for idx in range(len(anchors) - 1):
        a, b = anchors[idx], anchors[idx + 1]
        if b - a > 1:
            t_a = matched[a][1]
            t_b = matched[b][0]
            span = max(0.05, t_b - t_a)
            cnt = b - a - 1
            for k in range(1, cnt + 1):
                s_t = t_a + span * (k - 1) / cnt
                e_t = t_a + span * k / cnt
                matched[a + k] = [round(s_t, 2), round(e_t, 2)]
    # Fill trailing gaps
    last_a = anchors[-1]
    for i in range(last_a + 1, n_dom):
        prev_e = matched[i - 1][1]
        matched[i] = [round(prev_e, 2), round(prev_e + 0.25, 2)]

    # Enforce strict monotonic non-decreasing starts so binary search is 100% glitch-free
    for i in range(1, n_dom):
        if matched[i][0] < matched[i - 1][0]:
            matched[i][0] = matched[i - 1][0]
        if matched[i][1] < matched[i][0]:
            matched[i][1] = round(matched[i][0] + 0.05, 2)

    out_path = os.path.join(DATA, f"aligned_stave{stave_num}.json")
    payload = {
        "stave": stave_num,
        "storyStartSec": round(w_words[best_idx][0], 2),
        "durationSec": whisper["duration"],
        "domWordCount": n_dom,
        "exactMatchPct": round(100.0 * exact_hits / n_dom, 1),
        "times": matched,
    }
    json.dump(payload, open(out_path, "w", encoding="utf-8"), separators=(",", ":"))
    print(f"Saved {out_path}: {n_dom} words | exact acoustic match: {payload['exactMatchPct']}% | story starts at {payload['storyStartSec']}s")
    # Print 4 sanity checkpoints across the 44-minute track
    for idx in [0, 1000, 3200, n_dom - 1]:
        print(f"  word[{idx:4d}] {matched[idx][0]:7.2f}s -> '{dom_raw[idx]}'")

if __name__ == "__main__":
    align_stave(1)
