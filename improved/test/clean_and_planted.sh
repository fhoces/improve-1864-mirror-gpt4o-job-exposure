#!/bin/bash
# Run from a clean copy, a missing input, and planted errors. Use: bash test/clean_and_planted.sh <inputs folder>
BASE="$(cd "$(dirname "$0")/.." && pwd)"; IN="$(cd "$1" && pwd)"
fresh() { T="$(mktemp -d)"; mkdir "$T/inputs"; cp -R "$BASE/code" "$BASE/test" "$T/"; rm -rf "$T/code/__pycache__"; cp "$BASE/inputs/SOURCES.tsv" "$T/inputs/"; }
fresh; python3 "$T/code/run_all.py" "$IN" > /dev/null; echo "clean copy: exit code $?"
for f in "$BASE"/out/*; do [ "$(basename "$f")" = choices.tsv ] && continue   # written by hand
  cmp -s "$f" "$T/out/$(basename "$f")" && echo "  same: $(basename "$f")" || echo "  DIFFERENT: $(basename "$f")"; done
rm -rf "$T"
fresh; mkdir "$T/part"; cp "$IN"/*.xlsx "$T/part/"; rm "$T/part/AI_gpt4o_jobs_d_5_v_knwl.xlsx"
python3 "$T/code/run_all.py" "$T/part" 2>&1; echo "one input missing: exit code $?"; rm -rf "$T"
plant() { fresh; python3 - "$T/code/index.py" "$2" "$3" <<'P'
import sys
p, old, new = sys.argv[1:]
s = open(p).read()
assert s.count(old) == 1, "planted text not found once: " + old
open(p, "w").write(s.replace(old, new))
P
python3 "$T/code/run_all.py" "$IN" > /dev/null; echo "planted, $1: exit code $?; $(tail -1 "$T/out/checks.txt")"; rm -rf "$T"; }
plant "weight without relevance" ' * pd.to_numeric(df["relevance"])' ''
plant "Y read as 0" '"1", "Y to 1"' '"0", "Y to 1"'
plant "values above 1 kept" 'x > 1 or x < 0' 'x < 0'
plant "weight counted also where the answer is missing" 'answers.notna().mul(w, axis=0)' 'answers.isna().mul(0).add(1).mul(w, axis=0)'
plant "codes cut to six characters" '.str.slice(0, 7)
    if' '.str.slice(0, 6)
    if'
