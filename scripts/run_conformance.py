#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Run the TGS conformance cases against a Glot implementation.

  python3 scripts/run_conformance.py --validate           # check the case files only (CI)
  python3 scripts/run_conformance.py --glot path/to/glot  # run every case with that command

Each case folder holds case.json (format: conformance/README.md) and its files. The runner
drives the `glot` command line (`run`, `backtest`, `check`); another implementation can be
tested by putting a wrapper with the same arguments first. Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "conformance"
KINDS = {"run": ("program", "data", "expected"), "backtest": ("program", "data", "expected"),
         "check": ("program",)}


def load_cases(only: str | None) -> list[tuple[Path, dict]]:
    out = []
    for f in sorted(CASES.rglob("case.json")):
        case = json.loads(f.read_text(encoding="utf-8"))
        if only and only not in case["id"]:
            continue
        out.append((f.parent, case))
    return out


def validate(folder: Path, case: dict) -> list[str]:
    problems = []
    for key in ("id", "standard", "kind", "why"):
        if key not in case:
            problems.append(f"missing `{key}`")
    kind = case.get("kind")
    if kind not in KINDS:
        return problems + [f"unknown kind {kind!r}"]
    for key in KINDS[kind]:
        if key == "expected" and case.get("expectFailure"):
            continue
        if key not in case:
            problems.append(f"missing `{key}`")
        elif not (folder / case[key]).is_file():
            problems.append(f"{case[key]} does not exist")
    for sym, f in case.get("others", {}).items():
        if not (folder / f).is_file():
            problems.append(f"others: {f} ({sym}) does not exist")
    problems += option_problems(folder, case)
    expected_id = f"{folder.parent.name}/{folder.name}"
    if case.get("id") != expected_id:
        problems.append(f"id should be {expected_id!r}")
    return problems


def same_cell(want: str, got: str, tol: float) -> bool:
    if want == got:
        return True
    try:
        a, b = float(want), float(got)
    except ValueError:
        return False
    return abs(a - b) <= tol * max(1.0, abs(a))


def compare_csv(expected: str, actual: str, tol: float) -> list[str]:
    want = list(csv.reader(io.StringIO(expected)))
    got = list(csv.reader(io.StringIO(actual)))
    if want[:1] != got[:1]:
        return [f"header differs: want {want[:1]}, got {got[:1]}"]
    if len(want) != len(got):
        return [f"{len(got) - 1} rows, want {len(want) - 1}"]
    diffs = []
    for r, (w, g) in enumerate(zip(want[1:], got[1:]), 1):
        for c, (a, b) in enumerate(zip(w, g)):
            if not same_cell(a, b, tol):
                diffs.append(f"row {r} column {want[0][c]}: want {a!r}, got {b!r}")
    return diffs[:10]


def dig(doc, path: str):
    for key in path.split("."):
        doc = doc[int(key)] if isinstance(doc, list) else doc[key]
    return doc


def with_args(folder: Path, case: dict) -> list[str]:
    """`--with SYMBOL=FILE.csv` for each entry of `others`."""
    args = []
    for sym, f in case.get("others", {}).items():
        args += ["--with", f"{sym}={folder / f}"]
    return args


# Backtest `options` that set the run's symbol rules or inputs: option name -> command line flag.
# Values are passed as written; the ones in FILE_OPTIONS name a file in the case folder.
SYMBOL_OPTIONS = {
    "capital": "--capital", "point": "--point", "qtyStep": "--qty-step", "minQty": "--min-qty",
    "maxQty": "--max-qty", "maxQtyTotal": "--max-qty-total", "stopsLevel": "--stops-level",
    "freezeLevel": "--freeze-level", "pip": "--pip", "tradeMode": "--trade-mode",
    "currencies": "--currencies", "news": "--news", "ticks": "--ticks",
    "spread": "--spread", "slippage": "--slippage", "commissionPct": "--commission-pct",
}
FILE_OPTIONS = {"news", "ticks"}


