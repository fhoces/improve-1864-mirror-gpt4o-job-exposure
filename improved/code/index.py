"""The exposure index, translated from the authors' Stata code.

  0_onet_clean_tasks.do              lines 12 to 83   -> last_task(), a check only, the index does not use it
  1_build exposure Indexes.do        lines 77 to 107  -> clean_answers(), occupation_scores()
  1_build exposure Indexes.do        lines 161 to 180 -> to_soc2010()
  1_descriptive_indexes_main.do      lines 53 to 59   -> describe()
"""
import math
import re

import numpy as np
import pandas as pd

NUMBER = re.compile(r"^[-+]?[0-9]*\.?[0-9]+\Z")   # the authors' pattern; \Z is the true end, as in Stata


def read_answers(path):
    """The answer file as text and numbers, as the cells hold them (blank = None)."""
    return pd.read_excel(path, sheet_name="Sheet1", dtype=object, keep_default_na=False, na_values=[""])


def answer_columns(df):
    return [c for c in df.columns if str(c).startswith("est")]


def clean_cell(value):
    """One answer of a text column: returns the number (nan if dropped) and the rule that acted."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return math.nan, "blank"
    text = value if isinstance(value, str) else repr(value)
    if text == "Error":
        return math.nan, "Error"
    rule = "number"
    if "Y" in text:
        text, rule = "1", "Y to 1"
    if "N" in text:
        text, rule = "0", "N to 0"
    if not NUMBER.match(text):
        return math.nan, "not a number"
    x = float(text)
    if x > 1 or x < 0:
        return math.nan, "outside 0 to 1"
    return x, rule


def clean_answers(df):
    """Every answer column as numbers, with a count of what each rule did."""
    columns, counts = {}, {}
    for c in answer_columns(df):
        pairs = [clean_cell(v) for v in df[c]]
        columns[c] = [p[0] for p in pairs]
        for _, rule in pairs:
            counts[rule] = counts.get(rule, 0) + 1
    return pd.DataFrame(columns, index=df.index), counts


def occupation_scores(df, weights="authors"):
    """Weighted mean of each answer column by six-digit code, then the plain mean over the columns."""
    answers, counts = clean_answers(df)
    soc = df["soc_code"].astype(str).str.slice(0, 7)
    if weights == "authors":
        w = pd.to_numeric(df["importance"]) * pd.to_numeric(df["relevance"])
    elif weights == "equal":
        w = pd.Series(1.0, index=df.index)
    else:
        raise ValueError(weights)
    w = w.where(w > 0)
    used = answers.notna().mul(w, axis=0)             # the weight counts only where the answer is present
    total = answers.mul(w, axis=0).groupby(soc).sum(min_count=1)
    by_column = total / used.groupby(soc).sum().replace(0, np.nan)
    score = by_column.mean(axis=1).astype("float32").astype("float64")   # Stata's egen stores in single precision
    return score.rename_axis("soc_2018"), counts


def last_task(path):
    """Importance and relevance of the task with the highest number in each O*NET occupation."""
    t = pd.read_excel(path, sheet_name="Task Ratings", usecols=["O*NET-SOC Code", "Task ID", "Scale Name", "Data Value"])
    t = t[t["Scale Name"].isin(["Importance", "Relevance of Task"])]
    if t.duplicated(["O*NET-SOC Code", "Task ID", "Scale Name"]).any():
        raise SystemExit("Task Ratings: a task has two values on one scale")
    wide = t.pivot(index=["O*NET-SOC Code", "Task ID"], columns="Scale Name", values="Data Value").reset_index()
    wide = wide.sort_values(["O*NET-SOC Code", "Task ID"])
    wide["n_tasks"] = wide.groupby("O*NET-SOC Code")["Task ID"].transform("size")
    last = wide.groupby("O*NET-SOC Code").tail(1)
    last = last.rename(columns={"O*NET-SOC Code": "soc_code", "Task ID": "taskid", "Importance": "importance",
                                "Relevance of Task": "relevance"})
    wide = wide.rename(columns={"O*NET-SOC Code": "soc_code", "Task ID": "taskid", "Importance": "importance",
                                "Relevance of Task": "relevance"})
    return last.set_index("soc_code"), wide.set_index(["soc_code", "taskid"])


def to_soc2010(scores, path):
    """The 2018 scores by 2010 code: each score to every 2010 code it maps to, then the plain mean."""
    x = pd.read_excel(path, sheet_name="Sorted by 2010", header=None, dtype=object).iloc[9:]
    x = x[[0, 2]].rename(columns={0: "soc_2010", 2: "soc_2018"})
    m = scores.reset_index(name="score").merge(x, on="soc_2018", how="left")
    unmatched = int(m["soc_2010"].isna().sum())
    m["soc_2010"] = m["soc_2010"].fillna("")          # Stata keeps the blank code as one group
    return m.groupby("soc_2010")["score"].mean(), unmatched


def percentile(values, p):
    """Stata's percentile (summarize, collapse, tabstat)."""
    v = np.sort(np.asarray(values, float))
    k = len(v) * p / 100
    if abs(k - round(k)) < 1e-9:
        k = int(round(k))
        return (v[k - 1] + v[k]) / 2
    return v[math.ceil(k) - 1]


def describe(values):
    v = np.asarray(values, float)
    v = v[~np.isnan(v)]
    return {"mean": v.mean(), "p25": percentile(v, 25), "p50": percentile(v, 50), "p75": percentile(v, 75),
            "min": v.min(), "max": v.max()}
