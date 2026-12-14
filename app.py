from pathlib import Path
from urllib.error import URLError

import pandas as pd
import streamlit as st

from accessibility import accessible_chart, table
from data_processing import DATA_URL, aggregate, read_reports
from visualizations import MONTH_TITLE, STATE_TITLE, geographic, monthly


TITLE = "Exploring Bigfoot Sighting Reports: Seasonal and Geographic Patterns"
ALL_CLASSES = "All classifications"

MONTH_ANALYSIS = """
**Features highlighted.** The chart groups reports by the recorded month of the alleged encounter.
In the full dated sample, July through October account for 1,829 of 3,797 reports (48.2%).
October has the most (505), and February has the fewest (153). The archive has 950 undated records
(20.0% of all records). Their exclusion may affect the monthly pattern, especially if date
availability varies by season. Outdoor activity and willingness to report can also change over the year.

**Design choices.** Vertical bar marks show the count for each month. The horizontal axis treats
month as ordinal and follows the calendar. A linear quantitative axis starts at zero so bar lengths
are proportional to counts. All bars use one dark blue. The chart retains all twelve months, and
the tooltip and table give exact counts. Use the year and classification filters to see whether the
concentration persists in different subsets.

**Future improvements.** Compare each month’s share of dated reports across decades. Check date
availability by state and classification, and compare recorded seasons where available to assess
missing-date bias. If outdoor participation data become available, compare reports per visitor-hour
to account for seasonal differences in exposure.
"""

STATE_ANALYSIS = """
**Features highlighted.** The chart compares report volume and classification mix by reported
encounter state. The default top ten account for 2,271 of 3,797 dated reports (59.8%). Washington
leads with 505, of which 287 (56.8%) are Class B. In Florida, 139 of 272 (51.1%) are Class A.
Counts depend on date availability, reporting participation, and coverage of the archive.

**Design choices.** Horizontal stacked bar marks leave room for state names. The vertical axis is
nominal and ordered by descending total, with alphabetical tie-breaking. The horizontal axis uses a
linear quantitative scale with a zero baseline. A fixed qualitative palette distinguishes the nominal
classes, and the tooltip and table give exact values. Segments without a common baseline are harder
to compare. Selecting a single class aligns its bars at zero for direct comparison, and Top N controls
how many states are shown.

**Future improvements.** Compare reports per 100,000 residents using population matched to the
selected years. If comparable visitor-hour data become available, use them to estimate reporting per
unit of outdoor exposure. Compare those rates alongside forest coverage and BFRO outreach to
investigate differences in reporting opportunity.
"""

MONTH_RELATION = (
    "HW5 used the IS445 UFO reports to study submission-year trends from 1999 through 2013 with a "
    "temporal line chart. "
    "This chart uses BFRO reports, groups by the month of the reported incident, and uses calendar-ordered "
    "bars to examine seasonality within a year. The analysis was written for HW6 without reusing HW5 text. "
    "Both projects use Pandas, Altair, and the MAIDR Vega-Lite adapter. "
    "This project adapts the SVG binding approach for Streamlit."
)
STATE_RELATION = (
    "HW5 used IS445 UFO reports and single-color horizontal bars to rank shape labels for a selected "
    "country or all five countries combined. This chart uses BFRO reports and ranks U.S. states by "
    "report count. Its stacked bars compare both totals and BFRO classification mix. The analysis "
    "was written for HW6 without reusing HW5 text. Both projects use Pandas, Altair, and the MAIDR "
    "Vega-Lite adapter. "
    "This project adapts the SVG binding approach for Streamlit."
)


@st.cache_data(ttl=3600, show_spinner="Loading the BFRO course dataset…")
def load():
    return read_reports()


def sync_years(changed: str) -> None:
    if st.session_state.start_year > st.session_state.end_year:
        other = "end_year" if changed == "start_year" else "start_year"
        st.session_state[other] = st.session_state[changed]


def reset(first: int, last: int) -> None:
    st.session_state.update(start_year=first, end_year=last, classification=ALL_CLASSES, top=10)


def peak(series: pd.Series, unit: str) -> str:
    if series.empty or int(series.max()) == 0:
        return f"No {unit} has reports in this selection."
    highest = int(series.max())
    names = ", ".join(series.index[series.eq(highest)])
    if series.eq(highest).sum() > 1:
        return f"Joint highest {unit} counts are {highest:,} each for {names}."
    return f"{names} leads with {highest:,} report{'s' if highest != 1 else ''}."


def maidr_help(direction: str) -> None:
    st.markdown(
        f"Tab to the chart. {direction} Press **T** for text, **S** for sound, **B** for braille, "
        "or **Ctrl+/** for help. Use **Tab** or **Shift+Tab** to leave. If NVDA intercepts the arrow "
        "keys, press **NVDA+Space** to switch to focus mode."
    )


