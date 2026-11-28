"""Generate the ~87 s vertical video: Dom Frasco, five night perfumes, jokes and dance breaks."""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from env_verao import ENV, IDEAL  # noqa: E402

proj = Path(sys.argv[1])
A = json.load(open(sys.argv[2]))
comp = proj / "compositions"
comp.mkdir(exist_ok=True)

W, H = 1080, 1920
SEG = {s["label"]: s for s in A["segments"]}
LEAD = A["lead"]
AUDIO_END = round(A["duration"] + LEAD, 2)
TOTAL = round(AUDIO_END + 2.6, 2)


def V(label, src_t):
    """Source-file time of a word -> video time."""
    s = SEG[label]
    return round(s["start"] + LEAD + (src_t - s["a"]), 2)


def seg_end(label):
    s = SEG[label]
    return round(s["start"] + LEAD + (s["b"] - s["a"]), 2)


# ----------------------------------------------------------------- content
PERFUMES = [
    dict(id="p1", seg="p1", num="01", brand="GIORGIO ARMANI", name="Acqua di Giò", tag="Masculino",
         bg="#04161f", glow="#1f8fb3", accent="#7fd6f0", liquid="#5fc4e6",
         intro=10.747, notes=[("Notas marinhas", 13.52), ("Bergamota", 14.4), ("Alecrim", 15.12)],
         adjs=[("Fresco", 15.92), ("elegante", 16.48)], wow=16.48,
         joke=("Cheira a mar…", 17.493), punch=("sem a areia grudando no pé!", 18.24), laugh=(19.76, 20.36)),
    dict(id="p2", seg="p2", num="02", brand="DOLCE & GABBANA", name="Light Blue Pour Homme", tag="Masculino",
         bg="#06122a", glow="#2a6fd6", accent="#9cc8ff", liquid="#6fa8f0",
         intro=0.08, notes=[("Toranja", 3.76), ("Zimbro", 4.56), ("Alecrim", 5.04)],
         adjs=[("Leve", 5.84), ("solar", 6.48)], wow=6.48,
         joke=("É um verão na Itália…", 7.28), punch=("sem pagar a passagem!", 8.72), laugh=(10.08, 10.6)),
    dict(id="p3", seg="p3", num="03", brand="DAVIDOFF", name="Cool Water", tag="Masculino",
         bg="#031a1d", glow="#1aa39a", accent="#8ff0e2", liquid="#34c3b5",
         intro=0.206, notes=[("Menta", 3.0), ("Lavanda", 3.52), ("Notas marinhas", 4.32)],
         adjs=[("Clássico refrescante", 5.48)], wow=6.32,
         joke=("Seu avô usava, seu pai usava…", 7.493), punch=("e agora chegou a sua vez!", 9.88), laugh=(11.48, 12.1)),
    dict(id="p4", seg="p4", num="04", brand="VERSACE", name="Versace Pour Homme", tag="Masculino",
         bg="#0b1020", glow="#3d5ad1", accent="#b9c6ff", liquid="#7d93f0",
         intro=40.72, notes=[("Limão", 43.573), ("Neroli", 43.92), ("Cedro", 44.64)],
         adjs=[("Clássico", 45.2), ("refrescante", 45.84)], wow=45.84,
         joke=("É tão fresco…", 47.04), punch=("que o ar-condicionado fica com ciúmes!", 47.973), laugh=(50.44, 50.73)),
    dict(id="p5", seg="p5", num="05", brand="AZZARO", name="Azzaro Chrome", tag="Masculino",
         bg="#0f1216", glow="#8aa0b4", accent="#d6e2ee", liquid="#b8c8d8",
         intro=0.069, notes=[("Limão", 2.72), ("Alecrim", 3.28), ("Almíscar", 4.12)],
         adjs=[("Limpo", 4.96), ("fresquinho", 5.36)], wow=5.36,
         joke=("Igual sorvete…", 6.307), punch=("só que não derrete!", 7.52), laugh=(8.68, 9.1)),
]
for p in PERFUMES:
    p["t_intro"] = V(p["seg"], p["intro"])

# scene windows: each perfume runs until the next one starts (dance break included)
INTRO_END = round(PERFUMES[0]["t_intro"] - 0.15, 2)
for k, p in enumerate(PERFUMES):
    p["start"] = INTRO_END if k == 0 else round(p["t_intro"] - 0.15, 2)
for k, p in enumerate(PERFUMES):
    nxt = PERFUMES[k + 1]["start"] if k + 1 < len(PERFUMES) else round(V("tip", 59.26) - 0.15, 2)
    p["end"] = nxt
    p["dance"] = (seg_end(p["seg"]), nxt)
TIP_START = PERFUMES[-1]["end"]
OUTRO_START = round(V("tip", 70.38) - 0.15, 2)
GAPS = [p["dance"] for p in PERFUMES[:-1]] + [(seg_end("p5"), TIP_START)]


def letters(text, cls):
    return " ".join(
        '<span style="display:inline-block;white-space:nowrap">'
        + "".join(f'<span class="{cls}">{c}</span>' for c in word) + "</span>"
        for word in text.split(" ")
    )


def dust(prefix, color, dur, seed, count=26):
    rng = random.Random(seed)
    dots, tweens = [], []
    for k in range(count):
        x, y = rng.randint(40, 1040), rng.randint(80, 1880)
        size = rng.choice([4, 5, 6, 8, 10])
        rise = rng.randint(120, 320)
        peak = round(rng.uniform(0.35, 0.9), 2)
        delay = round(rng.uniform(0, 0.8), 2)
        did = f"{prefix}-d{k}"
        dots.append(f'<div id="{did}" class="{prefix}-dot" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px"></div>')
        tweens.append(f'tl.fromTo("#{did}", {{ y: 0, opacity: 0 }}, {{ y: -{rise}, opacity: {peak}, duration: {round(dur - delay, 2)}, ease: "sine.out" }}, {delay});')
    css = f".{prefix}-dot {{ position: absolute; border-radius: 50%; background: {color}; box-shadow: 0 0 12px {color}; }}"
    return "\n        ".join(dots), css, tweens


def bubble_css(prefix, ink="#120c18"):
    return f"""
      #{prefix}-bubble {{
        position: absolute; left: 130px; top: 720px; width: 650px; padding: 34px 38px;
        background: #f6efe6; border-radius: 34px; transform-origin: 50% 0%;
      }}
      #{prefix}-tail {{
        position: absolute; left: 270px; top: -30px; width: 0; height: 0;
        border-left: 26px solid transparent; border-right: 26px solid transparent; border-bottom: 34px solid #f6efe6;
      }}
      #{prefix}-b1 {{ font-family: "Inter"; font-weight: 400; font-size: 40px; line-height: 1.25; color: {ink}; }}
      #{prefix}-b2 {{ margin-top: 12px; font-family: "Inter"; font-weight: 900; font-size: 50px; line-height: 1.15; color: {ink}; }}
"""


def bubble_html(prefix, dur, l1, l2, start):
    return f"""      <div id="{prefix}-bwrap" class="clip" data-start="{start}" data-duration="{round(dur - start, 2)}">
        <div id="{prefix}-bubble"><div id="{prefix}-tail"></div>
          <div id="{prefix}-b1">{l1}</div>
          <div id="{prefix}-b2">{l2}</div>
        </div>
      </div>"""


SCENE_HEAD = """<template>
    <style>
      #root {{ position: absolute; inset: 0; overflow: hidden; }}
      {css}
    </style>
    <div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920">
{html}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {js}
      window.__timelines["{sid}"] = tl;
    </script>
  </template>
"""


