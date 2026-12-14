"""Assemble the HyperFrames project (index.html + overlay scenes) from plan.json.

plan.json describes the edit:
  segments: ordered list of
    {"kind":"scene", "id":"title", "dur":5}                       -> compositions/<id>.html
    {"kind":"video", "id":"m1", "src":"main", "in":0, "out":178.5,
     "label":{...}, "grade":...}
  fx: list of overlay events in SOURCE time of a video segment:
    {"seg":"m1", "t":12.3, "type":"react", "emoji":"😳", "text":"WOW!", "color":"#FFD23F",
     "x":1300, "y":120, "dur":1.8, "sfx":"pop-large-in", "zoom":1.18, "zx":0.6, "zy":0.4}
  captions: list of {"seg":"x2", "words":[{"text","start","end"}...]} in source time
"""
import json, html, pathlib, sys

PROJ = pathlib.Path(sys.argv[1])
plan = json.loads(pathlib.Path(sys.argv[2]).read_text())
W, H = 1920, 1080
FPS = 30

def r(x):  # round to frame
    return round(round(x * FPS) / FPS, 3)

def esc(s):
    return html.escape(str(s), quote=True)

segs = plan["segments"]
# ---- lay out the timeline ------------------------------------------------
t = 0.0
for s in segs:
    s["start"] = r(t)
    if s["kind"] == "video":
        s["dur"] = r(s["out"] - s["in"])
    t += s["dur"]
TOTAL = r(t)
by_id = {s["id"]: s for s in segs}

def abs_time(seg_id, src_t):
    s = by_id[seg_id]
    return r(s["start"] + (src_t - s["in"]))

# ---- root: media, scene hosts, sfx --------------------------------------
media, hosts, audio, zooms = [], [], [], []
z = 1
for s in segs:
    if s["kind"] == "scene":
        hosts.append(
            f'      <div id="{s["id"]}" data-composition-id="{s["id"]}" data-composition-src="compositions/{s["id"]}.html" '
            f'data-start="{s["start"]}" data-duration="{s["dur"]}" data-track-index="1" data-track-kind="graphics" '
            f'data-width="{W}" data-height="{H}" style="z-index:{20}"></div>')
    else:
        vol = s.get("volume", 1)
        media.append(
            f'      <div id="wrap-{s["id"]}" class="vwrap">\n'
            f'        <video id="v-{s["id"]}" class="clip" src="assets/video/{s["src"]}.mp4" playsinline data-has-audio="true" '
            f'data-start="{s["start"]}" data-duration="{s["dur"]}" data-media-start="{r(s["in"])}" data-track-index="0" '
            f'data-volume="{vol}"' + (f' data-fade-in="{s["fadeIn"]}"' if s.get("fadeIn") else "") +
            (f' data-fade-out="{s["fadeOut"]}"' if s.get("fadeOut") else "") +
            f' style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;object-fit:cover"></video>\n'
            f'      </div>')

# sfx placed on scenes (absolute) and fx (source time)
sfx_list = []
for e in plan.get("sfx", []):
    sfx_list.append((r(e["t"]), e["name"], e.get("vol", 0.5)))
for e in plan.get("fx", []):
    if e.get("sfx"):
        sfx_list.append((r(abs_time(e["seg"], e["t"]) + e.get("sfxOffset", 0)), e["sfx"], e.get("sfxVol", 0.45)))
for s in segs:
    for e in s.get("sfx", []):
        sfx_list.append((r(s["start"] + e["t"]), e["name"], e.get("vol", 0.5)))
sfx_list.sort()
durs = json.loads((PROJ / "assets" / "sfx" / "durations.json").read_text())
lanes = []  # end time per lane, so overlapping sfx sit on separate Studio lanes
for i, (at, name, vol) in enumerate(sfx_list):
    d = min(r(durs[name]), r(TOTAL - at))
    if r(durs[name]) > durs[name]:
        d = r(d - 1 / FPS)
    li = next((k for k, e in enumerate(lanes) if e <= at), None)
    if li is None:
        lanes.append(0); li = len(lanes) - 1
    lanes[li] = at + d
    audio.append(f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{name}.wav" data-start="{at}" data-duration="{d}" '
                 f'data-track-index="{5 + li}" data-volume="{vol}"></audio>')

