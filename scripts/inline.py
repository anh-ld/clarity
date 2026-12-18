"""Finish a Clarity page: fill in {{base.css}}, {{world.path}}, and {{src}}, then flag text that is too long or too thin.
Usage: python3 inline.py page.html   (safe to run again after edits)"""
import html, pathlib, re, sys

page = pathlib.Path(sys.argv[1])
src = page.read_text(encoding="utf-8")
for name in ("base.css", "world.path"):
    src = src.replace("{{%s}}" % name, (pathlib.Path(__file__).parent.parent / "assets" / name).read_text(encoding="utf-8"))
tag = re.search(r'<a\b[^>]*class="source"[^>]*>', src)
if source := tag and re.search(r'href="([^"#]+)', tag[0]):
    if "?" not in source[1]:
        src = re.sub(r'(href="{{src}})&(amp;)?', r"\1?", src)
    src = src.replace('href="{{src}}', f'href="{source[1]}')
# Code samples may show {{...}} on purpose.
if left := set(re.findall(r"{{[^{}]*}}", re.sub(r"<(code|pre)\b.*?</\1>", "", src, flags=re.S))):
    print(f"UNFILLED: {', '.join(sorted(left))}. Check the spelling; {{{{src}}}} needs an <a class=\"source\" href=\"...\"> and goes first in a double-quoted href.")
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


visible = re.sub(r"<(style|title|svg|details)\b.*?</\1>", "", src, flags=re.S)
for tag, block in re.findall(r"<(p|li|h2)\b[^>]*>(.*?)</\1>", visible, re.S):
    limit = 25 if tag == "p" else 15
    for sentence in re.split(r"(?<=[.!?;])[)\"”’»]*\s+|(?<=[。！？；])", text(re.sub(r"^<b>.*?</b>", "", block))):
        if count(sentence) > limit:
            print(f"LONG, over {limit} words: {sentence}")

for card in re.findall(r'<section class="card"[^>]*>.*?</section>', visible, re.S):
    # Only full sentences explain; labels and captions don't count.
    words = sum(count(p) for _, p in re.findall(r"<(p|li)\b[^>]*>(.*?)</\1>", card, re.S) if text(p).rstrip("\"'”’»)」』）")[-1:] in tuple(".!?。！？"))
    if not 25 <= words <= 95:
        print(f"{'THIN' if words < 25 else 'HEAVY'}, {words} words of explanation (aim for 30-80): {text(card)[:60]}")

for svg in re.findall(r'<svg (?!class="map")[^>]*viewBox.*?</svg>', src, re.S):
    box = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)', svg)
    if not box:
        print(f"BAD VIEWBOX: {svg[:80]}")
        continue
    width = float(box[1])
    sizes = [float(n) for n in re.findall(r'font-size[=:]\s*"?([\d.]+)', svg)] or [22]  # 22 is the base.css default
    # A phone shows the drawing about 315px wide, so 4.5% of its width is about 14px.
    if "<text" in svg and min(sizes) < width * 0.045:
        print(f"SMALL LABELS: font-size {min(sizes):g} in a drawing {width:g} wide (use at least {width * 0.05:.0f}, or a narrower viewBox)")

cards = re.sub(r'<section class="card more"[^>]*>.*?</section>', "", src, flags=re.S)
for title, body in re.findall(r"<details\b[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>", cards, re.S):
    if not 50 <= count(body) <= 170:
        print(f"DROPDOWN, {count(body)} words (aim for 60-150): {text(title)}")

# No cap on cards: the budget is an average of 130 words per card, hero and closing included.
budget = 130 * max(1, len(re.findall(r'<section class="card"[ >]', src)))
print(f"{count(visible)} visible words (at most {budget}: 130 per card on average). Saved {page}")
