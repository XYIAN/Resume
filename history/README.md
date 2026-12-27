# Resume history

One resume per year. The current resume is not here: it is built from `../resume.md` and published
as a [release](https://github.com/XYIAN/Resume/releases/latest).

| Year | File | Where it came from | SHA-256 |
|---|---|---|---|

## Rules

- One file per year, named `Kyle-Dilbeck-Resume-YYYY.pdf`, with a row in the table above. No gaps
  between the first year and the last.
- A file is a resume as it was sent that year. Its wording is never changed. Only these things may be
  taken out, and the table says so when they were:
  - pages that are not the resume (a recommendation letter that names other people);
  - contact details that are no longer current (an old phone number, an old email address).
- No file carries author metadata that names someone else.
- `tests/test_history.py` checks all of this, and that each file matches its checksum in the table.

## Adding a year

When a year is over, or after the last release of a year, take the full PDF of that year's last
release, unchanged:

```bash
gh release download v2026.12.2 --repo XYIAN/Resume --pattern Kyle-Dilbeck-Resume.pdf --output history/Kyle-Dilbeck-Resume-2026.pdf
```

```bash
shasum -a 256 history/Kyle-Dilbeck-Resume-2026.pdf
```

Add or update the row in the table with the tag and the checksum, then run `make test`. If a later
release follows in the same year, run the two commands again with the new tag and update the row.
