"""Illustrated 'where to wear it' backdrops for the summer perfume scenes (1080x1920 SVG)."""

IDEAL = {
    "p1": "Ideal: praia",
    "p2": "Ideal: passeio de barco",
    "p3": "Ideal: piscina e esporte",
    "p4": "Ideal: trabalho e dia a dia",
    "p5": "Ideal: happy hour",
}


def _clouds(i, specs):
    out = ""
    for k, (cx, cy, rx) in enumerate(specs):
        out += (f'<g id="{i}-cl{k}"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{int(rx * .36)}" fill="#fff" opacity="0.92"/>'
                f'<ellipse cx="{cx - rx * .45}" cy="{cy + 10}" rx="{int(rx * .6)}" ry="{int(rx * .3)}" fill="#fff" opacity="0.92"/></g>')
    return out


def _wave_path(y, amp, step, x0=-1080, x1=2160):
    d = f"M{x0} {y}"
    x = x0
    up = True
    while x < x1:
        d += f" Q{x + step / 2} {y - amp if up else y + amp} {x + step} {y}"
        x += step
        up = not up
    return d


def beach(i, dur):
    svg = f"""
      <rect x="0" y="0" width="1080" height="760" fill="url(#{i}-sky)"/>
      <defs><linearGradient id="{i}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3fb0ec"/><stop offset="1" stop-color="#c4ecfd"/></linearGradient></defs>
      <circle cx="190" cy="250" r="95" fill="#ffd54f"/><circle cx="190" cy="250" r="140" fill="#ffd54f" opacity="0.25"/>
      {_clouds(i, [(760, 200, 110), (430, 380, 80)])}
      <rect x="0" y="700" width="1080" height="230" fill="#1e9be0"/>
      <g id="{i}-wave"><path d="{_wave_path(760, 12, 90)}" stroke="#bfe9fb" stroke-width="6" fill="none"/>
        <path d="{_wave_path(840, 10, 120)}" stroke="#e6f7ff" stroke-width="5" fill="none" opacity="0.8"/></g>
      <path d="M0 900 Q270 870 540 900 T1080 900 L1080 1920 L0 1920 Z" fill="#f2d39b"/>
      <path d="{_wave_path(905, 8, 70, 0, 1080)}" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.9"/>
      <g transform="translate(860 560)">
        <path d="M0 0 L-10 430" stroke="#8d6e63" stroke-width="12"/>
        <path d="M-200 60 Q-100 -70 0 -80 Q100 -70 200 60 Z" fill="#ff5252"/>
        <path d="M-120 40 Q-60 -60 0 -80 Q-30 -40 -40 50 Z M40 50 Q30 -40 0 -80 Q60 -60 120 40 Z" fill="#ffffff"/>
      </g>
      <g transform="translate(620 1000) rotate(-8)"><rect x="0" y="0" width="300" height="120" rx="14" fill="#29b6f6"/><path d="M0 30 L300 30 M0 60 L300 60 M0 90 L300 90" stroke="#fff" stroke-width="10"/></g>
      <path d="M140 1040 q20 -30 40 0 q-20 18 -40 0 Z" fill="#ff8a65"/><circle cx="260" cy="1100" r="14" fill="#fff3e0"/>"""
    tw = [f'tl.fromTo("#{i}-wave", {{ x: 0 }}, {{ x: 180, duration: {dur}, ease: "none" }}, 0);',
          f'tl.fromTo("#{i}-cl0", {{ x: 0 }}, {{ x: 90, duration: {dur}, ease: "none" }}, 0);',
          f'tl.fromTo("#{i}-cl1", {{ x: 0 }}, {{ x: 60, duration: {dur}, ease: "none" }}, 0);']
    return svg, tw


