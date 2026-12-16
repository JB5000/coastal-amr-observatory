# Dataset candidates — public coastal sediment metagenomes

Status: candidate shortlist for the first closed subset. No subset
has been chosen yet and nothing has been downloaded. The choice
below is presented for the project owner's decision; the chosen
subset will be recorded here with its exact accessions before any
pipeline is built around it.

All candidates come from the same programme, the European Marine
Omics Biodiversity Observation Network (EMO BON), whose first
shotgun metagenomics release covers water and sediment samples
under the ENA umbrella study PRJEB51688. Using one programme first
keeps sampling and sequencing comparable across stations.

## Candidates

| Field | A. RFormosa (PRJEB51661) | B. OOB Banyuls (PRJEB51665) | C. HCMR-1 Crete (PRJEB51655) |
| --- | --- | --- | --- |
| Study reference | ENA PRJEB51661, secondary ERP136310 | ENA PRJEB51665 | ENA PRJEB51655 |
| Material and place | Sediment samples from the Ria Formosa observatory station (CCMAR, Portugal), e.g. EMOBON_RFormosa_So_1 / So_2 | Marine sediment metagenome, Bay of Banyuls-sur-Mer, Gulf of Lion, western Mediterranean (Observatoire Océanologique de Banyuls, France) | Seawater and marine sediment samples, Crete Sea, Aegean Sea, eastern Mediterranean (HCMR, Greece) |
| Data available | Public in ENA since 2024-10-24; paired-end runs with fastq files per run | Public in ENA since 2024-10-24; sediment runs with fastq files per run | Public in ENA; sediment samples collected at the station alongside seawater |
| Metadata quality | Station and sample records in ENA/BioSamples, linked from the EMO BON first-release paper | Station and sample records in ENA/BioSamples | Station coordinates and sampling design reported in the EMO BON first-release paper |
| Size | To confirm per chosen run at download step | To confirm per chosen run at download step | To confirm per chosen run at download step |
| Decision | **Proposed first subset** — it is the Ria Formosa station, so it connects directly with the thesis context | Proposed second station — western Mediterranean sediment contrast in the same programme | Proposed third station / reserve — eastern Mediterranean contrast if the first subset needs one |

## Not in the first subset

- PRJEB51664 (Villefranche Bay) is a marine **plankton** metagenome
  station, not sediment. Reserve only if a water-column comparison
  is ever added deliberately.

## How this was verified

- PRJEB51661 confirmed directly in the ENA portal API on
  2026-12-15: title "EMO BON Observatory Station RFormosa (CCMAR)",
  first public 2024-10-24.
- The other stations and the umbrella structure (PRJEB51688, with
  PRJEB51661, PRJEB51665, PRJEB51655 and PRJEB51664 among its
  component projects) confirmed from the ENA project records and
  the EMO BON first-release paper (Pavloudi et al., Biodiversity
  Data Journal, PMC11923592).
- Exact run lists, sample counts and download sizes are confirmed
  at the download step for whichever subset is chosen; they are
  not guessed here.

## Proposed first subset for decision

Start with the RFormosa sediment samples under PRJEB51661, add
Banyuls sediment runs under PRJEB51665 as the western Mediterranean
contrast, and keep HCMR-1 under PRJEB51655 as reserve. The exact
sample list is fixed after the owner decides on this proposal.
