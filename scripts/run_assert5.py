"""Baseline: AsserT5 (AST 2025; Primbs, Fein, Fraser) -- CodeT5-large fine-tuned to write test assertions.

  python3 scripts/run_assert5.py local    bugs/dev40.txt   # everything on this machine (slow on an 8 GB Mac)
or, with the model on Google Colab (free T4 GPU), as done for dev40:
  python3 scripts/run_assert5.py prepare  bugs/dev40.txt   # -> results/assert5/inputs.jsonl (prefixes + token ids)
  colab/assert5_generate.ipynb: upload inputs.jsonl, run all  -> assert5_outputs.jsonl (output token ids)
     (put it at results/assert5/assert5_outputs.jsonl)
  python3 scripts/run_assert5.py evaluate bugs/dev40.txt   # decode on the Mac, then the usual protocol
The Colab notebook runs only the model (same weights, greedy, max 64 new tokens); tokenizing and
decoding stay on the Mac with the same tokenizer as a local run.

Like TOGA, AsserT5 writes only the oracle, not the test inputs. Its own Defects4J study also used
EvoSuite tests with the assertions removed. We use exactly TOGA's inputs, so TOGA vs AsserT5
differs only in the oracle model:
 - the SAME EvoSuite tests as the EvoSuite baseline (results/evosuite/<bug>/evosuite_tests.tar.bz2);
 - the SAME test prefixes and focal methods (scripts/toga_prepare.py: every EvoSuite test is cut
   at each assertion, the focal method is the last called method of the class under test);
 - AsserT5 (scripts/assert5_predict.py) writes one assertion at the end of each prefix.
Declared difference from the AsserT5 paper: there, the placeholder was put where EvoSuite's
assertion FAILED on the buggy version (only bug-revealing tests were used). Here the buggy version
is not looked at, as for every other tool. AsserT5 cannot predict expected exceptions (its own
runner skips them), so for try/fail/catch prefixes it also just writes an assertion.
Then the usual protocol: fix_test_suite.pl (drops tests that fail or do not compile on the fixed
version = false alarms), run_bug_detection.pl on the buggy version, Defects4J coverage + Major.
One test per class (as for TOGA), so one broken test cannot remove the others.
Results: results/assert5/<bug>/report.json (+ assert5_tests.tar.bz2). Finished bugs are skipped.
"""
import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from our_framework import d4j, runner, standard_metrics  # noqa: E402
from our_framework.config import TOOLS_DIR  # noqa: E402
from our_framework.pipeline import RESULTS_DIR  # noqa: E402
from run_toga import TOGA_PY, count_tests, get_prefix, insert_assertion, sh  # noqa: E402

BIN = d4j.D4J_BIN.parent
OUT = RESULTS_DIR / "assert5"
EVO_RT = TOOLS_DIR / "defects4j" / "framework" / "lib" / "test_generation" / "runtime" / "evosuite-standalone-runtime-1.1.0.jar"


def drop_uncompilable(bug, src_dir, log):
    """Remove the AsserT5 test classes that do not compile on the fixed version, before
    fix_test_suite.pl. One test per class, so removing a class = removing that one test, which is
    what fix_test_suite.pl should do. Needed because its rm_broken_tests.pl gives up on some
    broken tests ("Cannot remove uncompilable test method(s)", e.g. Lang-23: an assertion cut at
    64 tokens inside a string) and then keeps the WHOLE suite, which then compiles nowhere.
    Same compiler and classpath as Defects4J's compile.gen.tests (javac 11 default level, JUnit,
    the fixed version's test classpath, EvoSuite runtime). All files at once; repeat until clean."""
    project, bid = bug.rsplit("-", 1)
    b = d4j.Bug(project, int(bid))
    cp = ":".join([runner.project_classpath(b, "f"), str(runner.JUNIT_JAR), str(EVO_RT)])
    tests = {f.resolve() for f in src_dir.rglob("*_A5_*.java")}
    others = [f.resolve() for f in src_dir.rglob("*.java") if f.resolve() not in tests]
    out, dropped = src_dir.parent / "precompile_classes", 0
    for _ in range(50):
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir()
        argfile = src_dir.parent / "precompile_files.txt"
        argfile.write_text("\n".join(f'"{f}"' for f in [*others, *sorted(tests)]))
        proc = subprocess.run([runner.JAVAC, "-nowarn", "-encoding", "UTF-8", "-proc:none", "-Xmaxerrs", "100000",
                               "-cp", cp, "-d", str(out), f"@{argfile}"], capture_output=True, text=True, timeout=1800)
        if proc.returncode == 0:
            break
        raw = proc.stdout + proc.stderr
        bad = {Path(m).resolve() for m in re.findall(r"^(\S+?\.java):\d+: error:", raw, re.M)}
        if not bad & tests:                     # error outside the AsserT5 tests: leave it to Defects4J
            with open(log, "a") as f:
                f.write("precompile: error outside AsserT5 tests\n" + raw[-3000:] + "\n")
            break
        for f in bad & tests:
            f.unlink()
            tests.discard(f)
            dropped += 1
    shutil.rmtree(out, ignore_errors=True)
    with open(log, "a") as f:
        f.write(f"precompile: dropped {dropped} test(s) that do not compile on the fixed version, {len(tests)} left\n")
    return dropped, len(tests)


