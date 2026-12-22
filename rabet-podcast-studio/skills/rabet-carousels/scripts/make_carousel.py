"""Rabet step-by-step teaching carousels: one lesson spec (JSON) -> slides, captions and a review page.

usage: python make_carousel.py <spec.json> [<spec.json> ...] [--out DIR] [--check] [--draft]
       python make_carousel.py --gallery drawings.png        every drawing type with its name
  --check   only validate the spec (sources against the transcript, text rules), render nothing
  --draft   render even if a step has no source yet
Output in <out>/<id>/: Instagram/*.jpg, TikTok/*.jpg (own last slide), LinkedIn/*.jpg + .pdf (with the "why" text),
overview.jpg; next to it: posts.json, captions.md, review.html. Nothing is posted. Spec fields: references/spec.md"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

import art
from art import AQ, NAVY, OR

SK = Path(__file__).resolve().parents[2] / "rabet-reels" / "assets"
W, H, RLM = 1080, 1350, "\u200f"
sys.stdout.reconfigure(encoding="utf-8")


def chrome():
    c = [os.environ.get("CHROME_PATH")] + [shutil.which(x) for x in ("chrome", "google-chrome", "chromium", "chromium-browser", "msedge")]
    c += [f"{os.environ.get(v, '')}/{p}" for v in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")
          for p in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe")]
    c.append("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    for x in c:
        if x and Path(x).exists():
            return x
    raise SystemExit("no Chrome/Edge found: set CHROME_PATH")


# ---------------------------------------------------------------- validation
def norm(s):
    s = re.sub("[\u064b-\u0652\u0640]", "", s.lower())
    s = re.sub("[أإآ]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    return re.findall(r"[a-z0-9]+|[\u0621-\u064a]+", s)


def sec(t):
    if isinstance(t, (int, float)):
        return float(t)
    v = 0.0
    for p in str(t).split(":"):
        v = v * 60 + float(p)
    return v


def transcript(p):
    """[(seconds, text)] from prep_episode.py transcript.txt, a "[mm:ss] text" file or a words .json."""
    if p.suffix == ".json":
        d = json.loads(p.read_text(encoding="utf-8"))
        d = d.get("words") or d.get("segments") or d if isinstance(d, dict) else d
        return [(float(x.get("s", x.get("start", 0))), str(x.get("w", x.get("word", x.get("text", ""))))) for x in d]
    out = []
    for l in p.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\[\s*([\d:.]+)[^\]]*\]\s*(.*)", l)
        if m:
            out.append((sec(m[1]), m[2]))
    return out


def found(tr, t, quote):
    """Share of the quote's words that are really said within 45 s of t."""
    said = set(norm(" ".join(x for s, x in tr if abs(s - t) <= 45)))
    q = norm(quote)
    return sum(w in said for w in q) / max(1, len(q))


plain = lambda s: re.sub("<[^>]+>", "", s)
latin_first = lambda l: re.match(r"[A-Za-z]", l.lstrip(RLM + ' "«•-'))


