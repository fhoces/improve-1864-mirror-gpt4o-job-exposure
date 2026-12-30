# Improvement report: exposure of 759 occupations to AI, in Python

| | |
|---|---|
| Study | Mirror, Mirror on the Wall: Which Jobs Will AI Replace After All? A New Index of Occupational Exposure |
| Authors | Miguel Benítez-Rueda and Eric Parrado, 2024 |
| Version used | IDB Working Paper IDB-WP-1624, August 2024, https://doi.org/10.18235/0013125, with the replication package https://doi.org/10.6084/m9.figshare.28347089.v1 |
| Census score before | 3 of 6: code and data are public, and the code needs Stata, a licensed program |
| Census score after | 6 of 6: the main result runs again with free software from raw data, the answers of GPT-4o as the authors saved them; marks "our translation; the authors' stored GPT-4o answers" |
| Date | 24 December 2026 |
| Done by | Claude Opus 5.6 (claude-opus-5-6), under the census project's improvement protocol |
| Cost | 2.99 dollars at API list prices: 1.66 for the searches, the code and its checks and 1.33 for the second check and this repository |

## 1. Summary

The authors published their code and the stored answers of GPT-4o, but the code that turns the answers into the index runs only with a Stata licence. This improvement translates that part to Python and runs it on the authors' files, with no new call to a model. The average exposure over 759 occupations comes out as 0.2785, 0.3795 and 0.4396 for one, five and ten years (0.28, 0.38 and 0.44 in the paper), and all 2,277 scores equal the ones the authors published.

The score after the improvement was first set at 5 of 6, on 24 December 2026. It became 7 on 25 December 2026, when the census project settled that the answers of a model, as the authors saved them, count as raw data. The code and the numbers did not change.

## 2. What the authors published

