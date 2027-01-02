"""Finish a Clarity page: build it if it is in the compact syntax, fill in {{base.css}}, {{world.path}}, {{src}}, and quiz radios, then flag text that is too long or too thin,
broken quiz questions, dead links, and outside files.
With no flags left, it screenshots any SVG drawing (view.py).
Usage: python3 inline.py page.txt [page.html]   (compact syntax; edit the .txt and run again)
       python3 inline.py page.html              (HTML written by hand; safe to run again after edits)"""
import html, pathlib, re, subprocess, sys

from compact import convert

# Piped output on Windows is not UTF-8 by default, so printing Vietnamese or Chinese would crash.
sys.stdout.reconfigure(encoding="utf-8")
flags = []


def flag(message):
    flags.append(message)
    print(message)


written = page = pathlib.Path(sys.argv[1])
src = page.read_text(encoding="utf-8")
if page.suffix != ".html":
    page = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else page.with_suffix(".html")
    src, problems = convert(src)
    for problem in problems:
        flag(problem)
    if not src:
        sys.exit(1)
for name in ("base.css", "world.path"):
    # On one line, so the lines below keep their numbers.
    asset = (pathlib.Path(__file__).parent.parent / "assets" / name).read_text(encoding="utf-8")
    src = src.replace("{{%s}}" % name, " ".join(asset.split("\n")))
tag = re.search(r'<a\b[^>]*class="source"[^>]*>', src)
if source := tag and re.search(r'href="([^"#]+)', tag[0]):
    if "?" not in source[1]:
        src = re.sub(r'(href="{{src}})&(amp;)?', r"\1?", src)
    src = src.replace('href="{{src}}', f'href="{source[1]}')
# Each quiz option gets its radio, named after its question, so the page needs no JavaScript.
src = re.sub(r'<div id="(q\d+)">.*?(?=<div id="q\d+">|</section>)',
             lambda q: re.sub(r'(<label\b[^>]*>)(?!<input)', rf'\1<input type="radio" name="{q[1]}">', q[0]), src, flags=re.S)
# Code samples may show {{...}} on purpose.
if left := set(re.findall(r"{{[^{}]*}}", re.sub(r"<(code|pre)\b.*?</\1>", "", src, flags=re.S))):
    flag(f"UNFILLED: {', '.join(sorted(left))}. Check the spelling; {{{{src}}}} needs an <a class=\"source\" href=\"...\"> and goes first in a double-quoted href.")
page.write_text(src, encoding="utf-8")


def text(markup):
    markup = re.sub(r"</?(?:a|b|code|em|i|strong)\b[^>]*>", "", markup)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", markup)).split())


CJK = r"[\u3040-\u30ff\u3400-\u9fff]"
# Limits are in English words. Vietnamese puts a space between syllables; Chinese and Japanese use none.
# shortcut: rough ratios, and Thai, Lao, and Khmer are still undercounted; tune when a page reads too long or short.
PER_WORD = 1.4 if re.search(r'<html\b[^>]*\blang="vi\b', src) else 1


def count(markup):
    words = text(markup)
    return round(len(re.sub(CJK, " ", words).split()) / PER_WORD + len(re.findall(CJK, words)) / 1.7)


def sentences(markup):
    # Not after one letter and a dot ("U.S.", "e.g."), and semicolons don't end a sentence.
    return [s for s in re.split(r"(?<=[.!?])(?<![\s.(][A-Za-z]\.)[)\"”’»]*\s+|(?<=[。！？])", text(markup)) if s]


def blank(pattern, markup):
    """Replace each match with spaces, so positions still match the saved file."""
    return re.sub(pattern, lambda m: re.sub(r"[^\n]", " ", m[0]), markup, flags=re.S)


def line(found):
    """Line of the written file where this match starts, so a flag can be fixed without searching."""
    return src.count("\n", 0, found.start()) + 1


# Length rules: sentences may be split, content may never be cut, so there is no limit on cards, dropdowns, or the page.
prose = blank(r"<(style|title|svg)\b.*?</\1>", src)
for found in re.finditer(r"<(p|li|h2|td)\b[^>]*>(.*?)</\1>", prose, re.S):
    tag, block = found[1], found[2]
    limit = 15 if tag in ("li", "h2") else 25
    for sentence in sentences(re.sub(r"^<b>.*?</b>", "", block)):
        if count(sentence) > limit:
            flag(f"LONG, line {line(found)}, over {limit} words: {sentence}")
    if tag in ("p", "td") and len(sentences(block)) > 3:
        flag(f"WALL, line {line(found)}, {len(sentences(block))} sentences in one block (split it, or make parallel items a list): {text(block)[:60]}")

visible = blank(r"<details\b.*?</details>", prose)
for found in re.finditer(r'<section\b[^>]*\bclass="card"[^>]*>.*?</section>', visible, re.S):
    card = found[0]
    # Only full sentences explain; labels and captions don't count.
    words = sum(count(p) for _, p in re.findall(r"<(p|li|td)\b[^>]*>(.*?)</\1>", card, re.S) if text(p).rstrip("\"'”’»)」』）")[-1:] in tuple(".!?。！？"))
    if words < 25:
        flag(f"THIN, line {line(found)}, {words} words of explanation (say why the diagram matters; ignore if the diagram already does): {text(card)[:60]}")