def check(sp, base, draft):
    err, warn = [], []
    for k in ("id", "episode", "persona", "outcome", "word", "cover", "steps", "credit"):
        if not sp.get(k):
            err.append(f"missing '{k}'")
    if err:
        return err, warn
    n = len(sp["steps"])
    if not 3 <= n <= 6:
        err.append(f"{n} steps: a lesson has 3-6 (split it, or pair two items on one slide with \"at\": [1, 2])")
    tr = []
    if sp.get("transcript"):
        p = (base / os.path.expanduser(sp["transcript"])).resolve()
        if p.exists():
            tr = transcript(p)
        else:
            warn.append(f"transcript not found, sources not checked: {p}")
    else:
        warn.append("no 'transcript': sources not checked against the episode")
    for i, s in enumerate(sp["steps"], 1):
        for k in ("h", "do", "viz"):
            if not s.get(k):
                err.append(f"step {i}: missing '{k}'")
        src = s.get("source") or {}
        if not src.get("quote"):
            (warn if draft else err).append(f"step {i}: no source quote (every point must be said in the episode)")
        elif tr:
            r = found(tr, sec(src["t"]), src["quote"])
            if r < .7:
                err.append(f"step {i}: only {r:.0%} of the quote is in the transcript around {src['t']}: {src['quote']}")
        if len(plain(s.get("h", ""))) > 26:
            warn.append(f"step {i}: headline over 26 characters, it will shrink")
        if len(plain(s.get("do", ""))) > 48:
            warn.append(f"step {i}: action line over 48 characters, it will shrink")
        for l in [plain(s.get("h", "")), plain(s.get("do", ""))] + s.get("why", "").split("|"):
            if latin_first(l):
                err.append(f"step {i}: line starts with an English word: {l}")
        if s.get("viz", {}).get("type") not in art.KINDS:
            err.append(f"step {i}: unknown drawing '{s.get('viz', {}).get('type')}'. Available: {', '.join(art.KINDS)}")
    if any(s.get("why") for s in sp["steps"]) and not all(s.get("why") for s in sp["steps"]):
        warn.append("some steps have no 'why': the LinkedIn version needs one on every step")
    if not (sp.get("links") or {}).get("part"):
        warn.append("no links.part yet: the last slide and captions don't promise a link comment; add it before scheduling")
    for l in [sp["cover"][k] for k in ("big", "l2", "l3") if sp["cover"].get(k)] + [sp["persona"]]:
        if latin_first(l):
            err.append(f"cover line starts with an English word: {l}")
    for p in posts(sp):
        t = p["text"] + "\n" + p.get("title", "")
        if re.search("[—–]", t):
            err.append(f"{p['platform']}: em/en dash in the caption")
        err += [f"{p['platform']}: line starts with an English word: {l}" for l in t.split("\n") if latin_first(l)]
        if len(p.get("title", "")) > 90:
            err.append("TikTok title over 90 characters")
        if len(p["text"]) > {"LinkedIn": 3000}.get(p["platform"], 2200):
            err.append(f"{p['platform']}: caption too long")
        if p["platform"] == "Instagram" and len(re.findall("#", t)) > 5:
            warn.append("Instagram: more than 5 hashtags")
    return err, warn


# ---------------------------------------------------------------- captions
def who(sp, key):
    return " مع ".join(p.get(key) or p["name"] for p in sp.get("people", []))


def posts(sp):
    cap, lk, out = sp.get("captions", {}), sp.get("links", {}), []
    rl = lambda t: "\n".join(RLM + l if l.strip() and l != "." else l for l in t.split("\n"))
    tail = lambda key: f"🎙️ {who(sp, key)}\n" if sp.get("people") else ""
    com = [f"الجزء ده كامل على YouTube:\n{lk['part']}"] if lk.get("part") else []
    com += [f"الحلقة كاملة على YouTube:\n{lk['full']}"] if lk.get("full") else []
    if c := cap.get("instagram"):
        out.append({"platform": "Instagram", "text": rl(f"{c['text']}\n{'اللينك في البايو وفي أول كومنت' if com else 'الحلقة كاملة على YouTube، اللينك في البايو'}\n.\n{tail('instagram')}{c['tags']}"), "comments": com})
    if c := cap.get("tiktok"):
        s = f"الجزء ده كامل على YouTube، ابحث عن: رابط بودكاست، {lk['search']}\n" if lk.get("search") else ""
        out.append({"platform": "TikTok", "title": c["title"], "text": rl(f"{c['text']}\n{s}{tail('tiktok')}{c['tags']}"), "comments": []})
    if c := cap.get("linkedin"):
        out.append({"platform": "LinkedIn", "text": rl(f"{c['text']}\n\n{'الجزء ده كامل على YouTube، اللينك في أول كومنت 👇' if lk.get('part') else 'الحلقة كاملة على YouTube، اللينك في أول كومنت 👇' if com else 'الحلقة كاملة على YouTube، ابحث عن رابط بودكاست'}\n{c['tags']}"), "comments": com})
    return out


