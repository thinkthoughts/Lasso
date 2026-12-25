"""RLT-LASSO-001A amendment 001: consistency check with a sound rule for "no witness found".

Replaces the T and C21/C22 comparisons of ../check_registration.py, which read a bounded search that found
nothing as UNSAT (T) or EMPTY (C21, C22). Here such a search yields UNDETERMINED. A negative answer needs a basis:

COMPLETE      the property is in fragment P1, where reference.decide is complete
SINGLE_RUN    the system has exactly one run, so evaluating that run settles the property
U_NEEDS_GOAL  f U g entails F g; the weaker formula is in P1 and has no model
R_HOLDS_NOW   f R g entails g at the current position; likewise
NEXT_SHIFT    a conjunction of X-formulas has a model exactly when the conjunction of their bodies has one

Runs no Lean and no Lasso. Usage: python3 -I check_amendment.py [--paper lasso.pdf]
"""
import hashlib
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE))
sys.dont_write_bytecode = True
import corpus as C  # noqa: E402
import reference as R  # noqa: E402

BOUND = 6
WORDS = R.System(C.S([0], {0: []}, *[(0, x, 0) for x in ([], ["a"], ["b"], ["a", "b"])]))  # every word over a, b


def atoms(f):
    return {f[1]} if f[0] == "ap" else set().union(*[atoms(g) for g in f[1:]])


def conjuncts(f):
    return conjuncts(f[1]) + conjuncts(f[2]) if f[0] == "and" else [f]


def conjoin(fs):
    out = fs[0]
    for f in fs[1:]:
        out = ["and", out, f]
    return out


def weaken(rule, f):
    """A formula that has a model whenever f has one, or None if the rule does not apply."""
    cs = conjuncts(f)
    if rule == "COMPLETE":
        return f
    if rule == "U_NEEDS_GOAL" and any(c[0] == "U" for c in cs):
        return conjoin([["F", c[2]] if c[0] == "U" else c for c in cs])
    if rule == "R_HOLDS_NOW" and any(c[0] == "R" for c in cs):
        return conjoin([c[2] if c[0] == "R" else c for c in cs])
    if rule == "NEXT_SHIFT" and all(c[0] == "X" for c in cs):
        return conjoin([c[1] for c in cs])
    return None


def satisfiable(f, rule=None):
    """SAT with a checked witness, UNSAT with a basis, otherwise UNDETERMINED."""
    assert atoms(f) <= {"a", "b"}, "WORDS offers letters over a and b only"
    found, lasso = R.search(WORDS, C.N(f), BOUND)
    if lasso:
        stem, loop = lasso
        assert R.word(f, [WORDS.letters[i] for i in stem + loop], len(stem))
        return "SAT"
    g = weaken(rule, f)
    if g is not None and R.in_p1(g) and R.decide(WORDS, C.N(g))[0] == "HOLDS":
        return "UNSAT"
    return "UNDETERMINED"


def property_verdict(sys_, f, basis=None):
    if R.in_p1(f):
        return {"HOLDS": "EMPTY", "VIOLATED": "NONEMPTY"}[R.decide(sys_, f)[0]]
    if R.search(sys_, f, BOUND)[0] == "VIOLATED":
        return "NONEMPTY"
    if basis == "SINGLE_RUN" and len(sys_.init) == 1 and all(len(o) == 1 for o in sys_.out.values()):
        s, run, at = sys_.init[0], [], {}
        while s not in at:
            at[s] = len(run)
            run.append(sys_.out[s][0])
            s = sys_.edges[run[-1]][2]
        return "EMPTY" if R.word(f, [sys_.letters[i] for i in run], at[s]) else "NONEMPTY"
    return "UNDETERMINED"


def main():
    am = json.loads((HERE / "amendment.json").read_text())
    just = {k: v["basis"] for k, v in am["justifications"].items()}
    bad, count = [], 0

    def expect(what, got, want):
        nonlocal count
        count += 1
        if got != want:
            bad.append(f"{what}: got {got}, expected {want}")

    git = lambda *a: subprocess.check_output(["git", "-C", str(BASE), *a])
    top = pathlib.Path(git("rev-parse", "--show-toplevel").decode().strip())
    kept = git("ls-tree", "-r", "--name-only", "--full-tree", am["amends"], "plans", "research").decode().split()
    expect("registered files found", len(kept), 7)
    for name in kept:
        expect("unchanged since registration: " + name, (top / name).read_bytes(), git("show", f"{am['amends']}:{name}"))

    for tid, f, want, _ in C.SAT:
        expect(tid, satisfiable(f, just.get(tid)), want)
    for cid, _, d, f, want, _, _ in C.CONTROLS + [C.MISDECLARED, C.VACUITY]:
        expect(cid, property_verdict(R.System(d), f, just.get(cid)), want)
    needed = {t for t, _, want, _ in C.SAT if want == "UNSAT"} | {
        c for c, _, _, f, want, _, _ in C.CONTROLS if want == "EMPTY" and not R.in_p1(f)}
    expect("every negative answer that needs a justification has one, and no other", set(just), needed)

    # Controls on this checker
    x = lambda n, f: f if n == 0 else ["X", x(n - 1, f)]
    late = conjoin([x(i, C.N(C.a)) for i in range(7)] + [x(7, C.a)])  # a holds first at position 7
    expect("K1 the registered rule calls a satisfiable formula UNSAT",
           R.search(WORDS, C.N(late), BOUND)[0], "NO_VIOLATION_WITHIN_BOUND")
    expect("K1 this checker leaves it open", satisfiable(late), "UNDETERMINED")
    expect("K1 a longer word satisfies it", R.word(late, [frozenset()] * 7 + [frozenset("a")], 7), True)
    sat = {t: f for t, f, _, _ in C.SAT}
    for tid in ("T07", "T09", "T10"):
        expect(f"K2 {tid} without its justification", satisfiable(sat[tid]), "UNDETERMINED")
        expect(f"K2 {tid} claimed COMPLETE", satisfiable(sat[tid], "COMPLETE"), "UNDETERMINED")
    expect("K3 rule that does not apply", satisfiable(sat["T09"], "U_NEEDS_GOAL"), "UNDETERMINED")
    expect("K4 the weaker form of satisfiable T08 has a model",
           R.decide(WORDS, C.N(weaken("R_HOLDS_NOW", sat["T08"])))[0], "VIOLATED")
    named = {c[0]: c for c in C.CONTROLS}
    expect("K5 C21 without its justification", property_verdict(R.System(C.RELEASE), named["C21"][3]), "UNDETERMINED")
    expect("K6 SINGLE_RUN on a branching system",
           property_verdict(R.System(C.STALL), ["R", ["ff"], C.Or(C.en, C.g)], "SINGLE_RUN"), "UNDETERMINED")

    expect("no authorization to execute", am["execution_authorized"], False)
    expect("dependency assessment", am["dependency_assessment"], "UNRESOLVED")
    expect("changed expectations", am["changed_expectations"], [])
    if "--paper" in sys.argv:
        pdf = pathlib.Path(sys.argv[sys.argv.index("--paper") + 1]).read_bytes()
        expect("paper", (hashlib.sha256(pdf).hexdigest(), len(pdf)), (am["paper"]["sha256"], am["paper"]["bytes"]))
    print("\n".join(bad) if bad else f"amendment 001 consistent: {count} checks")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