def main() -> None:
    st.set_page_config(page_title=TITLE, layout="centered")
    st.html(Path(__file__).with_name("assets") / "page.css")
    st.title(TITLE)
    st.markdown(
        "Explore the dates and locations of alleged encounters described in reports collected by the "
        "Bigfoot Field Researchers Organization (BFRO). These reports do not establish that Bigfoot exists. "
        "Report counts do not estimate the probability of an encounter, and BFRO classes describe "
        "circumstances affecting how easily an account could be misinterpreted."
    )
    try:
        reports = load()
    except (OSError, URLError, ValueError, KeyError):
        st.error(
            "The BFRO course dataset could not be loaded. Check your connection or try again later."
        )
        st.button("Retry data download")
        st.stop()
    if reports.dated.empty:
        st.warning("The dataset contains no usable sighting dates, so no reports can enter the year filters.")
        st.stop()

    first, last = (int(reports.dated.year.min()), int(reports.dated.year.max()))
    st.header("Filters")
    st.markdown("The year range is inclusive and uses the recorded sighting date. "
                "If one bound crosses the other, both move to the new year.")
    if "start_year" not in st.session_state:
        reset(first, last)
    left, right = st.columns(2)
    with left:
        start = st.number_input("Start year", min_value=first, max_value=last, step=1,
                                key="start_year", on_change=sync_years, args=("start_year",))
    with right:
        end = st.number_input("End year", min_value=first, max_value=last, step=1,
                              key="end_year", on_change=sync_years, args=("end_year",))
    left, right = st.columns(2)
    with left:
        selected = st.selectbox("Report classification", [ALL_CLASSES, *reports.classes],
                                key="classification")
    with right:
        top = st.selectbox("Number of states", [5, 10, 15, 20],
                           format_func=lambda number: f"Top {number}", key="top")
    st.button("Reset Filters", on_click=reset, args=(first, last))
    counts = aggregate(reports, start, end, None if selected == ALL_CLASSES else selected, top)

    st.header("Current selection")
    year_span = f"{start}–{end}" if start != end else str(start)
    report_word = "report" if counts.total == 1 else "reports"
    st.html(
        f'<p role="status"><strong>{counts.total:,}</strong> matching {report_word} for {year_span}.</p>'
    )
    class_summary = ", ".join(f"{label} {amount:,}" for label, amount in counts.classes.items())
    st.text(f"Classification counts across all matching reports: {class_summary}.")
    st.markdown(
        f"{counts.excluded_date:,} records in the selected classifications have a missing or invalid "
        "sighting date and are outside both charts at every year setting."
    )

    st.header(MONTH_TITLE)
    maidr_help("Use Left and Right Arrow to move between months.")
    accessible_chart(monthly(counts), "sighting months", "months")
    st.markdown(peak(counts.months, "month"))
    with st.expander("Monthly report counts table", expanded=True):
        table("Report counts by recorded sighting month", ["Month", "Report count"], counts.months.items())
    st.subheader("Analysis")
    st.markdown(MONTH_ANALYSIS)
    st.subheader("Relationship to Homework 5")
    st.markdown(MONTH_RELATION)

    st.header(STATE_TITLE)
    if counts.states.empty:
        st.info("No matching reports have a state available for the geographic chart.")
    else:
        maidr_help("Press Right Arrow to start. Use Up Arrow for the next ranked state, Down Arrow for "
                   "the previous state, and Left or Right Arrow to change class.")
        accessible_chart(geographic(counts), "state counts by classification", "states")
    totals = counts.states["Total report count"]
    st.markdown(peak(totals, "state"))
    st.markdown(
        f"{len(totals):,} states are displayed, covering {int(totals.sum()):,} matching reports. "
        f"{counts.missing_state:,} matching reports have no state."
    )
    with st.expander("State report counts table", expanded=True):
        table("Displayed states and classification counts", ["State", *counts.states.columns],
              counts.states.itertuples())
    st.subheader("Analysis")
    st.markdown(STATE_ANALYSIS)
    st.subheader("Relationship to Homework 5")
    st.markdown(STATE_RELATION)

    st.header("Data and methods")
    st.markdown(
        f"Source: [IS445 BFRO course dataset]({DATA_URL}). Read the "
        "[BFRO classification definitions](https://www.bfro.net/gdb/classify.asp) and "
        "[MAIDR keyboard controls](https://maidr.ai/docs/CONTROLS.html)."
    )
    st.markdown(
        "Class A covers clear observations or evidence with less potential for misidentification. "
        "Class B covers circumstances such as distance, poor visibility, or sound-only observations. "
        "Class C generally covers indirect or hard-to-trace accounts. These labels are BFRO categories "
        "rather than estimates of the probability that Bigfoot exists."
    )
    st.markdown(
        "Months and years use the dataset’s recorded incident dates. Some historical dates may be "
        "approximate or differ from the published report. Unknown dates are left unassigned. "
        "Missing classes, when present, are labeled Unclassified. State counts require a state label. "
        f"Exact duplicate records removed: {reports.duplicate_count:,}."
    )


if __name__ == "__main__":
    main()
