# Our framework vs EvoSuite vs Randoop vs TOGA vs AsserT5 vs A3Test vs CodeT5 vs CAT-LM: 40 bugs

Made 2026-12-02 by `comparison/comparison.py full evosuite randoop toga assert5 a3test codet5 catlm --bugs bugs/dev40.txt`.

Same 40 Defects4J bugs for every framework; same Defects4J scripts judge all of them. No usable test = 0% coverage/mutation.

| Measure | Our framework | EvoSuite | Randoop | TOGA | AsserT5 | A3Test | CodeT5 | CAT-LM |
|---|---|---|---|---|---|---|---|---|
| Bugs detected | 20/40 (50%) | 13/40 (32%) | 8/40 (20%) | 5/40 (12%) | 2/40 (5%) | 0/40 (0%) | 0/40 (0%) | 0/40 (0%) |
| Major mutation score (on 29 bugs) | 72% | 63% | 73% | 46% | 65% | 3% | 5% | 14% |
| PIT mutation, class (on 0 bugs) | - | - | - | - | - | - | - | - |
| PIT mutation, buggy method (on 0 bugs) | - | - | - | - | - | - | - | - |
| Line coverage, whole class (on 29 bugs) | 40% | 70% | 41% | 62% | 32% | 0% | 0% | 2% |
| Branch coverage, whole class (on 28 bugs) | 30% | 63% | 30% | 53% | 25% | 0% | 0% | 0% |
| Line coverage, buggy method (on 0 bugs) | - | - | - | - | - | - | - | - |
| Branch coverage, buggy method (on 0 bugs) | - | - | - | - | - | - | - | - |
| 1st try: Syntax OK | 100% | - | - | - | - | - | - | - |
| 1st try: Compiles | 71% | - | - | - | - | - | - | - |
| 1st try: Runs without error | 58% | - | - | - | - | - | - | - |
| 1st try: Passes | 54% | - | - | - | - | - | - | - |
| 1st try: Oracle correctness | 97% | - | - | - | - | - | - | - |
| Valid tests per bug | 17.7 | 37.9 | - | 88.5 | 47.6 | 0.0 | 0.1 | 0.4 |
| Assertions per test | 1.8 | 1.5 | - | - | - | - | - | - |
| AI calls per bug | 8.7 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Tokens per bug | 44437.3 | - | - | - | - | - | - | - |
| Seconds per bug | 135.7 | 255.4 | 249.2 | 3168.8 | 471.4 | 17.5 | 18.1 | 27.8 |

## Fix loop: Our framework (49 test classes)

Each class's suite after up to k Fixer answers (last answer carried forward). Every saved AI answer was re-run on the fixed version; no AI calls.

| Step | Needed this step | Syntax OK | Compiles | Runs without error | Passes | Oracle correctness |
|---|---|---|---|---|---|---|
| 1st answer | 49/49 | 100% | 69% | 57% | 53% | 97% |
| after 1 fix | 35/49 | 100% | 87% | 74% | 72% | 99% |
| after 2 fixes | 20/49 | 100% | 90% | 80% | 79% | 99% |
| after 3 fixes | 17/49 | 100% | 94% | 85% | 84% | 100% |

## Mutant challenge rounds: Our framework

| Round | Mutation score (rule mutants) | Mutation score (all, incl. AI mutants) | Buggy-method line coverage |
|---|---|---|---|
| start | 67% | 65% | 84% |
| 1 | 80% | 77% | 90% |
| 2 | 81% | 78% | 91% |

## Coverage is not detection

- **Our framework:** 6 bugs missed although the buggy method had 100% line coverage: Cli-7, Jsoup-18, Lang-4, Math-2, Math-12, Time-5
- **EvoSuite:** 9 bugs missed although the buggy method had 100% line coverage: Chart-10, Chart-12, Chart-13, Cli-17, Cli-38, Codec-5, Math-2, Math-12, Math-34

## Statistics: Our framework vs each other framework

Paired per bug. **Bugs detected:** exact McNemar test on the bugs only one of the two caught. **Mutation / coverage:** Wilcoxon signed-rank test (two-sided, exact, zero differences dropped) on the bugs where both have a value, plus the Vargha-Delaney A12 effect size (> 0.5 = Our framework higher; 0.56 / 0.64 / 0.71 = small / medium / large). p-values are Holm-corrected over the 7 comparisons of each measure; significant = corrected p < 0.05.

### Bugs detected

| vs | Both | Only Our framework | Only other | Neither | p | p (Holm) | Significant |
|---|---|---|---|---|---|---|---|
| EvoSuite | 10 | 10 | 3 | 17 | 0.0923 | 0.0923 | no |
| Randoop | 5 | 15 | 3 | 17 | 0.0075 | 0.0151 | yes |
| TOGA | 5 | 15 | 0 | 20 | <0.0001 | 0.0002 | yes |
| AsserT5 | 2 | 18 | 0 | 20 | <0.0001 | <0.0001 | yes |
| A3Test | 0 | 20 | 0 | 20 | <0.0001 | <0.0001 | yes |
| CodeT5 | 0 | 20 | 0 | 20 | <0.0001 | <0.0001 | yes |
| CAT-LM | 0 | 20 | 0 | 20 | <0.0001 | <0.0001 | yes |

