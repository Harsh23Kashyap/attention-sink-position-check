# Claims

Every sentence and number intended for the site or the email. Evidence pointers are package paths with JSON pointers after '#'. Machine-readable copy: claims.json.

## C1

- Text: On Pythia-160m, keeping token 1 alone in a 128-entry KV cache works as well as keeping token 0 alone, so the registered hypothesis that the sink is token 0 failed.
- Label: actual local execution
- Evidence: results/protocol-a1/analysis.json#/outcome, results/protocol-a1-validation.json#/recomputed/outcome
- Display values: 160, 128, 1, 0

## C2

- Text: Mean R was 1.024 (95% bootstrap CI 1.015 to 1.035, n = 8 books); the target for a position-0 sink was an upper bound below 0.5.
- Label: actual local execution
- Evidence: results/protocol-a1/analysis.json#/R_mean, results/protocol-a1/analysis.json#/R_ci95, results/protocol-a1/analysis.json#/n_books, PROTOCOL.md
- Display values: 1.024, 95, 1.015, 1.035, 8, 0.5

## C3

- Text: Per book, R ran from 1.000 to 1.048.
- Label: actual local execution
- Evidence: results/protocol-a1/analysis.json#/R_per_book
- Display values: 1.000, 1.048

## C4

- Text: L_tok1 minus L_sink1 averaged -0.0139 nats (CI -0.0188 to -0.0086), inside the 0.03-nat equivalence margin.
- Label: actual local execution
- Evidence: results/protocol-a1/analysis.json#/tok1_minus_sink1_mean, results/protocol-a1/analysis.json#/tok1_minus_sink1_ci95, AMENDMENT-1.md
- Display values: -0.0139, -0.0188, -0.0086, 0.03

## C5

- Text: Token 1 alone scored lower than token 0 alone on 8 of 8 books; on row 5 the gap was 0.00001 nats, a tie.
- Label: actual local execution
- Evidence: results/protocol-a1/analysis.json#/books_tok1_worse_than_sink1, results/protocol-a1/analysis.json#/tok1_minus_sink1_per_book/3
- Display values: 8, 8, 5, 0.00001

## C6

- Text: Window attention with no initial token was worse than token 0 alone by 0.578 nats on average (per book 0.481 to 0.689), on 8 of 8 books.
- Label: actual local execution
- Evidence: results/protocol-a1/analysis.json#/window_minus_sink1_mean, results/protocol-a1/analysis.json#/books_window_worse_than_sink1, results/protocol-a1-validation.json#/recomputed/log_ppl
- Display values: 0.578, 0.481, 0.689, 8, 8

## C7

- Text: Token 0 received 0.084 to 0.099 of attention on 7 of 8 books, against 0.30 to 0.39 for tokens 1 to 3 combined; row 5 was a tie (0.2304 against 0.2304).
- Label: actual local execution
- Evidence: results/protocol-a1/mechanism.json
- Display values: 0, 0.084, 0.099, 7, 8, 0.30, 0.39, 1, 3, 5, 0.2304, 0.2304

## C8

- Text: Divided by 3, tokens 1 to 3 average 0.101 to 0.132 per token on 7 books against 0.084 to 0.099 for token 0.
- Label: actual local execution
- Evidence: results/protocol-a1/mechanism.json
- Display values: 3, 1, 0.101, 0.132, 7, 0.084, 0.099, 0

## C9

- Text: On rows 2 to 5 (n = 4), skip0_3+125 minus sink_4+124 ran from -0.0055 to 0.0045 nats and sink_4+124 minus sink_1+127 from -0.020 to 0.005 nats.
- Label: actual local execution
- Evidence: results/protocol-a1/analysis.json#/secondary_sealed_rows_only
- Display values: 2, 5, 4, -0.0055, 0.0045, -0.020, 0.005

## C10

- Text: AMENDMENT-1 cut the cohort from 16 books to 8 (rows 2 to 9) for the compute budget; the planned 95% half-width on mean R rises from 0.25 to about 0.35.
- Label: actual local execution
- Evidence: AMENDMENT-1.md, results/extension-run.json
- Display values: 1, 16, 8, 2, 9, 95, 0.25, 0.35

## C11

- Text: The sealed run stopped after 4 of 16 books; the books that finished took 815 to 990 s each.
- Label: actual local execution
- Evidence: AMENDMENT-1.md, results/protocol/progress.jsonl
- Display values: 4, 16, 815, 990

## C12

- Text: A clean rerun of rows 6 and 7 gave bit-identical per-token NLL on 6 of 6 policy runs and identical R on 2 of 2 books.
- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/values
- Display values: 6, 7, 6, 6, 2, 2

## C13

- Text: A separately implemented validator recomputed every reported number from the saved per-token arrays: 27 of 27 checks pass and 10 of 10 planted corruptions are rejected.
- Label: separately implemented local validation
- Evidence: results/protocol-a1-validation.json#/checks, results/protocol-a1-validation.json#/corruption_tests
- Display values: 27, 27, 10, 10

## C14

