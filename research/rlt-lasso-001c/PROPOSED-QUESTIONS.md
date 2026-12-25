# RLT-LASSO-001C: proposed research questions

2026-12-24. **Status: PROPOSED. A list of questions only:** no registration, checks, budget or authorization. By Dan Hawkley's decision of 2026-12-24, part 1 moved here from the roadmap's 001B. The roadmap stays byte-identical.

## Part 1: moved from 001B

**Fairness normalization and hoisting**
1. Does the fair normal form keep a property's meaning on concrete systems, judged by the independent reference?
2. Does hoisting take out exactly the fairness parts, also after rewriting and when only one side of a disjunction can be hoisted?

**Pruning versus crossing**
3. Do both searches agree wherever both apply, including edge-label cases and alternate routes?
4. Is the route decision right: does the prune run only where its theorem's premises hold?
5. Do both hold up under a broader bounded adversarial suite?

**Reviewer-made mutants**
6. Do mutants written by an independent reviewer, unseen by the harness author, get caught? By which check?
7. Which survive, and does each survivor show an equivalent change or a gap?

**Paper to source**
8. Which statements of the pinned paper correspond to the source, before any broad correctness claim? The roadmap ties this to the items above, so it moves with them.

## Part 2: the roadmap's existing 001C, kept

9. Do genuine pinned OxiLean and Nanoda accept selected Lean exports, where compatible? Backend assumptions, unsupported cases and timeouts are reported separately, and genuine backends are never replaced by mocks. This requires the applicable RLT-RV identity and dependency corrections, or an explicit scope qualification.

## Added while recording the 001B decisions

10. On an unbounded system whose property is **false**, can either route report "holds"? Q01 in 001B uses a true property and cannot show this.

## For review

- Parts 1 and 2 are different kinds of work. Recommended: register them as separate stages under 001C, so that neither waits for the other.
- 001C is outside the gate for a combined Lasso–Veil claim, which 001B's sealed rules define.
