"""Measure how often each prompt really fixes the bugs.

    python benchmark/run.py                       both prompts, every case
    python benchmark/run.py --case lru_cache      one case
    python benchmark/run.py --repeat 3            repeat, because results vary
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from patchpilot.agent import DEFAULT_MODEL, fix_project  # noqa: E402
from patchpilot.prompts import PROMPTS  # noqa: E402

CASES = ROOT / "benchmark" / "cases"
RESULTS = ROOT / "benchmark" / "results"


def report(rows: list[dict], model: str) -> str:
    lines = [f"Model: `{model}`. Fixed means visible and hidden tests pass on a clean copy.", "",
             "| Prompt | Fixed | Success rate | Avg steps | Avg tokens | Avg seconds |",
             "|---|---|---|---|---|---|"]
    for prompt in PROMPTS:
        group = [r for r in rows if r["prompt"] == prompt]
        if not group:
            continue
        n, fixed = len(group), sum(r["verified"] for r in group)

        def mean(key):
            return sum(r[key] for r in group) / n

        lines.append(f"| {prompt} | {fixed}/{n} | {fixed / n:.0%} | {mean('steps'):.1f} | "
                     f"{mean('input_tokens') + mean('output_tokens'):,.0f} | {mean('seconds'):.1f} |")
    failed = [f"- {r['case']} ({r['prompt']}): {r['status']}" for r in rows if not r["verified"]]
    if failed:
        lines += ["", "Not fixed:", *failed]
    return "\n".join(lines) + "\n"


def main() -> int:
    names = sorted(p.name for p in CASES.iterdir() if p.is_dir())
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--case", choices=names, action="append")
    parser.add_argument("--prompt", choices=PROMPTS, action="append")
    parser.add_argument("--repeat", type=int, default=1)
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat must be at least 1")
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Set ANTHROPIC_API_KEY in .env first.", file=sys.stderr)
        return 2

    model = os.getenv("PATCHPILOT_MODEL", DEFAULT_MODEL)
    rows, stopped = [], False
    try:
        for _ in range(args.repeat):
            for name in args.case or names:
                for prompt in args.prompt or PROMPTS:
                    run = fix_project(CASES / name / "project", prompt=prompt, model=model,
                                      hidden_tests=CASES / name / "hidden")
                    rows.append({"case": name, **run.public()})
                    print(f"{name:20} {prompt:8} {run.status:10} {run.steps} steps", flush=True)
    except anthropic.APIError as error:
        # An API failure is not a failed fix, so it is never counted as one.
        print(f"Stopped early: {error}", file=sys.stderr)
        stopped = True

    if rows:
        RESULTS.mkdir(exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        text = report(rows, model)
        if stopped:
            text = "**Incomplete run: do not quote these numbers.**\n\n" + text
        (RESULTS / f"{stamp}.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
        (RESULTS / f"{stamp}.md").write_text(text, encoding="utf-8")
        print("\n" + text + f"\nSaved to benchmark/results/{stamp}.md")
    return 1 if stopped else 0


if __name__ == "__main__":
    raise SystemExit(main())
