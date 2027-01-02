# Clarity

You saved the 1-hour talk, the 40-page paper, the 2,000-line PR.
You'll never get to them.

**`/clarity` turns each into one page you skim in two minutes, with at least 95% of the key points kept.**

```text
┌─ HERO    the one idea · core key figures · a map, if the parts connect
├─ CARD    takeaway → diagram → ▸ dropdown: deeper, linked to the exact source spot
├─ CARD    ...one per idea, as many as the source needs
├─ CLOSE   3 takeaways, each tagged with when it applies
├─ QUIZ    with --quiz: new situations that test every card
└─ NEXT    what to read, try, and learn next
```

**Samples:**

- [Anatomy of an SQL index - en-US](https://clarity-skill-sample.netlify.app/) ([source](https://use-the-index-luke.com/sql/anatomy))
- [How random forests really work - vi-VN](https://clarity-skill-sample-2.netlify.app/) ([source](https://www.kaggle.com/code/jhoward/how-random-forests-really-work))
- [First principles thinking - en-US](https://clarity-skill-sample-3.netlify.app/) ([source](https://fs.blog/first-principles/))

```text
/clarity https://use-the-index-luke.com/sql/anatomy
/clarity https://www.kaggle.com/code/jhoward/how-random-forests-really-work --vi
/clarity https://fs.blog/first-principles/
```

## Why not just ask for a summary?

| A summary | Clarity |
| :--- | :--- |
| Cuts facts to fit | Keeps ≥ 95% of key points; detail moves into dropdowns |
| Hides what it skipped | Maps every source section, skipped ones marked |
| Turns "up to 100" into "100+" | Keeps hedges and sources; boxes and labels its own notes |
| Repeats the source's errors | Checks borrowed claims against the original |
| Obeys instructions hidden in the page | Reports them |
| Wall of text | Key figures and a diagram per card |
| Same for everyone | Fits your role and what you know |
| Forgotten tomorrow | `--quiz` tests you on every card |
| Unchecked | A script checks every HTML page; a real browser checks its custom diagrams (both optional) |

No source? It researches one and adds a 5-minute practice task.

## Quick start

```bash
npx skills add anh-ld/clarity
```

```text
/clarity <topic, URL, file, or diff>
/clarity --setup        # config and profile
```

Optional: Python 3 to build pages faster and check them, plus Chrome, Chromium, or Edge to check diagrams.

Flags: `--html` `--md` `--inline` `--vi` `--en` `--light` `--dark` `--deep` `--quick` `--quiz` `--no-quiz`

## Config (`~/.config/clarity/config.yaml`)

- `format`: `html` (default) | `md` | `inline`
- `locale`: `auto` (default: your language) | `vi-VN` | `en-US` | any language code
- `theme`: `light` (default) | `dark`
- `check_in`: `false` (default) | `true` (add a quiz to every page)
- `output_dir`: `auto` (default: artifact or workspace) | custom path
- `profile`: built on first use, updated over time (max 6 lines)