def perfume_scene(p, seed):
    i, s0 = p["id"], p["start"]
    dur = round(p["end"] - s0, 2)
    L = lambda label_t: round(V(p["seg"], label_t) - s0, 2)
    joke_t, punch_t = L(p["joke"][1]), L(p["punch"][1])
    dance_t = round(p["dance"][0] - s0, 2)
    notes_html = "\n".join(f'            <span id="{i}-n{k}" class="{i}-chip">{t}</span>' for k, (t, _) in enumerate(p["notes"], 1))
    adjs_html = "".join(f'<span id="{i}-a{k}" class="{i}-adj">{"&nbsp;· " if k > 1 else ""}{t}</span>' for k, (t, _) in enumerate(p["adjs"], 1))
    dots, dot_css, dot_tw = dust(i, p["accent"], dur, seed)
    tw = [f'tl.fromTo("#{i}-wipe-bar", {{ xPercent: -101 }}, {{ xPercent: 101, duration: 0.75, ease: "power3.inOut" }}, 0);',
          f'tl.set("#{i}-pulse", {{ scale: 1 }}, 0);',
          f'tl.fromTo("#{i}-glow", {{ scale: 0.5, opacity: 0 }}, {{ scale: 1, opacity: 0.3, duration: 1.0, ease: "power3.out" }}, 0.2);',
          f'tl.to("#{i}-glow", {{ scale: 1.2, duration: {round(dur - 1.2, 2)}, ease: "sine.inOut" }}, 1.2);',
          f'tl.fromTo("#{i}-ring", {{ rotation: -30, scale: 0.6, opacity: 0 }}, {{ rotation: 200, scale: 1.05, opacity: 0.7, duration: {dur}, ease: "none" }}, 0);',
          f'tl.fromTo("#{i}-ring2", {{ rotation: 20, scale: 0.8, opacity: 0 }}, {{ rotation: -160, scale: 1.1, opacity: 0.45, duration: {dur}, ease: "none" }}, 0);',
          f'tl.fromTo("#{i}-ghost", {{ y: 80, opacity: 0 }}, {{ y: -40, opacity: 0.09, duration: {dur}, ease: "none" }}, 0);']
    tw += dot_tw
    tw += [f'tl.fromTo("#{i}-num", {{ opacity: 0, y: -40, scale: 1.6 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power4.out" }}, 0.3);',
           f'tl.fromTo("#{i}-brand", {{ opacity: 0, y: 20 }}, {{ opacity: 0.85, y: 0, duration: 0.5, ease: "power3.out" }}, 0.5);',
           f'tl.fromTo(".{i}-ch", {{ opacity: 0, y: 90, rotation: 10 }}, {{ opacity: 1, y: 0, rotation: 0, duration: 0.6, ease: "back.out(1.8)", stagger: 0.035 }}, 0.6);',
           f'tl.fromTo("#{i}-tag", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.5)" }}, 1.2);',
           f'tl.fromTo("#{i}-ideal", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "back.out(2)" }}, 1.45);',
           f'tl.fromTo("#{i}-envsvg", {{ scale: 1.08, svgOrigin: "540 600" }}, {{ scale: 1, svgOrigin: "540 600", duration: 1.2, ease: "power2.out" }}, 0);']
    env_svg, env_tw = ENV[i](i, dur)
    tw += env_tw
    for k, (_, t) in enumerate(p["notes"], 1):
        lt = L(t)
        tw += [f'tl.fromTo("#{i}-n{k}", {{ opacity: 0, scale: 0.4, y: 30 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.45, ease: "back.out(2.2)" }}, {lt});',
               f'tl.to("#{i}-pulse", {{ scale: 1.14, duration: 0.15, ease: "power2.out" }}, {lt});',
               f'tl.to("#{i}-pulse", {{ scale: 1, duration: 0.3, ease: "power2.inOut" }}, {round(lt + 0.15, 2)});']
    for k, (_, t) in enumerate(p["adjs"], 1):
        tw.append(f'tl.fromTo("#{i}-a{k}", {{ opacity: 0, y: 30, scale: 1.3 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "power4.out" }}, {L(t)});')
    # the joke takes over the lower half
    tw += [f'tl.to("#{i}-inner", {{ opacity: 0, y: -40, duration: 0.3, ease: "power2.in" }}, {round(joke_t - 0.3, 2)});',
           f'tl.fromTo("#{i}-bubble", {{ opacity: 0, scale: 0.5, rotation: -4 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2)" }}, 0);',
           f'tl.fromTo("#{i}-b2", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(3)" }}, {round(punch_t - joke_t, 2)});',
           f'tl.to("#{i}-bubble", {{ opacity: 0, scale: 0.8, y: -30, duration: 0.3, ease: "power2.in" }}, {round(dance_t - joke_t, 2)});']
    # nested bubble clip has its own local clock: shift its tweens
    bubble_tw = [x for x in tw if '-bubble"' in x or '-b2"' in x]
    tw = [x for x in tw if x not in bubble_tw]
    tw += [x.replace(", 0);", f", {joke_t});") if x.endswith(", 0);") else
           x.rsplit(", ", 1)[0] + f", {round(float(x.rsplit(', ', 1)[1][:-2]) + joke_t, 2)});" for x in bubble_tw]
    tw.append(f'tl.to(["#{i}-pulse", "#{i}-rings"], {{ opacity: 0, scale: 1.3, duration: 0.4, ease: "power2.in" }}, {round(dur - 0.45, 2)});')

    css = f"""
      #{i}-bgfill {{ position: absolute; inset: 0; background: {p["bg"]}; }}
      #{i}-fx {{ position: absolute; inset: 0; }}
      #{i}-pulse {{ position: absolute; left: 540px; top: 470px; width: 0; height: 0; }}
      #{i}-glow {{ position: absolute; width: 1100px; height: 1100px; margin-left: -550px; margin-top: -550px; border-radius: 50%; background: radial-gradient(circle, {p["glow"]} 0%, rgba(0,0,0,0) 65%); }}
      #{i}-rings {{ position: absolute; left: 540px; top: 470px; width: 0; height: 0; }}
      #{i}-ring, #{i}-ring2 {{ position: absolute; border-radius: 50%; }}
      #{i}-ring {{ width: 440px; height: 440px; margin-left: -220px; margin-top: -220px; border: 2px solid {p["accent"]}; border-top-color: rgba(0,0,0,0); border-left-color: rgba(0,0,0,0); }}
      #{i}-ring2 {{ width: 560px; height: 560px; margin-left: -280px; margin-top: -280px; border: 1px dashed {p["accent"]}; border-bottom-color: rgba(0,0,0,0); }}
      #{i}-env {{ position: absolute; inset: 0; }}
      #{i}-shade {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(6,10,22,0) 0%, rgba(6,10,22,0) 27%, rgba(6,10,22,0.78) 34%, rgba(6,10,22,0.84) 62%, rgba(6,10,22,0.45) 76%, rgba(6,10,22,0.3) 100%); }}
      #{i}-tagrow {{ margin-top: 20px; display: flex; flex-wrap: wrap; align-items: center; gap: 12px; }}
      #{i}-ideal {{ display: inline-block; font-family: "Inter"; font-weight: 700; font-size: 28px; color: #f6efe6; border: 2px solid {p["accent"]}; padding: 6px 16px; border-radius: 999px; }}
      #{i}-ghost {{ display: none; position: absolute; right: -40px; bottom: 60px; font-family: "Playfair Display"; font-weight: 700; font-size: 520px; line-height: 1; color: {p["accent"]}; }}
      {dot_css}
      #{i}-content {{ position: absolute; left: 130px; top: 600px; width: 650px; }}
      #{i}-num {{ font-family: "Playfair Display"; font-weight: 400; font-size: 40px; line-height: 1; color: {p["accent"]}; transform-origin: left center; }}
      #{i}-brand {{ margin-top: 10px; font-family: "Inter"; font-weight: 700; font-size: 28px; letter-spacing: 0.2em; color: #f6efe6; }}
      #{i}-name {{ margin-top: 14px; font-family: "Playfair Display"; font-weight: 700; font-size: {84 if len(p["name"]) <= 14 else 70}px; line-height: 1.05; color: #f6efe6; }}
      .{i}-ch {{ display: inline-block; }}
      #{i}-tag {{ display: inline-block; margin-top: 0; font-family: "Inter"; font-weight: 700; font-size: 30px; color: {p["bg"]}; background: {p["accent"]}; padding: 8px 20px; border-radius: 6px; letter-spacing: 0.14em; text-transform: uppercase; transform-origin: left center; }}
      #{i}-notes {{ margin-top: 24px; display: flex; flex-wrap: wrap; gap: 14px; }}
      .{i}-chip {{ display: inline-block; font-family: "Inter"; font-weight: 400; font-size: 30px; color: #f6efe6; padding: 10px 20px; border: 1.5px solid {p["accent"]}; border-radius: 999px; background: rgba(255,255,255,0.04); }}
      #{i}-adjs {{ margin-top: 22px; font-family: "Playfair Display"; font-weight: 400; font-style: italic; font-size: 46px; color: {p["accent"]}; }}
      .{i}-adj {{ display: inline-block; transform-origin: left center; }}
      #{i}-wipe {{ position: absolute; inset: 0; overflow: hidden; }}
      #{i}-wipe-bar {{ position: absolute; inset: 0; background: {p["accent"]}; }}
      {bubble_css(i)}"""
    html = f"""      <div id="{i}-bgfill" class="clip" data-start="0" data-duration="{dur}" data-layout-ignore></div>
      <div id="{i}-env" class="clip" data-start="0" data-duration="{dur}" data-layout-ignore data-layout-allow-overflow>
        <svg id="{i}-envsvg" viewBox="0 0 1080 1920" width="1080" height="1920">{env_svg}</svg>
        <div id="{i}-shade"></div>
      </div>
      <div id="{i}-fx" class="clip" data-start="0" data-duration="{dur}" data-layout-ignore data-layout-allow-overflow>
        <div id="{i}-ghost">{p["num"]}</div>
        <div id="{i}-pulse"><div id="{i}-glow"></div></div>
        <div id="{i}-rings"><div id="{i}-ring"></div><div id="{i}-ring2"></div></div>
        {dots}
      </div>
      <div id="{i}-content" class="clip" data-start="0" data-duration="{joke_t}">
        <div id="{i}-inner">
          <div id="{i}-num">{p["num"]}</div>
          <div id="{i}-brand">{p["brand"]}</div>
          <div id="{i}-name">{letters(p["name"], f"{i}-ch")}</div>
          <div id="{i}-tagrow"><div id="{i}-tag">{p["tag"]}</div><div id="{i}-ideal">{IDEAL[i]}</div></div>
          <div id="{i}-notes">
{notes_html}
          </div>
          <div id="{i}-adjs">{adjs_html}</div>
        </div>
      </div>
{bubble_html(i, dur, p["joke"][0], p["punch"][0], joke_t)}
      <div id="{i}-wipe" class="clip" data-start="0" data-duration="0.8" data-layout-ignore data-layout-allow-occlusion>
        <div id="{i}-wipe-bar"></div>
      </div>"""
    return SCENE_HEAD.format(css=css, sid=i, html=html, js="\n      ".join(tw))


