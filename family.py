"""Recreate the two 37 by 512 binary check matrices and the counting bound.

This is the construction and its combinatorial arithmetic. The submission
and gate use the unmodified QEC Challenge CLI, in a separate checkout.
"""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
NA, NB = 16, 21


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def columns():
    """An anchor, twenty spokes and eleven two-endpoint edges at each anchor."""
    for i in range(NA):
        k = i // 2
        yield (i,)
        for j in range(NB):
            if j != k:
                yield (i, NA + j)
        for left, right in ([(k - 1, k), (k, k + 1)]
                            + [(k - t, k + t) for t in range(2, 11)]):
            yield (i, NA + left % NB, NA + right % NB)


def rank(h):
    work = h.copy()
    n = 0
    for column in work.T:
        if not column[n:].any():
            continue
        pivot = n + column[n:].argmax()
        work[[n, pivot]] = work[[pivot, n]]
        mask = column.astype(bool)
        mask[n] = False
        work[mask] ^= work[n]
        n += 1
    return n


def design():
    support = list(columns())
    h = np.zeros((NA + NB, len(support)), dtype=np.uint8)
    for j, c in enumerate(support):
        h[list(c), j] = 1
    require(h.shape == (37, 512), "outline")
    require((h[:NA].sum(axis=0) == 1).all(), "affine hyperplane")
    require((h.sum(axis=1) == 32).all(), "rows")
    require(rank(h) == 37, "rank")
    gram = h @ h.T
    require((gram % 2 == 0).all(), "commutation")
    require((gram[:NA, NA:] == 2).all(), "common incidences")
    words = [sum(1 << i for i in c) for c in support]
    require(0 not in words and len(set(words)) == 512, "distinct syndromes")
    # Columns at 0, 32 and 64 are anchors. The other entries in the two
    # supports share B1 and B2 respectively.
    x, z = [0, 1, 32, 33], [0, 2, 64, 66]
    for v in (x, z):
        require(not np.any(h[:, v].sum(axis=1) % 2), "witness syndrome")
    require(len(set(x) & set(z)) == 1, "commutation sign")
    pairs = Counter(a ^ b for a, b in combinations(words, 2))
    require(not set(words).intersection(pairs) and 0 not in pairs, "short incidence")
    collisions = sum(m * (m - 1) // 2 for m in pairs.values())
    require(collisions % 3 == 0, "pair partitions")
    # This counts dependency supports. It does not classify them as logical.
    info = dict(shape=list(h.shape), row_rank=37, check_weight=32,
                column_weight=dict(Counter(map(len, support))),
                x=x, z=z, intersection=[0], column_pairs=sum(pairs.values()),
                distinct_pair_syndromes=len(pairs), weight_four_dependencies=collisions // 3,
                h_row_major_sha256=sha256(h.tobytes()).hexdigest())
    return h, info


def envelope(r, w):
    """Max row incidences plus Mantel allowance for pairs and singletons."""
    return r * w + (r + 2) ** 2 // 4


def survey(distance, w):
    """Exhaust every rank split with at least 438 logical qubits at n=512."""
    valid = []
    cases = 0
    for a in range(38):
        for b in range(a, 75 - a):
            for x in range(a + 1):
                for y in range(b + 1):
                    cases += 1
                    sides = ((a, x, y), (b, y, x))
                    if any(3 * (512 - other) > envelope(r, w) - (w - distance + 1) * rare
                           for r, rare, other in sides):
                        continue
                    if distance == 5:
                        # No C4 in the remaining doubleton graph. Counting
                        # unordered two-edge paths gives sum C(deg,2) <= C(r,2).
                        # C(d,2) >= 2d - 3 for every integer d.
                        fail = False
                        for r, rare, other in sides:
                            edges = 3 * (512 - other) - w * r + (w - 4) * rare - 2 * r
                            if 4 * edges - 3 * r > r * (r - 1) // 2:
                                fail = True
                        if fail:
                            continue
                    valid.append((a, b, x, y))
    return {"d_at_least": distance, "weight_at_most": w, "tested": cases,
            "rank_tuples_not_excluded": valid}


def write_once(path, doc):
    if path.exists():
        require(path.read_text(encoding="ascii") == doc, "artifact mismatch")
    else:
        with path.open("x", encoding="ascii", newline="\n") as f:
            f.write(doc)


def main():
    matrix, info = design()
    archive = ROOT / "512-438-4.npz"
    if not archive.exists():
        with archive.open("xb") as f:
            np.savez_compressed(f, hx=matrix, hz=matrix)
    with np.load(archive, allow_pickle=False) as data:
        require(set(data.files) == {"hx", "hz"}, "file keys")
        require(all(np.array_equal(data[side], matrix) for side in data.files), "source")
    audits = [survey(d, w) for d, w in ((4, 32), (4, 31), (5, 32))]
    primary, light, far = [item["rank_tuples_not_excluded"] for item in audits]
    require({(a, b) for a, b, _, _ in primary} == {(37, 37)}, "ranks")
    require(not light and not far, "tighter parameters")
    info.update(archive_sha256=sha256(archive.read_bytes()).hexdigest(),
                constructor_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                inequalities=audits)
    write_once(ROOT / "construction.json", json.dumps(info, indent=2) + "\n")
    print(matrix.shape, info["h_row_major_sha256"], info["weight_four_dependencies"])
    print("possibilities left by the inequalities", primary)


if __name__ == "__main__":
    main()
