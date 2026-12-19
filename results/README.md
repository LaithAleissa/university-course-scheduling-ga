# Reference results

These files document the course project and are the expected values used by `python reproduce.py --verify`.

| Directory | Contents and provenance |
| :--- | :--- |
| [reference/experiments](reference/experiments/) | Six CSV tables and ten convergence PNGs copied unchanged from the supplied code archive's `output/` directory. Quality metrics match the report's Tables 4–11; recorded runtimes differ. |
| [reference/final](reference/final/) | Final convergence PNG from the original code archive, plus timetable CSV and summary JSON transcribed from report Section 6 / Table 12. |
| [reference/appendix](reference/appendix/) | Four CSVs transcribed from report Tables 13–16, using original experiment column labels and decimal rates. Six PNGs regenerated with the supplied source code during repository preparation. |

All transcribed reference metrics were checked against freshly generated output. Runtimes are preserved as historical observations and excluded from verification. The PNGs are illustrative and are not subject to pixel-by-pixel comparison.

To recreate results, use `python reproduce.py --verify` from the root. Generated results belong in `output/`, not in the reference directories.
