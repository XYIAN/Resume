"""scripts/short.py: the one-page resume is derived from resume.md and adds nothing of its own."""
import re

import pytest

import short

SOURCE = """---
name: Test Person
short_full_jobs: 2
---

## Summary

A summary line.

## Experience

### Lead, Alpha {.job}

[2024 to present]{.dates}

- Alpha bullet one.
- [Alpha bullet two, which is long
  and wraps onto a second line.]{.full-only}
- Alpha bullet three.

### Senior, Beta {.job}

[2022 to 2024 · Remote]{.dates}

- Beta bullet one.

### Junior, Gamma {.job}

[2020 to 2022]{.dates}

- Gamma bullet one.
- Gamma bullet two.

### Intern, Delta & Sons {.job}

[2019 to 2020 · On-site]{.dates}

- Delta bullet one.

## Education

**B.S. Something**, Somewhere, 2019
"""


def test_recent_jobs_are_kept_in_full():
    out = short.shorten(SOURCE)
    assert "### Lead, Alpha {.job}" in out
    assert "- Alpha bullet one." in out
    assert "### Senior, Beta {.job}" in out
    assert "- Beta bullet one." in out


def test_older_jobs_become_one_line_each():
    out = short.shorten(SOURCE)
    assert "**Junior, Gamma** [2020 to 2022]{.when}" in out
    assert "**Intern, Delta & Sons** [2019 to 2020 · On-site]{.when}" in out
    assert "Gamma bullet" not in out
    assert "Delta bullet" not in out
    assert "### Junior, Gamma" not in out


def test_full_only_bullets_are_left_out_of_the_short_one():
    out = short.shorten(SOURCE)
    assert "Alpha bullet two" not in out
    assert "second line" not in out
    assert "- Alpha bullet three." in out
    assert "full-only" not in out


def test_other_sections_and_front_matter_are_copied_unchanged():
    out = short.shorten(SOURCE)
    assert out.startswith("---\nname: Test Person\nshort_full_jobs: 2\n---\n")
    assert "## Summary\n\nA summary line.\n" in out
    assert "## Education\n\n**B.S. Something**, Somewhere, 2019\n" in out


def test_older_jobs_sit_between_the_full_jobs_and_education():
    out = short.shorten(SOURCE)
    assert out.index("Beta bullet one") < out.index("Junior, Gamma") < out.index("## Education")


def test_nothing_is_invented():
    """Every word of the short Markdown is a word of the source."""
    words = lambda text: set(re.findall(r"[A-Za-z0-9&]+", text))
    extra = words(short.shorten(SOURCE)) - words(SOURCE) - {"earlier", "when"}
    assert not extra


def test_the_number_of_full_jobs_comes_from_the_front_matter():
    out = short.shorten(SOURCE.replace("short_full_jobs: 2", "short_full_jobs: 3"))
    assert "### Junior, Gamma {.job}" in out
    assert "- Gamma bullet two." in out
    assert "**Intern, Delta & Sons** [2019 to 2020 · On-site]{.when}" in out


def test_a_missing_setting_is_an_error():
    with pytest.raises(short.SourceError, match="short_full_jobs"):
        short.shorten(SOURCE.replace("short_full_jobs: 2\n", ""))


def test_asking_for_more_full_jobs_than_exist_is_an_error():
    with pytest.raises(short.SourceError, match="only 4 jobs"):
        short.shorten(SOURCE.replace("short_full_jobs: 2", "short_full_jobs: 9"))


def test_a_job_without_dates_is_an_error():
    with pytest.raises(short.SourceError, match="Delta"):
        short.shorten(SOURCE.replace("[2019 to 2020 · On-site]{.dates}\n", ""))


@pytest.mark.parametrize(
    "item",
    [
        "* [Alpha star bullet.]{.full-only}",
        "- [Alpha bullet.]{.full-only}.",
        "- [Alpha bullet.]{.full-only .other}",
        "- See [a link](https://example.com) and [more]{.full-only}",
    ],
)
def test_a_marker_that_is_not_understood_is_an_error(item):
    with pytest.raises(short.SourceError, match="full-only"):
        short.shorten(SOURCE.replace("- Alpha bullet three.", item))


def test_a_marker_in_a_one_line_job_is_fine():
    out = short.shorten(SOURCE.replace("- Gamma bullet two.", "- [Gamma bullet two.]{.full-only}"))
    assert "full-only" not in out


@pytest.mark.parametrize("heading", ["### Lead, Alpha {.job #alpha}", "### Lead, Alpha {#alpha .job}"])
def test_a_job_heading_with_other_attributes_is_an_error(heading):
    with pytest.raises(short.SourceError, match="job heading"):
        short.shorten(SOURCE.replace("### Lead, Alpha {.job}", heading))
