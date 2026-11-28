"""Splice the narration pieces into one master track and map word times to video time."""
import json
import math
import struct
import subprocess
import sys
from pathlib import Path

assets = Path(sys.argv[1])
out_json = Path(sys.argv[2])
SR = 44100
LEAD = 0.4      # video time of master audio 0
GAP = 1.2       # dance break length

SRC = {"V": assets / "narracao-verao.mp3", "B2": assets / "seg-p2.mp3", "C3": assets / "seg-p3.mp3", "D5": assets / "seg-p5.mp3"}
# (label, source, start, end) or ("gap", seconds)
PLAN = [
    ("hello", "V", 0.0, 6.2),
    ("intro", "V", 6.2, 10.42),
    ("p1", "V", 10.42, 20.45),
    ("gap", GAP),
    ("p2", "B2", 0.05, 10.7),
    ("gap", GAP),
    ("p3", "C3", 0.18, 12.2),
    ("gap", GAP),
    ("p4", "V", 40.66, 50.76),
    ("gap", GAP),
    ("p5", "D5", 0.03, 9.15),
    ("gap", GAP),
    ("tip", "V", 59.2, 76.75),
]


def decode(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
        check=True, capture_output=True,
    ).stdout
    return struct.unpack("<%dh" % (len(raw) // 2), raw)


pcm = {k: decode(v) for k, v in SRC.items()}
master = []
segments = []   # label, source, src_start, src_end, master_start
t = 0.0
for item in PLAN:
    if item[0] == "gap":
        n = int(item[1] * SR)
        master.extend([0] * n)
        t += item[1]
        continue
    label, src, a, b = item
    chunk = list(pcm[src][int(a * SR): int(b * SR)])
    # 15 ms fades so cuts never click
    f = int(0.015 * SR)
    for i in range(min(f, len(chunk))):
        g = i / f
        chunk[i] = int(chunk[i] * g)
        chunk[-1 - i] = int(chunk[-1 - i] * g)
    segments.append({"label": label, "src": src, "a": a, "b": b, "start": round(t, 3)})
    master.extend(chunk)
    t += len(chunk) / SR

wav = assets / "narracao-final.wav"
raw = struct.pack("<%dh" % len(master), *master)
subprocess.run(
    ["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
     "-c:a", "libmp3lame", "-b:a", "192k", str(assets / "narracao-final.mp3")],
    input=raw, check=True,
)

# loudness envelope at 15 fps for the mouth
fps = 15
win = SR // fps
env = []
for i in range(0, len(master), win):
    c = master[i:i + win]
    rms = math.sqrt(sum(x * x for x in c) / len(c)) / 32768
    db = 20 * math.log10(rms + 1e-9)
    env.append(max(0.0, min(1.0, (db + 42) / 28)))
env = [round((env[max(i - 1, 0)] + 2 * env[i] + env[min(i + 1, len(env) - 1)]) / 4, 2) for i in range(len(env))]

seg_video = {s["label"]: {"start": round(s["start"] + LEAD, 3),
                          "end": round(s["start"] + (s["b"] - s["a"]) + LEAD, 3)} for s in segments}
json.dump({"duration": round(t, 3), "lead": LEAD, "segments": segments, "video": seg_video, "envelope": env},
          open(out_json, "w"))
print("master", round(t, 2), "s")
for s in segments:
    print(f'  {s["label"]:6} video {s["start"] + LEAD:6.2f} -> {s["start"] + (s["b"] - s["a"]) + LEAD:6.2f}')
