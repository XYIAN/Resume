#!/usr/bin/env python3
"""Check the built resume PDF against resume.md.

Fails when the PDF is not exactly two pages, when the name, email or phone from the front
matter is missing from it, when it shows any other phone number, or when its author metadata
is wrong. With --release it also fails while the source still holds a PLACEHOLDER line.

The front matter is read as plain `key: value` lines (optionally quoted), not as full YAML.
"""
import argparse
import re
import sys

from pypdf import PdfReader

PAGES = 2
# Separators between digit groups: none, space, dot, or any hyphen or dash.
SEP = r"[\s.\-‐-―]{0,2}"
PHONE = re.compile(r"(?<!\d)\(?\d{3}\)?" + SEP + r"\d{3}" + SEP + r"\d{4}(?!\d)")


def last_ten(text):
    return re.sub(r"\D", "", text)[-10:]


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

    if len(reader.pages) != PAGES:
        errors.append(f"PDF has {len(reader.pages)} pages; it must have exactly {PAGES}")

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
    print(f"ok: {PAGES} pages; name, email, phone and author match resume.md")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
