"""All tests: python3 -I test/run_tests.py  (writes out/checks.txt)

Tiny file with hand-worked shares, a second implementation on the made-up file under every switch
combination, stops on a missing file or column, eleven planted errors (P8 to P11 and tiny2.csv added by the second check), and a clean-copy rerun.
"""
import copy
import filecmp
import importlib.util
import itertools
import json
import os
import shutil
import subprocess
import sys
import tempfile

TEST = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TEST)
CODE = os.path.join(ROOT, "code")
sys.path.insert(0, TEST)
from check_independent import shares_loop  # noqa: E402
from plant_errors import planted  # noqa: E402

ENV = dict(os.environ, OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2", MKL_NUM_THREADS="2",
           NUMEXPR_MAX_THREADS="2", POLARS_MAX_THREADS="2")
SCEN = {
    "default": {},
    "previous_wave_only": {"independent_lookback": "previous_wave_only"},
    "dk_out": {"dont_know_in_base": False},
    "own_group": {"independents_own_group": True},
    "unweighted": {"weights": "none"},
}
checks = []


def note(ok, text):
    checks.append(("PASS" if ok else "FAIL") + "\t" + text)


def load_mod(code_dir):
    spec = importlib.util.spec_from_file_location(f"pol_{abs(hash(code_dir))}", os.path.join(code_dir, "politics.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def settings_for(base, changes):
    s = copy.deepcopy(base)
    for k, v in changes.items():
        s[k]["value"] = v
    return s


def tiny_settings(base):
    s = copy.deepcopy(base)
    s["wave_order"]["value"] = ["2023Q4", "2025Q4", "2026Q1"]
    s["ai_waves"]["value"] = ["2025Q4", "2026Q1"]
    return s


def expected(name="tiny-expected.tsv"):
    out = {}
    for line in open(os.path.join(TEST, name)):
        if line.startswith("#") or line.startswith("scenario"):
            continue
        sc, w, g, v = line.rstrip("\n").split("\t")
        out.setdefault(sc, {})[(w, g)] = float(v)
    return out


def tiny_results(code_dir, base):
    m = load_mod(code_dir)
    res = {}
    for sc, ch in SCEN.items():
        s = settings_for(tiny_settings(base), ch)
        t = m.shares(m.load_records(os.path.join(TEST, "tiny.csv"), s), s)
        res[sc] = {(r.wave, r.group): r.share_often_pct for r in t.itertuples()}
    return res


def tiny2_result(code_dir, base):
    """Second tiny file (added by the second check): default settings only."""
    m = load_mod(code_dir)
    s = tiny_settings(base)
    t = m.shares(m.load_records(os.path.join(TEST, "tiny2.csv"), s), s)
    return {(r.wave, r.group): r.share_often_pct for r in t.itertuples()}


def same(a, b):
    return set(a) == set(b) and all(abs(a[k] - b[k]) < 5e-6 for k in a)


def main():
    base = json.load(open(os.path.join(CODE, "settings.json")))
    exp = expected()
    ours = tiny_results(CODE, base)
    for sc in SCEN:
        note(same(ours[sc], exp[sc]), f"tiny {sc}: ours {sorted((k, round(v, 6)) for k, v in ours[sc].items())} vs by hand "
             f"{sorted(exp[sc].items())}")
    exp2 = expected("tiny2-expected.tsv")["default"]
    got2 = tiny2_result(CODE, base)
    note(same(got2, exp2), f"tiny2 default: ours {sorted((k, round(v, 6)) for k, v in got2.items())} vs by hand {sorted(exp2.items())}")

    # made-up file, regenerated each time from the seed
    work = tempfile.mkdtemp()
    inp = os.path.join(work, "inputs")
    os.makedirs(inp)
    fake = os.path.join(inp, "panel_waves.csv")
    subprocess.run([sys.executable, "-I", os.path.join(TEST, "make_fake.py"), fake, "4164"], check=True, env=ENV,
                   capture_output=True)
    m = load_mod(CODE)
    worst, n = 0.0, 0
    for lb, dk, og, wt in itertools.product(["most_recent_earlier", "previous_wave_only"], [True, False],
                                            [False, True], ["survey", "none"]):
        s = settings_for(base, {"independent_lookback": lb, "dont_know_in_base": dk,
                                "independents_own_group": og, "weights": wt})
        t = m.shares(m.load_records(fake, s), s)
        a = {(r.wave, r.group): r.share_often_pct for r in t.itertuples()}
        b = shares_loop(fake, s)
        if set(a) != set(b):
            worst = float("inf")
        else:
            worst = max([worst] + [abs(a[k] - b[k]) for k in a])
        n += 1
    note(worst < 1e-9, f"second implementation on the made-up file, {n} switch combinations, largest gap {worst:.2e} percentage points")

    # stops
    r = subprocess.run([sys.executable, "-I", os.path.join(CODE, "run_all.py"), os.path.join(work, "nothing-here"),
                        os.path.join(work, "o1")], capture_output=True, text=True, env=ENV)
    note(r.returncode == 2 and "input file not found" in r.stderr, "missing file stops: " + r.stderr.strip())
    nocol = os.path.join(work, "nocol")
    os.makedirs(nocol)
    with open(fake) as f, open(os.path.join(nocol, "panel_waves.csv"), "w") as g:
        for line in f:
            g.write(",".join(line.rstrip("\n").split(",")[:6]) + "\n")
    r = subprocess.run([sys.executable, "-I", os.path.join(CODE, "run_all.py"), nocol, os.path.join(work, "o2")],
                       capture_output=True, text=True, env=ENV)
    note(r.returncode == 2 and "missing columns" in r.stderr, "missing column stops: " + r.stderr.strip())

    # planted errors: each must fail at least one tiny scenario
    for name, d in planted(CODE):
        res = tiny_results(d, base)
        caught = [sc for sc in SCEN if not same(res[sc], exp[sc])]
        if not same(tiny2_result(d, base), exp2):
            caught.append("tiny2")
        note(len(caught) > 0, f"planted error '{name}' caught by {len(caught)} tiny test(s): {', '.join(caught) or 'none'}")
        shutil.rmtree(os.path.dirname(d))

    # full command on the made-up file, then a clean copy in a new folder must give identical outputs
    out_main = os.path.join(ROOT, "out", "made-up-run")
    subprocess.run([sys.executable, "-I", os.path.join(CODE, "run_all.py"), inp, out_main], check=True, env=ENV,
                   capture_output=True)
    clean = tempfile.mkdtemp()
    shutil.copytree(CODE, os.path.join(clean, "code"), ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(TEST, os.path.join(clean, "test"), ignore=shutil.ignore_patterns("__pycache__"))
    cinp = os.path.join(clean, "inputs")
    os.makedirs(cinp)
    subprocess.run([sys.executable, "-I", os.path.join(clean, "test", "make_fake.py"), os.path.join(cinp, "panel_waves.csv"),
                    "4164"], check=True, env=ENV, capture_output=True)
    same_input = filecmp.cmp(fake, os.path.join(cinp, "panel_waves.csv"), shallow=False)
    subprocess.run([sys.executable, "-I", os.path.join(clean, "code", "run_all.py"), cinp, os.path.join(clean, "out")],
                   check=True, env=ENV, capture_output=True)
    same_out = all(filecmp.cmp(os.path.join(out_main, f), os.path.join(clean, "out", f), shallow=False)
                   for f in ("shares.tsv", "headline.tsv", "run.txt"))
    note(same_input and same_out, "clean copy in a new temporary folder: made-up file regenerated byte for byte (seed 4164) "
         "and the full command gives identical shares.tsv, headline.tsv and run.txt")

    with open(os.path.join(ROOT, "out", "checks.txt"), "w") as f:
        f.write("\n".join(checks) + "\n")
    print("\n".join(checks))
    print(f"{sum(c.startswith('PASS') for c in checks)} of {len(checks)} passed")


if __name__ == "__main__":
    main()
