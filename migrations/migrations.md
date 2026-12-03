# Module migrations index

One-time migrations for this module's entity shapes. `From`/`Target` name
catalyst kernel versions; `/sync-framework` applies these together with the
kernel's own migrations, in version order.

| Migration | From | Target | What |
|---|---|---|---|
| [`0.107.0/onboarding-and-readable-builds.md`](0.107.0/onboarding-and-readable-builds.md) | `0.106.1` | `0.107.0` | Module `0.5.0`. `KB-` gains `Basis`, `Document base`, `Target` (optional, set by onboarding); `KBUILD-` gains `Target`, `Embedding model` required only of vectors; `/kb-setup` onboards, its curator role from catalyst-users; `rr-KB-009`/INV-KB-9: a build is readable by any model without catalyst. Requires kernel `0.107.0`. |
| [`0.107.0/local-only-embedding.md`](0.107.0/local-only-embedding.md) | `0.107.0` | `0.107.0` | Module `0.5.1`. `Hosted embedding up to`'s value `None` becomes `Local only`: catalyst reads `none` as an empty field, so a knowledge base embedded only locally failed `catalyst check` (BUG-000001-I3JORbi9). |
| [`0.107.0/source-kind-and-visibility.md`](0.107.0/source-kind-and-visibility.md) | `0.107.0` | `0.107.0` | Module `0.6.0`. `KSOURCE-` gains `Kind` (`Repository` / `Folder` / `Site` / `Criterion`: a catalyst criterion read through catalyst's CLI) and `Visibility` (`Public` / `Private`); a private source's documents are at least `Internal`, and a build refuses when the record and the host disagree (`REQ-000002-I3JORbi9`). |
| [`0.122.0/creating-command-per-type.md`](0.122.0/creating-command-per-type.md) | `0.121.0` | `0.122.0` | Module `0.7.0`. Each creating type names its command: `created_by` on KB (`/kb-setup`) and KBUILD (`/kb-build`), so `catalyst new` refuses generic creation for them (fw-STRUCTURE-000026, REQ-000113). KSOURCE keeps the generic create (not in the module's command catalogue). Takes effect on kernel `0.122.0`; an older kernel ignores it (floor stays `0.107.0`). |
| [`0.124.0/creation-is-the-curators.md`](0.124.0/creation-is-the-curators.md) | `0.123.0` | `0.124.0` | Module `0.8.0`. `created_by_exclusive: true` on KB and KBUILD: on kernel `0.124.0` or later only `cmd:kb-setup` / `cmd:kb-build` (the Knowledge Curator) or `cmd:*` (an Admin) create them; `cmd:create` no longer does. An older kernel ignores the field (floor stays `0.107.0`). |
| [`0.130.0/curator-is-the-modules-role.md`](0.130.0/curator-is-the-modules-role.md) | `0.129.0` | `0.130.0` | Module `0.9.0`. The module declares the Knowledge Curator (`roles` in `module.yaml`, id `knowledge-curator`), granting its six commands, and its documents name no role but its own (fw-IDENTITY-000020, catalyst REQ-000134). Provision the roles again. Requires kernel `0.130.0`. |
