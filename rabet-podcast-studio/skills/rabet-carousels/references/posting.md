# Posting carousels (after the user's OK)

`posts.json` holds platform, text, title, comments and media for each lesson. Channel ids: `~/.rabet-reels.json`
(rabet-social has the channel table and calendar rules). Build the calendar first, show it, wait for the yes.

| Platform | File | Tool | Notes |
|---|---|---|---|
| Instagram | `Instagram/*.jpg` | Postiz | upload each image, one post with all of them, `settings {"__type": "instagram", "post_type": "post"}`; the comments are extra entries in `value` |
| TikTok (Rabet) | `TikTok/*.jpg` | Zernio | photo post, see below |
| LinkedIn page | `LinkedIn/*.pdf` | Zernio | document post, `documentTitle` is required; only one `firstComment`, so both links go in it |
| LinkedIn (host) | `LinkedIn/*.jpg` | Postiz | images with `{"__type": "linkedin", "post_as_images_carousel": true, "carousel_name": "…"}`, created as a draft; name tags are added by hand in the app |

**TikTok photo post on Zernio:** `content` is the title (≤ 90 characters) and the caption goes in
`tiktok_settings.description`. The keys inside are camelCase: `mediaType: "photo"`, `description`, `photoCoverIndex: 0`,
`privacyLevel`, `allowComment`, `autoAddMusic`, `contentPreviewConfirmed`, `expressConsentGiven`. Ask before leaving
`autoAddMusic` on: TikTok then picks the music. Images are public URLs (Postiz uploads work); they must stay online
until the post goes out.

**Rules**
- Schedule a carousel on or after the day its mini episode is public, or the link in the comment is dead.
- One post per channel per day; host channels a day after Rabet. Check existing posts in the window first.
- Save every created post id as you go so a second run doesn't post twice. Afterwards list the posts again and compare
  account, time and count.
- Postiz has no call that returns one post's comments, so say that they weren't read back.
- A Postiz post can't be deleted through its tools: the user removes it in the app.
