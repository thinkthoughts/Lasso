"""RLT-LASSO-001A independent reference. Standard library only; shares no code with Lasso and never calls it.

System: {"init": [state], "label": {state: [atom]}, "edges": [[source, [atom], target]]}. Parallel edges are distinct.
A state with no edge gets one self-loop with no edge atoms. The letter read on a step is the source state's
atoms together with that step's atoms. A property holds when every infinite run from an initial state satisfies it.

Formulas are nested lists: ["tt"] ["ff"] ["ap",a] ["not",f] ["and",f,g] ["or",f,g] ["imp",f,g] ["iff",f,g]
["X",f] ["U",f,g] ["R",f,g] ["F",f] ["G",f].

decide()   complete for fragment P1: Boolean combinations of p, F p, G p, G F p, F G p, with p over letters.
search()   any formula, but only lassos up to a bound: a violation is decisive, absence of one is not a proof.
validate() judges a reported state-only lasso against the same semantics.
README of the completeness argument: REGISTRATION.md, section 4.
"""
from itertools import product

BOOL = {"tt", "ff", "ap", "not", "and", "or", "imp", "iff"}


def propositional(f):
    return f[0] in BOOL and all(propositional(g) for g in f[1:] if isinstance(g, list))


def combine(op, v):
    return {"tt": lambda: True, "ff": lambda: False, "not": lambda: not v[0], "and": lambda: v[0] and v[1],
            "or": lambda: v[0] or v[1], "imp": lambda: not v[0] or v[1], "iff": lambda: v[0] == v[1]}[op]()


def holds(f, letter):
    return f[1] in letter if f[0] == "ap" else combine(f[0], [holds(g, letter) for g in f[1:]])


def in_p1(f):
    if propositional(f):
        return True
    if f[0] in "FG":
        g = f[1]
        return propositional(g) or (g[0] in "FG" and g[0] != f[0] and propositional(g[1]))
    return f[0] in BOOL and all(in_p1(g) for g in f[1:])


class System:
    def __init__(self, d):
        self.init = list(d["init"])
        self.label = {int(k): frozenset(v) for k, v in d["label"].items()}
        edges = [(s, frozenset(a), t) for s, a, t in d["edges"]]
        states = set(self.init) | set(self.label) | {e[0] for e in edges} | {e[2] for e in edges}
        edges += [(s, frozenset(), s) for s in sorted(states) if all(e[0] != s for e in edges)]
        seen, todo = set(self.init), list(self.init)
        while todo:
            s = todo.pop()
            for e in edges:
                if e[0] == s and e[2] not in seen:
                    seen.add(e[2])
                    todo.append(e[2])
        self.edges = [e for e in edges if e[0] in seen]
        self.out = {s: [i for i, e in enumerate(self.edges) if e[0] == s] for s in seen}
        self.letters = [self.label.get(s, frozenset()) | a for s, a, _ in self.edges]


def closed(sys, mask):
    """Does some closed walk use exactly the edges in mask? True iff its edges form one strongly connected graph."""
    es = [sys.edges[i] for i in range(len(sys.edges)) if mask >> i & 1]
    nodes = {e[0] for e in es} | {e[2] for e in es}
    for start in nodes:
        seen, todo = {start}, [start]
        while todo:
            s = todo.pop()
            for a, _, b in es:
                if a == s and b not in seen:
                    seen.add(b)
                    todo.append(b)
        if seen != nodes:
            return False
    return bool(es)


def signatures(sys, limit=14):
    """Every (first edge, edges ever taken, edges taken infinitely often) that some run has, with a stem for each."""
    m = len(sys.edges)
    if m > limit:
        raise OverflowError(f"{m} edges exceed the registered enumeration limit {limit}")
    stems = {(s, 0, None): () for s in sys.init}
    todo = list(stems)
    while todo:
        node = todo.pop(0)
        s, seen, first = node
        for i in sys.out[s]:
            nxt = (sys.edges[i][2], seen | 1 << i, i if first is None else first)
            if nxt not in stems:
                stems[nxt] = stems[node] + (i,)
                todo.append(nxt)
    out = {}
    for inf in range(1, 1 << m):
        if not closed(sys, inf):
            continue
        for (s, seen, first), stem in stems.items():
            starts = [i for i in sys.out[s] if inf >> i & 1]
            for i in (starts if first is None else starts[:1]):
                out.setdefault((i if first is None else first, seen | inf, inf), (stem, i))
    return out


def value(f, sys, sig):
    first, ever, inf = sig
    some = lambda p, mask: any(mask >> i & 1 and holds(p, sys.letters[i]) for i in range(len(sys.edges)))
    if propositional(f):
        return holds(f, sys.letters[first])
    if f[0] in "FG":
        g = f[1]
        p, mask = (g, ever) if propositional(g) else (g[1], inf)
        exists = f[0] == "F" if propositional(g) else f[0] == "G"  # F p and G F p ask for one edge, G p and F G p for all
        return some(p, mask) if exists else not some(["not", p], mask)
    return combine(f[0], [value(g, sys, sig) for g in f[1:]])


