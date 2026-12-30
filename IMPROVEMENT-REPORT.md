# Improvement report: The Politics of AI (Bloom and Makridis, 2026)

| | |
|---|---|
| Study | The Politics of AI |
| Authors | Nicholas Bloom and Christos Makridis, 2026 |
| Version used | NBER Working Paper 34813, February 2026, revised March 2026 (37 pages), https://www.nber.org/papers/w34813 |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6: code for the chain to the main result, written from the paper; mark "our code, never run on the authors' data" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 3.65 dollars at API list prices: 2.03 for the searches, the code and its checks and 1.62 for the second check and this repository |

## 1. Summary
The main result is that in the first quarter of 2026, 30.1 percent of Democrats and 25.0 percent of Republicans in the United States used AI at work daily or a few times a week (abstract; page 10; Figure 2). The authors published no code, and the survey answers belong to Gallup and are not public. This repository adds code, written from the paper, that goes from the Gallup Panel records the paper describes to that pair of shares, tested on made-up files; it has never run on the real answers, so the printed numbers are not computed again.

## 2. What the authors published
The paper, with the survey question and its seven answers (page 8), the grouping into frequent, occasional and never (page 8), the rule that allocates Independents to a party (page 9), the sample limits and the use of survey weights (notes of Figure 2, page 19), and the variable name of the AI question (notes of Table 4, page 26). No code, no data, and no statement on how to obtain the answers. Searched on 29 December 2026: the NBER page of the paper (no data or code link), the Stanford Institute for Economic Policy Research page of the paper (a link to the paper only), DataCite by title (nothing), GitHub (nothing by the authors), and two web searches (no replication package, and no Gallup release of the shares by party). Gallup does not publish the Gallup Panel answers.

## 3. What was improved
`code/politics.py` and `code/run_all.py` hold the chain. The code reads one file of person-wave records. It orders each person's records by wave, keeps Republican and Democrat answers, gives an Independent the person's most recent Republican or Democrat answer from an earlier wave (never a later one), and drops Independents with no such answer and every other party answer. It keeps workers aged 25 to 65 who work full or part time, sets "often" to 1 for "daily" or "a few times a week" and 0 for every other answer, and computes the weighted share by party and wave. The output is the share of each party in each of the five waves of Figure 2, and the 2026 pair with its gap.

`code/settings.json` holds every choice, with its place in the paper, and the names of the columns and answer codes. Only the name of the AI question is printed in the paper; the others must be mapped to the real file.

`test/` holds a file of 17 made-up records with shares worked out by hand for the default and four switches, a second file of 7 made-up records with hand-worked shares (added by the second check), a generator of a made-up panel shaped as the paper describes it (about 48,000 person-waves in the sample, 58 percent Democrats, records in no time order, blanks, don't know codes, other parties, people outside the age and work limits), a second implementation in plain loops, eleven planted errors, and the printed numbers with a comparison script that refuses to run on made-up results and compares a run only with the printed numbers of its own setting.

## 4. How it was checked
All 21 checks pass (`out/checks.txt`). The code gives the hand-worked shares of the small file under the default and under each of four switches, and those of the second small file under the default. The second implementation agrees with the code on the made-up panel under all 16 combinations of the four main switches (largest gap 9e-14 percentage points). A missing file or column stops the run with a message. Eleven planted errors each fail at least one small-file test: part-time workers dropped, a lower age bound of 18, weights ignored, an Independent allocated from a later answer, party history in file order instead of wave order, "a few times a month" counted as often, party history grouped by wave instead of by person, and (added by the second check) the look-back limited to the preceding wave, Other party allocated like Independents, the sample filter applied before the party history, and negative weights kept. The last three passed every test until the second small file was added. A clean copy in a new folder regenerates the made-up file byte for byte and gives identical outputs. The choices were written down, with the time, before any code ran. A second check by a new agent, on 29 December 2026, wrote its own program and its own made-up panel from the paper and the frozen note before reading this code: the two programs agree on both made-up panels and both small files to the last printed digit.

## 5. What it does not do
It does not compute the printed 30.1 and 25.0 percent: the answers are not public, and the results on made-up files mean nothing about the paper. It does not build the regressions of Tables 2 and 3 and Table A.1 (the gap with controls for education, occupation and industry), the occupational exposure of Figure 3, the displacement shares of Figure 4 or the AI Productivity Index of Figure 5.

## 6. Choices the paper does not state
Independents are given their most recent Republican or Democrat answer from any earlier wave; the paper's "most recent non-Independent affiliation in period t-1" could also mean the preceding wave only (switch). A don't know or refused answer to the AI question counts as not frequent, as the notes of Table 4 say "0 otherwise"; leaving it out is a switch. Other party and don't know on party are dropped. Records with a blank weight are left out and counted. Ages 25 and 65 are included. The full list, with places in the paper, is `out/choices.tsv`.

## 7. How to get the data
The Gallup Panel answers belong to Gallup. The paper does not say how to obtain them; one author is affiliated with Gallup (page 2). No data were obtained in this improvement, and the repository holds none.

## 8. How to run it
Python 3 with pandas (tested with Python 3 and pandas 2.2). `python3 code/run_all.py <inputs folder> [<output folder>]` reads `<inputs folder>/panel_waves.csv`. `python3 test/make_fake.py inputs/panel_waves.csv 4164` writes the made-up panel. `python3 test/run_tests.py` runs every check and writes `out/checks.txt`.

## 9. Files
`code/` (the chain and its settings), `test/` (two small files, hand-worked shares, generator, second implementation, planted errors, printed numbers and comparison script), `out/` (checks, choices, and the run on the made-up panel), `log/frozen.txt` (choices written before any run).
