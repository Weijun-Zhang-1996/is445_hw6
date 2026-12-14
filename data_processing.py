from calendar import month_name
from dataclasses import dataclass
from urllib.request import urlopen

import pandas as pd


DATA_URL = "https://raw.githubusercontent.com/UIUC-iSchool-DataViz/is445_data/main/bfro_reports_fall2022.csv"
MONTHS = list(month_name)[1:]
UNCLASSIFIED = "Unclassified"


@dataclass
class Reports:
    dated: pd.DataFrame
    date_exclusions: pd.Series
    classes: list[str]
    duplicate_count: int


@dataclass
class Counts:
    months: pd.Series
    states: pd.DataFrame
    classes: pd.Series
    missing_state: int
    excluded_date: int

    @property
    def total(self) -> int:
        return int(self.months.sum())


def read_reports() -> Reports:
    with urlopen(DATA_URL, timeout=20) as response:
        return prepare(pd.read_csv(response))


def prepare(raw: pd.DataFrame) -> Reports:
    unique = raw.drop_duplicates()
    reports = unique[["date", "state", "classification"]].copy()
    for col in reports:
        reports[col] = reports[col].astype("string").str.strip().replace("", pd.NA)
    reports["classification"] = reports["classification"].fillna(UNCLASSIFIED)
    dates = pd.to_datetime(
        reports["date"].where(reports["date"].str.fullmatch(r"\d{4}-\d{2}-\d{2}")),
        format="%Y-%m-%d",
        errors="coerce",
    )
    reports["year"] = dates.dt.year.astype("Int64")
    reports["month"] = dates.dt.month.astype("Int64")
    return Reports(
        dated=reports.loc[dates.notna()].drop(columns="date"),
        date_exclusions=reports.loc[dates.isna(), "classification"].value_counts(),
        classes=sorted(reports["classification"].unique()),
        duplicate_count=len(raw) - len(unique),
    )


def aggregate(reports: Reports, start: int, end: int, classification: str | None, top: int) -> Counts:
    classes = reports.classes if classification is None else [classification]
    dated = reports.dated
    rows = dated.loc[dated["year"].between(start, end) & dated["classification"].isin(classes)]
    months = rows["month"].value_counts().reindex(range(1, 13), fill_value=0)
    months.index = pd.Index(MONTHS, name="Month")
    class_counts = rows["classification"].value_counts().reindex(classes, fill_value=0)
    with_state = rows.dropna(subset=["state"])
    states = pd.crosstab(with_state["state"], with_state["classification"]).reindex(
        columns=classes, fill_value=0
    )
    states.index.name = "State"
    states["Total report count"] = states.sum(axis=1)
    states = states.sort_index().sort_values(
        "Total report count", ascending=False, kind="stable"
    ).head(top)
    return Counts(
        months=months,
        states=states,
        classes=class_counts,
        missing_state=len(rows) - len(with_state),
        excluded_date=int(reports.date_exclusions.reindex(classes, fill_value=0).sum()),
    )
