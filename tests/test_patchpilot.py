"""Tests for PatchPilot itself. They use a scripted client, so they cost nothing."""

import json
import shutil
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
from fastapi.testclient import TestClient

from patchpilot import agent, server
from patchpilot.workspace import Workspace, WorkspaceError

CASES = Path(__file__).resolve().parent.parent / "benchmark" / "cases"
CASE = CASES / "interval_merge"
GOOD_EDITS = [("start < merged", "start <= merged"),
              ("(merged[-1][0], end)", "(merged[-1][0], max(merged[-1][1], end))")]


class ScriptedClient:
    """Stands in for the Claude client and returns prepared replies."""

    def __init__(self, *replies):
        self.replies, self.requests = list(replies), []
        self.messages = self

    def create(self, **request):
        self.requests.append({**request, "messages": list(request["messages"])})
        return self.replies.pop(0)


def reply(*blocks, stop="tool_use"):
    return NS(content=list(blocks), stop_reason=stop, usage=NS(input_tokens=10, output_tokens=5))


def tool(name, **args):
    return NS(type="tool_use", id=f"id_{name}", name=name, input=args)


def text(value):
    return NS(type="text", text=value)


def edits(pairs):
    return [reply(tool("edit_file", path="intervals.py", old_text=a, new_text=b)) for a, b in pairs]


def fix(*replies):
    client = ScriptedClient(*replies)
    return client, agent.fix_project(CASE / "project", client=client, hidden_tests=CASE / "hidden")


@pytest.mark.parametrize("case", sorted(CASES.iterdir()), ids=lambda p: p.name)
def test_benchmark_case_is_valid(case):
    """The bug fails visible tests, and the reference fix passes every test."""
    with Workspace(case / "project") as workspace:
        assert not workspace.run_tests().passed
        for fixed in (case / "solution").iterdir():
            shutil.copyfile(fixed, workspace.root / fixed.name)
        result = workspace.verify(case / "hidden")
        assert result.passed, result.output


def test_agent_fixes_and_verifies():
    client, run = fix(reply(tool("run_tests")), *edits(GOOD_EDITS), reply(text("Done"), stop="end_turn"))
    assert run.status == "fixed" and run.verified
    assert run.steps == 4 and run.input_tokens == 40
    assert "+        if merged and start <= merged" in run.diff
    result = client.requests[1]["messages"][-1]["content"][0]
    assert result["tool_use_id"] == "id_run_tests" and result["content"].startswith("FAILED")


def test_hidden_tests_reject_a_partial_fix():
    _, run = fix(*edits(GOOD_EDITS[1:]), reply(text("All fixed!"), stop="end_turn"))
    assert run.status == "not_fixed" and not run.verified


def test_step_limit():
    _, run = fix(*[reply(tool("list_files")) for _ in range(agent.MAX_STEPS)])
    assert run.status == "step_limit"


@pytest.mark.parametrize("path", ["test_interval_merge.py", "conftest.py", "../outside.py",
                                  "/etc/passwd", "sub/../test_interval_merge.py"])
def test_forbidden_edits(path):
    with Workspace(CASE / "project") as workspace, pytest.raises(WorkspaceError):
        workspace.edit_file(path, "assert", "pass")


def test_tool_errors_are_returned_not_raised():
    with Workspace(CASE / "project") as workspace:
        for name, args in [("read_file", {"path": "nope.py"}), ("read_file", {}), ("verify", {}),
                           ("read_file", {"path": 3}),
                           ("edit_file", {"path": "intervals.py", "old_text": "", "new_text": "x"})]:
            assert agent.execute_tool(workspace, name, args)[1]


def test_original_is_untouched_and_key_is_hidden(tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "secret")
    source = "import os\nKEY = os.getenv('ANTHROPIC_API_KEY')\n"
    (tmp_path / "app.py").write_text(source)
    (tmp_path / "test_app.py").write_text("from app import KEY\n\ndef test_key():\n    assert KEY is None\n")
    with Workspace(tmp_path) as workspace:
        assert workspace.run_tests().passed
        workspace.edit_file("app.py", "KEY =", "OTHER =")
    assert (tmp_path / "app.py").read_text() == source


def test_early_exit_is_not_a_pass(tmp_path):
    (tmp_path / "app.py").write_text("import os\nos._exit(0)\n")
    (tmp_path / "test_app.py").write_text("import app\n\ndef test_x():\n    assert False\n")
    with Workspace(tmp_path) as workspace:
        assert not workspace.run_tests().passed


def test_web_run_and_chat(monkeypatch):
    client = ScriptedClient(*edits(GOOD_EDITS), reply(text("Done"), stop="end_turn"),
                            reply(text("It ignored nested meetings."), stop="end_turn"))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    monkeypatch.setattr(agent.anthropic, "Anthropic", lambda: client)
    web = TestClient(server.app)
    assert len(web.get("/api/cases").json()) == 12
    assert web.post("/api/runs", json={"case": "../../etc"}).status_code == 404
    lines = web.post("/api/runs", json={"case": "interval_merge"}).text.splitlines()
    result = json.loads(lines[-1])
    assert result["type"] == "result" and result["verified"]
    answer = web.post(f"/api/runs/{result['id']}/chat", json={"question": "Why?"}).json()
    assert answer == {"answer": "It ignored nested meetings."}
    assert client.requests[-1]["tool_choice"] == {"type": "none"}


def test_web_needs_a_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    response = TestClient(server.app).post("/api/runs", json={"case": "lru_cache"})
    assert response.status_code == 503
