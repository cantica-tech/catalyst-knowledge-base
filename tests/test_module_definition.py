"""`module.yaml` as the requirements left it: the fields its types gained, who creates them, and its versions."""

from __future__ import annotations

import re
from typing import Any

from conftest import read, version


def test_a_knowledge_base_records_what_onboarding_decided_optionally(entities: dict[str, Any]) -> None:
    """FR-000001: `KB` has `Basis` (Criterion / Documents), `Document base` (Static / Dynamic) and `Target` (Folders /
    Vector database), none required, so a knowledge base made before them stays valid."""
    fields = entities["KB"]["fields"]
    assert fields["Basis"]["values"] == ["Criterion", "Documents"]
    assert fields["Document base"]["values"] == ["Static", "Dynamic"]
    assert fields["Target"]["values"] == ["Folders", "Vector database"]
    for name in ("Basis", "Document base", "Target"):
        assert fields[name]["kind"] == "enum" and not fields[name].get("required"), name


def test_a_build_names_its_target_and_needs_a_model_only_for_vectors(entities: dict[str, Any]) -> None:
    """FR-000002: `KBUILD` has an optional `Target`; `Embedding model` is not required of the type, its hint saying
    a vector database build needs it."""
    fields = entities["KBUILD"]["fields"]
    assert fields["Target"]["values"] == ["Folders", "Vector database"] and not fields["Target"].get("required")
    model = fields["Embedding model"]
    assert not model.get("required") and "Vector database" in model["hint"] and "required" in model["hint"]


def test_a_source_has_its_kind_and_visibility_optionally(entities: dict[str, Any]) -> None:
    """FR-000008: `KSOURCE` has `Kind` (Repository / Folder / Site / Criterion) and `Visibility` (Public / Private),
    neither required, so existing sources stay valid."""
    fields = entities["KSOURCE"]["fields"]
    assert fields["Kind"]["values"] == ["Repository", "Folder", "Site", "Criterion"]
    assert fields["Visibility"]["values"] == ["Public", "Private"]
    assert not fields["Kind"].get("required") and not fields["Visibility"].get("required")
    assert "criterion:<project name>" in fields["Kind"]["hint"]


def test_the_module_and_its_version_file_agree_at_or_after_each_requirement(module: dict[str, Any]) -> None:
    """FR-000007, FR-000008, FR-000014: `module.yaml` and `version.txt` carry the same version, at or after the
    versions the requirements set (0.5.0, 0.6.0, 0.8.0), and the kernel floor is at least 0.107.0 (raised to 0.130.0
    by migration 0.130.0, never lowered)."""
    assert read("version.txt").strip() == module["version"]
    assert version(module["version"]) >= (0, 8, 0)
    assert module["kernel_version"].startswith(">=") and version(module["kernel_version"]) >= (0, 107, 0)


def test_only_their_commands_create_a_knowledge_base_and_a_build(
    module: dict[str, Any], entities: dict[str, Any]
) -> None:
    """FR-000012, FR-000014: `KB` is created by `/kb-setup` and `KBUILD` by `/kb-build`, exclusively; `KSOURCE`
    keeps the generic create; both commands are the module's own."""
    assert (entities["KB"]["created_by"], entities["KBUILD"]["created_by"]) == ("/kb-setup", "/kb-build")
    assert entities["KB"]["created_by_exclusive"] is True and entities["KBUILD"]["created_by_exclusive"] is True
    assert "created_by" not in entities["KSOURCE"]
    assert {"kb-setup", "kb-build"} <= {c["name"] for c in module["commands"]}


def test_their_procedures_pass_their_command_to_catalyst_new() -> None:
    """FR-000012: `/kb-setup`'s `catalyst new KB` and `/kb-build`'s `catalyst new KBUILD` pass `--command`."""
    conduct = " ".join(read("code-of-conduct.module.md").split())
    assert re.search(r"catalyst new KB --title .*? --command /kb-setup", conduct)
    assert re.search(r"catalyst new KBUILD --title .*? --command /kb-build", conduct)


def test_a_knowledge_base_may_name_search_weights(entities: dict[str, Any]) -> None:
    """FR-000019: `KB` has an optional text field `Search weights`: comma-separated `<PREFIX> <weight>` pairs, each
    weight from 0 to 1, with the example `FR 0.7, STEP 0.7, TEST 0.7`."""
    field = entities["KB"]["fields"]["Search weights"]
    assert field["kind"] == "text" and not field.get("required")
    hint = field["hint"]
    assert "`<PREFIX> <weight>`" in hint and "from 0 to 1" in hint and "`FR 0.7, STEP 0.7, TEST 0.7`" in hint
