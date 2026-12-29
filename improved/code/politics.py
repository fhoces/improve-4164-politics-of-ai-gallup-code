"""Shares of workers who use AI at work often, by party and wave.

Written from "The Politics of AI" (Bloom and Makridis, NBER Working Paper 34813,
revised March 2026), Figure 2 and pages 8 to 10. Our code, never run on the
authors' data. Every open choice is read from settings.json.
"""
import json
import os
import sys

import pandas as pd


def stop(msg):
    print("STOP: " + msg, file=sys.stderr)
    sys.exit(2)


def load_settings(path):
    with open(path) as f:
        return json.load(f)


def load_records(path, s):
    if not os.path.exists(path):
        stop(f"input file not found: {os.path.basename(path)} in the inputs folder given")
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    c = s["columns"]
    need = [c[k] for k in ("person", "wave", "party", "ai_use", "age", "employment", "weight")]
    miss = [n for n in need if n not in df.columns]
    if miss:
        stop(f"missing columns in {os.path.basename(path)}: {miss}")
    df = df.rename(columns={c[k]: k for k in ("person", "wave", "party", "ai_use", "age", "employment", "weight")})
    for col in ("person", "wave", "party", "ai_use", "employment", "weight", "age"):
        df[col] = df[col].str.strip()
    order = s["wave_order"]["value"]
    bad = sorted(set(df["wave"]) - set(order))
    if bad:
        stop(f"waves not in wave_order: {bad}")
    if df.duplicated(["person", "wave"]).any():
        stop("more than one row for the same person and wave")
    df["wave_rank"] = df["wave"].map({w: i for i, w in enumerate(order)})
    return df


def assign_party(df, s):
    """Step 1: party at each wave (page 9). Returns a column 'group'; blank = dropped."""
    pc = s["party_codes"]
    rep, dem, ind = pc["republican"], pc["democrat"], pc["independent"]
    names = {rep: "Republican", dem: "Democrat"}
    df = df.sort_values(["person", "wave_rank"], kind="mergesort").copy()
    rd = df["party"].where(df["party"].isin([rep, dem]))
    look = s["independent_lookback"]["value"]
    if look == "most_recent_earlier":
        earlier = rd.groupby(df["person"]).ffill().groupby(df["person"]).shift(1)
    elif look == "previous_wave_only":
        earlier = rd.groupby(df["person"]).shift(1)
    else:
        stop(f"unknown independent_lookback: {look}")
    if s["independents_own_group"]["value"]:
        group = df["party"].map({rep: "Republican", dem: "Democrat", ind: "Independent"})
    else:
        group = rd.map(names)
        is_ind = df["party"] == ind
        group = group.where(~is_ind, earlier.map(names))
    df["group"] = group.fillna("")
    return df


def often_outcome(df, s):
    """Step 3: often = 1 for codes 1-2, 0 for other answers; blank left out (Table 4 notes)."""
    codes = s["ai_use_codes"]
    often = df["ai_use"].isin(codes["often"]).astype(float)
    known = df["ai_use"].isin(codes["answers"])
    blank = df["ai_use"] == ""
    if s["dont_know_in_base"]["value"]:
        keep = ~blank
    else:
        keep = known
    return often.where(keep)


def sample_mask(df, s):
    """Step 2: ages 25 to 65, full or part time (Figure 2 notes)."""
    age = pd.to_numeric(df["age"], errors="coerce")
    ok_age = (age >= s["age_min"]["value"]) & (age <= s["age_max"]["value"])
    ok_emp = df["employment"].isin(s["employment_kept"]["value"])
    return ok_age & ok_emp


def weight_of(df, s):
    if s["weights"]["value"] == "none":
        return pd.Series(1.0, index=df.index)
    w = pd.to_numeric(df["weight"], errors="coerce")
    return w.where(w > 0)


def shares(df, s, log=None):
    """Steps 1 to 4. Returns a table: wave, group, n, sum_weight, share_often_pct."""
    log = log if log is not None else []
    df = assign_party(df, s)
    df = df[df["wave"].isin(s["ai_waves"]["value"])].copy()
    log.append(f"rows in AI waves: {len(df)}")
    df = df[df["group"] != ""]
    log.append(f"rows with a party after allocation: {len(df)}")
    df = df[sample_mask(df, s)]
    log.append(f"rows in the sample (age, employment): {len(df)}")
    df["often"] = often_outcome(df, s)
    df["w"] = weight_of(df, s)
    log.append(f"rows left out for a blank AI answer: {int(df['often'].isna().sum())}")
    log.append(f"rows left out for a blank or non-positive weight: {int((df['often'].notna() & df['w'].isna()).sum())}")
    df = df[df["often"].notna() & df["w"].notna()]
    log.append(f"rows used: {len(df)}")
    df["wy"] = df["w"] * df["often"]
    g = df.groupby(["wave", "group"]).agg(n=("often", "size"), sum_weight=("w", "sum"), sum_wy=("wy", "sum")).reset_index()
    g["share_often_pct"] = 100.0 * g["sum_wy"] / g["sum_weight"]
    g["wave_rank"] = g["wave"].map({w: i for i, w in enumerate(s["wave_order"]["value"])})
    g = g.sort_values(["wave_rank", "group"]).drop(columns=["sum_wy", "wave_rank"])
    return g.reset_index(drop=True)


def headline(table, s):
    t = table[table["wave"] == s["headline_wave"]["value"]].set_index("group")["share_often_pct"]
    d = t.get("Democrat", float("nan"))
    r = t.get("Republican", float("nan"))
    return {"wave": s["headline_wave"]["value"], "democrat_pct": d, "republican_pct": r, "gap_pts": d - r}
