"""Prepend the jet-ski hook scene to a generated Dom Frasco project.

usage: gen_jetski.py <project> <gag.mp3> <scene_seconds>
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

dom_html = (comp / "dom.html").read_text()
dom_svg = re.search(r'<svg id="dom-svg".*?</svg>', dom_html, re.S).group(0)
dom_svg = dom_svg.replace('id="dom-', 'id="chd-').replace('class="dom-', 'class="chd-').replace(
    "url(#dom-kef)", "url(#chd-kef)").replace('class="chd-brow chd-browR"', 'class="chd-brow"')
dom_svg = dom_svg.replace('<svg id="chd-svg" viewBox="0 0 400 620" width="230" height="357">',
                          '<svg id="chd-svg" viewBox="0 0 400 620" width="160" height="248" x="96" y="-150">')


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
rng = random.Random(7)

# ---------------------------------------------------------------- jet ski with Dom + passenger
spray = "".join(f'<circle id="js-sp{k}" cx="470" cy="160" r="{rng.choice([6, 8, 10, 12])}" fill="#ffffff" opacity="0"/>' for k in range(14))
jetski = f"""
    <g id="js-ride" transform="translate(20 1010) scale(1.42)">
      <g id="js-bob">
        <path d="M480 172 Q620 150 760 176 Q620 196 480 184 Z" fill="#e6f7ff" opacity="0.7"/>
        {spray}
        <g transform="translate(262 -62) scale(0.85)">{lady("js-pas", "#ff6fae", "#ff2d7a")}</g>
        {dom_svg}
        <path d="M10 150 Q0 118 40 110 L400 110 Q470 116 482 160 Q300 192 60 184 Z" fill="#ff5a3c" stroke="#ffffff" stroke-width="4"/>
        <path d="M60 150 L440 150" stroke="#ffffff" stroke-width="8"/>
        <path d="M50 168 L430 168" stroke="#ffd25e" stroke-width="5"/>
        <rect x="150" y="84" width="240" height="30" rx="14" fill="#222831"/>
        <path d="M60 110 L108 66 L132 110 Z" fill="#9fe3ff" opacity="0.75"/>
        <path d="M118 112 L96 58 M84 60 L118 50" stroke="#333" stroke-width="9" stroke-linecap="round"/>
      </g>
    </g>"""

SWIMMERS = [  # id, x, y (waterline), scale, body, bow, ring
    ("js-s1", 650, 1430, 0.62, "#b48cff", "#7b4dff", False),
    ("js-s2", 860, 1360, 0.52, "#ff5a5a", "#ffd25e", True),
    ("js-s3", 760, 1560, 0.7, "#ffb04f", "#ff6a00", False),
]
swim_svg = ""
for pid, x, y, sc, body, bow, ring in SWIMMERS:
    hearts = "".join(f'<g id="{pid}-h{k}" transform="translate({40 + k * 40} {-90 - k * 10})">{HEART}</g>' for k in range(2))
    ring_svg = '<ellipse cx="80" cy="150" rx="96" ry="30" fill="none" stroke="#ff4f86" stroke-width="22"/><path d="M8 140 L24 160 M152 140 L136 160" stroke="#fff" stroke-width="10"/>' if ring else ""
    swim_svg += f"""
    <g id="{pid}" transform="translate({x} {y - 150 * sc}) scale({sc})">
      <g id="{pid}-move"><g id="{pid}-bob">
        <g id="{pid}-armL"><path d="M10 120 Q-40 60 -20 10" stroke="#f6efe6" stroke-width="12" fill="none" stroke-linecap="round"/></g>
        <g id="{pid}-armR"><path d="M150 120 Q200 60 180 10" stroke="#f6efe6" stroke-width="12" fill="none" stroke-linecap="round"/></g>
        <clipPath id="{pid}-clip"><rect x="-120" y="-260" width="400" height="408"/></clipPath>
        <g clip-path="url(#{pid}-clip)">{lady(pid, body, bow)}</g>
        {ring_svg}
        <ellipse cx="80" cy="150" rx="120" ry="12" fill="#e6f7ff" opacity="0.85"/>
        <path d="M-40 150 Q0 136 40 150 T120 150 T200 150" stroke="#ffffff" stroke-width="5" fill="none"/>
        {hearts}
      </g></g>
    </g>"""

clouds = "".join(f'<g id="js-cl{k}"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{int(rx * .38)}" fill="#ffffff" opacity="0.9"/><ellipse cx="{cx - rx * .4}" cy="{cy + 8}" rx="{int(rx * .6)}" ry="{int(rx * .3)}" fill="#ffffff" opacity="0.9"/></g>'
                 for k, (cx, cy, rx) in enumerate([(220, 560, 110), (640, 760, 80), (980, 520, 95)]))
rays = "".join(f'<rect x="-6" y="-210" width="12" height="60" rx="6" fill="#ffd54f" transform="rotate({k * 30})"/>' for k in range(12))

tw = []
add = tw.append
bounce = int(D / 0.22)
add(f'tl.fromTo("#js-waves-far", {{ x: -540 }}, {{ x: 0, duration: {D}, ease: "none" }}, 0);')
add(f'tl.fromTo("#js-waves-mid", {{ x: -1080 }}, {{ x: 0, duration: {D}, ease: "none" }}, 0);')
add(f'tl.fromTo("#js-waves-near", {{ x: -1620 }}, {{ x: 0, duration: {D}, ease: "none" }}, 0);')
add(f'tl.fromTo("#js-rays", {{ rotation: 0, svgOrigin: "0 0" }}, {{ rotation: 60, svgOrigin: "0 0", duration: {D}, ease: "none" }}, 0);')
for k in range(3):
    add(f'tl.fromTo("#js-cl{k}", {{ x: 0 }}, {{ x: {120 + k * 40}, duration: {D}, ease: "none" }}, 0);')
add(f'tl.fromTo("#js-bob", {{ y: 0, rotation: -2, svgOrigin: "240 170" }}, {{ y: -14, rotation: 2, svgOrigin: "240 170", duration: 0.22, ease: "sine.inOut", repeat: {bounce}, yoyo: true }}, 0);')
for k in range(14):
    d = round(0.5 + rng.random() * 0.4, 2)
    start = round(rng.random() * 0.6, 2)
    reps = int((D - start) / d) - 1
    dx, dy = rng.randint(60, 220), rng.randint(-160, -60)
    add(f'tl.fromTo("#js-sp{k}", {{ x: 0, y: 0, opacity: 0.95, scale: 0.6 }}, {{ x: {dx}, y: {dy}, opacity: 0, scale: 1.4, duration: {d}, ease: "power1.out", repeat: {reps} }}, {start});')
for pid, *_ in SWIMMERS:
    add(f'tl.fromTo("#{pid}-bob", {{ y: 0 }}, {{ y: -12, duration: 0.4, ease: "sine.inOut", repeat: {int(D / 0.4)}, yoyo: true }}, 0);')
    add(f'tl.fromTo("#{pid}-armL", {{ rotation: -40, svgOrigin: "10 120" }}, {{ rotation: 60, svgOrigin: "10 120", duration: 0.35, ease: "sine.inOut", repeat: {int(D / 0.35)}, yoyo: true }}, 0);')
    add(f'tl.fromTo("#{pid}-armR", {{ rotation: 40, svgOrigin: "150 120" }}, {{ rotation: -60, svgOrigin: "150 120", duration: 0.35, ease: "sine.inOut", repeat: {int(D / 0.35)}, yoyo: true }}, 0.17);')
    add(f'tl.fromTo("#{pid}-move", {{ x: -60 }}, {{ x: 40, duration: 6.0, ease: "sine.inOut" }}, 0);')
    add(f'tl.to("#{pid}-move", {{ x: 420, duration: 1.6, ease: "power2.in" }}, 7.6);')
    for k in range(2):
        add(f'tl.fromTo("#{pid}-h{k}", {{ y: 0, opacity: 0, scale: 0.4 }}, {{ y: -110, opacity: 1, scale: 1.3, duration: 1.1, ease: "sine.out", repeat: {int(D / 1.1) - 1} }}, {round(0.3 + k * 0.5, 2)});')
# Dom: celebrates, looks back on "Segura firme", points back at the swimmers, then the jet ski zooms off
add(f'tl.fromTo("#chd-mouth", {{ scaleY: 0.14, svgOrigin: "200 322" }}, {{ keyframes: [{mouth_kf}], svgOrigin: "200 322", ease: "none" }}, 0);')
add('tl.fromTo("#chd-armR", { rotation: -150, svgOrigin: "322 360" }, { rotation: -115, svgOrigin: "322 360", duration: 0.2, ease: "sine.inOut", repeat: 13, yoyo: true }, 0);')
add('tl.fromTo("#chd-armL", { rotation: 30, svgOrigin: "78 360" }, { rotation: 30, svgOrigin: "78 360", duration: 0.01 }, 0);')
add('tl.fromTo(".chd-pupil", { x: -6, y: 0 }, { x: -6, y: 0, duration: 0.01 }, 0);')
add('tl.to(".chd-pupil", { x: 9, y: -2, duration: 0.2, ease: "power2.out" }, 3.1);')
add('tl.to("#chd-armR", { rotation: -60, svgOrigin: "322 360", duration: 0.3, ease: "back.out(2)" }, 5.4);')
add('tl.to("#chd-armR", { rotation: -150, svgOrigin: "322 360", duration: 0.3, ease: "power2.out" }, 8.4);')
add('tl.fromTo("#js-pas-lady", { rotation: 0, svgOrigin: "80 172" }, { rotation: -8, svgOrigin: "80 172", duration: 0.3, ease: "sine.inOut", repeat: %d, yoyo: true }, 0);' % int(D / 0.3))
add('tl.to("#js-title", { scale: 1.12, duration: 0.12, ease: "power2.out", repeat: 7, yoyo: true }, 0.38);')
add(f'tl.fromTo("#js-ride", {{ x: 0 }}, {{ x: 30, duration: 7.0, ease: "sine.inOut" }}, 0);')
add(f'tl.to("#js-ride", {{ x: -1200, duration: 0.9, ease: "power3.in" }}, {round(D - 1.1, 2)});')
add(f'tl.fromTo("#js-flash", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.18, ease: "power2.in" }}, {round(D - 0.22, 2)});')

LINES = [("UHUUUL! O VERÃO CHEGOU!", 0.38, 3.05, "js-l0"),
         ("SEGURA FIRME AÍ ATRÁS…", 3.12, 4.84, "js-l1"),
         ("E VOCÊS, MENINAS, NADEM MAIS RÁPIDO…", 4.84, 7.44, "js-l2"),
         ("QUE O JETSKI SÓ TEM DOIS LUGARES!", 7.44, D - 0.25, "js-l3")]
lines_html = ""
for text, a, b, lid in LINES:
    lines_html += f'      <div id="{lid}" class="clip js-cap" data-start="{a}" data-duration="{round(b - a, 2)}"><div id="{lid}-in" class="js-cap-in">{text}</div></div>\n'
    add(f'tl.fromTo("#{lid}-in", {{ scale: 0.8, y: 14 }}, {{ scale: 1, y: 0, duration: 0.18, ease: "back.out(2.5)" }}, {a});')

scene = f"""<template>
    <style>
      #root {{ position: absolute; inset: 0; overflow: hidden; }}
      #js-sky {{ position: absolute; inset: 0; background: linear-gradient(180deg, #1e9be0 0%, #67c6f2 45%, #bfe9fb 62%, #0b7fc2 62.5%, #01579b 100%); }}
      #js-art {{ position: absolute; inset: 0; }}
      #js-title {{ position: absolute; left: 120px; top: 330px; width: 740px; text-align: center; font-family: "Inter"; font-weight: 900;
        font-size: 118px; line-height: 1; color: #ffd25e; -webkit-text-stroke: 12px #07060d; paint-order: stroke fill; }}
      .js-cap {{ position: absolute; left: 120px; top: 1120px; width: 660px; height: 120px; display: flex; align-items: flex-end; justify-content: center; }}
      .js-cap-in {{ text-align: center; font-family: "Inter"; font-weight: 900; font-size: 50px; line-height: 1.12; color: #fff;
        -webkit-text-stroke: 10px #07060d; paint-order: stroke fill; transform-origin: 50% 100%; }}
      #js-flash {{ position: absolute; inset: 0; background: #ffffff; }}
      [id^="chd-hold"], [id^="chd-note"] {{ display: none; }}
    </style>
    <div id="root" data-composition-id="chase" data-width="1080" data-height="1920">
      <div id="js-sky-clip" class="clip" data-start="0" data-duration="{D}" data-layout-ignore><div id="js-sky"></div></div>
      <div id="js-art-clip" class="clip" data-start="0" data-duration="{D}" data-layout-ignore data-layout-allow-overflow>
        <svg id="js-art" viewBox="0 0 1080 1920" width="1080" height="1920">
          <g transform="translate(860 640)"><g id="js-rays">{rays}</g><circle r="120" fill="#ffd54f"/><circle r="150" fill="#ffd54f" opacity="0.25"/></g>
          {clouds}
          <g id="js-waves-far"><path d="M-540 1200 Q-405 1170 -270 1200 T0 1200 T270 1200 T540 1200 T810 1200 T1080 1200 T1350 1200 T1620 1200 L1620 1920 L-540 1920 Z" fill="#0a8fd6"/></g>
          <g id="js-waves-mid"><path d="M-1080 1320 Q-900 1280 -720 1320 T-360 1320 T0 1320 T360 1320 T720 1320 T1080 1320 T1440 1320 T1800 1320 T2160 1320 T2520 1320 T2880 1320 L2880 1920 L-1080 1920 Z" fill="#0a7cc0"/>
            <path d="M-1080 1320 Q-900 1280 -720 1320 T-360 1320 T0 1320 T360 1320 T720 1320 T1080 1320 T1440 1320 T1800 1320 T2160 1320 T2520 1320 T2880 1320" stroke="#bfe9fb" stroke-width="6" fill="none"/></g>
          {swim_svg}
          {jetski}
          <g id="js-waves-near"><path d="M-1620 1660 Q-1395 1610 -1170 1660 T-720 1660 T-270 1660 T180 1660 T630 1660 T1080 1660 T1530 1660 T1980 1660 T2430 1660 T2880 1660 T3330 1660 T3780 1660 L3780 1920 L-1620 1920 Z" fill="#06609e"/>
            <path d="M-1620 1660 Q-1395 1610 -1170 1660 T-720 1660 T-270 1660 T180 1660 T630 1660 T1080 1660 T1530 1660 T1980 1660 T2430 1660 T2880 1660 T3330 1660 T3780 1660" stroke="#e6f7ff" stroke-width="8" fill="none"/></g>
        </svg>
      </div>
      <div id="js-title-clip" class="clip" data-start="0" data-duration="{round(D - 0.3, 2)}">
        <div id="js-title">UHUUUL!</div>
      </div>
{lines_html}      <div id="js-flash-clip" class="clip" data-start="{round(D - 0.25, 2)}" data-duration="0.25" data-layout-ignore data-layout-allow-occlusion><div id="js-flash"></div></div>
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
    raise SystemExit("index already has the opening scene: regenerate the base project first")
idx = re.sub(r'(data-composition-src="compositions/[a-z0-9]+\.html"\s+)data-start="([0-9.]+)"',
             lambda m: f'{m.group(1)}data-start="{round(float(m.group(2)) + D, 2)}"', idx)
idx = re.sub(r'(<audio id="narracao"[^>]*?)data-start="([0-9.]+)"',
             lambda m: f'{m.group(1)}data-start="{round(float(m.group(2)) + D, 2)}"', idx)
total = float(re.search(r'data-composition-id="main" data-start="0" data-duration="([0-9.]+)"', idx).group(1))
new_total = round(total + D, 2)
idx = idx.replace(f'data-composition-id="main" data-start="0" data-duration="{total}"',
                  f'data-composition-id="main" data-start="0" data-duration="{new_total}"')
idx = re.sub(r'(<audio id="musica"[^>]*?data-duration=")[0-9.]+(")', rf'\g<1>{new_total}\2', idx)
for host in ("dom", "captions"):
    idx = re.sub(rf'(<div id="{host}"[^>]*?data-duration=")[0-9.]+(")', rf'\g<1>{total}\2', idx, flags=re.S)
gag_len = len(pcm) / SR
mount = f'''      <audio id="gag" class="clip" src="assets/{gag.name}" data-start="0" data-duration="{round(min(D - 0.3, gag_len - 0.01), 2)}" data-track-index="6" data-volume="1"></audio>
      <div id="chase" data-composition-id="chase" data-composition-src="compositions/chase.html"
        data-start="0" data-duration="{D}" data-track-index="1" data-track-kind="graphics"
        data-width="1080" data-height="1920"></div>
'''
idx = idx.replace('      <div id="bg"></div>\n', '      <div id="bg"></div>\n' + mount, 1)
(proj / "index.html").write_text(idx)
print("jetski", D, "s; new total", new_total)
