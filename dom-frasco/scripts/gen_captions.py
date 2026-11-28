"""Burned-in, word-highlighted captions for the Dom Frasco video (vertical)."""
import html
import json
import re
import sys
from pathlib import Path

proj = Path(sys.argv[1])
audio = json.load(open(sys.argv[2]))
words_dir = Path(sys.argv[3])
LEAD = audio["lead"]

src_words = {k: json.load(open(words_dir / f"{k}.json"))["words"] for k in sorted({s["src"] for s in audio["segments"]})}

# map every spoken word to video time through the splice plan
words = []
for seg in audio["segments"]:
    for w in src_words[seg["src"]]:
        txt = w["text"].strip()
        if not txt or txt.startswith("[") or txt.endswith("]") or w.get("type") != "word":
            continue
        if seg["a"] <= w["start"] < seg["b"]:
            t0 = seg["start"] + LEAD + (w["start"] - seg["a"])
            t1 = seg["start"] + LEAD + (min(w["end"], seg["b"]) - seg["a"])
            words.append({"text": txt, "start": round(t0, 2), "end": round(t1, 2)})
words.sort(key=lambda w: w["start"])

# group into short caption lines
groups, cur = [], []
for k, w in enumerate(words):
    if cur and (len(cur) >= 4 or w["start"] - cur[-1]["end"] > 0.45):
        groups.append(cur)
        cur = []
    cur.append(w)
    if re.search(r"[.!?…]$", w["text"]) or (w["text"].endswith(",") and len(cur) >= 2):
        groups.append(cur)
        cur = []
if cur:
    groups.append(cur)

blocks, tweens = [], []
for g, grp in enumerate(groups):
    start = grp[0]["start"]
    nxt = groups[g + 1][0]["start"] if g + 1 < len(groups) else grp[-1]["end"] + 0.8
    end = min(nxt, grp[-1]["end"] + 0.6)
    spans = []
    for k, w in enumerate(grp):
        t = html.escape(w["text"].upper())
        spans.append(
            f'<span class="cw"><span class="cw-base">{t}</span><span id="cw{g}-{k}" class="cw-hot" data-layout-ignore>{t}</span></span>'
        )
        nt = grp[k + 1]["start"] if k + 1 < len(grp) else end - 0.02
        tweens.append(f'tl.fromTo("#cw{g}-{k}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.06, ease: "none" }}, {w["start"]});')
        tweens.append(f'tl.to("#cw{g}-{k}", {{ opacity: 0, duration: 0.06, ease: "none" }}, {round(max(nt - 0.06, w["start"] + 0.07), 2)});')
    blocks.append(
        f'      <div id="cap{g}" class="clip cap" data-start="{start}" data-duration="{round(end - start, 2)}">'
        f'<div id="cap{g}-in" class="cap-in">{" ".join(spans)}</div></div>'
    )
    tweens.append(f'tl.fromTo("#cap{g}-in", {{ scale: 0.85, y: 12 }}, {{ scale: 1, y: 0, duration: 0.18, ease: "back.out(2.5)" }}, {start});')

total = float(re.search(r'data-composition-id="main" data-start="0" data-duration="([0-9.]+)"',
                        (proj / "index.html").read_text()).group(1))
doc = f"""<template>
    <style>
      #root {{ position: absolute; inset: 0; pointer-events: none; }}
      .cap {{ position: absolute; left: 120px; top: 1100px; width: 660px; height: 120px;
        display: flex; align-items: flex-end; justify-content: center; }}
      .cap-in {{ text-align: center; font-family: "Inter"; font-weight: 900; font-size: 50px; line-height: 1.12;
        transform-origin: 50% 100%; }}
      .cw {{ position: relative; display: inline-block; }}
      .cw-base {{ color: #ffffff; -webkit-text-stroke: 10px #07060d; paint-order: stroke fill; }}
      .cw-hot {{ position: absolute; left: 0; top: 0; color: #ffd25e; -webkit-text-stroke: 10px #07060d; paint-order: stroke fill; }}
    </style>
    <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(blocks)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join("      " + t for t in tweens).lstrip()}
      window.__timelines["captions"] = tl;
    </script>
  </template>
"""
(proj / "compositions" / "captions.html").write_text(doc)

index = (proj / "index.html").read_text()
host = f'''      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html"
        data-start="0" data-duration="{total}" data-track-index="4" data-track-kind="captions"
        data-width="1080" data-height="1920" style="z-index: 11"></div>
'''
if 'id="captions"' not in index:
    index = index.replace("    </div>\n    <script>", host + "    </div>\n    <script>", 1)
(proj / "index.html").write_text(index)
print(len(words), "words,", len(groups), "caption lines")
