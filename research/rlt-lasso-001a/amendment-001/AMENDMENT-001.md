# RLT-LASSO-001A amendment 001

2026-12-24. **Status: PROPOSED FOR REVIEW.** It amends registration `e3ad87d28778af243e34c7e58725f96b48689f03`. All seven files of that commit under `plans/` and `research/` stay byte-identical, and **every registered expectation is unchanged**. All 26 checks remain NOT_RUN, and execution remains unauthorized. Prepared with AI assistance (Claude) for Dan Hawkley's review.

Where this page and `REGISTRATION.md` differ, this page applies. `amendment.json` holds the same facts for tools.

## 1. Paper pinned; O6 and O7 checked

| | |
|---|---|
| File | <https://verse-lab.org/papers/lasso.pdf>, 24 pages, 635,812 bytes |
| SHA-256 | `8fa8386c908571004f0fd180ed242a3c7df3f19972db49f3a88e948681054572` |
| Dates | created 2026-12-23 20:51 (UTC-7); server's last change 2026-12-24 09:06 UTC; retrieved 2026-12-25 06:33 UTC |

The PDF itself is left out of the repository. The lab's address serves a draft that can change, so a copy with another hash is another version and needs a new comparison.

**O6: confirmed in substance, with one correction.**

- Confirmed: Fig. 5 (p. 11) is captioned as simplified. Its two theorems take only the checker's result as a premise, without finite reachability or the state-only condition.
- Confirmed: finiteness is stated on pp. 1 and 2. Sec. 4.2 (p. 10) is broader and speaks of any system. The Lean theorems, with their premises, remain the registered claims.
- Added: Fig. 5 relates the lasso to the run by `isEquiv`. The Lean theorems relate the **states** only, so section 4 of the registration stands: edges are reconstructed by the validator.
- **Corrected:** O6 tied the paper's name `checkFair` to `InternNat.checkFair`. The better match is Veil's own `checkFair`, which wraps `modelCheckFairRoutedOfStep`. The paper's description of its shipped route `fair` (p. 15), a choice between prune and crossing, fits that function too. The registered route R1 is therefore the paper's route, as far as names and description show.

**O7: confirmed.** Sec. 4.3 (pp. 10 and 11) gives Lean's three axioms and its kernel as the trusted base. A search of the full text found no discussion of Lean's compiler, interpreter or runtime. The versions paragraph (p. 12) gives Veil on Lean 4.32.0. The paper gives no Lasso commit.

## 2. Satisfiability checker corrected

**Defect.** `check_registration.py` reported UNSAT whenever its search over lassos of up to 6 edges found no witness. The same step turned an unrefuted property into EMPTY for C21 and C22. That contradicts section 4 of the registration, where the bounded method never gives a complete verdict. Control K1 shows the effect: a formula whose shortest witness is longer than the bound is satisfiable, and the old rule calls it UNSAT.

**Correction.** `check_amendment.py` returns UNDETERMINED in that situation. UNSAT or EMPTY now needs a recorded basis that the checker applies itself. All registered expectations hold under the corrected rule.

| Case | Formula | Basis | Reason |
|---|---|---|---|
| T02 | `ff` | complete method | holds nowhere |
| T04 | `GF a ∧ FG ¬a` | complete method | `a` would recur after its last occurrence |
| T05 | `G a ∧ F ¬a` | complete method | `a` everywhere, and missing somewhere |
| T07 | `(a U b) ∧ G ¬b` | until needs its goal: `F b ∧ G ¬b` has no model | `b` must occur, and never does |
| T09 | `(a R b) ∧ ¬b` | release holds now: `b ∧ ¬b` has no model | `b` is required at position 0 |
| T10 | `X a ∧ X ¬a` | shift by one step: `a ∧ ¬a` has no model | one position, two opposite demands |
| T12 | `¬(G a → GF a)` | complete method | `G a` implies `GF a` |
| C21, C22 | until and release on `RELEASE` | the system has exactly one run | that run is evaluated directly |

The complete method is the P1 enumeration of the registration, section 4, on a system that offers every word over `a` and `b`. The three rewriting rules replace a conjunct by a weaker formula, or shift all of them by one step; if the result has no model, neither has the original. These rule arguments are by hand and short enough to review here.

**Reach.** The original script gave the right answers for its cases on insufficient grounds, and it stays in place as part of the record. Family B was already reported as `NO_VIOLATION_WITHIN_BOUND` and keeps check A03.3. The generated corpus and its digest are unchanged.

## 3. `InternNat.checkFair` deferred to 001B

Decision recorded: the function and its two theorems belong to 001B. **001A makes no statement about them.**

**New fact for review (O8).** At our Veil baseline (`3f76d54a8def`), `#temporal_check` uses this route by default: `Veil/Frontend/DSL/Module/Elaborators/Core.lean`, line 550, sets `route := .interned`, which calls `InternNat.checkFair`. The command's own documentation names `fair` as the default. My earlier recommendation to defer rested on the word "experimental" in Lasso's source and was made without this fact.

Consequence: 001A covers the route that the paper describes and that Veil calls `fair`. A 001A result would say nothing direct about what `#temporal_check` runs by default at that baseline. This was read from the source; Veil is unchanged and its hold stands.

## 4. Resources: conditional approval

Recorded from Dan Hawkley, 2026-12-24:

| Limit | Value |
|---|---|
| Workspace | 10 GB |
| Whole run | 6 hours |
| Machine | a separate machine |

- **Conditions:** all three hold together. Passing a limit stops the run, keeps the evidence, and gives TIMEOUT or BLOCKED.
- **How the limits are read, for confirmation:** 10 GB includes the toolchain. Six hours run from the first download to sealed evidence and include both evaluators.
- **Before the run:** the machine's identity, free disk and memory are recorded. The existing server stays outside this approval, and its storage budgets are untouched.
- **Still proposals:** memory, build time, time per case and time for all cases, as registered. They apply inside the approved totals.
- **This approves resources only.** Execution needs its own authorization.

## 5. Unchanged

- **Dependency assessment stays UNRESOLVED** (A02.4). RV-DEV-017 awaits a scope-qualified independent acceptance, and RV-DEV-018 is unimplemented with no table for Lean 4.36.0. The best available outcome remains "001A checks passed, dependency assessment unresolved".
- **Priority gates stand** as in the priority register, revision 33: the P0 gates, Velvet acceptance and the Veil hold. Lasso stays P2 on HOLD.
- Pins, claims, cases, acceptance criteria and the independent-replay requirement stay as registered.

## 6. Checking this amendment

```bash
cd research/rlt-lasso-001a/amendment-001
sha256sum -c MANIFEST.sha256
python3 -I check_amendment.py                      # about 10 s
python3 -I check_amendment.py --paper lasso.pdf    # also compares your copy of the paper
```

The check compares the registered files with `e3ad87d`, recomputes every named case under the corrected rule, and runs controls K1 to K6 on the checker itself. It runs no Lean and says nothing about Lasso.

**Stop line:** amendment only. No Lean build and no 001A execution. Next: Dan's review.
