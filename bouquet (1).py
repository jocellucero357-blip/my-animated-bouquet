import math
import os
import random
import shutil
import sys
import time

TO_NAME = os.getenv("BOUQUET_TO", "THE LOVE OF MY LIFE, MY FELLY")
FROM_NAME = os.getenv("BOUQUET_FROM", "JOCEL IGOP")
SIGNATURE = os.getenv("BOUQUET_SIGNATURE", "MERRY CHRISTMAS, MY LOVE")
MESSAGE = os.getenv("BOUQUET_MESSAGE", "I WANT TO KEEP YOU FOREVER IN MY LIFE")
MESSAGE2 = os.getenv("BOUQUET_MESSAGE2", "IF YOU LET ME, CAN WE TRY AGAIN?")

FPS = 26
SPIN = 0.10        # gipas pason sa tuypok ni siya
TILT = 0.30        # atong view sa taas
CAM = 3.0          # distansya sa cam
HEART = "\u2665"
SHADE = ".:-=+*%@"
RESET = "\033[0m"

DAISY_WHITE = [244, 248, 251, 254, 255, 231]
ASTER = [54, 97, 134, 140, 183, 189]
ROSE_RED = [52, 88, 125, 161, 197, 204, 211]
ROSE_BLUSH = [95, 132, 175, 181, 217, 224, 231]
ROSE_PEACH = [130, 166, 172, 209, 215, 216, 223]
ROSE_LAV = [54, 97, 103, 140, 147, 183, 189]
SUN_PETAL = [130, 172, 178, 214, 220, 227]
SUN_CORE = [52, 58, 94, 94, 130, 136]
GOLD_CORE = [94, 136, 178, 214, 220]
SAKURA = [132, 168, 175, 212, 218, 224, 231]
LILY = [89, 125, 161, 205, 211, 218, 229]
TULIP_RED = [52, 88, 124, 160, 196, 203]
TULIP_YELLOW = [136, 178, 214, 220, 226, 229]
LAV_SPRIG = [97, 103, 140, 146, 183, 189]
BLUE = [18, 19, 25, 32, 69, 111, 153]
LEAF = [22, 23, 29, 35, 65, 71, 108]
PAPER = [95, 132, 168, 174, 211, 217, 224]
RIBBON = [88, 124, 160, 196, 203]
HEART_COLORS = [161, 204, 205, 211, 218]

L = (0.49, 0.6, 0.63)
points = []  # (x, y, z, nx, ny, nz, palette, tone, delay, anchor)


def norm(v):
    m = math.sqrt(sum(a * a for a in v)) or 1.0
    return tuple(a / m for a in v)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def add(p, n, pal, tone=0.0, delay=0.0, anchor=None):
    points.append((*p, *n, pal, tone, delay, anchor or p))


