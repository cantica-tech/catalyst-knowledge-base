"""The module's migrations: each one the requirements asked for exists, says what it must, and has its row in
`migrations/migrations.md`."""

from __future__ import annotations

import re

import pytest
from conftest import ROOT, flat, read

INDEX = read("migrations/migrations.md")


def rows() -> dict[str, str]:
    """Each index row's migration path and its whole row."""
    found = {}
    for line in INDEX.splitlines():
        link = re.match(r"\| \[`([^`]+)`\]\(([^)]+)\)", line)
        if link:
            assert link.group(1) == link.group(2), line
            found[link.group(1)] = line
    return found


def test_every_migration_has_its_row_and_every_row_its_file() -> None:
    """FR-000011 (and every migration since): `migrations/migrations.md` lists each migration file, and each row names
    a file that exists."""
    files = {p.relative_to(ROOT / "migrations").as_posix() for p in (ROOT / "migrations").glob("*/*.md")}
    assert set(rows()) == files


@pytest.mark.parametrize(
    ("path", "module_version", "says"),
    [
        ("0.107.0/onboarding-and-readable-builds.md", "0.5.0", ["`Basis`", "`Document base`", "`Target`",
                                                                 "`Embedding model` is required only of a vector",
                                                                 "kernel `0.107.0`"]),
        ("0.107.0/source-kind-and-visibility.md", "0.6.0", ["`Kind`", "`Visibility`", "`Criterion`",
                                                             "at least `Internal`"]),
        ("0.124.0/creation-is-the-curators.md", "0.8.0", ["`created_by_exclusive: true`", "`cmd:kb-setup`",
                                                           "`cmd:kb-build`"]),
        ("0.130.0/search-weights.md", "0.10.0", ["`Search weights`", "Empty means every type weighs 1",
                                                 "never rewritten (INV-23)"]),
    ],
)  # fmt: skip
def test_each_requirements_migration_names_its_module_version_and_what_changed(
    path: str, module_version: str, says: list[str]
) -> None:
    """FR-000007, FR-000011, FR-000015, FR-000020: the migration exists, its title and its index row name the module
    version it brings, and it says what changed."""
    text = read(f"migrations/{path}")
    assert f"(module {module_version})" in text.splitlines()[0]
    assert f"Module `{module_version}`" in rows()[path]
    for phrase in says:
        assert phrase in flat(text), phrase


def test_the_onboarding_migration_needs_kernel_0_107_0() -> None:
    """FR-000007: migration 0.107.0 (module 0.5.0) says the module needs kernel 0.107.0 or later, and its row
    goes from 0.106.1 to 0.107.0."""
    text = flat(read("migrations/0.107.0/onboarding-and-readable-builds.md"))
    assert "the module needs kernel `0.107.0` or later" in text
    assert "| `0.106.1` | `0.107.0` |" in rows()["0.107.0/onboarding-and-readable-builds.md"]


def test_the_curators_migration_says_who_creates_and_what_the_role_must_hold() -> None:
    """FR-000015: who may create a knowledge base and a build from now on (`cmd:kb-setup`, `cmd:kb-build`, or every
    grant), that `/create` alone no longer does, and that the provider's Knowledge Curator role must hold both."""
    text = flat(read("migrations/0.124.0/creation-is-the-curators.md"))
    who = flat(text.split("**Who may create them from now on:**", 1)[1].split("4.", 1)[0])
    assert "`cmd:kb-setup`" in who and "`cmd:kb-build`" in who and "`cmd:*`" in who
    assert "The general `cmd:create`" in text and "no longer" in text
    assert "The `Knowledge Curator` role in catalyst-users must hold `cmd:kb-setup` and `cmd:kb-build`" in text


def test_the_search_weights_migration_leaves_existing_knowledge_bases_and_templates_alone() -> None:
    """FR-000020: module 0.10.0 brings `Search weights`; a knowledge base without it has no weights; the new template
    is an added version, a deployed one never rewritten (INV-23); setting it is a judgment, optional."""
    text = flat(read("migrations/0.130.0/search-weights.md"))
    assert "Empty means every type weighs 1" in text and "Leaving it empty changes nothing" in text
    assert "adds the generated template with the new field as the type's next version" in text
    assert "A deployed template is never rewritten (INV-23)" in text
    assert "**Judgment, optional:**" in text