for svg in re.findall(r'<svg\b[^>]*viewBox.*?</svg>', src, re.S):
    if re.match(r'<svg\b[^>]*\bclass="map"', svg):
        continue
    box = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)', svg)
    if not box:
        flag(f"BAD VIEWBOX: {svg[:80]}")
        continue
    width = float(box[1])
    # Relative sizes (em, rem, %) say nothing about the drawing's own units.
    sizes = [float(n) for n in re.findall(r'font-size[=:]\s*"?([\d.]+)(?![\d.]|r?em|%)', svg)] or [22]  # 22 is the base.css default
    # A phone shows the drawing about 315px wide, so 4.5% of its width is about 14px.
    if "<text" in svg and min(sizes) < width * 0.045:
        flag(f"SMALL LABELS: font-size {min(sizes):g} in a drawing {width:g} wide (use at least {width * 0.05:.0f}, or a narrower viewBox)")

cards = re.sub(r'<section\b[^>]*\bclass="card more"[^>]*>.*?</section>|<nav\b.*?</nav>', "", src, flags=re.S)
for title, body in re.findall(r"<details\b[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>", cards, re.S):
    if count(body) < 50:
        flag(f"THIN DROPDOWN, {count(body)} words (go deeper: steps, example, numbers, or counter-argument; ignore if the point is complete): {text(title)}")

full = re.findall(r'<section\b(?=[^>]*\bclass="card")[^>]*\bid="(c\d+)"[^>]*>(.*?)</section>', src, re.S)
if any("<details" in c for _, c in full):
    for cid, c in full:
        if "<details" not in c:
            flag(f"NO DROPDOWN: {cid} has none (every card gets one)")

if quiz := re.search(r'<section\b[^>]*\bclass="card quiz".*?</section>', src, re.S):
    tested = set(re.findall(r'href="#(c\d+)"', "".join(re.findall(r'<p class="qn">.*?</p>', quiz[0], re.S))))
    if untested := [c for c in re.findall(r'<section\b[^>]*\bid="(c\d+)"', src) if c not in tested]:
        flag(f"UNTESTED: no quiz question links {', '.join(untested)} (every card needs one)")
    # The CSS reveals reasons by position, for up to 4 options, so a miscount breaks the question silently.
    questions = re.findall(r'<div id="(q\d+)">(.*?)(?=<div id="q\d+">|</section>)', quiz[0], re.S)
    for i, (qid, q) in enumerate(questions, 1):
        options = len(re.findall(r"<label\b", q))
        whys = re.search(r'<div class="whys">(.*?)</div>', q, re.S)
        reasons = len(re.findall(r"<p\b", whys[1])) if whys else 0
        if not 3 <= options <= 4 or reasons != options:
            flag(f"QUIZ {qid}: {options} options, {reasons} reasons (3 or 4 options, one reason each, same order)")
        right = [[bool(re.search(r'class="[^"]*\bok\b', t)) for t in re.findall(rf"<{name}\b[^>]*>", part)]
                 for name, part in (("label", q), ("p", whys[1] if whys else ""))]
        if sum(right[0]) != 1 or right[0] != right[1]:
            flag(f"QUIZ {qid}: mark exactly one option class=\"ok\", and the reason in the same position")
        links = re.findall(r'href="#(q\d+)"', "".join(re.findall(r'<p class="qnav">.*?</p>', q, re.S)))
        expected = [f"q{j}" for j in (i - 1, i + 1) if 1 <= j <= len(questions)]
        if qid != f"q{i}" or links != expected:
            flag(f"QUIZ {qid}: question {i} needs id=\"q{i}\" and .qnav links to {', '.join('#' + e for e in expected) or 'nothing'}")
        if qn := re.search(r'<p class="qn">(.*?)</p>', q, re.S):
            numbers = re.findall(r"\d+", text(qn[1]).split("·")[0])[:2]
            if len(numbers) == 2 and numbers != [str(i), str(len(questions))]:
                flag(f"QUIZ {qid}: .qn says {' of '.join(numbers)}, should be {i} of {len(questions)}")

ids = set(re.findall(r'\bid="([^"]+)"', src))
if dead := sorted({h for h in re.findall(r'href="#([^"]+)"', src) if h not in ids}):
    flag(f"DEAD LINK: nothing on the page has id {', '.join(dead)}")
if outside := re.findall(r'<script\b[^>]*>|<(?:img|iframe|link|source|video|audio)\b[^>]*(?:src|href)="(?:https?:)?//[^>]*>|@import[^;]*;|url\(["\']?(?:https?:)?//[^)]*\)', src):
    flag(f"NOT SELF-CONTAINED: remove {', '.join(o[:80] for o in outside)} (no JavaScript, no outside files)")

if flags and page != written:
    print(f"Lines are those of {written}: fix them there, not in the HTML.")
print(f"{count(visible)} visible words. Saved {page}", flush=True)
# THIN flags may be fine as they are, so only the others hold the screenshot back.
if not [f for f in flags if not f.startswith("THIN")] and re.search(r"<svg\b[^>]*\bviewBox", src):
    subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name("view.py")), str(page)])
