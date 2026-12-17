# Clarity

Explain any topic visually, grounded in real evidence, and matched to your level.

**Sample:** [How does a database index make queries fast?](https://clarity-skill-sample.netlify.app/) ([source](https://www.sqlite.org/queryplanner.html))

## Features
- **Visual HTML:** One light page of metric boxes, cards, and emoji diagrams (or `--md` / `--inline`).
- **Adaptive depth:** Matches your skill level using a short auto-updated profile.
- **Concise, complete:** Key points upfront; dropdowns and source links to dig deeper.
- **Honest sourcing:** Links the source and marks anything inferred, unknown, or added.
- **Built to stick:** Ends with 3 takeaways, an optional quiz, and where to go next.

## Quick start
```bash
# Install
npx skills add anh-ld/clarity
```
```text
/clarity <topic>        # explain a topic
/clarity --setup        # edit config and profile
```
HTML output uses Python 3 to add the shared styles and map, and Chrome or Chromium (optional) to check the layout.

Flags: `--html` `--md` `--inline` `--vi` `--en` `--light` `--dark` `--deep` `--quick` `--no-quiz`

## Config (`~/.config/clarity/config.yaml`)
- `format`: `html` (default) | `md` | `inline`
- `locale`: `auto` (default: the language you write in) | `vi-VN` | `en-US` | any language code
- `theme`: `light` (default) | `dark`
- `check_in`: `true` (default) | `false` (toggle quick quiz)
- `output_dir`: `auto` (default: artifact or workspace) | custom path
- `profile`: Auto-built on first use and updated over time (max 6 lines)