- A replication package on Figshare (https://doi.org/10.6084/m9.figshare.28347089.v1), found on 12 December 2026. It holds the Stata and Python code, the stored answers of GPT-4o, and the O*NET files.
- A GitHub page linked in the paper (https://github.com/miguelbenitezrueda/GENOE), with the scores of the 759 occupations. It holds no code. The file of scores was fetched again on 24 December 2026.
- The page of the paper at the Inter-American Development Bank lists no code or data.
- Searches on GitHub, Zenodo, Harvard Dataverse and Hugging Face on 12 December 2026 found nothing more by the authors for this paper. A search on OSF gave no answer.

## 3. What was improved

- **The index.** `code/index.py` translates the chain from the stored answers to the score of each occupation. It cleans the 100 answers for each of 873 O*NET occupations, averages them inside each six-digit code, and takes the mean of the 100.
- **The weight.** The same file finds the weight of each O*NET occupation in the O*NET task ratings. This is a check only. The calculation takes the weight from the answer files, as the authors' code does.
- **The run and its checks.** `code/run_all.py` computes the averages, the quartiles and the range, and compares them with the paper and with the published scores. The published scores are read only for the comparison.
- **The printed table.** The numbers of Table A.1, copied by us from the page, are in `test`.

## 4. How it was checked

The checks were run by the model that made the translation, then again by another agent. `out/checks.txt` lists each one with its pair of numbers.

- **Rule set before the first run.** The three averages must round to the printed digits, and the 759 scores must equal the published file at three decimals.
- **Averages.** 0.2785476 against 0.279, 0.3794612 against 0.379, and 0.4395607 against 0.440 (Table A.1). Passed.
- **Scores.** 759 of 759 agree for each horizon. The largest difference is below 1e-16. Passed.
- **What the first run gave.** The averages passed, but 12, 43 and 44 scores rounded to another third decimal. They sit exactly between two third decimals (0.3015 against 0.301499993), and the largest difference was 0.00000003. Our choices before the run kept the scores in double precision. The authors' code sets no precision, so Stata stores these scores in single precision, its default. We changed that one point after the first run, and all scores agree. The rule was not changed. The record is in `log/run_notes.txt`.
- **The rest of Table A.1.** 16 of its 18 numbers agree. Two for the five-year horizon do not: the median (0.313 here, 0.314 printed) and the 75th percentile (0.467 here, 0.466 printed). The scores that the authors published give the same two numbers as ours.
- **The older code list.** The table is also computed by the 2010 list of occupation codes. By that list, 7 of the 18 numbers agree.
- **The weight.** For all 873 O*NET occupations, the importance and relevance in the answer files are those of the task named there, in the O*NET ratings.
- **Tests that must fail.** Equal weights change 54 to 58 scores for each horizon. The answers to the prompt without the occupation's name give an average of 0.389 for five years. The answers to the prompt with ethical and social factors give 0.246, 0.367 and 0.433. None passes the rule.
- **Planted errors.** Five errors were put in copies of the code, one at a time. The checks caught each one.
- **Clean copy.** A run from a new folder gave identical output files.
- **Second check.** Another agent (Claude Opus 5.6), which did not build the translation, first wrote its own version in R from the authors' code and data. It gave 0.2785476, 0.3794612 and 0.4395607, and 759 of 759 scores for each horizon. Its counts of the answers dropped or changed are the ones in section 6. It repeated the first run and found that all 12, 43 and 44 scores sit on a rounding tie. One more planted error, the last of the 100 answers left out, was caught.

## 5. What it does not do

- It does not ask GPT-4o again. The stored answers are used as published. A new survey would give other answers.
- It does not cover the numbers of exposed jobs in the United States and Mexico (43 and 16 million) or Table 5. They need survey files that this improvement did not use.
- It does not cover the comparison with other indexes, the exposure by task, or the other tables and figures.
- It does not judge whether the answers of a language model measure exposure to AI.

## 6. Choices the paper does not state

The full list is in `out/choices.tsv`. The ones that matter:

- **The weight.** Several O*NET occupations can share one six-digit code (63 of the 759 codes). The authors' code weights them by importance times relevance of the last task listed for each. We follow the code. With equal weights the averages are 0.2787, 0.3796 and 0.4398.
- **The last task.** The code does not fix the order of the tasks inside an occupation. So the weight is read from the answer files, where the authors' run left it, and not rebuilt.
- **Answers that are not numbers.** Of 261,900 answers, 3,194 are other text and are dropped, and 63 cells are blank. By the code's rule, 4 answers with a capital Y count as 1, and 44 with a capital N count as 0. 13 answers outside 0 to 1 are dropped.

## 7. How to get the data

Download `Replication Package.zip` (278 MB, no sign-in) from https://doi.org/10.6084/m9.figshare.28347089.v1. Put these files of the package in one folder:

- from `build/temp/AI_indexes_exposure`: `AI_gpt4o_jobs_d_1_v_knwl.xlsx`, `AI_gpt4o_jobs_d_5_v_knwl.xlsx`, `AI_gpt4o_jobs_d_10_v_knwl.xlsx`, and for the tests that must fail `AI_gpt4o_jobs_d_5_v_blind.xlsx`, `AI_gpt4o_jobs_d_1_v_ethic.xlsx`, `AI_gpt4o_jobs_d_5_v_ethic.xlsx`, `AI_gpt4o_jobs_d_10_v_ethic.xlsx`
- from `build/input/ONET/raw_onet`: `Task Ratings.xlsx`
- from `build/input/soc18_to_soc10`: `soc_2010_to_2018_crosswalk.xlsx`

Add `GENOE_SOC18.xlsx` from https://github.com/miguelbenitezrueda/GENOE. The checksums are in `inputs/SOURCES.tsv`, and the program compares them. This repository holds no data and no file of the authors.

## 8. How to run it

Python 3.11 with pandas 2.2.3 and openpyxl 3.1.5. The run takes about ten seconds. From the folder `improved/`:

    python3 code/run_all.py <folder with the ten files>

The command prints the checks and writes the results to `out`. It stops with a message if a file is missing. Seven lines say FAILS AS IT MUST: they are the tests of section 4. Five lines say FAIL and do not count for the exit code: the two quartiles of section 4, and the three lines that show the scores with another weight. A failed check of the rule gives exit code 1.

The clean copy, the missing file and the planted errors: `bash test/clean_and_planted.sh <folder with the ten files>`.

## 9. Files

- `code/index.py`: the translation. `code/run_all.py`: runs everything and compares.
- `test/printed_table_a1.tsv`: the printed numbers, with the page. `test/clean_and_planted.sh`: the clean copy and the planted errors.
- `inputs/SOURCES.tsv`: files, addresses and checksums.
- `log/frozen.txt`: what was fixed before the first run. `log/run_notes.txt`: the first run and the change after it. `log/clean_copy_and_planted.txt`: the record of those runs.
- `out/checks.txt`: every check with its pair of numbers. `out/table_a1.tsv`: Table A.1 by both code lists. `out/weights.tsv`: the averages under three weights. `out/answers_cleaned.tsv`: the count of answers by rule. `out/choices.tsv`: the choices.
- The program also writes `out/genoe_by_occupation.tsv`, the score of each occupation. It repeats the authors' published file, so it is not in the repository.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 6 of 6, does not change.
