# Coastal AMR Observatory

**Status: design stage.** The public dataset subset has not been chosen
yet, so there is no pipeline and no result to show in this repository
yet. Verified EMO BON sediment candidates are listed in
`docs/DATASET_CANDIDATES.md` with a proposed first subset in
`docs/DECISION.md`, both pending the project owner's decision. This file records the question and the selection criteria the
first version will follow, and it will be replaced by the full
plain-language README (question, data, command, results, limitations)
once the first studies run end to end.

Design documents prepared so far: `docs/DATASET_CANDIDATES.md`,
`docs/DATASET_SELECTION.md`, `docs/DECISION.md`, `docs/FIRST_RUN.md`,
`docs/TOOLING.md`, `docs/MAG_QUALITY.md` and `docs/REPORT_TEMPLATE.md`,
plus the tested input checkers in `scripts/` (`check_run_table.py`,
`summarize_runs.py`). No data has been downloaded and no pipeline
has run yet.

Scripts prepared so far (all tested, none run on real data yet):
`scripts/check_run_table.py`, `scripts/summarize_runs.py`,
`scripts/check_mag_table.py`, `scripts/summarize_mags.py`,
`scripts/check_amr_signals.py`, `scripts/summarize_signals.py` and
`scripts/freeze_block.py`.

## Question

In coastal sediments and aquaculture settings in the Mediterranean, in
the line of the Ria Formosa thesis work, which antimicrobial
resistance signals and mobile elements can be read consistently
across public marine studies, and what would a bench test check next?

## How the dataset will be chosen

- A closed small subset of public marine coastal data, chosen for
  clear provenance and usable metadata before any code is written.
- Ria Formosa context included when the metadata of a public study
  allow it.
- The chosen subset, with its source references, will be documented
  in this repository before the pipeline is built around it.

## Planned approach

- The same method applied to every study, so results are comparable.
- Genome quality (MIMAG) reported next to each MAG.
- Resistance signals and mobile elements read in their genomic
  context, not as isolated hits.
- A public decision report per study: what is signal, what is
  uncertain, and which bench test would come next. A few studies
  running end to end with a readable report come before any scaling
  of numbers.

## Limitations

- No dataset has been selected and no analysis has been run yet.
  Nothing in this repository is a result.
- Correlation and co-occurrence are never presented as proven
  interaction.
