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
if 'href="{{src}}' in src:
    print('BROKEN LINKS: {{src}} needs an <a class="source" href="...">')
page.write_text(src, encoding="utf-8")


def text(markup):
    markup = re.sub(r"</?(?:a|b|code|em|i|strong)\b[^>]*>", "", markup)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", markup)).split())


def count(markup):
    return len(text(markup).split())


visible = re.sub(r"<(style|title|svg|details)\b.*?</\1>", "", src, flags=re.S)
for tag, block in re.findall(r"<(p|li|h2)\b[^>]*>(.*?)</\1>", visible, re.S):
    limit = 25 if tag == "p" else 15
    for sentence in re.split(r"(?<=[.!?;])[)\"”’»]*\s+", text(re.sub(r"^<b>.*?</b>", "", block))):
        if count(sentence) > limit:
            print(f"LONG, over {limit} words: {sentence}")

for card in re.findall(r'<section class="card"[^>]*>.*?</section>', visible, re.S):
    # Only full sentences explain; labels and captions don't count.
    words = sum(count(p) for _, p in re.findall(r"<(p|li)\b[^>]*>(.*?)</\1>", card, re.S) if text(p).rstrip("\"'”’»)")[-1:] in tuple(".!?"))
    if not 25 <= words <= 95:
        print(f"{'THIN' if words < 25 else 'HEAVY'}, {words} words of explanation (aim for 30-80): {text(card)[:60]}")

for svg in re.findall(r'<svg (?!class="map")[^>]*viewBox.*?</svg>', src, re.S):
    width = float(re.search(r'viewBox="\S+ \S+ (\S+)', svg)[1])
    sizes = [float(n) for n in re.findall(r'font-size[=:]\s*"?([\d.]+)', svg)]
    if sizes and min(sizes) < width * 0.038:
        print(f"SMALL LABELS: font-size {min(sizes):g} in a drawing {width:g} wide (use at least {width * 0.042:.0f})")

cards = re.sub(r'<section class="card more"[^>]*>.*?</section>', "", src, flags=re.S)
for title, body in re.findall(r"<details\b[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>", cards, re.S):
    if not 50 <= count(body) <= 170:
        print(f"DROPDOWN, {count(body)} words (aim for 60-150): {text(title)}")

print(f"{count(visible)} visible words (at most 800). Saved {page}")
