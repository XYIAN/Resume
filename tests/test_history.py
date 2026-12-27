"""history/: one resume per year, listed in history/README.md, with nothing private in it."""
import hashlib
import pathlib
import re

import pytest
from pypdf import PdfReader

import check

ROOT = pathlib.Path(__file__).resolve().parent.parent
HISTORY = ROOT / "history"
ROW = re.compile(r"^\|\s*(?P<year>\d{4})\s*\|\s*\[(?P<file>[^\]]+)\]\((?P<link>[^)]+)\)\s*\|.*\|\s*`(?P<sha>[0-9a-f]{64})`\s*\|\s*$")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
FIRST_YEAR = 2024
# Contact details a history file may show besides those in resume.md today. When the phone
# number or the email address in resume.md changes, put the old one here, so that the files
# of the years that showed it stay unchanged.
KEPT_PHONES = set()
KEPT_EMAILS = set()


def rows():
    text = (HISTORY / "README.md").read_text(encoding="utf-8")
    return [match.groupdict() for match in map(ROW.match, text.splitlines()) if match]


def front_matter():
    return check.front_matter((ROOT / "resume.md").read_text(encoding="utf-8"))


def pdfs():
    return sorted(HISTORY.glob("*.pdf"))


def pdf_text(path):
    """The visible text, the link targets and the metadata values of a PDF, as one string."""
    reader = PdfReader(path)
    parts = [page.extract_text() or "" for page in reader.pages]
    for page in reader.pages:
        for annotation in page.get("/Annots") or []:
            action = annotation.get_object().get("/A") or {}
            parts.append(str(action.get("/URI", "")))
    parts.extend(str(value) for value in (reader.metadata or {}).values())
    if reader.xmp_metadata is not None:
        parts.append(reader.xmp_metadata.stream.get_data().decode("utf-8", "replace"))
    return " ".join(parts)


def test_the_table_has_a_row_per_year_without_gaps():
    years = [int(row["year"]) for row in rows()]
    assert years, "history/README.md has no table rows"
    assert years == list(range(FIRST_YEAR, FIRST_YEAR + len(years)))


def test_files_are_named_by_year_and_match_the_table():
    listed = {row["file"] for row in rows()}
    for row in rows():
        assert row["file"] == f"Kyle-Dilbeck-Resume-{row['year']}.pdf"
        assert row["link"] == row["file"]
    assert listed == {path.name for path in pdfs()}


def test_checksums_in_the_table_match_the_files():
    for row in rows():
        digest = hashlib.sha256((HISTORY / row["file"]).read_bytes()).hexdigest()
        assert digest == row["sha"], row["file"]


@pytest.mark.parametrize("path", pdfs(), ids=lambda path: path.name)
def test_no_other_phone_number_or_email(path):
    fields = front_matter()
    text = pdf_text(path)
    phones = {check.last_ten(match) for match in check.PHONE.findall(text)}
    assert phones <= {check.last_ten(fields["phone"])} | KEPT_PHONES
    emails = {match.lower() for match in EMAIL.findall(text)}
    assert emails <= {fields["email"].lower()} | KEPT_EMAILS


@pytest.mark.parametrize("path", pdfs(), ids=lambda path: path.name)
def test_no_recommendation_letter(path):
    squashed = re.sub(r"\s+", "", pdf_text(path)).lower()
    assert "towhomitmayconcern" not in squashed
    assert "letterofrecommendation" not in squashed


@pytest.mark.parametrize("path", pdfs(), ids=lambda path: path.name)
def test_metadata_names_nobody_else(path):
    metadata = PdfReader(path).metadata
    name = front_matter()["name"]
    for key in ("/Author", "/Creator", "/Title", "/Subject", "/Keywords"):
        value = str((metadata or {}).get(key, ""))
        if key == "/Author":
            assert value in ("", name), f"{key} is {value!r}"
        elif key == "/Creator":
            assert value == "", f"{key} is {value!r}"
        else:
            assert value == "" or name in value, f"{key} is {value!r}"


def test_there_is_a_pdf_to_check():
    assert pdfs(), "history/ holds no PDF"