def make_flower(kind, pos, axis, pal, R, delay):
    axis = norm(axis)
    helper = (0, 1, 0) if abs(axis[1]) < 0.9 else (1, 0, 0)
    u = norm(cross(helper, axis))
    v = norm(cross(axis, u))

    def put(r, ph, h, colors, tone=0.0, tilt=0.6):
        c, s = math.cos(ph), math.sin(ph)
        p = tuple(pos[i] + (u[i] * c + v[i] * s) * r + axis[i] * h for i in range(3))
        n = norm(tuple(axis[i] + (u[i] * c + v[i] * s) * tilt * r / R for i in range(3)))
        add(p, n, colors, tone, delay, pos)

    if kind == "hydrangea":
        rnd = random.Random(int(delay * 1000))
        for _ in range(22):
            a, d = rnd.uniform(0, 2 * math.pi), R * math.sqrt(rnd.random())
            h = R * 0.6 * (1 - (d / R) ** 2)
            for j in range(16):
                q = a + (j % 4) * math.pi / 2
                e = 0.015 + 0.012 * (j // 4)
                add(tuple(pos[i] + u[i] * (d * math.cos(a) + e * math.cos(q))
                          + v[i] * (d * math.sin(a) + e * math.sin(q))
                          + axis[i] * h for i in range(3)),
                    axis, pal, rnd.uniform(-0.2, 0.2), delay, pos)
        return

    for ri in range(1, 13):
        t = ri / 12
        for k in range(48):
            ph = k * 2 * math.pi / 48
            if kind == "rose":
                r = R * t * (0.92 + 0.08 * math.cos(5 * ph))
                swirl = math.sin(3 * ph + t * 16)
                put(r, ph, R * (0.75 - 0.6 * t * t) + 0.02 * swirl, pal, 0.22 * swirl)
            elif kind == "tulip":
                lip = 1 + 0.18 * max(0, math.cos(3 * ph)) * t ** 4
                put(R * math.sin(t * 2.3), ph, R * 1.7 * t * lip, pal,
                    0.15 * math.cos(3 * ph), 1.4)
            else:
                if kind == "sakura":
                    reach = 0.6 + 0.4 * abs(math.sin(2.5 * ph)) ** 0.5
                    core, cpal = 0.2, GOLD_CORE
                elif kind == "lily":
                    reach = 0.3 + 0.7 * abs(math.cos(3 * ph)) ** 1.6
                    core, cpal = 0.15, GOLD_CORE
                else:  
                    reach = 0.5 + 0.5 * abs(math.cos(6 * ph)) ** 1.2
                    core, cpal = (0.45, SUN_CORE) if kind == "sun" else (0.3, GOLD_CORE)
                if t <= core:
                    put(R * t, ph, R * 0.2, cpal, 0.2 * ((ri + k) % 2) - 0.1)
                else:
                    put(R * t * reach, ph, R * 0.35 * t * t, pal)


def build():
    rnd = random.Random(21)
    # IYANG FAV NGA FLOWERS GURO, OR SOME ANI
    flowers = ([("rose", p, 0.27) for p in (ROSE_RED, ROSE_BLUSH, ROSE_RED, ROSE_PEACH, ROSE_RED, ROSE_LAV)]
               + [("sun", SUN_PETAL, 0.32)] * 5
               + [("lily", LILY, 0.29)] * 3 + [("lily", DAISY_WHITE, 0.29)] * 2
               + [("daisy", ASTER, 0.13)] * 3
               + [("hydrangea", BLUE, 0.13)] * 2)
    rnd.shuffle(flowers)

    
    n = len(flowers)
    for i, (kind, pal, R) in enumerate(flowers):
        y = 1 - 0.85 * (i + 0.5) / n
        c = math.sqrt(1 - y * y)
        a = i * 2.39996
        d = (c * math.cos(a), y, c * math.sin(a))
        pos = (d[0] * 1.05, 0.2 + d[1] * 0.7, d[2] * 0.9)
        make_flower(kind, pos, d, pal, R, 0.4 + i * 0.09)

        for j in range(30): 
            t = j / 30
            add((pos[0] * t * 0.8, -0.65 + (pos[1] + 0.65) * t, pos[2] * t * 0.8),
                (0, 0, 1), LEAF)

    for i in range(1100): 
        a, y = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.15, 0.9)
        c = math.sqrt(1 - y * y) * 0.75
        d = (c * math.cos(a), y, c * math.sin(a))
        add((d[0], 0.15 + y * 0.7, d[2]), norm(d), LEAF, rnd.uniform(-0.25, 0.25))

    for i in range(60): 
        t = i / 59
        for k in range(100):
            a = k * 2 * math.pi / 100
            y = -0.85 + t * (1.15 + 0.1 * math.cos(7 * a))
            r = 0.07 + 0.68 * t
            fold = 0.2 * math.sin(9 * a)
            add((r * math.cos(a), y, r * math.sin(a)),
                norm((math.cos(a), -0.45, math.sin(a))), PAPER, fold)

    for i in range(7):  
        y = -0.78 + i * 0.018
        r = 0.07 + 0.68 * (y + 0.85) / 1.15 + 0.02
        for k in range(120):
            a = k * 2 * math.pi / 120
            add((r * math.cos(a), y, r * math.sin(a)),
                (math.cos(a), 0, math.sin(a)), RIBBON, 0.1)

    for i in range(14): 
        a = i * 2.39996
        reach = rnd.uniform(0.25, 0.85)
        top = rnd.uniform(1.15, 1.45)
        pal = (LAV_SPRIG, ROSE_BLUSH, DAISY_WHITE)[i % 3]
        for j in range(16):
            t = j / 15
            r = reach * (0.6 + 0.4 * t)
            add((r * math.cos(a) + 0.025 * (j % 2), 0.6 + (top - 0.6) * t,
                 r * math.sin(a)), (0, 0, 1), pal, rnd.uniform(-0.3, 0.3))

    for j in range(30):  
        y = -0.85 - 0.5 * j / 29
        for k in range(16):
            a = k * math.pi / 8
            add((0.09 * math.cos(a), y, 0.09 * math.sin(a)),
                (math.cos(a), 0, math.sin(a)), LEAF, 0.15 * (j % 2))