# ---- fx overlay scenes: one per video segment ----------------------------
fx_by_seg = {}
for e in plan.get("fx", []):
    fx_by_seg.setdefault(e["seg"], []).append(e)
cap_by_seg = {c["seg"]: c for c in plan.get("captions", [])}

def react_html(i, e, local):
    x, y = e.get("x", 1380), e.get("y", 120)
    big = e.get("size", 64)
    style = e.get("style", "sticker")
    col = e.get("color", "#FFD23F")
    rot = e.get("rot", -6)
    emo = esc(e.get("emoji", ""))
    txt = esc(e.get("text", ""))
    return (f'    <div id="{local}-r{i}" class="clip rx {style}" data-start="{e["_lt"]}" data-duration="{e["_ld"]}" data-track-index="2" '
            f'data-layout-allow-overflow style="left:{x}px; top:{y}px; --c:{col}; --rot:{rot}deg; --fs:{big}px">'
            f'<div class="rx-in" id="{local}-ri{i}">' + (f'<span class="rx-emo">{emo}</span>' if emo else "") +
            (f'<span class="rx-txt">{txt}</span>' if txt else "") + '</div></div>')

def label_html(i, e, local):
    return (f'    <div id="{local}-l{i}" class="clip lab" data-start="{e["_lt"]}" data-duration="{e["_ld"]}" data-track-index="3">'
            f'<div class="lab-in" id="{local}-li{i}"><span class="lab-k">{esc(e.get("kicker",""))}</span>'
            f'<span class="lab-t">{esc(e.get("text",""))}</span></div></div>')

def card_html(i, e, local):
    return (f'    <div id="{local}-c{i}" class="clip qcard" data-start="{e["_lt"]}" data-duration="{e["_ld"]}" data-track-index="3" '
            f'style="left:{e.get("x",120)}px; top:{e.get("y",110)}px; width:{e.get("w",760)}px">'
            f'<div class="qc-in" id="{local}-ci{i}"><div class="qc-k">{esc(e.get("kicker",""))}</div>'
            f'<div class="qc-t">{e.get("html", esc(e.get("text","")))}</div></div></div>')

FX_CSS = """
    @font-face { font-family: 'Noto Color Emoji'; src: url('assets/fonts/NotoColorEmoji.ttf'); }
    #root { position:absolute; inset:0; overflow:visible; pointer-events:none; }
    .rx { position:absolute; }
    .rx-in { display:inline-flex; align-items:center; gap:14px; transform-origin:50% 60%; white-space:nowrap; }
    .rx-emo { font: 400 calc(var(--fs) * 1.5)/1 'Noto Color Emoji'; filter: drop-shadow(0 8px 10px rgba(0,0,0,.45)); }
    .rx-txt { font: 400 var(--fs)/1 'Archivo Black', sans-serif; color: var(--c); letter-spacing:.01em;
      -webkit-text-stroke: calc(var(--fs) * .09) #0B0D17; paint-order: stroke fill;
      text-shadow: 0 calc(var(--fs) * .1) 0 #0B0D17; }
    .sticker .rx-in { background: var(--c); padding: 12px 26px 14px; border-radius: 20px; box-shadow: 0 10px 0 rgba(11,13,23,.55); }
    .sticker .rx-txt { color:#0B0D17; -webkit-text-stroke:0; text-shadow:none; }
    .lab { position:absolute; left:64px; top:56px; }
    .lab-in { display:inline-flex; align-items:center; gap:16px; background:rgba(11,13,23,.82); padding:14px 24px 14px 18px;
      border-radius:14px; border-left:8px solid #FF3D57; }
    .lab-k { font: 600 28px 'JetBrains Mono', monospace; color:#FFD23F; letter-spacing:.08em; }
    .lab-t { font: 700 34px Poppins, 'Noto Color Emoji', sans-serif; color:#fff; }
    .qcard { position:absolute; }
    .qc-in { background:rgba(255,255,255,.96); color:#11131F; border-radius:22px; padding:24px 30px 26px;
      box-shadow:0 24px 60px rgba(0,0,0,.45); }
    .qc-k { font: 600 28px 'JetBrains Mono', monospace; color:#FF3D57; letter-spacing:.08em; }
    .qc-t { margin-top:8px; font: 700 40px/1.22 Poppins, 'Noto Color Emoji', sans-serif; }
    .qc-t em { font-style:normal; color:#FF3D57; }
    .cap { position:absolute; left:0; right:0; bottom:92px; text-align:center; }
    .cap-in { display:inline-block; padding:8px 22px 10px; border-radius:14px; background:rgba(11,13,23,.55);
      font: 800 54px/1.15 Poppins, 'Noto Color Emoji', sans-serif; color:#fff; letter-spacing:.005em; }
    .cap-in .w { display:inline-block; margin:0 .13em; }
    .cap-in .hl { color:#FFD23F; }
"""

