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
