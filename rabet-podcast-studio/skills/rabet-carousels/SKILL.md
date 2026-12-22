---
name: rabet-carousels
description: Turn a Rabet (رابط) Podcast episode, new or old, or its mini episodes into teaching carousels for Instagram, TikTok and LinkedIn - each one a complete small lesson for that episode's persona, with a numbered step tracker, one simple drawing and one "do this" line per slide, plus captions and first comments - every point checked against the transcript. Use when the user asks for a carousel, كاروسيل, swipe post, photo post, document post, "main learnings", "key takeaways as slides", "teach the audience what this episode says", or lessons from Ep 1/2/3/4 or a mini episode, and as the carousel step of rabet-studio. Part of the rabet-podcast-studio set.
---

# Rabet carousels

One carousel = one persona + one outcome + 3–6 steps. A viewer who never opens the episode should still be able to
do the thing. Scripts use the fonts and logo of the sister skill `../rabet-reels`.

## 1. Find the lessons
- Work from the transcript (`transcript.txt` of rabet-episodes `prep_episode.py`; old episodes: look for an existing
  transcript in the project before running Whisper again).
- **Mini episodes exist → one lesson per mini episode.** Otherwise make the topic map first (rabet-studio §1) and
  take one lesson per topic that teaches something. Skip topics that are only stories or opinion.
- Decide **who the episode is for** and write the lesson for them: `references/lesson.md` (personas, how to shape a
  lesson, hook formula, what makes a weak one). If the persona isn't clear from the episode, ask.
- ◆ Show the plan and wait (unless in autopilot): persona, outcome, cover text, the steps with their time in the
  episode, source mini episode. For a new look or a first carousel of an episode, render **one sample** and get the
  design approved before making the rest.

## 2. Write one spec per lesson
`references/spec.md` has every field; start from `examples/ep4_pricing.json` or `examples/ep1_why_products_fail.json`.
- Each step: headline `h`, `viz` (a drawing), `do` (one action the viewer can take today), `source` (time + quote).
  Add `why` (two short lines) to every step to also get the LinkedIn version.
- **`source` is required.** The quote must be in the transcript near that time or the script stops. Numbers, names
  and examples on a slide come from the episode only. Your own advice doesn't go in.
- Pick the drawing that *explains* the step, not one that decorates it: `--gallery drawings.png` shows all of them
  (also `docs/drawings.jpg`). Vary them inside a carousel. Nothing fits → `"type": "svg"`.
- Cover photo: transparent cut-out of the guest (rabet-thumbnails cut-out recipe); smiling and facing the camera or
  the centre works best. No photo → `cover.icon`.

## 3. Render and look
```
python scripts/make_carousel.py lesson.json --check       # sources, RTL, lengths
python scripts/make_carousel.py m1.json m2.json --out "<episode folder>/Carousels"
```
Fix every `error`; open the slides for every `look:` line (text that shrank a lot, a drawing outside its area). Then
**look at each overview.jpg yourself**: text over a drawing, a cut face, two slides saying the same thing, a step
that doesn't tell the viewer what to do.

## 4. Text rules
- Egyptian Arabic with the English terms people use. No Arabic line starts with an English word.
- Slides stay light: headline ≤ 26 characters, action ≤ 48. If you need more words, the step is two steps.
- Cover: number + what they get + for whom («4 خطوات / تسعّر بيها مشروعك / بالقيمة مش بالوقت»). Clear beats clever;
  vague hooks were rejected.
- Captions: hook question from the persona's day, what's inside, one reason to save or answer. Run them through the
  **humanizer** skill. No em/en dashes, max 5 hashtags on Instagram.
- The link goes in the first comment (Instagram, LinkedIn). TikTok gets no link comment, so its last slide and
  caption say what to search for on YouTube.

## 5. Hand over, then schedule
Send the user `review.html` / the overviews and `captions.md`. **Nothing is scheduled or posted without an explicit
OK.** Then follow `references/posting.md` (Postiz and Zernio settings that worked, slots, one post per channel per
day) together with rabet-social.
