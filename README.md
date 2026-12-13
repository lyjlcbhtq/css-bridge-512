# Bridge 512

A binary CSS construction on 512 physical qubits with 438 logical qubits,
two identical check matrices of row weight 32, and distance four.
[Read the construction and counting argument](notes/512-438-4.md) ·
[Explore the checks in Chinese](explain.html) ·
[Read the counting argument in Chinese](证明说明.md)

The main idea is to use two kinds of checks. Every column has exactly
one **anchor**. It may also have zero, one or two shared checks. This lets
320 columns use only two incidences apiece. The anchor parity of any odd
number of columns is odd, and no two columns are identical. That makes
every support of weight one to three detectable.

The following four columns sum to zero over the binary field.

| Position | Anchor | Other check |
| ---: | --- | --- |
| 0 | A0 | |
| 1 | A0 | B1 |
| 32 | A1 | |
| 33 | A1 | B1 |

A second such set is 0, 2, 64, 66. Their single shared coordinate gives an
anticommuting logical X/Z pair. The standalone checker enumerates 37,644
distinct four-column dependencies. All have nonzero remainder after
reduction modulo the stabilizer basis.

## Precise claim

The [note](notes/512-438-4.md) gives my counting argument that if a binary
CSS code has n at most 512, distance at least 4, a CSS generating set of
maximum weight 32, and k at least 438, its parameters must be exactly
`[[512,438,4]]` and its maximum check weight must reach 32. The argument
removes pivot positions of the opposite low-weight stabilizer subspace
before counting incidences, so degeneracy is allowed. This is an argument
for peer review. The arithmetic check enumerates the permitted ranks.
The proof of the reduction is mathematical and has not been formalized.

## Reproduce

With Python 3.12, NumPy 2.x and Node.js 22 or newer, run

```sh
python family.py
python check_entry.py --self-test
python check_entry.py
node check_demo.mjs
```

Only `family.py` needs NumPy. It rechecks the archived matrices, the
construction metadata and the integer bounds. The second implementation
works directly on integer bit masks and the [entry](codes/512-438-4.json).
Its self-test also rejects six damaged inputs. The final command
cross-checks all 512 columns used by the self-contained, offline
explainer and every subset of the two examples. Open `explain.html` locally
to try switching errors on and off.

The row-major SHA-256 of either binary matrix, one byte per entry, is
`0426812c8229dd7dda8ec7a80ebf2e005d68cfc5e8a6b152eb6874cd858b1404`.

## Verification levels

The [solver certificate](certs/512-438-4.json) is the output of the
upstream SAT certifier, with 438 logical classes, no symmetry reduction
and UNSAT results at weights 1 through 3 on both sides. It replaces
the initial one-weight partial record in this reproduction. An independent
rerun needs the upstream checkout with this repository's code JSON.

```sh
uv run --frozen --extra certify python verify/sat_certify.py codes/512-438-4.json --tlim 300 --ladder --budget 670 --json
```

The [Linux workflow](.github/workflows/reproduce.yml) applies the three
entry files to a pinned upstream tree and runs its preflight. A separate
step also asks the upstream pure-CNF encoder to reproduce the distance
test with Kissat and checks both refutations with drat-trim. Its output
is a run summary. The repository ships only the solver-level certificate.
A checked refutation validates a CNF formula. It does not formally prove
the reduction from the quantum code to that formula.

## Scope and credit

Benchmark reference — [QEC Challenge, Unitary Foundation](https://github.com/unitaryfoundation/qldpc-challenge/tree/1bb55bfb58f953770019f626afde8ff22e33054a),
as of commit `1bb55bfb58f953770019f626afde8ff22e33054a`.
The challenge entry consists of the code, certificate and research note.
Everything else here supports independent reproduction. Official acceptance
and leaderboard status are determined by the challenge. No hardware
measurement, prize or literature priority is claimed. OpenAI Codex (GPT-6)
assisted @lyjlcbhtq with design, proofs, code and testing.
