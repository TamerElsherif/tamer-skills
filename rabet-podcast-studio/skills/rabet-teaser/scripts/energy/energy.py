"""High-energy Rabet teaser (the Ep4 teaser v2/v3 recipe), driven by one spec file.

usage:  python energy.py spec.json snap|edit|music|explain|check|all
  snap     beats -> cuts.json: every in/out and every removed inner pause is moved into a real acoustic gap
           (rabet-reels cutsafe), inner pauses >= 0.30 s are jump-cut
  edit     cuts.json -> <name>.mp4: per-frame camera moves on the source (push / punch / hold, anchored on the
           speaker's face from shots.json), zoom-blur transitions after beats marked trans_after, cinematic whoosh into
           each transition and a bass impact under the last word (SFX 0.6x), loudnorm -17 LUFS, optional label image,
           logo sting at the end. Writes timing.json (beat, out start, src in, src out per part)
  music    optional bed (spec "music") ~15 dB under the voice, ducked on speech, swell into transitions,
           fade into the sting -> <name>_music.mp4
  explain  spec "explainers" -> overlay/index.html (marker.py) -> overlay.mov (HyperFrames, alpha) composited over
           the latest teaser -> <name>_explainers.mp4. Cue words are found in timing.json, so a graphic lands on the word
  check    frame sheets: one frame per cut joint + one per explainer, chk/sheet.jpg
  all      snap, edit, music (if set), explain (if set), check

spec.json (paths relative to the spec file or absolute):
{
  "name": "Ep4_Teaser",
  "source": "<raw recording>.mp4",            "words": "<episode>.words.json"   ({"words":[{"w","s","e"}]}),
  "shots": "shots.json"  ([[start, end, "Alaa"|"Haitham"|"split"|...], ...] from rabet-episodes),
  "anchors": {"Alaa": [0.60, 0.24], "Haitham": [0.36, 0.26], "split": [0.5, 0.3]},   face centre, 0..1 of the frame
  "logo": "<Assets>/Intro - Outro/Intro-Logo-AE.mp4",
  "label": "optional overlay png (e.g. «في هذه الحلقة…»)",
  "music": {"file": "bed.wav", "loop_in": 16.0, "loop_from": 24.17, "loop_to": 36.20},     optional
  "beats": [ {"id": "20-years", "who": "Alaa", "cuts": [[[451.90, 455.86], ["punch", 1.05, 1.28, 2.45]]],
              "trans_after": true}, ... ],
        cut = [[raw start of first word, raw start of the word AFTER the last kept word], camera]
        camera = ["push", z0, z1] eased zoom over the cut | ["hold", z] | ["punch", z0, z1, seconds into the cut]
  "explainers": [ see marker.py ]
}
"""
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
SFX = os.path.join(SKILLS, "rabet-reels", "assets")
sys.path.insert(0, os.path.join(SKILLS, "rabet-reels", "scripts"))
sys.path.insert(0, HERE)
W, H, FPS, SR, TR = 3840, 2160, 25, 48000, 5
HF = ["npx", "--yes", "hyperframes@0.8.163"]


class Spec:
    def __init__(self, path):
        self.dir = os.path.dirname(os.path.abspath(path))
        self.d = json.load(open(path, encoding="utf-8"))
        os.chdir(self.dir)

    def p(self, k):
        v = self.d.get(k)
        return None if v is None else (v if os.path.isabs(v) else os.path.join(self.dir, v))

    def __getitem__(self, k):
        return self.d[k]

    def get(self, k, dflt=None):
        return self.d.get(k, dflt)


def words(S):
    return json.load(open(S.p("words"), encoding="utf-8"))["words"]


def cams(S):
    return json.load(open(S.p("shots")))


def cam_at(cs, t):
    for s, e, l in cs:
        if s <= t < e:
            return l
    return "split"


def ease(u):
    return 0.5 - 0.5 * np.cos(np.pi * min(max(u, 0), 1))


