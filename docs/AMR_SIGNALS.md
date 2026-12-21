# AMR and mobile-element signal table format

Status: format fixed before the first run (FIRST_RUN.md step 4).
One row per signal found on a MAG; the report template
(REPORT_TEMPLATE.md) writes claims only from rows of this table.

## Columns

| Column | Content |
| --- | --- |
| `mag_id` | MAG carrying the signal, as in the MAG quality table |
| `contig` | Contig the signal sits on |
| `signal_type` | `amr` for antimicrobial-resistance signals, `mobile_element` for mobile genetic elements |
| `name` | Gene or element name as annotated |
| `context_note` | Genomic context in words: neighbours, plasmid/virus-like context if supported, or "isolated hit" |

## Rules

- A signal without a written context_note does not enter the
  report; "isolated hit" is a valid note and stays tentative.
- The MAG quality tier (MAG_QUALITY.md) is joined at report
  time, never copied into this table by hand, so a tier change
  cannot leave stale labels behind.
- Duplicate (mag, contig, type, name) rows are duplicates to
  resolve, not extra evidence.