- Text: The full sealed cohort, rows 2 to 17 under 6 policies (about 4 h of CPU), is unrun.
- Label: unrun
- Evidence: AMENDMENT-1.md, results/extension-run.json
- Display values: 2, 17, 6, 4

## C15

- Text: Paper: Efficient Streaming Language Models with Attention Sinks (Xiao, Tian, Chen, Han, Lewis; ICLR 2024; arXiv 2309.17453v4).
- Label: authored diagnostic
- Evidence: SOURCES.md, GAP.md
- Display values: 2024, 2309.17453, 4

## C16

- Text: Paper, Table 2, Pythia-12B on PG19 with a 2,048-entry cache: perplexity 21.62 for window attention (0+2048), 11.95 with one initial token (1+2047) and 12.09 with four (4+2044).
- Label: authored diagnostic
- Evidence: BASELINE_FIDELITY.md, SOURCES.md
- Display values: 12, 2,048, 21.62, 0, 2048, 11.95, 1, 2047, 12.09, 4, 2044

## C17

- Text: Our reproduction on Pythia-160m, 128-entry cache, PG19 test books 0 and 1 (1,919 scored predictions each): perplexity 36.73 and 98.49 for window attention, 21.50 and 49.53 with token 0 kept, 20.57 and 48.57 with tokens 0 to 3 kept, and 18.82 and 44.47 with no eviction. Window over four kept tokens is 1.79 and 2.03, against 1.79 in the paper; all 3 registered tolerance items hold.
- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/baseline/book000.json, results/baseline/book001.json
- Display values: 160, 128, 0, 1, 1,919, 36.73, 98.49, 21.50, 49.53, 20.57, 48.57, 3, 18.82, 44.47, 1.79, 2.03, 1.79, 3

## C18

- Text: Per book log perplexity over predictions 129 to 2,047 (window only, token 0 kept, token 1 kept), R, and paired differences in nats: row 2: 4.433, 3.767, 3.752; R 1.023; token 1 minus token 0 -0.01535; window minus token 0 0.666; window minus token 1 0.682; row 3: 4.115, 3.532, 3.525; R 1.012; token 1 minus token 0 -0.00694; window minus token 0 0.583; window minus token 1 0.590; row 4: 3.727, 3.246, 3.226; R 1.042; token 1 minus token 0 -0.02006; window minus token 0 0.481; window minus token 1 0.501; row 5: 3.446, 2.921, 2.921; R 1.000; token 1 minus token 0 -0.00001; window minus token 0 0.524; window minus token 1 0.524; row 6: 3.667, 2.979, 2.960; R 1.027; token 1 minus token 0 -0.01855; window minus token 0 0.689; window minus token 1 0.707; row 7: 3.929, 3.411, 3.386; R 1.048; token 1 minus token 0 -0.02485; window minus token 0 0.519; window minus token 1 0.544; row 8: 3.939, 3.401, 3.390; R 1.020; token 1 minus token 0 -0.01099; window minus token 0 0.539; window minus token 1 0.550; row 9: 3.430, 2.809, 2.795; R 1.024; token 1 minus token 0 -0.01469; window minus token 0 0.621; window minus token 1 0.636.
- Label: actual local execution
- Evidence: results/protocol-a1-validation.json#/recomputed/log_ppl, results/protocol-a1/analysis.json#/R_per_book, results/protocol-a1/analysis.json#/tok1_minus_sink1_per_book
- Display values: 129, 2,047, 1, 0, 2, 3, 4, 5, 6, 7, 8, 9, 4.433, 3.767, 3.752, 1.023, -0.01535, 0.666, 0.682, 4.115, 3.532, 3.525, 1.012, -0.00694, 0.583, 0.590, 3.727, 3.246, 3.226, 1.042, -0.02006, 0.481, 0.501, 3.446, 2.921, 2.921, 1.000, -0.00001, 0.524, 0.524, 3.667, 2.979, 2.960, 1.027, -0.01855, 0.689, 0.707, 3.929, 3.411, 3.386, 1.048, -0.02485, 0.519, 0.544, 3.939, 3.401, 3.390, 1.020, -0.01099, 0.539, 0.550, 3.430, 2.809, 2.795, 1.024, -0.01469, 0.621, 0.636

## C19

- Text: Per book dense attention share, queries 1,024 to 2,047, layers 2 to 11, token 0 against tokens 1 to 3 combined: row 2: 0.0989 against 0.3709; row 3: 0.0842 against 0.3945; row 4: 0.0881 against 0.3034; row 5: 0.2304 against 0.2304; row 6: 0.0917 against 0.3739; row 7: 0.0857 against 0.3731; row 8: 0.0914 against 0.3534; row 9: 0.0851 against 0.3626.
- Label: actual local execution
- Evidence: results/protocol-a1/mechanism.json
- Display values: 1,024, 2,047, 2, 11, 0, 1, 3, 2, 3, 4, 5, 6, 7, 8, 9, 0.0989, 0.3709, 0.0842, 0.3945, 0.0881, 0.3034, 0.2304, 0.2304, 0.0917, 0.3739, 0.0857, 0.3731, 0.0914, 0.3534, 0.0851, 0.3626