def build_fx_scene(seg):
    sid = seg["id"]
    local = "fx-" + sid
    evs = sorted(fx_by_seg.get(sid, []), key=lambda e: e["t"])
    cap = cap_by_seg.get(sid)
    if not evs and not cap:
        return None
    parts, tw = [], []
    for i, e in enumerate(evs):
        lt = r(e["t"] - seg["in"])
        ld = r(min(e.get("dur", 1.8), seg["dur"] - lt))
        e["_lt"], e["_ld"] = lt, ld
        typ = e["type"]
        if typ == "react":
            parts.append(react_html(i, e, local))
            sel = f"#{local}-ri{i}"
            anim = e.get("anim", "pop")
            if anim == "pop":
                tw.append(f'tl.fromTo("{sel}", {{scale:0, rotation:-25, opacity:0}}, {{scale:1, rotation:{e.get("rot",-6)}, opacity:1, duration:0.42, ease:"back.out(2.4)"}}, {lt});')
            elif anim == "slam":
                tw.append(f'tl.fromTo("{sel}", {{scale:2.6, opacity:0, filter:"blur(10px)"}}, {{scale:1, opacity:1, filter:"blur(0px)", rotation:{e.get("rot",-6)}, duration:0.24, ease:"power4.out"}}, {lt});')
                tw.append(f'tl.fromTo("{sel}", {{x:0}}, {{x:10, duration:0.035, yoyo:true, repeat:5, ease:"none"}}, {r(lt+0.24)});')
            elif anim == "drop":
                tw.append(f'tl.fromTo("{sel}", {{y:-160, opacity:0, rotation:0}}, {{y:0, opacity:1, rotation:{e.get("rot",-6)}, duration:0.6, ease:"bounce.out"}}, {lt});')
            elif anim == "rise":
                tw.append(f'tl.fromTo("{sel}", {{y:40, opacity:0, scale:0.8}}, {{y:0, opacity:1, scale:1, rotation:{e.get("rot",-6)}, duration:0.5, ease:"expo.out"}}, {lt});')
            tw.append(f'tl.to("{sel}", {{scale:0.6, opacity:0, duration:0.18, ease:"power2.in"}}, {r(lt+ld-0.2)});')
        elif typ == "label":
            parts.append(label_html(i, e, local))
            sel = f"#{local}-li{i}"
            tw.append(f'tl.fromTo("{sel}", {{x:-60, opacity:0}}, {{x:0, opacity:1, duration:0.5, ease:"expo.out"}}, {lt});')
            tw.append(f'tl.to("{sel}", {{x:-40, opacity:0, duration:0.25, ease:"power2.in"}}, {r(lt+ld-0.27)});')
        elif typ == "card":
            parts.append(card_html(i, e, local))
            sel = f"#{local}-ci{i}"
            tw.append(f'tl.fromTo("{sel}", {{y:30, opacity:0, scale:0.96}}, {{y:0, opacity:1, scale:1, duration:0.45, ease:"expo.out"}}, {lt});')
            tw.append(f'tl.to("{sel}", {{y:-14, opacity:0, duration:0.3, ease:"power2.in"}}, {r(lt+ld-0.32)});')
    # captions
    if cap:
        groups = cap["groups"]
        for gi, g in enumerate(groups):
            gs = r(g["start"] - seg["in"])
            ge = r(min(g["end"] - seg["in"], seg["dur"]))
            if ge <= gs + 0.1:
                continue
            words = "".join(f'<span class="w{" hl" if w.get("hl") else ""}" id="{local}-w{gi}-{wi}">{esc(w["text"])}</span>'
                            for wi, w in enumerate(g["words"]))
            parts.append(f'    <div id="{local}-g{gi}" class="clip cap" data-start="{gs}" data-duration="{r(ge-gs)}" data-track-index="4" '
                         f'data-layout-allow-caption-zone><div class="cap-in" id="{local}-gi{gi}">{words}</div></div>')
            tw.append(f'tl.fromTo("#{local}-gi{gi}", {{y:14, opacity:0}}, {{y:0, opacity:1, duration:0.14, ease:"power3.out"}}, {gs});')
            for wi, w in enumerate(g["words"]):
                if w.get("hl"):
                    wt = r(max(w["start"] - seg["in"], gs))
                    tw.append(f'tl.fromTo("#{local}-w{gi}-{wi}", {{scale:1}}, {{scale:1.14, duration:0.12, yoyo:true, repeat:1, ease:"power2.out"}}, {wt});')
    doc = f"""<template>
  <style>{FX_CSS}  </style>
  <div id="root" data-composition-id="{local}" data-width="{W}" data-height="{H}">
{chr(10).join(parts)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10)+'    '.join(tw)}
    window.__timelines["{local}"] = tl;
  </script>
</template>
"""
    (PROJ / "compositions" / f"{local}.html").write_text(doc)
    return local

