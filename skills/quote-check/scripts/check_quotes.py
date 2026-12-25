#!/usr/bin/env python3
"""Check every quote in a summary against the source text, character by character.

  python3 check_quotes.py SOURCE SUMMARY
  python3 check_quotes.py part1.md part2.srt SUMMARY      several sources, the summary comes last
  some-program | python3 check_quotes.py SOURCE -         the summary from standard input

A quote is whatever stands between 「 and 」. A summary without 「」 is read for “ ”, then for " ";
--marks names other marks.

Punctuation, spaces, line breaks, full-width forms and time marks do not count. Every character,
letter and digit does, and so does what belongs to a number: 3.5 is not 35, 30 is not 30%, -5 is
not 5. A quote may not begin or end in the middle of a word or a number.
A quote shortened with … passes when all its parts stand in the source, in that order and close
together. A quote written with its time, [02:50] …, passes only when the time is right as well.

Found: says under which heading and at what time. Not found: shows the closest passage.
Exit code: 0 every quote found, 1 at least one not found, 2 nothing to check.
Python 3.8+, standard library only. Nothing leaves this computer.
"""
import argparse
import difflib
import json
import re
import sys
import unicodedata

# A time at the start of a line: [0:04~]  [1:02:03]  (00:04)  `≈00:02`  00:04
STAMP = re.compile(r"^\s*(?:[-*>]\s*)?[\[(（【`]*\s*[≈~]?\s*((?:\d{1,2}:)?\d{1,3}:\d{2})(?:[.,]\d{1,3})?\s*~?\s*[\])）】`]*")
# The timing line of a subtitle file: 00:00:02,000 --> 00:00:05,000
CUE = re.compile(r"^\s*((?:\d{1,2}:)?\d{1,2}:\d{2})[.,]\d{3}\s*-->")
TAG = re.compile(r"</?[A-Za-z][^<>]*>|<[\d:.]+>")
HEADING = re.compile(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$")
# Headings that name a part of a post, not the post: the title above them is the one to show.
PART = re.compile(r"^(transcript|caption|on-screen text|images?|top comments|逐字稿|正文|文案|画面文字)\b", re.I)
# The day a post was published, as LinkDigest's files and most notes write it.
DAY = re.compile(r"^\W*(?:posted|published|date|发布(?:日期|时间|于)?|日期)\W*(\d{4}-\d{2}-\d{2})", re.I)
# A file made by LinkDigest holds the post's own words and a model's words about them (key points,
# outline, what a picture shows). Only the first kind can back a quote.
OURS = re.compile(r"^\*\*Platform:\*\* \w", re.M)
OWN_WORDS = re.compile(r"^(?:caption|transcript|on-screen text|images|top comments)\b|^\d+\. ", re.I)
PICTURE = re.compile(r"^(?:\*\*)?image \d+[.:]", re.I)
SHORTENED = re.compile(r"…+|\.{3,}|。{3,}")
GAP = 600     # how far apart the parts of a shortened quote may stand, in characters
ALIKE = 0.45  # below this a passage has nothing to do with the quote

MONEY = "$¥€£"
NUMERALS = set("0123456789〇零一二三四五六七八九十百千万亿两")


def counted(text):
    """What counts in a text, and for each character whether it goes on with the word or number before it."""
    text = unicodedata.normalize("NFKC", text).casefold().replace("−", "-")
    text = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)  # 1,000 is 1000
    text = re.sub(r"(?<=\d)\s+(?=[%‰十百千万亿])|(?<=[$¥€£])\s+(?=\d)", "", text)  # 30 % is 30%, 5 万 is 5万
    kept, joined = [], []
    last, in_number = -2, False  # where the last kept character stood, and whether it was part of a number
    for i, c in enumerate(text):
        before, after = text[i - 1:i], text[i + 1:i + 2]
        part = (c == "." and before.isdigit() and after.isdigit()
                or c == "点" and before in NUMERALS and after in NUMERALS
                or c in "%‰" and before.isdigit()
                or c in MONEY and after.isdigit()
                or c == "-" and after.isdigit() and not re.match(r"[a-z\d%‰)\]]", before))
        if not part and not c.isalnum():
            continue
        touching, number = last == i - 1, bool(part or c in NUMERALS)
        if c.isdigit() and kept and kept[-1].isdigit() and not touching:
            kept.append("|")  # 1-3 is not 13
            joined.append(False)
        word = touching and c < "\u0600" and kept[-1] < "\u0600"
        joined.append(word or touching and number and in_number and kept[-1] + c != "一一")
        kept.append(c)
        last, in_number = i, number
    return "".join(kept), joined


