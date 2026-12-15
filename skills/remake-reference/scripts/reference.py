#!/usr/bin/env python3
"""Turn one LinkDigest read (with `breakdown`) into a remake reference for a video skill.

    python3 scripts/linkdigest.py "<link or share text>" --breakdown --format json > post.json
    python3 scripts/reference.py post.json --topic "my topic" [--out reference] [--lang zh]

Writes <out>/REFERENCE.md and <out>/reference.json: the hook (first 3 s), the
timed beats with the script, on-screen text and shot descriptions that fall
inside each beat, the full script, title formula, cover text, call to action,
the creator's reusable template, and hand-off prompts for HyperFrames, Hypit
and OpenMotion.

Every quote, line and shot description is copied from the read; this script
only sorts them by time. It never downloads, stores or links the post's video
or images. Standard library only, Python 3.8+.
"""
import argparse
import json
import os
import sys

SCHEMA = "linkdigest.remake-reference/1"
HOOK_SECONDS = 3.0

LABELS = {
    "en": {
        "title": "Remake reference",
        "source": "Source",
        "use": ("Use this for structure only: borrow the hook mechanism, the beat order and the pacing. "
                "Do not reuse the original's lines, footage or images. This file holds no media from the post."),
        "hook": "Hook (first 3 s)",
        "said": "Said", "on_screen": "On screen", "visual": "Visual", "why": "Why it works",
        "beats": "Beats", "script": "Script", "shots": "Shots", "quote": "Quote",
        "full_script": "Full script",
        "formula": "Title formula", "cover": "Cover text", "cta": "Call to action", "audience": "Audience",
        "format": "Format", "template": "Reusable template", "ideas": "Angles to consider",
        "missing": "Not in this read", "handoff": "Hand off",
        "none": "— (none in the post)",
        "handoff_intro": "Paste one of these into your agent, with the video skill installed. Replace the topic first.",
        "persistent": "Shown throughout",
    },
    "zh": {
        "title": "同款参考",
        "source": "来源",
        "use": "只借结构：钩子的写法、节拍顺序和节奏。不要用原视频的台词、画面和图片。本文件不含原帖的任何视频或图片。",
        "hook": "开头钩子（前 3 秒）",
        "said": "说的", "on_screen": "屏幕字", "visual": "画面", "why": "为什么有效",
        "beats": "结构节拍", "script": "口播", "shots": "镜头", "quote": "原话",
        "full_script": "完整口播稿",
        "formula": "标题公式", "cover": "封面文字", "cta": "行动号召", "audience": "目标人群",
        "format": "形式", "template": "可复用模板", "ideas": "可以考虑的角度",
        "missing": "这次没读到的", "handoff": "交给视频 skill",
        "none": "—（原帖没有）",
        "handoff_intro": "装好对应的视频 skill 后，把下面任意一段贴给你的 agent；先把主题换成你自己的。",
        "persistent": "全程显示",
    },
}


def mmss(sec):
    # Whole seconds, rounded down: 2.92 s is inside a 3 s hook and must not print as 0:03.
    s = max(0, int(float(sec)))
    return f"{s // 60}:{s % 60:02d}"


def num(x):
    return x if isinstance(x, (int, float)) else None


def target_seconds(duration):
    d = duration if isinstance(duration, (int, float)) and duration > 0 else 60
    return max(15, int(round(d / 5.0)) * 5)


def timed(items, text_key):
    """[(t, text)] for entries that carry a time and some text, in time order."""
    out = []
    for x in items or []:
        if not isinstance(x, dict):
            continue
        t, text = num(x.get("t")), str(x.get(text_key) or "").strip()
        if t is not None and text:
            out.append((float(t), text))
    return sorted(out, key=lambda p: p[0])


def within(pairs, start, end):
    return [{"t": t, "text": text} for t, text in pairs if start <= t < end]


