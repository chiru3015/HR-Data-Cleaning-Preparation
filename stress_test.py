import itertools, random, subprocess, sys
from fractions import Fraction

SOLUTION = ["python", "solution.py"]


def run(inp):
    p = subprocess.run(SOLUTION, input=inp, capture_output=True, text=True, timeout=60)
    return p.stdout, p.returncode, p.stderr


def parse(text, n):
    lines = text.strip().split("\n")
    assert len(lines) == n, (n, len(lines), text)
    return [Fraction(int(a), int(b)) for a, b in (l.split() for l in lines)]


def subset_avgs(av, wt):
    n = len(av)
    out = set()
    for mask in range(1, 1 << n):
        num = Fraction(0)
        den = 0
        for i in range(n):
            if mask >> i & 1:
                num += Fraction(wt[i]) * av[i]
                den += wt[i]
        out.add(num / den)
    return sorted(out)


def brute(n, parent, av, wt, cand):
    best = None
    for combo in itertools.product(cand, repeat=n):
        if any(parent[v] != -1 and combo[parent[v]] > combo[v] for v in range(1, n)):
            continue
        cost = sum(Fraction(wt[v]) * (combo[v] - av[v]) ** 2 for v in range(n))
        if best is None or cost < best:
            best = cost
    return best


rng = random.Random(2026)
fails = 0
for trial in range(400):
    n = rng.randint(1, 5)
    parent = [-1] * n
    av = [0] * n
    wt = [0] * n
    for v in range(1, n):
        parent[v] = rng.randint(0, v - 1)
    for v in range(n):
        av[v] = rng.randint(0, 30)
        wt[v] = rng.randint(1, 6)
    lines = [str(n)]
    for v in range(n):
        p = parent[v]
        lines.append(f"{0 if p == -1 else p + 1} {av[v]} {wt[v]}")
    inp = "\n".join(lines) + "\n"
    out, rc, err = run(inp)
    if rc != 0:
        print("RC FAIL", trial, rc, err, inp)
        fails += 1
        continue
    ans = parse(out, n)
    for v in range(1, n):
        if ans[v] < ans[parent[v]]:
            print("MONO FAIL", trial, ans, av, wt, parent, inp)
            fails += 1
    algo = sum(Fraction(wt[v]) * (ans[v] - av[v]) ** 2 for v in range(n))
    bf = brute(n, parent, av, wt, subset_avgs(av, wt))
    if algo != bf:
        print("OPT FAIL", trial, "algo", algo, "bf", bf, "ans", ans, "av", av,
              "wt", wt, "parent", parent, "inp", inp)
        fails += 1
print("done fails=", fails)
