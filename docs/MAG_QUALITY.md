# MAG quality tiers — MIMAG columns printed next to every MAG

Status: definitions fixed before the first run. No MAG exists yet;
the tiers below are the published MIMAG standards (Bowers et al.
2017), recorded here so quality labels cannot drift after results
are seen.

## Columns printed for every MAG

Station (joined from the run table at build time, never typed
per MAG), completeness, contamination, presence/length of 5S, 16S and 23S
rRNA genes, and tRNA count — beside the MAG identifier in every
table and figure, never in a separate file nobody opens.

## Tiers (MIMAG)

| Tier | Completeness | Contamination | Extra requirements |
| --- | --- | --- | --- |
| High-quality draft | >90% | <5% | 5S, 16S and 23S rRNA genes present, at least 18 tRNAs |
| Medium-quality draft | ≥50% | <10% | — |
| Low-quality / below medium | anything else | anything else | labelled as such, never upgraded in prose |

## Rules for this project

- Resistance and mobile-element signals are reported with the MAG
  tier attached; a signal on a low-quality MAG is written as a
  tentative signal, not a finding.
- Tier thresholds are not retuned per station or per MAG; if the
  quality estimator changes, the version is recorded and tiers
  are recomputed for all stations with the same estimator.
