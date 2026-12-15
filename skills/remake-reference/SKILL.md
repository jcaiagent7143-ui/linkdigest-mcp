---
name: remake-reference
description: "Remake reference for video skills (同款参考): give one Douyin 抖音, Xiaohongshu 小红书, Bilibili B站, TikTok or YouTube link (or its share text). LinkDigest reads it — speech, on-screen text, shots — and takes it apart (hook, timed beats, title formula, cover text, call to action, reusable template), then this skill writes reference/REFERENCE.md and reference/reference.json with every line, on-screen text and shot sorted into its beat, plus ready prompts for HyperFrames, Hypit and OpenMotion. Use when someone says 'remake this video', 'clone this Douyin video's structure', '做同款', '照着这条爆款做一条'. No platform account or cookie; needs LINKDIGEST_API_KEY; costs the read plus 1 credit for the breakdown (a 1-minute video ≈ 3 credits)."
version: 1.0.0
homepage: https://linkdigest.dev/docs?ref=skill-remake-reference
metadata: {"openclaw":{"requires":{"env":["LINKDIGEST_API_KEY"],"anyBins":["python3"]},"primaryEnv":"LINKDIGEST_API_KEY","envVars":[{"name":"LINKDIGEST_API_KEY","required":true,"description":"LinkDigest API key (starts with ld_live_), create one at https://linkdigest.dev/signin?ref=skill-remake-reference&next=/app/keys"}],"homepage":"https://linkdigest.dev/docs?ref=skill-remake-reference"}}
required_environment_variables:
  - name: LINKDIGEST_API_KEY
    prompt: "LinkDigest API key (starts with ld_live_)"
    help: "https://linkdigest.dev/signin?ref=skill-remake-reference&next=/app/keys"
    required_for: "reading the post and its breakdown"
---

# Remake reference (同款参考)

> Script paths are relative to this skill's directory. Python 3.8+, standard library only.

Video skills can build a video from a brief, but they need a reference they can read. A 抖音, 小红书 or B站 link is an app shell to them. This skill reads the link with LinkDigest and writes the reference down:

- `reference/REFERENCE.md`: the hook (first 3 s: what is said, the on-screen text, the shot, why it works), each timed beat with the script lines, on-screen text and shot descriptions that fall inside it, the full script, title formula, cover text, call to action, audience, the creator's reusable template, and hand-off prompts.
- `reference/reference.json`: the same, structured (`schema: linkdigest.remake-reference/1`), for agents and tools.

Every quote, line and shot description is copied from the read. The script only sorts them by time; nothing is invented. No video or image from the post is downloaded, stored or linked.

## When to use

- "Remake this 抖音 video for my product", "clone the structure of this Douyin/TikTok", 「做同款」「照着这条爆款做一条」.
- Before using HyperFrames, Hypit or OpenMotion on a reference they cannot open.

## When not to use

- Re-uploading the original with a new voice: not supported. The reference says to borrow structure only.
- Only the words: use `douyin-subtitle-text` or `linkdigest-video-transcript` (cheaper).
- Private, deleted or login-only posts cannot be read (422, not charged).

## Setup (once)

Create a key at https://linkdigest.dev/signin?ref=skill-remake-reference&next=/app/keys (starts with `ld_live_`), then:

```bash
export LINKDIGEST_API_KEY=ld_live_...
```

Keep the key in the environment or your agent's config, never in chat, code or commits.

## Steps

1. Tell the user the cost before reading: the read (a video is 1 credit + 1 per started minute) plus 1 for the breakdown, so a 1-minute video ≈ 3 credits and a 2-minute one ≈ 4. A link already read costs nothing for the read. Cap it with `--max-credits`.
2. Read with the breakdown, full depth (the shots need the frames):

```bash
python3 scripts/linkdigest.py "https://www.douyin.com/video/7263763690623618365" --breakdown --format json --max-credits 5 > post.json
```

3. Write the reference (`--topic` is the user's own topic, used in the hand-off prompts; `--lang zh` for Chinese headings and prompts):

```bash
python3 scripts/reference.py post.json --topic "a rainy night with a delivery rider" --out reference
```

4. Show the user the hook and the beat list from `reference/REFERENCE.md`, then give the hand-off prompt for the video skill they have installed (the file ends with one each for HyperFrames, Hypit and OpenMotion). Ask for their script and assets before rendering.

Exit codes from `linkdigest.py`: 4 = not enough credits or too long (not charged), 5 = link unreadable (not charged), 7 = still running (resume with `--job-id`). A long video can use `--depth transcript` (1 credit per started 2 minutes instead of 1 per minute, with fewer frames, so fewer shots).

## Notes

- Structure can be learned; content must be your own. Quotes in the reference are there to show how the hook works, not to be reused.
- A breakdown analyses one post; it does not promise the remake will perform the same.
