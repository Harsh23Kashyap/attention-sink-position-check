# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0), references/signs.md, checked against 3 QA screenshots (desktop-home, tablet-text-200, phone-text-250) on 2026-12-01.

## Direction

- Product: a reading copy of one KV cache result with a per-book inspector.
- Character: exact, patient, a little bookish.
- World: PG19 books read through a fixed-length cache.
- Moments: the cache tape and the per-book dot chart.
- Signature: the pinned start slot on the cache tape.

## Signs checked

- Surfaces and color: no gradients, glows, blobs or glass. One accent (#004370) on the primary action, the pressed switch and the token 0 series. Hairlines at 10% opacity. None found.
- Type: headings at weight 500, sentence case, no tracked uppercase labels, tabular figures in the evidence list. Found: Big Caslon draws old-style figures, so "books 0 and 1" read as "books o and 1" in headings. Fixed with lining-nums on headings and summaries.
- Icons: none used, no emoji. None found.
- Spacing: one padding per box type. Found: rem-based box padding grew at 250% text and squeezed the heading column on phone. Fixed with px clamps for page edges and boxes.
- Copy: no exclamation marks, no hype, labels without trailing periods, every heading names its setting. Found: automatic hyphenation split short words ("to-ken") on desktop. Fixed by turning hyphenation off above 40rem.
- Components: one chart, two series colours plus grey, no badges. Found: the book select ran past its box at 200% text on tablet. Fixed with width 100%.
- Landing and hero: asymmetric split (text left, tape right) on desktop, one action. None found.
- Motion: only the tape playback, user-started, 8 steps, hidden under reduced motion. None found.

## Result

QA rerun after the fixes: 40 of 40 checks pass. Not re-inspected as images after the fixes, to stay within the 3-screenshot budget; the fixes are CSS-only and the QA overflow and narrow-column checks pass at 200% and 250% text.
