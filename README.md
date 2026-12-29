# Improvement of "The Politics of AI" (Bloom and Makridis)

NBER Working Paper 34813, February 2026, revised March 2026, https://www.nber.org/papers/w34813

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written by the
census project from the paper, that computes Figure 2, the weighted share of workers who use AI at work daily or a few times a week, by
party and wave of the Gallup Panel, with Independents given their most recent earlier Republican or Democratic answer. The Gallup Panel
answers are private, so the code has run only on made-up files; the published shares (30.1 percent of Democrats and 25.0 percent of
Republicans in early 2026) are not computed. Everything is in `improved/`. It holds no file of the authors or of Gallup.

## Where to get the original materials

- **The paper**: https://www.nber.org/papers/w34813.
- **The data**: the Gallup Panel answers are held by Gallup and the authors; they are not public. `improved/test/make_fake.py` writes a
  made-up panel in the layout the code expects (column names are settings in `improved/code/settings.json`).

## Running

Python 3 (standard library). From `improved/`:

    mkdir -p out
    python3 test/run_tests.py

With the real answers, set the column names and codes in `code/settings.json` and put the file as `panel_waves.csv` in a folder and run `python3 code/run_all.py <folder>`.
