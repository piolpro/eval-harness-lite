import argparse
import json
import sys
from .core import compare_reports, load_jsonl, run_cases


def main(argv=None):
    parser = argparse.ArgumentParser(prog="eval-harness-lite")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("cases")
    run.add_argument("--base-url")
    run.add_argument("--model")
    run.add_argument("--output")
    compare = sub.add_parser("compare")
    compare.add_argument("before")
    compare.add_argument("after")
    compare.add_argument("--fail-on-regression", action="store_true", help="Exit 1 for regressions or missing baseline cases")
    args = parser.parse_args(argv)
    if args.command == "run":
        report = run_cases(load_jsonl(args.cases), args.base_url, args.model)
        text = json.dumps(report, indent=2)
        if args.output:
            open(args.output, "w", encoding="utf-8").write(text + "\n")
        print(text)
        return 0 if report["failed"] == 0 else 1
    before = json.load(open(args.before, encoding="utf-8"))
    after = json.load(open(args.after, encoding="utf-8"))
    report = compare_reports(before, after)
    print(json.dumps(report, indent=2))
    return int(args.fail_on_regression and bool(report["regressions"] or report["missing_cases"]))

if __name__ == "__main__":
    sys.exit(main())