# ---------------------------------------------------------------- slides
CSS = f"""
@font-face{{font-family:Lal;src:url("{(SK/'fonts/Lalezar-Regular.ttf').as_uri()}")}}
@font-face{{font-family:Alex;src:url("{(SK/'fonts/Alexandria.ttf').as_uri()}");font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}} html{{direction:ltr}} body{{width:{W}px;font-family:Alex}} em{{font-style:normal;color:{OR}}}
.s{{direction:rtl;position:relative;width:{W}px;height:{H}px;overflow:hidden;color:{NAVY};background:#fdf9f5}} .s>*{{position:absolute}}
.s::after{{content:"";position:absolute;left:0;right:0;bottom:0;height:16px;background:linear-gradient(90deg,{AQ} 0 65%,{OR} 65%)}}
h1,h2,.big{{font-family:Lal;font-weight:400}}
.trk{{left:64px;right:64px;top:56px;height:112px;display:flex;align-items:center}}
.trk i{{flex:1;height:10px;background:#d5dce4}} .trk i.d{{background:{AQ}}}
.trk b{{font-family:Lal;font-weight:400;width:76px;height:76px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:46px;line-height:1;padding-top:6px;background:#fff;border:6px solid #d5dce4;color:#9fb0c2}}
.trk b.d{{background:{AQ};border-color:{AQ};color:#fff;padding:0}} .trk b.on{{width:112px;height:112px;font-size:80px;background:{OR};border-color:{OR};color:#fff;padding-top:10px}}
.st{{top:184px;right:64px;font-size:36px;font-weight:700;color:#0e7487}} .s h2{{top:256px;right:64px;left:64px;font-size:128px;line-height:1.2;white-space:nowrap}}
.g{{left:64px;top:452px;width:952px;height:440px}} .g svg{{width:952px;height:440px;font-family:Alex;overflow:visible}}
.do{{left:64px;right:64px;top:966px;height:176px;border-radius:28px;background:#d9f5f4;border-right:16px solid {AQ};padding:22px 32px 0}}
.do u{{text-decoration:none;font-size:32px;font-weight:800;color:#0e7487;display:block;margin-bottom:8px}} .do p{{font-size:39px;font-weight:700;line-height:1.4;white-space:nowrap}}
.last .g{{top:432px;transform:scale(.92);transform-origin:50% 0}} .last .do{{top:856px;height:166px;padding-top:16px}}
.band{{left:64px;right:64px;top:1046px;height:138px;border-radius:28px;background:{OR};color:#fff;padding:14px 36px 0}} .band b{{font-size:39px;font-weight:800;display:block;white-space:nowrap}} .band span{{font-size:32px;font-weight:600}}
.foot{{left:64px;right:64px;bottom:46px;height:92px;display:flex;align-items:center;justify-content:space-between;font-size:28px;font-weight:600}}
.foot div{{background:{NAVY};border-radius:18px;padding:7px 16px;height:92px}} .foot img{{height:78px}}
.li h2{{top:236px;font-size:104px}} .why{{top:366px;left:64px;right:64px;font-size:37px;line-height:1.55;font-weight:500;color:#24425f}} .why p{{white-space:nowrap}}
.li .g{{top:556px;transform:scale(.86);transform-origin:50% 0}} .li.last .g{{top:500px;transform:scale(.76)}} .li.last .why{{font-size:34px;top:364px;line-height:1.5}} .li.last h2{{top:238px;font-size:96px}}
.tag{{top:64px;right:64px;background:{NAVY};color:#fff;font-size:34px;font-weight:700;padding:10px 28px 16px;border-radius:99px}}
.big{{top:164px;right:64px;font-size:230px;line-height:1.05;color:{OR}}} .cover h1{{top:408px;right:64px;left:64px;font-size:108px;line-height:1.22;white-space:nowrap}}
.disc{{width:640px;height:640px;border-radius:50%;background:{AQ};left:220px;top:790px}}
.bar{{left:0;right:0;bottom:0;height:190px;background:{NAVY}}} .cover .trk{{top:1178px;left:300px;right:64px}} .cover .trk b{{border-color:{OR};color:{OR};background:#fff;width:88px;height:88px;font-size:54px}} .cover .trk i{{background:{OR}}}
.sw{{left:64px;top:1200px;font-size:42px;font-weight:800;color:#fff}}
"""
# shrink long lines, then report what shrank a lot or left the drawing area (read back with --dump-dom)
FIT = """<script>document.fonts.ready.then(()=>{const R=[];
const nm=e=>{const s=e.closest('.s');return (s?s.dataset.n:'?')+': '+e.textContent.trim().slice(0,60)};
for(const e of document.querySelectorAll('h2,.do p,.cover h1,.band b,.why p')){let z=parseFloat(getComputedStyle(e).fontSize),z0=z;
while(e.scrollWidth>e.clientWidth&&z>22){z-=2;e.style.fontSize=z+'px'} if(z<z0*.72)R.push('shrunk to '+Math.round(z/z0*100)+'% '+nm(e))}
for(const e of document.querySelectorAll('svg text[data-w]')){const m=+e.dataset.w;let z=+e.getAttribute('font-size'),z0=z;
while(e.getComputedTextLength()>m&&z>18){z-=1;e.setAttribute('font-size',z)} if(z<z0*.72)R.push('drawing text shrunk to '+Math.round(z/z0*100)+'% '+nm(e))}
for(const g of document.querySelectorAll('.g svg')){const b=g.getBBox();if(b.x<-14||b.y<-14||b.x+b.width>966||b.y+b.height>454)R.push('drawing leaves its area '+g.closest('.s').dataset.n)}
const p=document.createElement('pre');p.id='report';p.textContent='@@'+JSON.stringify(R)+'@@';document.body.appendChild(p)})</script>"""


