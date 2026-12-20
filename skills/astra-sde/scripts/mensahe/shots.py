import json
import subprocess as sp
import sys
from os import environ
from pathlib import Path

import numpy as np

MEDIA = Path(environ["RECAP_MEDIA"])
P = "../02-Press.mp4"
S = "../../laman-loob-verdict-20261218/verdict-film/source/"
E = "../../padilla-civics-20261215/exchange/beauty.mp4"
A = "../v4/scratch/"
L = []


def shot(t, f, sec, box, speed=1, diss=0):
    """Record timeline seconds, source, in-point, (x,y,w,h), speed and dissolve frames."""
    if isinstance(f, int):
        f = S + str(f) + ".mp4"
    elif "/" not in f:
        f = (
            ("assets/" if (MEDIA / "assets" / (f + ".mp4")).is_file() else "../v10/assets/")
            + f
            + ".mp4"
        )
    L.append((round(t * 30), f, sec, box, speed, diss))


shot(0, P, 4.4, ("350-172*clip((t-0.7)/1.2,0,1)", 0, 930, 1256))
shot(3.50, A + "x8aauqi.mp4", 19.6, (440, 0, 550, 514), 1, 5)
shot(5.40, A + "tv5.mp4", 2.23, (0, 0, 1080, 692), 0.94)
shot(7.12, A + "xb7rwz2.mp4", 33.31, (272, 0, 588, 418), 0.86, 4)
shot(8.40, A + "x8aauqi.mp4", 54.02, (185, 0, 604, 504), 0.86, 3)
shot(10.08, "x9767ey", 37.59, (102, 0, 920, 478), 0.80, 3)
shot(11.68, "x8b3sg2", 4.60, (8, 0, 428, 472), 0.91)
shot(12.98, "x8b3sg2", 17.36, (110, 0, 430, 460), 0.89, 3)
shot(14.42, "x90l2qm-68", 7.5, (393, 0, 492, 510), 0.84, 5)
shot(15.45, "x90l2qm-68", 30.7, (432, 0, 440, 516), 0.78)
shot(17.48, "x92hoks", 17.52, (190, 0, 710, 470), 0.92, 3)
shot(19.6, "x95tzlu", 4.02, (405, 0, 454, 544))
shot(22.25, "x977pcq-60", 22.52, (356, 0, 502, 550))
shot(24.97, "x977pcq-60", 25.24, (380, 29, 418, 494))
shot(27.6, "../v6/refs/briefing.mp4", 12.75, (418, 0, 566, 546), 0.86, 3)
shot(30.05, "x9dkbto-121", 22.80, (388, 99, 514, 410), 1)
shot(31.13, "x9dkbto-121", 35.31, (378, 46, 502, 422), 0.86)
shot(32.18, "x9dkbto-121", 39.73, (442, 74, 392, 526), 1)
shot(33.55, "x9njsja-85", 16.24, (250, 15, 750, 493), 0.7, 3)
shot(34.95, "x9nk3py", 24, (18, 316, 324, 316), 0.70, 5)
shot(36.87, "xa9dpye", 25, (12, 284, 336, 324), 0.9)
shot(38.25, "xa9clj6-1460", 39.13, (388, 0, 504, 510), 0.88)
shot(40.10, "xb7nej2", 8.82, (320, 12, 524, 590))
shot(44.00, "../../laman-loob-verdict-20261218/mark.mp4", 21, (230, 54, 406, 308), 0.95, 4)
shot(45.48, E, 0.15, (558, 102, 774, 714), 0.84, 3)
shot(47.65, 5282, 4.60, (500, 0, 834, 934))
shot(48.55, 6824, 7.35, (548, 0, 790, 950))
shot(49.35, 14051, 2.2, (555, 0, 796, 950))
shot(50.17, 15990, 7.88, (530, 0, 856, 1000))
shot(53.01, "../01-Prayer.mp4", 2.34, (424, 0, 470, 510), 0.81, 5)
shot(54.32, "../03-GMA-Context.mp4", 6.42, (515, 0, 514, 510), 0.9)
shot(55.45, P, 9.25, ("62-62*clip((t-.12)/.7,0,1)", 0, 1256, 1256), 1, 4)
shot(56.90, P, 10.7, (0, 0, 1256, 1256), 0.5)
ENCORE = environ.get("MENSAHE_CUT") == "encore"
if ENCORE:
    # Freeze the actual press frame, then resolve the hand motif on the second chorus.
    shot(57.967, P, 11.233, (0, 0, 1256, 1256), 0)
    shot(59.867, "x9767ey", 38.85, (146, 0, 806, 466), 0.83)
    shot(61.40, "x97lsds", 36.64, (487, 0, 580, 516), 0.93)
    shot(62.13, "x97lsds", 38.84, (261, 105, 704, 406), 0.85)
    shot(63.03, A + "x8aauqi.mp4", 40.82, (378, 0, 616, 494), 0.85)
    shot(63.97, A + "x8aauqi.mp4", 51.38, (146, 0, 776, 502), 0.82)
    shot(64.93, "../v12/assets/x8bsziq.mp4", 33.58, (317, 134, 394, 378), 0.81, 3)
    shot(65.97, "../v12/assets/x8bsziq.mp4", 21.70, (605, 134, 412, 384), 0.81)
    shot(67.03, "../v12/assets/x97l7fm.mp4", 44.19, (404, 0, 768, 526), 0.89)
    shot(67.97, "../v6/refs/briefing.mp4", 16.05, (324, 102, 674, 445), 0.95)
    shot(68.87, "../01-Prayer.mp4", 0.18, (468, 18, 378, 462), 0.86)
    shot(69.93, P, 11.233, (0, 0, 1256, 1256), 0.5)
    shot(70.27, P, 11.40, ("516*clip(t/.69,0,1)", 0, 1256, 1256), 0.76)
    N = 2202
