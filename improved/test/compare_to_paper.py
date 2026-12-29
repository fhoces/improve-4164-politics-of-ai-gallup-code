"""Compare a run on the REAL Gallup Panel answers with the printed numbers (match rule of log/frozen.txt).

python3 -I test/compare_to_paper.py <shares.tsv> --real-data [--setting headline,side]
--setting picks the rows of printed-targets.tsv that belong to the run given: headline,side (default) for a run with the default
settings (Figure 2); own_group for a run with independents_own_group true (Figure A.2). Added by the second check: before, every
printed row was compared with the one run given, so a default run was also judged against the Figure A.2 numbers.
Refuses to run without --real-data: a run on made-up files is never compared with the paper.
Rule: within 4 percent in levels and the same direction, and rounding to the printed digit (one decimal).
"""
import csv
import os
import sys


def main(argv):
    if "--real-data" not in argv or len(argv) < 3 or argv[1].startswith("--"):
        print("Refused: compare only a run on the real answers, with --real-data.")
        sys.exit(1)
    want = argv[argv.index("--setting") + 1].split(",") if "--setting" in argv else ["headline", "side"]
    got = {}
    with open(argv[1]) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            got[(r["wave"], r["group"])] = float(r["share_often_pct"])
    here = os.path.dirname(os.path.abspath(__file__))
    for line in open(os.path.join(here, "printed-targets.tsv")):
        if line.startswith("#") or line.startswith("setting"):
            continue
        setting, wave, group, printed, place = line.rstrip("\n").split("\t")
        if setting not in want:
            continue
        p = float(printed)
        v = got.get((wave, group))
        if v is None:
            print(f"{setting}\t{wave}\t{group}\tprinted {p}\tnot in this run")
            continue
        ok = abs(v - p) <= 0.04 * p and round(v, 1) == p
        print(f"{setting}\t{wave}\t{group}\tprinted {p}\tours {v:.3f}\t{'match' if ok else 'miss'}\t({place})")


if __name__ == "__main__":
    main(sys.argv)
