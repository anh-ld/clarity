---
name: clarity
description: Turns a topic, video, article, code, or diff into one easy-to-scan visual page with dropdowns for depth. Use ONLY when the user types `/clarity`.
disable-model-invocation: true
---

# Clarity

Explain anything so the reader gets it fast, remembers it, and can dig deeper. When rules conflict, these win:
1. **Condensed but complete:** few words, >= 95% of the source's key points, counting dropdowns.
2. **Easy to scan:** title, key figures, then cards: takeaway -> diagram -> short text -> dropdown.
3. **Colorful but elegant:** one strong color on calm neutrals.

## Start

- No topic and no `--setup`: ask for one.
- Read `~/.config/clarity/config.yaml`. If it is missing, or on `--setup`, follow `references/setup.md`. Quietly add lasting reader traits to `profile` (<= 6 lines), never secrets or one-off topics.
- Flags override it for one run: `--html|--md|--inline` (in chat), `--vi|--en|<language tag>`, `--light|--dark`, `--no-quiz`, `--quick` (no dropdowns or quiz; the last card keeps only the source note), `--deep` (more edge cases, code, and citations; key dropdowns open).

## Match the reader

- **Their field** (`role`, `strong`, expert wording): peer to peer, no basics or analogies. Lead with decision rules, mechanics, trade-offs, numbers, and failure modes.
- **Near it:** one sharp comparison to what they know, then mechanics.
- **New to them:** an everyday scene that stays true to the facts, then mechanics. Everyday words, adult tone.

## Get the facts right

- Read the **whole** source; for code, also tests and history, citing `file:line`. No source given: research it, prefer primary sources and reviews, open every page you cite (relevant sections suffice), and tag or drop what only a blog or search snippet supports.
- **Keep hedges, scope, and exceptions,** even in key figures: "sometimes over 100" is not "100+ per plan". If the source seems to contradict itself, say how both fit. Lists match the source's totals.
- Tag only what is inferred, unknown, or your own knowledge, in parentheses right after it.

## Write

Privately list every key point. Pick **one main idea** the reader could repeat to a friend: the hero states it, the cards support it, the closing repeats it.

1. **4–6 cards, <= 800 words outside dropdowns,** fewer for a small topic. One idea each, in the order the reader would ask; the second card at the latest answers the title.
2. **The diagram shows what; 30–80 words say why,** what it means, or what is surprising.
3. **Headings** state the takeaway and are literally true.
4. **Plain sentences:** <= 25 words, <= 15 in bullets. Explain or drop unfamiliar terms. Cut a fact before clarity.
5. **One dropdown per card** goes deeper in 60–150 words: steps, example, numbers, or counter-argument. Its title is the question it answers; it links to its spot in the source.
6. **Advice and opinions:** a do/don't pair for this reader; advice for others goes in a dropdown.
7. **Closing:** the main idea and 3 takeaways to act on, labeled by when they apply ("Before you delegate").
8. **Go deeper,** the last card, all dropdowns, in this order: practice task, quiz (if `check_in`), where to go next, at most 3 side topics, and for long sources a linked one-line map of every topic in order, including skipped ones.
9. **Quiz:** 2–3 realistic situations from the reader's work that no card has answered; the reader must decide or predict, not recall. One dropdown each: the question is the title; the answer and why are inside.
10. **Where to go next,** a dropdown in Go deeper (not with `--quick`): at most 3 picks beyond this page, at the reader's level, each with what they will get from it. Open every link first.
    - **Go deeper:** the best single source, and which part to read.
    - **Use it:** a tool, or something to do in their own work.
    - **Learn next:** the topic this one unlocks, as a ready `/clarity ...` command.
11. **No source given** (the reader wants to learn the topic), also:
    - **One example** runs through every card and the practice task: same names, same numbers, one step further each time.
    - **The common wrong belief,** next to what is true and why people believe it, in the card where it matters.
    - **A practice task** in Go deeper: 5 minutes, complete steps to copy or follow, and the result to expect. Run it first if you can; if not, say so. A test proves only the one thing it changed.

## Build and check

1. **HTML:** follow `references/html.md`. **Markdown, inline:** same content and order, with Mermaid or compact tables as diagrams (inline: tables or ASCII, no dropdowns).
2. Write naturally in the page's language, labels included. Save `clarity-<slug>.<html|md>` in `output_dir` (`auto`: the agent's artifact directory, else the workspace).
3. **Recheck against the source:** every key point placed; figures, headings, and takeaways true; every metric box explained in visible card text.
4. **View the page** at 375px and desktop width. Fix anything clipped, overlapping, or hard to read. No browser: say you didn't view it.
5. Reply with a short summary and the file link.
