"""Runs everything: python3 code/run_all.py <inputs folder>
Writes the results to out/ beside the folder of this script. Exit code 1 if a check of the match rule or a test fails."""
import csv
import hashlib
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
import pandas as pd

import index

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "out"
HORIZONS = [1, 5, 10]
ANSWERS = "AI_gpt4o_jobs_d_{}_v_{}.xlsx"
NEEDED = [ANSWERS.format(h, "knwl") for h in HORIZONS] + ["AI_gpt4o_jobs_d_5_v_blind.xlsx"] + \
         [ANSWERS.format(h, "ethic") for h in HORIZONS] + \
         ["Task Ratings.xlsx", "soc_2010_to_2018_crosswalk.xlsx", "GENOE_SOC18.xlsx"]

lines, broken = [], []


def say(text=""):
    print(text)
    lines.append(text)


def check(name, ours, target, ok, counts=True):
    say(f"{'PASS' if ok else 'FAIL'}  {name}: ours {ours}, target {target}" + ("" if counts else "  (reported, not in the match rule)"))
    if counts and not ok:
        broken.append(name)


def rounded(x, digits=3):
    return str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP))


def against_published(scores, published):
    """Pairs that differ at three decimals, and the largest absolute difference."""
    a, b = scores.align(published, join="outer")
    differ = [k for k in a.index if pd.isna(a[k]) or pd.isna(b[k]) or rounded(a[k]) != rounded(b[k])]
    return differ, float((a - b).abs().max())


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Use: python3 code/run_all.py <inputs folder>")
    folder = Path(sys.argv[1])
    missing = [f for f in NEEDED if not (folder / f).is_file()]
    if missing:
        raise SystemExit("Missing in the inputs folder: " + ", ".join(missing))
    OUT.mkdir(exist_ok=True)
    wanted = {r["file"]: r["sha256"] for r in csv.DictReader(open(BASE / "inputs" / "SOURCES.tsv"), delimiter="\t")}
    printed = pd.read_csv(BASE / "test" / "printed_table_a1.tsv", sep="\t", dtype=str).set_index("statistic")

    say("INPUTS")
    for f in NEEDED:
        same = hashlib.sha256((folder / f).read_bytes()).hexdigest() == wanted[f]
        check(f"file {f}", "same checksum" if same else "other checksum", "checksum in inputs/SOURCES.tsv", same)

    # the calculation: answer files only
    raw = {h: index.read_answers(folder / ANSWERS.format(h, "knwl")) for h in HORIZONS}
    scores, equal, rules = {}, {}, []
    for h in HORIZONS:
        scores[h], counts = index.occupation_scores(raw[h])
        equal[h], _ = index.occupation_scores(raw[h], weights="equal")
        rules += [(h, "main prompt", k, n) for k, n in sorted(counts.items())]
    genoe = pd.DataFrame(scores)
    genoe.columns = [f"GENOE_{h}_year" for h in HORIZONS]
    genoe.to_csv(OUT / "genoe_by_occupation.tsv", sep="\t", float_format="%.6f")
    soc10 = {h: index.to_soc2010(scores[h], folder / "soc_2010_to_2018_crosswalk.xlsx") for h in HORIZONS}
    by18 = {h: index.describe(scores[h]) for h in HORIZONS}
    by10 = {h: index.describe(soc10[h][0]) for h in HORIZONS}

    # the published scores: a target, read only now
    pub = pd.read_excel(folder / "GENOE_SOC18.xlsx")
    code_column = [c for c in pub.columns if pub[c].astype(str).str.match(r"^\d\d-\d{4}$").all()][0]
    pub = pub.set_index(code_column)
    pub.index.name = "soc_2018"

    say("\nMATCH RULE (log/frozen.txt)")
    for h in HORIZONS:
        check(f"occupations, {h} year", len(scores[h]), 759, len(scores[h]) == 759 and scores[h].notna().all())
        m, t3, t2 = by18[h]["mean"], printed.loc["mean", str(h)], printed.loc["mean, two decimals", str(h)]
        check(f"average, {h} year, Table A.1", f"{m:.7f}", t3, rounded(m) == t3)
        check(f"average, {h} year, abstract", f"{m:.7f}", t2, rounded(m, 2) == t2)
        differ, largest = against_published(scores[h], pub[f"GENOE_{h}_year"])
        check(f"scores equal to the published file at three decimals, {h} year",
              f"{len(scores[h]) - len(differ)} of {len(scores[h])} (largest difference {largest:.1e})", f"{len(pub)} of {len(pub)}", not differ)

    say("\nTABLE A.1, THE OTHER STATISTICS")
    table = []
    for s in ["mean", "p25", "p50", "p75", "min", "max"]:
        for h in HORIZONS:
            t, a, b = printed.loc[s, str(h)], by18[h][s], by10[h][s]
            table.append([s, h, t, f"{a:.6f}", rounded(a) == t, f"{b:.6f}", rounded(b) == t])
            check(f"{s}, {h} year, by SOC 2018", f"{a:.6f}", t, rounded(a) == t, counts=False)
    table = pd.DataFrame(table, columns=["statistic", "horizon", "printed", "ours_soc2018", "agrees_soc2018", "ours_soc2010", "agrees_soc2010"])
    table.to_csv(OUT / "table_a1.tsv", sep="\t", index=False)
    say(f"      by SOC 2018 ({len(scores[1])} codes): {int(table.agrees_soc2018.sum())} of 18 printed numbers agree")
    say(f"      by SOC 2010 ({len(soc10[1][0].dropna())} codes, {soc10[1][1]} scores without a 2010 code): {int(table.agrees_soc2010.sum())} of 18 printed numbers agree")

    for h in HORIZONS:
        theirs = index.describe(pub[f"GENOE_{h}_year"])
        no = [f"{s} {theirs[s]:.6f} against {printed.loc[s, str(h)]}" for s in theirs if rounded(theirs[s]) != printed.loc[s, str(h)]]
        say(f"      the authors' published scores, {h} year: " + ("all six printed numbers agree" if not no else "not equal to print: " + "; ".join(no)))

    say("\nTHE WEIGHT")
    last, every = index.last_task(folder / "Task Ratings.xlsx")
    rows = []
    for h in HORIZONS:
        d = raw[h][["soc_code", "taskid", "importance", "relevance", "n_tasks"]].copy()
        for c in ["taskid", "importance", "relevance", "n_tasks"]:
            d[c] = pd.to_numeric(d[c])
        d = d.set_index("soc_code")
        j = d.join(last[["taskid", "importance", "relevance", "n_tasks"]], rsuffix="_onet")
        look = every.reindex(pd.MultiIndex.from_arrays([d.index, d.taskid]))
        own = np.isclose(look.importance.values, d.importance.values) & np.isclose(look.relevance.values, d.relevance.values)
        check(f"{h} year: importance and relevance in the answer file are those of the task it names, in the O*NET ratings", f"{int(own.sum())}", len(d), bool(own.all()), counts=False)
        check(f"{h} year: number of tasks", f"{int((j.n_tasks == j.n_tasks_onet).sum())}", len(d), bool((j.n_tasks == j.n_tasks_onet).all()), counts=False)
        rebuilt = raw[h].copy()
        rebuilt["importance"], rebuilt["relevance"] = j.importance_onet.values, j.relevance_onet.values
        s, _ = index.occupation_scores(rebuilt)
        differ, largest = against_published(s, pub[f"GENOE_{h}_year"])
        highest = int((j.taskid == j.taskid_onet).sum())
        say(f"      {h} year: the task named in the answer file is the one with the highest number in {highest} of {len(d)} O*NET occupations"
            f" ({(1 / d.n_tasks).sum():.0f} expected if the last task were drawn at random)")
        check(f"{h} year: scores with the weight of the task with the highest number, equal to the published file",
              f"{len(s) - len(differ)} of {len(s)} (largest difference {largest:.1e})", f"{len(pub)} of {len(pub)}", not differ, counts=False)
        shared = raw[h]["soc_code"].astype(str).str.slice(0, 7).value_counts()
        rows.append([h, f"{by18[h]['mean']:.6f}", f"{equal[h].mean():.6f}", f"{s.mean():.6f}", int((shared > 1).sum()), f"{(scores[h] - equal[h]).abs().max():.4f}"])
    w = pd.DataFrame(rows, columns=["horizon", "average_authors_weight", "average_equal_weights", "average_weight_of_highest_task_number", "codes_with_several_onet_occupations", "largest_change_of_a_score"])
    w.to_csv(OUT / "weights.tsv", sep="\t", index=False)
    say(f"      {len(raw[1])} O*NET occupations; {w.codes_with_several_onet_occupations[0]} of the 759 codes hold more than one, so the weight can matter only there")
    for r in rows:
        say(f"      {r[0]} year: average {r[1]} with the authors' weight, {r[2]} with equal weights, {r[3]} with the weight of the task with the highest number")

    say("\nTESTS THAT MUST FAIL (each one must break the match rule)")
    trials = [(f"no weights, {h} year", equal[h], h) for h in HORIZONS]
    trials += [("prompt without the occupation's name, 5 year", index.occupation_scores(index.read_answers(folder / ANSWERS.format(5, "blind")))[0], 5)]
    trials += [(f"prompt with ethical and social factors, {h} year", index.occupation_scores(index.read_answers(folder / ANSWERS.format(h, "ethic")))[0], h) for h in HORIZONS]
    for name, s, h in trials:
        differ, _ = against_published(s, pub[f"GENOE_{h}_year"])
        mean_ok = rounded(s.mean()) == printed.loc["mean", str(h)]
        fails = bool(differ) or not mean_ok
        say(f"{'FAILS AS IT MUST' if fails else 'DOES NOT FAIL'}  {name}: average {s.mean():.6f} against {printed.loc['mean', str(h)]}, {len(differ)} scores differ from the published file")
        if not fails:
            broken.append("test that must fail: " + name)

    pd.DataFrame(rules, columns=["horizon", "file", "rule", "cells"]).to_csv(OUT / "answers_cleaned.tsv", sep="\t", index=False)
    say("\nANSWERS (cells by the rule that acted): see out/answers_cleaned.tsv")
    for r in rules:
        say(f"      {r[0]} year, {r[2]}: {r[3]}")
    say("\n" + ("ALL CHECKS OF THE MATCH RULE PASSED" if not broken else "BROKEN: " + "; ".join(broken)))
    (OUT / "checks.txt").write_text("\n".join(lines) + "\n")
    sys.exit(1 if broken else 0)


if __name__ == "__main__":
    main()
