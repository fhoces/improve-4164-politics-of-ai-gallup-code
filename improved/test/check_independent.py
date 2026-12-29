"""A second implementation in plain loops, written from log/frozen.txt, to compare with code/politics.py."""
import csv
from collections import defaultdict


def shares_loop(path, s):
    c = s["columns"]
    order = {w: i for i, w in enumerate(s["wave_order"]["value"])}
    pc = s["party_codes"]
    R, D, I = pc["republican"], pc["democrat"], pc["independent"]
    by_person = defaultdict(list)
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            by_person[row[c["person"]].strip()].append({k: row[c[k]].strip() for k in
                                                       ("wave", "party", "ai_use", "age", "employment", "weight")})
    num = defaultdict(float)
    den = defaultdict(float)
    for rows in by_person.values():
        rows.sort(key=lambda r: order[r["wave"]])
        for i, r in enumerate(rows):
            if r["wave"] not in s["ai_waves"]["value"]:
                continue
            p = r["party"]
            if s["independents_own_group"]["value"]:
                g = {R: "Republican", D: "Democrat", I: "Independent"}.get(p)
            elif p in (R, D):
                g = {R: "Republican", D: "Democrat"}[p]
            elif p == I:
                g = None
                if s["independent_lookback"]["value"] == "previous_wave_only":
                    if i > 0 and rows[i - 1]["party"] in (R, D):
                        g = {R: "Republican", D: "Democrat"}[rows[i - 1]["party"]]
                else:
                    for j in range(i - 1, -1, -1):
                        if rows[j]["party"] in (R, D):
                            g = {R: "Republican", D: "Democrat"}[rows[j]["party"]]
                            break
            else:
                g = None
            if g is None:
                continue
            try:
                age = float(r["age"])
            except ValueError:
                continue
            if not (s["age_min"]["value"] <= age <= s["age_max"]["value"]):
                continue
            if r["employment"] not in s["employment_kept"]["value"]:
                continue
            a = r["ai_use"]
            if a == "":
                continue
            if a not in s["ai_use_codes"]["answers"] and not s["dont_know_in_base"]["value"]:
                continue
            y = 1.0 if a in s["ai_use_codes"]["often"] else 0.0
            if s["weights"]["value"] == "none":
                w = 1.0
            else:
                try:
                    w = float(r["weight"])
                except ValueError:
                    continue
                if not w > 0:
                    continue
            num[(r["wave"], g)] += w * y
            den[(r["wave"], g)] += w
    return {k: 100.0 * num[k] / den[k] for k in den}