def clock(stamp):
    """0:04 and 00:00:04 as 00:04; an hour and more as 1:02:03."""
    parts = [int(p) for p in stamp.split(":")]
    while len(parts) > 2 and parts[0] == 0:
        parts.pop(0)
    return ":".join(str(p) if i == 0 and len(parts) > 2 else "%02d" % p for i, p in enumerate(parts))


def words_of(quote):
    """A quote without the time in front of it."""
    stamp = STAMP.match(quote)
    return quote[stamp.end():] if stamp else quote


def marks_in(summary):
    for pair in ("「」", "“”", '""'):
        if pair[0] in summary:
            return pair
    return "「」"


class Source:
    """The source texts as one run of characters, each of which knows its line."""

    def __init__(self, files):
        self.lines = []   # (file, line number, text, time, heading, day)
        self.owner = []   # for each character of the run, the index of its line
        self.joined = []  # for each character of the run, whether it goes on with the one before it
        run = ""
        for name, text in files:
            time = heading = day = None
            ours, subtitles, about = bool(OURS.search(text)), False, False
            latest = ""
            rows = text.replace("\r\n", "\n").split("\n")
            for number, row in enumerate(rows, 1):
                cue = CUE.match(row)
                if cue:
                    time, subtitles = clock(cue.group(1)), True
                    continue
                if row.strip().isdigit() and number < len(rows) and CUE.match(rows[number]):
                    continue  # the running number above a subtitle's time
                title = HEADING.match(row)
                if title:
                    time = None
                    about = ours and len(title.group(1)) > 1 and not OWN_WORDS.match(title.group(2))
                    if not about and not PART.match(title.group(2)):
                        heading, day = title.group(2), None
                if about or ours and PICTURE.match(row):
                    continue
                posted = DAY.match(row)
                if posted:
                    day = posted.group(1)
                said = TAG.sub("", row) if subtitles else row
                stamp = None if title else STAMP.match(said)
                if stamp:
                    time, said = clock(stamp.group(1)), said[stamp.end():]
                letters, joined = counted(said)
                if not letters or subtitles and letters == latest:
                    continue
                latest = letters
                if run[-1:].isdigit() and letters[0].isdigit():
                    letters, joined = "|" + letters, [False] + joined
                run += letters
                self.joined += joined
                self.owner += [len(self.lines)] * len(letters)
                self.lines.append((name, number, said.strip(), time, heading, day))
        self.run = run

    def place(self, at):
        name, number, _, time, heading, day = self.lines[self.owner[at]]
        return {"file": name, "line": number, "heading": heading, "day": day, "time": time}

    def after(self, part, start, stop=None):
        """Where a piece of a quote stands next, without cutting a word or a number in half; -1 if nowhere."""
        at = self.run.find(part, start, stop)
        while at >= 0:
            end = at + len(part)
            if not self.joined[at] and not (end < len(self.run) and self.joined[end]):
                return at
            at = self.run.find(part, at + 1, stop)
        return -1

    def matches(self, quote):
        """Every place where the quote stands. Each part of a shortened quote follows the one before it."""
        parts = [p for p in (counted(x)[0] for x in SHORTENED.split(quote)) if p]
        first = self.after(parts[0], 0) if parts else -1
        while first >= 0:
            end = first + len(parts[0])
            for part in parts[1:]:
                at = self.after(part, end, end + GAP + len(part))
                if at < 0:
                    break
                end = at + len(part)
            else:
                yield first
            first = self.after(parts[0], first + 1)

    def find(self, quote):
        for at in self.matches(quote):
            return at
        stamp = STAMP.match(quote)
        for at in self.matches(words_of(quote)) if stamp else ():
            if self.place(at)["time"] == clock(stamp.group(1)):
                return at
        return None

    def closest(self, quote):
        """The passage that looks most like a quote that was not found, as (text, place, likeness)."""
        want = counted(words_of(quote))[0]
        if not want or not self.run:
            return None
        match = difflib.SequenceMatcher(None, self.run, want, autojunk=False)
        hit = match.find_longest_match(0, len(self.run), 0, len(want))
        if hit.size < 2:
            return None
        start = max(0, hit.a - hit.b)
        stop = min(len(self.run), start + len(want))
        likeness = difflib.SequenceMatcher(None, self.run[start:stop], want, autojunk=False).ratio()
        if likeness < ALIKE:
            return None
        first, last = self.owner[start], self.owner[stop - 1]
        text = " ".join(self.lines[i][2] for i in range(first, last + 1))
        return text if len(text) <= 300 else text[:300] + "…", self.place(hit.a), round(likeness, 2)


