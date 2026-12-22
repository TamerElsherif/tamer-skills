# Lesson spec (JSON, one file per carousel)

| Field | Needed | What |
|---|---|---|
| `id` | yes | short Latin id, used in file names (`M6_pricing`) |
| `episode` | yes | number |
| `transcript` | strongly | path to the episode transcript, relative to the spec: `[sec m:ss] text` lines, `[mm:ss] text` lines, or a words `.json` |
| `persona` | yes | who it's for; the pill on the cover |
| `outcome` | yes | what they can do after it (review page only) |
| `word` | yes | الخطوة / المرحلة / الغلطة / السبب / القاعدة / المهارة |
| `credit` | yes | footer, e.g. `علاء سجّاع مع هيثم فؤاد · الحلقة 4` |
| `cover` | yes | `big` (the number), `l2`, `l3`; `photo` one path or two (first one right, in front) or `icon`; optional `photo_w`, `photo_top` |
| `people` | no | `[{name, instagram, tiktok}]`: tags in the captions; the plain name is used when a handle is missing |
| `links` | no | `part` (mini-episode URL), `full` (episode URL), `minutes` («8 دقايق»), `search` (what to type on YouTube), `channel` |
| `steps` | yes | 3–6, see below |
| `captions` | no | `instagram {text, tags}`, `tiktok {title ≤ 90, text, tags}`, `linkedin {text, tags}` |
| `do_label` | no | default «اعمل كده» |

Don't write the link line, the people line or the comments in the captions: the script adds them. Without
`links.part` it doesn't promise a link comment, so add the link before scheduling and render again.

## Steps
```json
{"h": "احسب <em>تكاليفك</em>", "do": "اكتب كل مصروف في المشروع، حتى البنزين.",
 "why": "first line|second line",
 "viz": {"type": "icons", "items": [{"icon": "laptop", "label": "الأدوات"}, {"icon": "car", "label": "المشاوير"}], "join": "+", "result": "= تكلفتك"},
 "source": {"t": "45:09", "quote": "words from the transcript"}}
```
`<em>` = orange. `source.t` is the time in the transcript; at least 70 % of the quote's words must be said within 45 s
of it. `"at": [1, 2]` puts two numbered items on one slide.

## Drawings (`viz.type`)
First item is on the right. `|` splits lines in bubbles. Long text shrinks and is reported.

| Type | Shows | Fields |
|---|---|---|
| `icons` | 2–4 parts, optionally adding up | `items[{icon,label}]`, `join` `+`/`arrow`, `result` |
| `versus` | wrong next to right | `wrong{say,tag}`, `right{say,tag}` |
| `cards` | two numbered items on one slide | `items[{n,icon,label}]` |
| `layers` | what sits on what | `items[{t,s}]` top to base, 2–4 |
| `checklist` | a sheet with ticks and crosses | `title`, `items[{t,ok}]` 2–4 |
| `inout` | inside / outside a boundary | `in{t,items}`, `out{t,items}` |
| `flow` | stations in order | `items[{icon,label,s,state}]` 3–4, state `done`/`now`/`bad` |
| `amounts` | a small sum against a big one | `small{label,value}`, `big{label,value}` |
| `bars` | numbers from the episode | `items[{label,value 0–100,text,tone}]` 2–4 |
| `ring` | a share of a whole | `pct`, `text`, `label`, `sub`, `rest`, `rest_sub` |
| `iceberg` | symptom and root cause | `top_label`, `top`, `root_label`, `root`, `side` |
| `fork` | a question with two outcomes | `q`, `yes{t,s}`, `no{t,s}` |
| `less` | many things become a few | `many`, `few`, `few_sub`, `n` |
| `roadmap` | lost vs a clear method | `wrong`, `right` |
| `loop` | a cycle of three | `items[{icon,label}]`, `center` |
| `questions` | two questions to answer | `items[2]` |
| `race` | two speeds | `you{label,n}`, `them{label,n}` (n 1–4) |
| `trend` | a fall or a climb | `dir` `down`/`up`, `start{label,value}`, `end{label}`, `note` |
| `stack` | parts of a total | `parts[{t,note}]` 2–3, `total` |
| `svg` | your own drawing | `svg` (952×440 canvas; brand colours only) |

Icons: person team expert laptop doc chart money clock calendar gear search bulb chat target phone lock shield robot
rocket cart car building code cloud network question warning book trophy ok no.

New drawing or icon: add a function to `scripts/art.py` (`KINDS` + `SAMPLES`, or `ICONS`), run `--gallery`, look at it.
Give every `T()` a max width.
