# eval-harness-lite

Dataset-driven local LLM evaluation CLI for OpenAI-compatible servers with exact, regex and rubric-style checks.

![CI](https://github.com/piolpro/eval-harness-lite/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

`eval-harness-lite` runs small JSONL evaluation suites against local OpenAI-compatible servers or offline response files. It favors transparent, deterministic checks over opaque judge-only scores.

## Features

- JSONL datasets with exact, contains, regex and any_of checks
- OpenAI-compatible non-streaming evaluation runner
- Per-case failure details and aggregate pass rates
- Regression comparison for two result files
- Zero runtime dependencies

## Install

```bash
pip install .
```

For development, clone the repository and run it directly:

```bash
python -m pip install -e .
```

## Quick start

```bash
eval-harness-lite run cases.jsonl --base-url http://127.0.0.1:8080/v1 --model local --output results.json
eval-harness-lite compare baseline.json results.json
```

For CI, use `compare baseline.json results.json --fail-on-regression` to exit 1 if any baseline case regresses or disappears. Comparisons list added and missing cases; a new failing case is not a regression against the baseline.

## Test

```bash
python -m unittest discover -s tests -v
```

The core library uses only the Python standard library unless explicitly documented otherwise.

## License

MIT. See [LICENSE](LICENSE).