WORDS = {
    "zh": {
        "none": "总结里没有找到要核对的原话。请把每句原话放在 {open}{close} 里，至少 {least} 个字。",
        "sum": "{all} 句原话，{found} 句逐字对上",
        "bad": "没对上：{quote}",
        "near": "  最接近的原文（{place}）：{text}",
        "far": "  原文里没有相近的句子",
        "good": "对上：{quote}（{place}）",
        "line": "第 {n} 行",
    },
    "en": {
        "none": "No quotes to check in the summary. Put each quote between {open} and {close}, at least {least} characters.",
        "sum": "{all} quotes, {found} found word for word",
        "bad": "Not found: {quote}",
        "near": "  Closest passage ({place}): {text}",
        "far": "  Nothing like it in the source",
        "good": "Found: {quote} ({place})",
        "line": "line {n}",
    },
}


def where(place, many, words):
    said = [place["file"] if many else None, place["heading"], place["day"],
            place["time"] or words["line"].format(n=place["line"])]
    return ("，" if words is WORDS["zh"] else ", ").join(x for x in said if x)


def read(name):
    if name == "-":
        return sys.stdin.read()
    with open(name, encoding="utf-8-sig") as file:
        return file.read()


def main(argv=None):
    ask = argparse.ArgumentParser(
        prog="check_quotes.py", formatter_class=argparse.RawDescriptionHelpFormatter, description=__doc__)
    ask.add_argument("files", nargs="+", metavar="FILE", help="the source text(s), then the summary (- = standard input)")
    ask.add_argument("--marks", help="the two marks around a quote (default 「」, else “”, else straight quotes)")
    ask.add_argument("--min", type=int, default=4, help="skip quotes shorter than this many characters (default 4)")
    ask.add_argument("--all", action="store_true", help="also list the quotes that were found, with heading and time")
    ask.add_argument("--json", action="store_true", help="answer in JSON")
    ask.add_argument("--lang", choices=("zh", "en"), help="language of the answer (default: that of the summary)")
    args = ask.parse_args(argv)
    if len(args.files) < 2:
        ask.error("give the source text and the summary")
    if args.marks is not None and len(args.marks) != 2:
        ask.error("--marks takes exactly two characters, for example 「」")
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        summary = read(args.files[-1])
        source = Source([(name, read(name)) for name in args.files[:-1]])
    except (OSError, UnicodeDecodeError) as error:
        ask.error(str(error))

    opened, closed = args.marks or marks_in(summary)
    lang = args.lang or ("zh" if re.search(r"[\u3400-\u9fff]", summary) else "en")
    words, many = WORDS[lang], len(args.files) > 2
    quotes = re.findall("%s([^%s]+)%s" % (re.escape(opened), re.escape(closed), re.escape(closed)), summary)
    quotes = [q.strip() for q in quotes if len(counted(words_of(q.strip()))[0]) >= args.min]
    if not quotes:
        print(words["none"].format(open=opened, close=closed, least=args.min), file=sys.stderr)
        return 2

    items = []
    for quote in quotes:
        at = source.find(quote)
        item = {"quote": quote, "found": at is not None}
        if at is not None:
            item.update(source.place(at))
        else:
            near = source.closest(quote)
            if near:
                item["closest"] = {"text": near[0], "likeness": near[2], **near[1]}
        items.append(item)
    found = sum(i["found"] for i in items)

    if args.json:
        print(json.dumps({"quotes": len(items), "found": found, "items": items}, ensure_ascii=False, indent=2))
    else:
        for item in items:
            quote = " ".join(item["quote"].split())
            if item["found"]:
                if args.all:
                    print(words["good"].format(quote=quote, place=where(item, many, words)))
                continue
            print(words["bad"].format(quote=quote))
            near = item.get("closest")
            print(words["near"].format(place=where(near, many, words), text=near["text"]) if near else words["far"])
        print(words["sum"].format(all=len(items), found=found))
    return 0 if found == len(items) else 1


if __name__ == "__main__":
    sys.exit(main())
