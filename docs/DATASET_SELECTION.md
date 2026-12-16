# Dataset selection protocol

Status: no dataset has been chosen yet. This document fixes how the
first closed public subset will be chosen, so the choice is
auditable before any pipeline code is written around it.

## Selection criteria

A candidate study only enters the first subset when all of these hold:

- Public marine coastal or aquaculture sediment data, with a stable
  public reference (accession or DOI) that can be cited.
- Raw reads or assembled data downloadable without a private request.
- Metadata usable enough to place the samples: location, material
  (sediment or related), and study context.
- Ria Formosa context included when the metadata of a study allow it.
- Small enough to run end to end first: the first subset is a few
  studies, not a census.

## Record for each candidate

For every candidate considered, record here before choosing:

| Field | What to write |
| --- | --- |
| Study reference | Accession or DOI, with link |
| Material and place | Sediment type and coastal location |
| Data available | Reads, assemblies, or both, and download route |
| Metadata quality | Which sample fields are present or missing |
| Size | Number of samples and approximate download size |
| Decision | In the first subset, reserve, or out, with the reason |

## Next step after this protocol

Fill one row per candidate from the actual public records, choose the
first closed subset, and only then build the minimal end-to-end
skeleton around those studies.