def write_suite(evo_src, rows, dst_src):
    """One test per class, keeping the EvoSuite file's imports, runner and scaffolding."""
    shutil.copytree(evo_src, dst_src)
    originals = {}
    for f in dst_src.rglob("*_ESTest.java"):
        text = f.read_text(errors="replace")
        pkg = re.search(r"^package\s+([\w.]+);", text, re.M).group(1)
        originals[f"{pkg}.{f.stem}"] = (f, text[:text.find("@Test")])
    n = 0
    for k, r in enumerate(rows):
        if not r.get("prediction"):
            continue
        cls = r["test_name"].split("::")[0]
        if cls not in originals:
            continue
        f, header = originals[cls]
        new_cls = f"{f.stem}_A5_{k}"
        header = re.sub(rf"\bclass\s+{f.stem}\b", f"class {new_cls}", header, count=1)
        test = insert_assertion(r["prefix_test"], r["prediction"].rstrip(";").strip())
        (f.parent / f"{new_cls}.java").write_text(header + test + "\n}\n")
        n += 1
    for f, _ in originals.values():
        f.unlink()                       # EvoSuite's own oracles are not part of AsserT5's suite
    return n


def new_report(bug):
    return {"bug": bug, "setting": "assert5", "detected": False, "llm_calls": {"fresh": 0, "cached": 0},
            "model": "se2p/AsserT5 1/raw (CodeT5-large), greedy",
            "input_tests": "EvoSuite tests of results/evosuite, TOGA's prefixes (scripts/toga_prepare.py)"}


def extract(bug, work, log):
    """EvoSuite tests of this bug -> (evo_src dir, prefix rows) or (None, error)."""
    project, bid = bug.rsplit("-", 1)
    evo_arch = RESULTS_DIR / "evosuite" / bug / "evosuite_tests.tar.bz2"
    if not evo_arch.exists():
        return None, "no EvoSuite tests for this bug (AsserT5 needs test prefixes)"
    evo_src = work / "evo"
    shutil.rmtree(evo_src, ignore_errors=True)
    evo_src.mkdir()
    with tarfile.open(evo_arch) as tar:
        tar.extractall(evo_src, filter="data")
    for junk in evo_src.rglob("._*"):
        junk.unlink()
    return evo_src, None


def make_rows(bug, work, evo_src, log):
    project, bid = bug.rsplit("-", 1)
    b = d4j.Bug(project, int(bid))
    b.checkout("f")
    src_dir = b.workdir("f") / b.export("dir.src.classes")
    sh([TOGA_PY, ROOT / "scripts" / "toga_prepare.py", evo_src, src_dir, project, bid, work], log)
    if not (work / "inputs.csv").exists():
        return None, "could not extract test prefixes (see log)"
    inputs = list(csv.DictReader((work / "inputs.csv").open()))
    meta = list(csv.DictReader((work / "meta.csv").open()))
    rows = []
    for inp, m in zip(inputs, meta):
        prefix_test = "@Test(timeout = 4000)\n" + get_prefix(inp["test_prefix"])
        rows.append({"test_name": m["test_name"], "prefix_test": prefix_test,
                     "test_method": prefix_test + "\n}", "focal_method": inp["focal_method"]})
    return (rows, None) if rows else (None, "no test prefixes")


def start(bug):
    work = TOOLS_DIR / "assert5_out" / bug
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    return work, work / "log.txt", time.time()


