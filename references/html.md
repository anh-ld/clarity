# HTML guide

One self-contained file: no JavaScript, no external requests. Write it like this, keeping `{{base.css}}` as is (don't read or type the shared CSS):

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

Several main sources: one `<a class="source">` each, never one link naming them all. `{{src}}` is the first; link to the others by full URL.

Then run `python3 <skill-dir>/scripts/inline.py <file>`. It fills in the CSS and `{{src}}` (the first `.source` link) and flags long sentences, walls of text, thin cards, broken quiz questions, dead `#` links, and anything loaded from outside the page. Fix every flag in one round, as edits sent together (never resend the whole page), then run it once more. Fix a flag by splitting a sentence or paragraph, turning parallel items into a list, or moving detail to the dropdown, never by dropping content.

**No Python 3** (`python3`, `python`, and `py -3` all fail): never install it. Skip the checks and screenshots, say so in your reply, and fill the page in yourself:
- Replace `{{base.css}}` (and `{{world.path}}`, if used) with that file from `<skill-dir>/assets/`, by shell command, never by retyping.
- Replace each `{{src}}` with the first source link, keeping the final URL valid (one `?`, then `&amp;`).
- Start every quiz `<label>` with `<input type="radio" name="q1">`, using its question's id as the name.
- Search for leftover `{{`: only code samples may keep it.

Once only THIN flags (or none) are left, the script screenshots every SVG you drew, in its real place on the page, and prints the image paths: open them all at once. Each image holds up to 5 drawings: phones at a true 375px on top, desktops below, both read left to right. To view again without the checks, run `python3 <skill-dir>/scripts/view.py <file>`. Don't screenshot with `--window-size=375`: Chrome lays the page out wider and crops it, which looks like overflow.

- **Key figures** (`.stats`): only the numbers picked in the plan; if it picked none, leave `.stats` out. Real measurements only: never words or ideas, and never counts of the page's own parts ("4 steps", "10 tips"). Each label makes sense alone.
- **Overview map:** right after `.stats`, inside the hero. Use a `.flow` or an SVG in the content's real shape, following the diagram rules below; each node's name links to its card (`<a href="#c1">`). Past about 6 nodes, group them so it stays readable at 375px. With a contents list too, the map comes first.
- **Every section is a white card,** except the contents list and the closing box.
- **Contents** (`.toc`): only past about 6 cards, folded in a `<details>` (closed by default) whose summary says "Contents" and the card count in the page's language. Each card gets `id="c1"`, `c2`, ...; the list links to them in order.
- **Quiz** (`.deck`): one full-width slide per question, `id="q1"`, `q2`, .... `.qn` links every card the question tests. `.opts` holds the options as `<label>`s (the script adds their radios); `.whys` holds one reason per option in the same order, opening with ✅ or ❌. Mark the right option and its reason `class="ok"`. `.qnav` links `← Previous` and `Next →` (none before the first or after the last). Picking an option marks it, the right one, and shows both reasons.
- **Good to know** (what you add): `<div class="tiles"><div><span class="emoji">💡</span><div><h3>Good to know</h3><p>..</p><p class="note">From Clarity, not the author</p></div></div></div>`. Reserve 💡 and this title for it.
- **`--dark`:** use `<html data-theme="dark">`.

## Diagrams

Pick the simplest one that fits; when two fit equally, neighboring cards use different ones. A diagram that gets crowded (a flow past about 6 steps, tiles past about 4) splits in two or becomes a list or table; never drop items to fit.

| Content | Use |
| :--- | :--- |
| Ideas, traits | `.tiles` |
| Do / don't | one `.tiles` with a `.good` and a `.bad` box, their emoji ✅ and ❌ (never color alone) |
| Process | `.flow` |
| One factor, between two extremes | `.ends` + `.scale`, 3 positions |
| Two factors crossed (2×2, 3×3) | `<table>`: one factor across, the other down, every cell filled ("no figure given" if the source has none) |
| Layers, before / after, with / without | `.versus` with two `.stack` lists |
| Amounts, shares, time | SVG bars, ring, curve, or axis |
| Branches, trees, networks | SVG dots and lines in their real shape |
| Places | SVG map: read `references/map.md` |

```html
<div class="tiles"><div><span class="emoji">🎯</span><div><h3>..</h3><p>..</p></div></div></div>
<ol class="flow"><li><span class="emoji">📋</span><b>Plan</b><span>2–4 words</span></li></ol>
<div class="ends"><span>🙈 Skip</span><span>Read 👀</span></div>
<div class="scale"><div><span class="emoji">🧪</span><div><h3>..</h3><p>..</p></div></div></div>
<div class="versus"><ul class="stack"><li class="label">Before</li><li>🔐 SSH</li></ul><b>→</b><ul class="stack">..</ul></div>
<figure><svg viewBox="0 0 440 240" role="img" aria-label="..">..</svg><figcaption>..</figcaption></figure>
<div class="cols"><div><h3>..</h3><p>..</p></div></div>
```

- **Text** under a diagram: short paragraphs, a list, or `.cols`.
- **Arrows** mean "leads to". Something that blocks or replaces a step is not the next step, and outcomes that exclude each other (hit or miss) sit side by side, never in one chain.
- **Emoji** are literal, never a pun (🐚 is not a shell). The same thing keeps the same emoji. None inside sentences.
- **SVG** only when size, position, or shape is the point; compute amounts to scale. Networks show what flows: label each line with a verb ("writes", "polls 30s"). Keep the `viewBox` about 440 wide, labels 1–4 words at the default size (22; smaller is unreadable on phones, so cut or space out labels instead), and colors `var(--deep)`, `var(--pop)` for what must stand out, and `var(--edge)` for lines (curves need `fill="none"`).

## Color

**One strong color, everything else neutral.** The CSS puts it on the key figures (accent text on a light tint), the closing box, and arrows; emoji bring the rest. Never add tints, colored borders, gradients, or a color per box: that is the AI look.

- `--a` **main:** name the thing people picture first for this topic (logo, object, or place) and take its color, made rich. If it is orange (even red-orange), yellow, brown, black, white, or grey, take the next thing's color: those turn muddy or colorless. Purple, indigo, and teal only when the thing really has that color.
- `--b` **contrast:** clearly different from `--a`, used only inside SVG diagrams, as `var(--pop)` (it lightens itself in dark mode), to mark the one part that matters.
- `.good` and `.bad` are only for right and wrong.
