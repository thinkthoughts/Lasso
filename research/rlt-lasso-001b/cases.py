"""RLT-LASSO-001B proposed new cases. They extend the 001A corpus and use its notation.

The interned route numbers states as it meets them. N01 to N08 aim at that table: repeated and reordered initial
states, state names that differ from their numbers, and a table shared by several searches.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "rlt-lasso-001a"))
import corpus as C  # noqa: E402

p, g, tk = C.p, C.g, C.tk
RENAMED = C.S([900], {900: ["en"], 5: ["g"]}, (900, [], 900), (900, ["tk"], 5), (5, [], 900))
MIXED = C.Imp(C.Or(C.G(p), C.GF(tk)), C.GF(g))  # one fairness side and one kept side, so two searches run
KEPT = C.S([0], {0: ["p"], 1: ["p", "g"]}, *C.STALL["edges"])

# id, purpose, system, property, expected verdict
CASES = [
    ("N01", "initial state listed twice, property true", dict(C.RING, init=[0, 0]), C.GF(g), "EMPTY"),
    ("N02", "initial state listed twice, property false", dict(C.STALL, init=[0, 0]), C.GF(g), "NONEMPTY"),
    ("N03", "state names 900 and 5; ids would be 0 and 1", RENAMED, C.GF(g), "NONEMPTY"),
    ("N04", "N03 under weak fairness", RENAMED, C.Imp(C.WF(C.en, tk), C.GF(g)), "EMPTY"),
    ("N05", "only the second initial state violates", dict(C.TRAP, init=[1, 2]), C.F(g), "NONEMPTY"),
    ("N06", "same step listed twice", C.S([0], {0: ["p"]}, (0, [], 0), (0, [], 0)), C.G(p), "EMPTY"),
    ("N07", "counterexample only in the second search over a shared table", KEPT, MIXED, "NONEMPTY"),
    ("N08", "both searches of N07 find nothing", C.STALL, MIXED, "EMPTY"),
]

# id, case, stem, loop, expected validator outcome: a lasso of ids must fail where names differ from ids
WITNESSES = [
    ("X01", "N03", [900], [900, 900], "VALID_EDGE_UNIQUE"),
    ("X02", "N03", [0], [0, 0], "INVALID:initial"),
]


def to_nat(system, formula):
    """Rename atoms to numbers in sorted order, since the interned route takes atoms in Nat."""
    names = set()

    def walk(f):
        names.add(f[1]) if f[0] == "ap" else [walk(x) for x in f[1:]]

    walk(formula)
    for atoms in list(system["label"].values()) + [e[1] for e in system["edges"]]:
        names |= set(atoms)
    num = {a: i for i, a in enumerate(sorted(names))}
    ren = lambda f: ["ap", num[f[1]]] if f[0] == "ap" else [f[0]] + [ren(x) for x in f[1:]]
    return ({"init": system["init"], "label": {s: [num[a] for a in v] for s, v in system["label"].items()},
             "edges": [[s, [num[a] for a in v], t] for s, v, t in system["edges"]]}, ren(formula))
