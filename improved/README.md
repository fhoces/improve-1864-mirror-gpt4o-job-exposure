# The improvement

The report is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/run_all.py`: the one command, `python3 code/run_all.py <inputs folder>`. `code/index.py`: the translation, from the stored answers to the
  score of each occupation.
- `test/printed_table_a1.tsv`: the numbers of Table A.1 as printed. `test/clean_and_planted.sh`: the run from a new folder and the planted errors.
- `inputs/SOURCES.tsv`: the files to download, with addresses and checksums.
- `log/`: what was fixed before the first run, the first run and the change after it, and the record of the planted errors.
- `out/`: the checks, the choices, Table A.1 by two code lists, the averages under three weights, and the count of answers by rule. The script also
  makes `out/genoe_by_occupation.tsv`, which is not kept here.
