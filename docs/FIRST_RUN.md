# First run plan (once the owner decides the subset)

Status: plan only. No subset is chosen and nothing has been
downloaded yet. This page fixes the steps of the first end-to-end
run so the result is decided step by step.

## Steps

| Step | Input | Output | Check before moving on |
| --- | --- | --- | --- |
| 1. Acquire | Chosen subset (RFormosa proposed first, Banyuls contrast; see DECISION.md) | Raw reads under `data/raw/` (never committed), run list with counts and sizes | Public run records match what was downloaded |
| 2. Assemble and bin | Reads from step 1, same method for every study | MAGs per sample | Method and versions identical across studies; no per-study tuning |
| 3. Quality | MAGs | MIMAG quality table next to each MAG | Every MAG carries its quality row; incomplete MAGs are labelled, not hidden |
| 4. Resistance in context | MAGs + functional annotation | AMR signals and mobile elements in genomic context | Each signal names its EXTRA contig/MAG context; isolated hits are marked as such |
| 5. Report | Tables from steps 3–4 | Decision report: what is signal, what is uncertain, which bench test comes next | Every claim links to its table; uncertain stays uncertain in writing |

## Rules for the first run

- One command reruns the chain; containers pin the tools.
- One station end to end before adding the contrast station.
- The thesis context (Ria Formosa) is stated where it matters and
  never used to upgrade a weak signal.