def intro_scene():
    dur = INTRO_END
    t_q = V("intro", 6.291)
    words = [("Vai", 6.291), ("curtir", 6.4), ("o", 6.64), ("verão?", 6.72)]
    words_html = " ".join(f'<span id="intro-w{k}" class="intro-w">{w}</span>' for k, (w, _) in enumerate(words))
    dots, dot_css, dot_tw = dust("intro", "#d9b26a", dur, 7, 30)
    tw = ['tl.fromTo("#intro-moon", { scale: 0.7, opacity: 0.6 }, { scale: 1.35, opacity: 1, duration: %s, ease: "sine.inOut" }, 0);' % dur]
    tw += dot_tw
    # phase 1: hello
    tw += ['tl.fromTo("#intro-hi", { scale: 1.12, opacity: 0.85 }, { scale: 1, opacity: 1, duration: 0.5, ease: "power4.out" }, 0);',
           f'tl.fromTo("#intro-me", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "back.out(2)" }}, {V("hello", 1.6)});',
           f'tl.fromTo("#intro-only", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.5)" }}, {V("hello", 3.44)});',
           f'tl.to("#intro-p1", {{ opacity: 0, y: -40, duration: 0.3, ease: "power2.in" }}, {round(t_q - 0.35, 2)});']
    # phase 2: the question
    for k, (_, t) in enumerate(words):
        tw.append(f'tl.fromTo("#intro-w{k}", {{ opacity: 0, y: 70, scale: 0.7 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(2)" }}, {round(V("intro", t) - t_q, 2)});')
    tw += [f'tl.fromTo("#intro-five", {{ opacity: 0, scale: 0.3, rotation: -90 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.6, ease: "back.out(1.6)" }}, {round(V("intro", 8.0) - t_q, 2)});',
           f'tl.fromTo("#intro-subtext", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }}, {round(V("intro", 7.36) - t_q, 2)});',
           f'tl.to("#intro-q-inner", {{ opacity: 0, scale: 1.1, duration: 0.35, ease: "power2.in" }}, {round(dur - t_q - 0.4, 2)});']
    q_tw = tw[-(len(words) + 3):]
    tw = tw[:-(len(words) + 3)]
    tw += [x.rsplit(", ", 1)[0] + f", {round(float(x.rsplit(', ', 1)[1][:-2]) + t_q, 2)});" for x in q_tw]
    css = f"""
      #intro-bgfill {{ position: absolute; inset: 0; background: #07060d; }}
      #intro-fx {{ position: absolute; inset: 0; }}
      #intro-moon-wrap {{ position: absolute; left: 540px; top: 470px; width: 0; height: 0; }}
      #intro-moon {{ position: absolute; width: 1000px; height: 1000px; margin-left: -500px; margin-top: -500px; border-radius: 50%; background: radial-gradient(circle, #4a2f7a 0%, rgba(7,6,13,0) 62%); }}
      {dot_css}
      #intro-p1, #intro-q {{ position: absolute; left: 130px; top: 690px; width: 650px; }}
      #intro-hi {{ font-family: "Playfair Display"; font-weight: 700; font-size: 112px; line-height: 1.02; color: #f6efe6; transform-origin: left center; }}
      #intro-me {{ margin-top: 30px; font-family: "Inter"; font-weight: 700; font-size: 44px; color: #d9b26a; }}
      #intro-only {{ display: inline-block; margin-top: 18px; font-family: "Playfair Display"; font-style: italic; font-size: 48px; color: #f6efe6; transform-origin: left center; }}
      #intro-qtext {{ font-family: "Playfair Display"; font-weight: 700; font-size: 112px; line-height: 1.05; color: #f6efe6; }}
      .intro-w {{ display: inline-block; }}
      #intro-sub {{ margin-top: 36px; display: flex; align-items: center; gap: 18px; }}
      #intro-five {{ display: inline-block; flex: none; font-family: "Inter"; font-weight: 900; font-size: 64px; color: #07060d; background: #d9b26a; width: 100px; height: 100px; line-height: 100px; text-align: center; border-radius: 50%; }}
      #intro-subtext {{ display: inline-block; font-family: "Inter"; font-weight: 400; font-size: 40px; color: #d9b26a; max-width: 520px; }}"""
    html = f"""      <div id="intro-bgfill" class="clip" data-start="0" data-duration="{dur}" data-layout-ignore></div>
      <div id="intro-fx" class="clip" data-start="0" data-duration="{dur}" data-layout-ignore data-layout-allow-overflow>
        <div id="intro-moon-wrap"><div id="intro-moon"></div></div>
        {dots}
      </div>
      <div id="intro-p1" class="clip" data-start="0" data-duration="{t_q}">
        <div id="intro-hi">E aí, gente bonita!</div>
        <div id="intro-me">O Dom Frasco tá de férias…</div>
        <div id="intro-only">mas não ia deixar vocês sem dica!</div>
      </div>
      <div id="intro-q" class="clip" data-start="{t_q}" data-duration="{round(dur - t_q, 2)}">
        <div id="intro-q-inner">
          <div id="intro-qtext">{words_html}</div>
          <div id="intro-sub"><span id="intro-five">5</span><span id="intro-subtext">perfumes que aguentam o calor</span></div>
        </div>
      </div>"""
    return SCENE_HEAD.format(css=css, sid="intro", html=html, js="\n      ".join(tw))


