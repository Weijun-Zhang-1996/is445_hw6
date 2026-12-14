from html import escape
import json
from pathlib import Path
from typing import Iterable

import altair as alt
import streamlit as st


ASSETS = Path(__file__).with_name("assets")


def accessible_chart(chart: alt.Chart, name: str, kind: str) -> None:
    chart_spec = chart.to_dict()
    if "datasets" in chart_spec:
        values = chart_spec.pop("datasets")[chart_spec["data"]["name"]]
        chart_spec["data"] = {"values": values}
    spec = json.dumps(chart_spec, ensure_ascii=True).replace("<", "\\u003c")
    template = (ASSETS / "chart.html").read_text(encoding="utf-8")
    content = (
        template.replace("__SPEC__", spec)
        .replace("__NAME__", escape(name))
        .replace("__KIND__", kind)
    )
    st.iframe(content, alt=f"Interactive MAIDR chart for {name}")


def table(caption: str, columns: Iterable[str], rows: Iterable[Iterable]) -> None:
    header = "".join(f'<th scope="col">{escape(label)}</th>' for label in columns)
    body = []
    for label, *counts in rows:
        cells = "".join(f'<td>{count:,}</td>' for count in counts)
        body.append(f'<tr><th scope="row">{escape(label)}</th>{cells}</tr>')
    st.html(
        f'<div class="report-table"><table><caption>{escape(caption)}</caption>'
        f'<thead><tr>{header}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'
    )
