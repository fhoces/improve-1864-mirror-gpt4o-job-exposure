# Improvement of "Mirror, Mirror on the Wall: Which Jobs Will AI Replace After All?" (Benítez-Rueda and Parrado)

IDB Working Paper IDB-WP-1624, Inter-American Development Bank, August 2024.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors posted their code and
the stored answers of GPT-4o, but the code that turns the answers into the index needs Stata. This work translates that part to Python, with no
new call to a model. The scores of all 759 occupations equal the ones the authors published, for one, five and ten years. Everything is in
`improved/`. It holds none of the authors' files.

## Where to get the original materials

- **The paper**: https://doi.org/10.18235/0013125.
- **The authors' code, the stored answers and the O*NET files** (public, no sign-in, 278 MB): https://doi.org/10.6084/m9.figshare.28347089.v1.
- **The authors' published scores**: `GENOE_SOC18.xlsx` at https://github.com/miguelbenitezrueda/GENOE. They are used only for the comparison.

Files and checksums: `improved/inputs/SOURCES.tsv`.

## Running

Put the ten workbooks named in section 7 of the report in one folder. Then, from the folder `improved/`:

```
python3 code/run_all.py <the folder with the ten files>
```

Python 3 with pandas and openpyxl. It takes about ten seconds. Five comparisons outside the match rule say FAIL, as the report explains. They do
not change the exit code. The result of every check is in `improved/out/checks.txt`. The script also makes `improved/out/genoe_by_occupation.tsv`,
the score of each occupation. It is not kept here, because it repeats the authors' published file.
