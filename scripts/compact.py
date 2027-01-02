"""Turn a compact Clarity page (the syntax in references/html.md) into HTML. Used by inline.py.
Every block lands on the line it was written on, so a flag's line number is right for the compact file."""
import html, re

RAW = "figure|svg|div|table|ul|ol|dl|pre|p|h3|blockquote"
INLINE = re.compile(r"</?(?:a|abbr|b|br|code|del|em|i|kbd|mark|s|small|span|strong|sub|sup|u)\b[^<>]*>")
ITEM = re.compile(r"(\s*)(?:[-*]|(\d+)[.)])\s+(.*)")
SECTION = re.compile(r"##([!?+]?) +(.+)")
QUESTION = re.compile(r"Q((?:[\s,]+#?c\d+)+)\s*[:|]\s*(.+)")
LABELS = {"know": "Good to know | From Clarity, not the author", "quiz": "QUESTION {i} OF {n} | ← Previous | Next →"}


def inline(text):
    """Markdown bold, italic, code, and links to HTML; simple inline tags pass through, any other < is text."""
    held = []

    def hold(markup):
        held.append(markup)
        return f"\0{len(held) - 1}\0"

    text = re.sub(r"(`+)(.+?)\1", lambda m: hold(f"<code>{html.escape(m[2].strip(), quote=False)}</code>"), text)
    text = re.sub(r"\\([\\`*|\[\]<])", lambda m: hold(html.escape(m[1])), text)
    text = INLINE.sub(lambda m: hold(m[0]), text)
    text = re.sub(r"\[([^\[\]]+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)",
                  lambda m: hold(f'<a href="{html.escape(m[2].replace("&amp;", "&"))}">') + m[1] + hold("</a>"), text)
    text = re.sub(r"&(?!#?\w+;)", "&amp;", text).replace("<", "&lt;")
    text = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![\w*])\*(?=\S)([^*]+?)(?<=\S)\*(?![\w*])", r"<em>\1</em>", text)
    return re.sub(r"\0(\d+)\0", lambda m: held[int(m[1])], text)


