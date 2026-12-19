"""What the module's documents say: `GUIDE.md`, `code-of-conduct.module.md`, the README, the meta-rules and the
invariants, as the requirements wrote them."""

from __future__ import annotations

import json
import re

from conftest import flat, read, section

GUIDE = read("GUIDE.md")
CONDUCT = read("code-of-conduct.module.md")


def procedure(command: str) -> str:
    """The paragraph-run of `code-of-conduct.module.md` that starts `When the user enters <command>`, up to the next
    `When the user enters`, flattened."""
    text = flat(CONDUCT)
    start = text.index(f"When the user enters `{command}")
    end = text.find("When the user enters", start + 1)
    return text[start : end if end > 0 else None]


# --- onboarding (REQ-000001) -----------------------------------------------------------------------------------


def test_kb_setup_onboards_in_order_and_takes_the_curator_from_catalyst_users() -> None:
    """FR-000003: `/kb-setup` asks what it serves, then its basis and sources (the criterion plus what enriches it, or
    the sources gathered), its location and storage, its target and its document base; the curator's role is
    catalyst-users', provisioned from the role document, never `catalyst role add`."""
    setup = procedure("/kb-setup")
    steps = ["**What it serves.**", "**Its basis and sources.**", "**Its location and storage strategy**",
             "**Its target**", "**Its document base**", "**Its curator.**"]  # fmt: skip
    positions = [setup.index(step) for step in steps]
    assert positions == sorted(positions)
    assert "*Criterion*: the project's criterion is its first source" in setup and "enrich" in setup
    assert "*Documents*: gather its sources" in setup
    assert "People and roles are catalyst-users'" in setup and "catalyst-users roles provision" in setup
    assert "catalyst role add" not in CONDUCT + GUIDE
    onboarding = flat(section(GUIDE, "Onboarding"))
    for row in ("1. Basis and sources", "2. Location and storage", "3. Target", "4. Document base"):
        assert row in onboarding, row


def test_a_static_document_base_takes_no_new_source_after_its_first_build() -> None:
    """FR-000004: a static base is defined once and takes no new source once its first build exists; a dynamic one
    grows and shrinks; the source procedure refuses a new source for a static base after its first build."""
    onboarding = flat(section(GUIDE, "Onboarding"))
    assert "**Static**: defined once, never changed; it takes no new source after its first build" in onboarding
    assert "**Dynamic**: grows and shrinks at will" in onboarding
    assert "a new source for a `Static` document base once its first build exists" in procedure(
        "/create knowledge-source"
    )


# --- a build any model reads (REQ-000001, REQ-000137, REQ-000139) ----------------------------------------------


def manifest() -> dict:
    """The vector database manifest `GUIDE.md` shows, parsed (its `sha256:…` placeholders kept as text)."""
    found = re.search(r"```json\n(.*?)\n\s*```", section(GUIDE, "Vector database"), re.S)
    assert found
    return json.loads(found.group(1))


def test_a_build_covers_both_targets_with_a_format_a_readme_documents_and_its_vectors_geometry() -> None:
    """FR-000005: "A build" covers folders and a vector database, each with `manifest.json` and `README.md` and the
    documents beside the chunks; the manifest carries a format version and the vectors' distance and normalization."""
    build = section(GUIDE, "A build")
    folders, vectors = section(GUIDE, "Folders"), section(GUIDE, "Vector database")
    for layout in (folders, vectors):
        assert "manifest.json" in layout and "README.md" in layout and "docs/" in layout
    assert "chunks.jsonl" in vectors and "vectors.parquet" in vectors
    embedding = manifest()["embedding"]
    assert (
        manifest()["format"] == "kbm-build/1" and embedding["distance"] == "cosine" and embedding["normalized"] is True
    )
    assert '"target": "folders"' in flat(build)


def test_a_build_is_readable_by_any_model_without_catalyst() -> None:
    """FR-000006: meta-rule `rr-KB-009` and invariant `INV-KB-9` say a build is readable by any model, without
    catalyst, in open formats, with its manifest and README."""
    rule = flat(
        section(read("rules-of-rules.module.md"), "9. `rr-KB-009` A build is readable by any model, without catalyst")
    )
    assert "needs neither catalyst, nor an account, nor a network" in rule and "no particular model or vendor" in rule
    assert "open formats only" in rule and "`manifest.json` and a `README.md`" in rule
    invariants = read("INVARIANTS.module.md")
    assert "| INV-KB-9 a build is readable by any model, without catalyst |" in invariants


def test_the_guide_says_what_search_weights_mean_and_the_manifest_records_them() -> None:
    """FR-000021, FR-000022: the guide says what `Search weights` mean and that a vector database build's manifest
    records them (`search.weights`); the build, not `catalyst check`, refuses a malformed value."""
    onboarding = flat(section(GUIDE, "Onboarding"))
    assert "`Search weights`" in onboarding and "from 0 to 1" in onboarding and "every type weighs 1" in onboarding
    assert manifest()["search"]["weights"] == {"FR": 0.7, "STEP": 0.7, "TEST": 0.7}
    vectors = flat(section(GUIDE, "Vector database"))
    assert "`search.weights`, when present, are the knowledge base's `Search weights`" in vectors
    assert "A malformed `Search weights` stops the build" in procedure("/kb-build")
    migration = flat(read("migrations/0.130.0/search-weights.md"))
    assert (
        "`catalyst check` does not check the value" in migration
        and "the engine that makes the build refuses it" in migration
    )


