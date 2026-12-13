"""Read the final CSS JSON afresh. Standard library only.

Cross-check the construction with integer bit masks and reduce the actual
witnesses modulo the appropriate stabilizer. Report dependency counts as a
reproducibility aid. Official distance status belongs to the upstream tools.
"""

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
H_SHA = "0426812c8229dd7dda8ec7a80ebf2e005d68cfc5e8a6b152eb6874cd858b1404"
SAMPLE = ((0, 1, 32, 33), (0, 2, 64, 66))


def check(ok, text):
    if not ok:
        raise ValueError(text)


def integer(indices):
    values = list(indices)
    check(len(values) == len(set(values)), "repeated position")
    check(all(type(j) is int and 0 <= j < 512 for j in values), "position")
    return sum(1 << j for j in values)


def labels(j):
    """Reconstruct the row labels for a given qubit directly from its number."""
    i, s = divmod(j, 32)
    c = i >> 1
    if s == 0:
        b = []
    elif s <= 20:
        b = [s if s > c else s - 1]
    elif s <= 22:
        b = [c + s - 22, c + s - 21]
    else:
        b = [c + 21 - s, c + s - 21]
    return [i] + [16 + (u % 21) for u in b]


def reconstructed():
    rows = [[] for _ in range(37)]
    for j in range(512):
        for i in labels(j):
            rows[i].append(j)
    return rows


def reduce_word(word, echelon):
    while word and word.bit_length() in echelon:
        word ^= echelon[word.bit_length()]
    return word


def basis(words):
    result = {}
    for row in words:
        x = reduce_word(row, result)
        if x:
            result[x.bit_length()] = x
    return result


def logical(support, checks, echelon):
    word = integer(support)
    check(word.bit_count() == 4, "witness weight")
    check(not any((word & row).bit_count() & 1 for row in checks), "syndrome")
    check(reduce_word(word, echelon) != 0, "trivial witness")
    return word


def circuits(rows, pivots):
    # Equal pair syndromes partition a four-set three ways. Count it just
    # once by accepting exactly the partition (first,second),(third,fourth).
    cols = [sum(((row >> j) & 1) << i for i, row in enumerate(rows)) for j in range(512)]
    single = set(cols)
    check(len(single) == 512 and 0 not in single, "one or two")
    pairs = defaultdict(list)
    for u, v in combinations(range(512), 2):
        syndrome = cols[u] ^ cols[v]
        check(syndrome not in single, "three")
        pairs[syndrome].append((u, v))
    components = list(range(512))

    def root(x):
        while components[x] != x:
            components[x] = components[components[x]]
            x = components[x]
        return x

    n, trivial = 0, 0
    for group in pairs.values():
        for (a, b), (c, d) in combinations(group, 2):
            if b >= c:
                continue
            check(a < b < c < d, "canonical partition")
            mask = (1 << a) | (1 << b) | (1 << c) | (1 << d)
            trivial += reduce_word(mask, pivots) == 0
            n += 1
            for x in (b, c, d):
                components[root(x)] = root(a)
    count = len(set(map(root, range(512))))
    check(count == 1 and n == 37644 and len(pairs) == 84137, "circuit enumeration")
    return dict(pair_classes=len(pairs), four_sets=n, stabilizers_of_weight_four=trivial,
                logical_supports_per_side=n-trivial, connected_components=count)


def arithmetic():
    # This proof works by bounding the smaller rank. Unlike family.py it
    # does not enumerate allowed ranks of the small stabilizer subspaces.
    def f(r):
        return 32*r + ((r+2)**2 // 4)
    check(max(f(r) + 3*(74-r) for r in range(35)) == 1532, "small ranks")
    possible = []
    for r in range(35, 38):
        slack = f(r) + f(74-r) - 3072
        low_rank = slack // 25
        check(low_rank <= 2, "short stabilizers")
        if f(r) + 3*low_rank >= 1536:
            possible.append(r)
    check(possible == [37], "only balanced case")
    check(2*(31*37 + 380) < 3072, "weight 31")
    t = 3*(512-2)-32*37-2*37
    check(t == 272 and 4*t - 3*37 > 37*36//2, "four-cycle")
    return [37, 37]


def review(entry):
    check((entry["code_type"], entry["n"], entry["k"], entry["distance"]["d"]) ==
          ("CSS", 512, 438, 4), "entry parameters")
    expected = reconstructed()
    for side in ("X", "Z"):
        check([sorted(row) for row in entry["checks"][side]] == expected, "matrix")
    rows = list(map(integer, expected))
    digest = sha256(bytes((r >> j) & 1 for r in rows for j in range(512))).hexdigest()
    check(digest == H_SHA, "row-major bytes")
    check(all(row.bit_count() == 32 for row in rows), "row weights")
    check(all((x & z).bit_count() % 2 == 0 for x in rows for z in rows), "commuting")
    pivots = basis(rows)
    check(len(pivots) == 37, "independent rows")
    for label in ("X", "Z"):
        logical(entry["distance"][label]["witness"], rows, pivots)
    x, z = [logical(v, rows, pivots) for v in SAMPLE]
    check((x & z).bit_count() == 1, "sample sign")
    return dict(h_row_major_sha256=digest, required_ranks=arithmetic(),
                verified_witnesses=2, **circuits(rows, pivots))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entry", type=Path, nargs="?", default=HERE/"codes/512-438-4.json")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        data = dict(n=512, k=438, code_type="CSS", distance=dict(d=4),
                    checks={k:reconstructed() for k in "XZ"})
        for side, sample in zip("XZ", SAMPLE):
            data["distance"][side] = dict(witness=list(sample))
        result = review(data)
        rejected = 0
        for path, value in [(("k",),439), (("distance","d"),5),
                            (("checks","Z",0,0),1), (("checks","X",20,1),-1),
                            (("distance","X","witness"),[0, 1, 32, 35]),
                            (("distance","Z","witness"),[0, 2, 64, 64])]:
            test = json.loads(json.dumps(data))
            dest = test
            for key in path[:-1]:
                dest = dest[key]
            dest[path[-1]] = value
            try:
                review(test)
            except ValueError:
                rejected += 1
            else:
                raise ValueError("accepted damaged test")
        result.update(mode="self-test only", rejected=rejected)
    else:
        raw = args.entry.read_bytes()
        result = review(json.loads(raw))
        result.update(mode="entry", entry_sha256=sha256(raw).hexdigest())
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
