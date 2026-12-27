#!/usr/bin/env python3
"""Check the built resume PDF against resume.md.

Fails when the PDF does not have the expected number of pages (--pages, two by default), when
the name, email or phone from the front matter is missing from it, when it shows any other
phone number, or when its author metadata is wrong. With --release it also fails while the
source still holds a PLACEHOLDER line.

With --within FULL.pdf it also fails when the PDF shows a line of text that FULL.pdf does not
have, or has in a different order. This is the rule for the one-page resume: everything on
it is also on the full one, in the same order. Lines are compared with all white space
removed, so it does not matter where a line wraps. It compares visible text only: a line cut
short would still pass, so the one-page resume must come from scripts/short.py, not by hand.

The front matter is read as plain `key: value` lines (optionally quoted), not as full YAML.
"""
import argparse
import re
import sys

from pypdf import PdfReader

PAGES = 2
# Marks that WeasyPrint draws rather than text of the resume: list bullets.
MARKS = "•"
# Separators between digit groups: none, space, dot, or any hyphen or dash.
SEP = r"[\s.\-‐-―]{0,2}"
PHONE = re.compile(r"(?<!\d)\(?\d{3}\)?" + SEP + r"\d{3}" + SEP + r"\d{4}(?!\d)")


def last_ten(text):
    return re.sub(r"\D", "", text)[-10:]


def pdf_lines(reader):
    """Return the text lines of every page."""
    lines = []
    for page in reader.pages:
        lines.extend((page.extract_text() or "").replace("\u00a0", " ").splitlines())
    return lines


def squash(text):
    """Drop white space and drawn marks, so that text compares the same however it wraps."""
    return re.sub(r"\s+", "", text.replace("\u00a0", " ")).translate({ord(mark): None for mark in MARKS})


def lines_not_within(reader, full_reader):
    """Return the lines of one PDF that do not appear, as running text and in the same order, in the other.

    Each line is looked for after the place where the previous line was found, so text that is
    moved under another heading is reported, not only text that is new.
    """
    full = squash(" ".join(pdf_lines(full_reader)))
    missing, position = [], 0
    for line in pdf_lines(reader):
        wanted = squash(line)
        if not wanted:
            continue
        found = full.find(wanted, position)
        if found < 0:
            missing.append(line.strip())
        else:
            position = found + len(wanted)
    return missing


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
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            fields[key.strip()] = value
    return fields


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--release", action="store_true", help="also fail on a PLACEHOLDER line")
    parser.add_argument("--pages", type=int, default=PAGES, help="expected page count (default 2)")
    parser.add_argument("--within", metavar="FULL.pdf", help="every line must also be in this PDF")
    parser.add_argument("pdf")
    parser.add_argument("source")
    args = parser.parse_args(argv)

    with open(args.source, encoding="utf-8") as handle:
        source = handle.read()
    fields = front_matter(source)
    reader = PdfReader(args.pdf)
    text = " ".join(page.extract_text() or "" for page in reader.pages)
    text = text.replace(" ", " ")
    errors = []

    if len(reader.pages) != args.pages:
        errors.append(f"PDF has {len(reader.pages)} pages; it must have exactly {args.pages}")

    if args.within:
        for line in lines_not_within(reader, PdfReader(args.within)):
            errors.append(f"the line {line!r} is not in {args.within}, or not in the same order")

    allowed = last_ten(fields.get("phone", ""))
    found = {last_ten(match) for match in PHONE.findall(text)}
    if allowed and allowed not in found:
        errors.append("the phone number from the front matter is not in the PDF")
    for number in sorted(found - {allowed}):
        errors.append(f"PDF shows a phone number ending {number[-4:]} that is not the one in the front matter")

    for key in ("name", "email"):
        value = fields.get(key, "")
        if not value:
            errors.append(f"resume.md front matter has no {key}")
        elif value not in text:
            errors.append(f"the {key} from the front matter is not in the PDF text")

    name = fields.get("name", "")
    author = (reader.metadata.author if reader.metadata else None) or ""
    if author != name:
        errors.append(f"PDF author metadata is {author!r}; expected {name!r}")

    if "PLACEHOLDER" in source:
        message = "resume.md still holds a PLACEHOLDER line"
        if args.release:
            errors.append(message + "; a release must not ship one")
        else:
            print(f"warning: {message}")

    for error in errors:
        print(f"error: {error}")
    if errors:
        return 1
    within = f"; every line is also in {args.within}" if args.within else ""
    print(f"ok: {args.pages} pages; name, email, phone and author match resume.md{within}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
