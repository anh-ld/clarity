"""Run: python3 tests/test_inline.py"""
import os, pathlib, subprocess, sys, tempfile, unittest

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


def run(markup):
    with tempfile.TemporaryDirectory() as folder:
        page = pathlib.Path(folder) / "page.html"
        page.write_text(markup, encoding="utf-8")
        # cp1252 is what piped output gets on Windows.
        done = subprocess.run([sys.executable, str(SCRIPT), str(page)], capture_output=True, encoding="utf-8",
                              env={**os.environ, "PYTHONIOENCODING": "cp1252"})
        return done, page.read_text(encoding="utf-8")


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


if __name__ == "__main__":
    unittest.main()
