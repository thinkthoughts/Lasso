# RLT-LASSO-001A registration

Registered 2026-12-24. **Status: REGISTERED. Every 001A check is NOT_RUN and there is no verdict.** Lean, Lake and Lasso were neither installed nor run for this registration. Plan: [`plans/RLT-LASSO-001.md`](../../plans/RLT-LASSO-001.md).

`registry.json` holds the pins, checks, source anchors and proposed budget; `corpus.py` holds every case and its expected outcome; `reference.py` is the independent semantics. This page explains them. Prepared with AI assistance (Claude) for Dan Hawkley's review.

## 1. Pins, confirmed 2026-12-24

| Item | Commit | How confirmed |
|---|---|---|
| Lasso | `221eed6f68db435a6336282cb78134ffa5bc0e6b`, tree `c012ccf08bf2` | equals `main` of both verse-lab/Lasso and the fork; equals the Lasso entry in our Veil baseline manifest |
| Lentil | `9659a16e2b4e1c234644e2ac930733b3841d1aec` | lakefile and manifest agree; the commit is on upstream main, which has since moved on |
| Batteries | `b4b25a3886a16daacaf6615c2eea7170a6e8f458` | upstream tag `v4.36.0` |
| Aesop | `66ff77cf0c4c898799e4b94d14db55f7a02d0c5a` | upstream tag `v4.36.0`; fetched, but no module of it is in the import closure |
| Lean | `leanprover/lean4:v4.36.0` | same toolchain file in all four repositories |

The branch differs from the pin only under `plans/` and `research/`. Upstream's `.gitignore` covers `*.md` and `*.json`, so these files are added with `git add -f`.

**Paper:** <https://verse-lab.org/papers/lasso.pdf>, listed by the lab for TACAS 2027. It was read through a text-extraction service, without the PDF bytes, so its hash is **unrecorded** and the statements below need checking against the PDF.

## 2. Observations from reading, to be tested or ruled on

These are source readings and not run results.

| Id | Observation | Consequence |
|---|---|---|
| O1 | The README expects `117/117` Lean files. The pin holds 127, and a static import walk from the two build targets reaches all 127. The count changed when the `InternNat` files and others were added after the README text. | A01.4 registers 127/127 |
| O2 | `#guard_axioms` covers neither `modelCheckFairRoutedOfStep` theorem, although the README recommends that entry point. It also leaves out `InternNat.checkFair` and its theorems, and names `ltl3ba_accepts` and `ltl3ba_isSome` only through theorems that use them. | A02.2 audits all eight targets directly |
| O3 | `scripts/verify.py` prints "Axiom checks: PASS" whenever the build succeeds. The guard compares axiom **names** only (finding A1 of RV-DEV-016). It detects a panic only on lines that begin with `PANIC at `. | Raw logs are judged, and axiom statements are compared (A02.3) |
| O4 | `verify.py` counts every `.lean` file git can see. A `.lean` file under `research/` would fail its coverage check. | Harness Lean files are committed as `.lean.txt` |
| O5 | When the translator returns `none`, `modelCheckPruneSplit` and `tgbaPipeline` return `.empty 0`, which reads as "holds". `ltl3ba_isSome` proves that branch unreachable. Execution is a separate claim: Velvet control C16 found a proved `partial_fixpoint` fact that execution contradicted. Lasso also uses `partial_fixpoint` in the translator and searches. | A06.1 and A06.4 |
| O6 | The paper's Fig. 5 is labelled simplified and shows no finite-reachability or state-only premise; the Lean theorems have them. Finiteness is stated elsewhere in the paper. The paper names `checkFair`; at the pin that name belongs to `InternNat.checkFair`, described in its file as experimental. | The mapping from paper to code is a reviewer decision (section 8) |
| O7 | The paper names Lean's three axioms and kernel as the trusted base and, as extracted, does not discuss the compiler or runtime. Its evaluation used Lean 4.32.0; the pin uses 4.36.0. | Execution is reported apart from proof; paper timings are out of scope |

## 3. Claims and contracts

Eight target theorems, with source lines and hashes in `registry.json`. Elaborated types are captured in A02.1.

