import re
import subprocess as sp
from os import environ
from pathlib import Path

import numpy as np

from shots import ENCORE, N

MEDIA = Path(environ["RECAP_MEDIA"])
R = 48000


def read(src, t, d):
    raw = sp.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-ss",
            str(t),
            "-i",
            str(MEDIA / src),
            "-vn",
            "-t",
            str(d),
            "-ac",
            "2",
            "-ar",
            str(R),
            "-f",
            "f32le",
            "-",
        ]
    )
    x = np.frombuffer(raw, "<f4").reshape(-1, 2).copy()
    return np.pad(x, ((0, max(0, round(d * R) - len(x))), (0, 0)))[: round(d * R)]


def loud(x):
    a = (
        sp.run(
            "ffmpeg -hide_banner -nostats -f f32le -ar 48000 -ac 2 -i - -af ebur128=peak=true -f null -".split(),
            input=x.astype("<f4").tobytes(),
            capture_output=True,
            check=True,
        )
        .stderr.decode()
        .split("Summary:")[-1]
    )
    return float(re.search(r"I:\s*(-?[.0-9]+) LUFS", a)[1])


def db(v):
    return 10 ** (v / 20)


def env(x, points):
    return x * np.interp(np.arange(len(x)) / R, *zip(*points))[:, None]


def fade(x):
    return env(x, [(0, 0), (0.007, 1), (len(x) / R - 0.009, 1), (len(x) / R, 0)])


def put(x, dest, t):
    a = round(t * R)
    dest[a : a + len(x)] += x


D = N / 30


def build():
    mix = np.zeros((N * 1600, 2))

    def stem(f, src, t, d, lu, points):
        x = read(f, src, d)
        x = env(x, points)
        put(x * db(lu - loud(x)), mix, t)

    p = "../02-Press.mp4"
    stem(p, 4.4, 0, 3.5, -14.7, [(0, 0), (0.012, 1), (2.35, 1), (3.43, 0)])
    stem(
        "../v4/scratch/tv5.mp4",
        0,
        3.5,
        3.84,
        -14.8,
        [(0, 0), (0.05, 0.74), (0.31, 1), (1.8, 1), (2.24, 0.45), (2.7, 0.09), (3.81, 0)],
    )
    stem("../v10/assets/x95tzlu.mp4", 4.22, 19.8, 2.42, -14, [(0, 0), (0.19, 1), (2.19, 1), (2.41, 0)])
    stem("assets/x977pcq-60.mp4", 22.68, 22.41, 4.97, -14.7, [(0, 0), (0.14, 1), (4.78, 1), (4.96, 0)])
    stem("assets/xb7nej2.mp4", 8.91, 40.19, 3.41, -14.8, [(0, 0), (0.064, 1), (3.29, 1), (3.41, 0)])
    stem(p, 8.74, 54.94, 1.96, -32, [(0, 0), (0.2, 0.7), (1.67, 0.48), (1.96, 0)])
    stem(p, 11.4, 70.27 if ENCORE else 58.3, 1.37, -30.0, [(0, 0), (0.25, 0.7), (0.72, 1), (1.33, 0)])
    song = "../v8/scratch/sienna0.m4a"
    cue = 5.95
    wave = read(song, 0, D - cue)

    def reprise(t, offset, d):
        a = round((t - cue) * R)
        x = read(song, offset, D - t)
        n = round(d * R)
        k = np.linspace(0, np.pi / 2, n)[:, None]
        wave[a : a + n] = wave[a : a + n] * np.cos(k) + x[:n] * np.sin(k)
        wave[a + n :] = x[n:]

    reprise(33.55, 13.68, 0.26)
    reprise(47.67, 0, 0.19)
    levels = [
        (5.95, 0),
        (5.98, 1),
        (18.9, 1),
        (19.84, 0.18),
        (21.89, 0.18),
        (22.17, 0.30),
        (22.46, 0.17),
        (27.04, 0.19),
        (27.74, 1),
        (39.62, 1),
        (40.16, 0.14),
        (43.54, 0.14),
        (44.15, 1),
        (56.9, 0.98),
    ]
    if ENCORE:
        reprise(59.76, 0, 0.17)
        levels.extend(
            [
                (58.82, 0.92),
                (59.68, 0.72),
                (59.99, 1.04),
                (69.35, 1.04),
                (71.76, 0.92),
                (72.55, 0.52),
                (73.36, 0),
            ]
        )
    else:
        levels.extend([(59.92, 0.7), (61.24, 0)])
    wave = env(wave, [(t - cue, g) for t, g in levels])
    put(wave * db(-15 - loud(wave)), mix, cue)
    gain = -14.3 - loud(mix)
    sp.run(
        "ffmpeg -y -v error -f f32le -ar 48000 -ac 2 -i - -af".split()
        + [
            f"volume={gain}dB,alimiter=limit=0.68:attack=4:release=75:level=0:latency=1",
            "-c:a",
            "pcm_s24le",
            "work/score.wav",
        ],
        input=mix.astype("<f4").tobytes(),
        check=True,
    )


if __name__ == "__main__":
    build()
