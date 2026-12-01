# UI spec: which early token holds the attention sink

## Audience and job

A reader who knows transformers but has not read this package: Beidi Chen's group, or a student in streaming inference. The page has one job: show what the StreamingLLM paper found about keeping initial tokens in a bounded KV cache, how close our small reproduction came, and what our extension measured when the single kept entry is token 1 instead of token 0. The application lets the reader pick one of the 8 measured books, compare two cache policies on it, and export a book card that a bundled checker accepts.

## Direction

- Product: a reading copy of one narrow result about KV cache eviction, with a per-book inspector.
- Character: exact, patient, a little bookish.
- World: the PG19 test books themselves (Project Gutenberg plain text) read through a fixed-length cache. A page of a book and the strip of cache slots that slides over it.
- Moments: the cache tape at the top, and the per-book chart in the inspector. Nothing else carries colour.
- Signature: the cache tape, 128 thin slots in a row, one slot pinned at the left edge and the rest a rolling window. It recurs as the small marker beside each policy name.

## Type pairing

Big Caslon for headings (book-title feel, falls back to Georgia), Charter for body text (falls back to Iowan Old Style, Georgia), Menlo for token indices and policy codes only. Weights 400 and 500. Sizes: 15, 17, 20, 26, 36 px at the default root size, all in rem so 200% and 250% text scale.

## Palette with contrast

Cool book-paper neutrals, ink-blue accent `#004370` (claimed in the registry). Three text roles. Series colours each mean one policy: grey for window only, ink blue for token 0 kept, ochre for token 1 kept. Every pair is in `palette.json` and checked by `prt contrast`; light and dark both pass 4.5 for text and 3.0 for lines.

## Spacing

4 px grid. Section gap 48, block gap 24, inside a group 8 to 12. Page edge 24 (phone) to 32 (desktop), text column capped at 44rem, the inspector at 64rem.

## Layout archetype

A reading copy, top to bottom: question and paper result with the cache tape beside it on wide screens, then the reproduction, the extension, the inspector, then disclosures for methods, limits, evidence and licenses. Single column on phone; the tape stacks under the text.

## Signature visualisation

The cache tape is an authored diagram, not data: 128 slots, the first slot pinned, the window advancing as the user steps through the stream. A three-way switch chooses which token is pinned (none, token 0, token 1). Playback is user-started, has 8 steps, pauses on a hidden tab, and under reduced motion the play button is hidden and the final state is drawn directly.

## Control states

Buttons and the select are at least 44 px tall with a 3 px focus ring in the text colour. Selected switch segments get the accent fill with white text; hover is a surface step, no scale. The export button is the one primary action in the inspector.

## Motion

Only the tape playback moves: slot fills shift by transform, 400 ms per step. No load animations.

## Copy tone

Plain sentences, numbers with their denominators, the setting named in every heading. No exclamation marks, no hype. The paper's numbers and ours never share a heading.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), signs.md: decided quiet chrome, one accent, sentence-case labels and one chart with one highlight.
2. The StreamingLLM paper's Figure 1 cache diagrams (arXiv 2309.17453v4): decided the tape as a row of slots with the kept initial tokens drawn apart from the window.
3. The /ui skill design-thinking notes: decided against the cream-serif-terracotta default and toward cool paper with ink blue.
4. PG19 (Rae et al., 2019) as a set of Project Gutenberg books: decided the "reading copy" archetype and the serif heading face.
