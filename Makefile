# Build the resume. `make` builds both PDFs and both HTML pages; `make check` verifies the PDFs;
# `make test` runs the tests of the scripts and of history/.
OUT := dist
PDF := $(OUT)/Kyle-Dilbeck-Resume.pdf
HTML := $(OUT)/resume.html
SHORT_MD := $(OUT)/resume-one-page.md
SHORT_HTML := $(OUT)/resume-one-page.html
SHORT_PDF := $(OUT)/Kyle-Dilbeck-Resume-One-Page.pdf
PYTHON ?= python3
PANDOC := pandoc --from markdown --to html5 --wrap=none --template template.html

.PHONY: all html pdf check release-check test clean
all: pdf
html: $(HTML) $(SHORT_HTML)
pdf: $(PDF) $(SHORT_PDF)

$(HTML): resume.md template.html resume.css
	mkdir -p $(OUT)
	$(PANDOC) resume.md --output $(HTML)
	cp resume.css $(OUT)/resume.css

# The one-page resume is derived from resume.md; it has no source of its own.
$(SHORT_MD): resume.md scripts/short.py
	mkdir -p $(OUT)
	$(PYTHON) scripts/short.py resume.md > $(SHORT_MD) || { rm -f $(SHORT_MD); exit 1; }

$(SHORT_HTML): $(SHORT_MD) template.html resume.css
	$(PANDOC) $(SHORT_MD) --variable variant=one-page --output $(SHORT_HTML)
	cp resume.css $(OUT)/resume.css

$(PDF): $(HTML)
	weasyprint $(HTML) $(PDF)

$(SHORT_PDF): $(SHORT_HTML)
	weasyprint $(SHORT_HTML) $(SHORT_PDF)

check: $(PDF) $(SHORT_PDF)
	$(PYTHON) scripts/check.py --pages 2 $(PDF) resume.md
	$(PYTHON) scripts/check.py --pages 1 --within $(PDF) $(SHORT_PDF) resume.md

release-check: $(PDF) $(SHORT_PDF)
	$(PYTHON) scripts/check.py --release --pages 2 $(PDF) resume.md
	$(PYTHON) scripts/check.py --release --pages 1 --within $(PDF) $(SHORT_PDF) resume.md

test:
	$(PYTHON) -m pytest -q tests

clean:
	rm -rf $(OUT)
