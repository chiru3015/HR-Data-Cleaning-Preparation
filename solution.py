import sys
import random
from fractions import Fraction

# PyPy 3 compatible: same syntax as CPython 3.
# The treap operations are O(log n) deep (randomised), so recursion is safe.
sys.setrecursionlimit(1000000)
input = sys.stdin.readline


class Node:
    __slots__ = ('key', 'd', 'pri', 'l', 'r', 's', 'q')

    def __init__(self, key, d):
        self.key = key
        self.d = d
        self.pri = random.getrandbits(64)
        self.l = None
        self.r = None
        self.s = d          # sum of d in subtree
        self.q = d * key    # sum of d * key in subtree


def update(t):
    if t is None:
        return
    t.s = t.d
    t.q = t.d * t.key
    if t.l:
        t.s += t.l.s
        t.q += t.l.q
    if t.r:
        t.s += t.r.s
        t.q += t.r.q


def split(t, key):
    """Split treap t into (keys < key, keys >= key)."""
    if not t:
        return None, None
    if t.key < key:
        a, b = split(t.r, key)
        t.r = a
        update(t)
        return t, b
    else:
        a, b = split(t.l, key)
        t.l = b
        update(t)
        return a, t


def pop_min(t):
    """Remove and return the minimum-key node's d value."""
    if t.l is None:
        return t.r, t.d
    t.l, d = pop_min(t.l)
    update(t)
    return t, d


def unite(a, b):
    """Merge two treaps (all keys in a < all keys in b is NOT required;
    this is a generic merge by key with duplicate-key aggregation)."""
    if a is None:
        return b
    if b is None:
        return a
    if a.pri < b.pri:
        a, b = b, a
    bl, br = split(b, a.key)
    # After split(b, a.key), every key equal to a.key in b sits at the
    # left edge of br (they are the smallest keys in br). Aggregate all
    # of them into a.d so the treap keeps distinct keys.
    while br:
        cur = br
        while cur.l is not None:
            cur = cur.l
        if cur.key != a.key:
            break
        br, d = pop_min(br)
        a.d += d
    a.l = unite(a.l, bl)
    a.r = unite(a.r, br)
    update(a)
    return a


def find_minimum(t, w, a):
    """Find the minimiser m of the convex function represented by t,
    given a linear term w * |x - a| (slope trick)."""
    s = 0
    q = Fraction(0)
    cur = t
    while cur:
        ls = cur.l.s if cur.l else 0
        lq = cur.l.q if cur.l else Fraction(0)
        candidate = (w * a + q + lq) / (w + s + ls)
        if candidate <= cur.key:
            cur = cur.l
        else:
            s += ls + cur.d
            q += lq + cur.d * cur.key
            cur = cur.r
    return (w * a + q) / (w + s)


def main():
    n = int(input())

    children = [[] for _ in range(n)]
    av = [0] * n
    wt = [0] * n
    parent = [-1] * n   # FIX: was missing, caused NameError

    for v in range(n):
        p, a, w = map(int, input().split())
        av[v] = a
        wt[v] = w
        if p:
            parent[v] = p - 1
            children[p - 1].append(v)

    # Iterative post-order (children processed before parent).
    order = []
    stack = [0]
    while stack:
        v = stack.pop()
        order.append(v)
        stack.extend(children[v])

    trees = [None] * n
    best = [Fraction(0)] * n

    for v in reversed(order):
        t = None
        for u in children[v]:
            t = unite(t, trees[u])
            trees[u] = None

        m = find_minimum(t, wt[v], av[v])
        best[v] = m

        # Keep only events strictly greater than m.
        left, right = split(t, m)

        slope = wt[v]
        if left:
            slope += left.s

        if right and right.key == m:
            right, d = pop_min(right)
            slope += d

        # Create the positive-part representation.
        trees[v] = unite(right, Node(m, slope))

    # Recover the actual optimal assignments (x_v >= x_parent).
    ans = [Fraction(0)] * n
    for v in order:
        if v == 0:
            ans[v] = best[v]
        else:
            p = parent[v]
            ans[v] = max(ans[p], best[v])

    out = [f"{x.numerator} {x.denominator}" for x in ans]
    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    main()
