"""Prepend a camel-chase hook scene to an already generated Dom Frasco project.

usage: gen_chase.py <project> <gag.mp3> <chase_seconds>
Shifts every scene host and the narration by the chase length, mounts the chase scene
(with its own captions) and the gag audio at 0.
"""
import math
import random
import re
import struct
import subprocess
import sys
from pathlib import Path

proj = Path(sys.argv[1])
gag = Path(sys.argv[2])
D = float(sys.argv[3])
comp = proj / "compositions"

# ---------------------------------------------------------------- mouth envelope of the gag line
SR = 16000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(gag), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                     check=True, capture_output=True).stdout
pcm = struct.unpack("<%dh" % (len(raw) // 2), raw)
fps, win = 15, SR // 15
env = []
for i in range(0, len(pcm), win):
    c = pcm[i:i + win]
    rms = math.sqrt(sum(x * x for x in c) / len(c)) / 32768
    env.append(max(0.0, min(1.0, (20 * math.log10(rms + 1e-9) + 42) / 28)))
mouth_kf = ", ".join(f"{{ scaleY: {round(0.14 + 0.95 * v, 2)}, duration: {round(1 / fps, 4)} }}" for v in env)

# ---------------------------------------------------------------- Dom artwork reused from the overlay
dom_html = (comp / "dom.html").read_text()
dom_svg = re.search(r'<svg id="dom-svg".*?</svg>', dom_html, re.S).group(0)
dom_svg = dom_svg.replace('id="dom-', 'id="chd-').replace('class="dom-', 'class="chd-').replace(
    "url(#dom-kef)", "url(#chd-kef)").replace('class="chd-brow chd-browR"', 'class="chd-brow"')
dom_svg = dom_svg.replace('<svg id="chd-svg" viewBox="0 0 400 620" width="230" height="357">',
                          '<svg id="chd-svg" viewBox="0 0 400 620" width="170" height="264" x="120" y="-190">')

CAMEL_COL = "#c99a5b"


def camel(pid, col=CAMEL_COL, blanket="#b0302a"):
    legs = ""
    for k, x in enumerate([128, 168, 268, 308]):
        shade = "#a77c45" if k in (0, 2) else col
        legs += f'<g id="{pid}-leg{k}"><rect x="{x - 9}" y="212" width="18" height="142" rx="8" fill="{shade}"/><ellipse cx="{x}" cy="356" rx="16" ry="7" fill="#5b4126"/></g>'
    return f"""<g>
        {legs}
        <path d="M340 170 Q380 190 372 250" stroke="{col}" stroke-width="10" fill="none" stroke-linecap="round"/>
        <ellipse cx="225" cy="172" rx="135" ry="70" fill="{col}"/>
        <path d="M140 132 Q222 6 304 132 Z" fill="{col}"/>
        <path d="M168 92 Q222 40 276 92 L276 112 L168 112 Z" fill="{blanket}"/>
        <path d="M168 112 L276 112" stroke="#f2c14e" stroke-width="6" stroke-dasharray="6 8"/>
        <path d="M112 170 Q56 128 66 58 L104 54 Q104 120 150 150 Z" fill="{col}"/>
        <ellipse cx="66" cy="52" rx="46" ry="25" fill="{col}"/>
        <ellipse cx="30" cy="60" rx="14" ry="10" fill="#a77c45"/>
        <ellipse cx="92" cy="28" rx="8" ry="12" fill="#a77c45"/>
        <circle cx="58" cy="44" r="6" fill="#1c1410"/><circle cx="60" cy="42" r="2" fill="#fff"/>
        <path d="M24 70 Q34 76 46 70" stroke="#5b4126" stroke-width="3" fill="none"/>
      </g>"""


def lady(pid, body, bow):
    return f"""<g id="{pid}-lady">
        <rect x="56" y="-4" width="48" height="30" rx="6" fill="#f6efe6" fill-opacity="0.25" stroke="#f6efe6" stroke-width="3"/>
        <rect x="16" y="22" width="128" height="150" rx="44" fill="{body}" stroke="#f6efe6" stroke-width="4"/>
        <rect x="30" y="40" width="12" height="100" rx="6" fill="#fff" opacity="0.35"/>
        <path d="M80 -6 L46 -28 L46 14 Z M80 -6 L114 -28 L114 14 Z" fill="{bow}"/><circle cx="80" cy="-6" r="9" fill="{bow}"/>
        <ellipse cx="60" cy="72" rx="13" ry="15" fill="#fff"/><circle cx="57" cy="76" r="6" fill="#141018"/>
        <ellipse cx="100" cy="72" rx="13" ry="15" fill="#fff"/><circle cx="97" cy="76" r="6" fill="#141018"/>
        <path d="M46 58 L40 50 M54 55 L50 46 M62 55 L62 45 M86 55 L84 46 M94 55 L94 45 M102 56 L108 48" stroke="#141018" stroke-width="3" stroke-linecap="round"/>
        <circle cx="44" cy="100" r="9" fill="#ff7aa8" opacity="0.7"/><circle cx="116" cy="100" r="9" fill="#ff7aa8" opacity="0.7"/>
        <path d="M66 108 Q80 122 94 108 Q80 114 66 108 Z" fill="#d81b4a"/>
      </g>"""


HEART = '<path d="M0 6 C0 -2 10 -4 12 4 C14 -4 24 -2 24 6 C24 14 12 20 12 24 C12 20 0 14 0 6 Z" fill="#ff4f86"/>'

rng = random.Random(42)
stars = "".join(f'<circle cx="{rng.randint(20, 1060)}" cy="{rng.randint(60, 1000)}" r="{rng.choice([1.5, 2, 2.5, 3])}" fill="#fff" opacity="{round(rng.uniform(0.3, 0.9), 2)}"/>' for _ in range(90))

RIDERS = [  # id, x, y (feet line), scale, body, bow, approach start offset
    ("ch-c1", 560, 1430, 1.0, "#ff6fae", "#ff2d7a", 160),
    ("ch-c2", 820, 1330, 0.8, "#b48cff", "#7b4dff", 200),
    ("ch-c3", 700, 1640, 1.05, "#ff5a5a", "#ffd25e", 240),
]

riders_svg = ""
for pid, x, y, sc, body, bow, _ in RIDERS:
    hearts = "".join(f'<g id="{pid}-h{k}" transform="translate({170 + k * 40} {-150 - k * 10})">{HEART}</g>' for k in range(3))
    riders_svg += f"""
    <g id="{pid}" transform="translate({x} {y - 360 * sc}) scale({sc})">
      <g id="{pid}-run"><g id="{pid}-bob">
        {camel(pid, "#b98c52", "#5b2a86" if pid == "ch-c2" else "#1f6f5c")}
        <g transform="translate(142 -80)">{lady(pid, body, bow)}</g>
        {hearts}
      </g></g>
    </g>"""

dom_rider = f"""
    <g id="ch-dom" transform="translate(40 {1460 - 360 * 1.35}) scale(1.35)">
      <g id="ch-dom-run"><g id="ch-dom-bob">
        {camel("ch-dc")}
        {dom_svg}
      </g></g>
    </g>"""

tw = []
add = tw.append
DUR = D
gallop = int(DUR / 0.18)
# background scroll (dunes move right -> riders run left)
add(f'tl.fromTo("#ch-dunes-far", {{ x: -540 }}, {{ x: 0, duration: {DUR}, ease: "none" }}, 0);')
add(f'tl.fromTo("#ch-dunes-near", {{ x: -1080 }}, {{ x: 0, duration: {DUR}, ease: "none" }}, 0);')
add(f'tl.fromTo("#ch-moon", {{ scale: 1 }}, {{ scale: 1.08, duration: {DUR}, ease: "sine.inOut" }}, 0);')
# gallops
for pid in ["ch-dc"] + [r[0] for r in RIDERS]:
    for k, x in enumerate([128, 168, 268, 308]):
        a, b = (-24, 24) if k % 2 == 0 else (24, -24)
        add(f'tl.fromTo("#{pid}-leg{k}", {{ rotation: {a}, svgOrigin: "{x} 214" }}, {{ rotation: {b}, svgOrigin: "{x} 214", duration: 0.18, ease: "sine.inOut", repeat: {gallop}, yoyo: true }}, 0);')
for pid, *_ in [("ch-dom",)] + [(r[0],) for r in RIDERS]:
    add(f'tl.fromTo("#{pid}-bob", {{ y: 0 }}, {{ y: -16, duration: 0.18, ease: "sine.inOut", repeat: {gallop}, yoyo: true }}, 0);')
# chasers close in, then everyone bolts off to the left at the end
for pid, x, y, sc, body, bow, off in RIDERS:
    add(f'tl.fromTo("#{pid}-run", {{ x: {off} }}, {{ x: 0, duration: 5.2, ease: "power1.out" }}, 0);')
    add(f'tl.to("#{pid}-run", {{ x: -1300, duration: 1.1, ease: "power2.in" }}, {round(DUR - 1.05, 2)});')
    for k in range(3):
        add(f'tl.fromTo("#{pid}-h{k}", {{ y: 0, opacity: 0, scale: 0.4 }}, {{ y: -120, opacity: 1, scale: 1.3, duration: 1.2, ease: "sine.out", repeat: {int(DUR / 1.2) - 1} }}, {round(0.2 + k * 0.4, 2)});')
# Dom: scared look back, bounce on "Socorro", turns to the ladies on "Calma, meninas", then bolts
add('tl.set("#ch-dom-run", { x: 0 }, 0);')
add('tl.fromTo(".chd-pupil", { x: 9, y: -2 }, { x: 9, y: -2, duration: 0.01 }, 0);')
add(f'tl.fromTo("#chd-mouth", {{ scaleY: 0.14, svgOrigin: "200 322" }}, {{ keyframes: [{mouth_kf}], svgOrigin: "200 322", ease: "none" }}, 0);')
add('tl.fromTo("#chd-armR", { rotation: -150, svgOrigin: "322 360" }, { rotation: -110, svgOrigin: "322 360", duration: 0.2, ease: "sine.inOut", repeat: 25, yoyo: true }, 0);')
add('tl.fromTo("#chd-armL", { rotation: 140, svgOrigin: "78 360" }, { rotation: 100, svgOrigin: "78 360", duration: 0.22, ease: "sine.inOut", repeat: 23, yoyo: true }, 0);')
add('tl.fromTo(".chd-brow", { y: -10 }, { y: -10, duration: 0.01 }, 0);')
add('tl.to("#ch-title", { scale: 1.12, duration: 0.12, ease: "power2.out", repeat: 7, yoyo: true }, 1.12);')
add('tl.to("#ch-dom-run", { x: 60, duration: 0.5, ease: "power2.out" }, 5.36);')
add('tl.to(".chd-pupil", { x: 6, y: 0, duration: 0.2 }, 5.36);')
add('tl.to("#ch-dom-run", { x: -1100, duration: 0.9, ease: "power3.in" }, %s);' % round(DUR - 1.2, 2))
add(f'tl.fromTo("#ch-flash", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.18, ease: "power2.in" }}, {round(DUR - 0.22, 2)});')

# on-screen text timed to the line (the main captions start after this scene)
LINES = [("SOCORRO!", 1.12, 1.95, "ch-l0"),
         ("ELAS SENTIRAM MEU CHEIRO DO OUTRO LADO DO DESERTO!", 2.0, 4.5, "ch-l1"),
         ("CALMA, MENINAS…", 5.36, 6.6, "ch-l2"),
         ("É SÓ O PERFUME!", 6.64, DUR - 0.25, "ch-l3")]
lines_html = ""
for text, a, b, lid in LINES:
    lines_html += f'      <div id="{lid}" class="clip ch-cap" data-start="{a}" data-duration="{round(b - a, 2)}"><div id="{lid}-in" class="ch-cap-in">{text}</div></div>\n'
    add(f'tl.fromTo("#{lid}-in", {{ scale: 0.8, y: 14 }}, {{ scale: 1, y: 0, duration: 0.18, ease: "back.out(2.5)" }}, {a});')

scene = f"""<template>
    <style>
      #root {{ position: absolute; inset: 0; overflow: hidden; }}
      #ch-sky {{ position: absolute; inset: 0; background: linear-gradient(180deg, #07061a 0%, #1b1238 55%, #4a2a3a 72%, #7a4a2e 100%); }}
      #ch-art {{ position: absolute; inset: 0; }}
      #ch-title {{ position: absolute; left: 120px; top: 330px; width: 740px; text-align: center; font-family: "Inter"; font-weight: 900;
        font-size: 118px; line-height: 1; color: #ffd25e; -webkit-text-stroke: 12px #07060d; paint-order: stroke fill; }}
      .ch-cap {{ position: absolute; left: 120px; top: 1120px; width: 660px; height: 120px; display: flex; align-items: flex-end; justify-content: center; }}
      .ch-cap-in {{ text-align: center; font-family: "Inter"; font-weight: 900; font-size: 50px; line-height: 1.12; color: #fff;
        -webkit-text-stroke: 10px #07060d; paint-order: stroke fill; transform-origin: 50% 100%; }}
      #ch-flash {{ position: absolute; inset: 0; background: #fff6e0; }}
      [id^="chd-hold"], [id^="chd-note"] {{ display: none; }}
    </style>
    <div id="root" data-composition-id="chase" data-width="1080" data-height="1920">
      <div id="ch-sky-clip" class="clip" data-start="0" data-duration="{DUR}" data-layout-ignore><div id="ch-sky"></div></div>
      <div id="ch-art-clip" class="clip" data-start="0" data-duration="{DUR}" data-layout-ignore data-layout-allow-overflow>
        <svg id="ch-art" viewBox="0 0 1080 1920" width="1080" height="1920">
          {stars}
          <g id="ch-moon"><circle cx="780" cy="640" r="150" fill="#f6e7c1" opacity="0.12"/><circle cx="780" cy="640" r="92" fill="#f6e7c1"/><circle cx="750" cy="620" r="14" fill="#e6d3a4"/><circle cx="805" cy="665" r="10" fill="#e6d3a4"/></g>
          <g id="ch-dunes-far"><path d="M-1080 1180 Q-810 1080 -540 1180 T0 1180 T540 1180 T1080 1180 T1620 1180 T2160 1180 L2160 1920 L-1080 1920 Z" fill="#5a3a2a"/></g>
          <g id="ch-dunes-near"><path d="M-1080 1330 Q-720 1240 -360 1330 T360 1330 T1080 1330 T1800 1330 T2520 1330 T3240 1330 L3240 1920 L-1080 1920 Z" fill="#8a5a34"/>
            <path d="M-1080 1560 Q-680 1480 -280 1560 T520 1560 T1320 1560 T2120 1560 T2920 1560 L2920 1920 L-1080 1920 Z" fill="#a86f3e"/></g>
          {riders_svg}
          {dom_rider}
        </svg>
      </div>
      <div id="ch-title-clip" class="clip" data-start="0" data-duration="{round(DUR - 0.3, 2)}">
        <div id="ch-title">SOCORRO!</div>
      </div>
{lines_html}      <div id="ch-flash-clip" class="clip" data-start="{round(DUR - 0.25, 2)}" data-duration="0.25" data-layout-ignore data-layout-allow-occlusion><div id="ch-flash"></div></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join("      " + t for t in tw).lstrip()}
      window.__timelines["chase"] = tl;
    </script>
  </template>
"""
(comp / "chase.html").write_text(scene)

# ---------------------------------------------------------------- shift the rest of the film by D
idx = (proj / "index.html").read_text()
if 'id="chase"' in idx:
    raise SystemExit("index already has the chase scene: regenerate the base project first")


def shift_host(m):
    return f'{m.group(1)}data-start="{round(float(m.group(2)) + D, 2)}"'


idx = re.sub(r'(data-composition-src="compositions/[a-z0-9]+\.html"\s+)data-start="([0-9.]+)"', shift_host, idx)
idx = re.sub(r'(<audio id="narracao"[^>]*?)data-start="([0-9.]+)"',
             lambda m: f'{m.group(1)}data-start="{round(float(m.group(2)) + D, 2)}"', idx)
total = float(re.search(r'data-composition-id="main" data-start="0" data-duration="([0-9.]+)"', idx).group(1))
new_total = round(total + D, 2)
idx = idx.replace(f'data-composition-id="main" data-start="0" data-duration="{total}"',
                  f'data-composition-id="main" data-start="0" data-duration="{new_total}"')
idx = re.sub(r'(<audio id="musica"[^>]*?data-duration=")[0-9.]+(")', rf'\g<1>{new_total}\2', idx)
# dom overlay & captions keep their full length
for host in ("dom", "captions"):
    idx = re.sub(rf'(<div id="{host}"[^>]*?data-duration=")[0-9.]+(")', rf'\g<1>{total}\2', idx, flags=re.S)
mount = f'''      <audio id="gag" class="clip" src="assets/{gag.name}" data-start="0" data-duration="{round(D - 0.3, 2)}" data-track-index="6" data-volume="1"></audio>
      <div id="chase" data-composition-id="chase" data-composition-src="compositions/chase.html"
        data-start="0" data-duration="{D}" data-track-index="1" data-track-kind="graphics"
        data-width="1080" data-height="1920"></div>
'''
idx = idx.replace('      <div id="bg"></div>\n', '      <div id="bg"></div>\n' + mount, 1)
(proj / "index.html").write_text(idx)
print("chase", D, "s; new total", new_total)
