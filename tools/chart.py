"""Deterministic chart rendering for territory reports."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from langchain_core.tools import tool

HERE = Path(__file__).resolve().parents[1]
OUTPUTS = HERE / "outputs"


@tool
def render_chart(
    labels: list[str],
    values: list[float],
    title: str,
    output_filename: str = "territory_chart.png",
    chart_type: str = "bar",
) -> str:
    """Render a bar or pie chart from exact numeric data and save it under outputs/."""
    if not labels or len(labels) != len(values):
        raise ValueError("labels and values must be non-empty lists of equal length")
    if len(labels) > 25:
        raise ValueError("At most 25 values can be charted")
    if any(value < 0 for value in values):
        raise ValueError("Chart values cannot be negative")
    name = Path(output_filename).name
    if name != output_filename or not name.endswith(".png"):
        raise ValueError("output_filename must be a plain .png filename")
    if chart_type not in {"bar", "pie"}:
        raise ValueError("chart_type must be 'bar' or 'pie'")

    OUTPUTS.mkdir(parents=True, exist_ok=True)
    output = OUTPUTS / name
    fig, ax = plt.subplots(figsize=(10, 6))
    if chart_type == "pie":
        ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
        ax.axis("equal")
    else:
        bars = ax.bar(labels, values, color="#b34b2e")
        ax.bar_label(bars, fmt="%.2f", padding=3)
        ax.tick_params(axis="x", rotation=35)
        ax.set_ylabel("Value")
    ax.set_title(title, fontweight="bold")
    fig.tight_layout()
    fig.savefig(output, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return f"Saved chart to /outputs/{name}"
