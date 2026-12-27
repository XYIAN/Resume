# Resume history

One resume per year. The current resume is not here: it is built from `../resume.md` and published
as a [release](https://github.com/XYIAN/Resume/releases/latest).

| Year | File | Where it came from | SHA-256 |
|---|---|---|---|
| 2024 | [Kyle-Dilbeck-Resume-2024.pdf](Kyle-Dilbeck-Resume-2024.pdf) | `KyleDilbeck_Resume_2024_October.pdf` as of commit `f887a62^` in this repo. Pages 1 to 3 of 4. Taken out: the recommendation letter (page 4) and the line and arrow pointing at it, the phone number and email address of that time with their links (a link to kyledilbeck.com that lay over them went with them), the file's metadata. | `eeac8a62d061a99281b5d6ee8d8c19b0e6deaa770a0913ea71510a1e79ac4a84` |
| 2025 | [Kyle-Dilbeck-Resume-2025.pdf](Kyle-Dilbeck-Resume-2025.pdf) | `KyleDilbeck_Resume_2025_May.pdf` as of commit `f887a62^` in this repo. Pages 1 to 5 of 7. Taken out: an empty page (6), the recommendation letter (page 7), the file's metadata. | `6d893c817f9aa034cb40aef1873b81b9ae71964f2fe0155257388984991f2abc` |
| 2026 | [Kyle-Dilbeck-Resume-2026.pdf](Kyle-Dilbeck-Resume-2026.pdf) | Release [`v2026.12.3`](https://github.com/XYIAN/Resume/releases/tag/v2026.12.3), `Kyle-Dilbeck-Resume.pdf`, unchanged. It is byte for byte the same file as in `v2026.12.2`. | `5d0a5190219ac3c4a83b783bd657848fb2500fc421e12399cfc70fd939ba55b4` |

## Rules

- One file per year, named `Kyle-Dilbeck-Resume-YYYY.pdf`, with a row in the table above. No gaps
  between the first year and the last.
- A file is a resume as it was sent that year. Its wording is never changed. Only these things may be
  taken out, and the table says so when they were:
  - pages that are not the resume (a recommendation letter that names other people), and a line
    that only points at such a page;
  - contact details that are no longer current (an old phone number, an old email address).
- No file carries author metadata that names someone else.
- The originals of 2024 and 2025 stay in the git history; other resumes of those years are there too
  (`git log --diff-filter=D --name-only -- '*.pdf'` lists them).
- `tests/test_history.py` checks all of this, and that each file matches its checksum in the table.

## Adding a year

When a year is over, or after the last release of a year, take the full PDF of that year's last
release, unchanged:

```bash
gh release download v2026.12.3 --repo XYIAN/Resume --pattern Kyle-Dilbeck-Resume.pdf --output history/Kyle-Dilbeck-Resume-2026.pdf
```

```bash
shasum -a 256 history/Kyle-Dilbeck-Resume-2026.pdf
```

Add or update the row in the table with the tag and the checksum, then run `make test`. If a later
release follows in the same year, run the two commands again with the new tag and update the row.
