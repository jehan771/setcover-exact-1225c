import sys


def solve_case(U, masks):
    full = (1 << U) - 1
    sets = list({m for m in masks if m})
    union = 0
    for s in sets:
        union |= s
    if union != full:
        return -1
    # Relabel elements by (degree, union-of-covering-sets size) ascending:
    # the lowest uncovered bit is then the most constrained element, which
    # is both the branch element and the first packing element.
    deg = [0] * U
    uni0 = [0] * U
    for s in sets:
        m = s
        while m:
            b = m & -m
            e = b.bit_length() - 1
            deg[e] += 1
            uni0[e] |= s
            m ^= b
    order = sorted(range(U), key=lambda e: (deg[e], uni0[e].bit_count()))
    newbit = [0] * U
    for np_, e in enumerate(order):
        newbit[e] = 1 << np_
    relabeled = []
    for s in sets:
        m = s
        r = 0
        while m:
            b = m & -m
            r |= newbit[b.bit_length() - 1]
            m ^= b
        relabeled.append(r)
    sets = relabeled
    # Drop dominated subsets (subset of a strictly larger subset).
    sets.sort(key=int.bit_count, reverse=True)
    kept = []
    i = 0
    n = len(sets)
    while i < n:
        j = i
        z = sets[i].bit_count()
        while j < n and sets[j].bit_count() == z:
            j += 1
        base = len(kept)
        for s in sets[i:j]:
            for ti in range(base):
                if s & kept[ti] == s:
                    break
            else:
                kept.append(s)
        i = j
    sets = kept
    sizes = [s.bit_count() for s in sets]
    pref = [0]
    for z in sizes:
        pref.append(pref[-1] + z)
    elem = [[] for _ in range(U)]
    uni = [0] * U
    for s in sets:
        m = s
        while m:
            b = m & -m
            e = b.bit_length() - 1
            elem[e].append(s)
            uni[e] |= s
            m ^= b
    # Greedy upper bound (sets are size-descending, so scans break early).
    unc = full
    ub = 0
    while unc:
        pc = unc.bit_count()
        best = 0
        bc = -1
        for s, z in zip(sets, sizes):
            if z <= bc:
                break
            v = (s & unc).bit_count()
            if v > bc:
                bc = v
                best = s
                if bc == pc:
                    break
        unc &= ~best
        ub += 1
    # Lower bound: size-sum bound and greedy element packings (both ends).
    lb = 0
    while pref[lb] < U:
        lb += 1
    cand = full
    c = 0
    while cand:
        c += 1
        cand &= ~uni[(cand & -cand).bit_length() - 1]
    if c > lb:
        lb = c
    cand = full
    c = 0
    while cand:
        c += 1
        cand &= ~uni[cand.bit_length() - 1]
    if c > lb:
        lb = c
    if lb >= ub:
        return ub
    failed = {}

    def build(e, unc, need):
        br = []
        seen = []
        bi = 0
        bv = -1
        for s in elem[e]:
            f = s & unc
            if f in seen:
                continue
            seen.append(f)
            v = f.bit_count()
            if v >= need:
                if v > bv:
                    bv = v
                    bi = len(br)
                br.append(f)
        if bi:
            br[0], br[bi] = br[bi], br[0]
        return br

    def dfs(unc, k, uni=uni, pref=pref, failed=failed):
        if not unc:
            return True
        if k == 0:
            return False
        pc = unc.bit_count()
        if pc > pref[k]:
            return False
        if k == 1:
            for s, z in zip(sets, sizes):
                if z < pc:
                    break
                if s & unc == unc:
                    return True
            return False
        # Packing bound: elements no two of which share a subset each
        # need a distinct subset.
        cand = unc
        c = 0
        while cand:
            c += 1
            if c > k:
                return False
            cand &= ~uni[(cand & -cand).bit_length() - 1]
        if failed.get(unc, -1) >= k:
            return False
        need = pc - pref[k - 1]
        if need < 1:
            need = 1
        e = (unc & -unc).bit_length() - 1
        br = build(e, unc, need)
        if len(br) > 2:
            m = unc & ~(1 << e)
            if m:
                e2 = (m & -m).bit_length() - 1
                br2 = build(e2, unc, need)
                if len(br2) < len(br):
                    br = br2
        if len(br) > 1:
            f0 = br[0]
            br = [f0] + [f for f in br[1:] if f & f0 != f]
        for f in br:
            if dfs(unc & ~f, k - 1):
                return True
        if failed.get(unc, -1) < k:
            failed[unc] = k
        return False

    for K in range(lb, ub):
        if dfs(full, K):
            return K
    return ub


def solve_bytes(data):
    a = list(map(int, data.split()))
    if not a:
        return b""
    out = []
    i = 1
    for _ in range(a[0]):
        U = a[i]
        M = a[i + 1]
        i += 2
        masks = []
        for _ in range(M):
            k = a[i]
            i += 1
            mask = 0
            for _ in range(k):
                mask |= 1 << a[i]
                i += 1
            masks.append(mask)
        out.append(str(solve_case(U, masks)))
    return ("\n".join(out) + "\n").encode()


def main():
    data = sys.stdin.buffer.read()
    if data:
        sys.stdout.buffer.write(solve_bytes(data))
        return
    # Grader mode: stdin is empty, the batch is the one file in /input
    # and the answer goes to the matching file in /output.
    import os

    for name in os.listdir("/input"):
        if name.endswith(".in"):
            with open("/input/" + name, "rb") as fh:
                result = solve_bytes(fh.read())
            with open("/output/" + name[:-3] + ".out", "wb") as fh:
                fh.write(result)
            return


if __name__ == "__main__":
    main()
