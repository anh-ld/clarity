# Contributing

## After changing `assets/base.css`

Pages skip the browser check unless they have a custom SVG, so shared components are checked here instead. Rebuild the sample and view it:

```bash
cp docs/sample.html /tmp/check.html
python3 scripts/inline.py /tmp/check.html && python3 scripts/view.py /tmp/check.html
```

Open each image it saves (add `2`, `3`, ... for the rest of the page) and fix anything clipped or overlapping at 375px or desktop width. Answer a quiz question in the browser too: the reveal only shows after a pick.

The sample doesn't use `.ends`, `.scale`, `.cols`, `.keys`, or a map; test those on a page that does.
