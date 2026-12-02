# Project Journal: what we did, what went wrong, what to try next

This file keeps track of **everything**. If our results turn out weak, this is where we look for **why** and **what to try next**.
Update it after every run.

---

## 1. Summary so far (17 Nov 2026)

- **Built:** a multi-agent framework that writes JUnit tests for Defects4J bugs. It has 8 agents: Context, Planner, Tester, Fixer, 3-AI panel, Curator, Mutant agent, Killer. Everything runs on free AI models.
- **Fresh start, 16 Nov:** old results were zipped (`old_results_backup.zip`), the junk was cleaned up, and the 40-bug development set was made.
- **Current result (all 40 dev bugs, 17 Nov):** ours **20/40 (50%)**, EvoSuite 13/40 (32%). Together 23/40 (58%).
- **Target to beat:** AdverTest's published **66.6%** and HITS's **61.4%**.

---

## 1b. Fairness rules (must follow)

- **The AI never sees the buggy code, the fix, or the developers' bug-revealing tests** in standard mode. It sees only the fixed code. The buggy vs. fixed comparison is used only to choose *which method* to test, as AdverTest and HITS do; say this in the thesis.
- **The 40 bugs in bugs/dev40.txt are the DEVELOPMENT set.** We studied their bugs, fixes and developer tests to find weaknesses, so they **can't** be used for the final claims.
- **Improvements must be general rules** (e.g. "always try extreme values"), never rules written for one specific bug.
- **Final results come from unseen bugs:** the 198-bug main set minus the 40 development bugs (158 bugs). EvoSuite, AdverTest and single-shot run on the same unseen bugs.

## 2. Timeline

| Date | What happened |
|---|---|
| early Nov | Plan written (plan.md, phases.md). Defects4J v3, Java 11, JaCoCo, PIT, EvoSuite installed. |
| ~10 Nov | First pilot on 50 bugs (Chart, Lang, Math): ours 31/50, single-shot 24/50, EvoSuite 20/50. These runs mixed several Gemini models. |
| ~10–15 Nov | Tried more free models: Mistral (no free API), Kaggle (needs phone verification), Groq (works, small limits). Settled on one main model, **gemini-3.5-flash-lite**, for fairness. |
| 15–16 Nov | Big study started (198 bugs and all settings). We found broken EvoSuite and PIT results and stopped it. |
| 16 Nov | Fixed 6 problems (section 3), did a fresh start, and started the 40-bug run. The quota ran out after 29 bugs. |
| 17 Nov | EvoSuite finished all 40 (13/40). Our last 12 bugs ran after the 13:30 IST quota reset: 4/12 detected. Math-12 failed once on a network drop and was re-run (missed). Final 20/40. About 110 Gemini calls used for these 12 bugs. 40-bug comparison made. |

---

## 3. Problems found and fixed

| # | Problem | Cause | Fix | File |
|---|---|---|---|---|
| 1 | EvoSuite failed on every bug in ~9 s and **overwrote good results** | Helper processes left behind after a crash blocked EvoSuite's connection | Clear leftover processes; a crash means "retry later"; never overwrite a good result | scripts/run_evosuite.py |
| 2 | EvoSuite failed again at night | Its two processes talk over the Wi-Fi address, which breaks when Wi-Fi sleeps | Force them to talk inside the Mac (127.0.0.1) | scripts/run_evosuite.py |
| 3 | PIT failed on all Cli bugs and some Closure bugs | The projects' old JUnit (3.8, or an old 4.x) came before JUnit 4.12 on the classpath | Put JUnit 4.12 first and drop JUnit 3 | our_framework/pit.py |
| 4 | Cli-7 skipped ("no method") | The fix changed only a **field** | Test the methods that use the changed field | our_framework/context.py |
| 5 | Math-12 skipped | The fix changed only the **class header** (`implements Serializable`) | Test the public methods, plus a note about what the header promises | our_framework/context.py |
| 6 | Closure-169 crashed | The fix **adds a whole new class**, which doesn't exist in the buggy version | Skip that class with a clear reason | our_framework/context.py |
| 7 | Tests never reached the buggy method (Cli-38: 0% coverage) | The AI was told about surviving mutants, but **not which lines no test runs** | **Coverage feedback:** each challenge round shows the uncovered lines. Cli-38 is now detected. | our_framework/pipeline.py, coverage.py |
| 8 | Major mutation looked "missing" for tiny classes | A 3-line class has nothing to mutate | Recorded as "0 mutants" | our_framework/standard_metrics.py |
| 8b | Buggy-method coverage was blank for constructors (Chart-12) | JaCoCo gives a constructor's first line as a field-initializer line, outside the constructor | Count focal coverage line by line inside the method range. Older reports with constructors can be re-measured from the saved tests. | our_framework/coverage.py |
| 10 | All tests of Chart-13 thrown away | The clean-up gave up when compile errors sat in a helper class, not directly in a test method | Remove wrong `@Override` labels automatically; when an error sits inside a test, delete the enclosing test, not the innermost method | our_framework/pipeline.py |
| 9 | Earlier: running EvoSuite at the same time as our framework crashed it (8 GB RAM) | Not enough memory | Run them one after the other, never together | scripts |

---

## 4. What is still missing (to do)