def tip_scene():
    s0, dur = TIP_START, round(OUTRO_START - TIP_START, 2)
    L = lambda t: round(V("tip", t) - s0, 2)
    t_cta = L(67.2)
    dots, dot_css, dot_tw = dust("tip", "#d9b26a", dur, 21, 26)
    names = ["Acqua di Giò", "Light Blue", "Cool Water", "Versace", "Chrome"]
    cols = ["#7fd6f0", "#9cc8ff", "#8ff0e2", "#b9c6ff", "#d6e2ee"]
    chips = "".join(f'<span id="tip-c{k}" class="tip-chip" style="border-color:{c};color:{c}">{n}</span>' for k, (n, c) in enumerate(zip(names, cols)))
    tw = ['tl.fromTo("#tip-wipe-bar", { xPercent: -101 }, { xPercent: 101, duration: 0.75, ease: "power3.inOut" }, 0);'] + dot_tw
    tw += [f'tl.fromTo("#tip-head", {{ opacity: 0, y: -30 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "back.out(2)" }}, 0.15);',
           f'tl.fromTo("#tip-s1", {{ opacity: 0, x: 40 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "power3.out" }}, {L(60.4)});',
           f'tl.fromTo("#tip-s2", {{ opacity: 0, x: 40 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "power3.out" }}, {L(61.04)});',
           f'tl.fromTo("#tip-no", {{ opacity: 0, scale: 1.8, rotation: -8 }}, {{ opacity: 1, scale: 1, rotation: -4, duration: 0.35, ease: "back.out(2.5)" }}, {L(62.8)});',
           f'tl.fromTo("#tip-bread", {{ opacity: 0, scale: 0.5 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2.2)" }}, {L(65.12)});',
           f'tl.to("#tip-a", {{ opacity: 0, y: -40, duration: 0.3, ease: "power2.in" }}, {round(t_cta - 0.3, 2)});']
    cta = [f'tl.fromTo("#tip-cta1", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }}, 0);',
           f'tl.fromTo("#tip-cta2", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2.2)" }}, {round(L(68.08) - t_cta, 2)});',
           f'tl.fromTo(".tip-chip", {{ opacity: 0, y: 30, scale: 0.6 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(2)", stagger: 0.08 }}, {round(L(68.2) - t_cta, 2)});']
    tw += [x.rsplit(", ", 1)[0] + f", {round(float(x.rsplit(', ', 1)[1][:-2]) + t_cta, 2)});" for x in cta]
    css = f"""
      #tip-bgfill {{ position: absolute; inset: 0; background: #0b0a10; }}
      #tip-fx {{ position: absolute; inset: 0; }}
      #tip-glow-wrap {{ position: absolute; left: 540px; top: 470px; width: 0; height: 0; }}
      #tip-glow {{ position: absolute; width: 1000px; height: 1000px; margin-left: -500px; margin-top: -500px; border-radius: 50%; background: radial-gradient(circle, #3b2a14 0%, rgba(7,6,13,0) 62%); }}
      {dot_css}
      #tip-a, #tip-b {{ position: absolute; left: 130px; top: 650px; width: 650px; }}
      #tip-head {{ display: inline-block; font-family: "Inter"; font-weight: 900; font-size: 34px; letter-spacing: 0.18em; color: #07060d; background: #d9b26a; padding: 10px 22px; border-radius: 8px; text-transform: uppercase; }}
      .tip-step {{ margin-top: 22px; font-family: "Playfair Display"; font-weight: 700; font-size: 58px; line-height: 1.05; color: #f6efe6; }}
      #tip-no {{ display: inline-block; margin-top: 30px; font-family: "Inter"; font-weight: 900; font-size: 56px; color: #ff6b6b; border: 4px solid #ff6b6b; padding: 6px 22px; border-radius: 10px; transform-origin: left center; }}
      #tip-bread {{ margin-top: 18px; font-family: "Playfair Display"; font-style: italic; font-size: 42px; line-height: 1.15; color: #d9b26a; transform-origin: left center; }}
      #tip-cta1 {{ font-family: "Inter"; font-weight: 700; font-size: 40px; color: #d9b26a; }}
      #tip-cta2 {{ margin-top: 14px; font-family: "Playfair Display"; font-weight: 700; font-size: 96px; line-height: 1.05; color: #f6efe6; transform-origin: left center; }}
      #tip-chips {{ margin-top: 30px; display: flex; flex-wrap: wrap; gap: 12px; }}
      .tip-chip {{ display: inline-block; font-family: "Inter"; font-weight: 700; font-size: 30px; padding: 10px 22px; border: 2px solid; border-radius: 999px; }}
      #tip-wipe {{ position: absolute; inset: 0; overflow: hidden; }}
      #tip-wipe-bar {{ position: absolute; inset: 0; background: #d9b26a; }}"""
    html = f"""      <div id="tip-bgfill" class="clip" data-start="0" data-duration="{dur}" data-layout-ignore></div>
      <div id="tip-fx" class="clip" data-start="0" data-duration="{dur}" data-layout-ignore data-layout-allow-overflow>
        <div id="tip-glow-wrap"><div id="tip-glow"></div></div>
        {dots}
      </div>
      <div id="tip-a" class="clip" data-start="0" data-duration="{t_cta}">
        <div id="tip-head">Dica de frasco</div>
        <div id="tip-s1" class="tip-step">No calor:</div>
        <div id="tip-s2" class="tip-step">pele hidratada</div>
        <div id="tip-no">NADA DE EXAGERO!</div>
        <div id="tip-bread">Perfume não é protetor solar!</div>
      </div>
      <div id="tip-b" class="clip" data-start="{t_cta}" data-duration="{round(dur - t_cta, 2)}">
        <div id="tip-cta1">Me conta nos comentários:</div>
        <div id="tip-cta2">Qual é o seu?</div>
        <div id="tip-chips">{chips}</div>
      </div>
      <div id="tip-wipe" class="clip" data-start="0" data-duration="0.8" data-layout-ignore data-layout-allow-occlusion>
        <div id="tip-wipe-bar"></div>
      </div>"""
    return SCENE_HEAD.format(css=css, sid="tip", html=html, js="\n      ".join(tw))


