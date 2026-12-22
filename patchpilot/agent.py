"""The agent loop: Claude picks a tool, we run it, and Claude sees the result."""

import os
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import anthropic

from .prompts import DEFAULT_PROMPT, PROMPTS
from .workspace import Workspace, WorkspaceError

DEFAULT_MODEL = "claude-haiku-5-5"
MAX_STEPS = 20
MAX_TOKENS = 8_000


def _tool(name: str, description: str, **properties: str) -> dict:
    return {
        "name": name,
        "description": description,
        "input_schema": {
            "type": "object",
            "properties": {k: {"type": "string", "description": v} for k, v in properties.items()},
            "required": list(properties),
        },
    }


TOOLS = [
    _tool("list_files", "List every file in the project."),
    _tool("read_file", "Read one text file.", path="Path relative to the project root"),
    _tool("search_code", "Find text in Python files, ignoring case. Returns file:line matches.",
          text="Text to find"),
    _tool("edit_file", "Replace one exact piece of text in a source file. Test files are read-only.",
          path="Path relative to the project root",
          old_text="Exact existing text, which must appear only once in the file",
          new_text="Replacement text"),
    _tool("run_tests", "Run the project's test suite and return the output."),
]


@dataclass
class Run:
    status: str = "running"  # fixed, not_fixed, step_limit, truncated, refused
    summary: str = ""
    diff: str = ""
    verified: bool = False
    verify_output: str = ""
    steps: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    seconds: float = 0.0
    prompt: str = DEFAULT_PROMPT
    messages: list = field(default_factory=list, repr=False)

    def public(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if k not in {"messages", "verify_output"}}


def execute_tool(workspace: Workspace, name: str, args: dict) -> tuple[str, bool]:
    """Run one tool and return (text for Claude, whether it was an error)."""
    schema = next((t["input_schema"] for t in TOOLS if t["name"] == name), None)
    if schema is None:
        return f"Unknown tool: {name}", True
    if set(args) != set(schema["required"]) or not all(isinstance(v, str) for v in args.values()):
        return f"{name} needs exactly these text arguments: {schema['required']}", True
    try:
        result = getattr(workspace, name)(**args)
    except (WorkspaceError, OSError, ValueError) as error:
        return str(error), True
    if name == "run_tests":
        return ("PASSED\n" if result.passed else "FAILED\n") + result.output, False
    return result or "(empty file)", False


def _text(response) -> str:
    return "\n".join(b.text for b in response.content if b.type == "text").strip()


def fix_project(
    project: Path,
    *,
    client: anthropic.Anthropic | None = None,
    model: str | None = None,
    prompt: str = DEFAULT_PROMPT,
    hidden_tests: Path | None = None,
    on_event: Callable[[dict], None] = lambda event: None,
) -> Run:
    client = client or anthropic.Anthropic()
    model = model or os.getenv("PATCHPILOT_MODEL", DEFAULT_MODEL)
    run = Run(prompt=prompt)
    run.messages = [{"role": "user", "content": "The tests in this project fail. Find and fix the bug."}]
    started = time.monotonic()

    with Workspace(project) as workspace:
        stop = "step_limit"
        while run.steps < MAX_STEPS:
            run.steps += 1
            response = client.messages.create(
                model=model, max_tokens=MAX_TOKENS, system=PROMPTS[prompt],
                tools=TOOLS, messages=run.messages,
            )
            run.input_tokens += response.usage.input_tokens
            run.output_tokens += response.usage.output_tokens

            text = _text(response)
            if text:
                on_event({"type": "text", "text": text})
            if response.stop_reason != "tool_use":
                run.summary = text
                stop = {"end_turn": "done", "max_tokens": "truncated",
                        "refusal": "refused"}.get(response.stop_reason, "not_fixed")
                if response.content and stop == "done":
                    run.messages.append({"role": "assistant", "content": response.content})
                break

            # Send the full reply back, including any thinking blocks.
            run.messages.append({"role": "assistant", "content": response.content})
            results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue
                output, is_error = execute_tool(workspace, block.name, block.input)
                on_event({"type": "tool", "name": block.name, "input": block.input,
                          "output": output, "error": is_error})
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": output, "is_error": is_error})
            run.messages.append({"role": "user", "content": results})

        # The verdict comes from a clean test run, never from what Claude claims.
        run.diff = workspace.diff()
        check = workspace.verify(hidden_tests)
        run.verified, run.verify_output = check.passed, check.output

    if run.verified:
        run.status = "fixed"
    else:
        run.status = "not_fixed" if stop == "done" else stop
    run.seconds = round(time.monotonic() - started, 1)
    return run


def ask_about_run(run: Run, question: str, *, client: anthropic.Anthropic | None = None,
                  model: str | None = None) -> str:
    """Answer a follow-up question using the history of a finished run."""
    client = client or anthropic.Anthropic()
    verdict = "passed" if run.verified else "failed"
    messages = run.messages + [{"role": "user", "content": (
        f"Independent verification of your patch {verdict}. "
        f"Answer this question about your work briefly, without using tools:\n\n{question}"
    )}]
    response = client.messages.create(
        model=model or os.getenv("PATCHPILOT_MODEL", DEFAULT_MODEL), max_tokens=MAX_TOKENS,
        system=PROMPTS[run.prompt], tools=TOOLS, tool_choice={"type": "none"}, messages=messages,
    )
    answer = _text(response)
    if not answer:
        return "Claude did not return an answer. Try rephrasing the question."
    run.messages = messages + [{"role": "assistant", "content": response.content}]
    return answer