# ---------------------------------------------------------------- snap
def snap(S):
    from cutsafe import Env, CutError
    ws, cs, env = words(S), cams(S), Env(S.p("source"))
    out, bad = [], 0
    for b in S["beats"]:
        for (a, z), cam in b["cuts"]:
            i = next(k for k, wd in enumerate(ws) if wd["s"] >= a - 0.05)
            j = max(k for k, wd in enumerate(ws) if wd["s"] < z - 0.05)
            first, prev, last, nxt = ws[i], ws[i - 1], ws[j], ws[j + 1]
            try:
                t_in = env.snap_in(prev["e"] - 0.25, first["s"] + 0.12); d_in = env.last_depth
                lo = max(last["s"] + 0.10, last["e"] - 0.08)
                try:
                    t_out = env.snap_out(lo, nxt["s"] + 0.10)
                except CutError:
                    t_out = env.snap_out(lo, nxt["s"] + 0.30)
                d_out = env.last_depth
            except CutError as e:
                print(f"!! {b['id']}: {e}  -> pick another phrase break"); bad += 1; continue
            parts, cur = [], t_in
            for s, e in env.pauses(t_in, t_out, 0.30):
                if s + 0.09 - cur < 0.35 or t_out - (e - 0.07) < 0.35:
                    continue
                parts.append((cur, s + 0.09)); cur = e - 0.07
            parts.append((cur, t_out))
            txt = " ".join(wd["w"] for wd in ws if t_in - 0.05 <= wd["s"] < t_out - 0.05)
            labs = sorted({l for s, e, l in cs if s < t_out and e > t_in})
            print(f"{'OK ' if min(d_in, d_out) >= 20 else '~~ '}{b['id']:18s} {t_in:8.3f}-{t_out:8.3f} parts {len(parts)} {labs} | {txt}")
            out.append(dict(beat=b["id"], who=b["who"], t_in=t_in, t_out=t_out, cam=cam, cams=labs, parts=parts))
    json.dump(out, open("cuts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("length", round(sum(y - x for c in out for x, y in c["parts"]), 2), "s, unsafe cuts:", bad)


# ---------------------------------------------------------------- edit
def edit(S):
    import cv2
    src, cs, anchors = S.p("source"), cams(S), S["anchors"]
    cuts = json.load(open("cuts.json", encoding="utf-8"))
    beat_of = {b["id"]: b for b in S["beats"]}

    def zoom_at(spec, u, tsec):
        if spec[0] == "hold": return spec[1]
        if spec[0] == "push": return spec[1] + (spec[2] - spec[1]) * ease(u)
        return spec[1] + (spec[2] - spec[1]) * ease((tsec - spec[3]) / 0.12)          # punch: 3-frame snap

    def warp(img, z, ax, ay):
        M = np.float32([[z, 0, (1 - z) * ax * W], [0, z, (1 - z) * ay * H]])
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    def frames(t0, n):
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", src, "-frames:v", str(n), "-vf", f"scale={W}:{H}",
                              "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        for _ in range(n):
            buf = p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        p.stdout.close(); p.wait()

    parts = []
    for ci, c in enumerate(cuts):
        b = beat_of[c["beat"]]
        last_of_beat = ci + 1 == len(cuts) or cuts[ci + 1]["beat"] != c["beat"]
        for pi, (a, z) in enumerate(c["parts"]):
            parts.append(dict(beat=c["beat"], a=a, z=z, cut_a=c["t_in"], cut_dur=c["t_out"] - c["t_in"], cam=c["cam"],
                              trans_out=bool(b.get("trans_after")) and last_of_beat and pi + 1 == len(c["parts"])))
    for i, p in enumerate(parts):
        p["trans_in"] = i > 0 and parts[i - 1]["trans_out"]
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "19", "-b:v", "20M", "-maxrate", "30M",
                            "-profile:v", "high", "-pix_fmt", "yuv420p", "body.mp4"], stdin=subprocess.PIPE)
    audio, t_out = [], 0.0
    for p in parts:
        fa, fz = int(round(p["a"] * FPS)), int(round(p["z"] * FPS))
        n = fz - fa
        p["start"], p["n"], p["va"] = t_out, n, fa / FPS
        for k, img in enumerate(frames(fa / FPS, n)):
            ts = fa / FPS + k / FPS
            tin = ts - p["cut_a"]
            z = zoom_at(p["cam"], tin / p["cut_dur"], tin)
            ax, ay = anchors.get(cam_at(cs, ts), (0.5, 0.35))
            if p["cam"][0] == "push": ax += 0.015 * (ease(tin / p["cut_dur"]) - 0.5)
            s = 0.0
            if p["trans_out"] and k >= n - TR: s = ((k - (n - TR) + 1) / TR) ** 2
            if p["trans_in"] and k < TR: s = (1 - k / TR) ** 2
            if s > 0:
                zz = z * (1 + 0.45 * s)
                acc = sum(warp(img, zz * (1 - 0.05 * j * s), ax, ay).astype(np.float32) for j in range(4)) / 4
                out = np.clip(acc * (1 + 0.9 * s) + 60 * s, 0, 255).astype(np.uint8)
            else:
                out = warp(img, z, ax, ay)
            enc.stdin.write(out.tobytes())
        t_out += n / FPS
        x = pcm(["-ss", f"{p['a']:.4f}", "-t", f"{p['z'] - p['a']:.4f}", "-i", src, "-vn"])
        f, g = int(0.012 * SR), int(0.035 * SR)
        x[:f] *= np.linspace(0, 1, f)[:, None]; x[-g:] *= np.linspace(1, 0, g)[:, None]
        audio.append((p["start"] + (p["a"] - p["va"]), x))
        print(f"{p['beat']:18s} {p['start']:6.2f}s +{n / FPS:.2f}", flush=True)
    enc.stdin.close(); enc.wait()
    total = t_out
    mix = np.zeros((int((total + 2) * SR), 2), np.float32)
    for at, x in audio:
        i = max(0, int(round(at * SR))); mix[i:i + len(x)] += x[:len(mix) - i]

    def place(clip, at, g=0.6):
        i = int(at * SR); j = min(len(mix), i + len(clip)); mix[i:j] += clip[:j - i] * g
    whoosh, impact = pcm(["-i", os.path.join(SFX, "whoosh-cinematic.mp3")]), pcm(["-i", os.path.join(SFX, "impact-bass-1.mp3")])
    for p in parts:
        if p["trans_out"]: place(whoosh, p["start"] + p["n"] / FPS - 0.45)
    place(impact, total - 0.15)
    mix[:int(total * SR)].astype(np.float32).tofile("body.f32")
    json.dump({"total": total, "parts": [(p["beat"], p["start"], p["a"], p["z"]) for p in parts]}, open("timing.json", "w"), indent=1)
    finish(S, "body.mp4", "body.f32", f"{S['name']}.mp4", total)


