# Migration 0.130.0 (module 0.9.0): the Knowledge Curator is this module's role

> Applies when a deployment of this module is synchronized to module `0.9.0` (`0.8.x` → `0.9.0`). The module needs
> kernel `0.130.0` or later (fw-IDENTITY-000020, catalyst REQ-000134). Never re-run once applied.

## What changed

1. **The module declares the Knowledge Curator** (`roles` in `module.yaml`, id `knowledge-curator`), granting
   `/kb-setup`, `/kb-import`, `/kb-classify`, `/kb-build`, `/kb-refresh` and `/kb-audit`. Before, the role existed
   only where someone had added it by hand, to a criterion's roles template and to the provider.
2. **The module names no role but its own.** Where its documents named another role, they now name the grant it
   holds (`cmd:*`). The example workflow in `GUIDE.md` publishes a confidential or restricted build by a curator, after
   the two-curator gate.

## Steps

1. **Refresh the module** the ordinary sync way (`/sync-framework`). `catalyst sync apply` holds the Knowledge
   Curator in the criterion's roles template under this module (the kernel's migration `0.130.0`). A hand-added
   `knowledge-curator` role is replaced by the declared one, under the same id.
2. **Judgment, with the provider's admin and the user's assent:** provision the roles again
   (`catalyst role document > roles.json`, then `catalyst-users roles provision roles.json`). It adds what is
   missing and deletes nothing.
3. **Judgment:** if the criterion's own workflow or `IAM/gates.json` names a role for a knowledge base's or a
   build's moves, check that the role still exists. Nothing changes them automatically.
4. **Version.** Record module `0.9.0` in `DEPLOYMENT.md`, and journal the files touched.