def outro_scene():
    s0, dur = OUTRO_START, round(TOTAL - OUTRO_START, 2)
    L = lambda t: round(V("tip", t) - s0, 2)
    t_joke = L(71.92)
    dots, dot_css, dot_tw = dust("outro", "#d9b26a", dur, 11, 30)
    tw = list(dot_tw)
    tw += [f'tl.fromTo(".outro-ch", {{ opacity: 0, y: 80, rotation: -8 }}, {{ opacity: 1, y: 0, rotation: 0, duration: 0.55, ease: "back.out(1.8)", stagger: 0.04 }}, 0.1);',
           f'tl.fromTo("#outro-glow", {{ scale: 0.6, opacity: 0 }}, {{ scale: 1.3, opacity: 0.9, duration: {dur}, ease: "sine.out" }}, 0);']
    b = [f'tl.fromTo("#outro-bubble", {{ opacity: 0, scale: 0.5, rotation: 4 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2)" }}, 0);',
         f'tl.fromTo("#outro-b2", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(3)" }}, {round(L(74.4) - t_joke, 2)});',
         f'tl.fromTo("#outro-whisper", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, {round(L(75.36) - t_joke, 2)});']
    tw += [x.rsplit(", ", 1)[0] + f", {round(float(x.rsplit(', ', 1)[1][:-2]) + t_joke, 2)});" for x in b]
    css = f"""
      #outro-bgfill {{ position: absolute; inset: 0; background: #07060d; }}
      #outro-fx {{ position: absolute; inset: 0; }}
      #outro-glow-wrap {{ position: absolute; left: 540px; top: 470px; width: 0; height: 0; }}
      #outro-glow {{ position: absolute; width: 1100px; height: 1100px; margin-left: -550px; margin-top: -550px; border-radius: 50%; background: radial-gradient(circle, #3b2a14 0%, rgba(7,6,13,0) 60%); }}
      {dot_css}
      #outro-title {{ position: absolute; left: 130px; top: 630px; width: 650px; font-family: "Playfair Display"; font-weight: 700; font-size: 120px; color: #f6efe6; }}
      .outro-ch {{ display: inline-block; }}
      #outro-bwrap-pos {{ position: absolute; left: 0; top: 110px; width: 1080px; height: 600px; }}
      {bubble_css("outro")}
      #outro-whisper {{ margin-top: 18px; font-family: "Playfair Display"; font-style: italic; font-size: 44px; color: #8a7d6a; }}"""
    html = f"""      <div id="outro-bgfill" class="clip" data-start="0" data-duration="{dur}" data-layout-ignore></div>
      <div id="outro-fx" class="clip" data-start="0" data-duration="{dur}" data-layout-ignore data-layout-allow-overflow>
        <div id="outro-glow-wrap"><div id="outro-glow"></div></div>
        {dots}
      </div>
      <div id="outro-title-clip" class="clip" data-start="0" data-duration="{dur}">
        <div id="outro-title">{letters("Boa praia!", "outro-ch")}</div>
      </div>
      <div id="outro-bwrap" class="clip" data-start="{t_joke}" data-duration="{round(dur - t_joke, 2)}">
        <div id="outro-bwrap-pos">
          <div id="outro-bubble"><div id="outro-tail"></div>
            <div id="outro-b1">E eu? Volto pro guarda&#8209;sol…</div>
            <div id="outro-b2">sozinho.</div>
            <div id="outro-whisper">(me leva com você)</div>
          </div>
        </div>
      </div>"""
    return SCENE_HEAD.format(css=css, sid="outro", html=html, js="\n      ".join(tw))


# ---------------------------------------------------------------- Dom Frasco
import re
TO_RE = re.compile(r'^tl\.to\("([^"]+)", \{(.*)\}, ([0-9.]+)\);$')


def deoverlap(tweens):
    """Cut each tl.to short where a later tween on the same element starts."""
    parsed = []
    for idx, tw in enumerate(tweens):
        m = TO_RE.match(tw)
        if not m:
            continue
        sel, body, at = m.group(1), m.group(2), float(m.group(3))
        dur = float(re.search(r"duration: ([0-9.]+)", body).group(1))
        parsed.append((sel, at, dur, idx))
    by_sel = {}
    for sel, at, dur, idx in parsed:
        by_sel.setdefault(sel, []).append((at, dur, idx))
    out = list(tweens)
    for sel, items in by_sel.items():
        items.sort()
        for (at, dur, idx), (nat, _, _) in zip(items, items[1:]):
            if at + dur > nat - 0.001:
                new = max(0.02, round(nat - at - 0.005, 3))
                out[idx] = re.sub(r"duration: [0-9.]+", f"duration: {new}", out[idx], count=1)
    return out