def test_a_build_may_carry_its_titles_vectors() -> None:
    """FR-000023, FR-000024: `titles.parquet` is optional, one row per document with a chunk (`path`, `vector` of
    the manifest's `dimensions`), in the order of each document's first chunk, embedded with the build's one model
    and its `document_prefix`."""
    vectors = flat(section(GUIDE, "Vector database"))
    assert "titles.parquet optional: a vector per document title" in vectors
    titles = vectors[vectors.index("**`titles.parquet`** (optional)") :]
    assert "one row per document that has a chunk in `chunks.jsonl`: `path` and `vector`" in titles
    assert "in the order of each document's first chunk" in titles
    assert "embedded with the build's one model" in titles
    assert "a fixed-size list of floats, the manifest's `dimensions`" in vectors
    assert "with `document_prefix` before it" in vectors


def test_the_manifest_says_how_titles_were_embedded_and_lists_their_file() -> None:
    """FR-000025: the manifest's `titles` is `{"input": "title"}`, the title alone; `files` lists `titles.parquet`
    with its hash; a manifest without `titles` means no title vectors."""
    shown = manifest()
    assert shown["titles"] == {"input": "title"} and shown["files"]["titles.parquet"].startswith("sha256:")
    vectors = flat(section(GUIDE, "Vector database"))
    assert "`input` `title`, the document's title alone" in vectors
    assert "A manifest without it means no title vectors" in vectors


def test_a_build_without_titles_is_complete() -> None:
    """FR-000026: a build without `titles.parquet` is complete, and a consumer that does not know it reads the build
    as before."""
    vectors = flat(section(GUIDE, "Vector database"))
    assert "A build without it is complete, and a consumer that does not know it reads the build as before" in vectors


def test_kb_build_names_the_titles_file_as_optional() -> None:
    """FR-000027: `/kb-build`'s step that writes the build names `titles.parquet` as optional, named by the manifest."""
    build = procedure("/kb-build")
    write = build[build.index("4. Write the build") : build.index("5. Record it")]
    assert "(`titles.parquet`, optional), which its manifest then names" in write


# --- sources: kind and visibility (REQ-000002) -----------------------------------------------------------------


def test_the_guide_reads_a_criterion_as_a_source_and_a_private_source_is_a_floor() -> None:
    """FR-000009: a `Criterion` source is read only through catalyst's CLI; every document of a `Private` source is
    at least `Internal`, and a build refuses when the record and the host disagree."""
    onboarding = flat(section(GUIDE, "Onboarding"))
    assert "| `Criterion` | a catalyst project's criterion" in onboarding and "`criterion:<project name>`" in onboarding
    assert "A `Criterion` source is read only through catalyst's CLI" in onboarding
    classification = flat(section(GUIDE, "Classification"))
    assert "**A private source is a floor.**" in classification and "at least `Internal`" in classification
    assert "refuses to run when the `KSOURCE-` record and the host" in classification


def test_kb_setup_and_kb_import_set_and_use_kind_and_visibility() -> None:
    """FR-000010: `/kb-setup` records each source with its `Kind` and `Visibility`; the source command asks and checks
    them; `/kb-import` raises a private source's documents to `Internal` and refuses when record and host disagree."""
    assert "each with its `Kind` and `Visibility`" in procedure("/kb-setup")
    source = procedure("/create knowledge-source")
    assert (
        "[--field Kind=<Repository|Folder|Site|Criterion>]" in source
        and "[--field Visibility=<Public|Private>]" in source
    )
    assert "Ask the source's `Kind` and `Visibility` rather than assume them" in source
    imported = procedure("/kb-import")
    assert "raised to `Internal` when the source is `Private`" in imported
    assert "Refuse to import when the source's `Visibility` and its host disagree" in imported


# --- who creates (REQ-000114) ----------------------------------------------------------------------------------


def test_the_readme_and_guide_say_who_may_create_a_knowledge_base_and_a_build() -> None:
    """FR-000016: the README and the guide say that on kernel 0.124.0 or later only the Knowledge Curator
    (`cmd:kb-setup`, `cmd:kb-build`) or someone holding every grant creates a knowledge base or a build."""
    readme = flat(read("README.md"))
    assert "On kernel 0.124.0 or later only the Knowledge Curator (`cmd:kb-setup`, `cmd:kb-build`)" in readme
    assert "creates a knowledge base or a build" in readme
    guide = flat(section(GUIDE, "Establishing a knowledge base"))
    assert "Who may create what: on kernel `0.124.0` or later" in guide
    assert "holds `cmd:kb-setup` creates a `KB-`" in guide and "holding `cmd:kb-build` creates a `KBUILD-`" in guide
