# Build the resume. `make` builds the HTML and the PDF; `make check` verifies the PDF.
OUT := dist
PDF := $(OUT)/Kyle-Dilbeck-Resume.pdf
HTML := $(OUT)/resume.html
PYTHON ?= python3

.PHONY: all html pdf check release-check clean
all: pdf
html: $(HTML)
pdf: $(PDF)

$(HTML): resume.md template.html resume.css
	mkdir -p $(OUT)
	pandoc resume.md --from markdown --to html5 --wrap=none --template template.html --output $(HTML)
	cp resume.css $(OUT)/resume.css

$(PDF): $(HTML)
	weasyprint $(HTML) $(PDF)

check: $(PDF)
	$(PYTHON) scripts/check.py $(PDF) resume.md

release-check: $(PDF)
	$(PYTHON) scripts/check.py --release $(PDF) resume.md

clean:
	rm -rf $(OUT)
