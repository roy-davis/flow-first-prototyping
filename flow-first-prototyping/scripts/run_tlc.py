#!/usr/bin/env python3
"""Model-check the proto.verify TLA+ model with TLC, one property per run.

Usage:
    python3 run_tlc.py docs/ux-ui [--jar PATH] [--model NAME ...]

Reads docs/ux-ui/verification/verify.json (format in the proto.verify section
of references/templates/screens-ui.md). For each model it checks every
invariant and action property separately, so one failure does not hide the
others, then checks deadlock freedom and that every modelled page-chart state
is reachable. Each failure prints a short counterexample trace: the action
taken and the variables it changed.

Before running TLC it checks coverage: every state alias in
statecharts/pages/*.md must be listed in `reachable.values` (modelled) or in
`out_of_scope` (with a reason). A state in neither is a coverage gap.

The jar comes from --jar or the TLA2TOOLS environment variable. Get it from
https://github.com/tlaplus/tlaplus/releases (needs Java 11+).

Exit status: 0 when every non-baseline model passes, 1 on any failure or
coverage gap, 2 when the setup is wrong.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

STATE_ID = re.compile(r"^PG\d+_[A-Z]+$")


def fail_setup(msg):
    print(f"SETUP: {msg}", file=sys.stderr)
    sys.exit(2)


def chart_aliases(root):
    aliases = {}
    for f in sorted((root / "statecharts" / "pages").glob("pg*.md")):
        for alias in re.findall(r'^\s*state "[^"]+" as (\w+)', f.read_text(), re.M):
            if STATE_ID.match(alias):  # skip Exit_PGnn pseudo-states
                aliases[alias] = f.name
    return aliases


def tlc(jar, vdir, model, cfg_text, extra=()):
    work = Path(tempfile.mkdtemp(prefix="tlc-"))
    for f in vdir.glob("*.tla"):
        shutil.copy(f, work)
    (work / f"MC_{model}.cfg").write_text(cfg_text)
    cmd = ["java", "-XX:+UseParallelGC", "-cp", jar, "tlc2.TLC", "-workers", "auto",
           "-metadir", str(work / "states"), "-config", f"MC_{model}.cfg", *extra, f"MC_{model}.tla"]
    res = subprocess.run(cmd, cwd=work, capture_output=True, text=True)
    return res.stdout + res.stderr, work


def base_cfg(constants, check_deadlock=False):
    lines = ["SPECIFICATION Spec"]
    if constants:
        lines.append("CONSTANTS")
        lines += [f"  {k} <- {v}" for k, v in constants.items()]
    if not check_deadlock:
        lines.append("CHECK_DEADLOCK FALSE")
    return "\n".join(lines) + "\n"


def trace(out, shown):
    steps, prev = [], {}
    for block in re.split(r"\n(?=State \d+: )", out):
        head = re.match(r"State (\d+): <?(\w+)", block)
        if not head:
            continue
        vals = dict(re.findall(r"^/\\ (\w+) = (.*)$", block, re.M))
        changed = {k: v for k, v in vals.items() if (not shown or k in shown) and prev.get(k) != v}
        steps.append(f"    {head.group(1):>2}. {head.group(2):<20} " + ", ".join(f"{k}={v}" for k, v in changed.items()))
        prev = vals
    return "\n".join(steps)


def verdict(out):
    if "No error has been found" in out:
        return "PASS"
    m = re.search(r"(Invariant \w+ is violated|Action property \w+ is violated|Temporal properties were violated|Deadlock reached)", out)
    if m:
        return "FAIL — " + m.group(1)
    return "ERROR\n" + out[-2000:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", help="the docs/ux-ui folder")
    ap.add_argument("--jar", default=os.environ.get("TLA2TOOLS"), help="path to tla2tools.jar (or set TLA2TOOLS)")
    ap.add_argument("--model", action="append", help="check only this model (repeatable)")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    vdir = root / "verification"
    cfg_path = vdir / "verify.json"
    if not cfg_path.exists():
        fail_setup(f"{cfg_path} not found")
    cfg = json.loads(cfg_path.read_text())
    models = args.model or cfg.get("models") or []
    if not models:
        fail_setup("verify.json lists no models")
    for m in models:
        if not (vdir / f"MC_{m}.tla").exists():
            fail_setup(f"model file MC_{m}.tla not found in {vdir}")

    reach = cfg.get("reachable", {})
    rvar, rvalues = reach.get("variable"), reach.get("values", [])
    out_of_scope = cfg.get("out_of_scope", {})
    problems = 0

    # Coverage: every chart state is modelled or explicitly out of scope.
    aliases = chart_aliases(root)
    print("=== Coverage ===")
    gaps = [a for a in aliases if a not in rvalues and a not in out_of_scope]
    unknown = [v for v in list(rvalues) + list(out_of_scope) if aliases and v not in aliases]
    blank = [a for a, why in out_of_scope.items() if not str(why).strip()]
    print(f"{len(aliases)} chart states: {len([a for a in aliases if a in rvalues])} modelled, "
          f"{len([a for a in aliases if a in out_of_scope])} out of scope")
    for a in gaps:
        print(f"  GAP      {a} ({aliases[a]}) is neither modelled nor listed in out_of_scope")
    for a in unknown:
        print(f"  UNKNOWN  {a} is not a page-chart state alias")
    for a in blank:
        print(f"  NO REASON  {a} is out of scope with no reason")
    problems += len(gaps) + len(unknown) + len(blank)

    if not args.jar:
        fail_setup("set TLA2TOOLS or pass --jar: download tla2tools.jar from https://github.com/tlaplus/tlaplus/releases")
    if not Path(args.jar).exists():
        fail_setup(f"jar not found: {args.jar}")
    if not shutil.which("java"):
        fail_setup("java not found on PATH (TLC needs Java 11+)")

    constants = cfg.get("constants", {})
    shown = cfg.get("trace", [])
    baseline = cfg.get("baseline")
    for model in models:
        is_base = model == baseline
        print(f"\n=== {model}{' (baseline: failures are the record, not the result)' if is_base else ''} ===")
        checks = [("INVARIANT", p) for p in cfg.get("invariants", [])] + \
                 [("PROPERTY", p) for p in cfg.get("properties", [])]
        for kind, prop in checks:
            out, _ = tlc(args.jar, vdir, model, base_cfg(constants) + f"{kind} {prop}\n")
            v = verdict(out)
            print(f"{prop:<28} {v}")
            if v.startswith("FAIL"):
                print(trace(out, shown))
            if not v.startswith("PASS") and (not is_base or v.startswith("ERROR")):
                problems += 1
        out, work = tlc(args.jar, vdir, model, base_cfg(constants, check_deadlock=True), extra=("-dump", "states"))
        v = verdict(out)
        print(f"{'NoDeadlock':<28} {v}")
        if v.startswith("FAIL"):
            print(trace(out, shown))
        if not v.startswith("PASS") and (not is_base or v.startswith("ERROR")):
            problems += 1
        counts = re.findall(r"(\d+) distinct states found", out)  # last line is the final total
        total = counts[-1] if counts else "?"
        if rvar and rvalues:
            dump = work / "states.dump"
            seen = set(re.findall(rf'{re.escape(rvar)} = "(\w+)"', dump.read_text())) if dump.exists() else set()
            missing = [x for x in rvalues if x not in seen]
            print(f"{'AllStatesReachable':<28} {'PASS' if not missing else 'FAIL — unreachable: ' + ', '.join(missing)}"
                  f"  ({total} distinct states)")
            if missing and not is_base:
                problems += 1

    print(f"\n{'PASS' if not problems else 'FAIL'}: {problems} problem(s)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
