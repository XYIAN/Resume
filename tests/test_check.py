"""scripts/check.py: each rule must be able to fail."""
import check
from conftest import HEADER


def run(capsys, *args):
    code = check.main([str(arg) for arg in args])
    return code, capsys.readouterr().out


def test_a_correct_pdf_passes(make_pdf, source, capsys):
    pdf = make_pdf("ok", [HEADER, ["Second page"]])
    code, out = run(capsys, pdf, source)
    assert code == 0, out
    assert "ok: 2 pages" in out


def test_the_default_is_two_pages(make_pdf, source, capsys):
    code, out = run(capsys, make_pdf("one", [HEADER]), source)
    assert code == 1
    assert "PDF has 1 pages; it must have exactly 2" in out


def test_pages_option_sets_the_expected_count(make_pdf, source, capsys):
    code, out = run(capsys, "--pages", "1", make_pdf("one", [HEADER]), source)
    assert code == 0, out
    code, out = run(capsys, "--pages", "1", make_pdf("two", [HEADER, ["More"]]), source)
    assert code == 1
    assert "PDF has 2 pages; it must have exactly 1" in out


def test_a_foreign_phone_number_fails(make_pdf, source, capsys):
    pdf = make_pdf("phone", [HEADER + ["Call 555-010-0142"], ["Second page"]])
    code, out = run(capsys, pdf, source)
    assert code == 1
    assert "ending 0142" in out


def test_wrong_author_metadata_fails(make_pdf, source, capsys):
    pdf = make_pdf("author", [HEADER, ["Second page"]], author="Someone Else")
    code, out = run(capsys, pdf, source)
    assert code == 1
    assert "author metadata" in out


def test_within_passes_when_every_line_is_in_the_full_pdf(make_pdf, source, capsys):
    full = make_pdf("full", [HEADER + ["Built the thing.", "Ran the team."], ["Older job detail."]])
    short_pdf = make_pdf("short", [HEADER + ["Ran the team."]])
    code, out = run(capsys, "--pages", "1", "--within", full, short_pdf, source)
    assert code == 0, out
    assert "every line is also in" in out


def test_within_fails_on_a_line_the_full_pdf_does_not_have(make_pdf, source, capsys):
    full = make_pdf("full", [HEADER + ["Built the thing."], ["Older job detail."]])
    short_pdf = make_pdf("short", [HEADER + ["Built the thing.", "Won an award nobody mentioned."]])
    code, out = run(capsys, "--pages", "1", "--within", full, short_pdf, source)
    assert code == 1
    assert "Won an award nobody mentioned." in out
    assert "is not in" in out


def test_within_ignores_where_lines_wrap(make_pdf, source, capsys):
    sentence = "This sentence is long enough that it wraps differently " * 4
    full = make_pdf("full", [HEADER + [sentence + "in the full one."], ["Second page"]])
    short_pdf = make_pdf("short", [HEADER + [sentence.strip()]])
    code, out = run(capsys, "--pages", "1", "--within", full, short_pdf, source)
    assert code == 0, out


def test_within_fails_when_a_line_is_moved(make_pdf, source, capsys):
    full = make_pdf("full", [HEADER + ["Job one", "Led the team.", "Job two", "Wrote the docs."], ["More"]])
    short_pdf = make_pdf("short", [HEADER + ["Job one", "Wrote the docs.", "Job two", "Led the team."]])
    code, out = run(capsys, "--pages", "1", "--within", full, short_pdf, source)
    assert code == 1
    assert "not in the same order" in out
