# Tooling proposal — one pipeline for every station (pending owner decision)

Status: proposal written for the project owner's decision. No
subset is chosen and nothing has been downloaded or run yet.

## Proposal

Build the first run on **nf-core/mag** — the pipeline family this
work already uses locally (custom Medaka variant and the
Bioinformatics-Helper knowledge base) — so assembly, binning and
annotation come from one containerised, version-pinned workflow
for every station, instead of a hand-assembled chain of tools
that can drift between RFormosa and Banyuls.

Concretely, the freeze at the download step records:

- the nf-core/mag version and full configuration used;
- the container/profile settings, identical for all stations;
- where AMR and mobile-element screening attaches to the pipeline
  output (MAGs with their MIMAG quality rows), with versions.

## Why not a bespoke chain first

The comparison across stations is the science here; the method
must be boring and identical. A bespoke chain can come later for
a named reason recorded in the report — not as the starting
point, and never tuned per station to make a station look better.

## What would change this proposal

If the chosen subset's data (once inspected at download) cannot
go through nf-core/mag as-is, the report records the concrete
blocker and the smallest deviation, before any run.
