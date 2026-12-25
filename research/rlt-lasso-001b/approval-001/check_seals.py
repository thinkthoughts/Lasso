"""Check every RLT-LASSO seal, the 47 NOT_RUN statuses and the standing decisions. Runs no Lean, Lasso or Veil."""
import hashlib
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
B = HERE.parent
A = B.parent / "rlt-lasso-001a"


def git(*a):
    return subprocess.check_output(["git", "-C", str(HERE), *a])


def main():
    seal, bad, n = json.loads((HERE / "SEAL.json").read_text()), [], 0

    def expect(what, got, want):
        nonlocal n
        n += 1
        if got != want:
            bad.append(f"{what}: got {got}, expected {want}")

    top = pathlib.Path(git("rev-parse", "--show-toplevel").decode().strip())
    counts = dict(zip(seal["previous_seals"] + [seal["commit"]], (7, 11, 14, 19)))
    for commit, files in counts.items():
        names = git("ls-tree", "-r", "--name-only", "--full-tree", commit, "plans", "research").decode().split()
        expect(f"files at {commit[:7]}", len(names), files)
        changed = [x for x in names if (top / x).read_bytes() != git("show", f"{commit}:{x}")]
        expect(f"changed since {commit[:7]}", changed, [])
    d = f"{seal['commit']}:{seal['directory']}"
    expect("sealed tree", git("rev-parse", d).decode().strip(), seal["directory_tree"])
    expect("sealed files", sorted(git("ls-tree", "--full-tree", "--name-only", d).decode().split()), sorted(seal["files"]))
    expect("sealed manifest", hashlib.sha256((B / "MANIFEST.sha256").read_bytes()).hexdigest(), seal["manifest_sha256"])

    a = json.loads((A / "registry.json").read_text())["checks"]
    b = json.loads((B / "proposal.json").read_text())["checks"]
    expect("checks in 001A, 001B", (len(a), len(b)), (26, seal["checks"]))
    expect("mandatory in 001B", sum(c["mandatory"] for c in b), seal["mandatory_checks"])
    expect("statuses", {c["status"] for c in a + b}, {"NOT_RUN"})
    expect("execution", seal["execution_authorized"], False)
    expect("dependencies", set(seal["dependency_assessment"].values()), {"UNRESOLVED"})
    expect("priority", seal["priority"], "P2 / HOLD")
    pin = json.loads((A / "registry.json").read_text())["pin"]["commit"]
    outside = [x for x in git("diff", "--name-only", pin, "HEAD").decode().split() if x.split("/")[0] not in ("plans", "research")]
    expect("upstream files changed", outside, [])
    print("\n".join(bad) if bad else f"seals intact: {n} checks; {len(a) + len(b)} registered checks NOT_RUN")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