def build(post, topic):
    b = post.get("breakdown")
    if not isinstance(b, dict) or not b:
        sys.exit("No breakdown in this read: run linkdigest.py with --breakdown. 这条结果没有拆解：读取时要加 --breakdown")
    script = timed(post.get("transcript"), "text")
    screen = timed(post.get("on_screen"), "text")
    shots = timed(post.get("frames"), "description")
    duration = num(post.get("duration_seconds")) or num((post.get("coverage") or {}).get("duration_seconds"))
    last = max([t for t, _ in script + screen + shots] or [0.0])
    end_of_post = float(duration) if duration else last + 1.0

    hook = b.get("hook") or {}
    hook_out = {
        "window_seconds": HOOK_SECONDS,
        "said": within(script, 0.0, HOOK_SECONDS),
        "on_screen": within(screen, 0.0, HOOK_SECONDS),
        "visual": within(shots, 0.0, HOOK_SECONDS),
        "breakdown": {k: str(hook.get(k) or "") for k in ("spoken", "on_screen", "visual", "why")},
    }

    raw_beats = [x for x in (b.get("beats") or []) if isinstance(x, dict) and (x.get("label") or x.get("summary"))]
    timed_beats = sorted([x for x in raw_beats if num(x.get("t")) is not None], key=lambda x: float(x["t"]))
    beats = []
    for i, x in enumerate(timed_beats):
        start = float(x["t"])
        end = float(timed_beats[i + 1]["t"]) if i + 1 < len(timed_beats) else end_of_post
        beats.append({
            "start": start, "end": end,
            "label": str(x.get("label") or ""), "summary": str(x.get("summary") or ""),
            "quote": str(x.get("quote") or ""),
            "script": within(script, start, end),
            "on_screen": within(screen, start, end),
            "shots": within(shots, start, end),
        })
    # Beats the read gave no time keep their order after the timed ones, with nothing attached.
    for x in raw_beats:
        if num(x.get("t")) is None:
            beats.append({"start": None, "end": None, "label": str(x.get("label") or ""),
                          "summary": str(x.get("summary") or ""), "quote": str(x.get("quote") or ""),
                          "script": [], "on_screen": [], "shots": []})

    stats = post.get("stats") or {}
    return {
        "schema": SCHEMA,
        "source": {
            "url": post.get("source_url") or "", "platform": post.get("platform") or "",
            "author": post.get("author") or "", "title": post.get("title") or "",
            "posted_at": post.get("posted_at") or "", "duration_seconds": duration,
            "stats": {k: stats.get(k) for k in ("likes", "comments", "collects", "shares", "plays") if stats.get(k) is not None},
        },
        "topic": topic,
        "target_seconds": target_seconds(duration),
        "hook": hook_out,
        "beats": beats,
        "script": [{"t": t, "text": text} for t, text in script],
        "on_screen_persistent": [str(s) for s in (post.get("on_screen_persistent") or []) if str(s).strip()],
        "title_formula": str(b.get("title_formula") or ""),
        "cover_text": str(b.get("cover_text") or ""),
        "cta": str(b.get("cta") or ""),
        "audience": str(b.get("audience") or ""),
        "format": str(b.get("format") or ""),
        "template": [str(s) for s in (b.get("template") or []) if str(s).strip()],
        "remix_ideas": [str(s) for s in (b.get("remix_ideas") or []) if str(s).strip()],
        "missing": [str(s) for s in (b.get("missing") or []) if str(s).strip()],
        "rules": [
            "Borrow the structure, the hook mechanism and the pacing only.",
            "Do not reuse the original's lines, footage or images; this reference contains no media from the post.",
        ],
    }


def handoffs(ref, lang):
    n, topic = ref["target_seconds"], ref["topic"]
    if lang == "zh":
        return [
            ("HyperFrames", "/hyperframes 读 reference/REFERENCE.md，为我的主题「%s」写一份 SPEC.md：9:16，约 %d 秒，"
             "沿用它的钩子写法、节拍顺序和大致时间（按 %d 秒缩放）。不用原视频的台词、画面和图片。"
             "先给我看口播稿和 SPEC.md，我确认后再渲染。" % (topic, n, n)),
            ("Hypit", "/hypit 做一条约 %d 秒的 9:16 视频，主题：%s。把 reference/REFERENCE.md 当模板说明："
             "保留它的钩子写法、节拍顺序和大致时间；这里没有参考视频文件，也不要用原视频的台词、画面和图片。"
             "先给我看口播稿。" % (n, topic)),
            ("OpenMotion", "用 OpenMotion 做一条约 %d 秒的 9:16 视频，主题：%s，结构照 reference/REFERENCE.md"
             "（钩子、节拍和时间）。不要用原视频的台词、画面和图片；先给我看分镜。" % (n, topic)),
        ]
    return [
        ("HyperFrames", "/hyperframes Read reference/REFERENCE.md and write SPEC.md for a 9:16 video of about %d seconds "
         "on my topic: %s. Keep its hook mechanism, beat order and rough timing, scaled to %d seconds. Use none of the "
         "original's lines, footage or images. Show me the script and SPEC.md before you render." % (n, topic, n)),
        ("Hypit", "/hypit Make a 9:16 video of about %d seconds on my topic: %s. Use reference/REFERENCE.md as the "
         "template brief: keep its hook mechanism, beat order and rough timing. There is no reference video file, and "
         "none of the original's lines, footage or images may be used. Show me the script first." % (n, topic)),
        ("OpenMotion", "Use OpenMotion to make a 9:16 video of about %d seconds on my topic: %s, built on the "
         "structure in reference/REFERENCE.md (hook, beats and timing). Use none of the original's lines, footage or "
         "images; show me the storyboard first." % (n, topic)),
    ]