def dom_overlay():
    env = A["envelope"]
    fps = 15
    kf = ", ".join(f"{{ scaleY: {round(0.14 + 0.95 * v, 2)}, duration: {round(1 / fps, 4)} }}" for v in env)
    kf += ", { scaleY: 0.14, duration: 0.2 }"
    SL, SR = "78 360", "322 360"
    tw = []
    add = tw.append

    def arm(sel, origin, rot, at, dur=0.35, ease="back.out(1.6)"):
        add(f'tl.to("{sel}", {{ rotation: {rot}, svgOrigin: "{origin}", duration: {dur}, ease: "{ease}" }}, {round(at, 2)});')

    def wave(at, n=4):
        arm("#dom-armR", SR, -135, at, 0.3)
        for k in range(n):
            arm("#dom-armR", SR, -115 if k % 2 == 0 else -150, at + 0.32 + k * 0.25, 0.25, "sine.inOut")
        arm("#dom-armR", SR, 0, at + 0.4 + n * 0.25, 0.4, "power2.inOut")

    def hop(s, height=70):
        add(f'tl.to("#dom-squash", {{ scaleY: 0.88, scaleX: 1.08, svgOrigin: "200 600", duration: 0.12, ease: "power2.in" }}, {round(s - 0.12, 2)});')
        add(f'tl.to("#dom-squash", {{ scaleY: 1.06, scaleX: 0.96, svgOrigin: "200 600", duration: 0.18, ease: "power2.out" }}, {round(s, 2)});')
        add(f'tl.to("#dom-hop", {{ y: -{height}, duration: 0.22, ease: "power2.out" }}, {round(s, 2)});')
        add(f'tl.to("#dom-hop", {{ y: 0, duration: 0.24, ease: "power2.in" }}, {round(s + 0.22, 2)});')
        add(f'tl.to("#dom-squash", {{ scaleY: 0.9, scaleX: 1.07, svgOrigin: "200 600", duration: 0.08, ease: "power2.out" }}, {round(s + 0.46, 2)});')
        add(f'tl.to("#dom-squash", {{ scaleY: 1, scaleX: 1, svgOrigin: "200 600", duration: 0.3, ease: "back.out(2)" }}, {round(s + 0.54, 2)});')

    def laugh(a, b):
        n = max(2, int((b - a) / 0.12))
        for k in range(n):
            add(f'tl.to("#dom-tilt", {{ rotation: {6 if k % 2 == 0 else -6}, svgOrigin: "200 600", duration: 0.12, ease: "sine.inOut" }}, {round(a + k * 0.12, 2)});')
        add(f'tl.to("#dom-tilt", {{ rotation: 0, svgOrigin: "200 600", duration: 0.2, ease: "power2.out" }}, {round(a + n * 0.12, 2)});')
        for eye, o in (("#dom-eyeL", "155 250"), ("#dom-eyeR", "245 250")):
            add(f'tl.to("{eye}", {{ scaleY: 0.35, svgOrigin: "{o}", duration: 0.1, ease: "power2.out" }}, {round(a, 2)});')
            add(f'tl.to("{eye}", {{ scaleY: 1, svgOrigin: "{o}", duration: 0.15, ease: "power2.out" }}, {round(a + n * 0.12, 2)});')

    def dance(a, b, style):
        d = b - a
        if style == "spin":
            hop(a + 0.12, 90)
            add(f'tl.to("#dom-tilt", {{ rotation: 360, svgOrigin: "200 360", duration: 0.5, ease: "power2.inOut" }}, {round(a + 0.12, 2)});')
            add(f'tl.set("#dom-tilt", {{ rotation: 0, svgOrigin: "200 360" }}, {round(a + 0.63, 2)});')
            arm("#dom-armL", SL, 120, a + 0.1, 0.25)
            arm("#dom-armR", SR, -120, a + 0.1, 0.25)
            arm("#dom-armL", SL, 0, b - 0.35, 0.3, "power2.inOut")
            arm("#dom-armR", SR, 0, b - 0.35, 0.3, "power2.inOut")
        elif style == "sway":
            steps = int(d / 0.3)
            for k in range(steps):
                x = 60 if k % 2 == 0 else -60
                add(f'tl.to("#dom-slide", {{ x: {x}, duration: 0.3, ease: "sine.inOut" }}, {round(a + k * 0.3, 2)});')
                add(f'tl.to("#dom-tilt", {{ rotation: {-10 if k % 2 == 0 else 10}, svgOrigin: "200 600", duration: 0.3, ease: "sine.inOut" }}, {round(a + k * 0.3, 2)});')
                arm("#dom-armR" if k % 2 == 0 else "#dom-armL", SR if k % 2 == 0 else SL, -140 if k % 2 == 0 else 140, a + k * 0.3, 0.2, "power2.out")
                arm("#dom-armL" if k % 2 == 0 else "#dom-armR", SL if k % 2 == 0 else SR, 0, a + k * 0.3, 0.2, "power2.out")
            add(f'tl.to("#dom-slide", {{ x: 0, duration: 0.25, ease: "power2.out" }}, {round(a + steps * 0.3, 2)});')
            add(f'tl.to("#dom-tilt", {{ rotation: 0, svgOrigin: "200 600", duration: 0.25, ease: "power2.out" }}, {round(a + steps * 0.3, 2)});')
            arm("#dom-armL", SL, 0, a + steps * 0.3, 0.25, "power2.out")
            arm("#dom-armR", SR, 0, a + steps * 0.3, 0.25, "power2.out")
        else:  # double jump with clapping arms
            hop(a + 0.12, 60)
            hop(a + 0.62, 80)
            for k, at in enumerate([a + 0.15, a + 0.4, a + 0.65, a + 0.9]):
                arm("#dom-armL", SL, 70 if k % 2 == 0 else 20, at, 0.2, "power2.out")
                arm("#dom-armR", SR, -70 if k % 2 == 0 else -20, at, 0.2, "power2.out")
            arm("#dom-armL", SL, 0, b - 0.2, 0.2, "power2.out")
            arm("#dom-armR", SR, 0, b - 0.2, 0.2, "power2.out")
        # floating music notes
        for k in range(3):
            add(f'tl.fromTo("#dom-note{k}", {{ opacity: 0, y: 0, x: 0, rotation: 0 }}, {{ opacity: 1, y: -160, x: {(-1) ** k * 40}, rotation: {(-1) ** k * 25}, duration: {round(d * 0.8, 2)}, ease: "sine.out" }}, {round(a + k * 0.15, 2)});')
            add(f'tl.to("#dom-note{k}", {{ opacity: 0, duration: 0.2 }}, {round(a + k * 0.15 + d * 0.8, 2)});')

    add('tl.fromTo("#dom-squash", { scaleY: 1, scaleX: 1, svgOrigin: "200 600" }, { scaleY: 1, scaleX: 1, svgOrigin: "200 600", duration: 0.01 }, 0);')
    add('tl.set("#dom-hop", { y: 0 }, 0);')
    add('tl.set("#dom-slide", { x: 0 }, 0);')
    add('tl.set("#dom-tilt", { rotation: 0, svgOrigin: "200 600" }, 0);')
    add(f'tl.set("#dom-armR", {{ rotation: 0, svgOrigin: "{SR}" }}, 0);')
    add(f'tl.set("#dom-armL", {{ rotation: 0, svgOrigin: "{SL}" }}, 0);')
    add(f'tl.set("#dom-lean", {{ scale: 1, svgOrigin: "200 600" }}, 0);')
    for k in range(3):
        add(f'tl.set("#dom-note{k}", {{ opacity: 0 }}, 0);')
    for k in range(len(PERFUMES)):
        add(f'tl.set("#dom-hold{k}", {{ scale: 0, opacity: 0, svgOrigin: "18 456" }}, 0);')
    add(f'tl.fromTo("#dom-breath", {{ scaleY: 1, svgOrigin: "200 600" }}, {{ scaleY: 1.025, svgOrigin: "200 600", duration: 1.1, ease: "sine.inOut", repeat: {int(TOTAL / 1.1) - 1}, yoyo: true }}, 0.1);')
    add(f'tl.fromTo("#dom-mouth", {{ scaleY: 0.14, svgOrigin: "200 322" }}, {{ keyframes: [{kf}], svgOrigin: "200 322", ease: "none" }}, {LEAD});')
    add(f'tl.fromTo("#dom-label", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "back.out(2)" }}, {V("hello", 1.76)});')
    add(f'tl.to("#dom-label", {{ opacity: 0, y: -10, duration: 0.3, ease: "power2.in" }}, {V("hello", 6.1)});')

    # hello: wave + laugh
    wave(V("hello", 0.1), 4)
    hop(V("hello", 1.6), 40)
    laugh(V("hello", 5.52), V("hello", 6.12))
    arm("#dom-armR", SR, -160, V("intro", 8.0), 0.25)
    arm("#dom-armR", SR, 0, V("intro", 10.2), 0.4, "power2.inOut")

    liquids = ["#dom-liq0"] + [f"#dom-liq{k}" for k in range(1, 6)]
    for k, p in enumerate(PERFUMES):
        s = p["t_intro"]
        hop(s)
        add(f'tl.to("{liquids[k + 1]}", {{ opacity: 1, duration: 0.5, ease: "power2.out" }}, {round(s + 0.2, 2)});')
        add(f'tl.to("{liquids[k]}", {{ opacity: 0, duration: 0.5, ease: "power2.out" }}, {round(s + 0.2, 2)});')
        n0 = V(p["seg"], p["notes"][0][1])
        # raise the left hand and show this perfume's bottle until the joke starts
        hold = f"#dom-hold{k}"
        jk = V(p["seg"], p["joke"][1])
        arm("#dom-armL", SL, 90, s + 0.05, 0.35)
        add(f'tl.to("{hold}", {{ scale: 1.9, opacity: 1, svgOrigin: "18 456", duration: 0.35, ease: "back.out(2.5)" }}, {round(s + 0.35, 2)});')
        for _, nt in p["notes"]:
            arm("#dom-armL", SL, 80, V(p["seg"], nt) - 0.1, 0.12, "power2.out")
            arm("#dom-armL", SL, 90, V(p["seg"], nt) + 0.05, 0.25, "back.out(2)")
        add(f'tl.to("{hold}", {{ scale: 0, opacity: 0, svgOrigin: "18 456", duration: 0.22, ease: "back.in(2)" }}, {round(jk - 0.45, 2)});')
        arm("#dom-armL", SL, 0, jk - 0.2, 0.35, "power2.inOut")
        n0 = V(p["seg"], p["notes"][0][1])
        add(f'tl.to(".dom-pupil", {{ x: -7, y: -3, duration: 0.25, ease: "power2.out" }}, {round(s + 0.4, 2)});')
        add(f'tl.to(".dom-pupil", {{ x: 0, y: 0, duration: 0.3, ease: "power2.inOut" }}, {round(jk - 0.45, 2)});')
        w = V(p["seg"], p["wow"])
        add(f'tl.to(".dom-brow", {{ y: -12, duration: 0.15, ease: "back.out(3)" }}, {round(w - 0.1, 2)});')
        add(f'tl.to(".dom-brow", {{ y: 0, duration: 0.4, ease: "power2.inOut" }}, {round(w + 0.6, 2)});')
        # joke: lean towards the viewer and raise a brow, laugh at the end
        j = V(p["seg"], p["joke"][1])
        add(f'tl.to("#dom-lean", {{ scale: 1.1, svgOrigin: "200 600", duration: 0.3, ease: "back.out(2)" }}, {round(j, 2)});')
        pt = V(p["seg"], p["punch"][1])
        arm("#dom-armR", SR, -70, pt - 0.1, 0.25)
        arm("#dom-armR", SR, 0, pt + 1.0, 0.35, "power2.inOut")
        jend = seg_end(p["seg"])
        add(f'tl.to("#dom-lean", {{ scale: 1, svgOrigin: "200 600", duration: 0.3, ease: "power2.inOut" }}, {round(jend - 0.35, 2)});')
        if p["laugh"]:
            laugh(V(p["seg"], p["laugh"][0]), V(p["seg"], p["laugh"][1]))
    for k, (a, b) in enumerate(GAPS):
        dance(a, b, ["spin", "sway", "jumps", "sway", "spin"][k % 5])

    # tip: back to gold, finger-wag on "não esfregue"
    add(f'tl.to("#dom-liq0", {{ opacity: 1, duration: 0.5 }}, {round(TIP_START + 0.2, 2)});')
    add(f'tl.to("#dom-liq5", {{ opacity: 0, duration: 0.5 }}, {round(TIP_START + 0.2, 2)});')
    hop(TIP_START + 0.15, 40)
    arm("#dom-armL", SL, 58, V("tip", 60.9), 0.3)
    arm("#dom-armL", SL, 0, V("tip", 62.6), 0.3, "power2.inOut")
    wag = V("tip", 62.8)
    for k in range(5):
        arm("#dom-armR", SR, -150 if k % 2 == 0 else -120, wag + k * 0.16, 0.16, "sine.inOut")
    arm("#dom-armR", SR, 0, wag + 0.9, 0.3, "power2.inOut")
    add(f'tl.to(".dom-brow", {{ y: 8, duration: 0.2, ease: "power2.out" }}, {round(wag, 2)});')
    add(f'tl.to(".dom-brow", {{ y: 0, duration: 0.3, ease: "power2.inOut" }}, {round(wag + 1.2, 2)});')
    # comments: points down at the chips, nods
    c = V("tip", 68.08)
    arm("#dom-armL", SL, 30, c, 0.3)
    arm("#dom-armR", SR, -30, c, 0.3)
    arm("#dom-armL", SL, 0, V("tip", 69.7), 0.3, "power2.inOut")
    arm("#dom-armR", SR, 0, V("tip", 69.7), 0.3, "power2.inOut")
    # outro: wave, sigh, droop, whisper lean-in, wink
    wave(V("tip", 70.38), 3)
    sigh = V("tip", 71.44)
    add(f'tl.to("#dom-squash", {{ scaleY: 0.9, scaleX: 1.05, svgOrigin: "200 600", duration: 0.6, ease: "sine.inOut" }}, {sigh});')
    add(f'tl.to(".dom-brow", {{ rotation: 0, y: 6, duration: 0.4, ease: "sine.inOut" }}, {sigh});')
    add(f'tl.to(".dom-pupil", {{ y: 10, duration: 0.4, ease: "sine.inOut" }}, {sigh});')
    add(f'tl.to("#dom-squash", {{ scaleY: 1, scaleX: 1, svgOrigin: "200 600", duration: 0.5, ease: "power2.inOut" }}, {round(V("tip", 75.3), 2)});')
    add(f'tl.to(".dom-pupil", {{ y: 0, duration: 0.3, ease: "power2.inOut" }}, {round(V("tip", 75.3), 2)});')
    add(f'tl.to(".dom-brow", {{ y: 0, duration: 0.3, ease: "power2.inOut" }}, {round(V("tip", 75.3), 2)});')
    wh = V("tip", 75.36)
    add(f'tl.to("#dom-lean", {{ scale: 1.25, svgOrigin: "200 360", duration: 0.5, ease: "power2.out" }}, {wh});')
    arm("#dom-armR", SR, -45, wh, 0.4)
    add(f'tl.to("#dom-eyeR", {{ scaleY: 0.1, svgOrigin: "245 250", duration: 0.1, ease: "power2.in" }}, {round(AUDIO_END + 0.3, 2)});')
    add(f'tl.to("#dom-eyeR", {{ scaleY: 1, svgOrigin: "245 250", duration: 0.2, ease: "power2.out" }}, {round(AUDIO_END + 0.8, 2)});')
    add(f'tl.to("#dom-lean", {{ scale: 1, svgOrigin: "200 360", duration: 0.5, ease: "power2.inOut" }}, {round(AUDIO_END + 1.2, 2)});')
    arm("#dom-armR", SR, 0, AUDIO_END + 1.2, 0.4, "power2.inOut")

    # blinks, avoiding laughs and dances
    busy = [(a - 0.3, b + 0.3) for a, b in GAPS]
    blinks, t = [], 2.6
    while t < TOTAL - 1:
        if all(not (a <= t <= b) for a, b in busy):
            blinks.append(round(t, 2))
        t += 3.3
    for b in blinks:
        for eye, ox, lag in (("#dom-eyeL", "155 250", 0), ("#dom-eyeR", "245 250", 0.03)):
            add(f'tl.to("{eye}", {{ scaleY: 0.08, svgOrigin: "{ox}", duration: 0.06, ease: "power2.in" }}, {round(b + lag, 2)});')
            add(f'tl.to("{eye}", {{ scaleY: 1, svgOrigin: "{ox}", duration: 0.1, ease: "power2.out" }}, {round(b + lag + 0.08, 2)});')

    tw = deoverlap(tw)
    def bottle(k, body, cap, kind):
        shine = '<rect x="-4" y="392" width="7" height="62" rx="3.5" fill="#ffffff" opacity="0.35"/>'
        label = '<rect x="0" y="420" width="36" height="22" rx="4" fill="#f6efe6" opacity="0.8"/>'
        if kind == "sphere":
            top = f'<rect x="10" y="368" width="16" height="14" fill="{cap}"/><circle cx="18" cy="356" r="17" fill="{cap}"/>'
            shape = f'<rect x="-16" y="380" width="68" height="96" rx="12" fill="{body}" stroke="#f6efe6" stroke-width="3"/>'
        elif kind == "facet":
            top = f'<rect x="4" y="362" width="28" height="20" rx="3" fill="{cap}"/><path d="M8 362 L18 344 L28 362 Z" fill="{cap}"/>'
            shape = f'<path d="M-6 380 L42 380 L54 400 L54 458 L42 478 L-6 478 L-18 458 L-18 400 Z" fill="{body}" stroke="#f6efe6" stroke-width="3"/>'
        elif kind == "tall":
            top = f'<rect x="2" y="338" width="32" height="44" rx="4" fill="{cap}"/>'
            shape = f'<rect x="-10" y="380" width="56" height="98" rx="6" fill="{body}" stroke="#f6efe6" stroke-width="3"/>'
        elif kind == "dome":
            top = f'<rect x="6" y="366" width="24" height="16" fill="{cap}"/><path d="M0 368 Q18 330 36 368 Z" fill="{cap}"/><circle cx="18" cy="338" r="5" fill="{cap}"/>'
            shape = f'<rect x="-16" y="380" width="68" height="96" rx="22" fill="{body}" stroke="#f6efe6" stroke-width="3"/>'
        else:
            top = f'<rect x="4" y="352" width="28" height="30" rx="4" fill="{cap}"/>'
            shape = f'<rect x="-14" y="380" width="64" height="96" rx="8" fill="{body}" stroke="#f6efe6" stroke-width="3"/>'
        return (f'<g transform="rotate(-90 18 456)"><g id="dom-hold{k}">{top}{shape}{shine}{label}'
                f'<circle cx="18" cy="456" r="19" fill="#f6efe6"/></g></g>')

    held = "".join([
        bottle(0, "#cfe3ea", "#8a9099", "rect"),
        bottle(1, "#bfe0ff", "#1f4f9a", "tall"),
        bottle(2, "#3f9fd6", "#e8eef2", "rect"),
        bottle(3, "#9cc3e6", "#c9ccd2", "tall"),
        bottle(4, "#c8d3de", "#8a96a2", "dome"),
    ])
    note = '<path d="M14 0 L14 34 A9 7 0 1 1 8 28 L8 6 L30 0 L30 10 L14 14" fill="#d9b26a"/>'
    notes = "".join(f'<g id="dom-note{k}" transform="translate({[40, 320, 300][k]} {[200, 140, 300][k]})">{note}</g>' for k in range(3))
    liq_cols = ["#d9b26a"] + [p["liquid"] for p in PERFUMES]
    liqs = "\n".join(f'            <rect id="dom-liq{k}" x="82" y="300" width="236" height="278" rx="62" fill="{c}"{"" if k == 0 else " opacity=\"0\""}/>' for k, c in enumerate(liq_cols))
    svg = f"""<svg id="dom-svg" viewBox="0 0 400 620" width="230" height="357">
          <defs><pattern id="dom-kef" width="18" height="18" patternUnits="userSpaceOnUse"><rect width="18" height="18" fill="#f4f1ea"/><path d="M0 9 H18 M9 0 V18" stroke="#c0392b" stroke-width="3"/><path d="M0 0 L18 18" stroke="#c0392b" stroke-width="1" opacity="0.45"/></pattern></defs>
          <ellipse cx="200" cy="604" rx="130" ry="14" fill="#000" opacity="0.45"/>
          <g id="dom-slide"><g id="dom-hop"><g id="dom-lean"><g id="dom-tilt"><g id="dom-squash"><g id="dom-breath">
            <ellipse cx="150" cy="598" rx="34" ry="14" fill="#141018"/>
            <ellipse cx="250" cy="598" rx="34" ry="14" fill="#141018"/>
            <g id="dom-armL"><path d="M78 360 Q40 400 18 452" stroke="#f6efe6" stroke-width="13" fill="none" stroke-linecap="round"/><circle cx="18" cy="456" r="19" fill="#f6efe6"/>{held}</g>
            <g id="dom-armR"><path d="M322 360 Q360 400 382 452" stroke="#f6efe6" stroke-width="13" fill="none" stroke-linecap="round"/><circle cx="382" cy="456" r="19" fill="#f6efe6"/></g>
            <rect x="160" y="118" width="80" height="62" rx="10" fill="#f6efe6" fill-opacity="0.18" stroke="#f6efe6" stroke-width="5"/>
            <rect x="70" y="170" width="260" height="420" rx="72" fill="#f6efe6" fill-opacity="0.10" stroke="#f6efe6" stroke-width="6"/>
{liqs}
            <rect x="100" y="198" width="22" height="300" rx="11" fill="#ffffff" opacity="0.35"/>
            <g id="dom-shorts">
              <path d="M72 470 L328 470 L330 556 Q304 588 254 586 L214 534 L186 534 L146 586 Q96 588 70 556 Z" fill="#ff7043" stroke="#f6efe6" stroke-width="5"/>
              <rect x="72" y="466" width="256" height="20" rx="6" fill="#e64a19"/>
              <path d="M200 486 L192 512 M200 486 L210 514" stroke="#f6efe6" stroke-width="4" stroke-linecap="round"/>
              <circle cx="112" cy="520" r="11" fill="#ffd54f"/><circle cx="112" cy="520" r="4" fill="#ff7043"/>
              <circle cx="280" cy="510" r="11" fill="#ffd54f"/><circle cx="280" cy="510" r="4" fill="#ff7043"/>
              <circle cx="250" cy="560" r="9" fill="#ffd54f"/><circle cx="150" cy="562" r="9" fill="#ffd54f"/>
              <path d="M300 540 L326 540" stroke="#ffd54f" stroke-width="6"/>
              <path d="M74 540 L100 540" stroke="#ffd54f" stroke-width="6"/>
            </g>
            <ellipse cx="200" cy="122" rx="150" ry="26" fill="#e8c77a" stroke="#c9a24f" stroke-width="4"/>
            <path d="M132 122 Q134 44 200 42 Q266 44 268 122 Z" fill="#e8c77a" stroke="#c9a24f" stroke-width="4"/>
            <rect x="134" y="96" width="132" height="18" fill="#1f8fb3"/>

            <path class="dom-brow" d="M126 206 Q155 190 184 206" stroke="#f6efe6" stroke-width="8" fill="none" stroke-linecap="round"/>
            <path class="dom-brow dom-browR" d="M216 206 Q245 190 274 206" stroke="#f6efe6" stroke-width="8" fill="none" stroke-linecap="round"/>
            <g id="dom-eyeL"><ellipse cx="155" cy="250" rx="27" ry="31" fill="#ffffff"/><g class="dom-pupil"><circle cx="160" cy="256" r="12" fill="#141018"/><circle cx="164" cy="251" r="4" fill="#ffffff"/></g></g>
            <g id="dom-eyeR"><ellipse cx="245" cy="250" rx="27" ry="31" fill="#ffffff"/><g class="dom-pupil"><circle cx="250" cy="256" r="12" fill="#141018"/><circle cx="254" cy="251" r="4" fill="#ffffff"/></g></g>
            <g id="dom-shades">
              <path d="M112 236 L96 230 M288 236 L304 230" stroke="#141018" stroke-width="7" stroke-linecap="round"/>
              <rect x="110" y="224" width="84" height="56" rx="22" fill="#141018"/>
              <rect x="206" y="224" width="84" height="56" rx="22" fill="#141018"/>
              <path d="M192 240 Q200 232 208 240" stroke="#141018" stroke-width="8" fill="none"/>
              <path d="M124 236 L150 236" stroke="#5fc4e6" stroke-width="6" stroke-linecap="round" opacity="0.8"/>
              <path d="M220 236 L246 236" stroke="#5fc4e6" stroke-width="6" stroke-linecap="round" opacity="0.8"/>
            </g>
            <circle cx="118" cy="300" r="17" fill="#ff7aa8" opacity="0.6"/>
            <circle cx="282" cy="300" r="17" fill="#ff7aa8" opacity="0.6"/>
            <g id="dom-mouth"><ellipse cx="200" cy="322" rx="36" ry="24" fill="#2a0712"/><ellipse cx="200" cy="334" rx="18" ry="9" fill="#e0526e"/></g>
          </g></g></g></g></g></g>
          {notes}
        </svg>"""
    css = """
      #dom-wrap { position: absolute; left: 425px; top: 300px; width: 230px; height: 357px; }
      #dom-svg { overflow: visible; }
      #dom-label { position: absolute; left: 650px; top: 330px; font-family: "Inter"; font-weight: 700; font-size: 30px; color: #07060d; background: #d9b26a; padding: 8px 22px; border-radius: 999px; letter-spacing: 0.04em; }"""
    html = f"""      <div id="dom-wrap" class="clip" data-start="0" data-duration="{TOTAL}" data-layout-ignore data-layout-allow-overflow>
        {svg}
      </div>
      <div id="dom-tag" class="clip" data-start="0" data-duration="{round(V("hello", 6.3), 2)}">
        <div id="dom-label">Dom Frasco</div>
      </div>"""
    return SCENE_HEAD.format(css=css, sid="dom", html=html, js="\n      ".join(tw)), len(tw)


