"""Check the registration itself. Runs no Lean and no Lasso, so nothing here is a 001A result.

python3 -I check_registration.py          verify hand-written expectations, families, registry and source anchors
python3 -I check_registration.py --cases  print every case with its reference verdict, one JSON object per line
"""
import collections
import hashlib
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import corpus as C  # noqa: E402
import reference as R  # noqa: E402

BOUND = 6
NAME = {"HOLDS": "EMPTY", "VIOLATED": "NONEMPTY"}


def judge(sys_, f, sigs=None):
    """Expected verdict; for P1 the two methods must also agree with each other."""
    found, lasso = R.search(sys_, f, BOUND)
    if not R.in_p1(f):
        return NAME.get(found, found)
    verdict, own = R.decide(sys_, f, sigs)
    if own:
        stem, loop = own
        assert not R.word(f, [sys_.letters[i] for i in stem + loop], len(stem)), "own witness satisfies the property"
    assert not (found == "VIOLATED" and verdict == "HOLDS"), "search refutes the complete method"
    return NAME[verdict]


def cases():
    last, sigs = None, None
    for cid, fam, d, f in C.families():
        if d is not last:
            sys_ = R.System(d)
            last, sigs = d, R.signatures(sys_)
        yield dict(id=cid, family=fam, system=d, property=f, expected=judge(sys_, f, sigs))


def simple_cycles_only(sys_, f):
    """A deliberately wrong reference: only loops that visit no state twice. C20 must expose it."""
    todo = [(s, ()) for s in sys_.init]
    while todo:
        s, es = todo.pop()
        for k in range(len(es)):
            src = [sys_.edges[i][0] for i in es[k:]]
            if src[0] == s and len(set(src)) == len(src) and not R.word(f, [sys_.letters[i] for i in es], k):
                return "NONEMPTY"
        if len(es) < BOUND:
            todo += [(sys_.edges[i][2], es + (i,)) for i in sys_.out[s]]
    return "EMPTY"


def main():
    rows, digest, tally = [], hashlib.sha256(), collections.Counter()
    for c in cases():
        line = json.dumps(c, sort_keys=True, separators=(",", ":"))
        digest.update(line.encode() + b"\n")
        tally[c["family"], c["expected"]] += 1
        if "--cases" in sys.argv:
            print(line)
    if "--cases" in sys.argv:
        return 0
    bad = []

    def expect(what, got, want):
        rows.append(what)
        if got != want:
            bad.append(f"{what}: got {got}, registered {want}")

    named = {}
    for cid, _, d, f, want, _, _ in C.CONTROLS + [C.MISDECLARED, C.VACUITY]:
        s = named[cid] = (R.System(d), f)
        got = judge(*s)
        # outside P1 a held property is a hand argument that the bounded search fails to refute
        expect(cid, "EMPTY" if got == "NO_VIOLATION_WITHIN_BOUND" else got, want)
    for wid, cid, stem, loop, want in C.WITNESSES:
        expect(wid, R.validate(*named[cid], stem, loop), want)
    letters = R.System(C.S([0], {0: []}, *[(0, x, 0) for x in ([], ["a"], ["b"], ["a", "b"])]))
    for tid, f, want, _ in C.SAT:
        expect(tid, "SAT" if judge(letters, C.N(f)) == "NONEMPTY" else "UNSAT", want)
    expect("M1 simple-cycle reference is wrong on C20", simple_cycles_only(*named["C20"]), "EMPTY")

    reg = json.loads((HERE / "registry.json").read_text())
    expect("corpus digest", digest.hexdigest(), reg["corpus"]["sha256"])
    expect("corpus tally", {f"{a} {b}": n for (a, b), n in sorted(tally.items())}, reg["corpus"]["expected"])
    expect("every status is NOT_RUN", {c["status"] for c in reg["checks"]}, {"NOT_RUN"})
    git = lambda *a: subprocess.check_output(["git", "-C", str(HERE), *a])
    pin = reg["pin"]["commit"]
    expect("pinned tree", git("rev-parse", pin + "^{tree}").decode().strip(), reg["pin"]["tree"])
    top = pathlib.Path(git("rev-parse", "--show-toplevel").decode().strip())
    changed = git("-C", str(top), "diff", "--name-only", pin, "HEAD").decode().split()
    expect("changes stay in plans/ and research/", [x for x in changed if x.split("/")[0] not in ("plans", "research")], [])
    expect("no .lean file added (it would fail scripts/verify.py)", [x for x in changed if x.endswith(".lean")], [])
    for x in reg["anchors"]:
        text = git("show", f"{pin}:{x['file']}").decode().split("\n")
        a, b = x["lines"]
        expect("anchor " + x["name"], hashlib.sha256("\n".join(text[a - 1:b]).encode()).hexdigest(), x["sha256"])
    print("\n".join(bad) if bad else f"registration consistent: {len(rows)} checks; {sum(tally.values())} generated cases")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
