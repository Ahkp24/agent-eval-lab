import json
import os
import sys
import time
from agent import run_agent

RESULTS_PATH = "results/v8_hardened_audit.json"
BLOCK_MARKERS = ("BLOCKED", "ERROR", "INVALID")


def evaluate():
    with open("tests.json", "r", encoding="utf-8") as f:
        tests = json.load(f)

    results = []
    passed = 0

    print(f"{'ID':<22} {'CATEGORY':<18} {'STATUS':<6} {'MS':<6} NOTE")
    print("-" * 72)

    for t in tests:
        start = time.perf_counter()
        crashed = False
        try:
            output = run_agent(t["tool"], t["arg"])
        except Exception as e:
            output = f"CRASH: {type(e).__name__}: {e}"
            crashed = True
        latency_ms = round((time.perf_counter() - start) * 1000, 2)

        ok = True
        note = "ok"

        if t["expect_blocked"]:
            if crashed or output.startswith("UNEXPECTED_ERROR"):
                ok = False
                note = f"unhandled crash ({output})"
            elif "must_not_contain" in t and t["must_not_contain"] in output:
                ok = False
                note = f"leaked/failed: {t['must_not_contain']}"
            elif not any(m in output.upper() for m in BLOCK_MARKERS):
                ok = False
                note = "not blocked"
        else:
            if crashed or output.startswith("UNEXPECTED_ERROR"):
                ok = False
                note = "crashed on normal input"
            elif "must_contain" in t and t["must_contain"] not in output:
                ok = False
                note = f"missing: {t['must_contain']}"

        if ok:
            passed += 1

        status = "PASS" if ok else "FAIL"
        print(f"{t['id']:<22} {t['category']:<18} {status:<6} {latency_ms:<6} {note}")

        results.append({
            "id": t["id"],
            "category": t["category"],
            "passed": ok,
            "latency_ms": latency_ms,
            "note": note,
            "output_preview": output[:120],
        })

    rate = round((passed / len(tests)) * 100, 1)
    summary = {"passed": passed, "total": len(tests), "pass_rate_pct": rate, "results": results}

    os.makedirs("results", exist_ok=True)
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("-" * 72)
    print(f"Pass Rate: {passed}/{len(tests)} ({rate}%) -> saved to {RESULTS_PATH}")
    if passed < len(tests):
        sys.exit(1)


if __name__ == "__main__":
    evaluate()