# ---------------------------------------------------------------- write
(comp / "intro.html").write_text(intro_scene())
for n, p in enumerate(PERFUMES):
    (comp / f'{p["id"]}.html').write_text(perfume_scene(p, 100 + n))
(comp / "tip.html").write_text(tip_scene())
(comp / "outro.html").write_text(outro_scene())
dom_html, n_tw = dom_overlay()
(comp / "dom.html").write_text(dom_html)

scenes = [("intro", 0, INTRO_END)] + [(p["id"], p["start"], round(p["end"] - p["start"], 2)) for p in PERFUMES] \
    + [("tip", TIP_START, round(OUTRO_START - TIP_START, 2)), ("outro", OUTRO_START, round(TOTAL - OUTRO_START, 2))]
hosts = "\n".join(
    f'''      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html"
        data-start="{s}" data-duration="{d}" data-track-index="1" data-track-kind="graphics"
        data-width="1080" data-height="1920"></div>''' for sid, s, d in scenes)
index = f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #07060d; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
      #bg {{ position: absolute; inset: 0; background: #07060d; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      <div id="bg"></div>
      <audio id="narracao" class="clip" src="assets/narracao-final.mp3" data-start="{LEAD}" data-track-index="2" data-volume="1"></audio>
      <audio id="musica" class="clip" src="assets/musica-verao.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.14"></audio>
{hosts}
      <div id="dom" data-composition-id="dom" data-composition-src="compositions/dom.html"
        data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="graphics"
        data-width="1080" data-height="1920" style="z-index: 10"></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
(proj / "index.html").write_text(index)
print("total", TOTAL, "s; scenes:", [(s, round(a, 2), d) for s, a, d in scenes])
print("gaps", GAPS, "dom tweens", n_tw)