def boat(i, dur):
    houses = ""
    cols = ["#ffb74d", "#f06292", "#fff176", "#4fc3f7", "#aed581", "#ff8a65"]
    for k, (x, y, w, h) in enumerate([(700, 380, 90, 110), (790, 350, 80, 140), (870, 390, 100, 100), (960, 330, 90, 160),
                                       (740, 470, 110, 90), (860, 460, 90, 100), (950, 460, 130, 90)]):
        c = cols[k % len(cols)]
        houses += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
                   f'<rect x="{x + 18}" y="{y + 24}" width="18" height="24" fill="#5d4037" opacity="0.6"/>'
                   f'<rect x="{x + w - 36}" y="{y + 24}" width="18" height="24" fill="#5d4037" opacity="0.6"/>')
    svg = f"""
      <defs><linearGradient id="{i}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2e9fe6"/><stop offset="1" stop-color="#d6f1ff"/></linearGradient></defs>
      <rect x="0" y="0" width="1080" height="580" fill="url(#{i}-sky)"/>
      {_clouds(i, [(250, 150, 100), (620, 230, 70)])}
      <path d="M600 580 Q640 380 760 310 Q900 260 1080 290 L1080 580 Z" fill="#8bc34a"/>
      {houses}
      <rect x="0" y="560" width="1080" height="1360" fill="#0d6fb8"/>
      <g id="{i}-wave"><path d="{_wave_path(590, 10, 100)}" stroke="#bfe9fb" stroke-width="5" fill="none"/>
        <path d="{_wave_path(700, 12, 140)}" stroke="#90caf9" stroke-width="5" fill="none" opacity="0.7"/></g>
      <g transform="translate(110 330)"><g id="{i}-boat">
        <path d="M80 0 L80 200" stroke="#5d4037" stroke-width="8"/>
        <path d="M86 10 L200 190 L86 190 Z" fill="#ffffff"/><path d="M74 30 L10 190 L74 190 Z" fill="#ffcc80"/>
        <path d="M-10 200 L230 200 L200 250 L20 250 Z" fill="#ffffff" stroke="#1565c0" stroke-width="6"/>
        <path d="M0 222 L220 222" stroke="#1565c0" stroke-width="6"/>
      </g></g>"""
    tw = [f'tl.fromTo("#{i}-wave", {{ x: 0 }}, {{ x: 200, duration: {dur}, ease: "none" }}, 0);',
          f'tl.fromTo("#{i}-boat", {{ y: 0, rotation: -3, svgOrigin: "110 240" }}, {{ y: -10, rotation: 3, svgOrigin: "110 240", duration: 1.2, ease: "sine.inOut", repeat: {int(dur / 1.2)}, yoyo: true }}, 0);',
          f'tl.fromTo("#{i}-cl0", {{ x: 0 }}, {{ x: 80, duration: {dur}, ease: "none" }}, 0);',
          f'tl.fromTo("#{i}-cl1", {{ x: 0 }}, {{ x: 50, duration: {dur}, ease: "none" }}, 0);']
    return svg, tw


def pool(i, dur):
    lanes = ""
    for k, x in enumerate([180, 420, 660, 900]):
        lanes += f'<path d="M{x} 600 L{x} 1920" stroke="#e53935" stroke-width="12" stroke-dasharray="26 22"/>'
    caust = "".join(f'<path d="{_wave_path(640 + k * 110, 14, 120, -1080, 2160)}" stroke="#e0f7fa" stroke-width="4" fill="none" opacity="0.55"/>' for k in range(12))
    tiles = "".join(f'<rect x="{x}" y="520" width="58" height="58" fill="{"#ffffff" if (x // 60) % 2 else "#b2ebf2"}" stroke="#80deea" stroke-width="2"/>' for x in range(0, 1080, 60))
    svg = f"""
      <rect x="0" y="0" width="1080" height="520" fill="#f5f0e6"/>
      <rect x="0" y="0" width="1080" height="300" fill="#90d8f7"/>
      <rect x="40" y="300" width="1000" height="40" fill="#e0e0e0"/>
      <path d="M80 300 L80 120 M80 120 Q160 60 220 120" stroke="#9e9e9e" stroke-width="10" fill="none"/>
      {tiles}
      <rect x="0" y="580" width="1080" height="1340" fill="#26c6da"/>
      <g id="{i}-caust">{caust}</g>
      {lanes}
      <g transform="translate(930 440)"><path d="M0 0 L0 220 M70 0 L70 220" stroke="#bdbdbd" stroke-width="12"/><path d="M0 40 L70 40 M0 100 L70 100 M0 160 L70 160" stroke="#bdbdbd" stroke-width="10"/></g>
      <g transform="translate(300 820)"><g id="{i}-float"><ellipse cx="0" cy="0" rx="90" ry="34" fill="none" stroke="#ff7043" stroke-width="30"/><path d="M-80 -10 L-60 20 M80 -10 L60 20" stroke="#fff" stroke-width="10"/></g></g>"""
    tw = [f'tl.fromTo("#{i}-caust", {{ x: 0, y: 0 }}, {{ x: 240, y: 20, duration: {dur}, ease: "none" }}, 0);',
          f'tl.fromTo("#{i}-float", {{ x: 0, rotation: -6, svgOrigin: "0 0" }}, {{ x: 60, rotation: 6, svgOrigin: "0 0", duration: 1.4, ease: "sine.inOut", repeat: {int(dur / 1.4)}, yoyo: true }}, 0);']
    return svg, tw


