import altair as alt

from data_processing import Counts, MONTHS


MONTH_TITLE = "Monthly Distribution of Sighting Reports"
STATE_TITLE = "Geographic Distribution by Report Classification"
PALETTE = {"Class A": "#006795", "Class B": "#a74705", "Class C": "#713d88",
           "Unclassified": "#515d65"}


def style(chart: alt.Chart, title: str, height: int) -> alt.Chart:
    return (
        chart.properties(
            title=alt.TitleParams(title, anchor="start", fontSize=14, limit=0),
            height=height, width="container", padding=8,
        )
        .configure(font="system-ui", background="white")
        .configure_axis(labelFontSize=12, titleFontSize=12, labelColor="#243749",
                        titleColor="#243749", gridColor="#dbe4ed", titlePadding=10)
        .configure_legend(labelFontSize=12, titleFontSize=12, labelColor="#243749",
                          titleColor="#243749", symbolType="square")
        .configure_view(stroke=None)
    )


def monthly(counts: Counts) -> alt.Chart:
    rows = [{"Month": month, "Report count": int(count)} for month, count in counts.months.items()]
    chart = alt.Chart(alt.InlineData(values=rows)).mark_bar(color="#245c96").encode(
        x=alt.X("Month:O", title="Sighting month", sort=MONTHS,
                axis=alt.Axis(labelExpr="slice(datum.label, 0, 3)",
                              labelAngle=alt.ExprRef(expr="width < 380 ? -90 : 0"))),
        y=alt.Y("Report count:Q", scale=alt.Scale(type="linear", zero=True),
                axis=alt.Axis(tickMinStep=1, tickCount=6)),
        tooltip=[alt.Tooltip("Month:O"), alt.Tooltip("Report count:Q", format=",d")],
    )
    return style(chart, MONTH_TITLE, 240)


def geographic(counts: Counts) -> alt.Chart:
    classes = list(counts.classes.index)
    rows = [
        {"State": state, "Classification": label, "Report count": int(row[label]),
         "Total report count": int(row["Total report count"]), "Stack order": rank}
        for state, row in counts.states.iterrows()
        for rank, label in enumerate(classes)
    ]
    chart = alt.Chart(alt.InlineData(values=rows)).mark_bar().encode(
        x=alt.X("Report count:Q", stack="zero", scale=alt.Scale(type="linear", zero=True),
                axis=alt.Axis(tickMinStep=1, tickCount=alt.ExprRef(expr="width < 300 ? 4 : 6"))),
        y=alt.Y("State:N", sort=list(counts.states.index), axis=alt.Axis(labelLimit=125)),
        color=alt.Color(
            "Classification:N", sort=classes,
            scale=alt.Scale(domain=classes, range=[PALETTE.get(label, "#3b736d") for label in classes]),
            legend=alt.Legend(orient="bottom", columns=3, columnPadding=18),
        ),
        order=alt.Order("Stack order:Q", sort="ascending"),
        tooltip=[alt.Tooltip("State:N"), alt.Tooltip("Classification:N"),
                 alt.Tooltip("Report count:Q", format=",d"),
                 alt.Tooltip("Total report count:Q", format=",d")],
    )
    return style(chart, STATE_TITLE, max(100, 26 * len(counts.states)))