### Major mutation score

| vs | Bugs | Non-tied | Our framework mean | Other mean | p | p (Holm) | A12 | Effect | Significant |
|---|---|---|---|---|---|---|---|---|---|
| EvoSuite | 31 | 28 | 74% | 63% | 0.0247 | 0.0742 | 0.70 | medium | no |
| Randoop | 34 | 34 | 74% | 73% | 0.7484 | 0.7484 | 0.53 | negligible | no |
| TOGA | 30 | 30 | 72% | 46% | 0.0030 | 0.0119 | 0.76 | large | yes |
| AsserT5 | 32 | 31 | 73% | 66% | 0.1587 | 0.3174 | 0.59 | small | no |
| A3Test | 34 | 31 | 74% | 3% | <0.0001 | <0.0001 | 0.91 | large | yes |
| CodeT5 | 34 | 30 | 74% | 7% | <0.0001 | <0.0001 | 0.89 | large | yes |
| CAT-LM | 33 | 28 | 73% | 14% | <0.0001 | <0.0001 | 0.84 | large | yes |

### Line coverage, whole class

| vs | Bugs | Non-tied | Our framework mean | Other mean | p | p (Holm) | A12 | Effect | Significant |
|---|---|---|---|---|---|---|---|---|---|
| EvoSuite | 30 | 28 | 39% | 71% | 0.0006 | 0.0026 | 0.27 | large | yes |
| Randoop | 32 | 29 | 40% | 44% | 0.2675 | 0.5351 | 0.47 | negligible | no |
| TOGA | 33 | 31 | 40% | 66% | 0.0010 | 0.0029 | 0.30 | medium | yes |
| AsserT5 | 33 | 33 | 40% | 34% | 0.9119 | 0.9119 | 0.53 | negligible | no |
| A3Test | 34 | 31 | 39% | 0% | <0.0001 | <0.0001 | 0.94 | large | yes |
| CodeT5 | 34 | 30 | 39% | 0% | <0.0001 | <0.0001 | 0.94 | large | yes |
| CAT-LM | 33 | 29 | 40% | 4% | <0.0001 | <0.0001 | 0.89 | large | yes |

### Branch coverage, whole class

| vs | Bugs | Non-tied | Our framework mean | Other mean | p | p (Holm) | A12 | Effect | Significant |
|---|---|---|---|---|---|---|---|---|---|
| EvoSuite | 29 | 28 | 29% | 64% | 0.0004 | 0.0015 | 0.24 | large | yes |
| Randoop | 31 | 26 | 31% | 33% | 0.6171 | 1.0000 | 0.49 | negligible | no |
| TOGA | 32 | 32 | 30% | 57% | 0.0006 | 0.0018 | 0.28 | large | yes |
| AsserT5 | 32 | 29 | 30% | 27% | 0.7777 | 1.0000 | 0.50 | negligible | no |
| A3Test | 33 | 27 | 30% | 0% | <0.0001 | <0.0001 | 0.91 | large | yes |
| CodeT5 | 33 | 27 | 30% | 0% | <0.0001 | <0.0001 | 0.91 | large | yes |
| CAT-LM | 32 | 26 | 30% | 2% | <0.0001 | <0.0001 | 0.88 | large | yes |

## Which bugs

- **Caught by at least one (26):** Chart-10, Chart-12, Cli-17, Cli-38, Collections-1, Compress-12, Csv-1, Csv-4, Gson-2, Gson-6, JacksonCore-2, JacksonCore-8, JacksonDatabind-24, Jsoup-18, Jsoup-7, JxPath-1, JxPath-3, Lang-19, Lang-23, Lang-9, Math-34, Math-42, Mockito-2, Mockito-9, Time-1, Time-5
- **Caught by none (14):** Chart-13, Cli-7, Closure-169, Closure-45, Closure-58, Codec-1, Codec-5, Compress-5, JacksonDatabind-8, JacksonXml-1, Lang-13, Lang-4, Math-12, Math-2
- **Only Our framework (9):** Cli-17, Cli-38, Collections-1, Compress-12, Csv-1, Gson-6, JacksonDatabind-24, Math-34, Mockito-9
- **Only EvoSuite (3):** JxPath-3, Math-42, Time-5
- **Only Randoop (3):** Chart-12, Jsoup-18, Jsoup-7
- **Only TOGA (0):** -
- **Only AsserT5 (0):** -
- **Only A3Test (0):** -
- **Only CodeT5 (0):** -
- **Only CAT-LM (0):** -

## The 40 bugs compared

Chart-10, Chart-12, Chart-13, Cli-7, Cli-17, Cli-38, Closure-45, Closure-58, Closure-169, Codec-1, Codec-5, Collections-1, Compress-5, Compress-12, Csv-1, Csv-4, Gson-2, Gson-6, JacksonCore-2, JacksonCore-8, JacksonDatabind-8, JacksonDatabind-24, JacksonXml-1, Jsoup-7, Jsoup-18, JxPath-1, JxPath-3, Lang-4, Lang-9, Lang-13, Lang-19, Lang-23, Math-2, Math-12, Math-34, Math-42, Mockito-2, Mockito-9, Time-1, Time-5