def track(n, cur):
    cur = tuple(cur) if isinstance(cur, (list, tuple)) else (cur,) if cur else ()
    lo, hi = (cur[0], cur[-1]) if cur else (99, 0)
    tick = '<svg width="40" height="40" viewBox="0 0 40 40"><path d="M7 21l9 9 17-19" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    o = ""
    for i in range(1, n + 1):
        c = "" if not cur else "on" if i in cur else "d" if i < lo else ""
        o += (f'<i class="{"d" if i <= hi else ""}"></i>' if i > 1 else "") + f'<b class="{c}">{tick if c == "d" else i}</b>'
    return f'<div class="trk">{o}</div>'


def cover_pic(sp, base, tmp):
    """1-2 cut-outs (transparent PNG), or a big icon when the episode has none."""
    c = sp["cover"]
    ph = c.get("photo") or []
    ph = [ph] if isinstance(ph, str) else ph
    if not ph:
        return f'<svg style="position:absolute;left:330px;top:760px" width="420" height="420" viewBox="-100 -100 200 200">{art.icon(c.get("icon", "bulb"), 0, 4, 1.15)}</svg>'
    o = ""
    for i, p in reversed(list(enumerate(ph[:2]))):  # the first one sits right and in front
        im = Image.open((base / os.path.expanduser(p)).resolve()).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        f = tmp / f"cut{i}.png"
        im.save(f)
        w = c.get("photo_w") or (720 if im.width > im.height * 1.2 else 500 if len(ph) == 1 else 500)
        w = max(w, round(430 * im.width / im.height))  # must reach the navy bar
        x = 540 if len(ph) == 1 else (730, 400)[i]
        o += f'<img src="{f.as_uri()}" style="position:absolute;width:{w}px;left:{x-w//2}px;top:{c.get("photo_top", 748)}px">'
    return o


def slides(sp, base, tmp, kind):
    """kind: ig | tiktok | li. Returns the HTML of each slide."""
    n, c, lk = len(sp["steps"]), sp["cover"], sp.get("links", {})
    nodes = max(max(s["at"]) if isinstance(s.get("at"), list) else s.get("at", i) for i, s in enumerate(sp["steps"], 1))
    foot = f'<div class="foot"><div><img src="{(SK/"logo.png").as_uri()}"></div><span>{sp["credit"]}</span></div>'
    out = [f'<div class="s cover" data-n="{kind} cover"><div class="tag">{sp["persona"]}</div><div class="big">{c["big"]}</div><h1>{c["l2"]}<br>{c.get("l3", "")}</h1><div class="disc"></div>'
           f'{cover_pic(sp, base, tmp)}<div class="bar"></div>{track(nodes, 0)}<div class="sw">اسحب</div></div>']
    url = f'القناة: <bdi dir="ltr">{lk.get("channel", "youtube.com/@RabetPodcast")}</bdi>'
    mins = f' ({lk["minutes"]})' if lk.get("minutes") else ""
    line = f'ابحث عن: {lk["search"]}' if kind == "tiktok" and lk.get("search") else f"لينك الجزء ده{mins} في أول تعليق" if lk.get("part") else "الحلقة كاملة على YouTube"
    for i, s in enumerate(sp["steps"], 1):
        at, last = s.get("at", i), i == n
        num = f"{at[0]} و {at[1]}" if isinstance(at, list) else at
        why = '<div class="why">' + "".join(f"<p>{x}</p>" for x in s["why"].split("|")) + "</div>" if kind == "li" else ""
        band = f'<div class="band"><b>{line}</b><span>{url}</span></div>' if last else ""
        v = s["viz"]
        out.append(f'<div class="s{" li" if kind == "li" else ""}{" last" if last else ""}" data-n="{kind} slide {i+1}">{track(nodes, at)}<div class="st">{sp["word"]} {num} من {nodes}</div><h2>{s["h"]}</h2>{why}'
                   f'<div class="g"><svg viewBox="0 0 952 440">{art.KINDS[v["type"]](v)}</svg></div><div class="do"><u>{sp.get("do_label", "اعمل كده")}</u><p>{s["do"]}</p></div>{band}{foot}</div>')
    return out


