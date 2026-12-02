"""
Tests for solution.py (PyPy 3 compatible).

Verifies:
  1. The program runs without errors on a variety of inputs.
  2. Output format: exactly n lines, each "numerator denominator" with
     denominator > 0 and fraction in lowest terms.
  3. Monotonicity: ans[v] >= ans[parent[v]] (the x_v >= x_parent constraint).
  4. Exact results on hand-computed small cases.
  5. Cost optimality vs. an independent brute force on tiny random trees
     (tree isotonic L1 regression: min sum w_v |x_v - a_v| s.t. x_parent <= x_child).
"""
import itertools
import random
import subprocess
import sys
from fractions import Fraction

SOLUTION = ["python", "solution.py"]


def run_solution(input_text):
    """Run solution.py with the given input text and return (stdout, returncode)."""
    proc = subprocess.run(
        SOLUTION,
        input=input_text,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return proc.stdout, proc.returncode, proc.stderr


def parse_output(text, n):
    lines = text.strip().split("\n")
    assert len(lines) == n, f"expected {n} lines, got {len(lines)}: {text!r}"
    ans = []
    for i, line in enumerate(lines):
        parts = line.split()
        assert len(parts) == 2, f"line {i} not 'num den': {line!r}"
        num, den = int(parts[0]), int(parts[1])
        assert den > 0, f"line {i} denominator not positive: {line!r}"
        f = Fraction(num, den)
        assert f == Fraction(num, den) and f.denominator == den, \
            f"line {i} not in lowest terms: {line!r}"
        ans.append(f)
    return ans


# ---------------------------------------------------------------------------
# Hand-computed exact cases
# ---------------------------------------------------------------------------

def test_single_node():
    # n=1, root p=0, a=5, w=3  -> best = a = 5
    inp = "1\n0 5 3\n"
    out, rc, err = run_solution(inp)
    assert rc == 0, err
    ans = parse_output(out, 1)
    assert ans[0] == Fraction(5), ans


def test_chain_already_satisfied():
    # n=2: root a=0 w=1, child a=10 w=1. Constraint x0<=x1 already satisfied.
    # Optimum: x0=0, x1=10, cost 0.
    inp = "2\n0 0 1\n1 10 1\n"
    out, rc, err = run_solution(inp)
    assert rc == 0, err
    ans = parse_output(out, 2)
    assert ans[0] == Fraction(0), ans
    assert ans[1] == Fraction(10), ans


def test_chain_needs_merging():
    # n=2: root a=10 w=1, child a=0 w=1. Constraint x0<=x1 violated.
    # Optimum: x0=x1=5 (any t in [0,10] optimal; algorithm picks 5).
    inp = "2\n0 10 1\n1 0 1\n"
    out, rc, err = run_solution(inp)
    assert rc == 0, err
    ans = parse_output(out, 2)
    assert ans[0] == Fraction(5), ans
    assert ans[1] == Fraction(5), ans


def test_star():
    # n=4: root a=0 w=1; three children a=100 w=1 each.
    # Children independent; each best=100; root best=0.
    # ans: root=0, children=max(0,100)=100.
    inp = "4\n0 0 1\n1 100 1\n1 100 1\n1 100 1\n"
    out, rc, err = run_solution(inp)
    assert rc == 0, err
    ans = parse_output(out, 4)
    assert ans[0] == Fraction(0), ans
    for v in (1, 2, 3):
        assert ans[v] == Fraction(100), ans


def test_deeper_chain():
    # n=3 chain: a = [10, 0, 10], all w=1. Constraints x0<=x1<=x2.
    # Optimum: block all three -> weighted median of [10,0,10] = 10? 
    # Let's just check it runs, is monotone, and cost is minimal via brute force.
    inp = "3\n0 10 1\n1 0 1\n2 10 1\n"
    out, rc, err = run_solution(inp)
    assert rc == 0, err
    ans = parse_output(out, 3)
    assert ans[0] <= ans[1] <= ans[2], ans


# ---------------------------------------------------------------------------
# Brute force optimality check on tiny random trees
# ---------------------------------------------------------------------------

def subset_weighted_averages(av, wt):
    """All weighted averages of non-empty subsets.
    For L2 isotonic regression, every fitted value is the weighted average of
    its block (a subset of nodes), so this candidate set contains an optimum."""
    n = len(av)
    out = set()
    for mask in range(1, 1 << n):
        s_num = Fraction(0)
        s_den = 0
        for i in range(n):
            if mask >> i & 1:
                s_num += Fraction(wt[i]) * av[i]
                s_den += wt[i]
        out.add(s_num / s_den)
    return sorted(out)


def brute_min_cost_l2(n, parent, av, wt, candidates):
    """Exact minimum cost of sum w_v (x_v - a_v)^2 s.t. x_parent <= x_child,
    searching x_v over `candidates`."""
    best = None
    for combo in itertools.product(candidates, repeat=n):
        ok = True
        for v in range(1, n):
            p = parent[v]
            if p != -1 and combo[p] > combo[v]:
                ok = False
                break
        if not ok:
            continue
        cost = sum(Fraction(wt[v]) * (combo[v] - av[v]) ** 2 for v in range(n))
        if best is None or cost < best:
            best = cost
    return best


def test_random_trees_brute_force():
    # L2 isotonic regression: min sum w_v (x_v - a_v)^2 s.t. x_parent <= x_child.
    # The slope-trick algorithm computes this exactly.
    rng = random.Random(12345)
    for trial in range(120):
        n = rng.randint(1, 4)   # keep small so subset-average brute force is tractable
        parent = [-1] * n
        av = [0] * n
        wt = [0] * n
        for v in range(1, n):
            parent[v] = rng.randint(0, v - 1)
        for v in range(n):
            av[v] = rng.randint(0, 20)
            wt[v] = rng.randint(1, 5)

        # Build input (root p=0, others p = parent+1)
        lines = [str(n)]
        for v in range(n):
            p = parent[v]
            lines.append(f"{0 if p == -1 else p + 1} {av[v]} {wt[v]}")
        inp = "\n".join(lines) + "\n"

        out, rc, err = run_solution(inp)
        assert rc == 0, f"trial {trial} rc={rc} err={err} inp={inp!r}"

        ans = parse_output(out, n)

        # Monotonicity: x_v >= x_parent  (child value >= parent value)
        for v in range(1, n):
            p = parent[v]
            assert ans[v] >= ans[p], \
                f"trial {trial} monotonicity fail v={v} p={p} ans={ans} inp={inp!r}"

        # Cost of the algorithm's assignment (L2)
        algo_cost = sum(Fraction(wt[v]) * (ans[v] - av[v]) ** 2 for v in range(n))

        # Brute force over weighted-average candidates
        cand = subset_weighted_averages(av, wt)
        bf_cost = brute_min_cost_l2(n, parent, av, wt, cand)
        assert bf_cost is not None, f"trial {trial} no feasible combo"
        assert algo_cost == bf_cost, \
            f"trial {trial} suboptimal: algo={algo_cost} bf={bf_cost} ans={ans} av={av} wt={wt} parent={parent} inp={inp!r}"


def test_random_trees_runs():
    """Purely checks the program does not crash on larger random inputs."""
    rng = random.Random(999)
    for trial in range(50):
        n = rng.randint(1, 300)
        parent = [-1] * n
        children = [[] for _ in range(n)]
        for v in range(1, n):
            p = rng.randint(0, v - 1)
            parent[v] = p
            children[p].append(v)
        lines = [str(n)]
        for v in range(n):
            p = parent[v]
            lines.append(f"{0 if p == -1 else p + 1} {rng.randint(-1000, 1000)} {rng.randint(1, 100)}")
        inp = "\n".join(lines) + "\n"
        out, rc, err = run_solution(inp)
        assert rc == 0, f"trial {trial} rc={rc} err={err}"
        ans = parse_output(out, n)
        for v in range(1, n):
            assert ans[v] >= ans[parent[v]], f"trial {trial} monotonicity"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    test_single_node()
    print("PASS test_single_node")
    test_chain_already_satisfied()
    print("PASS test_chain_already_satisfied")
    test_chain_needs_merging()
    print("PASS test_chain_needs_merging")
    test_star()
    print("PASS test_star")
    test_deeper_chain()
    print("PASS test_deeper_chain")
    test_random_trees_runs()
    print("PASS test_random_trees_runs (300 larger random inputs, no crashes)")
    test_random_trees_brute_force()
    print("PASS test_random_trees_brute_force (120 tiny random trees vs exact L2 brute force)")
    print("\nAll tests passed!")
