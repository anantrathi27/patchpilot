"""Command line: python -m patchpilot path/to/project"""

import argparse
import os
import sys
from pathlib import Path

import anthropic

from .agent import fix_project
from .prompts import DEFAULT_PROMPT, PROMPTS
from .workspace import WorkspaceError


def show(event: dict) -> None:
    if event["type"] == "text":
        print(f"\n{event['text']}\n")
    else:
        target = event["input"].get("path") or event["input"].get("text") or ""
        first_line = event["output"].splitlines()[0][:80]
        print(f"  > {event['name']} {target}  [{first_line}]")


def main() -> int:
    parser = argparse.ArgumentParser(prog="patchpilot", description=__doc__)
    parser.add_argument("project", type=Path, help="folder with Python code and failing tests")
    parser.add_argument("--prompt", choices=PROMPTS, default=DEFAULT_PROMPT)
    args = parser.parse_args()
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Set ANTHROPIC_API_KEY in .env first.", file=sys.stderr)
        return 2
    try:
        run = fix_project(args.project, prompt=args.prompt, on_event=show)
    except (WorkspaceError, anthropic.APIError) as error:
        print(f"Stopped: {error}", file=sys.stderr)
        return 2
    print(run.diff or "(no changes)")
    print(f"\nStatus: {run.status} | {run.steps} steps | {run.seconds}s | "
          f"{run.input_tokens} in / {run.output_tokens} out tokens")
    print("Your project was not modified. Review the diff above before applying it.")
    return 0 if run.verified else 1


if __name__ == "__main__":
    raise SystemExit(main())