def pcm(args):
    out = subprocess.run(["ffmpeg", "-v", "error", *args, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2).copy()


def finish(S, video, f32, out, total):
    """body video + f32 audio (+ label) + logo sting -> out."""
    args = ["ffmpeg", "-y", "-v", "error", "-stats", "-i", video, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", f32]
    filt, cur, k = [], "0:v", 2
    if S.p("label"):
        args += ["-loop", "1", "-t", f"{total:.3f}", "-framerate", str(FPS), "-i", S.p("label")]
        filt.append(f"[2:v]scale={W}:{H}[lb];[0:v][lb]overlay=0:0:eof_action=pass[l0]"); cur, k = "l0", 3
    args += ["-i", S.p("logo")]
    filt += [f"[{cur}]format=yuv420p[tv]", "[1:a]loudnorm=I=-17:TP=-1.5:LRA=9,aresample=48000[ta]",
             f"[{k}:v]scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1,format=yuv420p[gv]",
             f"[{k}:a]aresample={SR},aformat=channel_layouts=stereo[ga]", "[tv][ta][gv][ga]concat=n=2:v=1:a=1[ov][oa]"]
    args += ["-filter_complex", ";".join(filt), "-map", "[ov]", "-map", "[oa]", "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr",
             "-cq", "19", "-b:v", "20M", "-maxrate", "30M", "-profile:v", "high", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out]
    subprocess.run(args, check=True)
    print("wrote", out, round(total, 2), "s + logo sting")


# ---------------------------------------------------------------- music
def lufs(x):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                       input=x.astype(np.float32).tobytes(), capture_output=True)
    return float(p.stderr.decode("utf-8", "ignore").rsplit("I:", 1)[1].split("LUFS")[0])


def music(S):
    m = S.get("music")
    if not m:
        print("no music in spec, skipped"); return
    t = json.load(open("timing.json")); total = t["total"]; n = int(round(total * SR))
    src = S.p("source"); beat_of = {b["id"]: b for b in S["beats"]}
    dia = np.zeros((n + SR, 2), np.float32)
    for beat, start, a, z in t["parts"]:
        x = pcm(["-ss", f"{a:.4f}", "-t", f"{z - a:.4f}", "-i", src, "-vn"])
        i = max(0, int(round((start + a - round(a * FPS) / FPS) * SR))); dia[i:i + len(x)] += x[:len(dia) - i]
    dia = dia[:n]
    mf = m["file"] if os.path.isabs(m["file"]) else os.path.join(S.dir, m["file"])
    raw = pcm(["-i", mf])
    li, lf, lt = m.get("loop_in", 0.0), m.get("loop_from", 0.0), m.get("loop_to", len(raw) / SR)
    bed, loop = raw[int(li * SR):int(lt * SR)].copy(), raw[int(lf * SR):int(lt * SR)]
    xf = int(0.5 * SR); ramp = np.linspace(0, 1, xf)[:, None]
    while len(bed) < n + SR:
        bed[-xf:] = bed[-xf:] * (1 - ramp) + loop[:xf] * ramp
        bed = np.concatenate([bed, loop[xf:]])
    bed = bed[:n] * 10 ** ((lufs(dia) - m.get("under_db", 15.0) - lufs(bed[:n])) / 20)
    cr = 100; mm = int(np.ceil(total * cr))
    env = np.sqrt(np.convolve(dia.mean(1) ** 2, np.ones(SR // cr) / (SR // cr), "same")[::SR // cr][:mm])
    speaking = (20 * np.log10(env + 1e-9) > -45).astype(float)
    duck = np.zeros(mm)
    for k in range(mm):
        prev = duck[k - 1] if k else 0.0
        duck[k] = prev + (speaking[k] - prev) * (1 - np.exp(-1 / (cr * (0.08 if speaking[k] > prev else 0.40))))
    g = -4.0 * duck
    tt = np.arange(mm) / cr
    for k, (beat, start, a, z) in enumerate(t["parts"]):
        nxt = t["parts"][k + 1][0] if k + 1 < len(t["parts"]) else None
        if beat_of[beat].get("trans_after") and nxt != beat:
            T = start + round((z - a) * FPS) / FPS
            g += 3.0 * np.clip(1 - np.abs(tt - (T - 0.2)) / np.where(tt < T - 0.2, 1.0, 0.6), 0, 1)
    g += 20 * np.log10(np.clip(tt / 1.2, 1e-3, 1)) + 20 * np.log10(np.clip((total - tt) / 1.6, 1e-3, 1))
    gain = np.interp(np.arange(n) / SR, tt, 10 ** (g / 20))[:, None]
    body = np.fromfile("body.f32", np.float32).reshape(-1, 2)[:n]
    (np.pad(body, ((0, n - len(body)), (0, 0))) + bed * gain).astype(np.float32).tofile("body_music.f32")
    finish(S, "body.mp4", "body_music.f32", f"{S['name']}_music.mp4", total)


# ---------------------------------------------------------------- explain
def _norm(s):
    return "".join(c for c in s.lower() if c.isalnum())


def explain(S, render=True):
    import marker
    t = json.load(open("timing.json")); total = t["total"]
    ws, cs, anchors = words(S), cams(S), S["anchors"]

    def cue(beat, word):
        key = _norm(word)
        for b, start, a, z in t["parts"]:
            if b != beat: continue
            va = round(a * FPS) / FPS
            for w in ws:
                if a - 0.02 <= w["s"] < z and key in _norm(w["w"]):
                    return start + (w["s"] - va)
        raise SystemExit(f"explainer cue «{word}» not found in beat {beat} (check timing.json / the words)")

    def src_of(tout):
        for b, start, a, z in t["parts"]:
            if start <= tout < start + (z - a): return a + (tout - start)
        return None

    items = []
    for ex in S.get("explainers", []):
        T = {}
        for k in ("word", "then", "from", "to", "via", "answer", "end"):
            v = ex.get(k)
            if v is None or k == "then" and not v: continue
            T[k] = cue(ex["beat"], v if isinstance(v, str) else v["word"])
        first, last = min(T.values()), max(T.values())
        lead = {"swap": 1.15, "search": 0.5, "calendar": 0.15}.get(ex["type"], 0.1)
        beat_end = max(st + (z - a0) for bb, st, a0, z in t["parts"] if bb == ex["beat"])
        hold = ex.get("hold", 1.6 if len(T) == 1 else 0.8)            # one-cue graphics need time to be read
        a, b = first - lead, min(last + hold, beat_end + 0.25, total)
        if ex.get("delay_after_split", True):                     # never draw over a split screen
            tt = a
            while tt < b and cam_at(cs, src_of(tt) or 0) == "split": tt += 0.04
            if tt > a + 0.01:
                print(f"   {ex['beat']}: split screen until {tt:.2f}s, graphic starts after it"); a = tt + 0.05
                if b - a < 1.0: print(f"!! {ex['beat']}: less than 1 s left after the split, move or drop this explainer")
        mid = src_of((a + b) / 2) or 0
        ax = anchors.get(cam_at(cs, mid), (0.5, 0.3))[0]
        side = ex.get("side") or ("left" if ax > 0.5 else "right")
        items.append(dict(ex, t=T, a=a, b=b, left=70 if side == "left" else 1050))
        print(f"   {ex['type']:8s} {ex['beat']:18s} {a:6.2f}-{b:6.2f}s  {side}  cues {[round(v, 2) for v in T.values()]}")
    for x, y in zip(items, items[1:]):
        if y["a"] < x["b"]: print(f"!! {x['beat']} and {y['beat']} overlap; keep explainers apart")
    os.makedirs("overlay", exist_ok=True)
    open("overlay/index.html", "w", encoding="utf-8").write(marker.build(items, total + 0.08))
    json.dump([dict(beat=i["beat"], a=i["a"], b=i["b"]) for i in items], open("explainers.json", "w"), indent=1)
    if not render: return
    subprocess.run(HF + ["render", "--format", "mov", "-f", str(FPS), "-o", "../overlay.mov", "."], cwd="overlay", check=True, shell=os.name == "nt")
    base = f"{S['name']}_music.mp4" if os.path.exists(f"{S['name']}_music.mp4") and S.get("music") else f"{S['name']}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stats", "-i", base, "-i", "overlay.mov", "-filter_complex",
                    f"[1:v]scale={W}:{H}:flags=lanczos[o];[0:v][o]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[v]",
                    "-map", "[v]", "-map", "0:a", "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "19", "-b:v", "24M",
                    "-maxrate", "36M", "-profile:v", "high", "-c:a", "copy", "-movflags", "+faststart",
                    f"{S['name']}_explainers.mp4"], check=True)
    print("wrote", f"{S['name']}_explainers.mp4")


# ---------------------------------------------------------------- check
def check(S):
    t = json.load(open("timing.json"))
    final = next(f for f in (f"{S['name']}_explainers.mp4", f"{S['name']}_music.mp4", f"{S['name']}.mp4") if os.path.exists(f))
    times = [p[1] + 0.12 for p in t["parts"][1:]]
    if os.path.exists("explainers.json"):
        times += [(e["a"] + e["b"]) / 2 for e in json.load(open("explainers.json"))]
    os.makedirs("chk", exist_ok=True)
    for k, x in enumerate(sorted(times)):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{x:.2f}", "-i", final, "-frames:v", "1", "-vf",
                        f"scale=480:-1,drawtext=text='{x:.1f}':x=10:y=10:fontsize=28:fontcolor=yellow", f"chk/f{k:03d}.jpg"])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "chk/f%03d.jpg", "-vf", "tile=5x8:padding=4", "-frames:v", "1", "chk/sheet.jpg"])
    print("look at chk/sheet.jpg (", len(times), "frames from", final, "), then listen to every joint")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    S, step = Spec(sys.argv[1]), sys.argv[2]
    steps = {"snap": snap, "edit": edit, "music": music, "explain": explain, "check": check}
    if step == "all":
        for f in (snap, edit, music, explain, check):
            if f is explain and not S.get("explainers"): continue
            f(S)
    elif step == "explain-html":
        explain(S, render=False)
    else:
        steps[step](S)
