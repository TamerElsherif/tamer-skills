# rabet-carousels

**One podcast episode in → a set of small, complete lessons people can swipe through.**

![Six lessons from Episode 4](docs/ep4-course.jpg)

## What it is
A Claude skill that turns a Rabet (رابط) Podcast episode, or its mini episodes, into step-by-step teaching carousels
for Instagram, TikTok and LinkedIn. Each carousel teaches one thing to one type of listener: numbered steps, one
simple drawing and one «اعمل كده» line per slide, plus the captions and first comments.

## What it's for
Quote cards look nice and teach nothing. The first Ep 4 carousels had the right points but too much text, and viewers
couldn't tell where they were or what to do. This format fixes that:

![Slides from Episode 4](docs/ep4-slides.jpg)

- **Where am I?** The tracker on top shows done ✓, current and next.
- **What's the point?** One headline and one drawing that explains it.
- **What do I do?** One action per slide.
- **Did they really say it?** Every step carries a quote and its time. The script looks it up in the transcript and
  refuses to render a claim nobody made.

## When to use it
- "Make carousels with the main learnings of Episode 5"
- "Go back to Episode 1 and make a lesson from each mini episode"
- "اعمل كاروسيل من الجزء بتاع التسعير"
- As the carousel step of **rabet-studio** (it runs after the reels)

**Not for:** reels and covers (rabet-reels, rabet-thumbnails), quote cards, or other podcasts' branding.

## Install
With the whole set (recommended; it needs the fonts and logo in `rabet-reels`):
```bash
git clone https://github.com/TamerElsherif/tamer-skills.git
cd tamer-skills/rabet-podcast-studio
bash install.sh                                           # macOS / Linux / Git Bash
powershell -ExecutionPolicy Bypass -File install.ps1      # Windows PowerShell
```
Manual: copy `rabet-carousels/` and `rabet-reels/` side by side into `~/.claude/skills/`.

## How to use

### Just ask
> /rabet-carousels Episode 1, mini episode 3 "ليه المنتجات بتفشل". Show me the plan first.

1. Claude reads the transcript and picks the persona and the outcome.
2. It shows the plan: cover, steps, and where each step was said. You approve or edit.
3. It writes the lesson file, renders it, and checks every slide.
4. You get the slides, the captions and one review page. Nothing is posted until you say so.

### Or run it yourself
```bash
python scripts/make_carousel.py lesson.json --check                  # check the sources and the text
python scripts/make_carousel.py m1.json m2.json --out Carousels      # render
python scripts/make_carousel.py --gallery drawings.png               # every drawing and icon
```

A step in the lesson file looks like this:
```json
{"h": "بطيء في <em>التنفيذ</em>",
 "do": "دوّر على اللي مبطّأك: Process ولا كود قديم؟",
 "viz": {"type": "race", "you": {"label": "إنت", "n": 1}, "them": {"label": "المنافس", "n": 4}},
 "source": {"t": "27:13", "quote": "هتلاقي انت بتطلع حاجة هو بيطلع حاجتين وثلاثة واربعة"}}
```
All fields are in [`references/spec.md`](references/spec.md).

### What you get
```
Carousels/
├── Ep4_M6_pricing/
│   ├── Instagram/   JPGs 1080×1350
│   ├── TikTok/      same slides, last one says what to search for
│   ├── LinkedIn/    JPGs + PDF, with two lines of explanation per slide
│   └── overview.jpg
├── captions.md      captions, comments and the source of every step
├── posts.json       ready for Postiz / Zernio
└── review.html      everything on one page
```
The last slide changes with the platform (left to right: LinkedIn, TikTok, Instagram):

![Last slide on each platform](docs/platforms.jpg)

## Examples

### 1. A new episode: pricing for new consultants (Ep 4)
> Make a carousel from mini episode 6. Persona: technical people moving into consulting.

Spec: [`examples/ep4_pricing.json`](examples/ep4_pricing.json). Swipe right to left:

![Episode 4 pricing carousel](docs/ep4-pricing.jpg)

### 2. An old episode: why products fail (Ep 1)
> Go back to Episode 1 and teach product managers why products fail.

Spec: [`examples/ep1_why_products_fail.json`](examples/ep1_why_products_fail.json). Same skill, new persona, two guests on the cover:

![Episode 1 carousel](docs/ep1-why-products-fail.jpg)

To render an example, put the episode transcript and the cut-out photos next to the JSON; they aren't in the repo.

### 3. A whole course from one episode
> One carousel per mini episode, same persona, and give me the posting order.

That is the image at the top of this page: six lessons, posted close to the release of the mini episode each one
comes from.

## Drawings
19 ready drawings and 31 icons, in the brand colours. When none fits, a step can carry its own SVG.

![All drawings and icons](docs/drawings.jpg)

## Layout
```
SKILL.md                              workflow and rules
references/lesson.md                  personas, outcomes, lesson shapes, weak signs
references/spec.md                    every field, drawing and icon
references/posting.md                 Postiz / Zernio settings that worked for carousels
scripts/make_carousel.py              checks, renders, captions, review page
scripts/art.py                        the drawings and icons
examples/                             two real lesson files
docs/                                 the images on this page
```

## Dependencies
- Python 3.10+ with `Pillow`
- Google Chrome, Chromium or Edge (set `CHROME_PATH` if it isn't found)
- The sister skill `rabet-reels` (fonts, logo); a transcript from `rabet-episodes`
- Optional: `humanizer` for captions, `rabet-thumbnails` for the cut-out photo, Postiz / Zernio for posting

## Changelog
- **2026-12-22**: first version, from the Ep 4 carousels; tested on Ep 4 and Ep 1.
