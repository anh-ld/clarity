# HTML by hand

Only when Python 3 is missing. The rules in `references/html.md` still hold; this replaces its syntax. Keep `{{base.css}}` as is while writing (don't read or type the shared CSS):

```html
<!DOCTYPE html><html lang="PAGE LANGUAGE"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Clarity — ...</title>
<style>:root{--a:...;--b:...}
{{base.css}}</style>
<main class="page">
<header class="hero"><h1>...</h1><p>main idea</p><a class="source" href="...">🎬 ...</a>
<div class="stats"><div><span class="emoji">🔍</span><b>~100%</b>label</div>...</div></header>
<nav class="toc" aria-label="Contents"><details><summary>Contents · 8 cards</summary><ol><li><a href="#c1"><b>2–5 word topic</b><span>§1.2</span></a></li>...</ol></details></nav>
<section class="card" id="c1"><header class="head"><span>📖</span><div><h2>takeaway</h2><p>optional subtitle</p></div></header>
diagram, text
<details><summary>question</summary>...<p><a href="{{src}}&amp;t=57s">...</a></p></details></section>
<section class="anchor"><h2>main idea</h2><ol><li><b>When:</b> ...</li></ol></section>
<section class="card quiz" id="quiz"><header class="head"><span>🧠</span><div><h2>Check yourself</h2><p>8 questions · pick an answer to see why</p></div></header>
<div class="deck"><div id="q1"><p class="qn">QUESTION 1 OF 8 · <a href="#c2">topic</a></p><h3>situation and question</h3>
<div class="opts"><label>option</label><label class="ok">option</label>...</div>
<div class="whys"><p>❌ why the 1st fails</p><p class="ok">✅ why the 2nd is right</p>...</div>
<p class="qnav"><a href="#q2">Next →</a></p></div>...</div></section>
<section class="card more"><header class="head">...</header><details>...</details><p class="note">source note</p></section>
</main>
```

Then fill the page in yourself:
- Replace `{{base.css}}` (and `{{world.path}}`, if used) with that file from `<skill-dir>/assets/`, by shell command, never by retyping.
- Replace each `{{src}}` with the first source link, keeping the final URL valid (one `?`, then `&amp;`).
- Start every quiz `<label>` with `<input type="radio" name="q1">`, using its question's id as the name.
- Search for leftover `{{`: only code samples may keep it.
- **Several main sources:** one `<a class="source">` each. `{{src}}` is the first; link to the others by full URL.
- **Overview map:** right after `.stats`, inside the hero.
- **Contents:** each card gets `id="c1"`, `c2`, ...; the list links to them in order.
- **Quiz:** one slide per question, `id="q1"`, `q2`, .... `.whys` holds one reason per option in the same order. Mark the right option and its reason `class="ok"`. `.qnav` has no Previous on the first and no Next on the last.
- **Good to know:** `<div class="tiles"><div><span class="emoji">💡</span><div><h3>Good to know</h3><p>..</p><p class="note">From Clarity, not the author</p></div></div></div>`.
- **Do / don't:** `class="good"` and `class="bad"` on the two boxes of one `.tiles`.
- **`--dark`:** `<html data-theme="dark">`.

```html
<div class="tiles"><div><span class="emoji">🎯</span><div><h3>..</h3><p>..</p></div></div></div>
<ol class="flow"><li><span class="emoji">📋</span><b>Plan</b><span>2–4 words</span></li></ol>
<div class="ends"><span>🙈 Skip</span><span>Read 👀</span></div>
<div class="scale"><div><span class="emoji">🧪</span><div><h3>..</h3><p>..</p></div></div></div>
<div class="versus"><ul class="stack"><li class="label">Before</li><li>🔐 SSH</li></ul><b>→</b><ul class="stack">..</ul></div>
<figure><svg viewBox="0 0 440 240" role="img" aria-label="..">..</svg><figcaption>..</figcaption></figure>
<div class="cols"><div><h3>..</h3><p>..</p></div></div>
```

