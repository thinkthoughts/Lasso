# Track V: static resource assessment

2026-12-24, for Veil `3f76d54a8def7dbadf76db39d684e5b795f0da2d` on Linux x86-64. Nothing was built, installed, unpacked or allocated. Pinned sources were read as text. Release archives were read as a stream to add up their file sizes, and none was kept.

**Result: disk can be bounded from below at about 6 GB. Memory and time remain unmeasured**, and only a build can measure them. Decision 3's condition, measured resource requirements, is therefore still open.

## Measured

| Item | Download | Unpacked |
|---|---|---|
| Lean 4.36.0 | 608 MB | 3,216 MB |
| cvc5 1.3.2 static libraries | 31 MB | 120 MB |
| zipperposition 2.1, fetched by lean-auto | 5 MB | 17 MB |
| Veil's own build output, release v4.36.0 (another commit) | 92 MB | 422 MB |

| Import closure | Checks it can serve | Modules | Lines |
|---|---|---|---|
| **Route layer**: `LivenessMC` and `Runtime` | V05, part of V01 and V06 | 478 | 113,000 |
| **Command**: `import Veil` | V01 to V06, V08 | 878 | 234,000 |
| Command plus `TrustAudit` | V01 to V08 | 880 | 234,000 |

The route layer needs no SMT solver, widget or Loom module. Lasso itself is 53,000 of its lines.

## Estimated

Veil's release gives about 9 kB of build output per source line. Applied to the closures:

| | Route layer | Command |
|---|---|---|
| Build output | 1.0 GB | 2.1 GB |
| Toolchain, archives, solvers | 3.8 GB | 4.0 GB |
| **Subtotal** | **4.8 GB** | **6.1 GB** |

Outside the subtotal, and unmeasured: native objects and shared libraries (`smt`, `cvc5` and `auto` are precompiled), one linked program per compiled check, npm packages if widgets are rebuilt, and evidence. The density comes from another commit and one package, so treat it as rough. **10 GB may suffice for the command closure; this assessment cannot show that it does.**

## Risks found

- **Downloads during the build.** The cvc5 and lean-auto packages fetch binaries while building, and I found no checksum in their Lake files. An offline build needs them fetched, hashed and placed beforehand.
- **Prebuilt artifacts.** Veil, cvc5 and lean-auto prefer release builds. For evidence from source, root and dependency caches must be switched off or declared. The baseline is not the tagged release commit.
- **Widgets.** The bundles are committed. Node is needed only if their trace looks stale; upstream's option `-KerrorOnBuild=…` turns that into an error in place of an npm install.
- **System packages.** Upstream's CI adds clang, lld and libc++ for cvc5 on Linux.

## Proposal for later

If an exception is considered, measure in two steps, each authorized separately: first the route layer, then the command. The first is about half the source, avoids the solver, and gives real figures for memory and time per line.
