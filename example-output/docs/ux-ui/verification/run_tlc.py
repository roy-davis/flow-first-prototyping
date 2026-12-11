#!/usr/bin/env python3
"""Run TLC on the E-I-E-I-Count model, one property per run.

Usage: TLA2TOOLS=/path/to/tla2tools.jar python3 run_tlc.py [Literal|Fixed ...]

Checks each invariant and action property separately so one failure does not
hide the others, then checks deadlock freedom and that every modelled
page-chart state is reachable. Prints a short counterexample trace for each
failure (actions and the variables that changed).
"""
import os, re, subprocess, sys, tempfile, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
JAR = os.environ.get("TLA2TOOLS")
INVARIANTS = ["TypeOK", "RunningNeverNegative", "SummaryOnlyWhenComplete", "RecountStaysOnOnePen"]
ACTION_PROPS = ["ListFrozenDuringCount", "NoSilentReset", "ResumeRestoresPlace"]
VIEWS = ["PG01_A", "PG01_B", "PG01_C", "PG01_E", "PG02_A", "PG02_B", "PG02_C",
         "PG03_A", "PG03_B", "PG03_C", "PG03_D", "PG04_A"]
SHOWN = ["screen", "view", "status", "pen", "running", "answers", "recounting", "pausedView"]


def tlc(model, cfg_text, extra=()):
    work = Path(tempfile.mkdtemp(prefix="tlc-"))
    for f in HERE.glob("*.tla"):
        shutil.copy(f, work)
    (work / f"MC_{model}.cfg").write_text(cfg_text)
    cmd = ["java", "-XX:+UseParallelGC", "-cp", JAR, "tlc2.TLC", "-workers", "auto",
           "-metadir", str(work / "states"), "-config", f"MC_{model}.cfg", *extra, f"MC_{model}.tla"]
    out = subprocess.run(cmd, cwd=work, capture_output=True, text=True).stdout
    return out, work


def base_cfg(check_deadlock=False):
    lines = ["SPECIFICATION Spec", "CONSTANTS", "  Expected <- ExpectedVal", "  Fixed <- FixedVal"]
    if not check_deadlock:
        lines.append("CHECK_DEADLOCK FALSE")
    return "\n".join(lines) + "\n"


def trace(out):
    states = re.split(r"\n(?=State \d+: )", out)
    steps, prev = [], {}
    for block in states:
        head = re.match(r"State (\d+): <?(\w+)", block)
        if not head:
            continue
        vals = dict(re.findall(r"^/\\ (\w+) = (.*)$", block, re.M))
        changed = {k: v for k, v in vals.items() if k in SHOWN and prev.get(k) != v}
        label = "Initial" if head.group(2) == "Initial" else head.group(2)
        steps.append(f"  {head.group(1):>2}. {label:<18} " + ", ".join(f"{k}={v}" for k, v in changed.items()))
        prev = vals
    return "\n".join(steps)


def verdict(out):
    if "No error has been found" in out:
        return "PASS"
    m = re.search(r"(Invariant \w+ is violated|Action property \w+ is violated|Deadlock reached)", out)
    if m:
        return "FAIL — " + m.group(1)
    return "ERROR\n" + out[-2000:]


def main(models):
    if not JAR:
        sys.exit("Set TLA2TOOLS to the path of tla2tools.jar")
    for model in models:
        print(f"\n=== {model} ===")
        for inv in INVARIANTS:
            out, _ = tlc(model, base_cfg() + f"INVARIANT {inv}\n")
            v = verdict(out)
            print(f"{inv:<26} {v}")
            if v.startswith("FAIL"):
                print(trace(out))
        for prop in ACTION_PROPS:
            out, _ = tlc(model, base_cfg() + f"PROPERTY {prop}\n")
            v = verdict(out)
            print(f"{prop:<26} {v}")
            if v.startswith("FAIL"):
                print(trace(out))
        out, work = tlc(model, base_cfg(check_deadlock=True), extra=("-dump", "states"))
        v = verdict(out)
        print(f"{'NoDeadlock':<26} {v}")
        dumped = (work / "states.dump").read_text() if (work / "states.dump").exists() else ""
        seen = set(re.findall(r'view = "(\w+)"', dumped))
        missing = [x for x in VIEWS if x not in seen]
        n = re.search(r"(\d+) distinct states found", out)
        print(f"{'AllStatesReachable':<26} {'PASS' if not missing else 'FAIL — unreachable: ' + ', '.join(missing)}"
              f"  ({n.group(1) if n else '?'} distinct states)")


if __name__ == "__main__":
    main(sys.argv[1:] or ["Literal", "Fixed"])
