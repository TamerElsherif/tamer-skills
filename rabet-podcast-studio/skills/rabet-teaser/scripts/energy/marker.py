"""Hand-drawn "marker" explainer overlay for a Rabet teaser (Ep4 teaser v3 look).

Builds a transparent 1920x1080 HyperFrames composition from a short list of explainers. Each explainer is tied to
the words the speaker says (beat id + word), so its strokes are drawn exactly on those words. White strokes +
yellow #FFD23F accents, Marhey font, SVG turbulence "boil" every 0.12 s, Arabic written right-to-left.

Explainer types (fields; every {"word": ...} is a word inside that beat, matched by substring):
  counter   word, value, label                     big number counts 0 -> value, label + underline
  stamp     word, lines[1-2], then{word,text}?     rotated double-line stamp, optional line under it
  strike    from{word,text}, to{word,text}         write A, strike it, arrow down, B circled
  swap      from{word,text}, to{word,text}, icon   icon A (hat|box) flies off, icon B drops in
  pop       word, big, label                       big symbol pops, circled, label under it
  search    word, q, answer{word,text}             dashed box + magnifier, question, answer pops
  calendar  from{word,n,label}, via{word,text}?, to{word,n,label}   calendar A crossed -> calendar B circled
  jump      from{word,text}, to{word,text}, end{word,text}?         A, arrow up, B, then "؟!" style ending
Optional on any type: "hold" (s after the last cue, default 1.6 with one cue, else 0.8; never past the beat end), "side" ("left"|"right", default: away from the
speaker's face), "delay_after_split" (default true).
"""
import json

FONT = "https://fonts.googleapis.com/css2?family=Marhey:wght@500;700&display=block"
GSAP = "https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"
RLM = "&#x200F;"
HAT = ("M40 270 C 160 250, 340 250, 460 270 M110 262 C 100 160, 140 60, 250 55 C 360 60, 400 160, 390 262 "
       "M115 205 C 200 190, 300 190, 385 205")
BOX = "M60 70 L 440 60 L 450 250 L 50 260 Z"
CAL1 = "M450 120 L 720 120 L 720 370 L 450 370 Z M450 190 L 720 190 M510 90 L 510 150 M660 90 L 660 150"
CAL2 = "M70 120 L 340 120 L 340 370 L 70 370 Z M70 190 L 340 190 M130 90 L 130 150 M280 90 L 280 150"

HEAD = f"""<!doctype html>
<html lang="ar"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080">
<script src="{GSAP}"></script><link href="{FONT}" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1920px;height:1080px;overflow:hidden;background:transparent}}
#root{{position:relative;width:1920px;height:1080px;font-family:Marhey,sans-serif}}
.g{{position:absolute;top:140px;width:800px;height:760px;opacity:0;filter:url(#r1) drop-shadow(0 4px 8px rgba(0,0,0,.55))}}
.g svg{{position:absolute;left:0;top:0;overflow:visible}}
.g svg *{{fill:none;stroke:#fff;stroke-width:9;stroke-linecap:round;stroke-linejoin:round}}
.g svg .y{{stroke:#FFD23F}}
.t{{position:absolute;color:#fff;font-weight:700;white-space:nowrap;direction:rtl;unicode-bidi:plaintext;line-height:1.1}}
.t.y{{color:#FFD23F}} .t.en{{direction:ltr}} .t.c{{left:0;width:800px;text-align:center}}
.d{{stroke-dasharray:1;stroke-dashoffset:1}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-width="1920" data-height="1080" data-duration="{{DUR}}">
<svg width="0" height="0" style="position:absolute"><defs>
<filter id="r1"><feTurbulence baseFrequency="0.03" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="6"/></filter>
<filter id="r2"><feTurbulence baseFrequency="0.03" numOctaves="2" seed="9"/><feDisplacementMap in="SourceGraphic" scale="6"/></filter>
</defs></svg>
"""

