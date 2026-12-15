#!/usr/bin/env python3
"""Check the built resume PDF.

Fails when the PDF is not exactly two pages, shows a phone number other than the one in the
front matter of resume.md, or carries the wrong author metadata. With --release it also fails
while the source still holds a PLACEHOLDER line.
"""
import re
import sys

from pypdf import PdfReader

PAGES = 2
PHONE = re.compile(r"\(?\b\d{3}\)?[\s.-]{0,2}\d{3}[\s.-]\d{4}\b")


def digits(text):
    return re.sub(r"\D", "", text)


def front_matter(source):
    """Return the key: value pairs between the first two '---' lines."""
    lines = source.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip()
    return fields


def main(argv):
    release = "--release" in argv
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        print("usage: check.py [--release] <resume.pdf> <resume.md>")
        return 2
    pdf_path, source_path = args
    with open(source_path, encoding="utf-8") as handle:
        source = handle.read()
    fields = front_matter(source)
    reader = PdfReader(pdf_path)
    text = " ".join(page.extract_text() or "" for page in reader.pages)
    errors = []

    if len(reader.pages) != PAGES:
        errors.append(f"PDF has {len(reader.pages)} pages; it must have exactly {PAGES}")

    allowed = digits(fields.get("phone", ""))
    for found in sorted({digits(m) for m in PHONE.findall(text)}):
        if found != allowed:
            errors.append(f"PDF shows a phone number ending {found[-4:]} that is not the one in the front matter")

    name = fields.get("name", "")
    if not name:
        errors.append("resume.md front matter has no name")
    elif name not in text:
        errors.append("the name from the front matter is not in the PDF text")
    author = (reader.metadata.author if reader.metadata else None) or ""
    if author != name:
        errors.append(f"PDF author metadata is {author!r}; expected {name!r}")

    if "PLACEHOLDER" in source:
        message = "resume.md still holds a PLACEHOLDER line"
        if release:
            errors.append(message + "; a release must not ship one")
        else:
            print(f"warning: {message}")

    for error in errors:
        print(f"error: {error}")
    if errors:
        return 1
    print(f"ok: {PAGES} pages, contact details and metadata match resume.md")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