def render(ref, lang):
    L = LABELS[lang]
    s = ref["source"]
    stats = s["stats"]
    counts = " · ".join(f"{k} {v:,}" for k, v in stats.items() if isinstance(v, int))
    dur = mmss(s["duration_seconds"]) if s["duration_seconds"] else "?"
    out = [f"# {L['title']} — {s['title']}", "",
           f"**{L['source']}:** {s['platform']} · {s['author']} · {s['posted_at']} · {dur}" + (f" · {counts}" if counts else ""),
           f"<{s['url']}>" if s["url"] else "", "", f"> {L['use']}", ""]

    h = ref["hook"]
    out += [f"## {L['hook']}", ""]
    for key, label in (("said", L["said"]), ("on_screen", L["on_screen"]), ("visual", L["visual"])):
        for x in h[key]:
            out.append(f"- {label} `{mmss(x['t'])}`: “{x['text']}”" if key != "visual" else f"- {label} `{mmss(x['t'])}`: {x['text']}")
    if h["breakdown"]["why"]:
        out.append(f"- {L['why']}: {h['breakdown']['why']}")
    out.append("")

    out += [f"## {L['beats']}", ""]
    for i, x in enumerate(ref["beats"], 1):
        span = f"{mmss(x['start'])}–{mmss(x['end'])} " if x["start"] is not None else ""
        out += [f"### {i}. {span}{x['label']}", ""]
        if x["summary"]:
            out += [x["summary"], ""]
        if x["quote"]:
            out.append(f"- {L['quote']}: “{x['quote']}”")
        for y in x["script"]:
            out.append(f"- {L['script']} `{mmss(y['t'])}`: {y['text']}")
        for y in x["on_screen"]:
            out.append(f"- {L['on_screen']} `{mmss(y['t'])}`: {y['text']}")
        for y in x["shots"]:
            out.append(f"- {L['shots']} `{mmss(y['t'])}`: {y['text']}")
        out.append("")

    out += [f"## {L['full_script']}", ""]
    out += [f"`{mmss(y['t'])}` {y['text']}  " for y in ref["script"]] or [L["none"]]
    if ref["on_screen_persistent"]:
        out += ["", f"{L['persistent']}: " + " / ".join(ref["on_screen_persistent"])]
    out.append("")

    for key, label in (("title_formula", L["formula"]), ("cover_text", L["cover"]), ("cta", L["cta"]),
                       ("audience", L["audience"]), ("format", L["format"])):
        out.append(f"- **{label}:** {ref[key] or L['none']}")
    out.append("")
    if ref["template"]:
        out += [f"## {L['template']}", ""] + [f"{i}. {t}" for i, t in enumerate(ref["template"], 1)] + [""]
    if ref["remix_ideas"]:
        out += [f"## {L['ideas']}", ""] + [f"- {t}" for t in ref["remix_ideas"]] + [""]
    if ref["missing"]:
        out += [f"## {L['missing']}", ""] + [f"- {t}" for t in ref["missing"]] + [""]

    out += [f"## {L['handoff']}", "", L["handoff_intro"], ""]
    for name, prompt in handoffs(ref, lang):
        out += [f"### {name}", "", "```text", prompt, "```", ""]
    return "\n".join(out).rstrip() + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description="LinkDigest read (with --breakdown) → REFERENCE.md + reference.json for a video skill")
    p.add_argument("json", help="the output of linkdigest.py --breakdown --format json; - reads stdin")
    p.add_argument("--topic", default="[my topic]", help="your own topic, used in the hand-off prompts")
    p.add_argument("--out", default="reference", help="output directory (default: reference)")
    p.add_argument("--lang", choices=["en", "zh"], default="en", help="headings and prompts language")
    a = p.parse_args(argv)
    raw = sys.stdin.read() if a.json == "-" else open(a.json, encoding="utf-8").read()
    ref = build(json.loads(raw), a.topic)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "reference.json"), "w", encoding="utf-8") as f:
        json.dump(ref, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(os.path.join(a.out, "REFERENCE.md"), "w", encoding="utf-8") as f:
        f.write(render(ref, a.lang))
    print(f"wrote {a.out}/REFERENCE.md and {a.out}/reference.json "
          f"({len(ref['beats'])} beats, {len(ref['script'])} script lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
