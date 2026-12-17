# Setup

`~/.config/clarity/config.yaml`:

```yaml
defaults:
  format: html         # html | md | inline
  locale: auto         # auto (the language the user writes in, else their system's) | any language tag
  theme: light         # light | dark
  check_in: true       # collapsed quiz
  output_dir: auto     # auto | /custom/path
profile:               # <= 6 short lines
  role: ""
  strong: []
  learning: []
  style: ""
```

- **File missing:** create it with these defaults and what you know of the reader, then continue without asking.
- **`--setup`:** show the settings, ask what to change, save. Stop unless a topic was also given.
