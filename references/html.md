# HTML guide

Write the page in the compact syntax below, a small Markdown; the script turns it into one self-contained HTML file (no JavaScript, no external requests). It adds every tag, id, and class, the CSS, the contents list, question numbers and links, so type none of them. This guide is all you need: don't open the scripts or the CSS.

```text
lang: en
color: #1a34d8 #e2432a
contents: Contents · {n} cards
# Page title
The main idea.
source: 🎬 Talk by A. Person, 2026 | https://example.com/talk
stat: 🔍 | ~100% | what it measures

## 📖 The takeaway
toc: 2–5 word topic | §1.2
> optional subtitle

:flow
📋 | Plan | 2–4 words
🔨 | [Build](#c2) | 2–4 words

A paragraph, with **bold**, *italic*, `code`, and a [link](https://example.com).

- a list item

💡 What you add yourself; the box and its "not the author" line come with it.
- a list right under it goes in the box too

? The question this dropdown answers
Everything down to the next `?` or `##` is inside it: text, lists, tables, diagrams.
[12:05]({{src}}&t=725s)

##! The main idea, as the closing box
1. **Before you delegate:** ...

##+ 🚀 Go deeper
? Where to go next
- **Read more:** ...

note: source note
```

- **Settings,** above the title: `lang` and `color` (main, then contrast) always; `contents` only past about 6 cards ({n} = card count; then every card needs a `toc:` line); `skip: topic | §2.1`, one per source section no card covers; `theme: dark` for `--dark`. Page not in English: translate the labels too, `know: Good to know | From Clarity, not the author` (no author: "not the source"; an English page with no author sets this too).
- **Cards** are numbered in order: link to them as `#c1`, `#c2`, .... `?+` instead of `?` starts a dropdown open.
- **Sources:** one `source:` line per main source, never one naming them all. `{{src}}` is the first one's URL; link to the others by full URL.
- **Blocks:** leave a blank line after each. Tables are Markdown tables; code goes in ``` fences. Write `\|` for a | inside a row, and put a literal tag in backticks.
- **Anything else,** such as an SVG `<figure>`, is plain HTML, starting on its own line.

**Diagrams:**

```text
:tiles
🎯 | Name | text
- optional list item in the same box
✅ | Do | a green box
❌ | Don't | a red box

:scale 🙈 Skip | Read 👀
🧪 | Name | text

:versus
Before | After
🔐 SSH | 🔑 Passkey

:cols
Name | text
```
```html
<figure><svg viewBox="0 0 440 240" role="img" aria-label="..">..</svg><figcaption>..</figcaption></figure>
```

**Quiz,** only when it is on, between the closing and Go deeper. `Q` lists the cards it tests; `+` marks the right option. Page not in English: add `quiz: QUESTION {i} OF {n} | ← Previous | Next →` to the settings, translated.

```text
##? 🧠 Check yourself
> Pick an answer to see why
Q c2, c5: situation and question
- tempting option :: why it fails
+ right option :: why it is right
- other option :: why it fails
```

## Build

Write the page and run the script **in one command** if your shell allows it. Keep the `.txt` in a temporary folder; the HTML goes to the output path:

```bash
cat > <tmp>/clarity-<slug>.txt <<'CLARITY'
...
CLARITY
python3 <skill-dir>/scripts/inline.py <tmp>/clarity-<slug>.txt <output_dir>/clarity-<slug>.html
```

It flags syntax slips, long sentences, walls of text, thin cards, broken quiz questions, dead `#` links, and anything loaded from outside the page, with line numbers of the `.txt`. Fix every flag in one round, as edits to the `.txt` sent together (never resend the whole page, never edit the HTML), and rerun the script in the same command. Fix a flag by splitting a sentence or paragraph, turning parallel items into a list, or moving detail to the dropdown, never by dropping content.

**No Python 3** (`python3`, `python`, and `py -3` all fail): never install it. Write the HTML yourself, following `references/raw-html.md`. Skip the checks and screenshots, and say so in your reply.

Once only THIN flags (or none) are left, the script screenshots every SVG you drew, in its real place on the page, and prints the image paths: open them all at once. Each image holds up to 5 drawings: phones at a true 375px on top, desktops below, both read left to right. To view again without the checks, run `python3 <skill-dir>/scripts/view.py <html file>`. Don't screenshot with `--window-size=375`: Chrome lays the page out wider and crops it, which looks like overflow.

## Parts of the page

- **Key figures** (`stat:`): only the numbers picked in the plan; if it picked none, write no `stat:` line. Real measurements only: never words or ideas, and never counts of the page's own parts ("4 steps", "10 tips"). Each label makes sense alone.
- **Overview map:** right after the `stat:` lines, above the first card. Use a `:flow` or an SVG in the content's real shape, following the diagram rules below; each node's name links to its card. Past about 6 nodes, group them so it stays readable at 375px.
- **Good to know** (`💡`): only for what you add. Reserve 💡 for it.

## Diagrams

Pick the simplest one that fits; when two fit equally, neighboring cards use different ones. A diagram that gets crowded (a flow past about 6 steps, tiles past about 4) splits in two or becomes a list or table; never drop items to fit.

| Content | Use |
| :--- | :--- |
| Ideas, traits | `:tiles` |
| Do / don't | one `:tiles` with a ✅ and a ❌ row |
| Process | `:flow` |
| One factor, between two extremes | `:scale`, 3 rows |
| Two factors crossed (2×2, 3×3) | a table: one factor across, the other down, every cell filled ("no figure given" if the source has none) |
| Layers, before / after, with / without | `:versus`, labels in its first row |
| Amounts, shares, time | SVG bars, ring, curve, or axis |
| Branches, trees, networks | SVG dots and lines in their real shape |
| Places | SVG map: read `references/map.md` |

- **Text** under a diagram: short paragraphs, a list, or `:cols`.
- **Arrows** mean "leads to". Something that blocks or replaces a step is not the next step, and outcomes that exclude each other (hit or miss) sit side by side, never in one chain.
- **Emoji** are literal, never a pun (🐚 is not a shell). The same thing keeps the same emoji. None inside sentences.
- **SVG** only when size, position, or shape is the point; compute amounts to scale. Networks show what flows: label each line with a verb ("writes", "polls 30s"). Keep the `viewBox` about 440 wide, labels 1–4 words at the default size (22; smaller is unreadable on phones, so cut or space out labels instead), and colors `var(--deep)`, `var(--pop)` for what must stand out, and `var(--edge)` for lines (curves need `fill="none"`).

## Color

**One strong color, everything else neutral.** The CSS puts it on the key figures (accent text on a light tint), the closing box, and arrows; emoji bring the rest. Never add tints, colored borders, gradients, or a color per box: that is the AI look.

- **Main** (first in `color:`, `--a`): name the thing people picture first for this topic (logo, object, or place) and take its color, made rich. If it is orange (even red-orange), yellow, brown, black, white, or grey, take the next thing's color: those turn muddy or colorless. Purple, indigo, and teal only when the thing really has that color.
- **Contrast** (second, `--b`): clearly different from `--a`, used only inside SVG diagrams, as `var(--pop)` (it lightens itself in dark mode), to mark the one part that matters.
- Green and red (`:tiles` rows opening with ✅ and ❌) are only for right and wrong.
