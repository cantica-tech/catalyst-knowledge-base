# Migration 0.130.0 (module 0.10.0): a knowledge base may name the entity types its search weighs down

> Applies when a deployment of this module is synchronized to module `0.10.0` (`0.9.x` → `0.10.0`). The module still
> needs kernel `0.130.0` or later. Never re-run once applied.

## What changed

1. **`KB-` gains an optional field, `Search weights`** (`kbm-MODEL-000003-I3JORbi9`, `REQ-000137-I3JORbi9`):
   comma-separated `<PREFIX> <weight>` pairs, each weight from 0 to 1, for example `FR 0.7, STEP 0.7, TEST 0.7`.
   A search of the knowledge base's builds ranks those types' passages lower. Empty means every type weighs 1.
2. **A vector database build's manifest may record them** (`search.weights`, `GUIDE.md`, "A build"), and `/kb-build`
   stops on a malformed value. `catalyst check` does not check the value: the kernel has no pattern or number kind,
   so the engine that makes the build refuses it.

## Steps

1. **Refresh the module** the ordinary sync way (`/sync-framework`) and recompose `CODE-OF-CONDUCT.md`.
2. **Templates, optional.** `catalyst migrate --apply --template KB` adds the generated template with the new field
   as the type's next version. A deployed template is never rewritten (INV-23).
3. **Judgment, optional:** for a knowledge base whose search the derived records crowd, and with its curator's
   agreement, set `Search weights` with `catalyst edit`, once its evaluation set has measured the change. Leaving it
   empty changes nothing.
4. **Version.** Record module `0.10.0` in `DEPLOYMENT.md`, and journal the files touched.
