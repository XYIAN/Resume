# Kyle Dilbeck: resume

My resume, kept as source. `resume.md` is the only place the content lives. CI renders it into
two PDFs, and the repo keeps one resume per year as a history.

| Version | What it is | Download |
|---|---|---|
| Full | Two pages, every job with its details. | [Kyle-Dilbeck-Resume.pdf](https://github.com/XYIAN/Resume/releases/latest/download/Kyle-Dilbeck-Resume.pdf) |
| One page | The three most recent jobs in full, earlier jobs as one line each. | [Kyle-Dilbeck-Resume-One-Page.pdf](https://github.com/XYIAN/Resume/releases/latest/download/Kyle-Dilbeck-Resume-One-Page.pdf) (from the first release after `v2026.12.2`) |
| By year | One resume for each year since 2024. | [history/](history/README.md) |

- [kyledilbeck.com](https://kyledilbeck.com): portfolio, work history and contact
- [Schedule a call](https://kyledilbeck.com/booking)
- [LinkedIn](https://linkedin.com/in/kxdilbeck)

## How it works

| File | Purpose |
|---|---|
| `resume.md` | The content of both versions. Contact details and `short_full_jobs` are in the front matter at the top. |
| `scripts/short.py` | Derives the one-page resume from `resume.md`. It copies; it never adds text. |
| `template.html`, `resume.css` | Page layout and the print and screen styles for both versions. |
| `Makefile` | `make pdf` builds both PDFs and both HTML pages into `dist/`. |
| `scripts/check.py` | Fails the build unless a PDF has the expected number of pages, shows the name, email and phone from the front matter and no other phone number, and has the right author metadata. For the one-page PDF it also fails if any line is not in the full PDF. |
| `tests/` | Tests for the two scripts and for the rules of `history/`. |
| `history/` | One PDF per year and a table of where each came from. |
| `.github/workflows/build.yml` | Builds, checks and tests every pull request and every push to `main`; the PDFs are attached to the run as an artifact. |
| `.github/workflows/release.yml` | A tag publishes both PDFs as a GitHub Release. |

## The one-page version

There is no second source file. `scripts/short.py` reads `resume.md` and:

- copies the summary, the skills and the education unchanged;
- copies the first `short_full_jobs` jobs in full (the number is in the front matter; it is 3);
- turns every later job into one line: its title, employer and dates;
- leaves out the bullets written as `- [text]{.full-only}`. Those are on the full resume only, and are
  how the short one is kept to a page.

To change the wording of either version, edit `resume.md`. To make room on the short one, mark a
bullet `{.full-only}` or lower `short_full_jobs`. `make check` fails if the short PDF is not exactly
one page or shows a line the full PDF does not have.

## Build it locally

You need [pandoc](https://pandoc.org), Python 3 and, for identical line breaks, the Liberation Sans
font (Arial or Helvetica gives the same metrics). On Linux, WeasyPrint also needs the Pango
libraries; the package list is in `.github/workflows/build.yml`.

```bash
pip install -r requirements.txt
```

```bash
make pdf
```

```bash
make check
```

```bash
make test
```

`make pdf` writes `dist/Kyle-Dilbeck-Resume.pdf` and `dist/Kyle-Dilbeck-Resume-One-Page.pdf`.
`make check` checks those two files. `make test` runs the tests in `tests/`, which need the
`weasyprint` command.

On macOS, `brew install pandoc weasyprint` plus `pip install pypdf pytest` works as well.

## Release

Tag a commit on `main` with the year and month, for example `v2026.12` (`v2026.12.1` for a second release in the
same month). The release workflow rebuilds both PDFs, refuses a tag that is not on `main`, refuses to publish if `resume.md` still contains a
`PLACEHOLDER` line, and attaches `Kyle-Dilbeck-Resume.pdf` and `Kyle-Dilbeck-Resume-One-Page.pdf` to a new Release. The download links above
always point at the newest one.

## History

[`history/`](history/README.md) keeps one resume per year, named `Kyle-Dilbeck-Resume-YYYY.pdf`.
The years before this build (2024 and 2025) are the PDFs that used to live in this repo, taken from
its git history. From 2026 on, the year's file is the full PDF of that year's last release.
`history/README.md` says where each file came from, what was removed from it and how to add a year.
