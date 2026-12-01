# Substance

## What an expert learns

In Pythia-160m with a one-entry sink and a 128-entry cache, token 1 alone recovers the window-attention gap as fully as token 0 alone (mean R 1.024, 95% CI 1.015 to 1.035, n = 8 PG19 books), and dense attention puts less weight on token 0 than on tokens 1 to 3 on 7 of 8 books, so position 0 is not a special sink in this model.

## Strongest objection

The cohort is 8 books, not the 16 that were registered, and rows 6 to 9 ran under 3 of the 6 policies after an amendment made for the compute budget. Rows 2 to 5 come from a sealed run that stopped, and nobody can say whether the killed agent saw their values. The result covers one 160M model, one cache size and 2,048-token contexts with absolute positions rather than the paper's positions within the cache. A larger model trained with a consistent first token could still place its sink at position 0. The mechanism check also sets one token against three combined. Per token, the gap is smaller (0.101 to 0.132 against 0.084 to 0.099 on 7 books).

## Auditor verdict

Accept, at quick depth. The headline numbers in claims.json (mean R 1.024, CI 1.015 to 1.035, n = 8; tok1 minus sink1 -0.0139 nats; window minus sink1 0.578 nats, 8 of 8) match results/protocol-a1/analysis.json, the independent validator (27 of 27 checks, 10 of 10 planted corruptions rejected) and the bit-identical rerun of rows 6 and 7. The result is narrow: one 160M model, one cache size, 8 of 16 registered books, and rows 2 to 5 come from a stopped sealed run whose values the killed agent may have seen. All of this is stated in FINDINGS.md, AMENDMENT-1.md and the objection above, so the claim is honest at its stated scope.
