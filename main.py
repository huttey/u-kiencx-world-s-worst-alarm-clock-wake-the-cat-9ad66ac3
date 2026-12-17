#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Caption-free gag, drawn with a hand rasterizer (stdlib only, no PIL):
an exhausted alarm clock blasts a megaphone at a huge orange cat, and the
cat -- still fast asleep, one paw over its ear -- lazily presses the
snooze button on top of the clock's head. 2x supersampled, hand PNG encoder.
"""
import math, os, struct, sys, zlib

SS = 2
W = H = 1024
SW = W * SS
buf = bytearray(SW * SW * 3)

# palette
INK    = (58, 38, 48)
WALL_T = (255, 214, 165)
WALL_B = (255, 183, 140)
FLOOR  = (176, 106, 84)
RUG    = (146, 64, 84)
CREAM  = (255, 246, 224)
TEAL   = (24, 148, 155)
TEAL_D = (16, 108, 118)
RED    = (226, 66, 66)
RED_D  = (178, 42, 52)
YELLOW = (255, 198, 64)
ORANGE = (246, 141, 44)
ORANGE_D = (214, 104, 28)
ORANGE_L = (255, 178, 92)
PINK   = (255, 150, 160)
BLANKET = (64, 120, 178)
BLANKET_D = (46, 92, 148)
WOOD   = (140, 84, 58)
WHITE  = (255, 255, 255)
SKY    = (255, 226, 150)
SUN    = (255, 176, 48)

def px(x, y, c):
    if 0 <= x < SW and 0 <= y < SW:
        i = (y * SW + x) * 3
        buf[i], buf[i+1], buf[i+2] = c

def bbox(x0, y0, x1, y1):
    return (max(0, int(x0*SS)), max(0, int(y0*SS)),
            min(SW-1, int(x1*SS)+1), min(SW-1, int(y1*SS)+1))

def ellipse(cx, cy, rx, ry, c, rot=0.0):
    r = max(rx, ry)
    x0, y0, x1, y1 = bbox(cx-r, cy-r, cx+r, cy+r)
    co, si = math.cos(rot), math.sin(rot)
    for y in range(y0, y1+1):
        fy = (y+0.5)/SS - cy
        for x in range(x0, x1+1):
            fx = (x+0.5)/SS - cx
            u = fx*co + fy*si
            v = -fx*si + fy*co
            if (u/rx)**2 + (v/ry)**2 <= 1.0:
                px(x, y, c)

def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)

def ring(cx, cy, rx, ry, thick, c, rot=0.0, a0=None, a1=None):
    r = max(rx, ry) + thick
    x0, y0, x1, y1 = bbox(cx-r, cy-r, cx+r, cy+r)
    co, si = math.cos(rot), math.sin(rot)
    for y in range(y0, y1+1):
        fy = (y+0.5)/SS - cy
        for x in range(x0, x1+1):
            fx = (x+0.5)/SS - cx
            u = fx*co + fy*si
            v = -fx*si + fy*co
            d = math.sqrt((u/rx)**2 + (v/ry)**2)
            if abs(d-1.0) * min(rx, ry) <= thick/2:
                if a0 is not None:
                    ang = math.degrees(math.atan2(v/ry, u/rx))
                    if not (a0 <= ang <= a1):
                        continue
                px(x, y, c)

def capsule(xa, ya, xb, yb, w, c):
    r = w/2
    x0, y0, x1, y1 = bbox(min(xa, xb)-r, min(ya, yb)-r, max(xa, xb)+r, max(ya, yb)+r)
    dx, dy = xb-xa, yb-ya
    L2 = dx*dx + dy*dy or 1
    for y in range(y0, y1+1):
        fy = (y+0.5)/SS
        for x in range(x0, x1+1):
            fx = (x+0.5)/SS
            t = max(0.0, min(1.0, ((fx-xa)*dx + (fy-ya)*dy)/L2))
            if (fx-(xa+t*dx))**2 + (fy-(ya+t*dy))**2 <= r*r:
                px(x, y, c)

def poly(pts, c, grow=0):
    if grow:
        cx = sum(p[0] for p in pts)/len(pts)
        cy = sum(p[1] for p in pts)/len(pts)
        pts = [(cx+(p[0]-cx)*(1+grow), cy+(p[1]-cy)*(1+grow)) for p in pts]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0, x1, y1 = bbox(min(xs), min(ys), max(xs), max(ys))
    n = len(pts)
    for y in range(y0, y1+1):
        fy = (y+0.5)/SS
        for x in range(x0, x1+1):
            fx = (x+0.5)/SS
            inside = False
            j = n-1
            for i in range(n):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > fy) != (yj > fy) and fx < (xj-xi)*(fy-yi)/(yj-yi)+xi:
                    inside = not inside
                j = i
            if inside:
                px(x, y, c)

def rrect(xa, ya, xb, yb, r, c):
    x0, y0, x1, y1 = bbox(xa, ya, xb, yb)
    for y in range(y0, y1+1):
        fy = (y+0.5)/SS
        for x in range(x0, x1+1):
            fx = (x+0.5)/SS
            qx = max(xa+r, min(xb-r, fx)); qy = max(ya+r, min(yb-r, fy))
            if (fx-qx)**2 + (fy-qy)**2 <= r*r:
                px(x, y, c)

def outlined_ellipse(cx, cy, rx, ry, c, rot=0.0, ow=7):
    ellipse(cx, cy, rx+ow, ry+ow, INK, rot)
    ellipse(cx, cy, rx, ry, c, rot)

def outlined_poly(pts, c, grow=0.045):
    poly(pts, INK, grow)
    poly(pts, c)

# ---------------- scene ----------------
def draw():
    # wall gradient + floor
    for y in range(SW):
        fy = y/SS
        if fy < 820:
            t = fy/820
            c = tuple(int(WALL_T[i]+(WALL_B[i]-WALL_T[i])*t) for i in range(3))
        else:
            c = FLOOR
        row = bytes(c) * SW
        buf[y*SW*3:(y+1)*SW*3] = row
    ellipse(512, 935, 470, 78, RUG)
    ellipse(512, 935, 400, 58, (164, 82, 102))

    # arched sunrise window, top right: morning is HERE and cat does not care
    rrect(742, 62, 962, 330, 90, INK)
    rrect(752, 72, 952, 320, 82, SKY)
    circle(852, 238, 62, SUN)
    capsule(852, 72, 852, 320, 12, WOOD)
    capsule(752, 196, 952, 196, 12, WOOD)

    # ---- bed ----
    rrect(370, 640, 1000, 900, 36, INK)          # frame shadow edge
    rrect(378, 648, 992, 892, 32, WOOD)
    rrect(378, 648, 992, 760, 32, CREAM)         # mattress / sheet
    # pillow under cat head
    outlined_ellipse(610, 618, 215, 72, WHITE, rot=-0.06)
    ellipse(610, 612, 190, 56, (255, 250, 238), rot=-0.06)
    # blanket over cat's lower body (drawn later partly) base
    rrect(640, 720, 992, 892, 30, BLANKET)
    for i in range(5):
        capsule(690+i*64, 735, 670+i*64, 880, 10, BLANKET_D)

    # ---- cat body (hero, right) ----
    # tail curling off bed edge with stripes
    capsule(920, 700, 972, 820, 62, INK)
    capsule(920, 700, 972, 820, 48, ORANGE)
    capsule(946, 762, 982, 752, 16, ORANGE_D)
    capsule(958, 806, 990, 798, 16, ORANGE_D)
    # big round body
    outlined_ellipse(752, 640, 252, 188, ORANGE, rot=-0.08)
    ellipse(752, 700, 168, 118, (255, 214, 160), rot=-0.08)   # belly
    # back stripes
    for dx, dy, ln in ((-150, -120, 54), (-60, -152, 62), (40, -158, 62), (140, -128, 54)):
        capsule(752+dx, 640+dy, 752+dx+14, 640+dy+ln, 20, ORANGE_D)
    # hind paw with toe beans, flopped toward viewer
    outlined_ellipse(880, 812, 86, 54, ORANGE_L, rot=0.25)
    for dx, dy in ((-38, -8), (0, -20), (38, -8)):
        ellipse(880+dx, 812+dy, 15, 19, PINK, rot=0.25)
    ellipse(880, 828, 26, 18, PINK, rot=0.25)

    # ---- clock (left), leaning in, exhausted ----
    # legs + shoes
    capsule(215, 585, 185, 700, 34, INK); capsule(215, 585, 185, 700, 22, TEAL_D)
    capsule(360, 585, 405, 700, 34, INK); capsule(360, 585, 405, 700, 22, TEAL_D)
    outlined_ellipse(172, 716, 58, 26, RED)
    outlined_ellipse(420, 716, 58, 26, RED)
    # bells (bent / drooping) behind head
    outlined_ellipse(168, 268, 78, 58, YELLOW, rot=-0.55)
    outlined_ellipse(402, 252, 78, 58, YELLOW, rot=0.75)   # right bell flopped over
    capsule(205, 320, 235, 368, 26, INK)
    capsule(365, 305, 345, 360, 26, INK)
    circle(150, 232, 20, RED_D)   # bell clappers
    circle(438, 292, 20, RED_D)
    # motion lines by bells
    for (xa, ya, xb, yb) in ((70, 210, 118, 238), (58, 300, 112, 302),
                              (478, 180, 440, 222), (500, 262, 452, 272)):
        capsule(xa, ya, xb, yb, 13, INK)
    # body / face
    outlined_ellipse(288, 448, 182, 182, TEAL)
    ellipse(288, 448, 150, 150, CREAM)
    ring(288, 448, 150, 150, 8, TEAL_D)
    # tick marks only -- no numerals, ever
    for k in range(12):
        a = math.radians(k*30)
        big = (k % 3 == 0)
        r1 = 118 if big else 128
        capsule(288+math.cos(a)*r1, 448+math.sin(a)*r1,
                288+math.cos(a)*140, 448+math.sin(a)*140, 13 if big else 8, INK)
    # hands: long hand up (on the hour!), short hand at seven-ish
    capsule(288, 448, 288, 348, 16, INK)
    capsule(288, 448, 232, 502, 20, INK)
    circle(288, 448, 17, RED); circle(288, 448, 17, RED)
    ring(288, 448, 17, 17, 6, INK)
    # exhausted face: eyes squeezed / twitching, looking right at the cat
    # left eye: heavy half-lid
    ellipse(228, 408, 30, 34, WHITE); ring(228, 408, 30, 34, 7, INK)
    circle(240, 416, 13, INK)
    poly([(192, 372), (264, 382), (264, 408), (192, 398)], TEAL)  # drooping lid
    capsule(192, 398, 264, 408, 9, INK)
    # right eye: wide, horrified, pupil tiny and aimed at paw
    ellipse(348, 402, 32, 40, WHITE); ring(348, 402, 32, 40, 7, INK)
    circle(364, 390, 10, INK)
    # raised wobbly brows
    capsule(196, 348, 256, 336, 12, INK)
    capsule(318, 332, 378, 344, 12, INK)
    # open wailing mouth below the hands
    outlined_ellipse(292, 548, 44, 34, (120, 36, 48))
    ellipse(292, 566, 30, 16, PINK)  # tongue
    # sweat drops flying
    for (x, y, s) in ((128, 420, 22), (452, 400, 18), (120, 520, 16)):
        poly([(x, y-s), (x+s*0.62, y+s*0.5), (x-s*0.62, y+s*0.5)], (96, 190, 235))
        circle(x, y+s*0.42, s*0.6, (96, 190, 235))

    # snooze button on top of clock head (the target of the punchline):
    # extra wide so red ends peek out from under the cat's paw
    rrect(186, 252, 390, 306, 24, INK)
    rrect(194, 260, 382, 300, 20, RED)
    ellipse(288, 268, 60, 9, (255, 140, 140))
    # other arm dangling, holding a spent feather (failed tool #2)
    capsule(128, 520, 84, 636, 36, INK); capsule(128, 520, 84, 636, 24, TEAL_D)
    circle(82, 648, 28, TEAL); ring(82, 648, 28, 28, 7, INK)
    # one big pink feather, drooping -- tickling already failed
    outlined_ellipse(112, 722, 24, 60, PINK, rot=0.35)
    capsule(84, 664, 136, 776, 7, (200, 90, 110))
    for t in range(5):
        capsule(98+t*7, 692+t*16, 76+t*7, 676+t*16, 6, (255, 190, 198))
        capsule(98+t*7, 692+t*16, 124+t*7, 678+t*16, 6, (255, 190, 198))

    # ---- cat head (overlapping megaphone blast, unbothered) ----
    # ears
    outlined_poly([(478, 428), (452, 300), (566, 362)], ORANGE)
    outlined_poly([(700, 362), (812, 296), (790, 436)], ORANGE)
    poly([(486, 402), (472, 336), (534, 374)], PINK)
    poly([(722, 374), (782, 332), (772, 408)], PINK)
    outlined_ellipse(634, 492, 176, 158, ORANGE)
    # forehead stripes
    for dx in (-56, 0, 56):
        capsule(634+dx, 352, 634+dx, 402, 18, ORANGE_D)
    # muzzle
    ellipse(634, 568, 104, 72, (255, 224, 178))
    # blissfully closed eyes: happy downward arcs
    ring(556, 492, 40, 34, 13, INK, a0=15, a1=165)
    ring(712, 492, 40, 34, 13, INK, a0=15, a1=165)
    # nose + contented smile + tiny fang
    poly([(612, 540), (656, 540), (634, 564)], PINK)
    ring(606, 566, 30, 24, 10, INK, a0=20, a1=150)
    ring(662, 566, 30, 24, 10, INK, a0=30, a1=160)
    poly([(648, 588), (666, 588), (657, 612)], WHITE)
    # cheek blush
    ellipse(508, 552, 30, 17, (255, 166, 140))
    ellipse(760, 552, 30, 17, (255, 166, 140))
    # whiskers
    for (xa, ya, xb, yb) in ((540, 556, 446, 536), (542, 582, 452, 590),
                             (728, 556, 822, 536), (726, 582, 816, 590)):
        capsule(xa, ya, xb, yb, 7, INK)
    # snore bubbles drifting from nose (no letters, just bubbles)
    for (x, y, r) in ((560, 470, 16), (520, 408, 24), (492, 330, 34)):
        ring(x, y, r, r, 7, (150, 205, 240))
        circle(x-r*0.35, y-r*0.35, max(4, r*0.22), WHITE)
    # paw clamped over right ear against the noise
    outlined_ellipse(806, 438, 56, 46, ORANGE_L, rot=0.5)
    for dx in (-24, 0, 24):
        capsule(806+dx, 410, 806+dx+8, 436, 8, ORANGE_D)

    # blanket draped over the cat's lower body, front of bed
    rrect(600, 798, 992, 892, 28, BLANKET)
    capsule(600, 810, 992, 810, 12, BLANKET_D)
    for i in range(5):
        capsule(672+i*68, 826, 656+i*68, 880, 10, BLANKET_D)
    # hind paw re-drawn on top of blanket edge
    outlined_ellipse(880, 812, 86, 54, ORANGE_L, rot=0.25)
    for dx, dy in ((-38, -8), (0, -20), (38, -8)):
        ellipse(880+dx, 812+dy, 15, 19, PINK, rot=0.25)
    ellipse(880, 828, 26, 18, PINK, rot=0.25)

    # ---- THE PUNCHLINE: long lazy paw pressing snooze, eyes still shut ----
    # curved two-segment arm arcing OVER the clock face (eye stays visible)
    capsule(505, 590, 448, 368, 80, INK)
    capsule(505, 590, 448, 368, 62, ORANGE)
    capsule(448, 368, 348, 268, 80, INK)
    capsule(448, 368, 348, 268, 62, ORANGE)
    capsule(478, 492, 446, 444, 18, ORANGE_D)   # arm stripe
    # paw lands on the button, wide red button peeking out all around it
    outlined_ellipse(300, 244, 66, 42, ORANGE_L, rot=-0.25)
    for dx, dy in ((-36, 2), (-10, -8), (16, -6)):
        ellipse(300+dx, 244+dy, 15, 11, PINK, rot=-0.25)  # toe beans on button
    # little "pressed" motion ticks around button
    for (xa, ya, xb, yb) in ((200, 220, 180, 190), (382, 216, 404, 188)):
        capsule(xa, ya, xb, yb, 11, INK)

    # ---- clock arm + megaphone in the FOREGROUND, blasting the cat ----
    # (drawn after the cat so the blast is never hidden behind the hero)
    capsule(432, 566, 478, 646, 38, INK); capsule(432, 566, 478, 646, 26, TEAL_D)
    outlined_poly([(462, 606), (598, 532), (598, 724), (462, 682)], RED)
    ellipse(598, 628, 27, 96, INK)
    ellipse(598, 628, 19, 84, YELLOW)
    ellipse(598, 628, 10, 56, RED_D)
    circle(468, 648, 31, TEAL)  # hand gripping the handle
    ring(468, 648, 31, 31, 7, INK)
    # sound arcs slamming into the cat's belly -- zero effect
    for r in (46, 84, 122):
        ring(614, 628, r, r, 14, RED, a0=-40, a1=40)

    # failed tools litter, sparse on floor: tipped spray bottle + cymbals
    outlined_poly([(120, 872), (196, 872), (186, 812), (130, 812)], (96, 190, 235))
    rrect(128, 832, 188, 856, 6, WHITE)   # blank label band, no text
    capsule(158, 812, 158, 782, 20, INK)
    capsule(158, 782, 206, 772, 16, RED)
    capsule(196, 786, 178, 818, 10, RED)  # trigger
    outlined_ellipse(300, 896, 62, 18, YELLOW)
    circle(300, 888, 14, RED_D)   # cymbal dome knobs
    outlined_ellipse(392, 908, 52, 15, YELLOW)
    circle(392, 901, 12, RED_D)
    # stray feathers
    for (x, y, rot) in ((560, 900, 0.4), (640, 922, -0.3)):
        ellipse(x, y, 42, 13, WHITE, rot=rot)
        capsule(x-38, y+8, x+38, y-8, 5, (200, 200, 210))

def encode_png(path):
    # box downsample 2x -> 1024
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y*SS+dy)*SW + x*SS)*3
                for dx in range(SS):
                    i = base + dx*3
                    r += buf[i]; g += buf[i+1]; b += buf[i+2]
            n = SS*SS
            raw += bytes((r//n, g//n, b//n))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    draw()
    print(out, encode_png(out))
