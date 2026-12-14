"""Turn a whisper JSON (word timestamps) into caption groups for build.py.

usage: captions.py <whisper.json> <in> <out> [fixes.json]
Prints JSON {"groups":[{"start","end","words":[{"text","start","end","hl"}]}]}
"""
import json, re, sys

KEY = {"fomo", "viral", "trend", "trending", "beli", "membeli", "minat", "tiktok", "duit", "bajet", "rakan", "kawan",
       "ketinggalan", "takut", "review", "hype", "sale", "murah", "mahal", "pengaruh", "terpengaruh", "budget", "impulsif"}

def load_words(path, t0, t1, fixes):
    d = json.load(open(path))
    words = []
    for seg in d["segments"]:
        for w in seg.get("words", []):
            if w["start"] < t0 or w["end"] > t1 + 0.3:
                continue
            txt = w["word"].strip()
            if not txt or txt in {"♪", "�"}:
                continue
            words.append({"text": txt, "start": w["start"], "end": w["end"]})
    # whole-phrase fixes, e.g. {"tak tok": "TikTok"}
    out = []
    i = 0
    while i < len(words):
        hit = False
        for wrong, right in fixes.items():
            n = len(wrong.split())
            cand = " ".join(re.sub(r"[^\w']", "", x["text"]).lower() for x in words[i:i + n])
            if cand == wrong.lower():
                out.append({"text": right, "start": words[i]["start"], "end": words[i + n - 1]["end"]})
                i += n
                hit = True
                break
        if not hit:
            out.append(words[i])
            i += 1
    return out

def group(words, max_words=4, gap=0.32, max_dur=2.6):
    groups, cur = [], []
    for w in words:
        if cur:
            pause = w["start"] - cur[-1]["end"]
            ends_sentence = cur[-1]["text"][-1:] in ".?!"
            if len(cur) >= max_words or pause >= gap or ends_sentence or w["end"] - cur[0]["start"] > max_dur:
                groups.append(cur)
                cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    res = []
    for g in groups:
        for w in g:
            base = re.sub(r"[^\w]", "", w["text"]).lower()
            w["hl"] = base in KEY
        res.append({"start": round(g[0]["start"] - 0.05, 3), "end": round(g[-1]["end"] + 0.12, 3), "words": g})
    # keep groups from overlapping
    for a, b in zip(res, res[1:]):
        if a["end"] > b["start"] - 0.02:
            a["end"] = round(b["start"] - 0.02, 3)
    return res

if __name__ == "__main__":
    path, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    fixes = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
    print(json.dumps({"groups": group(load_words(path, t0, t1, fixes))}, ensure_ascii=False))
