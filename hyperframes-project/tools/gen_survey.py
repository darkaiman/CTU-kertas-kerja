"""Generate compositions/survey.html: animated findings from the 29-person FOMO survey."""
import json, html, sys, pathlib

ROOT = pathlib.Path(sys.argv[1])
data = json.loads(pathlib.Path(sys.argv[2]).read_text())
Q = data["questions"]
N = data["n"]

# (question index, highlighted option, big stat %, big stat label, sticker emoji, sticker text, sticker colour)
FINDINGS = [
    (6, [1, 2], round((6 + 19) / N * 100), "pernah mula mahukan sesuatu<br>sebab <b>orang lain ada</b>", "😳", "WOW!", "#FFD23F"),
    (0, [1], 55, "terus tertanya:<br><b>“Apa yang istimewa sangat?”</b>", "🤔", "HMMM...", "#7CC6FF"),
    (2, [1], 38, "terpengaruh sebab tengok<br><b>review berulang kali</b>", "📱", "ALGORITMA!", "#FF3D57"),
    (5, [0, 1, 2], round((14 + 5 + 9) / N * 100), "<b>tak terus beli</b> bila<br>barang viral lebih bajet", "✅", "BIJAK!", "#2EE6A6"),
]

INTRO = 5.0
CARD = 7.2
DUR = INTRO + CARD * len(FINDINGS)

def esc(s):
    return html.escape(s, quote=True)

cards = []
script = []
for i, (qi, hi, big, biglabel, emo, stick, scol) in enumerate(FINDINGS):
    start = INTRO + i * CARD
    q = Q[qi]
    rows = []
    for j, (label, count) in enumerate(q["a"]):
        pct = count / N * 100
        on = j in hi
        rows.append(f"""
        <div class="row{' on' if on else ''}">
          <div class="rlabel">{esc(label)}</div>
          <div class="rtrack"><div class="rfill" id="sv-f{i}-{j}" data-pct="{pct:.1f}"></div></div>
          <div class="rval" id="sv-v{i}-{j}">0%</div>
        </div>""")
    cards.append(f"""
    <section id="sv-card{i}" class="clip card" data-start="{start:.2f}" data-duration="{CARD:.2f}" data-track-index="1">
      <div class="inner" id="sv-in{i}">
        <div class="kicker">📋 DAPATAN SURVEY · SOALAN {qi + 1} DARIPADA 10</div>
        <div class="left">
          <div class="q" id="sv-q{i}">{esc(q['q'])}</div>
          <div class="big"><span id="sv-big{i}">0</span><small>%</small></div>
          <div class="biglabel" id="sv-bl{i}">{biglabel}</div>
          <div class="sticker" id="sv-st{i}" style="--sc:{scol}"><span class="emo">{emo}</span>{stick}</div>
        </div>
        <div class="bars">{''.join(rows)}
          <div class="n">n = {N} responden</div>
        </div>
      </div>
    </section>""")
    # timeline for this card (scene-local seconds)
    s = start
    script.append(f"""
  tl.fromTo("#sv-in{i}", {{opacity:0, filter:"blur(10px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.35, ease:"power3.out"}}, {s+0.02:.2f});
  tl.fromTo("#sv-q{i}", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.5, ease:"expo.out"}}, {s+0.1:.2f});""")
    for j, (label, count) in enumerate(q["a"]):
        pct = count / N * 100
        t0 = s + 0.5 + j * 0.12
        script.append(f"""
  tl.fromTo("#sv-f{i}-{j}", {{scaleX:0}}, {{scaleX:{max(pct,0.6)/100:.4f}, duration:0.9, ease:"expo.out"}}, {t0:.2f});
  countUp("#sv-v{i}-{j}", {pct:.1f}, {t0:.2f}, 0.9, true);""")
    script.append(f"""
  tl.fromTo("#sv-big{i}", {{opacity:0, scale:0.6}}, {{opacity:1, scale:1, duration:0.5, ease:"back.out(1.6)"}}, {s+1.4:.2f});
  countUp("#sv-big{i}", {big}, {s+1.4:.2f}, 1.1, false);
  tl.fromTo("#sv-bl{i}", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:0.45, ease:"power3.out"}}, {s+1.9:.2f});
  tl.fromTo("#sv-st{i}", {{opacity:0, scale:0.2, rotation:-25}}, {{opacity:1, scale:1, rotation:-8, duration:0.55, ease:"back.out(2.2)"}}, {s+2.7:.2f});
  tl.to("#sv-in{i}", {{opacity:0, filter:"blur(10px)", duration:0.22, ease:"power2.in"}}, {s+CARD-0.26:.2f});""")

