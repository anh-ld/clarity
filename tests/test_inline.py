"""Run: python3 tests/test_inline.py"""
import os, pathlib, re, subprocess, sys, tempfile, unittest

SCRIPT = pathlib.Path(__file__).parent.parent / "scripts" / "inline.py"
LONG = "Câu này " + "rất dài " * 20 + "nhé."
EXPLAINED = "<p>This card explains one idea in a short sentence. It then gives the reason behind that idea. A last sentence shows what happens when you ignore it completely.</p>"

GOOD = f"""<!DOCTYPE html><html lang="en"><style>{{{{base.css}}}}</style>
<a class="source" href="https://example.com/a">source</a>
<section class="card" id="c1"><h2>Takeaway</h2>{EXPLAINED}
<a href="{{{{src}}}}&amp;t=5s">link</a></section></html>"""

# The drawing sits before the card's text, and the long item appears twice: both used to break line numbers.
BROKEN = f"""<!DOCTYPE html><html lang="en">
<section id="c1" class="card"><h2>One</h2>
<svg viewBox="0 0 440 240">
<text style="font-size:1.2em">fine</text></svg><p>Too short.</p></section>
<section class="card" id="c2"><h2>Two</h2>{EXPLAINED}
<svg viewBox="0 0 440 240"><text font-size="9">tiny</text></svg>
<details><summary>Why</summary><p>Short.</p></details></section>
<ul><li>{LONG}</li>
<li>{LONG}</li></ul>
<a href="#nowhere">dead</a></html>"""


COMPACT = f"""lang: en
color: #1a34d8 #e2432a
contents: Contents · {{n}} cards
skip: Sponsor | §9
# A < B & `<main>`
Main idea.
source: 🎬 Talk | https://example.com/a?v=1

## 1️⃣ First
toc: one | §1
> subtitle

:tiles
✅ | Do | use `a | b`
- item
❌ | Don't | a \\| b

{EXPLAINED[3:-4]}

- parent
  - child **bold**
- [spot]({{{{src}}}}&t=5s)

💡 My note:
- mine

💡 Two more:

- also mine

- not mine

? Why?
```
<b>x</b>

## not a card
```

## 🎯 Second
toc: two | §2
{EXPLAINED[3:-4]}

- {LONG}

:flow
📋 | [Plan](#c1) | go

##! Closing
1. **When:** do it.

##? 🧠 Quiz
Q c1, c2: What now?
- bad :: because no
+ good :: because yes
- worse :: also no
Q c2: And now?
+ good :: yes
- bad :: no
- worse :: no

##+ 🚀 More
? Next
- read

note: the end
"""


def run(markup, name="page.html"):
    with tempfile.TemporaryDirectory() as folder:
        page = pathlib.Path(folder) / name
        page.write_text(markup, encoding="utf-8")
        # cp1252 is what piped output gets on Windows.
        done = subprocess.run([sys.executable, str(SCRIPT), str(page)], capture_output=True, encoding="utf-8",
                              env={**os.environ, "PYTHONIOENCODING": "cp1252"})
        page = page.with_suffix(".html")
        return done, page.read_text(encoding="utf-8") if page.exists() else ""


class Inline(unittest.TestCase):
    def test_good_page_is_filled_and_has_no_flags(self):
        done, saved = run(GOOD)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(done.stdout.splitlines()), 1, done.stdout)
        self.assertNotIn("{{", saved)
        self.assertIn('href="https://example.com/a?t=5s"', saved)

    def test_broken_page_flags(self):
        done, _ = run(BROKEN)
        self.assertEqual(done.returncode, 0, done.stderr)
        for expected in ("THIN, line 2,", "LONG, line 8,", "LONG, line 9,", "NO DROPDOWN: c1", "SMALL LABELS: font-size 9 ", "DEAD LINK"):
            self.assertIn(expected, done.stdout)
        self.assertNotIn("font-size 1.2", done.stdout)

    def test_compact_page_is_built(self):
        done, saved = run(COMPACT, "page.txt")
        self.assertEqual(done.returncode, 0, done.stderr)
        flags = [f for f in done.stdout.splitlines() if not f.startswith(("THIN", "Lines are", "NO DROPDOWN: c2"))]
        # The long item is the only mistake, and its line is the one in the .txt.
        line = COMPACT.splitlines().index(f"- {LONG}") + 1
        self.assertEqual(len(flags), 2, done.stdout)
        self.assertTrue(flags[0].startswith(f"LONG, line {line},"), done.stdout)
        for expected in ("<h1>A &lt; B &amp; <code>&lt;main&gt;</code></h1>", "Contents · 2 cards", '<a href="#c2"><b>two</b><span>§2</span></a>',
                         "<a><b>Sponsor</b>", '<div class="good">', "<code>a | b</code>", "<p>a | b</p>", "<li>child <b>bold</b></li></ul></li>",
                         'href="https://example.com/a?v=1&amp;t=5s"', "<p>My note:</p><ul><li>mine</li></ul><p class=\"note\">From Clarity, not the author",
                         "<p>Two more:</p><ul><li>also mine</li></ul><p class=\"note\">", "<ul><li>not mine</li></ul>", "&lt;b&gt;x&lt;/b&gt;\n\n## not a card</code></pre>",
                         'QUESTION 1 OF 2 · <a href="#c1">one</a>, <a href="#c2">two</a>', '<label class="ok"><input type="radio" name="q1">good</label>',
                         '<p class="ok">✅ because yes</p>', '<a href="#q1">← Previous</a></p>', '<p class="note">the end</p>'):
            self.assertIn(expected, re.sub(r"(?<=[>])\n+(?=<)", "", saved))
        for tag in ("section", "div", "details", "ul", "ol", "li", "p", "header", "nav", "main"):
            self.assertEqual(len(re.findall(rf"<{tag}\b", saved)), saved.count(f"</{tag}>"), tag)

    def test_compact_mistakes_are_flagged(self):
        page = "lang: vi\n# T\n\n## No emoji\n:tiles\nonly text\n\n:flwo\n\n💡 note\n\n<div>\nopen\n"
        done, _ = run(page, "page.txt")
        for expected in ("no color:", "line 4: a card heading", "line 6: :tiles rows", "line 8: unknown diagram", "line 10: add a know:", "line 12: this <div> never closes"):
            self.assertIn(expected, done.stdout)
        self.assertEqual(run("no title", "page.txt")[0].returncode, 1)

    def test_guide_examples_build(self):
        blocks = re.findall(r"```text\n(.*?)```", (SCRIPT.parent.parent / "references" / "html.md").read_text(encoding="utf-8"), re.S)
        page, diagrams, quiz = blocks
        done, _ = run(page.replace("##! ", diagrams + "\n##! ").replace("##+ ", quiz + "\n##+ "), "page.txt")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("SYNTAX", done.stdout)


if __name__ == "__main__":
    unittest.main()
