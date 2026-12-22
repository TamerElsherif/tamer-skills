# tamer-skills

Reusable [Claude Code skills](https://docs.anthropic.com/en/docs/claude-code/skills) by Tamer ElSherif. One folder per skill; every folder has its own `README.md` with install and usage instructions.

| Skill | What it does |
|---|---|
| [delivery-orchestrator](./delivery-orchestrator) | Interview-driven kickoff and end-to-end orchestration for software work |
| [product-naming](product-naming/) | Find and clear a unique, trademark-friendly product name: tiered generation, live domain checks (RDAP), exact-word web search, competitor-collision and cross-language checks, ranked shortlist, name critiques |
| [public-speaking-coach](./public-speaking-coach) | Coach a speaker for a talk, mainly on stage (also recorded-to-camera talks and online lectures) without changi… |
| [push-to-tamer-skills](./push-to-tamer-skills) | Publish a skill to Tamer's personal skills repository github.com/TamerElsherif/tamer-skills |
| [rabet-podcast-studio](./rabet-podcast-studio) | Skill set for producing and publishing Rabet (رابط) Podcast content: teaser, mini episodes, reels, [teaching carousels](./rabet-podcast-studio/skills/rabet-carousels), thumbnails, YouTube text, posts and scheduling |
| [rabet-reels](./rabet-reels) | Produce 9:16 reels + thumbnails (and 16:9 YouTube episode thumbnails, titles and descriptions) from Rabet (راب… |
| [speaking-style](./speaking-style) | Extract and analyze a person's real speaking style from their recorded videos (podcast episodes, talks, interv… |
| [storytelling-techniques](./storytelling-techniques) | Build, rewrite and review stories for talks, lectures, podcasts and social content using proven storytelling m… |
| [training-content-studio](./training-content-studio) | Plugin of 22 skills that turns any subject + your documents into grounded training: video, narrated decks, interactive HTML lessons, SCORM 1.2 and PDF job aids, in English and Arabic (RTL); includes `/tcs-autopilot`. See its README for which skill to use when. | Use when you need a training course, lesson, microlearning video, quiz or SCORM package on any topic, interactively (`tcs-orchestrator`) or fully automated (`tcs-autopilot`) | `git clone https://github.com/TamerElsherif/tamer-skills && claude --plugin-dir tamer-skills/training-content-studio` |

### New: teaching carousels from podcast episodes

[![Slides made by rabet-carousels](./rabet-podcast-studio/docs/images/carousel-slides.jpg)](./rabet-podcast-studio/skills/rabet-carousels)

[rabet-carousels](./rabet-podcast-studio/skills/rabet-carousels), part of rabet-podcast-studio, turns an episode into
step-by-step lessons for Instagram, TikTok and LinkedIn. Example: `/rabet-carousels Episode 1, mini episode 3, show me the plan first`.

## Install all skills at once

```sh
git clone git@github.com:TamerElsherif/tamer-skills.git ~/tamer-skills
mkdir -p ~/.claude/skills
for d in ~/tamer-skills/*/; do [ -f "$d/SKILL.md" ] && ln -sfn "$d" ~/.claude/skills/$(basename "$d"); done
```

`git pull` in `~/tamer-skills` updates every linked skill. To install a single skill, or into one project only, see that skill's README.

## Publishing convention (for every new skill)

1. Author the skill in its own folder: `SKILL.md` (frontmatter `name` + `description`, under 100 lines), `REFERENCE.md` / `EXAMPLES.md` when needed, `scripts/` for deterministic steps.
2. Add a `README.md` inside the folder: one-paragraph purpose, **Install** (personal and project-only), **Use** (three example prompts), **Files**.
3. Add a row to the table above.
4. Commit as `feat: <skill-name> skill` and push to `main`.
5. Link it into `~/.claude/skills/` on every machine that should have it.
