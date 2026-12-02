import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

ROOT = Path(__file__).resolve().parents[2]
RESOURCES = ROOT / "test" / "resources"


def normalize_lines(content):
    lines = [line.rstrip() for line in content.splitlines()]
    while lines and not lines[-1]:
        lines.pop()
    return lines


def run_stage(stage, command, timeout):
    result = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0:
        raise RuntimeError(f"{stage} exited with {result.returncode}\n{result.stderr.strip()}")


def run_case(case, artifacts, args):
    ir = artifacts / f"{case.stem}.ll"
    executable = artifacts / case.stem
    run_stage("Compiler", [args.compiler, case, "-emit-llvm", ir],
              args.compile_timeout)
    if args.opt:
        run_stage("LLVM verifier", [args.opt, "-passes=verify", "-disable-output", ir], 20)
    run_stage("Clang", [args.clang, ir, RESOURCES / "sylib.c",
                        "-Wno-override-module", "-o", executable], 20)

    input_file = case.with_suffix(".in")
    inputs = input_file.read_text() if input_file.exists() else ""
    result = subprocess.run([executable], input=inputs, capture_output=True,
                            text=True, timeout=60)
    if result.returncode < 0:
        raise RuntimeError(f"Program terminated by signal {-result.returncode}\n"
                           f"{result.stderr.strip()}")
    output = result.stdout
    if output and not output.endswith("\n"):
        output += "\n"
    actual = normalize_lines(output + str(result.returncode))
    expected = normalize_lines(case.with_suffix(".out").read_text())
    if actual != expected:
        raise RuntimeError(f"expected {expected!r}, got {actual!r}")


def run_suite(cases, artifacts, args):
    color = args.color == "always" or (
        args.color == "auto" and sys.stdout.isatty() and not os.environ.get("NO_COLOR")
    )

    def report(label, message, ansi_code):
        if color:
            label = f"\033[{ansi_code}m{label}\033[0m"
        print(f"{label} {message}", flush=True)

    suite_start = perf_counter()
    failures = []
    report("[==========]", f"Running {len(cases)} LLVM IR test(s)", 32)
    for case in cases:
        name = Path(case.parent.name) / case.name
        report("[ RUN      ]", name, 32)
        case_start = perf_counter()
        try:
            run_case(case, artifacts, args)
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
            elapsed = (perf_counter() - case_start) * 1000
            failures.append(name)
            report("[  FAILED  ]", f"{name} ({elapsed:.0f} ms)", 31)
            for line in str(exc).splitlines():
                print(f"             {line}", flush=True)
        else:
            elapsed = (perf_counter() - case_start) * 1000
            report("[       OK ]", f"{name} ({elapsed:.0f} ms)", 32)

    elapsed = (perf_counter() - suite_start) * 1000
    print()
    report("[==========]", f"Ran {len(cases)} LLVM IR test(s) ({elapsed:.0f} ms total)", 32)
    report("[  PASSED  ]", f"{len(cases) - len(failures)}/{len(cases)} test(s)", 32)
    if failures:
        report("[  FAILED  ]", f"{len(failures)}/{len(cases)} test(s)", 31)
        for name in failures:
            report("[  FAILED  ]", name, 31)
    return 1 if failures else 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--compiler", type=Path, default=ROOT / "build" / "compiler")
    parser.add_argument("--clang", default=shutil.which("clang-14") or "clang")
    parser.add_argument("--opt", default=shutil.which("opt-14") or shutil.which("opt"))
    parser.add_argument("--test-dir", type=Path)
    parser.add_argument("--color", choices=("auto", "always", "never"), default="auto",
                        help="colorize status labels (default: auto on terminals without NO_COLOR)")
    parser.add_argument("--compile-timeout", type=int, default=180, metavar="SECONDS",
                        help="time limit per compiler invocation (default: %(default)s seconds)")
    args = parser.parse_args()
    if args.compile_timeout <= 0:
        parser.error("--compile-timeout must be positive")
    args.compiler = args.compiler.resolve()

    if not args.compiler.is_file():
        print(f"compiler not found: {args.compiler}", file=sys.stderr)
        return 1
    test_dir = args.test_dir or RESOURCES / "functional"
    cases = sorted(test_dir.glob("*.sy"))
    if not cases:
        print("no test cases found", file=sys.stderr)
        return 1

    with TemporaryDirectory(prefix="sysy-functional-") as temp:
        return run_suite(cases, Path(temp), args)


if __name__ == "__main__":
    sys.exit(main())