doc = f"""<template>
  <style>
    @font-face {{ font-family: 'Noto Color Emoji'; src: url('assets/fonts/NotoColorEmoji.ttf'); }}
    #root {{ position:absolute; inset:0; background:#0B0D17; overflow:hidden;
      font-family: Poppins, 'Noto Color Emoji', sans-serif; color:#F4F5FA; }}
    #sv-bg {{ position:absolute; inset:0;
      background: radial-gradient(900px 600px at 85% 15%, rgba(255,61,87,.22), transparent 60%),
                  radial-gradient(800px 700px at 10% 95%, rgba(124,198,255,.16), transparent 60%), #0B0D17; }}
    .card {{ position:absolute; inset:0; }}
    .inner {{ position:absolute; inset:0; padding:110px 120px 90px; display:flex; gap:80px; }}
    .kicker {{ position:absolute; left:120px; top:56px; font: 600 28px 'JetBrains Mono', monospace; letter-spacing:.08em; color:#FFD23F; }}
    .left {{ width:720px; flex:none; position:relative; padding-top:20px; }}
    .q {{ font: 600 40px/1.28 Poppins, sans-serif; color:#fff; }}
    .big {{ margin-top:36px; font: 400 200px/0.9 'Archivo Black', sans-serif; color:#FF3D57; letter-spacing:-.03em; }}
    .big small {{ font-size:96px; margin-left:6px; }}
    .biglabel {{ margin-top:14px; font: 400 34px/1.3 Poppins, sans-serif; color:#C9CCE0; }}
    .biglabel b {{ color:#fff; font-weight:700; }}
    .sticker {{ display:inline-block; margin-top:44px; padding:14px 26px; border-radius:18px;
      background:var(--sc); color:#0B0D17; font: 400 46px 'Archivo Black', sans-serif;
      box-shadow: 0 12px 0 rgba(0,0,0,.35); white-space:nowrap; }}
    .sticker .emo {{ font-family:'Noto Color Emoji'; margin-right:12px; }}
    .bars {{ flex:1; display:flex; flex-direction:column; justify-content:center; gap:34px; }}
    .row {{ display:grid; grid-template-columns: 1fr 120px; grid-template-rows:auto 26px; column-gap:22px; row-gap:10px; }}
    .rlabel {{ grid-column:1 / 3; font: 500 28px/1.25 Poppins, sans-serif; color:#AEB3CC; }}
    .rtrack {{ height:26px; border-radius:13px; background:rgba(255,255,255,.08); overflow:hidden; }}
    .rfill {{ height:100%; width:100%; border-radius:13px; background:#4A5170; transform-origin:0 50%; }}
    .rval {{ font: 700 30px/26px Poppins, sans-serif; color:#AEB3CC; text-align:right; }}
    .row.on .rlabel {{ color:#fff; font-weight:700; }}
    .row.on .rfill {{ background:linear-gradient(90deg,#FF3D57,#FF8A3D); }}
    .row.on .rval {{ color:#FF6B5A; }}
    .n {{ font: 500 28px 'JetBrains Mono', monospace; color:#8A8FAD; text-align:right; }}
    /* intro */
    #sv-intro {{ position:absolute; inset:0; }}
    #sv-intro-txt {{ position:absolute; left:140px; top:250px; width:900px; }}
    #sv-intro-k {{ font: 600 28px 'JetBrains Mono', monospace; color:#FFD23F; letter-spacing:.08em; }}
    #sv-intro-h {{ margin-top:22px; font: 400 104px/1.02 'Archivo Black', sans-serif; letter-spacing:-.02em; }}
    #sv-intro-h em {{ font-style:normal; color:#FF3D57; }}
    #sv-intro-s {{ margin-top:30px; font: 500 34px/1.35 Poppins, sans-serif; color:#C9CCE0; }}
    #sv-phone {{ position:absolute; left:1240px; top:70px; width:430px; height:930px; border-radius:58px;
      background:#05060B; box-shadow: 0 0 0 10px #22263A, 0 40px 80px rgba(0,0,0,.6); overflow:hidden; }}
    #sv-phone video {{ position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; }}
  </style>
  <div id="root" data-composition-id="survey" data-width="1920" data-height="1080">
    <div id="sv-bg"></div>
    <section id="sv-intro" class="clip" data-start="0" data-duration="{INTRO:.2f}" data-track-index="1">
      <div id="sv-intro-txt">
        <div id="sv-intro-k">📋 SURVEY · GOOGLE FORM</div>
        <div id="sv-intro-h">Kami tanya <em>29</em> orang.</div>
        <div id="sv-intro-s">“Understanding FOMO: Public Opinion Survey”<br>10 soalan tentang trend, viral &amp; beli-belah.</div>
      </div>
      <div id="sv-phone"><div id="sv-phone-in" style="position:absolute;inset:0"></div></div>
    </section>
    <video id="sv-screen" class="clip" src="assets/video/survey-screen.mp4" muted playsinline
      data-start="0" data-duration="{INTRO:.2f}" data-media-start="23" data-track-index="2"
      style="position:absolute; left:1240px; top:70px; width:430px; height:930px; border-radius:58px; object-fit:cover; z-index:5"></video>
    {''.join(cards)}
  </div>
  <script>
  const tl = gsap.timeline({{ paused: true }});
  function countUp(sel, to, at, dur, dec) {{
    const o = {{ v: 0 }};
    const el = document.querySelector(sel);
    tl.fromTo(o, {{ v: 0 }}, {{ v: to, duration: dur, ease: "expo.out",
      onUpdate: () => {{ el.textContent = dec ? (o.v.toFixed(1).replace(/\\.0$/, "") + "%") : Math.round(o.v); }} }}, at);
  }}
  tl.fromTo("#sv-intro-k", {{opacity:0}}, {{opacity:1, duration:0.3}}, 0.15);
  tl.fromTo("#sv-intro-h", {{opacity:0, filter:"blur(8px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.2, ease:"power4.out"}}, 0.3);
  tl.fromTo("#sv-intro-s", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.5, ease:"expo.out"}}, 0.7);
  tl.fromTo("#sv-phone", {{opacity:0, y:80, rotation:6}}, {{opacity:1, y:0, rotation:0, duration:0.8, ease:"expo.out"}}, 0.2);
  tl.fromTo("#sv-screen", {{opacity:0}}, {{opacity:1, duration:0.6}}, 0.5);
  tl.to("#sv-intro-txt", {{opacity:0, filter:"blur(10px)", duration:0.22, ease:"power2.in"}}, {INTRO-0.26:.2f});
  tl.to("#sv-phone", {{opacity:0, x:200, duration:0.25, ease:"power3.in"}}, {INTRO-0.28:.2f});
  tl.to("#sv-screen", {{opacity:0, duration:0.2}}, {INTRO-0.25:.2f});
  {''.join(script)}
  window.__timelines["survey"] = tl;
  </script>
</template>
"""
(ROOT / "compositions" / "survey.html").write_text(doc)
print("survey duration", DUR)
