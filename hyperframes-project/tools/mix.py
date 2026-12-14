"""Rebuild the final audio track from index.html timings, with level matching.

usage: python3 mix.py <project_dir> <beds.json> <out.wav>

- video clips: their own audio, gain per source so every section lands near -14.5 LUFS
- sfx: the <audio> clips, boosted so they read over dialogue
- beds: music under graphic scenes [{"at":0,"dur":5,"src":"x.wav","ss":12,"db":-6,"fi":.3,"fo":.8}]
"""
import json, pathlib, re, subprocess, sys

proj = pathlib.Path(sys.argv[1])
beds = json.loads(pathlib.Path(sys.argv[2]).read_text())
out = sys.argv[3]
html = (proj / "index.html").read_text()

SRC_GAIN_DB = {"main": -5.4, "extra2": 0.3, "extra3": 0.6}   # measured: main -11.8, extras -14.7/-15.1
SFX_BOOST_DB = 8.0

def attrs(tag):
    return dict(re.findall(r'([\w-]+)="([^"]*)"', tag))

inputs, chains, labels = [], [], []
def add_input(path):
    inputs.extend(["-i", str(path)])
    return len(inputs) // 2 - 1

for tag in re.findall(r"<video [^>]*>", html):
    a = attrs(tag)
    src = pathlib.Path(a["src"]).stem
    i = add_input(proj / a["src"])
    st, d, ms = float(a["data-start"]), float(a["data-duration"]), float(a.get("data-media-start", 0))
    g = SRC_GAIN_DB.get(src, 0)
    fi, fo = float(a.get("data-fade-in", 0.05)), float(a.get("data-fade-out", 0.05))
    lab = f"v{i}"
    chains.append(f"[{i}:a]atrim=start={ms}:duration={d},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
                  f"volume={g}dB,afade=t=in:d={max(fi,0.03)},afade=t=out:st={d-max(fo,0.03):.3f}:d={max(fo,0.03)},"
                  f"adelay={int(st*1000)}:all=1[{lab}]")
    labels.append(lab)

for tag in re.findall(r"<audio [^>]*>", html):
    a = attrs(tag)
    i = add_input(proj / a["src"])
    st, d, vol = float(a["data-start"]), float(a["data-duration"]), float(a.get("data-volume", 1))
    lab = f"s{i}"
    chains.append(f"[{i}:a]atrim=duration={d},aformat=sample_rates=48000:channel_layouts=stereo,"
                  f"volume={vol}*{10**(SFX_BOOST_DB/20):.3f},adelay={int(st*1000)}:all=1[{lab}]")
    labels.append(lab)

for b in beds:
    i = add_input(b["src"])
    lab = f"b{i}"
    d = b["dur"]
    chains.append(f"[{i}:a]atrim=start={b['ss']}:duration={d},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
                  f"volume={b['db']}dB,afade=t=in:d={b.get('fi',0.3)},afade=t=out:st={d-b.get('fo',0.8):.3f}:d={b.get('fo',0.8)},"
                  f"adelay={int(b['at']*1000)}:all=1[{lab}]")
    labels.append(lab)

total = float(re.search(r'data-composition-id="main"[^>]*data-duration="([\d.]+)"', html).group(1))
graph = ";\n".join(chains) + ";\n" + "".join(f"[{l}]" for l in labels) + \
    f"amix=inputs={len(labels)}:normalize=0:duration=longest,atrim=duration={total},alimiter=limit=0.84:attack=3:release=60:level=false[out]"
fg = pathlib.Path(out).with_suffix(".filter.txt")
fg.write_text(graph)
cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex_script", str(fg), "-map", "[out]", "-ar", "48000", "-c:a", "pcm_s16le", out]
subprocess.run(cmd, check=True)
print("mixed", len(labels), "sources ->", out)
