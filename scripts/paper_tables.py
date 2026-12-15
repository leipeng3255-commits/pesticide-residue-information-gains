"""Reconstruct the article tables. Differences are in micrograms per kg."""
import csv
from decimal import Decimal
from fractions import Fraction

from .plot_main import INPUTS, NAMES, berries, records


def survey_counts(data):
    yield ["Survey", "All comparisons", "All results have a limit or value",
           "Neither group had a detection", "Detected, but higher average unclear",
           "Domestic higher", "Imports higher"]
    surveys = {"PDP2023": "US 2023", "PDP2024": "US 2024", "EFSA2024V2": "Europe 2024"}
    for row in records(data, INPUTS[0]):
        uncertain = int(row["other_finite"]) - int(row["baseline_finite_signed"])
        yield [surveys[row["release"]], row["eligible"], row["finite"], row["both_all_nd"],
               uncertain, row["finite_positive"], row["finite_negative"]]


def blackberry_gaps(data):
    yield ["Residue", "Higher average in both years", "2023", "2024"]
    years = berries(data)
    groups = {"1": "Domestic fruit", "-1": "Imported fruit"}
    for code, name in NAMES.items():
        a, b = (year[code] for year in years)
        direction = a["direction_r_0p50"]
        if direction in groups and direction == b["direction_r_0p50"]:
            # The 50% criterion selects the rows; gaps use the original measurements.
            gaps = [f"{1000 * Decimal(r['baseline_margin_mg_kg']):.2f}" for r in (a, b)]
            yield [name, groups[direction], *gaps]


def difference(lo, hi):
    return f"[{1000 * lo:.2f}, {1000 * hi:.2f}]"


def uk_difference(row, group):
    return difference(*(Fraction(row[f"{group}_{side}_exact"]) for side in ("lower", "upper")))


def uk_results(data, aubergines_2021):
    if aubergines_2021:
        yield ["Residue", "Basic summary", "Detailed summary", "Origins known"]
    else:
        yield ["Year and crop", "Samples", "Residue", "Detailed summary", "Individual records"]
    crops = {"aubergine": "Aubergines", "broccoli": "Broccoli", "pepper": "Sweet peppers"}
    for row in records(data, INPUTS[3]):
        if row["stress"] != "0" or (row["unit"] == "UK2021_GB_aubergine") != aubergines_2021:
            continue
        residue = row["chemical"].capitalize().replace("-al", "-Al")
        if aubergines_2021:
            fields = [residue, uk_difference(row, "table_a")]
        else:
            year, _, crop, *_ = row["unit"].split("_")
            fields = [f"{year[2:]} {crops[crop]}", f"{row['n_uk']} / {row['n_ec']}",
                      residue.split(" (")[0]]
        yield [*fields, uk_difference(row, "audited_summary"), uk_difference(row, "linked")]


def opposite_surveys(data):
    yield ["Country and crop", "Residue", "Survey", "Samples", "Difference", "Higher in"]
    labels = {r["Code"]: r["Name in Table S2"] for r in records(data, "dictionaries/EFSA_labels.csv")}
    countries = {"PL": "Poland", "GR": "Greece", "DE": "Germany"}
    programmes = {("ST10A", "K005A"): "National", ("ST10A", "K018A"): "Combined",
                  ("ST20A", "K005A"): "Selective", ("ST10A", "K009A"): "EU-coordinated"}
    for row in records(data, INPUTS[4]):
        food = countries[row["sampling_country"]] + " " + labels[row["matrix"]]
        for side in ("a", "b"):
            survey = programmes[row["strategy_" + side], row["programme_" + side]]
            counts = row[side + "_domestic_n"] + " / " + row[side + "_imported_n"]
            bounds = [Decimal(row[f"{side}_difference_{k}"]) for k in ("lower", "upper")]
            group = {"1": "Domestic", "-1": "Imports"}[row[side + "_direction"]]
            yield [food, labels[row["residue_definition"]], survey, counts, difference(*bounds), group]


def export_tables(data, out):
    out.mkdir(parents=True, exist_ok=True)
    tables = {"1": survey_counts(data), "2": blackberry_gaps(data), "3": uk_results(data, True),
              "S1": uk_results(data, False), "S2": opposite_surveys(data)}
    for number, rows in tables.items():
        with (out / f"Table{number}.csv").open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(rows)
