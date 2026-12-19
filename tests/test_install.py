"""This checkout installed on a released kernel: what catalyst composes from it, who creates its records, and what
`catalyst check` accepts. Needs `CATALYST_PYZ` and `CATALYST_KERNEL` (see conftest.py)."""

from __future__ import annotations

from conftest import Deployment, init_args, released, scratch_project

KB_FIELDS = [
    "--field", "Kind=Project", "--field", "Classification=Internal", "--field", "Default classification=Internal",
    "--field", "Hosted embedding up to=Local only", "--field", "Repository=/srv/kb", "--field", "Freshness=30 days",
]  # fmt: skip


def new_kb(deployment: Deployment, title: str, *more: str) -> str:
    """A knowledge base through `/kb-setup`'s `catalyst new`, serving the deployment's rule; its ID."""
    made = deployment.run(
        "new", "KB", "--title", title, "--field", f"Serves={deployment.rule}", *KB_FIELDS, *more,
        "--command", "/kb-setup", "--tier", "kb",
    )  # fmt: skip
    assert made.returncode == 0, made.stdout + made.stderr
    return made.stdout.split()[0]


def checked(deployment: Deployment) -> str:
    result = deployment.run("check")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "0 error(s)" in result.stdout
    return result.stdout


def test_no_generic_create_is_composed_and_spec_gives_the_curators_procedure(deployment: Deployment) -> None:
    """FR-000012: the deployed code of conduct composes no `/create knowledge-base` or `/create knowledge-build`, keeps
    `/create knowledge-source`, and `catalyst spec create knowledge-base` gives `/kb-setup`'s procedure."""
    conduct = (deployment.criterion / "CODE-OF-CONDUCT.md").read_text(encoding="utf-8")
    assert "/create knowledge-base" not in conduct and "/create knowledge-build" not in conduct
    assert "/create knowledge-source" in conduct
    spec = deployment.run("spec", "create", "knowledge-base")
    assert spec.returncode == 0 and "there is no `/create knowledge-base`" in spec.stdout
    assert "# /kb-setup" in spec.stdout and "--command /kb-setup" in spec.stdout


def test_a_knowledge_base_and_a_build_are_made_only_through_their_command(deployment: Deployment) -> None:
    """FR-000012: `catalyst new KB` and `new KBUILD` without `--command` refuse, naming the command; with it they
    create; `catalyst check` passes."""
    refused = deployment.run("new", "KB", "--title", "Refused", "--field", f"Serves={deployment.rule}", *KB_FIELDS)
    assert refused.returncode != 0 and "created only by /kb-setup" in refused.stderr
    kb = new_kb(deployment, "Handbook")
    build = ["--title", "Handbook 1.0.0", "--field", f"Knowledge base={kb}", "--field", "Version=1.0.0",
             "--field", "Ceiling=Internal", "--tier", "build"]  # fmt: skip
    refused = deployment.run("new", "KBUILD", *build)
    assert refused.returncode != 0 and "created only by /kb-build" in refused.stderr
    made = deployment.run("new", "KBUILD", *build, "--command", "/kb-build")
    assert made.returncode == 0, made.stderr
    checked(deployment)


def test_records_without_the_optional_fields_stay_valid(deployment: Deployment) -> None:
    """FR-000001, FR-000002, FR-000008: a knowledge base without `Basis`, `Document base` or `Target`, a folders build
    without `Target` or `Embedding model`, and a source without `Kind` or `Visibility` all pass `catalyst check`."""
    kb = new_kb(deployment, "Plain")
    build = deployment.run(
        "new", "KBUILD", "--title", "Plain 1.0.0", "--field", f"Knowledge base={kb}", "--field", "Version=1.0.0",
        "--field", "Ceiling=Internal", "--command", "/kb-build", "--tier", "build",
    )  # fmt: skip
    assert build.returncode == 0, build.stderr
    source = deployment.run(
        "new", "KSOURCE", "--title", "Wiki", "--field", f"Knowledge base={kb}", "--field", "Location=https://wiki",
        "--command", "/create-knowledge-source", "--tier", "kb",
    )  # fmt: skip
    assert source.returncode == 0, source.stderr
    checked(deployment)


def test_check_leaves_a_malformed_search_weights_to_the_build(deployment: Deployment) -> None:
    """FR-000022: `catalyst check` accepts any `Search weights` text, a malformed one included: the kernel's text kind
    has no pattern, and the engine refuses it when a build is made."""
    new_kb(deployment, "Weighted", "--field", "Search weights=FR 0.7, STEP 0.7")
    new_kb(deployment, "Malformed", "--field", "Search weights=FR seven, 2.5 TEST")
    checked(deployment)


def test_a_kernel_before_0_122_0_never_reads_this_module(tmp_path) -> None:
    """FR-000013, as it stands since module 0.9.0: the module needs kernel 0.130.0 or later, so a kernel before
    0.122.0 never misreads `created_by`: it refuses to install the module, naming the range, and writes nothing."""
    pyz, kernel = released("CATALYST_OLD_PYZ", "CATALYST_OLD_KERNEL")
    old = Deployment(scratch_project(tmp_path), tmp_path / "home", pyz)
    refused = old.run(*init_args(kernel))
    assert refused.returncode != 0
    assert "works with kernel >=0.130.0" in refused.stderr, refused.stderr
    assert not old.criterion.exists() and not (old.project / "catalyst.toml").exists()
