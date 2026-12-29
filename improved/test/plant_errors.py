"""Copies of code/ with one planted error each, of the kinds the paper invites. Each must fail a tiny test."""
import os
import shutil
import tempfile

PLANTS = [
    ("P1 part-time workers dropped (wrong filter)",
     'ok_emp = df["employment"].isin(s["employment_kept"]["value"])',
     'ok_emp = df["employment"].isin(s["employment_kept"]["value"][:1])'),
    ("P2 lower age bound 18 instead of 25 (wrong filter)",
     'ok_age = (age >= s["age_min"]["value"])', "ok_age = (age >= 18)"),
    ("P3 survey weights ignored (wrong weight)",
     'w = pd.to_numeric(df["weight"], errors="coerce")', "w = pd.Series(1.0, index=df.index)"),
    ("P4 Independents allocated from a later answer too (look-ahead)",
     'earlier = rd.groupby(df["person"]).ffill().groupby(df["person"]).shift(1)',
     'earlier = rd.groupby(df["person"]).ffill().groupby(df["person"]).shift(1).combine_first(rd.groupby(df["person"]).bfill())'),
    ("P5 party history in file row order, not wave order (wrong order)",
     'df = df.sort_values(["person", "wave_rank"], kind="mergesort").copy()', "df = df.copy()"),
    ("P6 'a few times a month' counted as often (wrong aggregation)",
     'often = df["ai_use"].isin(codes["often"])', 'often = df["ai_use"].isin(codes["often"] + ["3"])'),
    ("P7 party history grouped by wave, not by person (wrong key)",
     'earlier = rd.groupby(df["person"]).ffill().groupby(df["person"]).shift(1)',
     'earlier = rd.groupby(df["wave"]).ffill().groupby(df["wave"]).shift(1)'),
    # P8 to P11 added by the second check (29 December 2026); P9 to P11 passed every test before test/tiny2.csv was added.
    ("P8 look-back limited to the preceding row under most_recent_earlier (wrong look-back)",
     'earlier = rd.groupby(df["person"]).ffill().groupby(df["person"]).shift(1)',
     'earlier = rd.groupby(df["person"]).shift(1)'),
    ("P9 Other party allocated like Independents (wrong filter)",
     'is_ind = df["party"] == ind', 'is_ind = df["party"].isin([ind, "4"])'),
    ("P10 sample filter applied before party allocation, so history loses rows outside the sample (wrong order)",
     '    df = assign_party(df, s)\n', '    df = assign_party(df[sample_mask(df, s)], s)\n'),
    ("P11 negative weights kept (wrong weight)",
     'return w.where(w > 0)', 'return w.where(w.notna())'),
]


def planted(code_dir):
    src = open(os.path.join(code_dir, "politics.py")).read()
    for name, old, new in PLANTS:
        assert src.count(old) == 1, f"plant target not found once: {name}"
        d = os.path.join(tempfile.mkdtemp(), "code")
        shutil.copytree(code_dir, d, ignore=shutil.ignore_patterns("__pycache__"))
        open(os.path.join(d, "politics.py"), "w").write(src.replace(old, new))
        yield name, d