def option_args(folder: Path, opts: dict) -> list[str]:
    args = []
    for key, flag in SYMBOL_OPTIONS.items():
        if key in opts:
            value = str(folder / opts[key]) if key in FILE_OPTIONS else str(opts[key])
            args += [flag, value]
    return args


def option_problems(folder: Path, case: dict) -> list[str]:
    opts = case.get("options", {})
    problems = [f"options: {opts[k]} ({k}) does not exist" for k in FILE_OPTIONS
                if k in opts and not (folder / opts[k]).is_file()]
    known = set(SYMBOL_OPTIONS) | {"costs", "inSamplePct", "marketplace"}
    problems += [f"options: unknown key {k!r}" for k in opts if k not in known]
    return problems


def expect_outcome(case: dict, p: subprocess.CompletedProcess) -> list[str]:
    """`expectFailure`, `expectCode` and `expectLocation` against a finished command."""
    out = p.stdout + p.stderr
    problems = []
    if case.get("expectFailure") and p.returncode == 0:
        problems.append(f"{case['kind']} passed, a failure was expected")
    if case.get("expectCode") and case["expectCode"] not in out:
        problems.append(f"no {case['expectCode']} in: {out.strip()[:200]}")
    if case.get("expectLocation") and f":{case['expectLocation']}:" not in out:
        problems.append(f"no error at {case['expectLocation']} in: {out.strip()[:200]}")
    return problems


def run_case(glot: str, folder: Path, case: dict) -> list[str]:
    prog = str(folder / case["program"])
    opts = case.get("options", {})
    if case["kind"] == "check":
        args = [glot, "check", prog] + (["--marketplace"] if opts.get("marketplace") else [])
        p = subprocess.run(args, capture_output=True, text=True)
        problems = expect_outcome(case, p)
        if not case.get("expectFailure") and p.returncode:
            problems.append(f"check failed: {(p.stdout + p.stderr).strip()[:200]}")
        return problems
    data = str(folder / case["data"])
    if case["kind"] == "run":
        args = [glot, "run", prog, "--data", data] + with_args(folder, case)
    else:
        args = [glot, "backtest", prog, "--data", data, "--at", "0"] + with_args(folder, case)
        if opts.get("costs") == "none":
            args.append("--no-costs")
        if "inSamplePct" in opts:
            args += ["--in-sample", str(opts["inSamplePct"])]
        args += option_args(folder, opts)
    p = subprocess.run(args, capture_output=True, text=True)
    if case.get("expectFailure"):
        return expect_outcome(case, p)
    if p.returncode:
        return [f"{case['kind']} failed: {p.stderr.strip()[:200]}"]
    expected = (folder / case["expected"]).read_text(encoding="utf-8")
    if case["kind"] == "run":
        return compare_csv(expected, p.stdout, case.get("tolerance", 1e-9))
    report = json.loads(p.stdout)
    problems = []
    for path, want in json.loads(expected).items():
        try:
            got = dig(report, path)
        except (KeyError, TypeError, IndexError, ValueError):
            problems.append(f"{path}: missing")
            continue
        if got != want:
            problems.append(f"{path}: want {want!r}, got {got!r}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--glot", default=os.environ.get("GLOT_BIN"))
    ap.add_argument("--validate", action="store_true", help="check case files only")
    ap.add_argument("--only", help="run cases whose id contains this text")
    a = ap.parse_args()
    if not a.validate and not a.glot:
        ap.error("give --glot PATH (or GLOT_BIN), or --validate")
    failed = 0
    cases = load_cases(a.only)
    for folder, case in cases:
        problems = validate(folder, case)
        if not problems and not a.validate:
            problems = run_case(a.glot, folder, case)
        if problems:
            failed += 1
            print(f"FAIL {case.get('id', folder)}")
            for p in problems:
                print(f"  {p}")
    print(f"conformance: {len(cases) - failed} of {len(cases)} cases pass"
          + (" (case files only)" if a.validate else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
