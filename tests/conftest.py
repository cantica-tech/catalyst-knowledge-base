"""Shared fixtures of the module's tests: its files, read as they are, and a scratch deployment of this checkout on a
released kernel.

The file tests need nothing but Python, pytest and PyYAML (`uvx --with pyyaml==6.0.5 pytest@9.2.0 -q tests`, as CI
runs them). The install tests need a released catalyst: `CATALYST_PYZ` (its `catalyst.pyz`) and `CATALYST_KERNEL`
(its unzipped kernel), and, for the old-kernel test, `CATALYST_OLD_PYZ` and `CATALYST_OLD_KERNEL` (a kernel before
0.122.0). Without them those tests are skipped, unless `CATALYST_KBM_REQUIRE_INSTALL=1` (as in CI), when a missing
kernel fails them instead.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


def read(name: str) -> str:
    """A file of the module, by its path from the repository's root."""
    return (ROOT / name).read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    """The body under the markdown heading `heading` (any level), up to the next heading of the same or a higher
    level; fails when the heading is missing."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        found = re.match(r"(#+) (.*)$", line)
        if found and found.group(2).strip() == heading:
            level = len(found.group(1))
            body = []
            for rest in lines[i + 1 :]:
                deeper = re.match(r"(#+) ", rest)
                if deeper and len(deeper.group(1)) <= level:
                    break
                body.append(rest)
            return "\n".join(body)
    raise AssertionError(f"no heading {heading!r}")


def flat(text: str) -> str:
    """`text` with its line breaks and runs of spaces made single spaces, and its blockquote markers dropped, so a
    phrase is found across wrapped lines."""
    unquoted = (re.sub(r"^\s*>\s?", "", line) for line in text.splitlines())
    return " ".join(" ".join(unquoted).split())


def version(text: str) -> tuple[int, ...]:
    """`0.130.0` (or `>=0.130.0`) as a tuple of integers."""
    return tuple(int(p) for p in text.lstrip(">=").split("."))


@pytest.fixture(scope="session")
def module() -> dict[str, Any]:
    """`module.yaml`, parsed."""
    return yaml.safe_load(read("module.yaml"))


@pytest.fixture(scope="session")
def entities(module: dict[str, Any]) -> dict[str, Any]:
    return module["entities"]


# --- a scratch deployment ---------------------------------------------------------------------------------------


@dataclass
class Deployment:
    """A scratch project with this checkout as its only module, its criterion under its own CATALYST_HOME."""

    project: Path
    home: Path
    pyz: Path
    rule: str = ""  # the one rule `add_rule` wrote

    def run(self, *args: str) -> subprocess.CompletedProcess[str]:
        """`catalyst <args>` in the project, signing as the scratch deployment's static identity."""
        env = {**os.environ, "CATALYST_HOME": str(self.home), "CATALYST_ALLOW_STATIC_IDENTITY": "1", **GIT_ENV}
        return subprocess.run(
            [sys.executable, str(self.pyz), *args],
            cwd=self.project,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    @property
    def criterion(self) -> Path:
        return self.home / "projects" / "ci" / "criterion"


GIT_ENV = {
    "GIT_AUTHOR_NAME": "catalyst-ci",
    "GIT_AUTHOR_EMAIL": "catalyst-ci@localhost",
    "GIT_COMMITTER_NAME": "catalyst-ci",
    "GIT_COMMITTER_EMAIL": "catalyst-ci@localhost",
}


def released(pyz_var: str, kernel_var: str) -> tuple[Path, Path]:
    """The catalyst command and kernel the environment names, or a skip (a failure where CI requires them)."""
    pyz, kernel = os.environ.get(pyz_var), os.environ.get(kernel_var)
    if pyz and kernel and Path(pyz).is_file() and Path(kernel).is_dir():
        return Path(pyz), Path(kernel)
    reason = f"set {pyz_var} and {kernel_var} to a released catalyst.pyz and its unzipped kernel"
    if os.environ.get("CATALYST_KBM_REQUIRE_INSTALL") == "1":
        pytest.fail(reason)
    pytest.skip(reason)


def scratch_project(root: Path) -> Path:
    project = root / "project"
    project.mkdir(parents=True)
    subprocess.run(["git", "init", "-q"], cwd=project, check=True)
    subprocess.run(
        ["git", "commit", "-q", "--allow-empty", "-m", "scratch"],
        cwd=project,
        check=True,
        env={**os.environ, **GIT_ENV},
    )
    return project


def init_args(kernel: Path) -> list[str]:
    """`catalyst init` of this checkout as the only module, as the Install workflow runs it (without `--yes`)."""
    return [
        "init", "--kernel", str(kernel), "--name", "ci", "--module", "knowledge-base", "--module-dir", str(ROOT),
        "--user", "CI", "--git-username", "catalyst-ci", "--agent", "claude-code", "--no-runtime",
    ]  # fmt: skip


@pytest.fixture(scope="module")
def deployment(tmp_path_factory: pytest.TempPathFactory) -> Deployment:
    """This checkout installed on the released kernel, with one rule a knowledge base can serve."""
    pyz, kernel = released("CATALYST_PYZ", "CATALYST_KERNEL")
    root = tmp_path_factory.mktemp("kbm")
    found = Deployment(scratch_project(root), root / "home", pyz)
    installed = found.run(*init_args(kernel), "--yes")
    if installed.returncode != 0:
        pytest.fail(f"the install failed: {installed.stdout}{installed.stderr}")
    add_rule(found)
    return found


RULE = "br-DOCS-000001"


def add_rule(deployment: Deployment) -> str:
    """A domain and one rule, written by hand and journaled as `/rule create` does, so a knowledge base has a rule to
    serve."""
    rules = deployment.criterion / "rules"
    (rules / "domains" / "DOCS-docs.md").write_text(
        "# `DOCS` — Docs\n\n**Document:** ci-rules.md\n**Name:** What the knowledge base makes known\n"
        "**Defined:** 2026-12-19\n**Parent:** none\n**Sub-domains:** none\n\n## Scope\n\nThe project's documents.\n",
        encoding="utf-8",
    )
    with (rules / "domains" / "domains.md").open("a", encoding="utf-8") as index:
        index.write("| `DOCS` | [DOCS-docs.md](DOCS-docs.md) | 2026-12-19 |\n")
    allocated = deployment.run("id", "next-rule", "br", "DOCS")
    rule = allocated.stdout.strip()
    if allocated.returncode != 0 or not rule.startswith(RULE):
        pytest.fail(f"no rule allocated: {rule} {allocated.stderr}")
    doc = rules / "ci-rules.md"
    text = doc.read_text(encoding="utf-8")
    heading = (
        f"### `{rule}` The project's documents are made known\n\n- **Domain**: `DOCS`\n"
        "- **Status**: ❌ not yet implemented\n- **Strength**: must\n\nThe project's documents are made known."
    )
    doc.write_text(text.replace("*(no rules yet)*", heading, 1), encoding="utf-8")
    # `init` journals every file it installs since kernel 0.140.0, so `check` asks who changed these by hand
    journaled = deployment.run(
        "journal", "append", "--command", "/rule", "--action", "create", "--artifact", rule, "--tier", "chore",
        "--intent", "a domain and its rule, for the tests",
        "--file", str(rules / "domains" / "DOCS-docs.md"),
        "--file", str(rules / "domains" / "domains.md"),
        "--file", str(doc),
    )  # fmt: skip
    if journaled.returncode != 0:
        pytest.fail(f"the rule was not journaled: {journaled.stdout}{journaled.stderr}")
    deployment.rule = rule
    return rule