def path(sys, a, b, mask):
    """A shortest edge path from state a to state b inside mask."""
    prev, todo = {a: ()}, [a]
    while todo:
        s = todo.pop(0)
        if s == b:
            return prev[s]
        for i in sys.out[s]:
            if mask >> i & 1 and sys.edges[i][2] not in prev:
                prev[sys.edges[i][2]] = prev[s] + (i,)
                todo.append(sys.edges[i][2])


def walk(sys, start, mask):
    """A closed walk that begins with edge start and takes every edge in mask."""
    w = [start]
    for i in range(len(sys.edges)):
        if mask >> i & 1 and i not in w:
            w += path(sys, sys.edges[w[-1]][2], sys.edges[i][0], mask) + (i,)
    return tuple(w) + path(sys, sys.edges[w[-1]][2], sys.edges[start][0], mask)


def word(f, letters, loop_at, i=0, memo=None):
    """Truth of f at position i of the word letters[:loop_at] (letters[loop_at:])^omega, from the definitions."""
    memo = {} if memo is None else memo
    n, key = len(letters), (id(f), i)
    if key in memo:
        return memo[key]
    at = lambda g, j: word(g, letters, loop_at, j, memo)
    step = lambda j: j + 1 if j + 1 < n else loop_at
    ahead, j = [], i
    while j not in ahead:  # every distinct position from i on, in order
        ahead.append(j)
        j = step(j)
    op = f[0]
    if op == "ap":
        r = f[1] in letters[i]
    elif op == "X":
        r = at(f[1], step(i))
    elif op == "F":
        r = any(at(f[1], j) for j in ahead)
    elif op == "G":
        r = all(at(f[1], j) for j in ahead)
    elif op == "U":
        r = any(at(f[2], j) and all(at(f[1], k) for k in ahead[:n_]) for n_, j in enumerate(ahead))
    elif op == "R":
        r = all(at(f[2], j) or any(at(f[1], k) for k in ahead[:n_]) for n_, j in enumerate(ahead))
    else:
        r = combine(op, [at(g, i) for g in f[1:]])
    memo[key] = r
    return r


def decide(sys, f, sigs=None):
    """("HOLDS", None) or ("VIOLATED", (stem edges, loop edges)); complete for P1."""
    if not in_p1(f):
        raise ValueError("outside fragment P1")
    for sig, (stem, start) in (signatures(sys) if sigs is None else sigs).items():
        if not value(f, sys, sig):
            return "VIOLATED", (stem, walk(sys, start, sig[2]))
    return "HOLDS", None


def search(sys, f, bound):
    """("VIOLATED", lasso) or ("NO_VIOLATION_WITHIN_BOUND", None) over lassos of at most bound edges."""
    todo = [(s, ()) for s in sys.init]
    while todo:
        s, es = todo.pop(0)
        for k in range(len(es)):
            if sys.edges[es[k]][0] == s and not word(f, [sys.letters[i] for i in es], k):
                return "VIOLATED", (es[:k], es[k:])
        if len(es) < bound:
            todo += [(sys.edges[i][2], es + (i,)) for i in sys.out[s]]
    return "NO_VIOLATION_WITHIN_BOUND", None


def validate(sys, f, stem, loop):
    """Judge a reported lasso of states. loop[0] repeats the last stem state and loop[1:] is the cycle.

    VALID_EDGE_UNIQUE   the states fix every edge and that run violates f
    VALID_EDGE_CHOSEN   parallel edges exist; some choice of them gives a violating run (the choice is ours, not Lasso's)
    INVALID:<reason>    no run with these states violates f
    INCONCLUSIVE        the choice of parallel edges was not settled within the registered limits
    """
    cycle = loop[1:]
    if not stem or not cycle:
        return "INVALID:shape"
    if stem[0] not in sys.init:
        return "INVALID:initial"
    if stem[-1] != loop[0] or stem[-1] != cycle[0]:
        return "INVALID:join"
    states, at = stem[:-1] + cycle, len(stem) - 1
    options = []
    for k, s in enumerate(states):
        t = states[k + 1] if k + 1 < len(states) else states[at]
        options.append([i for i in sys.out.get(s, []) if sys.edges[i][2] == t])
        if not options[-1]:
            return "INVALID:closure" if k + 1 == len(states) else "INVALID:step"
    unique = all(len(o) == 1 for o in options)
    if unique:
        ok = not word(f, [sys.letters[o[0]] for o in options], at)
        return "VALID_EDGE_UNIQUE" if ok else "INVALID:satisfies"
    # positions become states, so runs of this system are exactly the runs with the reported states
    sub = System({"init": [0], "label": {k: sorted(sys.label.get(s, ())) for k, s in enumerate(states)},
                  "edges": [[k, sorted(sys.edges[i][1]), k + 1 if k + 1 < len(states) else at]
                            for k, o in enumerate(options) for i in o]})
    if in_p1(f) and len(sub.edges) <= 14:
        return "VALID_EDGE_CHOSEN" if decide(sub, f)[0] == "VIOLATED" else "INVALID:satisfies"
    head, body = options[:at], options[at:]
    size = 1
    for o in head + body * 2:
        size *= len(o)
    if size <= 4096:
        for pick in product(*(head + body * 2)):
            if not word(f, [sys.letters[i] for i in pick], at):
                return "VALID_EDGE_CHOSEN"
    return "INCONCLUSIVE"