| Theorem | What it says | Premises the caller owes |
|---|---|---|
| `ltl3ba_accepts` | a returned automaton accepts exactly the words satisfying the formula | that `ltl3ba` returned it |
| `ltl3ba_isSome` | the translator always returns one | none |
| `modelCheckFair_empty_unsat` | `.empty` means every run satisfies the property | `FiniteReach` |
| `modelCheckFair_nonEmpty_sat` | `.nonEmpty` gives a violating run whose **states** are the reported lasso | every hoisted region is `StateOnly` |
| `modelCheckFairRoutedOfStep_empty_unsat` | as above, whichever route ran | `FiniteReach`; nothing about `edgeAtom` |
| `modelCheckFairRoutedOfStep_nonEmpty_sat` | as above, whichever route ran | `hsteps`: every step atom is marked by `edgeAtom`; `FiniteReach` only on the crossing route |
| `tgbaPipeline_empty_unsat` | `.empty` means no word satisfies the formula | none |
| `tgbaPipeline_nonEmpty_sat` | `.nonEmpty` means some word does; the reported lists are **not tied** to that word | none |

All eight also assume lawful equality and hashing for the types used. The harness uses `Nat` states and `String` atoms.

**Imported commitments, separate from axioms:** a word is a function from `Nat` to valuations (Lentil's `exec`); until and release have the meanings in `Formula.directSatisfies`; a state with no step repeats forever with no edge atom; the letter at a step is the source's atoms plus the step's atoms.

Four things are reported separately and never merged: kernel acceptance, contract correspondence, executed verdict, and witness correspondence.

## 4. Independent reference

`reference.py` uses the Python standard library and shares no code with Lasso. It has no automaton, translator or component search.

**Complete method, fragment P1.** P1 is every Boolean combination of `p`, `F p`, `G p`, `G F p` and `F G p`, where `p` is a Boolean formula over the letter. Truth of such a formula on a run depends only on three things: the first edge, the set of edges ever taken, and the set taken infinitely often. On a finite graph:

- The edges a run takes infinitely often are exactly the edges of some closed walk: after some point only they occur, and each recurs.
- Conversely, if a set of edges is strongly connected and reachable, one closed walk covers it, and repeating that walk takes exactly those edges infinitely often.

So listing every reachable, strongly connected edge **set**, with every way of arriving there, covers every run. Single cycles are insufficient, and control C20 with mutant M1 shows this. Enumeration stops with an error above 14 edges.

**Bounded method, all other formulas.** Lassos of up to 6 edges are evaluated from the definitions. A violation found is decisive. Finding none is reported as `NO_VIOLATION_WITHIN_BOUND` and never as a complete verdict.

**Witnesses.** Lasso reports states, without naming the edge taken. The validator checks the initial state, each step, the closure and the violation. With parallel edges it looks for a choice that violates the property and says that the choice is its own.

## 5. Registered cases

| Set | Cases | Expected |
|---|---|---|
| C01 to C25, V1 | 26 | per case, below |
| T01 to T12, satisfiability | 12 | 5 SAT, 7 UNSAT |
| W01 to W10, witnesses for the validator | 10 | 2 valid, 8 rejected for a named reason |
| E: every 2-state system with atoms p, q, times 12 P1 formulas | 3,072 | 1,670 EMPTY, 1,402 NONEMPTY |
| P: 150 seeded systems with edge atoms, times 4 random P1 formulas | 600 | 252 EMPTY, 348 NONEMPTY |
| B: 40 of those systems, times 8 other formulas, bounded only | 320 | 134 NONEMPTY, 186 without a violation in the bound |

`EMPTY` means the property holds. The three families are generated, and their exact content is fixed by the digest in `registry.json`. Expected verdicts come from the reference and the hand-written table, before any Lasso run.

| Id | Control | Verdict | Prune route |
|---|---|---|---|
| C01, C02 | true liveness; one idle transition makes it false | EMPTY, NONEMPTY | yes |
| C03 | weak fairness excludes the starvation loop; without it this is C02 | EMPTY | yes |
| C04, C05 | same system: weak fairness is too weak, strong fairness suffices | NONEMPTY, EMPTY | yes |
| C06, V1 | impossible fairness: holds vacuously, which V1 exposes | EMPTY, EMPTY | yes |
| C07, C08 | deadlock stutters; its state label stays | NONEMPTY, EMPTY | yes |
| C09 | deadlock drops the edge atom | NONEMPTY | no |
| C10, C11, C12 | bad state unreachable; made initial; no initial state | EMPTY, NONEMPTY, EMPTY | yes |
| C13, C14 | parallel steps stay separate; a joint step is added | EMPTY, NONEMPTY | yes |
| C15 | the witness needs two parallel edges | NONEMPTY | yes |
| C16, C17 | same system: edge atom in a region falls back; as a mark it does not | NONEMPTY, NONEMPTY | no, yes |
| C18 | strong fairness as the property | NONEMPTY | no |
| C19 | C16 without the step into the trap | EMPTY | no |
| C20 | two cycles must be combined | NONEMPTY | yes |
| C21, C22, C23, C24 | until, release boundary, next, response | EMPTY, EMPTY, NONEMPTY, NONEMPTY | yes |
| C25 | C16 with its edge atom undeclared, which breaks `hsteps` | NONEMPTY | yes |

C21 and C22 are outside P1; their EMPTY rests on the hand argument in `corpus.py`. For C25 the `.empty` theorem still applies, so EMPTY would contradict it; the witness has no theorem behind it and is reported as `OUTSIDE_PREMISE`.

Harness controls (A05.5) cover a flipped verdict, an exchanged witness, a missing case and a timeout. Audit controls (A02.7) cover a theorem resting on `sorry` and one resting on an added axiom.

## 6. Checks and acceptance

`registry.json` lists 26 checks, 24 of them mandatory.

- **PASS for 001A** needs every mandatory check at PASS, and an independent replay on another machine or session by someone other than the harness author.
- **One verdict that contradicts the reference is a FAIL** and stays visible, even with every theorem accepted. The reference is then examined too, and any correction is a dated amendment beside the original result.
- TIMEOUT, UNSUPPORTED, INCONCLUSIVE and BLOCKED are reported as such, and none counts as PASS. A mandatory check in one of these states holds acceptance.
- One substantiated major finding holds acceptance.
- **Dependency assessment is UNRESOLVED in advance** (A02.4): RV-DEV-017 is unaccepted, and RV-DEV-018 is unimplemented with no table for Lean 4.36.0. The best available outcome is therefore "001A checks passed, dependency assessment unresolved", and not unqualified verification.
- Agreement on finite cases is evidence for those cases only. Nothing here covers TLA+ translation, Veil, performance, or the other Lasso routes.

## 7. Resource estimate and proposed budget

Nothing was built, so only the first group is measured.

| Quantity | Value | Basis |
|---|---|---|
| Lean 4.36.0 archive | 0.61 GB | measured: size reported by the release server |
| Source clones | under 0.02 GB | measured |
| Build closure | 127 Lasso, 8 Batteries and 6 Lentil modules, about 62,000 lines | measured: static import walk |
| Reference, all 3,992 generated cases | 11 s | measured, 2 cores |
| Unpacked toolchain | about 3.2 GB | Velvet measured 3.0 GiB for 4.35.0 |
| Build output, two evaluators | 1 to 3.5 GB | estimate |
| **Peak disk** | **5 to 7.5 GB** | sum |
| Peak memory | 4 to 8 GiB | estimate; the largest proof files exceed 3,500 lines and one raises the heartbeat limit to 4,000,000 |
| Build time, 2 cores | 0.5 to 3 h | estimate; upstream CI allows 180 min |
| Running all cases | under 30 min | estimate |

**Proposed limits, not approved:** 10 GB workspace, 16 GiB memory recommended (8 GiB minimum), 4 h build, 30 s per case, 1 h for all cases, 6 h in total, one build at a time.

**Server storage gate:** the register last reported 17 GB available on the server and keeps a 20 GB reserve. This run would need a separately approved transitional budget. Under the 10 GB floor used for TB-01 to TB-04, 17 GB leaves 7 GB, which is below the top of the estimate. A separate machine is the safer choice.

## 8. Decisions for review

1. **Scope of the entry point.** This registration targets `modelCheckFairRoutedOfStep`, as the roadmap does. `InternNat.checkFair` carries the paper's name but is marked experimental. Recommended: leave it to 001B.
2. **Limits and machine**, section 7.
3. **Paper identity.** Supply or approve a pinned PDF, so that O6 and O7 can be checked against it.
4. **Priority.** The register keeps Lasso behind the existing P0 gates, Velvet acceptance and the Veil hold. This registration changes none of them.

## 9. After authorization

The Lean driver, premise lemmas and run script are **unwritten**, because they cannot be tested without a build. If authorized, they are committed and frozen before the first registered case runs. They may not alter cases, expectations, reference, checks or limits; any such change is an amendment. Then: execute 001A once, seal the evidence, and stop at the reviewer gate.

## 10. Checking this registration

```bash
git clone -b rlt-lasso-001a https://github.com/thinkthoughts/Lasso lasso-001a && cd lasso-001a/research/rlt-lasso-001a
sha256sum -c MANIFEST.sha256
python3 -I check_registration.py            # about 15 s; needs only git and Python; run here with 3.13
```

It compares every hand-written expectation with the reference, regenerates the families against the digest, and compares the source anchors with the pinned commit. It is a consistency check by the registration's author, and says nothing about Lasso. `--cases` prints every generated case.

**Stop line:** registration only. No build, no change to upstream source, no change to Veil, no 001A execution.
