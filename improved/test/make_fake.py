"""Made-up Gallup Panel person-wave records shaped as the paper describes them (pages 8 to 10).

No printed number of the paper is used here. Seeded: python3 -I test/make_fake.py <out.csv> [seed]
About 30,000 panel members (the paper keeps 19,979 after its filters, page 8), waves 2023Q2 and 2023Q4 (party only) and the five AI waves,
rows in no particular order, blanks, don't know codes, other parties, people outside the age
and employment limits, and survey weights.
"""
import csv
import random
import sys

HIST = ["2023Q2", "2023Q4"]
AI = ["2024Q2", "2025Q2", "2025Q3", "2025Q4", "2026Q1"]


def main(out, seed=4164):
    rng = random.Random(seed)
    rows = []
    for p in range(1, 30001):
        pid = f"P{p:06d}"
        lean = rng.choices(["1", "2", "3", "4", "5"], [0.24, 0.36, 0.34, 0.03, 0.03])[0]
        base_party = lean
        age0 = rng.randint(20, 68)
        college = rng.random() < (0.55 if lean == "2" else 0.35)
        emp = rng.choices(["1", "2", "3"], [0.78, 0.14, 0.08])[0]
        pr = rng.uniform(0.4, 1.0)
        waves = [w for w in HIST if rng.random() < 0.5] + [w for w in AI if rng.random() < pr * 0.85]
        if not waves:
            waves = [rng.choice(AI)]
        for i, w in enumerate(waves):
            party = base_party
            if rng.random() < 0.15:
                party = "3"
            elif base_party == "3" and rng.random() < 0.25:
                party = rng.choice(["1", "2"])
            if rng.random() < 0.02:
                party = ""
            year = 2023 if w in HIST else int(w[:4])
            age = age0 + (year - 2023)
            if rng.random() < 0.05:
                emp = rng.choice(["1", "2", "3"])
            if w in HIST:
                q = ""
            elif emp == "3" and rng.random() < 0.7:
                q = ""
            else:
                t = AI.index(w)
                p_often = 0.05 + 0.03 * t + (0.12 if college else 0.0)
                r = rng.random()
                if r < 0.02:
                    q = ""
                elif r < 0.04:
                    q = rng.choice(["8", "9"])
                else:
                    u = rng.random()
                    if u < p_often:
                        q = rng.choice(["1", "2"])
                    elif u < p_often + 0.20:
                        q = rng.choice(["3", "4"])
                    else:
                        q = rng.choice(["5", "6", "7", "7", "7"])
            wt = round(rng.lognormvariate(0, 0.6), 4)
            wts = "" if rng.random() < 0.005 else f"{wt}"
            rows.append([pid, w, party, q, str(age), emp, wts])
    rng.shuffle(rows)
    with open(out, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["person_id", "wave", "party", "Q619A", "age", "employment", "weight"])
        wr.writerows(rows)
    print(f"wrote {len(rows)} rows for 30000 panel members to {out}")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4164)