def shoot(body, tmp, w, h, css=CSS):
    """Screenshot + layout report (two headless runs in parallel, each with its own profile)."""
    f = tmp / "s.html"
    f.write_text(f'<!DOCTYPE html><html lang="ar"><meta charset="utf-8"><style>{css}</style><body>{body}{FIT}</body></html>', encoding="utf-8")
    cmd = lambda p, *a: [chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", f"--user-data-dir={tmp/p}",
                         f"--window-size={w+200},{h+300}", "--virtual-time-budget=4000", *a, f.as_uri()]
    with ThreadPoolExecutor(2) as ex:
        a = ex.submit(subprocess.run, cmd("c1", f"--screenshot={tmp/'s.png'}"), check=True, capture_output=True)
        b = ex.submit(subprocess.run, cmd("c2", "--dump-dom"), check=True, capture_output=True)
        a.result()
        dom = b.result().stdout.decode("utf-8", "replace")
    m = re.findall(r"@@(\[.*?\])@@", dom, re.S)
    im = Image.open(tmp / "s.png").convert("RGB")
    if im.width < w or im.height < h:
        raise SystemExit(f"screenshot too small: {im.size}")
    return im, (json.loads(html.unescape(m[-1])) if m else ["layout report missing: look at every slide yourself"])


