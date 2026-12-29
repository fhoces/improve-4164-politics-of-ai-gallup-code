## Improvement log (2026-12-29)

- Search: NBER and SIEPR pages of the paper, DataCite, GitHub, two web searches: no code or data of the authors; Gallup does not publish the Gallup Panel answers and no release of the shares by party was found.
- Not a plain crosstab (unlike 328): party at each wave comes from the person's earlier answers (Independents allocated by their last Republican or Democrat answer), then sample limits, a recode and weights.
- Built: Python code from the paper (pages 8 to 10, Figure 2, Table 4 notes) for the weighted share using AI daily or a few times a week, by party and wave; headline Q1:2026, 30.1 (D) and 25.0 (R).
- Frozen before any run (the frozen note, Tue Dec 29 09:37:41 PST 2026). Open choices as switches: look-back of the Independent rule, don't know on Q619A in the base, Independents as own group (Figure A.2), weights.
- Tests: 16 of 16 pass; hand-worked small file under five settings; second implementation agrees under 16 switch combinations; seven planted errors (part time dropped, age 18, no weights, look-ahead allocation, file order, code 3 as often, history by wave) each fail.
- Level proposed: 4, mark "our code, never run on the authors' data". Printed numbers not computed.
- Not built: Tables 2, 3, A.1 regressions; Figures 3 to 5.

## Second check (2026-12-29)

- A new agent wrote its own program and its own made-up panel (13 hand-made people testing each rule, plus 400 random ones) from the paper and the frozen note, before reading the builder's code; time stamp Tue Dec 29 09:45:14 PST 2026.
- The two programs agree on both made-up panels and on both small files, every share to six decimals, under the default and the switches.
- Independent rule confirmed: most recent earlier Republican or Democrat answer, from any earlier wave (also a wave without the AI item, and a record outside the age or work limits); never a later answer; always-Independent people dropped. Waves ordered by the settings, history kept per person.
- Found: three planted errors passed every test (Other party allocated like Independents, sample filter applied before the party history, negative weights kept). A second small file with hand-worked shares was added; all eleven planted errors now fail. Checks: 21 of 21 pass.
- Fixed: the comparison script compared one run with the printed numbers of both Figure 2 and Figure A.2; it now takes the setting of the run. The report gave a wrong largest gap (4e-14 for 9e-14). No share of the code changed.
- The generator holds no printed number of the paper.
- Doubt left open: a record with a blank party answer is dropped, not given the person's last answer; the paper says party is updated at least annually, so the real file may need a carry-forward. Not decidable without the file.
- Level 4 supported, mark "our code, never run on the authors' data".
