# Kyle Dilbeck: resume

My resume, kept as source. `resume.md` is the only place the content lives; CI renders it into a
two-page PDF and an HTML page.

- **Download the current PDF:** [Kyle-Dilbeck-Resume.pdf](https://github.com/XYIAN/Resume/releases/latest/download/Kyle-Dilbeck-Resume.pdf)
  (available once the first release is published)
- [kyledilbeck.com](https://kyledilbeck.com): portfolio, work history and contact
- [Schedule a call](https://kyledilbeck.com/booking)
- [LinkedIn](https://linkedin.com/in/kxdilbeck)

## How it works

| File | Purpose |
|---|---|
| `resume.md` | The content. Contact details are in the front matter at the top. |
| `template.html`, `resume.css` | Page layout and the print and screen styles. |
| `Makefile` | `make pdf` builds `dist/Kyle-Dilbeck-Resume.pdf` and `dist/resume.html`. |
| `scripts/check.py` | Fails the build unless the PDF is exactly two pages, shows the name, email and phone from the front matter and no other phone number, and has the right author metadata. |
| `.github/workflows/build.yml` | Builds and checks every pull request and every push to `main`; the PDF is attached to the run as an artifact. |
| `.github/workflows/release.yml` | A tag publishes the PDF as a GitHub Release. |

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

On macOS, `brew install pandoc weasyprint` plus `pip install pypdf` works as well.

## Release

Tag a commit on `main` with the year and month, for example `v2026.12` (`v2026.12.1` for a second release in the
same month). The release workflow rebuilds the PDF, refuses a tag that is not on `main`, refuses to publish if `resume.md` still contains a
`PLACEHOLDER` line, and attaches `Kyle-Dilbeck-Resume.pdf` to a new Release. The download link above
always points at the newest one.

## Older resumes

The PDF resumes from 2024 and 2025 that used to live here were removed when the repo moved to this
build. They remain in the git history.