else:
    shot(58.30, P, 11.4, ("516*clip(t/.69,0,1)", 0, 1256, 1256), 0.76)
    N = 1839


def get(i, test=False):
    a, f, sec, (x, y, w, h), speed, diss = L[i]
    b = L[i + 1][0] if i + 1 < len(L) else N
    n = b - a
    hold = speed == 0
    if hold:
        speed = 1
    ht = 2 * round(360 * h / w)
    height = min(ht, 966)
    vf = f"setpts=(PTS-STARTPTS)/{speed},fps=30,crop={w}:{h}:'{x}':{y},scale=720:{ht}:flags=lanczos,crop=720:{height},setsar=1"
    montage = ENCORE and 1796 <= a < 2098
    if hold:
        vf += ",trim=end_frame=1,tpad=stop_mode=clone:stop_duration=3"
    if montage:
        if a < 2011:
            vf += ",eq=saturation=1.02:contrast=1.055,colorbalance=rh=.055:bm=-.050:rs=.016"
        else:
            vf += ",eq=saturation=.59:contrast=1.04,colorbalance=bh=.022:bs=.022"
        vf += f",scale=720:{height},setsar=1"
    if a >= 105 and a < 1590:
        vf += (
            ",eq=saturation="
            + ("0.93" if a < 432 else "0.60" if a < 1106 else "0.76")
            + ":contrast=1.03,colorbalance="
            + ("rh=.04:bm=-.055:rs=.02" if a < 432 else "bh=.016:bs=.019")
        )
    if test:
        vf += f",select='eq(n,{int(n * 0.50)})',scale=216:{round(height * 0.3)},pad=216:310:0:(oh-ih)/2"
    else:
        center = 612 if montage else 540
        vf += f",split[main][soft];[soft]scale=120:108,crop=60:108,gblur=sigma=9,eq=saturation=.66,lut=y='val*0.40+7',scale=720:1280[back];[back][main]overlay=0:{center}-h/2,setsar=1"
        if hold:
            # Keep the hand at frame left during the slow push.
            vf += ",scale=w='2*ceil(360*(1+0.063*(1-cos(PI*min(t/1.86,1)))/2))':h=-2:eval=frame:flags=bicubic,crop=720:1280:0:(ih-1280)*0.41,setsar=1"
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-threads",
        "3",
        "-ss",
        str(sec),
        "-i",
        str(MEDIA / f),
        "-filter_threads",
        "2",
        "-vf",
        vf,
        "-an",
        "-frames:v",
        str(1 if test else n),
        "-pix_fmt",
        "bgra",
        "-f",
        "rawvideo",
        "-",
    ]
    data = sp.check_output(cmd)
    if test:
        if not data:
            print("empty", i)
            return bytes(216 * 310 * 4)
        return data
    raw = np.frombuffer(data, np.uint8).reshape(-1, 1280, 720, 4)
    if len(raw) != n:
        raise ValueError((i, f, n, len(raw)))
    return raw


if __name__ == "__main__":
    if "test" in sys.argv:
        d = b"".join(get(i, True) for i in range(len(L)))
        sp.run(
            "ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgra -s 216x310 -i - -vf tile=6x8:padding=3 -frames:v 1 -q:v 2 work/select.jpg".split(),
            input=d,
            check=True,
        )
    else:
        Path("work/timing.json").write_text(json.dumps(L, indent=1))
        prev = None
        for i, (start, path, sec, box, speed, diss) in enumerate(L):
            raw = get(i)
            for j, x in enumerate(raw):
                if j < diss and prev is not None:
                    a = (j + 1) / (diss + 1)
                    x = (prev * (1 - a) + x * a).astype("uint8")
                sys.stdout.buffer.write(x.data)
            prev = raw[-1].copy()
            del raw