def pop(x):
    x = min(1.0, max(0.0, x)) - 1
    return 1 + 2.70158 * x ** 3 + 1.70158 * x ** 2


def render(t, cols, rows, hearts):
    screen = [[None] * cols for _ in range(rows)]
    depth = [[-1e9] * cols for _ in range(rows)]
    art_rows = rows - 5
    k = min(art_rows / 2.9, cols / 5.2)
    ca, sa = math.cos(t * SPIN), math.sin(t * SPIN)
    ct, st = math.cos(TILT), math.sin(TILT)

    for x, y, z, nx, ny, nz, pal, tone, delay, anchor in points:
        if delay:
            s = pop((t - delay) / 0.8)
            if s <= 0:
                continue
            x, y, z = (anchor[i] + (p - anchor[i]) * s for i, p in enumerate((x, y, z)))
        xr, zr = x * ca + z * sa, -x * sa + z * ca
        yr, zr = y * ct - zr * st, y * st + zr * ct
        scale = k * CAM / (CAM - zr)
        col = int(cols / 2 + xr * scale * 2)
        row = int(2 + art_rows / 2 - yr * scale)
        if 0 <= col < cols and 0 <= row < rows and zr > depth[row][col]:
            depth[row][col] = zr
            nxr, nzr = nx * ca + nz * sa, -nx * sa + nz * ca
            nyr, nzr = ny * ct - nzr * st, ny * st + nzr * ct
            light = 0.34 + 0.66 * abs(nxr * L[0] + nyr * L[1] + nzr * L[2]) + tone
            light = min(0.999, max(0.0, light))
            screen[row][col] = (SHADE[int(light * len(SHADE))], pal[int(light * len(pal))])

    stars = random.Random(5)
    for _ in range(cols * rows // 45):
        col, row = stars.randrange(cols), stars.randrange(rows)
        phase = stars.uniform(0, 6.3)
        glow = math.sin(t * 2 + phase)
        if screen[row][col] is None and glow > -0.4:
            screen[row][col] = ("+" if glow > 0.9 else ".", 255 if glow > 0.5 else 242)

    for hx, hy, speed, color in hearts:  # falling hearts
        col, row = int(hx * cols), int((hy + t * speed) % 1 * rows)
        if screen[row][col] is None:
            screen[row][col] = (HEART, color)

    def write(row, text, color, typed_from):
        shown = text[:max(0, int((t - typed_from) * 28))]
        start = max(0, (cols - len(text)) // 2)
        for i, ch in enumerate(shown[:cols]):
            screen[row][start + i] = (ch, color)

    write(0,  f"FOR {TO_NAME} {HEART}" , 260, 0.2)
    write(rows - 4, f"{HEART} {MESSAGE} {HEART}", 230, 1.5)
    write(rows - 3, f"{HEART} {MESSAGE2} {HEART}", 204, 1.5)
    write(rows - 2, SIGNATURE, 220, 2.0)
    write(rows - 1, f"From: {FROM_NAME}", 218, 3.0)

    lines = []
    for line in screen:
        out, last = [], None
        for cell in line:
            if cell is None:
                out.append(" ")
                continue
            ch, color = cell
            if color != last:
                out.append(f"\033[38;5;{color}m")
                last = color
            out.append(ch)
        lines.append("".join(out) + RESET)
    return "\n".join(lines)


def main():
    os.system("")  
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    build()
    rnd = random.Random(7)
    hearts = [(rnd.random(), rnd.random(), rnd.uniform(0.04, 0.12), rnd.choice(HEART_COLORS))
              for _ in range(16)]
    start = time.time()
    sys.stdout.write("\033[?1049h\033[?25l")
    try:
        while True:
            frame_start = time.time()
            size = shutil.get_terminal_size((100, 36))
            cols, rows = max(40, size.columns - 1), max(20, size.lines - 1)
            sys.stdout.write("\033[H\033[2J" if frame_start - start < 0.2 else "\033[H")
            sys.stdout.write(render(frame_start - start, cols, rows, hearts))
            sys.stdout.flush()
            time.sleep(max(0, 1 / FPS - (time.time() - frame_start)))
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write(RESET + "\033[?25h\033[?1049l")


if __name__ == "__main__":
    main()
