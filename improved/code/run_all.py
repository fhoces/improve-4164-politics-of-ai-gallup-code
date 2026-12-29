"""One command: python3 code/run_all.py <inputs folder> [<output folder>] [<settings.json>]

Reads <inputs folder>/panel_waves.csv (the Gallup Panel person-wave records as the
paper describes them), writes shares.tsv, headline.tsv and run.txt.
Our code, never run on the authors' data.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import politics  # noqa: E402


def main(argv):
    if len(argv) < 2:
        politics.stop("usage: python3 code/run_all.py <inputs folder> [<output folder>] [<settings.json>]")
    inputs = argv[1]
    out = argv[2] if len(argv) > 2 else os.path.join(HERE, "..", "out", "run")
    sfile = argv[3] if len(argv) > 3 else os.path.join(HERE, "settings.json")
    s = politics.load_settings(sfile)
    df = politics.load_records(os.path.join(inputs, "panel_waves.csv"), s)
    log = []
    t = politics.shares(df, s, log)
    h = politics.headline(t, s)
    os.makedirs(out, exist_ok=True)
    t.to_csv(os.path.join(out, "shares.tsv"), sep="\t", index=False, float_format="%.6f")
    with open(os.path.join(out, "headline.tsv"), "w") as f:
        f.write("wave\tdemocrat_pct\trepublican_pct\tgap_pts\n")
        f.write(f"{h['wave']}\t{h['democrat_pct']:.6f}\t{h['republican_pct']:.6f}\t{h['gap_pts']:.6f}\n")
    with open(os.path.join(out, "run.txt"), "w") as f:
        f.write("Our code, never run on the authors' data.\n")
        for k in ("independent_lookback", "dont_know_in_base", "independents_own_group", "weights", "age_min", "age_max"):
            f.write(f"setting {k}: {s[k]['value']}\n")
        f.write("\n".join(log) + "\n")
    print(f"{h['wave']}: Democrats {h['democrat_pct']:.2f} percent, Republicans {h['republican_pct']:.2f} percent, gap {h['gap_pts']:.2f} points")


if __name__ == "__main__":
    main(sys.argv)
