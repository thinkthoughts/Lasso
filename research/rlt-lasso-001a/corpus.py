"""RLT-LASSO-001A registered cases: named controls, generated families, satisfiability formulas, witness mutants.

Expected outcomes of named cases are written by hand here; check_registration.py compares them with reference.py.
"""
import hashlib

ap = lambda a: ["ap", a]
N = lambda f: ["not", f]
And = lambda f, g: ["and", f, g]
Or = lambda f, g: ["or", f, g]
Imp = lambda f, g: ["imp", f, g]
F = lambda f: ["F", f]
G = lambda f: ["G", f]
GF = lambda f: G(F(f))
FG = lambda f: F(G(f))
WF = lambda e, t: Imp(FG(e), GF(t))
SF = lambda e, t: Imp(GF(e), GF(t))
p, q, g, en, tk, a, r = map(ap, ["p", "q", "g", "en", "tk", "a", "r"])


def S(init, label, *edges):
    return {"init": init, "label": label, "edges": [list(e) for e in edges]}


RING = S([0], {0: ["en"], 1: ["g"]}, (0, ["tk"], 1), (1, [], 0))
STALL = S([0], {0: ["en"], 1: ["g"]}, (0, [], 0), (0, ["tk"], 1), (1, [], 0))
FLICKER = S([0], {0: ["en"], 1: [], 2: ["g"]}, (0, [], 1), (1, [], 0), (0, ["tk"], 2), (2, [], 0))
STOP = S([0], {0: ["p"], 1: ["q"]}, (0, ["a"], 1))
ISLAND = S([0], {0: [], 1: ["p"]}, (0, [], 0), (1, [], 1))
PAR = S([0], {0: []}, (0, ["r"], 0), (0, ["g"], 0))
JOINT = S([0], {0: []}, (0, ["r"], 0), (0, ["g"], 0), (0, ["r", "g"], 0))
TRAP = S([0], {0: [], 1: ["g"], 2: []}, (0, ["tk"], 2), (0, [], 1), (1, [], 1), (2, ["tk"], 2))
EIGHT = S([0], {0: [], 1: ["p"], 2: ["q"]}, (0, [], 1), (1, [], 0), (0, [], 2), (2, [], 0))
RELEASE = S([0], {0: ["q"], 1: ["p", "q"], 2: []}, (0, [], 1), (1, [], 2), (2, [], 2))

