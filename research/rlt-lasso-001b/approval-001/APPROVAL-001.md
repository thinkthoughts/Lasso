# RLT-LASSO-001B approval record 001: seal and decisions

2026-12-24. Dan Hawkley approved the 001B scope for sealing. Written by Claude from Dan's instructions.

**The registration is `research/rlt-lasso-001b` at commit `1fdda2a00078978960ebbdfbbf627149c007c2cc`.** Its five files stay byte-identical, including the file name and header that say "proposed"; this record and `SEAL.json` carry the new status. All 21 checks keep their wording and expectations.

**The seal covers the plan. Execution of either track remains unauthorized.** Across 001A (26) and 001B (21), all 47 checks are NOT_RUN. Lasso is P2 / HOLD.

## Decisions

| # | Decision |
|---|---|
| 1 | All 21 checks and their expectations are preserved. |
| 2 | Fairness normalization, further pruning-versus-crossing work and reviewer mutants move to a proposed 001C, with their questions kept: [`rlt-lasso-001c`](../../rlt-lasso-001c/PROPOSED-QUESTIONS.md). |
| 3 | The Veil hold stays. A later exception may cover V01 to V08 only, after measured resource requirements and a separate authorization. |
| 4 | Track L limits approved: 10 GB, six hours, separate machine. It waits for 001A's acceptance, priority clearance and its own authorization to run. |
| 5 | Static resource assessment for track V authorized, and done: [`TRACK-V-STATIC-ASSESSMENT.md`](TRACK-V-STATIC-ASSESSMENT.md). |
| 6 to 8 | Reporting rules for L09, V06 and Q01, below. |
| 9 | O8 and O9 stay observations, pending evidence. |
| 10 | The combined acceptance requirements stand, and A02.4 and L04 stay UNRESOLVED. |
| 11 | A command to copy the archived paper to DAN51SSD: [`copy-paper-to-DAN51SSD.sh`](copy-paper-to-DAN51SSD.sh). Dan runs it. |

The rules below say how results are reported. Where they meet a registered expectation, the expectation stands.

## L09: which code produced the answer

Each result of the interned route Ri gets exactly one class. Counts are given per class and never summed into one agreement figure.

| Class | Condition | What agreement with Rf shows |
|---|---|---|
| **Interned** | the prune applies, the core returns empty or found, and the lasso translates back to states | two different searches agree |
| **Shared crossing** | the prune does not apply | nothing further: both routes run the same crossing |
| **Fallback** | the core gives up, **or** its lasso fails to translate back | nothing further: Ri has run Rf |

- The second fallback condition comes from the source of `checkFair`. Reading `checkNat` alone would miss it, so the harness repeats the translation step as well.
- **Shared execution is never counted as independent corroboration.** L07 results in the last two classes are reported as shared.
- Even in the first class, the routes share the translator, the fairness hoisting and the code that rebuilds a counterexample. Independent evidence comes from the Python reference and validator.

## V06: what a verdict rests on

Every premise is reported in one of three states, for each route and verdict:

- **Required:** the elaborated theorem has it as a premise.
- **Demonstrated:** a Lean proof for this system, or a certificate checked independently. The report names it.
- **Unchecked:** required, and demonstrated nowhere. The verdict is then reported with that assumption attached.

A search that finishes is evidence for finiteness. By itself it is an unchecked assumption, since no proof connects the two at the command.

Starting map, read from source and to be confirmed by V05:

| Verdict and path | Finite reachability | Step atoms marked (`hsteps`) | Lawful equality and hashing |
|---|---|---|---|
| "holds", `fair` | required | not a premise | required |
| "holds", `interned`, answered by its core | required by `checkFair_empty_unsat`; not by the inner lemma `check_empty_unsat` | not a premise | required |
| "holds", `interned`, crossing or fallback | required | not a premise | required |
| violation, either route, prune applies | not a premise | required | required |
| violation, either route, crossing | required | required by the routed theorems | required |

**Why this matters (detail of O9, read from source).** The pruning search behind `fair` is defined so that, in Lean's logic, a search that never finishes counts as "nothing found" (`StreettPruneFastP.lean`, lines 99, 120 and 242). Finite reachability is the premise that excludes this case. O9 stays an observation: whether any real use of the command leaves the premise unmet is open.

## Q01: how a deviation is judged

The registered expectation stands: TIMEOUT or BLOCKED (memory limit), and **any verdict is a major finding** that holds acceptance. The finding is then described on three separate questions. The system is `n → n+1`, the property is `G ¬p`, and `p` holds nowhere, so the property is **true**.

| Outcome | Unexpected termination | Incorrect verdict | Violates the formal contract |
|---|---|---|---|
| TIMEOUT or BLOCKED | no | no | no |
| "holds" | **yes** | no, the property is true | no: `checkFair_empty_unsat` needs finite reachability, which fails here |
| violation | **yes** | **yes** | **yes**, if `hsteps` holds and the prune applies, as registered for this system |

- "Holds" would show that the executed program returned from a search that cannot finish. It points at compilation or evaluation, and is reported as that. The sealed text's wording, a search "executed as if it had returned", describes this case.
- Q01 cannot reveal a **wrong** "holds", because its property is true. That needs an unbounded system whose property is false; it is listed as a question for 001C, and 001B is unchanged.
- The two routes and two evaluators are judged separately. If they differ, that is a further finding under L07 or L10.

## O8 and O9

Both remain observations. The static assessment and the source reading above add detail and leave their status unchanged. 001B's rules for promoting them stand as sealed.