JS = """<script>
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
const draw = (s, t, d=0.35) => tl.to(s, { strokeDashoffset: 0, duration: d, ease: "power1.inOut" }, t);
const writeR = (s, t, d=0.35) => tl.fromTo(s, { clipPath: "inset(-20% 0% -20% 100%)", opacity: 1 }, { clipPath: "inset(-20% 0% -20% 0%)", duration: d, ease: "power1.out" }, t);
const writeL = (s, t, d=0.35) => tl.fromTo(s, { clipPath: "inset(-20% 100% -20% 0%)", opacity: 1 }, { clipPath: "inset(-20% 0% -20% 0%)", duration: d, ease: "power1.out" }, t);
const pop = (s, t) => tl.fromTo(s, { scale: 0.3, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.3, ease: "back.out(2.5)" }, t);
function show(id, a, b) {
  tl.fromTo(id, { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: 0.15, ease: "power2.out" }, a);
  for (let t = a, i = 0; t < b; t += 0.12, i++) tl.set(id, { filter: `url(#r${i % 2 + 1}) drop-shadow(0 4px 8px rgba(0,0,0,.55))` }, t);
  tl.to(id, { opacity: 0, scale: 0.92, duration: 0.18, ease: "power2.in" }, b - 0.18);
}
gsap.set(".t", { opacity: 0 });
"""


def _w(text, latin):
    return "writeL" if latin else "writeR"


def fit(text, size, width=760):
    """largest font size (<= size) that keeps one line of Marhey inside width px"""
    per = 0.56 if _latin(text) else 0.5
    return min(size, int(width / (per * max(len(text), 1))))


def _latin(s):
    return sum(c.isascii() and c.isalpha() for c in s) > len(s) / 2


