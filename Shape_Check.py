#!/usr/bin/env python3
"""Exact finite checks for The Shape of a Computation, by Xenonostra’.

Run with Python 3.10+ and no external packages: python3 Shape_Check.py
Tables are tuples of (row, column, symbol) triples, indexed from 0.
All tests use integers. The enumeration compares two independently computed
criteria. It is not a numerical search for tensor rank or border rank.
"""
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from math import factorial


def require(ok, data):
    if not ok:
        raise AssertionError(data)


def tables(n, d, reduced=False):
    """Row-by-row enumeration. Reduced means first row and column in order."""
    L = range(n)
    options = []
    for cols in combinations(L, d):
        for vals in permutations(L, d):
            options.append(tuple(zip(cols, vals)))
    allowed = [options] * n
    if reduced:
        require(n == d, 'reduction applies to full squares only')
        allowed = [[tuple(zip(L, L))]] + [
            [p for p in options if p[0] == (0, r)] for r in range(1, n)]
    colmask, freq = [0] * n, [0] * n
    partial = []

    def extend(a):
        if a == n:
            yield tuple(partial)
            return
        remaining = n - a - 1
        for row in allowed[a]:
            if any(freq[c] == d or colmask[b].bit_count() == d or
                   colmask[b] & (1 << c) for b, c in row):
                continue
            for b, c in row:
                colmask[b] |= 1 << c
                freq[c] += 1
                partial.append((a, b, c))
            if all(m.bit_count() + remaining >= d for m in colmask) and min(freq) + remaining >= d:
                yield from extend(a + 1)
            for b, c in row:
                colmask[b] ^= 1 << c
                freq[c] -= 1
                partial.pop()
    yield from extend(0)