def office(i, dur):
    sky = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{520 - y}" fill="{c}"/>' for x, y, w, c in
                  [(560, 300, 80, "#90a4ae"), (650, 240, 70, "#78909c"), (730, 330, 90, "#b0bec5"), (830, 210, 80, "#90a4ae"), (920, 290, 90, "#78909c")])
    winds = "".join(f'<path id="{i}-air{k}" d="M150 {300 + k * 34} Q210 {290 + k * 34} 270 {300 + k * 34}" stroke="#b3e5fc" stroke-width="7" fill="none" stroke-linecap="round"/>' for k in range(3))
    svg = f"""
      <rect x="0" y="0" width="1080" height="1920" fill="#dfe6ee"/>
      <rect x="0" y="880" width="1080" height="1040" fill="#b0bec5"/>
      <rect x="520" y="140" width="500" height="400" rx="10" fill="#81d4fa" stroke="#eceff1" stroke-width="18"/>
      <clipPath id="{i}-win"><rect x="529" y="149" width="482" height="382"/></clipPath>
      <g clip-path="url(#{i}-win)">{sky}<circle cx="600" cy="220" r="40" fill="#fff59d"/></g>
      <path d="M770 140 L770 540" stroke="#eceff1" stroke-width="12"/>
      <rect x="60" y="180" width="330" height="100" rx="18" fill="#ffffff" stroke="#cfd8dc" stroke-width="6"/>
      <path d="M90 250 L360 250" stroke="#cfd8dc" stroke-width="6"/><circle cx="350" cy="210" r="8" fill="#66bb6a"/>
      {winds}
      <path d="M60 560 Q80 470 120 520 Q130 450 170 520 Q200 470 210 560 Z" fill="#43a047"/><rect x="80" y="560" width="110" height="90" rx="10" fill="#8d6e63"/>
      <rect x="0" y="860" width="1080" height="40" fill="#795548"/>"""
    tw = []
    for k in range(3):
        tw.append(f'tl.fromTo("#{i}-air{k}", {{ x: 0, opacity: 0 }}, {{ x: 70, opacity: 1, duration: 0.9, ease: "sine.out", repeat: {int(dur / 0.9) - 1} }}, {round(k * 0.3, 2)});')
    return svg, tw


def sunset_bar(i, dur):
    bulbs = ""
    for k in range(14):
        x = 60 + k * 72
        y = 210 + int(40 * (1 - ((k - 6.5) / 6.5) ** 2))
        bulbs += f'<circle id="{i}-bulb{k}" cx="{x}" cy="{y}" r="12" fill="#ffe082"/>'
    svg = f"""
      <defs><linearGradient id="{i}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a2a6a"/><stop offset="0.55" stop-color="#f06292"/><stop offset="1" stop-color="#ffb74d"/></linearGradient></defs>
      <rect x="0" y="0" width="1080" height="760" fill="url(#{i}-sky)"/>
      <circle cx="300" cy="700" r="120" fill="#ffcc80"/>
      <rect x="0" y="720" width="1080" height="200" fill="#5c4d8a"/>
      <g id="{i}-wave"><path d="{_wave_path(760, 8, 90)}" stroke="#ffb74d" stroke-width="5" fill="none" opacity="0.7"/></g>
      <path d="M0 900 Q300 880 600 900 T1080 900 L1080 1920 L0 1920 Z" fill="#c9a26b"/>
      <path d="M0 200 Q540 290 1080 200" stroke="#3e2723" stroke-width="4" fill="none"/>
      {bulbs}
      <g transform="translate(700 470)">
        <path d="M-40 0 L200 -110 L440 0 Z" fill="#d7a86e"/><path d="M-40 0 L440 0" stroke="#a1887f" stroke-width="10"/>
        <rect x="0" y="0" width="16" height="330" fill="#6d4c41"/><rect x="380" y="0" width="16" height="330" fill="#6d4c41"/>
        <rect x="-20" y="220" width="440" height="110" rx="10" fill="#8d6e63"/>
        <path d="M60 220 L60 160 L90 160 L90 220 Z M150 220 L150 140 L170 140 L170 220 Z" fill="#4fc3f7" opacity="0.8"/>
      </g>"""
    tw = [f'tl.fromTo("#{i}-wave", {{ x: 0 }}, {{ x: 180, duration: {dur}, ease: "none" }}, 0);']
    for k in range(14):
        tw.append(f'tl.fromTo("#{i}-bulb{k}", {{ opacity: 0.45 }}, {{ opacity: 1, duration: 0.5, ease: "sine.inOut", repeat: {int(dur / 0.5)}, yoyo: true }}, {round((k % 4) * 0.12, 2)});')
    return svg, tw


ENV = {"p1": beach, "p2": boat, "p3": pool, "p4": office, "p5": sunset_bar}
