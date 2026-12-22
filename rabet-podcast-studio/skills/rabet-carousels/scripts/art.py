"""Simple brand drawings for the carousels: every function returns SVG for a 952x440 canvas, first item on the RIGHT (RTL).
A step picks one with {"type": "<name>", ...}; `python make_carousel.py --gallery out.png` draws all of them.
Every T() has a max width, and the page shrinks text that is longer (and reports it)."""
import html
import math

NAVY, OR, AQ, INK, GR, PALE, TEAL = "#10335a", "#ff6600", "#07c3be", "#5d7188", "#9fb0c2", "#d9f5f4", "#0e7487"
TONES = {"navy": NAVY, "orange": OR, "aqua": AQ, "grey": GR}


def T(x, y, s, size, fill=NAVY, w=800, mw=300):
    """Text centred on x; mw = max width in px."""
    s = html.escape(str(s))
    ltr = not any("\u0600" <= c <= "\u06ff" for c in s)
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="middle" data-w="{mw}" '
            f'direction="{"ltr" if ltr else "rtl"}">{s}</text>')


R = lambda x, y, w, h, r, f, e="": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" {e}/>'
C = lambda x, y, r, f, e="": f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" {e}/>'
P = lambda d, c, w=8, e="": f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {e}/>'
F = lambda d, c: f'<path d="{d}" fill="{c}"/>'
G = lambda x, y, k, s: f'<g transform="translate({x} {y}) scale({k})">{s}</g>'
DASH = 'stroke-dasharray="14 10"'


def ok(x, y, r=30):
    return C(x, y, r, AQ) + G(x, y, r / 30, P("M-13 1l9 9 17-19", "#fff", 7))


def no(x, y, r=30):
    return C(x, y, r, GR) + G(x, y, r / 30, P("M-10 -10l20 20M10 -10l-20 20", "#fff", 7))


def person(x, y, c, k=1.0):
    return G(x, y, k, C(0, -35, 34, c) + F("M-62 69 a62 62 0 0 1 124 0z", c))


def arrow(x1, x2, y, c=OR, w=12):
    """Horizontal arrow from x1 to x2 (usually right to left)."""
    d = 1 if x2 > x1 else -1
    return P(f"M{x1} {y}H{x2}M{x2-d*22} {y-22}L{x2} {y}L{x2-d*22} {y+22}", c, w)


def bub(x, y, w, h, t, fill, tc, size=44, stroke=None, dash=False):
    """Speech bubble centred on x with its top at y; "|" splits lines."""
    l, lines = x - w / 2, str(t).split("|")
    tx = "".join(T(x, y + h / 2 + size * .33 + (i - (len(lines) - 1) / 2) * size * 1.3, s, size, tc, mw=w - 40) for i, s in enumerate(lines))
    s = DASH if dash else ""
    return (f'<path d="M{l} {y+26} a26 26 0 0 1 26 -26 h{w-52} a26 26 0 0 1 26 26 v{h-52} a26 26 0 0 1 -26 26 h-{w/2-52} l-26 32 -26 -32 '
            f'h-{w/2-52} a26 26 0 0 1 -26 -26z" fill="{fill}" stroke="{stroke or fill}" stroke-width="5" {s}/>' + tx)


def pill(x, y, t, c, w=380, h=74, size=36):
    return R(x - w / 2, y, w, h, h / 2, c) + T(x, y + h / 2 + size * .33, t, size, "#fff", mw=w - 40)


def coins(x, base, n, r=62, h=26):
    o = ""
    for i in range(n):
        y = base - 14 - i * h
        o += (F(f"M{x-r} {y-h} v{h} a{r} 17 0 0 0 {2*r} 0 v-{h}", OR if i % 2 else "#ff8a3d") +
              f'<ellipse cx="{x}" cy="{y-h}" rx="{r}" ry="17" fill="#ffb27d"/>')
    return o