def build(items, duration):
    """items: list of dicts with 'type', resolved cue times ('t_*' keys), 'a' (show start), 'b' (show end), 'left'."""
    html, js = [], [JS]
    for k, it in enumerate(items, 1):
        g, T, a, b = f"g{k}", it["t"], it["a"], it["b"]
        div = [f'<div class="g" id="{g}" style="left:{it["left"]}px">']
        js.append(f'show("#{g}", {a:.2f}, {b:.2f});')
        ty = it["type"]
        if ty == "counter":
            div += [f'<div class="t c en" id="{g}n" style="top:60px;font-size:260px">0</div>',
                    f'<div class="t c" id="{g}l" style="top:380px;font-size:{fit(it["label"], 96)}px">{it["label"]}</div>',
                    f'<svg width="800" height="760"><path class="d y" id="{g}u" pathLength="1" d="M160 530 C 300 505, 460 560, 640 515"/></svg>']
            js += [f'gsap.set("#{g}n", {{ opacity: 1 }}); const c{k} = {{ v: 0 }};',
                   f'tl.to(c{k}, {{ v: {it["value"]}, duration: 0.3, ease: "power1.out", onUpdate: () => document.querySelector("#{g}n").textContent = Math.round(c{k}.v) }}, {T["word"] - 0.2:.2f});',
                   f'writeR("#{g}l", {T["word"] + 0.2:.2f}, 0.3); draw("#{g}u", {T["word"] + 0.4:.2f}, 0.3);']
        elif ty == "stamp":
            lines = it["lines"]
            div.append(f'<div id="{g}s" style="position:absolute;left:80px;top:120px;width:640px;height:330px;transform:rotate(-6deg)">'
                       '<svg width="640" height="330"><path class="y" style="stroke-width:12" d="M18 22 L 622 12 L 630 312 L 12 318 Z"/>'
                       '<path class="y" style="stroke-width:5" d="M40 44 L 600 36 L 606 290 L 34 294 Z"/></svg>')
            div.append(f'<div class="t y" style="left:0;width:640px;text-align:center;top:{52 if len(lines) > 1 else 105}px;font-size:110px">{lines[0]}</div>')
            if len(lines) > 1:
                div.append(f'<div class="t y" style="left:0;width:640px;text-align:center;top:180px;font-size:80px">{lines[1]}</div>')
            div.append('</div>')
            js += [f'gsap.set("#{g}s .t", {{ opacity: 1 }});',
                   f'tl.fromTo("#{g}s", {{ scale: 1.7, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.22, ease: "power3.in" }}, {T["word"] - 0.08:.2f});']
            if it.get("then"):
                div.append(f'<div class="t c" id="{g}b" style="top:490px;font-size:{fit(it["then"]["text"], 66)}px">{RLM}{it["then"]["text"]}</div>')
                js.append(f'writeR("#{g}b", {T["then"] - 0.2:.2f}, 0.4);')
        elif ty == "strike":
            fa, tb = it["from"]["text"], it["to"]["text"]
            div += [f'<div class="t c{" en" if _latin(fa) else ""}" id="{g}a" style="top:90px;font-size:{fit(fa, 92)}px">{fa}</div>',
                    f'<svg width="800" height="760"><path class="d y" id="{g}x" pathLength="1" style="stroke-width:13" d="M50 170 C 250 140, 520 190, 760 150"/>'
                    f'<path class="d" id="{g}ar" pathLength="1" d="M400 250 C 380 310, 420 350, 400 400 M372 370 L 400 404 L 430 372"/>'
                    f'<ellipse class="d y" id="{g}c" pathLength="1" cx="400" cy="530" rx="220" ry="105"/></svg>',
                    f'<div class="t c y" id="{g}b" style="top:450px;font-size:{fit(tb, 130, 420)}px">{tb}</div>']
            js += [f'{_w(fa, _latin(fa))}("#{g}a", {T["from"] - 0.02:.2f}, 0.4); draw("#{g}x", {T["from"] + 0.5:.2f}, 0.25);',
                   f'draw("#{g}ar", {T["to"] - 0.5:.2f}, 0.3); writeR("#{g}b", {T["to"] - 0.08:.2f}, 0.25); draw("#{g}c", {T["to"] + 0.05:.2f}, 0.3);']
        elif ty == "swap":
            path = HAT if it.get("icon", "hat") == "hat" else BOX
            fa, tb = it["from"]["text"], it["to"]["text"]
            for sub, txt, cls in (("a", fa, ""), ("b", tb, "y")):
                op = "" if sub == "a" else ";opacity:0"
                pc = "d" if sub == "a" else "y"
                div.append(f'<div id="{g}{sub}" style="position:absolute;left:150px;top:150px;width:500px;height:330px{op}">'
                           f'<svg width="500" height="330"><path class="{pc}" pathLength="1" d="{path}"/></svg>'
                           f'<div class="t {"en " if _latin(txt) else ""}{cls}" style="left:0;width:500px;text-align:center;top:270px;font-size:{fit(txt, 72, 480)}px">{txt}</div></div>')
            js += [f'gsap.set("#{g}a .t", {{ opacity: 0 }}); draw("#{g}a path", {T["from"] - 1.1:.2f}, 0.45);',
                   f'tl.to("#{g}a .t", {{ opacity: 1, duration: 0.15 }}, {T["from"] - 0.08:.2f});',
                   f'tl.to("#{g}a", {{ x: -420, y: -160, rotation: -45, opacity: 0, duration: 0.4, ease: "power2.in" }}, {T["to"] - 0.9:.2f});',
                   f'gsap.set("#{g}b .t", {{ opacity: 1 }}); tl.set("#{g}b", {{ y: -420, opacity: 1 }}, {T["to"] - 0.5:.2f});',
                   f'tl.to("#{g}b", {{ y: 0, duration: 0.45, ease: "bounce.out" }}, {T["to"] - 0.5:.2f});']
        elif ty == "pop":
            div += [f'<svg width="800" height="760"><ellipse class="d y" id="{g}c" pathLength="1" cx="400" cy="250" rx="170" ry="190"/></svg>',
                    f'<div class="t c y en" id="{g}n" style="top:60px;font-size:300px">{it["big"]}</div>',
                    f'<div class="t c" id="{g}l" style="top:450px;font-size:{fit(it["label"], 96)}px">{it["label"]}</div>']
            js.append(f'pop("#{g}n", {T["word"] - 0.08:.2f}); draw("#{g}c", {T["word"] + 0.12:.2f}, 0.3); writeR("#{g}l", {T["word"] + 0.22:.2f}, 0.35);')
        elif ty == "search":
            div += [f'<div class="t c" id="{g}l" style="top:40px;font-size:{fit(it["q"], 88)}px">{it["q"]}</div>',
                    f'<svg width="800" height="760"><rect class="d" id="{g}b" pathLength="1" x="210" y="180" width="380" height="280" rx="14" style="stroke-dasharray:0.03 0.025"/>'
                    f'<g id="{g}m"><circle class="d" pathLength="1" cx="0" cy="0" r="85"/><path class="d" pathLength="1" d="M60 60 L 150 150" style="stroke-width:16"/></g></svg>',
                    f'<div class="t c y" id="{g}n" style="top:510px;font-size:{fit(it["answer"]["text"], 104)}px">{it["answer"]["text"]}</div>']
            w = T["word"]
            js += [f'draw("#{g}b", {w - 0.45:.2f}, 0.4); draw("#{g}m circle", {w - 0.2:.2f}, 0.3); draw("#{g}m path", {w:.2f}, 0.15);',
                   f'tl.fromTo("#{g}m", {{ x: 500, y: 260 }}, {{ x: 360, y: 290, duration: 0.6, ease: "sine.inOut" }}, {w - 0.2:.2f});',
                   f'writeR("#{g}l", {w:.2f}, 0.25); pop("#{g}n", {T["answer"] - 0.02:.2f});']
        elif ty == "calendar":
            f_, t_ = it["from"], it["to"]
            div += ['<svg width="800" height="760">',
                    f'<g id="{g}c1"><path class="d" pathLength="1" d="{CAL1}"/></g>',
                    f'<path class="d y" id="{g}x" pathLength="1" style="stroke-width:12" d="M490 220 L 685 350 M 680 220 L 495 350"/>',
                    f'<path class="d" id="{g}a" pathLength="1" d="M425 260 C 390 230, 385 290, 360 260 M382 242 L 358 262 L 386 276"/>',
                    f'<g id="{g}c2"><path class="d" pathLength="1" d="{CAL2}"/></g>',
                    f'<ellipse class="d y" id="{g}o" pathLength="1" cx="205" cy="280" rx="110" ry="78" style="stroke-width:10"/></svg>',
                    f'<div class="t en" id="{g}n1" style="left:525px;top:195px;font-size:130px">{f_["n"]}</div>',
                    f'<div class="t" id="{g}l1" style="left:520px;top:390px;font-size:76px">{f_["label"]}</div>',
                    f'<div class="t en" id="{g}n2" style="left:150px;top:195px;font-size:130px">{t_["n"]}</div>',
                    f'<div class="t y" id="{g}l2" style="left:100px;top:390px;font-size:76px">{t_["label"]}</div>']
            js += [f'draw("#{g}c1 path", {T["from"] - 0.12:.2f}, 0.35); pop("#{g}n1", {T["from"] + 0.03:.2f}); writeR("#{g}l1", {T["from"] + 0.13:.2f}, 0.25);']
            if it.get("via"):
                div.append(f'<div class="t y en" id="{g}vi" style="left:350px;top:150px;font-size:56px">{it["via"]["text"]}</div>')
                js.append(f'draw("#{g}a", {T["via"] - 0.1:.2f}, 0.25); pop("#{g}vi", {T["via"]:.2f});')
            else:
                js.append(f'draw("#{g}a", {T["to"] - 0.7:.2f}, 0.25);')
            js.append(f'draw("#{g}c2 path", {T["to"] - 0.5:.2f}, 0.3); draw("#{g}x", {T["to"] - 0.06:.2f}, 0.2); pop("#{g}n2", {T["to"] - 0.01:.2f}); '
                      f'draw("#{g}o", {T["to"] + 0.14:.2f}, 0.25); writeR("#{g}l2", {T["to"] + 0.09:.2f}, 0.25);')
        elif ty == "jump":
            div += [f'<div class="t" id="{g}a" style="left:470px;top:330px;font-size:120px">{it["from"]["text"]}</div>',
                    f'<svg width="800" height="760"><path class="d" id="{g}ar" pathLength="1" d="M460 420 C 380 400, 330 300, 330 200 M300 235 L 330 195 L 362 232"/></svg>',
                    f'<div class="t y" id="{g}b" style="left:250px;top:40px;font-size:190px">{it["to"]["text"]}</div>']
            js.append(f'pop("#{g}a", {a + 0.03:.2f}); draw("#{g}ar", {(a + T["to"]) / 2:.2f}, 0.4); pop("#{g}b", {T["to"] - 0.04:.2f});')
            if it.get("end"):
                div.append(f'<div class="t y" id="{g}q" style="left:30px;top:70px;font-size:150px">{it["end"]["text"]}</div>')
                js.append(f'pop("#{g}q", {T["end"] - 0.03:.2f});')
        else:
            raise ValueError(f"unknown explainer type {ty}")
        html.append("\n".join(div) + "\n</div>")
    js.append(f'tl.set({{}}, {{}}, {duration:.2f});\nwindow.__timelines["main"] = tl;\n</script>')
    return HEAD.replace("{DUR}", f"{duration:.2f}") + "\n".join(html) + "\n</div>\n" + "\n".join(js) + "\n</body></html>\n"


if __name__ == "__main__":
    print(__doc__)
