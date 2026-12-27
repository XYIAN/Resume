"""Shared helpers for the tests: import path for scripts/, and a tiny PDF builder."""
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="author" content="{author}">
<style>@page {{ size: Letter; margin: 1in; }} .break {{ break-before: page; }}</style></head>
<body>{body}</body></html>"""


@pytest.fixture
def make_pdf(tmp_path):
    """Return a function that renders HTML paragraphs to a PDF with WeasyPrint and returns its path."""

    def build(name, pages, author="Test Person"):
        # pages: a list of pages, each a list of text lines.
        parts = []
        for number, lines in enumerate(pages):
            cls = ' class="break"' if number else ""
            parts.append(f"<div{cls}>" + "".join(f"<p>{line}</p>" for line in lines) + "</div>")
        html = tmp_path / f"{name}.html"
        html.write_text(PAGE.format(author=author, body="".join(parts)), encoding="utf-8")
        pdf = tmp_path / f"{name}.pdf"
        subprocess.run(["weasyprint", str(html), str(pdf)], check=True, capture_output=True)
        return pdf

    return build


@pytest.fixture
def source(tmp_path):
    """A minimal resume.md whose front matter matches the PDFs built by make_pdf."""
    path = tmp_path / "resume.md"
    path.write_text(
        "---\nname: Test Person\nemail: test@example.com\nphone: (555) 010-0199\n---\n\nBody\n",
        encoding="utf-8",
    )
    return path


HEADER = ["Test Person", "test@example.com", "(555) 010-0199"]