# id, purpose, system, property, expected verdict, expected pruneApplicable (None: recorded, no prediction), note
CONTROLS = [
    ("C01", "true liveness", RING, GF(g), "EMPTY", True, ""),
    ("C02", "false liveness; C01 plus one idle transition", STALL, GF(g), "NONEMPTY", True, "starvation loop at 0"),
    ("C03", "weak fairness added to C02", STALL, Imp(WF(en, tk), GF(g)), "EMPTY", True, "removing it gives C02"),
    ("C04", "weak fairness too weak", FLICKER, Imp(WF(en, tk), GF(g)), "NONEMPTY", True, "en holds only every other step"),
    ("C05", "strong fairness suffices", FLICKER, Imp(SF(en, tk), GF(g)), "EMPTY", True, "same system as C04"),
    ("C06", "impossible fairness", STALL, Imp(GF(ap("never")), GF(g)), "EMPTY", True, "VACUOUS by V1; correct behaviour, not a defect"),
    ("C07", "deadlock stutters", STOP, GF(p), "NONEMPTY", True, "the run stays in 1"),
    ("C08", "deadlock keeps state labels", STOP, FG(q), "EMPTY", True, ""),
    ("C09", "deadlock drops edge atoms", STOP, GF(a), "NONEMPTY", False, "the negation hoists a region over an edge atom"),
    ("C10", "unreachable bad state", ISLAND, G(N(p)), "EMPTY", True, ""),
    ("C11", "altered initial state", dict(ISLAND, init=[1]), G(N(p)), "NONEMPTY", True, "C10 with init 1"),
    ("C12", "no initial state", dict(ISLAND, init=[]), G(N(p)), "EMPTY", True, "no runs, so vacuous"),
    ("C13", "parallel steps are not merged", PAR, G(N(And(r, g))), "EMPTY", True, ""),
    ("C14", "one step carrying both atoms", JOINT, G(N(And(r, g))), "NONEMPTY", True, "C13 plus one edge"),
    ("C15", "witness needs two parallel edges", PAR, N(And(GF(r), GF(g))), "NONEMPTY", True, "states alone cannot name the edges"),
    ("C16", "crossing fallback", TRAP, Imp(FG(tk), F(g)), "NONEMPTY", False, "region over an edge atom"),
    ("C17", "same atoms without fallback", TRAP, Imp(GF(tk), F(g)), "NONEMPTY", True, "edge atom only as a mark"),
    ("C18", "strong fairness as the property", FLICKER, SF(en, tk), "NONEMPTY", False, "route named in the paper's discussion"),
    ("C19", "missing transition", S([0], TRAP["label"], *[e for e in TRAP["edges"] if e != [0, ["tk"], 2]]),
     Imp(FG(tk), F(g)), "EMPTY", False, "C16 without the step into the trap"),
    ("C20", "two cycles must be combined", EIGHT, N(And(GF(p), GF(q))), "NONEMPTY", True, "a search over simple cycles misses it"),
    ("C21", "until, true", RELEASE, ["U", q, And(p, q)], "EMPTY", True, "outside P1; by hand: q at 0, p and q at 1"),
    ("C22", "strict release boundary", RELEASE, ["R", p, q], "EMPTY", True, "outside P1; by hand: q through the step where p holds"),
    ("C23", "next, false", RELEASE, ["X", N(p)], "NONEMPTY", True, "outside P1"),
    ("C24", "response, false", STALL, G(Imp(en, F(g))), "NONEMPTY", True, "outside P1"),
]
# C25: C16 with edgeAtom declared false everywhere. The premise hsteps then fails, so no .nonEmpty theorem applies.
MISDECLARED = ("C25", "misdeclared edge atoms", TRAP, Imp(FG(tk), F(g)), "NONEMPTY", True,
               "the .empty theorem asks nothing of edgeAtom, so EMPTY would contradict it; the witness is OUTSIDE_PREMISE")
# V1: the assumption of C06 has no run at all, checked by asking whether its negation holds
VACUITY = ("V1", "C06 assumption is unsatisfiable in the system", STALL, N(GF(ap("never"))), "EMPTY", True, "")

# id, control whose system and property apply, stem, loop, expected validator outcome
WITNESSES = [
    ("W01", "C02", [0], [0, 0], "VALID_EDGE_UNIQUE"),
    ("W02", "C15", [0], [0, 0], "VALID_EDGE_CHOSEN"),
    ("W03", "C02", [1, 0], [0, 0], "INVALID:initial"),
    ("W04", "C16", [0, 2, 1], [1, 1], "INVALID:step"),
    ("W05", "C04", [0], [0, 0, 1, 1], "INVALID:step"),
    ("W06", "C16", [0], [0, 0, 2], "INVALID:closure"),
    ("W07", "C02", [0], [0, 0, 1], "INVALID:satisfies"),
    ("W08", "C03", [0], [0, 0], "INVALID:satisfies"),
    ("W09", "C02", [0], [0], "INVALID:shape"),
    ("W10", "C04", [0, 1], [0, 0, 1], "INVALID:join"),
]

