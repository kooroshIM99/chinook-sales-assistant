from __future__ import annotations

import pytest

import tools.chart as chart_tools
import tools.html as html_tools


def test_markdown_to_html_creates_standalone_file(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(html_tools, "OUTPUTS", tmp_path)
    result = html_tools.markdown_to_html.invoke(
        {
            "markdown_text": "# This Week in Music\n\nA [source](https://example.com).",
            "output_filename": "newsletter-test.html",
            "title": "This Week in Music",
        }
    )
    output = tmp_path / "newsletter-test.html"
    assert output.exists()
    assert "<!doctype html>" in output.read_text(encoding="utf-8")
    assert "/outputs/newsletter-test.html" in result


def test_render_chart_creates_png(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(chart_tools, "OUTPUTS", tmp_path)
    chart_tools.render_chart.invoke(
        {
            "labels": ["A", "B"],
            "values": [12.5, 9.0],
            "title": "Revenue",
            "output_filename": "chart.png",
            "chart_type": "bar",
        }
    )
    output = tmp_path / "chart.png"
    assert output.exists()
    assert output.read_bytes().startswith(b"\x89PNG")


@pytest.mark.parametrize("filename", ["../escape.html", "/tmp/escape.html", "wrong.txt"])
def test_html_output_rejects_unsafe_paths(filename: str) -> None:
    with pytest.raises(ValueError):
        html_tools.markdown_to_html.invoke(
            {"markdown_text": "x", "output_filename": filename, "title": "x"}
        )
