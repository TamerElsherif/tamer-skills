---
name: rabet-teaser
description: Make a Rabet (رابط) Podcast teaser / promo / highlights / cold open — picks the most inspiring, important and curiosity-triggering lines of an episode and cuts them into a montage — for a full episode the high-energy version by default (face-anchored zoom in/out and punch-ins, jump cuts on real word gaps, zoom-blur transitions with whoosh, music bed, logo sting) with hand-drawn marker explainers (numbers counting up, stamps, strike-and-replace, swaps, calendars, price jumps) drawn on the exact words; also a mini-episode cold open (15–30 s) or a reel hook (3–10 s). Use when the user says "teaser", "promo", "trailer", "highlights", "cold open", "explainers on the teaser", "make it more energetic", "hook for this episode/reel", or "what should open the episode". Part of the rabet-podcast-studio set.
---

# Rabet teaser / promo

## 1. Pick the moments (the part that matters)
Read the whole transcript (rabet-episodes `prep_episode.py` → `transcript.txt`, or the reel's words). Score lines:
- **Contrarian / myth-busting claim** — «الـ Product Manager مش Project Manager», «الكودينج ليابيليتي مش أسد»
- **A number or a concrete case** — «Nokia كانت واخدة market share 70 %», «60 % من الكود مكتوب بـ AI»
- **A consequence or tension** — «اللي مش هيقدر يكتشف طريقه بدري ممكن يتساب في السكة»
- **An open question the episode answers** — «مين هيتأخر؟», «هل الـ AI هياخد شغلك؟»
Avoid: greetings, inside jokes without context, lines that need the previous sentence, invented claims (rabet-reels rule 1).

| Target | Length | Pieces | Shape |
|---|---|---|---|
| Full-episode teaser (default since Ep 4: §2b) | 60–75 s | 10–14 beats | question → stakes → strongest claims → numbers/pricing → open loop; logo sting; no name cards inside (they come after the intro) |
| Full-episode teaser (calm, Ep 2/3 style) | 30–75 s | 5–9 | same shape, hard cuts, card on each speaker's first piece (§2a) |
| Mini-episode cold open | 15–30 s | 2–3 | strongest claim + the question the episode answers (goes in the spec `hook`) |
| Reel hook | 3–10 s | 1 | one complete micro-idea (rabet-reels rules 1, 10) |

Each piece is a **complete micro-idea**: starts on a sentence start, ends on a sentence end; never ends on
«أو / و / ف…», never starts on «كده / فالحقيقة» (rabet-reels rules 9–10). Alternate speakers; order for curiosity,
not episode order. Present the list (time, speaker, first … last words, why it hooks) before rendering when the
user asked to review.

## 2a. Build (calm montage)
```
python scripts/make_teaser.py teaser.json            # spec format in the script docstring
python ../rabet-reels/scripts/edge_check.py <source> <out>.cuts.json   # REQUIRED: whole first/last words
```
- In/out times only need to be near the words: every edge is moved into a real word gap by rabet-reels `cutsafe`
  (rule 13). A `cutsafe: … no word gap` warning or a `CutError` = the speech runs on → pick another phrase break,
  don't force it. Find good edges with `../rabet-episodes/scripts/pauses.py <episode.json> T`.
- edge_check lists each piece's words with offsets: a first word with a negative offset (e.g. `نوكيا[-0.22]`) is
  clipped → move the in earlier to the previous pause; a stray syllable at the end → move the out.
- `"card": "<Name>"` on a piece adds that speaker's name card (from `~/.rabet-reels.json` episodes.name_cards) on
  a solo shot. `"end": "intro"` appends the logo sting. `"music"` adds a bed ~15 dB under the voice, ducked on speech
  (Ep 3 v3 used the Ep 2 bed, separated with Demucs — music only on teasers, never on reels).
- For a mini episode, put the snapped pieces into the rabet-episodes spec `hook` instead of rendering separately.
- For the full episode: teaser → intro logo → episode. Every later time (chapters, pop-ups) shifts by the teaser
  length — say so in the YouTube description notes.

## 2b. High-energy teaser + marker explainers (default for full episodes, Ep 4 v3 recipe)
One spec drives everything (`scripts/energy/example_spec.json`, format in the `energy.py` docstring):
```
python scripts/energy/energy.py spec.json snap       # beats -> cuts.json (word-gap edges, inner pauses jump-cut)
python scripts/energy/energy.py spec.json edit       # camera moves + zoom-blur transitions + SFX + logo -> <name>.mp4
python scripts/energy/energy.py spec.json music      # optional bed, ducked -> <name>_music.mp4
python scripts/energy/energy.py spec.json explain    # marker overlay (HyperFrames, alpha) -> <name>_explainers.mp4
python scripts/energy/energy.py spec.json check      # chk/sheet.jpg: every joint + every explainer
python scripts/energy/energy.py spec.json all
```
Needs the rabet-episodes prep (`episode.words.json`, `shots.json` with Alaa/Haitham/split labels) and the face
anchors per camera label (`anchors`, x/y of the face centre, 0..1).

**Beats** (what makes it feel alive):
- 10–14 beats, 2–9 s each, mostly the guest. Each is a complete micro-idea (rules above). Cut pieces inside a beat
  with a second `cuts` entry when a filler sentence sits between the two good halves (jump cut on purpose).
- Camera per cut: `push` (slow eased zoom 1.0→1.14 on a question or a build-up), `punch` (3-frame snap zoom
  1.0→1.25 exactly on the key word: give its seconds into the cut), `hold` (fixed zoom, use 1.14–1.22 after a
  push so the next shot is tighter). Alternate push / punch / hold; never two punches in a row on the same framing.
- `trans_after: true` every 3–4 beats at a topic change: zoom-blur flash + cinematic whoosh. Not more, it gets noisy.
- The last beat always gets a bass hit under its last word, then the logo sting: end on the strongest line.
- Music: the house bed (Demucs no_vocals of the Ep 2 teaser), 15 dB under the voice, ducked on speech.

**Explainers** (6–8 per 60–75 s; types in `marker.py`):
- Only on lines with a **number, a contrast or a metaphor**: years of experience (counter), "you own it all"
  (stamp), "forget X, it's called Y" (strike), "take off the X hat, wear Y" (swap), "a problem that doesn't exist"
  (search), "once only" (pop), "a month became a week" (calendar), "3 → 10 ?!" (jump).
- Never two at once, at least ~2 s apart, none on the first 5 s (the face and the question carry it) or the last line.
- Each cue word is looked up in timing.json, so strokes are drawn on the word. The script puts the graphic on the
  side away from the speaker's face, and starts it only after a split screen ends.
- Text: short (≤ 3 words per line), Egyptian Arabic, English only for the term the speaker says in English.
- Look at `chk/sheet.jpg`: nothing over a face, the mic or a split screen; Arabic reads right-to-left; no clipped text.
  Move a graphic with `"side"`, give it more time with `"hold"`.

To put the new teaser in a finished full episode without rebuilding it: cut the old teaser (+ its sting) off the
`… - Subscribe.mp4` version at the first frame of the body and concat the new teaser in front; the pop-ups move with
the body (Ep 4: `-ss` at frame 2159, one NVENC encode). Every chapter/pop-up time shifts by the length difference.

## 3. Check
Pull frames at each cut and each card from the rendered file; listen to every joint. Report what you didn't watch.