def components(n, T):
    """Connected sets in the graph on the 3n symbols."""
    adj = [set() for _ in range(3*n)]
    for a, b, c in T:
        for u, v in ((a, n+b), (n+b, 2*n+c), (2*n+c, a)):
            adj[u].add(v)
            adj[v].add(u)
    todo = set(range(3*n))
    blocks = []
    while todo:
        seen = {todo.pop()}
        queue = list(seen)
        while queue:
            for u in adj[queue.pop()]:
                if u not in seen:
                    seen.add(u)
                    todo.remove(u)
                    queue.append(u)
        blocks.append(tuple(sorted(u % n for u in seen if u // n == i)
                            for i in range(3)))
    return blocks


def is_group_block(A, B, C, cells):
    """Relabel a Latin square as a loop, then test the group laws directly."""
    row = {cells[a, B[0]]: a for a in A}
    col = {cells[A[0], b]: b for b in B}
    op = {(i, j): cells[row[i], col[j]] for i in C for j in C}
    e = cells[A[0], B[0]]
    require(all(op[e, i] == op[i, e] == i for i in C), op)
    return (all(op[i, j] == op[j, i] for i, j in combinations(C, 2)) and
            all(op[op[i, j], k] == op[i, op[j, k]] for i, j, k in product(C, repeat=3)))


def center(n, T):
    """Nullity of the entire 111 system, with no graph-block assumptions.

    Each transformed entry is zero or a single unknown: no two triples
    share a pair. Equations therefore just identify unknowns with each
    other or with a zero node. Each remaining class is a free parameter.
    """
    m = n*n
    zero = 3*m
    parent = list(range(zero+1))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    # Enumerate contributions from each of X,Y,Z at every target entry.
    eq = defaultdict(lambda: [zero, zero, zero])
    for a, b, c in T:
        for i in range(n):
            eq[i, b, c][0] = i*n + a
            eq[a, i, c][1] = m + i*n + b
            eq[a, b, i][2] = 2*m + i*n + c
    for x, y, z in eq.values():
        u = root(x)
        parent[root(y)] = u
        parent[root(z)] = u
    return len({root(i) for i in range(zero+1)}) - 1


def analyze(n, d, T):
    # The count checks also certify unfolding Grams d I and uniform marginals.
    require(len(T) == n*d, T)
    for i in range(3):
        require(Counter(row[i] for row in T) == dict.fromkeys(range(n), d), T)
        require(len({(row[i-1], row[i-2]) for row in T}) == n*d, T)
    blocks = components(n, T)
    for A, B, C in blocks:
        require(len(A) == len(B) == len(C) >= d, blocks)
    whole = all(len(A) == d for A, _, _ in blocks)
    cells = {(a, b): c for a, b, c in T}
    abelian = whole and all(is_group_block(*block, cells) for block in blocks)
    z = center(n, T)
    require(1 <= z <= d*len(blocks) <= n, (n, d, z, blocks, T))
    require((z == n) == abelian, (n, d, z, blocks, T))
    return whole, abelian, z


def census(n, d, reduced=False):
    count = complete = good = 0
    hist = Counter()
    for T in tables(n, d, reduced):
        full, group, z = analyze(n, d, T)
        count += 1
        complete += full
        good += group
        hist[z] += 1
    print(f"{'reduced' if reduced else 'labeled':7}  {n} {d}  {count:7}  "
          f"{complete:7}  {good:7}   {dict(sorted(hist.items()))}")
    if d == 1:
        require(count == factorial(n)**2, count)
    if reduced:
        require(count == {5: 56, 6: 9408}[n], count)
    return count, complete, good


def strassen(x, y):
    a, b, c, d = x
    e, f, g, h = y
    u = (a+d)*(e+h)
    v = (c+d)*e
    w = a*(f-h)
    t = d*(g-e)
    p = (a+b)*h
    q = (c-a)*(e+f)
    r = (b-d)*(g+h)
    return (u+t-p+r, w+p, v+t, u-v+w+q)


def parity(x, y):
    result = []
    for i in (0, 2):
        plus = (x[i]+x[i+1])*(y[i]+y[i+1])
        minus = (x[i]-x[i+1])*(y[i]-y[i+1])
        result.extend(((plus+minus)//2, (plus-minus)//2))
    return tuple(result)


def six(x, y):
    out = [0]*4
    for i in (0, 2):
        u, v = x[i]*y[i+1], x[i+1]*y[i]
        w = (x[i]+x[i+1])*(y[i]+y[i+1])
        out[i//2] = w-u-v
        out[2] += u
        out[3] += v
    return tuple(out)


def coefficients(fn):
    # Recover the coefficient tensor from all ordered pairs of unit vectors.
    basis = [tuple(int(i == j) for j in range(4)) for i in range(4)]
    return {(i, j, k): t for i, x in enumerate(basis) for j, y in enumerate(basis)
            for k, t in enumerate(fn(x, y))}


def examples():
    binary = list(product(range(2), repeat=3))
    tri = [(2*i+j, 2*j+k, 2*i+k) for i, j, k in binary]
    xor = [(2*s+x, 2*s+y, 2*s+(x^y)) for s, x, y in binary]
    alt = [(0,0,0),(0,1,2),(1,0,3),(1,1,0),
           (2,2,1),(2,3,2),(3,2,3),(3,3,1)]
    for fn, T, z in ((strassen, tri, 1), (parity, xor, 4), (six, alt, 1)):
        require(coefficients(fn) == {p: int(p in T) for p in product(range(4), repeat=3)}, T)
        require(analyze(4, 2, T)[2] == z, T)
        print(fn.__name__, "64 coefficients correct, center", z,
              "block sizes", sorted(len(A) for A, _, _ in components(4, T)))
    U, V = [{(a,b) for a,b,c in alt if c == k} for k in (2, 3)]
    require({(a,b) for a,b,c in alt if c < 2} == {(i,i) for i in range(4)}, alt)
    for i, j in product(range(4), repeat=2):
        comm = sum(int((i,k) in U and (k,j) in V) - int((i,k) in V and (k,j) in U)
                   for k in range(4))
        require(comm == (1 if i % 2 == 0 else -1)*int(i == j), comm)
    print("Six-product control: commutator diag(1,-1,1,-1) verified.")
    perms = list(permutations(range(3)))
    s3 = [(i,j,perms.index(tuple(p[t] for t in q)))
          for i,p in enumerate(perms) for j,q in enumerate(perms)]
    c6 = [(i,j,(i+j)%6) for i,j in product(range(6), repeat=2)]
    require(analyze(6, 6, c6) == (True, True, 6), c6)
    require(analyze(6, 6, s3) == (True, False, 3), s3)
    print("C6 and S3: center dimensions 6 and 3.")
    # Check the W example: expand the numerator in powers of t.
    W = {(1,0,0), (0,1,0), (0,0,1)}
    require({p for p in product(range(2), repeat=3) if sum(p) == 1} == W, W)
    require(center(2, W) == 2, W)
    print("Irregular W: linear coefficient support and center dimension 2 verified.")


def signed_center(n, T, signs):
    """Solve sign * X[i,a] = sign * Y[j,b] = sign * Z[k,c].

    Follow each component of the equation graph. An inconsistent sign cycle
    forces its parameter to vanish. With a full Latin table there are no
    missing pairs. This works over C (or a field of characteristic != 2).
    """
    m = n*n
    adj = [[] for _ in range(3*m)]
    bybc = {(b,c): (a,s) for (a,b,c),s in zip(T, signs)}
    byac = {(a,c): (b,s) for (a,b,c),s in zip(T, signs)}
    byab = {(a,b): (c,s) for (a,b,c),s in zip(T, signs)}
    for i,j,k in product(range(n), repeat=3):
        a,s = bybc[j,k]
        b,t = byac[i,k]
        c,u = byab[i,j]
        x,y,z = i*n+a, m+j*n+b, 2*m+k*n+c
        adj[x].extend(((y,s*t),(z,s*u)))
        adj[y].append((x,s*t))
        adj[z].append((x,s*u))
    values = [0]*(3*m)
    dim = 0
    for start in range(3*m):
        if values[start]:
            continue
        values[start] = 1
        stack = [start]
        viable = True
        while stack:
            a = stack.pop()
            for b, sign in adj[a]:
                v = sign*values[a]
                if not values[b]:
                    values[b] = v
                    stack.append(b)
                elif values[b] != v:
                    viable = False
        dim += int(viable)
    return dim


def signed_laws(n, op, signs):
    """Directly normalize the two identity lines, then test both laws."""
    L = range(n)
    # For signs in {+1,-1}, inversion equals multiplication.
    w = [[signs[a*n+b]*signs[0]*signs[a*n]*signs[b] for b in L] for a in L]
    return (all(w[i][j] == w[j][i] for i,j in combinations(L,2)) and
            all(w[i][j]*w[op[i][j]][k] == w[j][k]*w[i][op[j][k]]
                for i,j,k in product(L,repeat=3)))


def sign_census(name, n, add):
    op = [[add(i,j) for j in range(n)] for i in range(n)]
    T = [(i,j,op[i][j]) for i,j in product(range(n),repeat=2)]
    hist = Counter()
    for signs in product((1,-1), repeat=n*n):
        dim = signed_center(n, T, signs)
        require((dim == n) == signed_laws(n, op, signs), (name, signs, dim))
        if signs.count(-1) == 1:
            require((dim < n) == (n >= 3), (name, signs, dim))
        hist[dim] += 1
    require(hist[n] == 2**(3*n - 2), (name, hist))
    print(name, "signs", sum(hist.values()), "pass", hist[n], "center histogram", dict(sorted(hist.items())))
    return sum(hist.values()), hist[n]


def signed_shift_checks():
    """Check (PQ-QP)e_j exactly for the one-sign example on cyclic groups."""
    for n in range(3,33):
        # P shifts +1 and negates input column 1; Q shifts -1.
        def P(v):
            j, s = v
            return (j+1)%n, -s if j == 1 else s

        def Q(v):
            j, s = v
            return (j-1)%n, s

        comm = []
        for j in range(n):
            k, a = P(Q((j,1)))
            l, b = Q(P((j,1)))
            require(k == l == j, n)
            comm.append(a-b)
        require(comm == [0,2,-2]+[0]*(n-3), (n, comm))
    print("One negative coefficient: commutator verified for n=3 through 32.")


if __name__ == "__main__":
    examples()
    print("mode     n d    total     full  abelian   center dimension: count")
    data = [census(n, d) for n in range(1, 5) for d in range(1, n+1)]
    data += [census(n, n, True) for n in (5, 6)]
    require(tuple(map(sum, zip(*data))) == (110895, 11103, 1705), data)
    print("Totals (enumerated, full blocks only, abelian blocks only):",
          tuple(map(sum, zip(*data))))
    signed_shift_checks()
    signs = [sign_census("C"+str(n), n, lambda a,b: (a+b)%n) for n in (2,3,4)]
    signs.append(sign_census("C2 x C2", 4, lambda a,b: a ^ b))
    require(tuple(map(sum, zip(*signs))) == (131600, 2192), signs)
    print("Sign totals (enumerated, passed):", tuple(map(sum, zip(*signs))))
    print("All finite checks passed.")