> **Scope decision (2 Dec 2026), paper 1:** compare our framework with **Randoop, EvoSuite, CodeT5, TOGA, A3Test, CAT-LM, AsserT5**, and **not EditAS** (checked 2 Dec, skipped: its paper never used Defects4J or bug detection — "we do not use compilability and bug detection as metrics" — and the retrieval step is not in its repo; code + 218 MB models + data are public on GitHub swf-cqu/EditAS / Google Drive if ever needed). **No** AdverTest, single-shot or other agentic tools in paper 1; they go in the next paper. The AdverTest / single-shot items below are therefore parked. **Bugs:** paper 1 uses only the 40 bugs of `bugs/dev40.txt` (user's decision, 2 Dec); the 158-unseen-bug run is not planned for paper 1. These 40 were used to find weaknesses and improve the framework, so the paper must say so (threat to validity), or add a small held-out check.

### Paper 1 (updated 2 Dec 2026)
- [x] Our framework on the 40 bugs: 20/40.
- [x] Baselines on the 40 bugs: EvoSuite 13, Randoop 8, TOGA 5, AsserT5 2, A3Test 0, CodeT5 0, CAT-LM 0 (all complete; A3Test's 3 bugs redone with the compile filter on 2 Dec).
- [x] EditAS checked: skipped (see the scope note above).
- [x] EvoSuite extras (PIT, buggy-method coverage, tests, assertions): `results/evosuite_extras.log`.
- [x] 8-tool comparison + graphs: `comparison/result/our-framework_vs_..._cat-lm_40bugs_2026-12-02`.
- [x] Statistics: McNemar (detection), Wilcoxon + A12 (mutation, coverage), Holm-corrected, in the same folder.
- [x] **Decided not to re-measure** the 11 bugs where Defects4J's coverage/Major step failed for at least one tool (5 of them ours: Jsoup-7, Jsoup-18, Lang-13, Mockito-2, Closure-169). Coverage and mutation are compared on the 29 bugs measured for all tools; detection on all 40. Say this in the paper.
- [ ] Write the paper: results section (table, graphs, statistics), declared adaptations per tool, threats to validity (40 dev bugs used during development; EvoSuite difference not significant, McNemar p=0.09; one AI model; measurement gaps), update intro numbers.
- [ ] Optional, decide early (days of Gemini quota): ablations on the 40 (no-context, no-planner, no-fix, no-mutation); repeated runs (2 more) for stability.
- [ ] Optional, no AI: test smells (tsDetect) and readability; Randoop extras (PIT, buggy-method coverage).

### Parked for paper 2
- AdverTest on the 40 bugs (set up 17 Nov, 3 bugs run before a fix; driver `scripts/run_advertest.py`, own Defects4J copy `defects4j-advertest`; its own verdict counts "doesn't compile on buggy" as detected, so we also apply the standard rule).
- Single-shot AI baseline; realistic mode (with/without panel); other agentic tools.
- The 158 unseen bugs (`bugs/main.txt` minus dev40) and GrowingBugs (contamination check).
- Similarity to developers' tests (memorisation), hand check of surviving mutants, HumanEvalJava (CANDOR's dataset).

### Housekeeping
- [x] 2 Dec: deleted the 8.8 GB AsserT5 pickled checkpoint (`mtech-tools/assert5/ckpt/model-best-1-raw.pt`); the 3.1 GB safetensors copy stays and is what the code uses; Colab downloads its own copy from Hugging Face (`se2p/AsserT5`, `1/raw/model-best.pt`).

---

## 5. If results are not good enough: ideas to improve

Ranked by **expected gain per effort**. Each idea comes with how we would test it.

| # | Idea | Why it might help | Source | How to test |
|---|---|---|---|---|
| 1 | **Missed-bug analysis first** | Find **why** each bug was missed before changing anything | — | For each missed bug, record: was the buggy method reached? was the buggy line run? did the assertion check the right thing? did the tests compile on the buggy version? |
| 2 | **Panel discussion instead of majority vote** | CANDOR showed that discussion beats voting for oracle correctness | CANDOR | Realistic mode, panel vote vs. discussion |
| 3 | **Mutants based on real bug patterns** | Fake bugs that look like real ones (off-by-one, missing null check, wrong boundary) train the tests better | Synthetic Bug Feedback (2607.11573) | full vs. full + pattern mutants |
| 4 | **Specification-first prompting in realistic mode** | Stops the AI from copying the bug | Misguidance paper (2607.22883) | Realistic mode: code shown vs. AI-written spec shown |
| 5 | **More challenge rounds, or more mutants on missed bugs** | Some bugs need one more push | AdverTest | mutation_rounds 2 → 4 on the missed bugs only |
| 6 | **Several attempts (sampling)** | Different tries find different bugs | pass@k idea | Run 3 times and count "detected in any run" |
| 7 | **Better context for deep code** | Bugs inside long call chains need more information | CAT, TestAgent | Add caller and callee snippets to the context sheet |
| 8 | **Combine with EvoSuite (hybrid)** | They catch different bugs (pilot: together 70%) | Hybrid SBST+LLM papers | Union of both suites |
| 9 | **Boundary and exception focus in the Planner** | Many Defects4J bugs are edge cases | Defects4J bug studies | Force at least N edge and exception scenarios |
| 10 | **Stronger model only for hard bugs** | flash-lite is small; a stronger free model may help on the misses | — | Re-run missed bugs with a stronger model and report it **separately** (fairness) |

---

## 6. Observations (things we noticed)

- **EvoSuite covers more code (91% vs. 70% lines) but catches fewer bugs.** Coverage alone doesn't find bugs; good assertions do.
- **Coverage feedback works:** Cli-38 went from missed (0% coverage) to detected.
- **The free quota is the real speed limit** (about 29 bugs per day), not the Mac.
- **Realistic mode is much harder:** the AI copies the bug, and all 3 AIs can agree on a wrong answer (Lang-1).
- **Missed with 100% coverage: "hidden-condition" bugs** (checked 17 Nov). The tests ran the buggy code but never used the special input that makes the bug appear.
  - **Lang-4:** the bug only shows when the input is a `StringBuilder` or `StringBuffer`, not a `String`. Our 18 tests used only Strings, with 100% line and branch coverage.
  - **Codec-1:** the bug only shows under a Turkish `Locale` (`toLowerCase()` without a locale). None of our 69 tests changed the Locale.
  - **Math-2:** integer overflow only with very large numbers (the developers' test uses 42 million × 50). Our biggest input was 10000.
  - **Codec-5:** the NullPointerException only happens when `decode` is used **through `Base64InputStream`**, which empties the buffer first. Our 18 tests called `decode()` directly.
  - **JxPath-3:** complex setup. The bug needs a badly implemented `AbstractFactory` plugged in with `setFactory()`. Our tests never set a factory, so only 64% of the buggy method's lines were reached.
  - **Chart-12:** weak check (oracle). The constructor doesn't register the plot as a dataset listener. Our 23 tests checked `getDataset()` (the same in both versions) but never `hasListener`. A missing side effect, not a wrong return value.
  - **Time-5:** special input type. The bug needs a `PeriodType` without years, e.g. `PeriodType.months()`. Our 13 tests used only `standard()`, `yearMonthDayTime()` and `time()`, with 100% coverage.
  - **Chart-13:** our tool's fault. All 11 tests were thrown away because 2 wrong `@Override` labels in a helper class never compiled, and the clean-up only looked at the innermost method. Fixed (problem 10 in section 3): 10 of 11 tests are now kept. They still don't catch the bug; the 11th test described exactly the bug's situation but had a wrong expected value.
  - **Fix ideas:**
    - (e) The context should show how other code and tests create helper objects (factories, mocks, custom subclasses), and the Tester may write small fake helper classes.
    - (f) The Tester must also check side effects: listeners or events registered, state of other objects, exceptions.
    - (c) The Planner must always include extreme values: Integer.MAX_VALUE, numbers whose product overflows, empty input, very long input.
    - (d) The context should also show **who calls the method**, e.g. Base64InputStream (CAT's call-chain idea), so the tests cover real usage paths.
    - (a) The Planner must plan for other input types (CharSequence: String, StringBuilder, StringBuffer) and for environment settings (Locale, TimeZone, charset).
    - (b) Add fake-bug rules such as "remove `Locale.ENGLISH`", "remove `.toString()`" and "swap equals/==" (bug-pattern mutants, idea 3 in section 5).
- **Some bugs can't be detected by design.** If the fix adds a whole new class, tests for it can't compile on the buggy code.

---

## 6b. Comparisons (graphs)

**Rule:** every comparison and every graph is made by `comparison/comparison.py`, and each run writes a **new folder** `comparison/result/<a>_vs_<b>_<N>bugs_<date>/`. A new set of frameworks, bug count or date gives a new folder.

`python3 comparison/comparison.py <framework> <framework> ... [--bugs bugs/dev40.txt]` (names = results folders: full, evosuite, advertest, single-shot, no-context, ...). It makes 11 graphs:
1. bugs detected;
2. key measures;
3. overlap;
4. per project;
5. per bug;
6. time and cost;
7. the AI's first answer;
8. the **fix loop** (every saved AI answer replayed on the fixed version, cached in `results/<fw>/attempt_quality.csv`, no AI);
9. **mutant challenge rounds** (AdverTest Fig. 2 style);
10. **coverage vs detection**;
11. **per-bug paired scores** (two frameworks only).

It also writes summary.md and per_bug.csv.

**17 Nov, our framework vs EvoSuite, 28 bugs** (`our-framework_vs_evosuite_28bugs_2026-11-17`):
- **Detected:** ours 16/28 (57%), EvoSuite 12/28 (43%).
- **Fix loop:** passing tests go from 63% (1st answer) to 82%, then 90%, then 96% after 3 fixes. Compiles: 78% → 100%.
- **Mutant challenge:** rule-mutant score goes from 65% at the start to 81% after round 1 and 82% after round 2. Buggy-method coverage goes from 88% to 94% to 96%.
- **Per bug, Major mutation:** ours higher on 19 of 22 bugs, EvoSuite higher on 2.
- **Coverage is not detection:** ours missed 4 bugs at 100% buggy-method coverage; EvoSuite missed 8.

**17 Nov, our framework vs EvoSuite, all 40 bugs** (`our-framework_vs_evosuite_40bugs_2026-11-17`):
- **Detected:** ours 20/40 (50%), EvoSuite 13/40 (32%). Only ours 10, only EvoSuite 3, both 10, neither 17.
- **Fix loop (49 test classes):** passing 53% → 72% → 79% → 84%; compiles 69% → 94%.
- **Mutant challenge:** rule-mutant score 67% → 80% → 81%; buggy-method coverage 84% → 90% → 91%.
- **Per bug, Major mutation:** ours higher on 21 of 26 bugs, EvoSuite higher on 2.
- **Coverage is not detection:** ours missed 6 bugs at 100% buggy-method coverage (Cli-7, Jsoup-18, Lang-4, Math-2, Math-12, Time-5); EvoSuite missed 9.
- **Observation:** the last 12 bugs (Jsoup, Closure, Jackson) were much harder (4/12). Closure-169 used 50 AI calls and still missed. Jsoup-18 finished in 41 s with 3 calls: check why the mutant step was so short.

**AdverTest run started 17 Nov 14:36 IST** (`results/advertest_run.log`).
- Lang-4: 26 AI calls and about 25 minutes (mostly mutant runs). Missed; AdverTest's own verdict also says missed. Class line coverage 100%, Major 71%.
- **Scoring bugs found and fixed (our driver, not AdverTest):**
  1. `fix_test_suite.pl` is in `framework/util`, not `bin`.
  2. The Defects4J scripts break on paths with spaces, so scoring now runs in `mtech-tools/advertest_out/`.
  3. AdverTest uses `package gentest.org...`, so the tests are repacked by their package line.
- **To do after the run:** `python3 scripts/run_advertest.py bugs/dev40.txt --rescore`. Bugs finished by the process started at 15:05 still used the old scoring; re-scoring uses the saved tests and makes no AI calls.
- **17 Nov, 17:40 IST:** Lang-9 detected (96 calls, 53 min). Lang-13 had used 172+ calls: Gemini's ``` code fences cause a compile-fix loop (196 "illegal character '`'" errors). The user chose to let it run until today's quota is used up, then add a fence-stripping step to our Gemini wrapper (AdverTest logic unchanged; a declared adaptation) and re-run every AdverTest bug so all are treated the same. Today's free quota is clearly above 220 calls (about 430 used so far).
- **17 Nov, 20:00 IST:** stopped by the user's choice. Lang-19 had used 29 calls; its partial result was deleted. Done today (before the fence fix): Lang-4 missed (26 calls), Lang-9 detected (96), Lang-13 missed (172). **Next (18 Nov, after 13:30 IST):** add fence stripping to `run_one.py`'s CountingGemini, delete `results/advertest/*`, re-run `scripts/run_advertest.py bugs/dev40.txt`. Keep today's three bugs' call counts as the "before the fix" numbers.
- **Why so many calls:** AdverTest repairs one test method per call, does 5 improve rounds with up to 3 retries each, and Gemini's ``` code fences cause extra compile errors.

**18 Nov, our framework vs EvoSuite vs AdverTest, 3 bugs** (`our-framework_vs_evosuite_vs_advertest_3bugs_2026-11-18`; Lang-4, Lang-9, Lang-13; AdverTest run before the fence fix):
- **Detected:** 1/3 each (all three catch Lang-9 only).
- **Major mutation (2 bugs):** ours 76%, EvoSuite 66%, AdverTest 77%. **PIT, class:** 42% / 74% / 61%. **PIT, buggy method (2 bugs):** 87% / 83% / 87%.
- **Cost:** AI calls per bug 9 / 0 / 98; seconds per bug 120 / 108 / 2847. AdverTest tests per bug: 51.
- AdverTest extras measured by the new `scripts/advertest_extras.py` (same method as evosuite_extras.py; on the tests Defects4J kept; macOS `._*` files removed). Lang-4's AdverTest time was corrected to about 1600 s from its Demonstration.log (the saved 7.4 s was only re-scoring).
- Too few bugs to draw conclusions; this mainly checks that the 3-way pipeline works.

## 6d. Non-LLM and ML baselines (setup, 19 Nov 2026)

The supervisor asked for comparisons with non-LLM and ML-based tools. Chosen: **Randoop (2007), EvoSuite (2011), CodeT5 (2021, A3Test's trained baseline), TOGA (2022), A3Test (2023)**. Candidates still open: AsserT5 (2025, newest), CAT-LM (2023, needs Colab). Left out with reasons: TeCo (test completion, a different task, no trained model), EditAS (same job as TOGA and AsserT5), AthenaTest (model never released; A3Test beats it). **Rule from the user: set up everything, but ask before running anything on bugs.**

| Tool | Script | Setup |
|---|---|---|
| Randoop 4.3.4 | `scripts/run_randoop.py` | Built into Defects4J; same 120 s budget as EvoSuite, seed 1. One trial on Lang-9 (detected, 83% line, Major 78%). |
| TOGA | `scripts/run_toga.py` + `scripts/toga_prepare.py` | Code in `mtech-tools/toga`, models from Zenodo 6210589 (unpacked), own venv (`toga/.venv`: torch, transformers 4.39, javalang, pandas<2.2). Uses the SAME EvoSuite tests as the EvoSuite baseline, splits them at each assertion, and TOGA predicts one oracle per prefix. One test per class (as in TOGA's own evaluation). Checked end to end on a toy example. |
| A3Test | `scripts/run_mltests.py --tool a3test` + `scripts/ml_testgen.py` | PLBART model from huggingface.co/SaranyaAakas/A3Test; tokenizer saved locally. Input = Methods2Test `src_fm_fc_ms_ff` for the SAME focal methods as our framework; greedy decoding; A3Test's post-processing rules. Model load-checked. |
| CodeT5 | `scripts/run_mltests.py --tool codet5` | CodeT5-small trained by the A3Test authors (same Hugging Face repo). Model load-checked. |

**Declared adaptations:** one generated test per class (so one compile error does not remove the others); `throws Exception` added to A3Test/CodeT5 tests when missing; JUnit + Hamcrest CoreMatchers imports added (the models write `assertThat(x, is(..))`). For every tool, `fix_test_suite.pl` removes tests that fail or do not compile on the fixed version (counted as false alarms), then `run_bug_detection.pl` + Defects4J coverage + Major.
**Setup problems fixed:** an expired Hugging Face login on this Mac (now `HF_HUB_DISABLE_IMPLICIT_TOKEN`, offline mode, local tokenizers); a partial CodeT5 download (resumed); new pandas breaking TOGA (pinned <2.2); TOGA's scripts call plain `python` (venv put first on PATH); TOGA needs `roberta-base` and `microsoft/codebert-base` cached.

**Randoop dev40 run (19–20 Nov 2026, about 3 h, 0 AI calls): 8/40 detected.**

- **Detected:** Lang-9, Csv-4, Gson-2, Chart-10, Chart-12, JacksonCore-2, Jsoup-7, Jsoup-18.
- **Tools at a glance:** our framework detects 20/40, EvoSuite 13/40, Randoop 8/40.
- **Caught by Randoop only (not by EvoSuite and not by ours):** Chart-12, Jsoup-7, Jsoup-18.
- **No test suite** from Randoop: Math-34, Closure-45, Closure-169, Mockito-2, Mockito-9. These count as missed.
- **Math-42:** ran out of Java memory on the first try. Rerun with `--retry-oom --xmx 3g` (script `scripts/run_randoop_then_oom_retry.sh`); no memory error the second time, but still missed. The first try's folder is kept in `mtech-tools/randoop_out/Math-42-oom-first-try`.
- **Not done yet:** focal-class JaCoCo coverage and PIT for Randoop, which need a `randoop_extras` script like `evosuite_extras`.

**TOGA dev40 run (started 20 Nov 2026).** Fixes made along the way:

- **Test counting (restarted twice).** `fix_test_suite.pl` does not delete a failing test. It replaces it with an empty dummy test marked `// Defects4J: flaky method`, and comments out a single failing assertion as `// Defects4J: flaky assertion`.
  - Kept tests now = `@Test` lines minus the dummies. Commented-out assertions are counted separately.
  - The fixed suite is saved as `toga_tests_kept.tar.bz2`.
  - The same fix is in `run_mltests.py`.
  - Detection results were not affected.
  - The earlier tries are kept in `mtech-tools/toga_out/*_try_*`.
- **TOGA crash on Cli-17.** That bug's tests have no assertion candidates, and TOGA's assertion step crashed on the empty input (`ValueError: zero-size array`).
  - Patched `toga.py` to skip the assertion model when there are no candidates, so no assertions are predicted, the same result TOGA would give.
  - Also guarded the debug print in `model/{assertions,exceptions}/utils.py`.
  - The originals are kept as `*.orig`. This is a declared fix; the model itself is unchanged.
  - Cli-17 is redone after the run by `scripts/run_toga_then_redo_cli17.sh`.
- **Cli-7:** no EvoSuite tests exist for it, so TOGA has nothing to work with and it counts as missed.
- **Codec-5 mutation took over 1 hour (20 Nov).**
  - Major's `run_mutation.pl` ran over its 1-hour limit, and the time-out crashed the whole run. It also left the ant/java processes running.
  - `standard_metrics._run` now runs each script in its own process group, kills the whole group after the 1-hour limit, and records `"timed_out": [...]`, so that measurement is simply missing.
  - EvoSuite's Codec-5 measurements are also empty.
  - The TOGA run was restarted with 28 bugs to go, Cli-17 included.

**TOGA dev40 result (finished 21 Nov 2026, 23:5x IST): 5/40 detected** — Lang-19, Csv-4, JxPath-1, Time-1, JacksonCore-8.
- All 5 are also detected by EvoSuite (13/40). TOGA reuses EvoSuite's test prefixes and replaces its oracles, so on dev40 it only lost bugs (EvoSuite caught 8 that TOGA missed); it caught none that EvoSuite missed.
- No usable tests (3): Cli-7 (no EvoSuite tests); JacksonDatabind-24 (1 prefix, 0 with a focal method) and Mockito-9 (0 prefixes) — TOGA's own code crashes on empty input (`ZeroDivisionError`, no `exception_preds.csv`). Counted as missed; TOGA's real limitation, not patched.
- Mutation timed out (1 h) on Codec-5 and Closure-169, so those mutation scores are missing.
- Times unreliable (laptop slept): Codec-5, Csv-1, Csv-4, Gson-2, Gson-6, JxPath-1 — do not use them in time comparisons.
- Many tests removed as false alarms on the fixed version (e.g. JacksonCore-2: 650 of 2078; Closure-169: 222 of 787).
- dev40 so far: our framework 20, EvoSuite 13, Randoop 8, TOGA 5.

**A3Test dev40 run (started 22 Nov 2026, ~00:00 IST).**
- Lang-9: the model wrote junk (`Assert.assertEquals( ( ( ( ...`) for the long private `init`, so no test. Model limitation, counted as missed.
- **Math-12 hung ~2 h (awake time; the laptop also slept most of the night).** The model wrote `void test BitsStreamGenerator()` (space in the name). That can never compile, and Defects4J's `rm_broken_tests.pl` cannot match it, so `fix_test_suite.pl` looped forever.
  - A second broken test (`i *= *= *=`) looped the same way. Cause: the models write each test on ONE line, and `rm_broken_tests.pl` cannot cut a broken one-line method out.
  - Fix in `run_mltests.py`: each test is its own class, so each one is compiled alone first (javac 11, the fixed version's `cp.test`, same as our framework). Tests that do not compile are dropped and counted as removed on the fixed version (`precompile_dropped`) — exactly what `fix_test_suite.pl` would do if it could.
  - `sh()` now runs each command in its own process group and kills the whole tree on time-out; `fix_test_suite.pl` has a 1 h limit (recorded as an error if hit).
  - Math-12 after the fix: 5 of 5 tests do not compile, missed (15.7 s).
- **Harness bug found (22 Nov):** `run_mltests.py` split `classes.modified` on `;`, but Defects4J prints one class per line. 5 bugs with several modified classes (Codec-1, JxPath-1, Time-1, JacksonCore-2, Closure-169) got no input ("no focal method"). Fixed (split on `;` or newline) and those 5 redone; first tries kept in `mtech-tools/a3test_out/_split_bug_first_try`. CodeT5 uses the same script, so it is fixed too. Same bug fixed in `advertest_extras.py`; it did not affect AdverTest so far (only Lang-4/9/13 run, one class each).

**A3Test dev40 result (finished 22 Nov 2026, 16:44 IST): 0/40 detected.**
- 81 focal methods → 68 tests after A3Test's post-processing → **6 compile and pass on the fixed version** (Lang-4, Lang-13, Math-2, Chart-13); all 6 also pass on the buggy version.
- 58 tests do not compile alone (checked by hand on a sample: invented fields like `this.parser`, AssertJ/Mockito style calls the project lacks, `'foo'` char literals); 4 more removed by `fix_test_suite.pl`. 3 bugs: the model wrote junk with no `void` method (e.g. Lang-9 `Assert.assertEquals( ( ( ( ...`).
- Matches the A3Test paper's setting: trained on single methods (Methods2Test), it has no project context, so project-level tests mostly do not compile.
- dev40 so far: our framework 20, EvoSuite 13, Randoop 8, TOGA 5, A3Test 0.

**CodeT5 dev40 result (finished 22 Nov 2026, same script and fixes as A3Test): 0/40 detected.**
- 81 focal methods → 59 tests after post-processing → **3 compile and pass on the fixed version** (Lang-23, Cli-7, JacksonCore-2); all 3 also pass on the buggy version.
- 54 do not compile alone, 2 more removed by `fix_test_suite.pl`; 9 bugs: no usable test method in the model output.
- dev40: our framework 20, EvoSuite 13, Randoop 8, TOGA 5, A3Test 0, CodeT5 0.

**AsserT5 setup (24 Nov 2026; not run on bugs yet).** AsserT5 (Primbs, Fein, Fraser, AST 2025, arXiv 2502.02708) = CodeT5-large fine-tuned to write ONE assertion for a test with a masked assertion. Their own Defects4J study found 33 of 138 bugs (raw model) with developer tests.
- Files: replication package zenodo 14703162 (`tools.zip`, `models.zip`) in `mtech-tools/assert5`; checkpoint `1/raw/model-best.pt` from huggingface `se2p/AsserT5` (8.85 GB, includes optimizer state), converted once to `assert5-1-raw.safetensors` (3.1 GB, weights only). Checked: converted and original give identical outputs on toy tests.
- Variant `1/raw`: at most 1 assertion per training test (we add exactly one), raw tokens (found the most D4J bugs in their paper: 33 vs 20 for abstract).
- Input format copied from their source (`AssertionExtractor/.../AsserT5Subcommand.java`): `TEST_METHOD: <test tokens> <ASSERTION> ; } FOCAL_METHOD: <focal method tokens>`, Java tokens joined by spaces. Their preprocessing `.jar` was not run (blocked as untrusted downloaded code); re-implemented with javalang's tokenizer (same tokens). Decoding as their `server.py`: 386 input tokens, 64 new tokens, greedy (1 beam).
- `scripts/assert5_predict.py` (model, TOGA's venv) + `scripts/run_assert5.py` (harness). Uses **exactly TOGA's inputs** (same EvoSuite tests, same prefixes and focal methods from `toga_prepare.py`), so TOGA vs AsserT5 differs only in the oracle model. One test per class, then the usual protocol.
- **Declared difference from the paper:** they put the mask where EvoSuite's assertion failed on the BUGGY version (only bug-revealing tests). We do not look at the buggy version, as for every tool. AsserT5 cannot predict expected exceptions (their runner skips such tests); here it writes an assertion for those prefixes too.
- About 1.5 s per prefix on CPU; JacksonCore-2 (about 2000 prefixes) will take about 1 h.
- 26 Nov: the dev40 run started on the Mac but took **about 37 s per prefix** (8 GB RAM full, 11 GB swap in use, CPU 11% busy), so ~50 h for 4,916 prefixes. Stopped after 2 predictions (nothing kept). **Moved the model to Colab (T4), as for CAT-LM**: `run_assert5.py prepare` (prefixes + token ids, Mac) → `colab/assert5_generate.ipynb` (model only: greedy, 64 new tokens, batches of 32 with attention mask) → `run_assert5.py evaluate` (decode with the same tokenizer on the Mac, then the usual protocol). The notebook downloads the authors' checkpoint from Hugging Face and reads the weights with `scripts/pt_weights.py` (replaces the old transformers classes with plain stand-ins), so no 3 GB upload; checked on the Mac: all 510 tensors identical to the verified safetensors copy. `run_assert5.py local` keeps the all-on-Mac path. `prepare` gave 4,917 prefixes in 38 bugs (Cli-7: no EvoSuite tests; JacksonDatabind-24: no prefixes), 546 cut at 386 tokens. Check of the Colab path on the Mac (CPU): 4 prefixes (one cut at 386, batched with padding) through stub loader + batched generate + Mac decode gave exactly the same assertions as the verified local path.
- 26 Nov, evaluation, first try stopped after 6 bugs: on Lang-23 one assertion was cut at 64 tokens inside a string (`new Format ( "XXXX…`, unclosed string literal). `fix_test_suite.pl` → `rm_broken_tests.pl` failed ("Could not extract method body", "Cannot remove uncompilable test method(s)") and then **kept the whole suite unchanged**: report said 30/30 kept, but the suite compiled nowhere → detection "Broken". **Fix:** `drop_uncompilable` in `run_assert5.py` compiles all AsserT5 test classes at once (javac 11, fixed version's test classpath, JUnit, EvoSuite runtime = Defects4J's compile.gen.tests), removes the classes with errors, repeats until clean (one test per class, so = what fix_test_suite should do; counted as false alarms, `precompile_dropped`). Also a guard: if the log still says "Cannot remove", the bug is reported as an error, not as kept tests. Lang-23 after the fix: 30 written, 10 dropped, 11 kept, detection Pass (not caught), line coverage 57%. Full run restarted (the 5 other first-try bugs redone with the filter).
- **Same failure found in A3Test's Lang-4, Lang-13, Math-2** (`Cannot remove` in their logs): they ran before the A3Test precompile filter was added (it came after Math-12). Their numbers need a rerun with the filter. No other tool's logs have it.
- **A3Test rerun done (2 Dec 2026)** for Lang-4, Lang-13, Math-2 with the compile filter (+ new guard in `run_mltests.py`: a "Cannot remove" in the log is reported as an error, never as kept tests). The model wrote exactly the same 5 tests as before (greedy; only timing differs). **None of the 5 compiles**, so all are dropped; before, `fix_test_suite.pl` had given up and they were wrongly counted as kept. A3Test stays **0/40**, but its kept tests go from **6/68 to 1/68** (only Chart-13). Old results kept in `mtech-tools/a3test_out/_before_precompile_filter/`. Now no tool's log has "Cannot remove".
- 26–27 Nov: full evaluation done for 37 bugs, **2 detected so far (Csv-4, JxPath-1)**. Still to redo (stopped on 27 Nov 00:15, user away): **Codec-5** (its first result ran across a laptop sleep, 10,490 s, so not trusted), **Cli-7** and **JacksonDatabind-24** (only the error text: the encode step had written `tokenize: 'test_method'` over "no EvoSuite tests" / "no test prefixes"; fixed in `assert5_predict.encode` and `inputs.jsonl`). To finish: `printf "Codec-5\nCli-7\nJacksonDatabind-24\n" > /tmp/redo.txt && python3 scripts/run_assert5.py evaluate /tmp/redo.txt` (finished bugs are skipped anyway, so `evaluate bugs/dev40.txt` also works). Codec-5's mutation step alone takes 10+ min.

**AsserT5 result (dev40, finished 2 Dec 2026): 2/40 detected (Csv-4, JxPath-1)**, both also found by TOGA (TOGA 5/40; AsserT5 missed TOGA's Lang-19, Time-1, JacksonCore-8). Colab GPU 8 min for 4,917 prefixes; Mac evaluation ~10 h in total (Closure-169 68 min, Codec-5 34 min).
- 4,917 tests written → 981 dropped by the compile filter → **1,905 kept** on the fixed version (39%).
- No test survived for Lang-19, Gson-6, Chart-10. Cli-7: no EvoSuite tests; JacksonDatabind-24: no prefixes.
- "Broken" detection for Cli-17 and Closure-169, the same as TOGA (and EvoSuite) on those bugs; no "Cannot remove" left in any AsserT5 log.
- Mean line coverage 43% (34 bugs with a number), mean Major mutation score 0.73 (32 bugs).
- Codec-5 redone on 2 Dec (2,021 s, no sleep): 12 kept, missed, line 47%, mutation 0.47; same test counts as the first try.

**CAT-LM setup (24 Nov 2026; not run yet).** CAT-LM (Rao et al., ASE 2023, arXiv 2310.01602): 2.7B GPT-NeoX pretrained on aligned code + test files (`nikitharao/catlm`, 7.8 GB fp16). Too big for this Mac (8 GB RAM), so **generation runs on Google Colab (free T4 GPU)** and everything else on the Mac.
- `scripts/run_catlm.py prepare bugs/dev40.txt` → `results/catlm/prompts.jsonl` (49 prompts: one per modified class; Closure-169 `EquivalenceMethod` skipped, not in the buggy version).
- `colab/catlm_generate.ipynb` (user runs it: upload prompts, run all, download `generations.jsonl`; resumable).
- `scripts/run_catlm.py evaluate bugs/dev40.txt` → per-bug reports, usual protocol.
- Prompt = training layout, the paper's "first test" setting: class file (fixed version) + `<|codetestpair|>` + a test-file start (package, JUnit 4 + the class's imports, `public class XTest {`, `@Test public void test`). If the file is over the 8192-token window: class head + fields + the focal methods (same focal methods as our framework / A3Test); if still too long, the last 7680 tokens. No developer tests shown.
- Settings from the paper + authors' `main_sample.py`: 10 samples per prompt, temperature 0.2, top_k 50, top_p 0.95, max 512 new tokens, trailing `</s>` removed, fixed seed per prompt. Each sample cut at the end of its first method (generation stops there too, only to save time).
- Each distinct test in its own class; tests that do not compile alone dropped up front (as A3Test/CodeT5), then `fix_test_suite.pl`, bug detection, coverage + Major.
- The authors' 32 GB artifact zip was not downloaded; their GitHub has only the sampling example.
- 25 Nov: first Colab try failed at install: pinned `transformers==4.44.2` needs an old `tokenizers` with no ready wheel for Colab's Python, so pip tried to build it from source and failed. Fix: no pin, use Colab's own transformers (GPT-NeoX + the slow sentencepiece tokenizer work there). Model settings unchanged.
- 25 Nov, second try: Colab has Python 3.13 + transformers 5, where the model card's `T5Tokenizer` wrapper does not load (`add_special_tokens conflicts with the method`). Fix: use CAT-LM's `spiece.model` directly with the `sentencepiece` library. Checked on the Mac against the original slow tokenizer (transformers 4.39): same token ids on all 98 prompts (minus its trailing `</s>`, which we removed anyway). Generated text is decoded together with the last 32 prompt tokens so the spacing right after `public void test` is exact (the slow tokenizer would have dropped a leading space). Stops at `<|endoftext|>` (id 1), padding id 2.
- 25 Nov, third try: "Torch not compiled with CUDA enabled" = the Colab session had no GPU (re-uploaded notebook opened on CPU). Notebook now asks for a T4 in its settings and stops in the first cell with a clear message if no GPU. Also `use_safetensors=False` so Colab does not download the 7.8 GB weights a second time.

**CAT-LM result (dev40, 26 Nov 2026): 0/40 detected.** Colab generation 98 min (49 prompts: 33 full, 16 short, none truncated). Evaluation on the Mac (`results/catlm_run.log`) took about 25 min.
- 490 samples → 257 never closed a method within 512 tokens → 233 closed → 184 distinct.
- 130 of 184 did not compile (invented APIs, e.g. `FastDateParser.getInstance(Locale)`, `StringBuilderWriter`; checked by hand), 39 compiled but failed on the fixed version (e.g. `assertThat(clone, is(not(map)))` and `is(map)` in one test), **15 kept** in 7 bugs (Cli-17, Codec-5, JxPath-3, Time-1, Time-5, Mockito-2, Mockito-9). None fails on the buggy version.
- 6 bugs had no closed sample at all (Csv-1, Gson-2, Compress-5, JacksonCore-8, Jsoup-7, Closure-58: 10/10 unclosed).
- Cli-17 coverage/mutation = None, as for every other tool on Cli-17 (Defects4J side, not CAT-LM).
- Same picture as A3Test (1/68 kept after the 2 Dec fix; 6/68 before) and CodeT5 (3/59 kept): small models trained on file pairs write plausible Java but rarely code that compiles against a real project's API.
  - Restarted on 22 Nov ~13:00 IST with 34 bugs to go (the 6 finished bugs are unaffected).

**2 Dec 2026, paper-1 comparison: our framework vs the 7 baselines, 40 bugs** (`comparison/result/our-framework_vs_evosuite_vs_randoop_vs_toga_vs_assert5_vs_a3test_vs_codet5_vs_cat-lm_40bugs_2026-12-02`):
- **Bugs detected:** ours 20 (50%), EvoSuite 13 (32%), Randoop 8 (20%), TOGA 5 (12%), AsserT5 2 (5%), A3Test / CodeT5 / CAT-LM 0. Caught by at least one tool: 26/40; by none: 14. **Only ours: 9** (Cli-17, Cli-38, Collections-1, Compress-12, Csv-1, Gson-6, JacksonDatabind-24, Math-34, Mockito-9); only EvoSuite 3 (JxPath-3, Math-42, Time-5); only Randoop 3 (Chart-12, Jsoup-7, Jsoup-18); TOGA/AsserT5 found nothing the others missed.
- **Major mutation (29 bugs):** ours 72%, Randoop 73%, AsserT5 65%, EvoSuite 63%, TOGA 46%, CAT-LM 14%, CodeT5 5%, A3Test 3%. **Line coverage, whole class (29 bugs):** EvoSuite 70%, TOGA 62%, Randoop 41%, ours 40%, AsserT5 32%, CAT-LM 2%, CodeT5/A3Test 0%. Ours targets the changed methods, so lower whole-class coverage but the most bugs caught.
- **Rule added to comparison.py:** a tool that ended a bug with no usable test gets 0 for coverage and Major mutation on that bug (its suite covers and kills nothing); otherwise CodeT5/CAT-LM/A3Test would be compared on 1–7 bugs only. Measures missing for other reasons stay missing, and that bug leaves that measure for every tool (11 bugs out for mutation and line coverage). These gaps are Defects4J measurement failures, not tool results: ours on Jsoup-7, Jsoup-18, Lang-13, Mockito-2, Closure-169 (Major's compile.gen.tests failed); EvoSuite on Codec-1, Codec-5, Collections-1; TOGA/AsserT5 mutation on JacksonCore-2; everyone on Cli-17; Chart-10 has 0 mutants. **Could be re-measured later** to get closer to 40 bugs.
- `summarize.py`: baselines' kept-test count now read from `tests.kept_on_fixed`; Randoop reports no count, shown as "-". Graph 04 is a project × tool grid when more than 3 tools; long subtitles wrap.
- Time per bug: TOGA's 3,169 s average is mostly Codec-5 (32,000 s in Major).
- **Statistics (added 2 Dec, in the same folder: summary.md + statistics.csv).** Ours vs each tool, paired per bug, Holm-corrected over 7 comparisons. Detection: exact McNemar; mutation/coverage: exact Wilcoxon signed-rank + Vargha-Delaney A12. Plain-Python code in comparison.py, checked equal to scipy 1.17 (300 random cases without ties, 100 with ties by full enumeration, all McNemar cases 0–14).
  - **Bugs detected:** significant vs Randoop (p=0.015), TOGA, AsserT5, A3Test, CodeT5, CAT-LM. **Not significant vs EvoSuite (10 only-ours vs 3 only-EvoSuite, p=0.092)** — 40 bugs give little power; must be stated honestly.
  - **Major mutation:** significant vs TOGA (A12 0.76, large) and the three trained-model tools; vs EvoSuite medium effect (A12 0.70) but p=0.074 after Holm; vs Randoop and AsserT5 no difference.
  - **Coverage (whole class):** EvoSuite and TOGA significantly HIGHER than ours (A12 0.24–0.30, large/medium); no difference vs Randoop/AsserT5. Supports "coverage is not detection".

## 6c. GitHub

Public repository: https://github.com/BitanuCS/test-case-generation-mtech-research (first push on 17 Nov 2026). Not uploaded: `.env` (API keys), `cache/`, `Research/` PDFs, `old_results_backup.zip` and logs (see `.gitignore`). To update it: `git add -A && git commit -m "..." && git push`.

## 7. How to resume

```bash
scripts/run_dev40.sh                                  # our framework + EvoSuite on the 40 bugs (skips finished)
python3 scripts/run_evosuite.py bugs/dev40.txt        # EvoSuite only
python3 scripts/summarize.py bugs/dev40.txt           # tables
tail -20 results/dev40.log                            # progress
```
