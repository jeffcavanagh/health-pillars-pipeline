"""Turn dbt's run_results.json into a markdown summary for CI."""

import json
import sys
from collections import Counter

DEFAULT_PATH = "dbt/target/run_results.json"
ORDER = ["model", "seed", "snapshot", "test"]
OK = {"success", "pass"}
BAD = {"error", "fail"}


def short_name(unique_id):
    """Retrun the readable node name from a dbt unique_id."""
    parts = unique_id.split(".")
    return parts[2] if len(parts) > 2 else unique_id


def describe(result):
    """Give a one-line reason for a failed result."""
    if result.get("failures"):
        return f"{result['failures']} failing rows"
    message = (result.get("message") or "").strip()
    return message.splitlines()[0] if message else result["status"]


def summarize(run_results):
    """Count statuses per resource type and collect the failed results."""
    counts = {}
    problems = []
    for result in run_results["results"]:
        resource = result["unique_id"].split(".", 1)[0]
        counts.setdefault(resource, Counter())[result["status"]] += 1
        if result["status"] in BAD:
            problems.append(result)
    return counts, problems


def to_markdown(run_results):
    """Build the markdown summary for a parsed run_results.json."""
    counts, problems = summarize(run_results)
    lines = [
        "### dbt build results",
        "",
        "| Type | Total | Passed | Failed | Warned | Skipped |",
        "|---|---|---|---|---|---|",
    ]
    for resource in sorted(
        counts, key=lambda r: ORDER.index(r) if r in ORDER else len(ORDER)
    ):
        c = counts[resource]
        passed = sum(c[s] for s in OK)
        failed = sum(c[s] for s in BAD)
        lines.append(
            f"| {resource}s | {sum(c.values())} | {passed} | {failed} "
            f"| {c['warn']} | {c['skipped']} |"
        )
    lines += ["", f"Total time: {run_results.get('elapsed_time', 0):.0f}s"]
    if problems:
        lines += ["", "**Failures**", ""]
        for result in problems:
            name = short_name(result["unique_id"])
            lines.append(f"- `{name}`: {describe(result)}")
    return "\n".join(lines)


def main(path=DEFAULT_PATH):
    with open(path) as f:
        print(to_markdown(json.load(f)))


if __name__ == "__main__":
    main(*sys.argv[1:2])
