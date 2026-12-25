# RLT-LASSO-001B proposed registration: the interned route and Veil's default

2026-12-24. **Status: PROPOSED. Unapproved, unsealed, and every check is NOT_RUN.** Execution is unauthorized. Prepared with AI assistance (Claude) for Dan Hawkley's review.

**Why it is needed.** 001A covers `modelCheckFairRoutedOfStep`, which Veil calls `fair`. At our Veil baseline `#temporal_check` runs `InternNat.checkFair` by default, which Veil calls `interned` (observation O8). By Dan's decision of 2026-12-24, 001B is mandatory before any combined Lasso–Veil acceptance claim.

**Question.** Does the route that Veil runs by default give the same verdicts as the documented one, with valid witnesses, under premises that hold where it is called?

| Name | Lasso function | Veil route |
|---|---|---|
| **Rf** | `modelCheckFairRoutedOfStep` | `fair` |
| **Ri** | `InternNat.checkFair` | `interned` |

Pins: Lasso `221eed6f`, Veil `3f76d54a`, Lean 4.36.0. Source anchors with hashes are in `proposal.json`.

## 1. Two tracks

| Track | Needs | Covers |
|---|---|---|
| **L** | Lasso only | contracts, verdicts, agreement, witnesses, trust boundary of Ri |
| **V** | a build of Veil, and its hold lifted or an exception by Dan | actual dispatch, documentation, route selection at the command |

Track L alone supports a statement about `InternNat.checkFair`. **A statement about Veil's default needs both tracks.** Veil's source stays unchanged in either; track V uses scratch modules only.

Start: after 001A has passed its own acceptance gate, and with a separate authorization for each track.

## 2. What reading the source shows

- **Shape of Ri.** It numbers system states as it meets them, runs the pruning search over numbers, and translates the lasso back. Where the prune is inapplicable it runs the same crossing as Rf. If its core gives up, it silently runs Rf.
- **Consequence for testing.** Agreement of the two verdicts is trivial whenever Ri has fallen back or crossed. Check L09 therefore reads the core's own outcome and counts crossing cases apart.
- **Upstream test.** `LassoTests/InternNat.lean` compares both routes on 300 generated systems. It checks that Ri's lasso is a real path; whether that path violates the property is left unchecked. L08 checks both.
- **Axiom guard.** The build's guard leaves the InternNat theorems out. L03 covers them.
- **O9, new observation.** `checkFair_empty_unsat` takes finite reachability as a premise for both routes, while Veil asks the user for a certificate only on route `ndfs`. For the pruning core, the lemma `check_empty_unsat` needs no such premise. The crossing and fallback paths still owe it. V06 settles what a "holds" verdict rests on at the command.

## 3. Contracts and premises

| Theorem | Says | Premises owed |
|---|---|---|
| `checkFair_empty_unsat` | `.empty` means every run satisfies the property | `FiniteReach` |
| `checkFair_nonEmpty_sat` | `.nonEmpty` gives a violating run through the reported states | `hsteps`; `FiniteReach` only when the prune is inapplicable |
| `check_empty_unsat` | the core's `.empty` means the same | a consistent table that contains the initial states |
| `check_found` | a lasso from the core is one that the pruning search of Rf reports on the numbered system | a consistent table |

Both routes also need lawful equality **and** lawful hashing of states. Ri depends on this more directly, since a state is found again by its hash. L05 shows these facts in Lean for the systems used, and K06 breaks them on purpose.

## 4. Checks

`proposal.json` has the exact wording. 21 checks, 20 mandatory.

| Topic requested | Checks |
|---|---|
| Actual default dispatch versus documented default | V01, V02, V03, V08 |
| Explicit selection of both routes | L06, L07, V02, V04 |
| Cross-route agreement; independently validated witnesses | L06 to L09, V04 |
| Soundness and completeness premises | L02, L05, V05, V06 |
| Compiler, interpreter and runtime trust boundaries | L03, L04, L10, L11, V07 |
| Negative controls; resource-limit behavior | L12, L13, V08 |

**Cases.** All of 001A's cases with their registered expectations, plus N01 to N08 in `cases.py`. Atoms are renamed to numbers, since Ri accepts only those.

| Id | Aimed at | Expected |
|---|---|---|
| N01, N02 | initial state listed twice | EMPTY, NONEMPTY |
| N03, N04 | state names that differ from their numbers | NONEMPTY, EMPTY |
| N05 | only the second initial state violates | NONEMPTY |
| N06 | the same step listed twice | EMPTY |
| N07, N08 | two searches over one shared table | NONEMPTY, EMPTY |