def one(bug):
    """Local mode: prefixes, model and evaluation all on this machine."""
    report = new_report(bug)
    work, log, t = start(bug)
    evo_src, err = extract(bug, work, log)
    rows = None
    if not err:
        rows, err = make_rows(bug, work, evo_src, log)
    if err:
        report["error"] = err
        return finish(report, work, log, t)
    with open(work / "a5_in.jsonl", "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in rows)
    t_gen = time.time()
    sh([TOGA_PY, ROOT / "scripts" / "assert5_predict.py", work / "a5_in.jsonl", work / "a5_out.jsonl"], log)
    report["gen_seconds"] = round(time.time() - t_gen, 1)
    if not (work / "a5_out.jsonl").exists():
        report["error"] = "AsserT5 produced no predictions (see log)"
        return finish(report, work, log, t)
    rows = [json.loads(line) for line in open(work / "a5_out.jsonl")]
    return evaluate_rows(bug, report, work, log, t, evo_src, rows)


def evaluate_rows(bug, report, work, log, t, evo_src, rows):
    project, bid = bug.rsplit("-", 1)
    report["oracles"] = {"prefixes": len(rows), "with_focal_method": sum(bool(r["focal_method"]) for r in rows),
                         "predicted": sum(bool(r.get("prediction")) for r in rows)}
    suite = work / "suite"
    suite.mkdir()
    n_written = write_suite(evo_src, rows, work / "a5_src")
    OUT.joinpath(bug).mkdir(parents=True, exist_ok=True)
    if not n_written:
        report["error"] = "no AsserT5 test written"
        return finish(report, work, log, t)
    dropped, left = drop_uncompilable(bug, work / "a5_src", log)
    if not left:
        report["tests"] = {"written": n_written, "precompile_dropped": dropped, "kept_on_fixed": 0,
                           "false_alarms_removed": n_written}
        report["error"] = "no AsserT5 test compiles on the fixed version"
        return finish(report, work, log, t)
    arch = suite / f"{project}-{bid}f-assert5.1.tar.bz2"
    with tarfile.open(arch, "w:bz2") as tar:
        for p in (work / "a5_src").iterdir():
            tar.add(p, arcname=p.name)
    shutil.copy(arch, OUT / bug / "assert5_tests.tar.bz2")
    rc = sh([BIN.parent / "util" / "fix_test_suite.pl", "-p", project, "-d", suite, "-v", f"{bid}f"],
            log, timeout=3600)
    if rc == -1:
        report["error"] = "fix_test_suite.pl timed out"
        return finish(report, work, log, t)
    kept, flaky_asserts = count_tests(arch) if arch.exists() else (0, 0)
    report["tests"] = {"written": n_written, "precompile_dropped": dropped, "kept_on_fixed": kept,
                       "false_alarms_removed": n_written - kept, "assertions_commented_out": flaky_asserts}
    if "Cannot remove" in log.read_text(errors="replace"):
        report["error"] = "fix_test_suite.pl could not remove a broken test (kept count not reliable)"
        return finish(report, work, log, t)
    if arch.exists():
        shutil.copy(arch, OUT / bug / "assert5_tests_kept.tar.bz2")
    if not kept:
        report["error"] = "no AsserT5 test survived on the fixed version"
        return finish(report, work, log, t)
    sh([BIN / "run_bug_detection.pl", "-p", project, "-d", suite, "-o", work / "detect"], log)
    det = work / "detect" / "bug_detection"
    if det.exists():
        rows_d = list(csv.DictReader(det.open()))
        report["detection_rows"] = rows_d
        report["detected"] = any((r.get("num_trigger") or "0").isdigit() and int(r["num_trigger"]) > 0
                                 for r in rows_d)
    else:
        report["error"] = "bug detection did not run (see log)"
    report["standard_metrics"] = standard_metrics.measure_archive(project, suite, work / "std")
    return finish(report, work, log, t)


def prepare(bugs):
    """Prefixes + token ids for every bug -> results/assert5/inputs.jsonl (for the Colab notebook)."""
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = TOOLS_DIR / "assert5_out" / "_prepare"
    tmp.mkdir(parents=True, exist_ok=True)
    raw = tmp / "raw.jsonl"
    with open(raw, "w") as f:
        for bug in bugs:
            work, log, t = start(bug)
            evo_src, err = extract(bug, work, log)
            rows = None
            if not err:
                rows, err = make_rows(bug, work, evo_src, log)
            if err:
                f.write(json.dumps({"bug": bug, "error": err}) + "\n")
            else:
                for i, r in enumerate(rows):
                    f.write(json.dumps({"bug": bug, "idx": i, **r}) + "\n")
            shutil.rmtree(work, ignore_errors=True)
            print(f"{bug}: {len(rows) if rows else 0} prefixes" + (f"  [{err}]" if err else ""), flush=True)
    sh([TOGA_PY, ROOT / "scripts" / "assert5_predict.py", "encode", raw, OUT / "inputs.jsonl"], tmp / "log.txt")
    rows = [json.loads(line) for line in open(OUT / "inputs.jsonl")]
    print(f"{sum('idx' in r for r in rows)} prefixes, {sum(bool(r.get('input_ids')) for r in rows)} encoded "
          f"-> {OUT / 'inputs.jsonl'}")


def evaluate(bugs, out_file):
    tmp = TOOLS_DIR / "assert5_out" / "_decode"
    tmp.mkdir(parents=True, exist_ok=True)
    sh([TOGA_PY, ROOT / "scripts" / "assert5_predict.py", "decode", out_file, tmp / "decoded.jsonl"],
       tmp / "log.txt")
    preds = {(r["bug"], r["idx"]): r for r in map(json.loads, open(tmp / "decoded.jsonl")) if "idx" in r}
    inputs = [json.loads(line) for line in open(OUT / "inputs.jsonl")]
    todo = [b for b in bugs if not (OUT / b / "report.json").exists()]
    print(f"{len(bugs)} bugs, {len(todo)} to go  [assert5, Colab predictions]", flush=True)
    for bug in todo:
        report = new_report(bug)
        report["model"] += ", Colab T4"
        work, log, t = start(bug)
        mine = [r for r in inputs if r["bug"] == bug]
        if len(mine) == 1 and "error" in mine[0]:
            report["error"] = mine[0]["error"]
            r = finish(report, work, log, t)
        else:
            missing = [r for r in mine if (bug, r["idx"]) not in preds]
            if missing:
                print(f"{bug}: {len(missing)} prefixes have no prediction in {out_file}, skipped", flush=True)
                shutil.rmtree(work, ignore_errors=True)
                continue
            rows = [{**r, "prediction": preds[(bug, r["idx"])]["prediction"]} for r in mine]
            report["gen_seconds"] = round(sum(preds[(bug, r["idx"])].get("gen_seconds", 0) for r in mine), 1)
            with open(work / "a5_out.jsonl", "w") as f:
                f.writelines(json.dumps({k: v for k, v in x.items() if k != "input_ids"}) + "\n" for x in rows)
            evo_src, err = extract(bug, work, log)
            if err:
                report["error"] = err
                r = finish(report, work, log, t)
            else:
                r = evaluate_rows(bug, report, work, log, t, evo_src, rows)
        print(f"{bug}: {'DETECTED' if r['detected'] else 'missed'} ({r['seconds']}s) {r.get('tests', '')}"
              + (f"  [{r['error']}]" if "error" in r else ""), flush=True)


def finish(report, work, log, t):
    report["seconds"] = round(time.time() - t, 1)
    report["classes"] = [{"status": "ok" if "error" not in report else "error", "detected": report["detected"]}]
    out = OUT / report["bug"]
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=2))
    if log.exists():
        shutil.copy(log, out / "log.txt")
    if (work / "a5_out.jsonl").exists():
        shutil.copy(work / "a5_out.jsonl", out / "predictions.jsonl")
    shutil.rmtree(work, ignore_errors=True)
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["local", "prepare", "evaluate"])
    ap.add_argument("bug_file")
    ap.add_argument("--outputs", default=str(OUT / "assert5_outputs.jsonl"), help="file downloaded from Colab")
    args = ap.parse_args()
    bugs = Path(args.bug_file).read_text().split()
    if args.step == "prepare":
        prepare(bugs)
    elif args.step == "evaluate":
        evaluate(bugs, args.outputs)
    else:
        todo = [b for b in bugs if not (OUT / b / "report.json").exists()]
        print(f"{len(bugs)} bugs, {len(todo)} to go  [assert5]", flush=True)
        for b in todo:
            r = one(b)
            print(f"{b}: {'DETECTED' if r['detected'] else 'missed'} ({r['seconds']}s) {r.get('tests', '')}"
                  + (f"  [{r['error']}]" if "error" in r else ""), flush=True)
