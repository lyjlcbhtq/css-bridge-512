## Code submission

- Parameters are [[512,438,4]] with maximum check weight 32.
- The verifier places this CSS entry in the unrestricted / weight-9plus class.
- Both X and Z have weight-four logical witnesses. The accompanying solver-level certificate reports UNSAT at weights 1, 2 and 3 on each side. It was produced by the upstream `verify/sat_certify.py` with CryptoMiniSat 5.14, 438 logical classes and no symmetry reduction.
- The submission search ran 20,000 RIS trials per side and 2,000,000 accelerator trials per side at pair depth 8. The preliminary checks included 16 orbit folds and 29,225 Sisyphus steps.
- The family tag is `other`.

### What frontier does this advance?

On the board at `1bb55bfb58f953770019f626afde8ff22e33054a`, the submission tool reports `board_advancing=true` with no dominators or ties in the unrestricted, any-weight comparison. For example, `codes/585-355-3.json` uses checks of weight 32 as well. This candidate reduces n from 585 to 512 and increases k from 355 to 438 with a witnessed distance of 4. The score using that witness is 13.6875.

Each of 16 anchor rows owns one singleton, 20 pairs and 11 triples. Assigning one anchor to every column lets weight-two columns coexist with the parity constraint on all odd sums. The triples trace a short path and nine independent edges on 21 shared rows. Using a graph twice ensures even intersections.

The [research note](notes/512-438-4.md) gives the complete ordering and a counting argument for the k limit under n at most 512, distance at least four and binary CSS checks of weight at most 32. It also gives two weight-four supports whose odd intersection witnesses a logical pair. I would particularly appreciate review of the pivot deletion argument for degenerate codes. Those mathematical arguments are separate from the public certificate tier.

### Reproducing the certificate

```sh
uv run --frozen --extra certify python verify/sat_certify.py codes/512-438-4.json --tlim 300 --ladder --budget 670 --json
```

The entry carries the certifier's solver record in place of the initial single-weight partial certificate. This level requires a solver rerun for independent verification. It has no machine-checked reduction or proof-log claim.

### Checklist

- [x] One code JSON conforming to `schema/code.schema.json`
- [x] Distance witnesses on both sides
- [x] `python verify/qldpc_verify.py codes/512-438-4.json` passes locally
- [x] Construction and attribution in `provenance`
- [x] No equivalent entry in the pinned board comparison by exact fingerprint and WL signature including local Hadamard images

OpenAI Codex (GPT-6) assisted with the construction, counting proof, implementation and testing.
