"""An isolated copy of a project that the agent may read, edit and test.

The original project is never modified. Test files and pytest configuration are
read-only, so the agent cannot "fix" a bug by weakening the tests.
"""

import difflib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

TEST_TIMEOUT_SECONDS = 20
MAX_FILE_CHARS = 40_000
MAX_OUTPUT_CHARS = 6_000
IGNORED_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", ".pytest_cache"}
PROTECTED_NAMES = {
    "conftest.py", "pytest.ini", ".pytest.ini", "pytest.toml", ".pytest.toml",
    "tox.ini", "setup.cfg", "pyproject.toml",
}


class WorkspaceError(Exception):
    """A problem the agent should be told about so that it can recover."""


@dataclass
class TestResult:
    __test__ = False  # stop pytest from collecting this class

    passed: bool
    output: str


def is_protected(path: Path) -> bool:
    name = path.name.lower()
    return (
        name in PROTECTED_NAMES
        or name.startswith("test_")
        or name.endswith("_test.py")
        or any(part.lower() in {"test", "tests"} for part in path.parts[:-1])
    )


def run_pytest(folder: Path) -> TestResult:
    """Run pytest in a subprocess that has a time limit and no API key."""
    keep = ("PATH", "SYSTEMROOT", "TEMP", "TMP", "TMPDIR", "LANG")
    env = {name: os.environ[name] for name in keep if name in os.environ}
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8", PYTHONPATH=str(folder))
    command = [sys.executable, "-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider"]
    try:
        done = subprocess.run(
            command, cwd=folder, env=env, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=TEST_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return TestResult(False, f"Tests timed out after {TEST_TIMEOUT_SECONDS} seconds.")
    output = (done.stdout + done.stderr).replace(str(folder), ".").strip()
    if len(output) > MAX_OUTPUT_CHARS:
        output = "[earlier output cut]\n" + output[-MAX_OUTPUT_CHARS:]
    # Also require a "passed" count, so code that exits early is not a success.
    passed = done.returncode == 0 and re.search(r"\b[1-9]\d* passed\b", output) is not None
    return TestResult(passed, output)


class Workspace:
    def __init__(self, project: Path):
        self.original = Path(project).resolve()
        if not self.original.is_dir():
            raise WorkspaceError(f"Not a folder: {project}")
        self._temp = tempfile.TemporaryDirectory(prefix="patchpilot-", ignore_cleanup_errors=True)
        self.root = Path(self._temp.name).resolve() / "project"
        self._copy_original_to(self.root)

    def _copy_original_to(self, target: Path) -> None:
        def ignore(folder, names):
            return [n for n in names if n in IGNORED_DIRS or n == ".env"
                    or (Path(folder) / n).is_symlink()]
        shutil.copytree(self.original, target, ignore=ignore)

    def close(self) -> None:
        self._temp.cleanup()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def _resolve(self, relative: str) -> Path:
        path = (self.root / relative).resolve()
        if not path.is_relative_to(self.root):
            raise WorkspaceError("That path is outside the project.")
        return path

    def _files(self, root: Path) -> dict[str, Path]:
        return {
            p.relative_to(root).as_posix(): p
            for p in sorted(root.rglob("*"))
            if p.is_file() and not p.is_symlink()
            and not IGNORED_DIRS.intersection(p.relative_to(root).parts)
        }

    # Actions available to the agent ------------------------------------------

    def list_files(self) -> str:
        return "\n".join(self._files(self.root)) or "(empty project)"

    def read_file(self, path: str) -> str:
        target = self._resolve(path)
        if not target.is_file():
            raise WorkspaceError(f"File not found: {path}")
        try:
            text = target.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            raise WorkspaceError(f"Not a text file: {path}") from None
        if len(text) > MAX_FILE_CHARS:
            raise WorkspaceError(f"{path} is too large to read. Use search_code instead.")
        return text

    def search_code(self, text: str) -> str:
        if not text:
            raise WorkspaceError("Search text is empty.")
        hits = []
        for name, path in self._files(self.root).items():
            if path.suffix != ".py":
                continue
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            hits += [f"{name}:{n}: {line.strip()[:200]}"
                     for n, line in enumerate(lines, 1) if text.lower() in line.lower()]
        return "\n".join(hits[:50]) or "No matches."

    def edit_file(self, path: str, old_text: str, new_text: str) -> str:
        target = self._resolve(path)
        relative = target.relative_to(self.root)
        if is_protected(relative):
            raise WorkspaceError("Tests and test configuration are read-only. Fix the source code.")
        if target.suffix != ".py":
            raise WorkspaceError("Only Python source files can be edited.")
        current = self.read_file(path)
        count = current.count(old_text) if old_text else 0
        if count != 1:
            raise WorkspaceError(
                f"old_text must match exactly once, but it matched {count} times. "
                "Read the file again and include more surrounding lines."
            )
        target.write_text(current.replace(old_text, new_text), encoding="utf-8", newline="\n")
        return f"Edited {relative.as_posix()}."

    def run_tests(self) -> TestResult:
        return run_pytest(self.root)

    # Checks the agent has no control over -------------------------------------

    def changed_files(self) -> list[str]:
        before, after = self._files(self.original), self._files(self.root)
        return [
            name for name, path in after.items()
            if name in before and path.suffix == ".py" and not is_protected(Path(name))
            and path.read_bytes() != before[name].read_bytes()
        ]

    def diff(self) -> str:
        parts = []
        for name in self.changed_files():
            old = (self.original / name).read_text(encoding="utf-8").splitlines()
            new = (self.root / name).read_text(encoding="utf-8").splitlines()
            parts += difflib.unified_diff(old, new, f"a/{name}", f"b/{name}", lineterm="")
        return "\n".join(parts)

    def verify(self, hidden_tests: Path | None = None) -> TestResult:
        """Apply the patch to a clean copy of the project and test it there.

        hidden_tests holds extra tests the agent never sees. They catch patches
        that satisfy the visible tests without really fixing the bug.
        """
        with tempfile.TemporaryDirectory(prefix="patchpilot-verify-",
                                         ignore_cleanup_errors=True) as temp:
            clean = Path(temp).resolve() / "project"
            self._copy_original_to(clean)
            for name in self.changed_files():
                shutil.copyfile(self.root / name, clean / name)
            if hidden_tests:
                for test in Path(hidden_tests).glob("test_*.py"):
                    shutil.copyfile(test, clean / test.name)
            return run_pytest(clean)
