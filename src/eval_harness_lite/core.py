import json
import re
import time
import urllib.request


def load_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError("{}:{} invalid JSON: {}".format(path, number, exc))
    return rows


def check_response(case, response):
    expected = case.get("expected", "")
    if "exact" in case:
        expected = case["exact"]
    checks = []
    if expected != "" or "exact" in case:
        checks.append(("exact", response.strip() == str(expected).strip()))
    if "contains" in case:
        needles = case["contains"]
        if isinstance(needles, str):
            needles = [needles]
        checks.append(("contains", all(str(x) in response for x in needles)))
    if "any_of" in case:
        choices = case["any_of"]
        if isinstance(choices, str):
            choices = [choices]
        checks.append(("any_of", any(str(x) in response for x in choices)))
    if "regex" in case:
        checks.append(("regex", re.search(case["regex"], response, re.S) is not None))
    if not checks:
        raise ValueError("case {!r} has no supported check".format(case.get("id")))
    passed = all(ok for _, ok in checks)
    return {"passed": passed, "checks": [{"type": kind, "passed": ok} for kind, ok in checks]}


def chat_completion(base_url, model, prompt, timeout=120, max_tokens=512):
    payload = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0, "max_tokens": max_tokens, "stream": False}).encode("utf-8")
    request = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.loads(response.read().decode("utf-8"))
    return data["choices"][0]["message"].get("content", "")


def run_cases(cases, base_url=None, model=None, timeout=120):
    results = []
    started = time.time()
    for index, case in enumerate(cases):
        response = case.get("response")
        if response is None:
            if not base_url or not model:
                raise ValueError("cases need response fields unless base_url and model are supplied")
            response = chat_completion(base_url, model, case.get("prompt", ""), timeout)
        outcome = check_response(case, response)
        results.append({"id": case.get("id", str(index)), "prompt": case.get("prompt", ""), "response": response, "passed": outcome["passed"], "checks": outcome["checks"]})
    passed = sum(1 for x in results if x["passed"])
    return {"total": len(results), "passed": passed, "failed": len(results) - passed, "pass_rate": passed / len(results) if results else 0.0, "elapsed_seconds": time.time() - started, "results": results}


def compare_reports(before, after):
    before_ids = {x["id"]: x for x in before.get("results", [])}
    after_ids = {x["id"]: x for x in after.get("results", [])}
    regressions = sorted(k for k in before_ids.keys() & after_ids.keys() if before_ids[k]["passed"] and not after_ids[k]["passed"])
    fixes = sorted(k for k in before_ids.keys() & after_ids.keys() if not before_ids[k]["passed"] and after_ids[k]["passed"])
    return {"before_pass_rate": before.get("pass_rate", 0), "after_pass_rate": after.get("pass_rate", 0), "regressions": regressions, "fixes": fixes,
            "missing_cases": sorted(before_ids.keys() - after_ids.keys()),
            "new_cases": sorted(after_ids.keys() - before_ids.keys())}