# id, formula, expected, reason. Judged on the one-state system that offers every letter over {a, b}.
b = ap("b")
SAT = [
    ("T01", ["tt"], "SAT", ""), ("T02", ["ff"], "UNSAT", ""),
    ("T03", And(GF(a), GF(N(a))), "SAT", "README example"), ("T04", And(GF(a), FG(N(a))), "UNSAT", ""),
    ("T05", And(G(a), F(N(a))), "UNSAT", ""), ("T06", And(FG(a), F(N(a))), "SAT", ""),
    ("T07", And(["U", a, b], G(N(b))), "UNSAT", "until needs b"), ("T08", And(["R", a, b], F(N(b))), "SAT", ""),
    ("T09", And(["R", a, b], N(b)), "UNSAT", "release needs b at 0"), ("T10", And(["X", a], ["X", N(a)]), "UNSAT", "one next letter"),
    ("T11", And(N(a), ["X", a]), "SAT", ""), ("T12", N(Imp(G(a), GF(a))), "UNSAT", "G a implies G F a"),
]


class Stream:
    """SHA-256 in counter mode, so the corpus does not depend on a library's random generator."""

    def __init__(self, seed):
        self.seed, self.n = seed, 0

    def below(self, k):
        self.n += 1
        return int.from_bytes(hashlib.sha256(f"{self.seed}:{self.n}".encode()).digest()[:8], "big") % k

    def pick(self, xs):
        return xs[self.below(len(xs))]

    def subset(self, xs):
        return [x for x in xs if self.below(2)]


E_FORMULAS = [p, F(p), G(p), GF(p), FG(p), Imp(GF(p), GF(q)), Imp(FG(p), GF(q)), Imp(GF(p), FG(q)),
              Or(G(p), F(q)), And(GF(p), GF(q)), Imp(p, GF(q)), ["iff", GF(p), FG(q)]]
B_FORMULAS = [G(Imp(p, F(q))), ["U", p, q], ["R", p, q], ["X", p], G(Imp(p, ["X", q])), F(And(p, ["X", q])),
              Imp(GF(a), G(Imp(p, F(q)))), G(["U", p, Or(q, b)])]


def exhaustive():
    """Every 2-state system with state atoms p, q, at most one edge per ordered pair, no edge atoms, initial state 0."""
    pairs = [(0, 0), (0, 1), (1, 0), (1, 1)]
    subsets = [[], ["p"], ["q"], ["p", "q"]]
    for m in range(16):
        for l0 in subsets:
            for l1 in subsets:
                yield S([0], {0: l0, 1: l1}, *[(s, [], t) for i, (s, t) in enumerate(pairs) if m >> i & 1])


def random_systems(count=150, seed="RLT-LASSO-001A/20261224"):
    """2 to 4 states, 3 to 7 distinct labelled edges with edge atoms a, b, so parallel edges occur."""
    st = Stream(seed)
    for _ in range(count):
        n = 2 + st.below(3)
        want, edges = 3 + st.below(5), []
        while len(edges) < want:
            e = (st.below(n), st.subset(["a", "b"]), st.below(n))
            if e not in edges:
                edges.append(e)
        yield S([0], {s: st.subset(["p", "q"]) for s in range(n)}, *edges), st


def random_p1(st, depth=3):
    if depth == 0 or st.below(4) == 0:
        letter = st.pick([p, q, a, b, N(p), N(a), Or(p, a), And(q, N(b))])
        return st.pick([lambda x: x, F, G, GF, FG, GF, FG])(letter)
    op = st.pick(["and", "or", "imp", "imp", "not"])
    return N(random_p1(st, depth - 1)) if op == "not" else [op, random_p1(st, depth - 1), random_p1(st, depth - 1)]


def families():
    """(case id, family, system, formula). E and P are judged completely; B only within the bound."""
    for i, s in enumerate(exhaustive()):
        for j, f in enumerate(E_FORMULAS):
            yield f"E{i:03}.{j:02}", "E", s, f
    for i, (s, st) in enumerate(random_systems()):
        for j in range(4):
            yield f"P{i:03}.{j}", "P", s, random_p1(st)
        if i < 40:
            for j, f in enumerate(B_FORMULAS):
                yield f"B{i:03}.{j}", "B", s, f