def cells(row):
    """Split on |, but not on \\| or inside `code`."""
    row = row.strip()
    if len(row) > 1 and row[0] == row[-1] == "|":
        row = row[1:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|(?=(?:[^`]*`[^`]*`)*[^`]*$)", row)]


def is_emoji(text):
    # Keycaps (1️⃣) hold a digit, and ℹ counts as a letter.
    return bool(text) and ("\u20e3" in text or not any(c.isalnum() and c != "ℹ" for c in text))


def convert(source):
    """Return (html, problems)."""
    lines = source.lstrip("\ufeff").splitlines()
    out, problems = [""] * (len(lines) + 1), []

    def bad(i, message):
        problems.append(f"SYNTAX, line {i + 1}: {message}")

    def emit(i, markup):
        out[i] += markup

    # First pass: settings above the title, and what the contents list and the quiz need to know in advance.
    settings, skipped, cards, title, total, fenced = {}, [], [], None, 0, False
    for i, row in enumerate(lines):
        if row.startswith("```"):
            fenced = not fenced
        if fenced:
            continue
        if title is None:
            if row.startswith("# "):
                title, start = row[2:].strip(), i
            elif m := re.match(r"(\w+):\s*(.+)", row):
                if m[1] == "skip":
                    skipped.append(cells(m[2]))
                elif m[1] in ("lang", "theme", "color", "contents", "know", "quiz"):
                    settings[m[1]] = m[2].strip()
                else:
                    bad(i, f'unknown setting "{m[1]}"')
            elif row.strip() and row.strip() != "---":
                bad(i, "only settings go above the # title")
        elif m := SECTION.match(row):
            if not m[1]:
                cards.append([m[2], None])
        elif row.startswith("toc:") and cards:
            cards[-1][1] = cells(row[4:])
        elif QUESTION.match(row):
            total += 1
    if title is None:
        return "", problems + ["SYNTAX: no # title line"]
    for name in ("lang", "color"):
        if name not in settings:
            problems.append(f"SYNTAX: no {name}: line above the title")
    lang = settings.get("lang", "en")

    def label(i, name):
        if name not in settings and not lang.lower().startswith("en"):
            bad(i, f"add a {name}: line above the title, in the page's language")
            settings[name] = LABELS[name]
        return (cells(settings.get(name, LABELS[name])) + ["", "", ""])[:3]

    def topic(number):
        """A card's short name: its toc: line, else its heading."""
        if not 1 <= number <= len(cards):
            return f"c{number}"
        heading, toc = cards[number - 1]
        return toc[0] if toc else heading.split(" ", 1)[-1]

    colors = re.findall(r"[^\s,]+\([^)]*\)|[^\s,]+", settings.get("color", "#1a5fb4 #d9480f"))
    if len(colors) != 2:
        problems.append("SYNTAX: color: needs the main and the contrast color, like color: #1a34d8 #e2432a")
    theme = ' data-theme="dark"' if settings.get("theme") == "dark" else ""
    emit(0, f'<!DOCTYPE html><html lang="{html.escape(lang)}"{theme}><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>Clarity — {html.escape(re.sub(r'[*`]', '', title), quote=False)}</title>"
            f'<style>:root{{--a:{colors[0]};--b:{colors[-1]}}} {{{{base.css}}}}</style><main class="page">')
    emit(start, f'<header class="hero"><h1>{inline(title)}</h1>')

    section, dropdown, question, options = "hero", False, 0, []

    def close(i, whole=True):
        """Close the open dropdown and quiz question, and the section too if whole."""
        nonlocal dropdown, options, question
        if dropdown:
            emit(i, "</details>")
            dropdown = False
        if section == "quiz" and question and (options or whole):
            _, back, ahead = label(i, "quiz")
            emit(i, '<div class="opts">' + "".join(f'<label{" class=" + chr(34) + "ok" + chr(34) if ok else ""}>{inline(o)}</label>' for ok, o, _ in options) + "</div>")
            emit(i, '<div class="whys">' + "".join(f'<p class="ok">✅ {inline(w)}</p>' if ok else f"<p>❌ {inline(w)}</p>" for ok, _, w in options) + "</div>")
            emit(i, '<p class="qnav">' + (f'<a href="#q{question - 1}">{inline(back)}</a>' if question > 1 else "")
                 + (f'<a href="#q{question + 1}">{inline(ahead)}</a>' if question < total else "") + "</p></div>")
            options = []
        if whole:
            if section == "quiz":
                emit(i, "</div>" if question else "")
                question = 0
            emit(i, "</header>" if section == "hero" else "</section>")

    def contents(i):
        if "contents" not in settings:
            return
        name = html.escape(settings["contents"].replace("{n}", str(len(cards))), quote=False)
        emit(i, f'<nav class="toc" aria-label="{html.escape(name)}"><details><summary>{name}</summary><ol>')
        rows = [(f' href="#c{n}"', toc or [topic(n)]) for n, (_, toc) in enumerate(cards, 1)] + [("", s) for s in skipped]
        for link, row in rows:
            emit(i, f"<li><a{link}><b>{inline(row[0])}</b><span>{inline(row[1]) if len(row) > 1 else ''}</span></a></li>")
        emit(i, "</ol></details></nav>")
        for n, (_, toc) in enumerate(cards, 1):
            if not toc:
                problems.append(f"SYNTAX: card c{n} needs a toc: line for the contents list")

    def block_rows(i):
        """The lines after i, up to a blank one or the next block."""
        end = i + 1
        while end < len(lines) and lines[end].strip() and not re.match(r"##|\? |\?\+ |:\w|```", lines[end]):
            end += 1
        return end

    def boxed(i, row, name):
        """One emoji | name | text row."""
        c = cells(row)
        if len(c) < 2 or not is_emoji(c[0]):
            bad(i, f":{name} rows are emoji | name | text")
            c = [""] + c if not is_emoji(c[0]) else c + [""]
        return c

    def diagram(i, name, rest):
        end = block_rows(i)
        rows = range(i + 1, end)
        if not rows:
            bad(i, f":{name} has no rows under it")
        if name in ("tiles", "scale"):
            if name == "scale":
                ends = cells(rest)
                if len(ends) != 2:
                    bad(i, ":scale needs its two ends, like :scale 🙈 Skip | Read 👀")
                emit(i, '<div class="ends">' + "".join(f"<span>{inline(e)}</span>" for e in ends) + "</div>")
            emit(i, f'<div class="{name}">')
            opened = listed = False
            for r in rows:
                item = re.match(r"\s*[-*]\s+(.*)", lines[r])
                if item and opened:
                    emit(r, ("" if listed else "<ul>") + f"<li>{inline(item[1])}</li>")
                    listed = True
                    continue
                emit(r, ("</ul>" if listed else "") + ("</div></div>" if opened else ""))
                listed, opened, c = False, True, boxed(r, lines[r], name)
                side = {"✅": ' class="good"', "❌": ' class="bad"'}.get(c[0], "") if name == "tiles" else ""
                emit(r, f'<div{side}><span class="emoji">{c[0]}</span><div><h3>{inline(c[1])}</h3>' + "".join(f"<p>{inline(p)}</p>" for p in c[2:] if p))
            emit(end - 1, ("</ul>" if listed else "") + ("</div></div>" if opened else "") + "</div>")
        elif name == "flow":
            emit(i, '<ol class="flow">')
            for r in rows:
                c = boxed(r, lines[r], name)
                emit(r, f'<li><span class="emoji">{c[0]}</span><b>{inline(c[1])}</b><span>{inline(" ".join(c[2:]))}</span></li>')
            emit(end - 1, "</ol>")
        elif name == "cols":
            emit(i, '<div class="cols">')
            for r in rows:
                c = cells(lines[r])
                emit(r, f"<div><h3>{inline(c[0])}</h3>" + "".join(f"<p>{inline(p)}</p>" for p in c[1:] if p) + "</div>")
            emit(end - 1, "</div>")
        elif name == "versus":
            pairs = [cells(lines[r]) for r in rows]
            for r, pair in zip(rows, pairs):
                if len(pair) != 2:
                    bad(r, ":versus rows are left | right (leave a side empty if it has nothing)")
            sides = ["".join(f'<li{" class=" + chr(34) + "label" + chr(34) if k == 0 else ""}>{inline(p[s])}</li>'
                             for k, p in enumerate(pairs) if len(p) > s and p[s]) for s in (0, 1)]
            emit(i, f'<div class="versus"><ul class="stack">{sides[0]}</ul><b>→</b><ul class="stack">{sides[1]}</ul></div>')
        elif name == "keys":
            emit(i, '<ol class="keys">' + "".join(f"<li><b>{inline(c[0])}</b>{inline(' '.join(c[1:]))}</li>" for c in (cells(lines[r]) for r in rows)) + "</ol>")
        return end

    i, card, last = start + 1, 0, len(lines)
    while i < last:
        row = lines[i]
        if not row.strip():
            i += 1
        elif m := SECTION.match(row):
            close(i)
            if section == "hero":
                contents(i)
            section = {"": "card", "!": "closing", "?": "quiz", "+": "more"}[m[1]]
            if section == "closing":
                emit(i, f'<section class="anchor"><h2>{inline(m[2])}</h2>')
                i += 1
                continue
            emoji, _, heading = m[2].partition(" ")
            if not is_emoji(emoji) or not heading:
                bad(i, "a card heading is ## emoji takeaway")
                emoji, heading = "", m[2]
            if section == "card":
                card += 1
            emit(i, {"card": f'<section class="card" id="c{card}">', "quiz": '<section class="card quiz" id="quiz">', "more": '<section class="card more">'}[section])
            emit(i, f'<header class="head"><span>{emoji}</span><div><h2>{inline(heading)}</h2>')
            i += 1
            while i < last and (lines[i].startswith(("toc:", "> ")) or not lines[i].strip()):
                if lines[i].startswith("> "):
                    emit(i, f"<p>{inline(lines[i][2:])}</p>")
                i += 1
            emit(i - 1, "</div></header>" + ('<div class="deck">' if section == "quiz" and total else ""))
        elif row.startswith("toc:"):
            bad(i, "toc: goes right under a card's ## heading")
            i += 1
        elif section == "quiz" and (m := QUESTION.match(row)):
            close(i, whole=False)
            question += 1
            links = ", ".join(f'<a href="#{c}">{inline(topic(int(c[1:])))}</a>' for c in re.findall(r"c\d+", m[1]))
            counter = label(i, "quiz")[0].replace("{i}", str(question)).replace("{n}", str(total))
            emit(i, f'<div id="q{question}"><p class="qn">{inline(counter)} · {links}</p><h3>{inline(m[2])}</h3>')
            i += 1
        elif section == "quiz" and question and (m := re.match(r"([-+])\s+(.*)", row)):
            option, found, why = m[2].partition("::")
            if not found:
                bad(i, "a quiz option is - option :: why it fails, or + option :: why it is right")
            options.append((m[1] == "+", option.strip(), why.strip().lstrip("✅❌ ")))
            i += 1
        elif section == "hero" and row.startswith("source:"):
            name, _, link = row[7:].rpartition("|")
            if not name.strip() or not link.strip():
                bad(i, "a source is source: emoji label | URL")
            emit(i, f'<a class="source" href="{html.escape(link.strip().replace("&amp;", "&"))}">{inline(name.strip())}</a>')
            i += 1
        elif section == "hero" and row.startswith("stat:"):
            emit(i, '<div class="stats">')
            while i < last and lines[i].startswith("stat:"):
                c = boxed(i, lines[i][5:], "stat")
                emit(i, f'<div><span class="emoji">{c[0]}</span><b>{inline(c[1])}</b>{inline(" ".join(c[2:]))}</div>')
                i += 1
            emit(i - 1, "</div>")
        elif m := re.match(r"\?(\+?) +(.+)", row):
            if section in ("hero", "quiz", "closing"):
                bad(i, "a dropdown goes inside a card")
            if dropdown:
                emit(i, "</details>")
            emit(i, f"<details{' open' if m[1] else ''}><summary>{inline(m[2])}</summary>")
            dropdown = True
            i += 1
        elif m := re.match(r":(tiles|flow|scale|versus|cols|keys)\b(.*)", row):
            i = diagram(i, m[1], m[2])
        elif re.match(r":\w+\s*$", row):
            bad(i, f"unknown diagram {row.strip()}")
            i += 1
        elif row.startswith("```"):
            end = next((j for j in range(i + 1, last) if lines[j].startswith("```")), last)
            if end == last:
                bad(i, "this ``` code block never closes")
            emit(min(i + 1, last), "<pre><code>")
            for j in range(i + 1, end):
                emit(j, html.escape(lines[j], quote=False))
            emit(max(end - 1, min(i + 1, last)), "</code></pre>")
            i = end + 1
        elif m := re.match(rf"\s*<({RAW})\b", row):
            depth, j = 0, i
            while j < last:
                depth += len(re.findall(rf"<{m[1]}\b", lines[j])) - lines[j].count(f"</{m[1]}>")
                emit(j, lines[j])
                j += 1
                if depth <= 0:
                    break
            if depth > 0:
                bad(i, f"this <{m[1]}> never closes")
            i = j
        elif row.startswith("💡"):
            name, whose, _ = label(i, "know")
            emit(i, f'<div class="tiles"><div><span class="emoji">💡</span><div><h3>{inline(name)}</h3>')
            listed = False
            while i < last and lines[i].strip():
                text = re.sub(r"^💡\s*", "", lines[i].strip())
                item = ITEM.match(text)
                if bool(item) != listed:
                    emit(i, "<ul>" if item else "</ul>")
                    listed = bool(item)
                emit(i, f"<li>{inline(item[3])}</li>" if item else f"<p>{inline(text)}</p>")
                i += 1
                # "Three things:", a blank line, then a list: the list is still ours, so it stays in the box.
                if text.endswith(":") and i + 1 < last and not lines[i].strip() and ITEM.match(lines[i + 1]):
                    i += 1
            emit(i - 1, ("</ul>" if listed else "") + f'<p class="note">{inline(whose)}</p></div></div></div>')
        elif row.lstrip().startswith("|"):
            header = i + 1 < last and re.fullmatch(r"[\s|:-]*-[\s|:-]*", lines[i + 1])
            emit(i, "<table>")
            first = i
            while i < last and lines[i].lstrip().startswith("|"):
                if not (header and i == first + 1):
                    kind = "th" if header and i == first else "td"
                    line = lines[i].strip()
                    emit(i, "<tr>" + "".join(f"<{kind}>{inline(c)}</{kind}>" for c in cells(line if line.endswith("|") else line + "|")) + "</tr>")
                i += 1
            emit(i - 1, "</table>")
        elif m := re.match(r"(###+) +(.+)", row):
            emit(i, f"<h3>{inline(m[2])}</h3>")
            i += 1
        elif row.startswith("note:"):
            emit(i, f'<p class="note">{inline(row[5:].strip())}</p>')
            i += 1
        elif row.startswith("> "):
            emit(i, f"<blockquote>{inline(row[2:])}</blockquote>")
            i += 1
        elif ITEM.match(row):
            stack = []
            while i < last:
                m = ITEM.match(lines[i])
                if not m:
                    # A blank line inside a list is fine when another item follows.
                    if not lines[i].strip() and stack and i + 1 < last and (n := ITEM.match(lines[i + 1])) and (len(n[1]) > stack[0][0] or bool(n[2]) == (stack[0][1] == "ol")):
                        i += 1
                        continue
                    break
                indent, kind, item, at = len(m[1]), "ol" if m[2] else "ul", m[3], i
                i += 1
                while i < last and re.match(r"\s+\S", lines[i]) and not ITEM.match(lines[i]):
                    item += " " + lines[i].strip()
                    i += 1
                while len(stack) > 1 and indent < stack[-1][0]:
                    emit(at, f"</li></{stack.pop()[1]}>")
                if stack and indent <= stack[-1][0]:
                    emit(at, "</li>")
                    if stack[-1][1] != kind:
                        emit(at, f"</{stack.pop()[1]}>")
                        stack.append((indent, kind))
                        emit(at, f"<{kind}>")
                else:
                    stack.append((indent, kind))
                    emit(at, f"<{kind}" + (f' start="{m[2]}"' if m[2] and m[2] != "1" else "") + ">")
                emit(at, f"<li>{inline(item)}")
            emit(i - 1, "".join(f"</li></{kind}>" for _, kind in reversed(stack)))
        else:
            at, words = i, [row.strip()]
            i += 1
            while i < last and lines[i].strip() and not re.match(rf"#|\?\+? |:\w|```|\||💡|> |(?:note|source|stat|toc):|\s*<(?:{RAW})\b", lines[i]) and not ITEM.match(lines[i]) and not (section == "quiz" and re.match(r"\+ |Q[\s,]+#?c\d", lines[i])):
                words.append(lines[i].strip())
                i += 1
            emit(at, f"<p>{inline(' '.join(words))}</p>")
    close(last)
    emit(last, "</main></html>")
    return "\n".join(out) + "\n", problems