The reference, the validator and the corrected UNSAT rule are those of 001A, unchanged. Agreement between routes never replaces the reference: two routes that share a translator can share a mistake.

## 5. Trust boundaries

| Layer | What is trusted | Where it is examined |
|---|---|---|
| Kernel and axioms | Lean's kernel; axiom names and statements | L03, V05 |
| Dependencies beyond axiom names | open, as in A02.4 | L04, UNRESOLVED |
| Compiler substitutions | three `@[csimp]` replacements in Lasso; core Lean's own `implemented_by` and `extern` code | L10, V07 |
| Partial definitions | `partial_fixpoint` in the searches: Velvet C16 found a proved fact of this kind contradicted in execution | L09, L11, Q01 |
| Evaluators | interpreter and native code, compared with each other and with the reference | L10, V02 |
| Specialization | `@[noinline, nospecialize]` barriers in Ri exist only for compiled code | L10 |
| Veil's layer | system extraction, state constraints, result rendering, handoff between evaluators | V02, V04; otherwise outside 001B |

Upstream's own trust audit excludes core Lean by name prefix. V07 lists those prefixes, so the exclusion is visible.

## 6. Controls

**Negative**

| Id | Setup | Expected |
|---|---|---|
| K01 | one route's verdict flipped in the records | reported by L07 |
| K02 | a lasso of numbers in place of states | rejected by the validator |
| K03 | a witness attached to another case | reported by L08 |
| K04 | a fallback outcome in the records | reported by L09 |
| K05 | 001A's C25, edge atoms undeclared, on both routes | NONEMPTY; witness OUTSIDE_PREMISE |
| K06 | equal states that may hash differently | OUTSIDE_PREMISE, left out of every count |
| K07 | a theorem on `sorry`, one on an added axiom | both flagged |
| K08 | a case missing from one route | incomplete, never PASS |

**Resource limits**

| Id | Setup | Expected |
|---|---|---|
| Q01 | unbounded system `n → n+1`, property `G ¬p`, `p` nowhere | TIMEOUT or BLOCKED (memory limit) |
| Q02 | stub that sleeps past the limit | TIMEOUT |
| Q03 | stub that allocates past the limit | BLOCKED (memory limit) |
| Q04 | stub that exits 0 without a result | BLOCKED |

Q01 matters most. The search cannot finish, so **any verdict there is a major finding**, "holds" above all: it would show a non-terminating search executed as if it had returned.

## 7. Verdict rules

- Status words and the independent-replay requirement are those of 001A.
- A verdict that contradicts the reference is a FAIL for that route. A disagreement between routes is a FAIL for L07 and stays open until the reference shows which route is wrong.
- **O8 by itself stays a documentation finding.** It becomes a correctness finding only through a wrong verdict, an invalid witness, or a theorem premise that fails where the default route is called.
- A difference in explored counts, or two different valid witnesses, is an observation.
- **A combined Lasso–Veil claim needs all of:** 001A accepted, both 001B tracks accepted, and Veil's own verification under RLT-VEIL-001 for the parts named in the claim. With A02.4 and L04 unresolved, it also carries that qualification.

## 8. Resources

- **Track L:** proposed under the limits approved for 001A (10 GB, six hours, separate machine), as a run with its own budget. This is unapproved.
- **Track V: unmeasured.** Veil adds Loom, lean-smt, cvc5 and widget packages, and its Lake file can fetch prebuilt releases. I give no estimate. Sizing needs its own approval, and prebuilt Lasso or Veil artifacts would have to be excluded or declared.

## 9. Decisions for review

1. **Approve, change or reject this scope.** On approval it is sealed as the 001B registration.
2. **Roadmap items.** The roadmap's 001B also lists fairness normalization and hoisting, further pruning-versus-crossing work and reviewer-made mutants. Recommended: move them to a later phase, so that 001B stays the gate for the combined claim.
3. **Track V and the Veil hold.** Either lift the hold when the time comes, or grant an exception limited to V01 to V08.
4. **Budget** for track L, and whether to size track V.

## 10. Checking this proposal

```bash
cd research/rlt-lasso-001b
sha256sum -c MANIFEST.sha256
python3 -I check_proposal.py                 # sealed files, new cases, anchors in Lasso, statuses
python3 -I check_proposal.py --veil CLONE    # also the eight Veil anchors
```

It runs no Lean and says nothing about Lasso or Veil.

**Stop line:** proposal only.