for s in segs:
    if s["kind"] != "video":
        continue
    local = build_fx_scene(s)
    if local:
        hosts.append(
            f'      <div id="{local}" data-composition-id="{local}" data-composition-src="compositions/{local}.html" '
            f'data-start="{s["start"]}" data-duration="{s["dur"]}" data-track-index="2" data-track-kind="graphics" '
            f'data-width="{W}" data-height="{H}" style="z-index:10"></div>')

# ---- punch-in zooms on video wrappers (root timeline) --------------------
for wid in sorted({e["seg"] for e in plan.get("fx", []) if e.get("zoom")}):
    zooms.append(f'tl.set("#wrap-{wid}", {{scale:1, x:0, y:0}}, 0);')
for e in plan.get("fx", []):
    zf = e.get("zoom")
    if not zf:
        continue
    at = abs_time(e["seg"], e["t"])
    hold = e.get("zoomHold", e.get("dur", 1.8))
    seg = by_id[e["seg"]]
    end_seg = seg["start"] + seg["dur"]
    hold = min(hold, end_seg - at - 0.3)
    ox, oy = e.get("zx", 0.5), e.get("zy", 0.45)
    sel = f'#wrap-{e["seg"]}'
    style = e.get("zoomStyle", "punch")
    if style == "punch":   # snap in on the beat, ease back out
        zooms.append(f'tl.fromTo("{sel}", {{scale:1}}, {{scale:{zf}, transformOrigin:"{ox*100:.0f}% {oy*100:.0f}%", duration:0.16, ease:"power4.out"}}, {at});')
    else:                  # slow push for emotional beats
        zooms.append(f'tl.fromTo("{sel}", {{scale:1}}, {{scale:{zf}, transformOrigin:"{ox*100:.0f}% {oy*100:.0f}%", duration:{max(hold-0.2,0.4):.2f}, ease:"power1.inOut"}}, {at});')
    zooms.append(f'tl.to("{sel}", {{scale:1, duration:0.3, ease:"power2.inOut"}}, {r(at+hold)});')
    if e.get("shake"):
        zooms.append(f'tl.fromTo("{sel}", {{x:0, y:0}}, {{x:12, y:-8, duration:0.04, yoyo:true, repeat:7, ease:"none"}}, {r(at+0.02)});')
    if e.get("flash"):
        zooms.append(f'tl.fromTo("#flash", {{opacity:0.85}}, {{opacity:0, duration:0.35, ease:"power2.out"}}, {at});')

root = f"""<!doctype html>
<html lang="ms" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:#000; }}
      .vwrap {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; overflow:hidden; }}
      #flash {{ position:absolute; inset:0; background:#fff; opacity:0; z-index:30; pointer-events:none; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{chr(10).join(media)}
{chr(10).join(hosts)}
      <div id="flash"></div>
{chr(10).join(audio)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {chr(10)+'      '.join(zooms)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
(PROJ / "index.html").write_text(root)
print(f"total {TOTAL:.2f}s  ({int(TOTAL//60)}:{TOTAL%60:05.2f}), {len(audio)} sfx, {len(zooms)} zoom tweens")
for s in segs:
    print(f'  {s["start"]:8.2f}  {s["id"]:14s} {s["dur"]:6.2f}s')
