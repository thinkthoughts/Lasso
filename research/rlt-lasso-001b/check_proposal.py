"""Consistency check of the approval record and the 001B proposal. Runs no Lean, Lasso or Veil.

python3 -I check_proposal.py [--veil CLONE] [--paper lasso.pdf]
"""
import hashlib
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
A = HERE.parent / "rlt-lasso-001a"
sys.path[:0] = [str(HERE), str(A), str(A / "amendment-001")]
sys.dont_write_bytecode = True
import cases as B  # noqa: E402
import check_amendment as M  # noqa: E402
import reference as R  # noqa: E402

SEALED = {"e3ad87d28778af243e34c7e58725f96b48689f03": 7, "10377e16ec02c5d2c8079988ec892fbb13945f91": 11}


def option(name):
    return pathlib.Path(sys.argv[sys.argv.index(name) + 1]).resolve() if name in sys.argv else None


def main():
    prop = json.loads((HERE / "proposal.json").read_text())
    appr = json.loads((A / "approval-001" / "approval.json").read_text())
    bad, count = [], 0

    def expect(what, got, want):
        nonlocal count
        count += 1
        if got != want:
            bad.append(f"{what}: got {str(got)[:90]}, expected {str(want)[:90]}")

    git = lambda repo, *a: subprocess.check_output(["git", "-C", str(repo), *a])
    top = pathlib.Path(git(HERE, "rev-parse", "--show-toplevel").decode().strip())
    for commit, files in SEALED.items():
        names = git(HERE, "ls-tree", "-r", "--name-only", "--full-tree", commit, "plans", "research").decode().split()
        expect(f"files sealed at {commit[:7]}", len(names), files)
        for n in names:
            expect(f"unchanged since {commit[:7]}: {n}", (top / n).read_bytes(), git(HERE, "show", f"{commit}:{n}"))

    named = {}
    for cid, _, d, f, want in B.CASES:
        s = named[cid] = (R.System(d), f)
        expect(cid, M.property_verdict(*s), want)
        n, h = B.to_nat(d, f)
        expect(cid + " with atoms as numbers", M.property_verdict(R.System(n), h), want)
    for wid, cid, stem, loop, want in B.WITNESSES:
        expect(wid, R.validate(*named[cid], stem, loop), want)

    expect("001A checks NOT_RUN", {c["status"] for c in json.loads((A / "registry.json").read_text())["checks"]}, {"NOT_RUN"})
    expect("001B checks NOT_RUN", {c["status"] for c in prop["checks"]}, {"NOT_RUN"})
    for x in (prop, appr):
        expect(x["id"] + " execution", x["execution_authorized"], False)
    expect("A02.4", appr["dependency_assessment_A02_4"], "UNRESOLVED")
    expect("priority", appr["priority"], "P2 / HOLD")

    for repo, pin, key in ((HERE, prop["pins"]["lasso"], "lasso"), (option("--veil"), prop["pins"]["veil"], "veil")):
        for x in prop["anchors"][key] if repo else []:
            a, b = x["lines"]
            text = git(repo, "show", f"{pin}:{x['file']}").decode().split("\n")
            expect("anchor " + x["name"], hashlib.sha256("\n".join(text[a - 1:b]).encode()).hexdigest(), x["sha256"])
    if option("--paper"):
        expect("paper", hashlib.sha256(option("--paper").read_bytes()).hexdigest(), appr["paper_archive"]["sha256"])
    skipped = [k for k in ("--veil", "--paper") if not option(k)]
    print("\n".join(bad) if bad else f"consistent: {count} checks" + (f"; skipped without {', '.join(skipped)}" if skipped else ""))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