def build(sp, base, out):
    name = f'Ep{sp["episode"]}_{sp["id"]}'
    d = out / name
    kinds = [("ig", "Instagram"), ("tiktok", "TikTok")] + ([("li", "LinkedIn")] if all(s.get("why") for s in sp["steps"]) else [])
    n = len(sp["steps"]) + 1
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        t = Path(t)
        sets = [(k, slides(sp, base, t, k)) for k, _ in kinds]
        im, rep = shoot("".join(x for _, s in sets for x in s), t, W, H * n * len(sets))
        ims = [im.crop((0, H * k, W, H * (k + 1))) for k in range(n * len(sets))]
    media = {}
    for j, (k, folder) in enumerate(kinds):
        f = d / folder
        f.mkdir(parents=True, exist_ok=True)
        for old in list(f.glob(f"{name}_*.jpg")) + list(f.glob(f"{name}.pdf")):
            old.unlink()  # only this lesson's own earlier render
        media[folder] = []
        for i, x in enumerate(ims[j * n:(j + 1) * n], 1):
            p = f / f"{name}_{i:02d}.jpg"
            x.save(p, quality=95, subsampling=0)
            media[folder].append(p.as_posix())
        if k == "li":
            ims[j*n].save(f / f"{name}.pdf", save_all=True, append_images=ims[j*n+1:(j+1)*n], resolution=144, quality=95)
            media[folder] = [(f / f"{name}.pdf").as_posix()]
    show = ims[:n] + ims[2 * n:]
    cols = n
    ov = Image.new("RGB", (cols * 380 + 20, -(-len(show) // cols) * 470 + 20), "#8b95a1")
    for i, x in enumerate(show):
        ov.paste(x.resize((360, 450), Image.LANCZOS), (20 + (cols - 1 - i % cols) * 380, 20 + i // cols * 470))
    ov.save(d / "overview.jpg", quality=92)
    ps = [dict(id=sp["id"], **p, media=media[p["platform"]]) for p in posts(sp) if p["platform"] in media]
    return d, rep, ps


def review(all_, out):
    md, cards = ["# Carousels for review (nothing is posted)\n"], ""
    pre = lambda t: html.escape(t).replace("\n", "<br>")
    for sp, d, ps in all_:
        md.append(f'## {d.name}: {sp["cover"]["big"]} {sp["cover"]["l2"]} {sp["cover"].get("l3", "")}\n\n- For: {sp["persona"]}\n- After it they can: {sp["outcome"]}\n')
        md += [f'{i}. {plain(s["h"])} · source {(s.get("source") or {}).get("t", "?")} «{(s.get("source") or {}).get("quote", "")}»' for i, s in enumerate(sp["steps"], 1)]
        for p in ps:
            md.append(f'\n**{p["platform"]}**' + (f' · title: {p["title"]}' if p.get("title") else "") + f'\n\n{p["text"]}\n' + "".join(f"\n_Comment:_ {c}\n" for c in p["comments"]))
        cards += (f'<section><h2>{d.name}</h2><p>{html.escape(sp["persona"])} · {html.escape(sp["outcome"])}</p><img src="{d.name}/overview.jpg"><div class="c">' +
                  "".join(f'<div><h3>{p["platform"]}</h3><p><b>{pre(p.get("title", ""))}</b><br>{pre(p["text"])}</p></div>' for p in ps) + "</div></section>")
    (out / "captions.md").write_text("\n".join(md), encoding="utf-8")
    (out / "posts.json").write_text(json.dumps([p for *_, ps in all_ for p in ps], ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "review.html").write_text('<!DOCTYPE html><html lang="ar" dir="rtl"><meta charset="utf-8"><title>Carousels review</title><style>body{margin:0;padding:24px;background:#eef1f4;font-family:Alexandria,"Segoe UI",sans-serif;color:#10335a}'
        'section{background:#fff;border-radius:14px;padding:18px;margin:0 auto 18px;max-width:1500px}h2,h3{color:#f60;margin:0 0 6px}img{width:100%;border-radius:8px}.c{display:flex;gap:28px;flex-wrap:wrap;margin-top:12px}.c div{flex:1;min-width:280px}p{margin:0 0 8px;line-height:1.6}</style>'
        f"{cards}</html>", encoding="utf-8")


def gallery(dst):
    css = CSS + ".x{direction:rtl;position:absolute;width:1000px;height:560px;background:#fff;border-radius:24px} .x svg{position:absolute;left:24px;top:90px;width:952px;height:440px;font-family:Alex;overflow:visible} .x b{position:absolute;left:28px;top:14px;font-size:42px;color:#ff6600;direction:ltr}"
    items = [(k, v) for k, v in art.SAMPLES.items()]
    rows_ = -(-len(items) // 3)
    w, h = 3 * 1024 + 24, rows_ * 584 + 24 + 640
    body = "".join(f'<div class="x" style="left:{24+(i%3)*1024}px;top:{24+(i//3)*584}px"><b>{k}</b><svg viewBox="0 0 952 440">{art.KINDS[k](v)}</svg></div>' for i, (k, v) in enumerate(items))
    y0 = rows_ * 584 + 24
    ic = "".join(art.icon(k, 115 + (i % 16) * 188, 110 + (i // 16) * 260) + f'<text x="{115+(i%16)*188}" y="{220+(i//16)*260}" font-size="28" text-anchor="middle" fill="#5d7188">{k}</text>' for i, k in enumerate(art.ICONS))
    body += f'<svg style="position:absolute;left:24px;top:{y0}px;background:#fff;border-radius:24px;font-family:Alex" width="{w-48}" height="600">{ic}</svg>'
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        im, rep = shoot(f'<div style="position:relative;width:{w}px;height:{h}px;background:#e4e9ee">{body}</div>', Path(t), w, h, css)
        im.crop((0, 0, w, h)).resize((w // 2, h // 2), Image.LANCZOS).save(dst)
    print(dst, *rep, sep="\n  ")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--gallery")
    a = ap.parse_args()
    if a.gallery:
        return gallery(a.gallery)
    if not a.spec:
        ap.error("give a spec.json (see references/spec.md) or --gallery out.png")
    specs, bad = [], False
    for f in map(Path, a.spec):
        sp = json.loads(f.read_text(encoding="utf-8"))
        e, w = check(sp, f.resolve().parent, a.draft)
        print(f"{f.name}: {'FAILED' if e else 'ok'}", *[f"  error: {x}" for x in e], *[f"  warning: {x}" for x in w], sep="\n")
        bad |= bool(e)
        specs.append((sp, f.resolve().parent))
    if bad:
        sys.exit(1)
    if a.check:
        return
    out = Path(a.out or specs[0][1] / "carousels").resolve()
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(lambda x: (x[0], *build(x[0], x[1], out)), specs))
    for sp, d, rep, ps in res:
        print(d, *[f"  look: {x}" for x in rep], sep="\n")
    review([(sp, d, ps) for sp, d, _, ps in res], out)
    print("review:", out / "review.html")


if __name__ == "__main__":
    main()
