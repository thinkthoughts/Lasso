# RLT-LASSO-001A approval record 001

2026-12-24. Dan Hawkley approved [amendment 001](../amendment-001/AMENDMENT-001.md) (`10377e16ec02c5d2c8079988ec892fbb13945f91`), which amends registration `e3ad87d28778af243e34c7e58725f96b48689f03`. Both stay byte-identical; this record stands beside them. Written by Claude from Dan's instructions.

**This approval covers the amendment. Execution of 001A remains unauthorized.**

| # | Decision |
|---|---|
| 1 | `InternNat.checkFair` stays deferred to RLT-LASSO-001B. **001B is mandatory before any combined Lasso–Veil acceptance claim.** |
| 2 | O8 is registered as a correspondence observation among paper, documentation and implementation. A correctness defect is not established. |
| 3 | A proposed 001B registration is prepared for review: [`research/rlt-lasso-001b`](../../rlt-lasso-001b/PROPOSED-REGISTRATION.md). |
| 4 | Storage: 10 GB aggregate incremental, including toolchain, dependencies, caches and evidence. Time: six hours elapsed from first download to sealed evidence, including both evaluators. |
| 5 | The exact pinned PDF is kept in a local evidence archive, below. |
| 6 | The approval is recorded separately from the sealed files. |
| 7 | A02.4 stays UNRESOLVED, all 26 checks stay NOT_RUN, and Lasso stays P2 / HOLD. |

Decision 4 settles the reading that amendment 001 had left for confirmation. The separate machine is still to be named, and no infrastructure is allocated.

## O8 as registered

At Veil `3f76d54a8def7dbadf76db39d684e5b795f0da2d`, read from source:

| Source | Default route |
|---|---|
| Paper, pp. 10 and 15 | `fair`, the shipped entry point |
| Veil, help text of `#temporal_check` | `fair` |
| Veil, route table and comment in `LivenessMC.lean` | `fair`; the table leaves `interned` out |
| Veil, configuration of `#temporal_check` (`Core.lean`, line 550) | `interned` |
| Veil, default argument in `Runtime.lean`, line 37 | `interned` |

Both routes carry their own correctness theorems. O8 says that descriptions and code name different defaults, and nothing about whether either route is wrong. 001B tests what follows from it.

## Paper archive

| | |
|---|---|
| Place | Dan's Mac, `~/rlt-archive/rlt-lasso-001a-paper/`, a new folder; the rest of the archive is untouched |
| Contents | `lasso.pdf`, `RETRIEVAL.json` (source, times, size, ETag), `retrieval-headers.txt`, `SHA256SUMS` |
| PDF SHA-256 | `8fa8386c908571004f0fd180ed242a3c7df3f19972db49f3a88e948681054572` |
| Verified | all three files matched `SHA256SUMS` when read back there, 2026-12-25 06:54 UTC |

These are the bytes retrieved for amendment 001, copied and not downloaded again. It is one plain copy: outside the encrypted RLT-OPS archives and the object store, and without a retention lock.
