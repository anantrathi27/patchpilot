# PatchPilot

An AI agent that takes a Python project with failing tests, finds the bug, patches it, and proves the patch works. Built with the Claude API, FastAPI and pytest.

## Why it is more than a chatbot

- **It acts.** Claude chooses between five tools (list, read, search, edit, run tests) in a loop until the bug is fixed or it reaches 20 steps.
- **It cannot cheat.** Test files and test configuration are read-only.
- **Its claims are not trusted.** Each patch is applied to a clean copy and checked with hidden tests the agent never saw.
- **It is measured.** A benchmark of 12 bugs compares two system prompts on the same cases.

## How it works

```mermaid
flowchart LR
    A[Broken project] --> B[Temporary copy]
    B --> C{Claude picks a tool}
    C -->|read, search, edit, test| D[Tool result]
    D --> C
    C -->|finished| E[Patch on a clean copy]
    E --> F[Visible + hidden tests]
    F --> G[Verdict and diff]
```

## Setup

Needs Python 3.10 or newer and a [Claude API key](https://platform.claude.com). API usage is paid, so set a spend limit first.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS or Linux
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your key. Never commit `.env`.

## Use

```bash
python -m pytest                             # check the setup, no API calls
python -m uvicorn patchpilot.server:app      # web app at http://127.0.0.1:8000
python -m patchpilot path/to/project         # fix your own project
python benchmark/run.py                      # run the benchmark
```

The command line tool prints a diff and never changes your files.

## Benchmark

Each of the 12 cases has a visible failing test, hidden tests and a reference fix. The hidden tests check behaviour that the docstrings specify but the visible tests miss, so a patch that only satisfies the visible tests fails.

**Status:** The agent, web app and benchmark are covered by 25 automated tests using a scripted model client. It has not yet been evaluated with a live model.

## Limits

- The agent runs project code on your machine with a time limit and without your API key, but this is **not a full sandbox**. Only use projects you trust, or run it in a container.
- The web server has no login. Keep it on localhost.
- The benchmark bugs are small and were written for this project, so results do not predict performance on large codebases.
- It supports Python and pytest only, and edits existing files rather than creating new ones.

## Layout

| Path | Purpose |
|---|---|
| `patchpilot/agent.py` | Tool definitions, agent loop, follow-up chat |
| `patchpilot/workspace.py` | Isolated copy, edit rules, test runner, verification |
| `patchpilot/prompts.py` | The two prompts being compared |
| `patchpilot/server.py` | Streaming web API |
| `benchmark/` | Cases and evaluation script |
| `tests/` | Tests for PatchPilot, using a scripted client |

Built with AI-assisted coding using Claude.
