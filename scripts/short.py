#!/usr/bin/env python3
"""Derive the one-page resume from resume.md. Prints Markdown to standard output.

The short resume has no text of its own. Everything in it is copied from resume.md:

- the front matter, the summary, the skills and the education are copied unchanged;
- the first `short_full_jobs` jobs (a number in the front matter) are copied in full,
  except list items written as `- [text]{.full-only}`, which appear on the full resume only
  (the whole item, with no other brackets in it; any other use of the marker is an error);
- every later job becomes one line: its heading text and its dates.

A job is a `### Title, Employer {.job}` heading followed by a `[dates]{.dates}` line.
"""
import re
import sys

JOB = re.compile(r"^###\s+(?P<title>.+?)\s*\{\.job\}\s*$")
DATES = re.compile(r"^\[(?P<dates>.+)\]\{\.dates\}\s*$")
FULL_ONLY = re.compile(r"- \[[^\[\]]*\]\{\.full-only\}")
SETTING = "short_full_jobs"


class SourceError(ValueError):
    """resume.md does not have the shape this script relies on."""


def split_front_matter(source):
    """Return (front matter lines including both '---' lines, body lines)."""
    lines = source.splitlines()
    if not lines or lines[0].strip() != "---":
        raise SourceError("resume.md must start with a '---' front matter block")
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return lines[: index + 1], lines[index + 1 :]
    raise SourceError("the front matter block is not closed with '---'")


def full_jobs_setting(front):
    for line in front:
        key, sep, value = line.partition(":")
        if sep and key.strip() == SETTING:
            if not value.strip().isdigit():
                raise SourceError(f"{SETTING} must be a whole number")
            return int(value)
    raise SourceError(f"the front matter has no {SETTING}")


def list_items(lines):
    """Group lines into list items ('- ' line plus its indented continuation lines) and others."""
    groups = []
    for line in lines:
        if line.startswith("- "):
            groups.append([line])
        elif groups and groups[-1][0].startswith("- ") and line.startswith("  "):
            groups[-1].append(line)
        else:
            groups.append([line])
    return groups


def drop_full_only(lines):
    kept = []
    for group in list_items(lines):
        if FULL_ONLY.fullmatch(" ".join(line.strip() for line in group)):
            continue
        kept.extend(group)
    return kept


def one_line(title, lines):
    for line in lines:
        match = DATES.match(line)
        if match:
            return f"**{title}** [{match.group('dates')}]{{.when}}"
    raise SourceError(f"the job '{title}' has no [dates]{{.dates}} line")


def shorten(source):
    front, body = split_front_matter(source)
    full_jobs = full_jobs_setting(front)

    # Cut the body into blocks that each start at a '## ' or '### ' heading.
    blocks, current = [], []
    for line in body:
        if line.startswith("## ") or line.startswith("### "):
            blocks.append(current)
            current = []
        current.append(line)
    blocks.append(current)

    out, earlier, seen = list(front), [], 0
    for block in blocks:
        match = JOB.match(block[0]) if block else None
        if block and not match and block[0].startswith("### ") and ".job" in block[0]:
            raise SourceError(f"job heading not understood, write it as '### Title {{.job}}': {block[0]}")
        if not match:
            if earlier:
                out += ["::: {.earlier}"] + earlier + [":::", ""]
                earlier = []
            out += block
            continue
        seen += 1
        if seen <= full_jobs:
            out += drop_full_only(block)
        else:
            earlier += [one_line(match.group("title"), block[1:]), ""]
    if earlier:
        out += ["::: {.earlier}"] + earlier + [":::", ""]
    if seen < full_jobs:
        raise SourceError(f"{SETTING} is {full_jobs} but resume.md has only {seen} jobs")
    for line in out:
        if "full-only" in line:
            raise SourceError(
                "a {.full-only} marker was not understood; write the whole list item as "
                f"'- [text]{{.full-only}}', inside a job that is shown in full: {line.strip()}"
            )
    return "\n".join(out) + "\n"


def main(argv):
    if len(argv) != 1:
        print("usage: short.py resume.md", file=sys.stderr)
        return 2
    with open(argv[0], encoding="utf-8") as handle:
        source = handle.read()
    try:
        sys.stdout.write(shorten(source))
    except SourceError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