# ---- icons: centred on 0,0, inside about +-75; m = main colour, a = accent
_teeth = lambda c: "".join(f'<rect x="-11" y="-68" width="22" height="28" rx="5" fill="{c}" transform="rotate({a})"/>' for a in range(0, 360, 45))
ICONS = {
 "person": lambda m, a: person(0, -6, m, 1.05),
 "team": lambda m, a: person(-46, -8, a, .7) + person(46, -8, a, .7) + person(0, 8, m, .92),
 "expert": lambda m, a: person(0, -6, m, 1.05) + F("M-12 14h24l8 38-20 16-20-16z", a),
 "laptop": lambda m, a: R(-56, -52, 112, 78, 9, m) + R(-45, -41, 90, 56, 3, AQ if m != AQ else "#fff") + F("M-74 34h148l-13 19h-122z", a),
 "doc": lambda m, a: R(-48, -64, 96, 128, 11, "#fff", f'stroke="{m}" stroke-width="7"') + "".join(R(-28, -40 + i * 25, w, 9, 4, m if i else a) for i, w in enumerate((38, 56, 56, 42))),
 "chart": lambda m, a: "".join(R(-58 + i * 33, 50 - h, 24, h, 4, c) for i, (h, c) in enumerate(((40, m), (64, m), (54, m), (100, a)))) + P("M-66 58H70", m, 7),
 "money": lambda m, a: coins(-26, 66, 3, 38, 20) + coins(38, 66, 5, 38, 20),
 "clock": lambda m, a: C(0, 0, 60, "#fff", f'stroke="{m}" stroke-width="10"') + P("M0 -34V2l24 16", a, 10),
 "calendar": lambda m, a: R(-58, -48, 116, 108, 14, "#fff", f'stroke="{m}" stroke-width="7"') + R(-58, -48, 116, 34, 12, m) + P("M-28 -62v22M28 -62v22", a, 9) + "".join(R(-38 + (i % 3) * 30, 2 + (i // 3) * 26, 18, 16, 4, a if i == 4 else GR) for i in range(6)),
 "gear": lambda m, a: _teeth(m) + C(0, 0, 50, m) + C(0, 0, 20, a),
 "search": lambda m, a: C(-12, -12, 42, PALE, f'stroke="{m}" stroke-width="12"') + P("M22 22l36 36", a, 17),
 "bulb": lambda m, a: F("M-44 -20a44 44 0 1 1 88 0c0 26-20 32-22 52h-44c-2-20-22-26-22-52z", a) + R(-22, 38, 44, 12, 5, m) + R(-16, 54, 32, 12, 5, m),
 "chat": lambda m, a: F("M-66 -46a14 14 0 0 1 14-14h72a14 14 0 0 1 14 14v40a14 14 0 0 1-14 14h-46l-22 20v-20h-4a14 14 0 0 1-14-14z", m) + F("M66 0a12 12 0 0 0-12-12h-6v12a26 26 0 0 1-26 22h-28v10a12 12 0 0 0 12 12h32l20 18v-18a12 12 0 0 0 8-12z", a),
 "target": lambda m, a: C(0, 0, 62, m) + C(0, 0, 44, "#fff") + C(0, 0, 27, a) + P("M4 -4L52 -52M52 -52h-20M52 -52v20", NAVY if m != NAVY else AQ, 9),
 "phone": lambda m, a: R(-36, -66, 72, 132, 14, m) + R(-26, -50, 52, 92, 4, PALE) + C(0, 54, 6, "#fff") + R(-16, -30, 32, 9, 4, a) + R(-16, -10, 32, 9, 4, GR),
 "lock": lambda m, a: P("M-28 -10v-20a28 28 0 0 1 56 0v20", m, 12) + R(-46, -12, 92, 74, 14, m) + C(0, 18, 10, a) + R(-4, 22, 8, 20, 4, a),
 "shield": lambda m, a: F("M0 -66l56 18v44c0 34-26 56-56 70c-30-14-56-36-56-70v-44z", m) + P("M-24 0l17 18 32-36", a, 12),
 "robot": lambda m, a: P("M0 -44v-18", m, 8) + C(0, -64, 9, a) + R(-54, -42, 108, 84, 20, m) + C(-22, -4, 12, "#fff") + C(22, -4, 12, "#fff") + R(-24, 20, 48, 9, 4, a) + R(-68, -16, 12, 32, 5, a) + R(56, -16, 12, 32, 5, a),
 "rocket": lambda m, a: G(0, 0, 1, '<g transform="rotate(38)">' + F("M0 -74c26 22 32 54 26 92h-52c-6-38 0-70 26-92z", m) + C(0, -20, 12, PALE) + F("M-27 -4l-22 30v14l24-12zM27 -4l22 30v14l-24-12z", m) + F("M-14 24h28l-14 40z", a) + "</g>"),
 "cart": lambda m, a: P("M-66 -44h20l18 70h66l16-50h-86", m, 10) + C(-20, 50, 11, a) + C(30, 50, 11, a),
 "car": lambda m, a: F("M-72 34v-26a14 14 0 0 1 12-14l16-4 18-30a14 14 0 0 1 12-6h40a14 14 0 0 1 12 6l18 28 6 4a14 14 0 0 1 10 14v28z", m) + F("M-28 -12l14-22h16v22zM12 -34h18l14 22h-32z", PALE) + C(-36, 36, 18, a) + C(38, 36, 18, a) + C(-36, 36, 7, "#fff") + C(38, 36, 7, "#fff"),
 "building": lambda m, a: R(-44, -64, 88, 128, 8, m) + "".join(R(-28 + (i % 3) * 22, -46 + (i // 3) * 28, 13, 16, 3, PALE) for i in range(9)) + R(-13, 38, 26, 26, 4, a),
 "code": lambda m, a: R(-66, -52, 132, 104, 14, m) + P("M-26 -20l-22 20 22 20M26 -20l22 20-22 20", "#fff", 9) + P("M9 -26l-18 52", a, 9),
 "cloud": lambda m, a: F("M-46 38a30 30 0 0 1-2-60a44 44 0 0 1 84-10a35 35 0 0 1 8 70z", m) + P("M0 24v-34M-16 6l16-16 16 16", a, 9),
 "network": lambda m, a: "".join(P(f"M0 0L{x} {y}", AQ, 6) + C(x, y, 17, m) for x, y in ((-54, -38), (54, -38), (-54, 40), (54, 40))) + C(0, 0, 26, a),
 "question": lambda m, a: C(0, 0, 62, m) + T(0, 30, "؟", 88, "#fff", mw=90),
 "warning": lambda m, a: F("M0 -62l68 116a6 6 0 0 1-5 9h-126a6 6 0 0 1-5-9z", a) + R(-6, -22, 12, 44, 6, "#fff") + C(0, 40, 8, "#fff"),
 "book": lambda m, a: F("M0 -40C-22 -58 -56 -58 -72 -46V46C-56 34 -22 34 0 50C22 34 56 34 72 46V-46C56 -58 22 -58 0 -40z", m) + P("M0 -38V46", "#fff", 5) + P("M-54 -22h34M-54 -2h34M20 -22h34M20 -2h34", a, 6),
 "trophy": lambda m, a: F("M-36 -58h72v36a36 36 0 0 1-72 0z", a) + P("M-36 -46h-22c0 26 8 34 26 36M36 -46h22c0 26-8 34-26 36", a, 8) + R(-6, 10, 12, 26, 3, m) + R(-32, 36, 64, 18, 6, m),
 "ok": lambda m, a: ok(0, 0, 58),
 "no": lambda m, a: no(0, 0, 58),
}


def icon(name, x, y, k=1.0, m=NAVY, a=OR):
    if name not in ICONS:
        raise SystemExit(f"unknown icon '{name}'. Available: {', '.join(sorted(ICONS))}")
    return G(x, y, k, ICONS[name](m, a))


def xs(n):
    """Centres of n columns, right to left."""
    return {1: [476], 2: [726, 226], 3: [790, 476, 162], 4: [838, 597, 355, 114]}[n]


# ---- drawings
def icons(v):
    """2-4 round icons with labels. items[{icon,label}], join: "+" | "arrow" | none, result: text bar under them."""
    it, res = v["items"], v.get("result")
    X, r = xs(len(it)), 92 if len(it) == 4 else 108
    cy, o = (120 if res else 170), ""
    if not res and len(it) < 4:
        r = 132
    for i, (x, d) in enumerate(zip(X, it)):
        o += C(x, cy, r, "#fff", f'stroke="{NAVY}" stroke-width="6"') + icon(d["icon"], x, cy, r / 100) + T(x, cy + r + 62, d["label"], 42 if len(it) < 4 else 34, mw=300 if len(it) < 4 else 226)
        if i and v.get("join") == "+":
            o += T((x + X[i-1]) / 2, cy + 26, "+", 76, OR)
        if i and v.get("join") == "arrow":
            g = X[i-1] - x - 2 * r
            o += arrow(X[i-1] - r - g * .14, x + r + g * .14, cy, w=10) if g > 60 else ""
    if res:
        o += R(76, 326, 800, 104, 26, NAVY) + T(476, 393, res, 48, "#fff", mw=750)
    return o


def versus(v):
    """Wrong way (right side, grey) next to the right way (left, navy). wrong/right: {say, tag}; "|" splits lines."""
    a, b = v["wrong"], v["right"]
    return (bub(716, 6, 400, 150, a["say"], "#fff", INK, 48, GR, True) + person(716, 264, GR, 1.1) + no(812, 250, 34) + pill(716, 356, a["tag"], INK) +
            bub(236, 6, 400, 150, b["say"], NAVY, "#fff", 48) + person(236, 264, NAVY, 1.1) + ok(332, 250, 34) + pill(236, 356, b["tag"], OR))


def cards(v):
    """Two numbered cards. items[{n,icon,label}] (use for two items on one slide)."""
    o = ""
    for x, d in zip((726, 226), v["items"]):
        o += R(x - 226, 6, 452, 428, 32, "#fff", f'stroke="{NAVY}" stroke-width="6"') + icon(d["icon"], x, 196, 1.75) + T(x, 392, d["label"], 40, mw=410)
        if d.get("n"):
            o += C(x + 172, 62, 34, OR) + T(x + 172, 76, d["n"], 40, "#fff")
    return o


def layers(v):
    """2-4 stacked blocks, items[{t,s}] from the top to the base (the base is widest)."""
    it = v["items"]; n = len(it); h = (440 - 14 * (n - 1)) / n; o = ""
    for i, d in enumerate(it):
        w = 540 + (912 - 540) * i / max(1, n - 1); y = i * (h + 14)
        c = OR if i == 0 else NAVY if i == n - 1 else TEAL
        two = d.get("s") and h > 100
        o += R(476 - w / 2, y, w, h, 26, c) + T(476, y + h / 2 + (-6 if two else 16), d["t"], 50 if n < 4 else 42, "#fff", mw=w - 60)
        if two:
            o += T(476, y + h / 2 + 50, d["s"], 34, "#fff", 600, mw=w - 60)
    return o


def checklist(v):
    """A sheet with a title and 2-4 lines. items[{t, ok}] (ok false = grey cross)."""
    it = v["items"]; n = len(it); gap = 340 / n; o = R(136, 2, 680, 434, 28, "#fff", f'stroke="{NAVY}" stroke-width="7"') + T(476, 70, v["title"], 50, OR, mw=600)
    for i, d in enumerate(it):
        y = 96 + i * gap; good = d.get("ok", True)
        o += R(166, y, 620, gap - 14, 18, PALE if good else "#eef1f4") + (ok if good else no)(740, y + (gap - 14) / 2, 27) + T(446, y + gap / 2 + 8, d["t"], 42 if n < 4 else 38, NAVY if good else INK, mw=500)
    return o


def inout(v):
    """Inside a frame / outside it. in: {t, items[2-3]}, out: {t, items[2-3]}."""
    a, b = v["in"], v["out"]
    o = R(464, 4, 464, 430, 34, NAVY) + T(696, 72, a["t"], 46, "#fff", mw=410) + T(216, 72, b["t"], 44, INK, mw=390)
    for d, x, good in ((a, 488, 1), (b, 14, 0)):
        for i, t in enumerate(d["items"][:3]):
            y = 104 + i * 106; w = 416 if good else 404
            o += R(x, y, w, 90, 18, "#fff", "" if good else f'stroke="{GR}" stroke-width="4" {DASH}') + (ok if good else no)(x + w - 44, y + 45, 24) + T(x + (w - 70) / 2, y + 58, t, 36, NAVY if good else INK, 700, mw=w - 104)
    return o


def flow(v):
    """3-4 stations joined by arrows. items[{icon,label,state}] state: done | now | bad | (none)."""
    it = v["items"]; X = xs(len(it)); big = len(it) < 4; s = 100 if big else 84; o = ""
    for i, (x, d) in enumerate(zip(X, it)):
        st = d.get("state")
        if i:
            o += arrow(X[i-1] - s - 14, x + s + 16, 150, AQ, 10)
        c = OR if st == "now" else GR if st == "bad" else NAVY
        o += R(x - s, 150 - s, 2 * s, 2 * s, 30, "#fff", f'stroke="{c}" stroke-width="7"') + icon(d["icon"], x, 150, s / 84) + ({"done": ok, "bad": no}[st](x + s - 8, 150 + s - 8, 32) if st in ("done", "bad") else "")
        o += T(x, 342, d["label"], 42 if big else 34, OR if st == "now" else NAVY, mw=300 if big else 228) + (T(x, 398, d["s"], 34, INK, 700, mw=300 if big else 228) if d.get("s") else "")
    return o


def amounts(v):
    """Small pile of coins against a big one. small/big: {label, value}."""
    a, b = v["small"], v["big"]
    return (coins(190, 312, 9) + coins(336, 312, 10) + coins(262, 326, 7) + coins(742, 326, 1) + R(40, 326, 872, 7, 3, NAVY) +
            T(742, 378, a["label"], 36, INK, 700, mw=400) + T(742, 436, a["value"], 44, mw=400) + T(262, 378, b["label"], 36, INK, 700, mw=420) + T(262, 436, b["value"], 44, OR, mw=420))


def bars(v):
    """2-4 columns. items[{label, value 0-100, text, tone}]. Only numbers said in the episode."""
    it = v["items"]; o = R(40, 350, 872, 7, 3, NAVY)
    for x, d in zip(xs(len(it)), it):
        h = max(14, 270 * d["value"] / 100); c = TONES[d.get("tone", "navy")]
        o += R(x - 74, 350 - h, 148, h, 14, c) + T(x, 334 - h, d.get("text", ""), 46, c if c != GR else INK, mw=230) + T(x, 412, d["label"], 40, mw=290 if len(it) < 4 else 226)
    return o


def ring(v):
    """A share of a whole. pct, label, sub (the share, left), rest, rest_sub (the remainder, right)."""
    c = 2 * math.pi * 150; p = v["pct"]
    return (C(476, 218, 150, "none", f'stroke="{NAVY}" stroke-width="74"') +
            f'<circle cx="476" cy="218" r="150" fill="none" stroke="{OR}" stroke-width="74" stroke-dasharray="{c*p/100} {c}" transform="rotate({180-p*1.8} 476 218)"/>' +
            T(476, 238, v.get("text", f"{p}%"), 58, mw=190) + T(140, 212, v["label"], 46, OR, mw=270) + T(140, 266, v.get("sub", ""), 34, INK, 600, mw=270) +
            T(812, 212, v.get("rest", ""), 46, mw=270) + T(812, 266, v.get("rest_sub", ""), 34, INK, 600, mw=270))


def iceberg(v):
    """What shows above the water / what causes it. top_label, top, root_label, root, side (short note, right)."""
    return (R(0, 158, 952, 280, 30, PALE) + f'<path d="M352 158 L420 66 L470 96 L520 22 L604 158z" fill="#fff" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>' +
            F("M250 158 H704 L668 300 L548 424 L416 406 L292 292z", NAVY) + P("M0 158h952", AQ, 9) + T(478, 246, v["root_label"], 38, "#8fe4e1", 700, mw=330) + T(478, 308, v["root"], 48, "#fff", mw=370) +
            T(786, 64, v["top_label"], 40, OR, mw=310) + T(786, 118, v["top"], 34, INK, 700, mw=320) + T(824, 330, v.get("side", ""), 34, TEAL, 700, mw=230))


def fork(v):
    """One question, two outcomes. q, yes{t,s}, no{t,s}."""
    y, n = v["yes"], v["no"]
    return (R(196, 4, 560, 100, 28, NAVY) + T(476, 69, v["q"], 48, "#fff", mw=510) + P("M560 112c0 60 160 30 166 92M392 112c0 60 -160 30 -166 92", AQ, 11) +
            R(530, 214, 392, 216, 28, "#fff", f'stroke="{GR}" stroke-width="5" {DASH}') + no(726, 214, 34) + T(726, 316, n["t"], 48, INK, mw=350) + T(726, 382, n.get("s", ""), 36, INK, 600, mw=350) +
            R(30, 214, 392, 216, 28, OR) + ok(226, 214, 34) + T(226, 316, y["t"], 48, "#fff", mw=350) + T(226, 382, y.get("s", ""), 36, "#fff", 700, mw=350))


def less(v):
    """Many scattered things become a few. many, few (labels), few_sub, n (1-6 tiles kept, default 4)."""
    n = v.get("n", 4); cols = 2 if n in (3, 4) else min(n, 3); s = 112 if n > 1 else 200; rows_ = -(-n // cols)
    x0 = 212 - (cols * (s + 16) - 16) / 2; y0 = 150 - (rows_ * (s + 16) - 16) / 2
    a = "".join(R(560 + (i % 5) * 72, 66 + (i // 5) * 76, 58, 58, 14, "#d5dce4") for i in range(10))
    b = "".join(R(x0 + (i % cols) * (s + 16), y0 + (i // cols) * (s + 16), s, s, 22, OR) + G(x0 + (i % cols) * (s + 16) + s / 2, y0 + (i // cols) * (s + 16) + s / 2, s / 75, P("M-13 1l9 9 17-19", "#fff", 7)) for i in range(n))
    return a + no(733, 282, 36) + T(733, 376, v["many"], 42, INK, mw=380) + arrow(524, 440, 140, NAVY, 14) + b + T(212, 344, v["few"], 48, mw=390) + T(212, 408, v.get("few_sub", ""), 38, OR, 700, mw=390)


def roadmap(v):
    """A lost squiggle above a straight path with 3 stops. wrong, right (labels)."""
    sq = P("M860 190c-90 -170 -150 120 -230 10s80 -160 -30 -150s-60 190 -130 120s-60 -110 -120 -40", GR, 11, 'stroke-dasharray="4 24"')
    o = sq + T(250, 118, "؟", 120, GR) + T(800, 26, v["wrong"], 38, INK, 700, mw=320) + P("M860 340H176", AQ, 11)
    for i, x in enumerate((820, 620, 420)):
        o += C(x, 340, 38, OR) + T(x, 356, i + 1, 46, "#fff")
    return o + P("M176 340v-92", NAVY, 9) + F("M176 248l-66 24 66 26z", OR) + T(660, 430, v["right"], 42, mw=560)


def loop(v):
    """A repeating cycle of 3 stations. items[3]{icon,label}, center."""
    pos = [(476, 84), (196, 330), (756, 330)]; pos = [pos[0], pos[2], pos[1]]
    o = f'<ellipse cx="476" cy="222" rx="272" ry="140" fill="none" stroke="{AQ}" stroke-width="11" stroke-dasharray="26 18"/>' + T(476, 252, v.get("center", ""), 46, OR, mw=280)
    for (x, y), d in zip(pos, v["items"]):
        o += C(x, y, 82, "#fff", f'stroke="{NAVY}" stroke-width="6"') + icon(d["icon"], x, y, .86)
        o += T(x + 226, y - 26, d["label"], 40, mw=270) if y < 200 else T(476 + (130 if x > 476 else -130), 426, d["label"], 38, mw=200)
    return o


def questions(v):
    """Two numbered questions to answer. items[2] texts ("|" splits lines)."""
    a, b = v["items"]
    return bub(716, 14, 420, 150, a, NAVY, "#fff", 48) + bub(236, 14, 420, 150, b, OR, "#fff", 48) + person(476, 326, NAVY, 1.6) + T(716, 330, "1", 96, NAVY) + T(236, 330, "2", 96, OR)


def race(v):
    """Two lanes shipping at different speed. you{label,n}, them{label,n} (n = 1-5 boxes delivered)."""
    o = ""
    for y, d, c, name in ((0, v["you"], GR, "person"), (228, v["them"], OR, "rocket")):
        o += R(0, y, 952, 208, 30, "#fff" if c == GR else NAVY, f'stroke="{GR}" stroke-width="5" {DASH}' if c == GR else "") + icon(name, 858, y + 80, .95, GR if c == GR else "#fff", c) + \
            T(852, y + 184, d["label"], 36, INK if c == GR else "#fff", mw=180)
        o += "".join(R(608 - i * 144, y + 42, 124, 124, 20, "#d5dce4" if c == GR else c) + G(670 - i * 144, y + 104, 1.5, P("M-13 1l9 9 17-19", "#fff", 7)) for i in range(d["n"]))
    return o


def trend(v):
    """A line that falls or climbs. dir: down | up, start{label,value}, end{label}, note."""
    down = v.get("dir", "down") == "down"; c = GR if down else AQ
    ys = (90, 104, 128, 300) if down else (300, 270, 190, 80)
    pts = list(zip((800, 580, 400, 168), ys))
    o = P("M880 20V360H60", NAVY, 8) + P("M" + "L".join(f"{x} {y}" for x, y in pts), OR if down else AQ, 16) + C(*pts[0], 20, NAVY) + C(*pts[-1], 26, OR)
    s, e = v["start"], v["end"]
    lab = lambda x, y, d: (T(x, y, d.get("value", ""), 58, NAVY, mw=260) if d.get("value") else "")
    return o + lab(770, 62 if down else 254, s) + T(780, 420, s["label"], 40, mw=300) + T(190, 420, e["label"], 40, OR, mw=340) + T(290 if down else 640, 60 if down else 120, v.get("note", ""), 38, INK, 700, mw=420)


def stack(v):
    """Parts that add up to one total. parts[2-3]{t, note, tone} top to bottom, total."""
    ps = v["parts"]; H = {2: (146, 262), 3: (124, 134, 150)}[len(ps)]; y, o = 10, ""
    for d, h, c in zip(ps, H, (OR, NAVY) if len(ps) == 2 else (OR, TEAL, NAVY)):
        o += R(286, y, 380, h, 24, c) + T(476, y + h / 2 + 16, d["t"], 46, "#fff", mw=340) + T(134, y + h / 2 + 18, d.get("note", ""), 52, c, mw=260); y += h + 12
    return o + P("M700 14h26v412h-26", NAVY, 7) + T(836, 238, v["total"], 52, mw=200)


def svg(v):
    """Your own drawing for a 952x440 canvas: {"type":"svg","svg":"<...>"}. Use when nothing in the catalog says it."""
    return v["svg"]


KINDS = {f.__name__: f for f in (icons, versus, cards, layers, checklist, inout, flow, amounts, bars, ring, iceberg, fork, less, roadmap, loop, questions, race, trend, stack, svg)}

SAMPLES = {
 "icons": {"items": [{"icon": "laptop", "label": "الأدوات"}, {"icon": "expert", "label": "الخبراء"}, {"icon": "clock", "label": "الوقت"}], "join": "+", "result": "= التكلفة الحقيقية"},
 "versus": {"wrong": {"say": "معرفش", "tag": "وسكت"}, "right": {"say": "هرجع لك بالرد", "tag": "خد وقته"}},
 "cards": {"items": [{"n": 1, "icon": "network", "label": "العلاقات"}, {"n": 2, "icon": "chat", "label": "الإقناع"}]},
 "layers": {"items": [{"t": "Personal Branding", "s": "الناس تشوفك فين؟"}, {"t": "السمعة", "s": "الناس بتقول إيه؟"}]},
 "checklist": {"title": "العقد", "items": [{"t": "المخرجات"}, {"t": "المراحل"}, {"t": "كلام شفوي", "ok": False}]},
 "inout": {"in": {"t": "جوه الـ Scope", "items": ["تحليل", "تقرير", "تدريب"]}, "out": {"t": "بره الـ Scope", "items": ["تنفيذ", "دعم"]}},
 "flow": {"items": [{"icon": "search", "label": "اكتشف", "state": "done"}, {"icon": "gear", "label": "نفّذ", "state": "now"}, {"icon": "trophy", "label": "قيس"}]},
 "amounts": {"small": {"label": "سعرك", "value": "رقم صغير"}, "big": {"label": "قيمته للعميل", "value": "رقم كبير"}},
 "bars": {"items": [{"label": "قبل", "value": 30, "text": "30%", "tone": "grey"}, {"label": "بعد", "value": 90, "text": "90%", "tone": "orange"}]},
 "ring": {"pct": 35, "label": "الـ AI", "sub": "بيساعد", "rest": "إنت", "rest_sub": "الجزء الأكبر"},
 "iceberg": {"top_label": "العرض", "top": "الشغل متأخر", "root_label": "السبب", "root": "الـ Process", "side": "دوّر تحت"},
 "fork": {"q": "طلب زيادة", "yes": {"t": "ضروري", "s": "يتضاف للاتفاق"}, "no": {"t": "مش ضروري", "s": "بره الاتفاق"}},
 "less": {"many": "بدل 10 حاجات", "few": "4 حاجات", "few_sub": "مع فريق واحد"},
 "roadmap": {"wrong": "ماشي بدماغي", "right": "منهجية مجرّبة"},
 "loop": {"items": [{"icon": "gear", "label": "ابني"}, {"icon": "chart", "label": "قيس"}, {"icon": "bulb", "label": "اتعلم"}], "center": "وكرّر"},
 "questions": {"items": ["بعملها إزاي؟", "ليه أنا؟"]},
 "race": {"you": {"label": "إنت", "n": 1}, "them": {"label": "المنافس", "n": 4}},
 "trend": {"dir": "down", "start": {"label": "الأول", "value": "70%"}, "end": {"label": "بره السوق"}},
 "stack": {"parts": [{"t": "هامش ربحك", "note": "30–40%"}, {"t": "تكاليفك"}], "total": "السعر"},
}
