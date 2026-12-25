import os
import sys
sys.setrecursionlimit(10000)


def solve_one(U, masks):
    full = (1 << U) - 1
    seen = set()
    uniq = []
    union = 0
    for m in masks:
        if m and m not in seen:
            seen.add(m)
            uniq.append(m)
            union |= m
    if union != full:
        return -1
    if full in seen:
        return 1
    # Relabel elements by (degree, union size of covering subsets)
    # ascending, so the lowest bit is the most constrained element.
    deg = [0] * U
    union_cover = [0] * U
    for m in uniq:
        mm = m
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            deg[e] += 1
            union_cover[e] |= m
            mm ^= lsb
    order = sorted(range(U), key=lambda e: (deg[e], union_cover[e].bit_count()))
    pos = [0] * U
    for new, old in enumerate(order):
        pos[old] = new
    remapped = []
    for m in uniq:
        nm = 0
        mm = m
        while mm:
            lsb = mm & -mm
            nm |= 1 << pos[lsb.bit_length() - 1]
            mm ^= lsb
        remapped.append(nm)
    uniq = remapped
    # Drop dominated subsets: a subset of another subset is never needed.
    uniq.sort(key=lambda m: -m.bit_count())
    kept = []
    for m in uniq:
        for k in kept:
            if m & k == m:
                break
        else:
            kept.append(m)
    masks = kept
    # compat[e]: elements sharing some kept subset with e (packing bound).
    # Dominated subsets add nothing: each is contained in a kept subset.
    compat = [0] * U
    for m in masks:
        mm = m
        while mm:
            lsb = mm & -mm
            compat[lsb.bit_length() - 1] |= m
            mm ^= lsb
    # Greedy upper bound: repeatedly take max new coverage.
    uncovered = full
    ub = 0
    while uncovered:
        best = 0
        best_gain = -1
        for m in masks:
            gain = (m & uncovered).bit_count()
            if gain > best_gain:
                best_gain = gain
                best = m
        uncovered &= ~best
        ub += 1
    # Size-sum lower bound from the largest subset sizes.
    sizes = sorted((m.bit_count() for m in masks), reverse=True)
    prefix = [0]
    for s in sizes:
        prefix.append(prefix[-1] + s)
    lb = 1
    while prefix[lb] < U:
        lb += 1
    # Packing lower bound: greedily pick pairwise-incompatible elements
    # (no subset covers two of them) from both ends; each needs its own
    # subset.
    for from_high in (False, True):
        u = full
        c = 0
        while u:
            e = u.bit_length() - 1 if from_high else (u & -u).bit_length() - 1
            c += 1
            u &= ~compat[e]
        if c > lb:
            lb = c
    if lb >= ub:
        return ub
    # Subsets covering each element.
    cover = [[] for _ in range(U)]
    for m in masks:
        mm = m
        while mm:
            lsb = mm & -mm
            cover[lsb.bit_length() - 1].append(m)
            mm ^= lsb

    memo = {}

    def candidates(e, unc, min_gain):
        effs = []
        seen_eff = set()
        for m in cover[e]:
            eff = m & unc
            if eff not in seen_eff:
                seen_eff.add(eff)
                if eff.bit_count() >= min_gain:
                    effs.append(eff)
        # Largest first; drop branches dominated by another branch.
        effs.sort(key=int.bit_count, reverse=True)
        kept = []
        for eff in effs:
            for k in kept:
                if eff & k == eff:
                    break
            else:
                kept.append(eff)
        return kept

    def dfs(unc, left):
        if not unc:
            return True
        if not left or memo.get(unc, -1) >= left:
            return False
        need = unc.bit_count()
        if prefix[left] < need:
            memo[unc] = left
            return False
        # Packing prune from both ends.
        u = unc
        c = 0
        while u:
            c += 1
            if c > left:
                memo[unc] = left
                return False
            u &= ~compat[(u & -u).bit_length() - 1]
        u = unc
        c = 0
        while u:
            c += 1
            if c > left:
                memo[unc] = left
                return False
            u &= ~compat[u.bit_length() - 1]
        # Branch on subsets covering the lowest (most constrained)
        # uncovered element; if that branches widely, check the second
        # uncovered element and branch on whichever is narrower.
        min_gain = need - prefix[left - 1]
        if min_gain < 1:
            min_gain = 1
        lsb = unc & -unc
        cands = candidates(lsb.bit_length() - 1, unc, min_gain)
        if len(cands) > 2:
            rest = unc ^ lsb
            if rest:
                cands2 = candidates((rest & -rest).bit_length() - 1, unc, min_gain)
                if len(cands2) < len(cands):
                    cands = cands2
        for eff in cands:
            if dfs(unc ^ eff, left - 1):
                return True
        if memo.get(unc, -1) < left:
            memo[unc] = left
        return False

    for k in range(lb, ub):
        if dfs(full, k):
            return k
    return ub


def solve_data(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out = []
    for _ in range(nums[0]):
        U = nums[pos]
        M = nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(M):
            k = nums[pos]
            pos += 1
            m = 0
            for _ in range(k):
                m |= 1 << nums[pos]
                pos += 1
            masks.append(m)
        out.append(str(solve_one(U, masks)))
    return "\n".join(out) + "\n"


def main():
    data = b""
    if not sys.stdin.isatty():
        data = sys.stdin.buffer.read()
    if data.strip():
        sys.stdout.write(solve_data(data))
        return
    in_dir = "/input"
    out_dir = "/output"
    if os.path.isdir(in_dir):
        os.makedirs(out_dir, exist_ok=True)
        for name in sorted(os.listdir(in_dir)):
            if name.endswith(".in"):
                with open(os.path.join(in_dir, name), "rb") as f:
                    result = solve_data(f.read())
                with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
                    f.write(result)


if __name__ == "__main__":
    main()
