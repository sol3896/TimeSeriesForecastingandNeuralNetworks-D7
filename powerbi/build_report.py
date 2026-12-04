"""Build the MSFT Power BI project from Notebook 7's CSV exports."""

import base64
import csv
import json
from pathlib import Path
import uuid
import zlib


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "powerbi" / "MSFT.Report"
MODEL = ROOT / "powerbi" / "MSFT.SemanticModel"
SCHEMAS = "https://developer.microsoft.com/json-schemas/fabric/"
DEFINITION = "item/report/definition/"


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def save(path, schema, **content):
    write(path, json.dumps({"$schema": SCHEMAS + schema + "/schema.json", **content}, indent=2) + "\n")


def rows(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def field_id(name):
    return uuid.uuid5(uuid.NAMESPACE_URL, f"d7-msft/{name}").hex[:20]


def dataset(name, columns, data):
    # Embed the CSV snapshot to keep the report portable across group members' machines.
    binary = json.dumps(data, ensure_ascii=True, allow_nan=False, separators=(",", ":")).encode()
    compressed = zlib.compress(binary, wbits=-15)
    encoded = base64.b64encode(compressed).decode()
    lines = [f"table {name}", f"\tlineageTag: {uuid.uuid5(uuid.NAMESPACE_URL, name)}", ""]
    power_query_types = {"string": "type text", "double": "type number", "int64": "Int64.Type", "dateTime": "type date"}
    for column, kind, formatting in columns:
        lines.extend([f"\tcolumn '{column}'", f"\t\tdataType: {kind}", "\t\tsummarizeBy: none",
                      f"\t\tsourceColumn: {column}"])
        if formatting:
            lines.append(f"\t\tformatString: {formatting}")
        lines.append("")
    headers = json.dumps([column for column, _, _ in columns])
    conversions = ", ".join(f'{{"{column}", {power_query_types[kind]}}}' for column, kind, _ in columns)
    lines.extend([
        f"\tpartition {name} = m", "\t\tmode: import", "\t\tsource =", "\t\t\t\tlet",
        f'\t\t\t\t    Rows = Json.Document(Binary.Decompress(Binary.FromText("{encoded}", BinaryEncoding.Base64), Compression.Deflate)),',
        f"\t\t\t\t    Data = Table.FromRows(Rows, {headers.replace('[', '{').replace(']', '}')}),",
        f"\t\t\t\t    Typed = Table.TransformColumnTypes(Data, {{{conversions}}}, \"en-US\")",
        "\t\t\t\tin", "\t\t\t\t    Typed", "",
    ])
    write(MODEL / "definition" / "tables" / f"{name}.tmdl", "\n".join(lines))


def column(table, name, aggregate=False):
    field = {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}
    reference = f"{table}.{name}"
    if aggregate:
        field = {"Aggregation": {"Expression": field, "Function": 0}}
        reference = f"Sum({reference})"
    return {"field": field, "queryRef": reference, "nativeQueryRef": name}


def value(literal):
    return {"expr": {"Literal": {"Value": literal}}}


def visual(page, name, left, top, width, height, **content):
    identifier = field_id(f"{page}/{name}")
    path = REPORT / "definition" / "pages" / page / "visuals" / identifier / "visual.json"
    save(path, DEFINITION + "visualContainer/2.9.0", name=identifier,
         position={"x": left, "y": top, "height": height, "width": width, "z": 0, "tabOrder": 0},
         visual=content)


def text_box(page, name, text, left, top, width, height, size):
    paragraph = {"textRuns": [{"value": text, "textStyle": {
        "fontFamily": "Segoe UI", "fontSize": f"{size}px", "color": "#153648",
        "fontWeight": "bold" if size > 22 else "normal",
    }}], "horizontalTextAlignment": "left"}
    visual(page, name, left, top, width, height, visualType="textbox",
           objects={"general": [{"properties": {"paragraphs": [paragraph]}}]})


def data_visual(page, name, kind, table, columns, position, order):
    if kind == "lineChart":
        category = column(table, columns[0])
        roles = {"Category": [category], "Y": [column(table, name, aggregate=True) for name in columns[1:]]}
        objects = {"categoryAxis": [{"properties": {"axisType": value("'Scalar'")}}]}
    else:
        roles = {"Values": [column(table, name) for name in columns]}
        objects = {"columnHeaders": [{"properties": {"autoSizeColumnWidth": value("true"),
                                                     "columnAdjustment": value("'growToFit'")}}]}
    sort = {"sort": [{"field": column(table, key)["field"], "direction": "Ascending"} for key in order]}
    title = {"show": value("true"), "text": value("'" + name + "'"), "fontSize": value("13D")}
    visual(page, name, *position, visualType=kind,
           query={"queryState": {role: {"projections": fields} for role, fields in roles.items()}, "sortDefinition": sort},
           objects=objects, visualContainerObjects={"title": [{"properties": title}]}, drillFilterOtherVisuals=False)


def number(text):
    return float(text) if text else None


def main():
    data = rows("target_MSFT.csv")
    basic = rows("forecast_basic.csv")
    advanced_path = ROOT / "data" / "forecast_advanced.csv"
    method_file = "forecast_advanced.csv" if advanced_path.exists() else "forecast_intermediate.csv"
    methods = rows(method_file)
    metrics = rows("forecast_skill.csv")
    assert [row["date"] for row in basic] == [row["date"] for row in methods]
    labels = {"naive": "Naive", "direct_arx": "Direct ARX", "ridge": "Ridge",
              "gradient_boosting": "Gradient boosting", "mlp": "MLP", "lstm": "LSTM", "gru": "GRU",
              "cnn": "CNN", "transformer": "Transformer", "tuned_gru": "Tuned GRU"}
    keys = [key for key in methods[0] if key != "date"]
    money = "#,0.00"
    overview_columns = ["Date", "Actual close", "Forecast", "Lower bound", "Upper bound", "Naive"]
    dates = [(row["Date"], float(row["Close"])) for row in data[-250:]]
    history_rows = [[date, close, None, None, None, None] for date, close in dates]
    history_rows.extend([[row["date"], None, number(row["forecast"]), number(row["lower"]),
                          number(row["upper"]), number(method["naive"])] for row, method in zip(basic, methods)])
    date_column = ("Date", "dateTime", "yyyy-MM-dd")
    dataset("Timeline", [date_column, *[(name, "double", money) for name in overview_columns[1:]]], history_rows)
    comparison_columns = ["Date", *[labels[key] for key in keys]]
    dataset("Forecasts", [date_column, *[(name, "double", money) for name in
            [*comparison_columns[1:], "Lower bound", "Upper bound"]]],
            [[row["date"], *[number(row[key]) for key in keys], number(bounds["lower"]), number(bounds["upper"])]
             for row, bounds in zip(methods, basic)])
    metric_columns = [("Horizon", "int64", "0"), ("Method", "string", ""), ("RMSE USD", "double", money),
                      ("MAE USD", "double", money), ("Return R2", "double", "0.000"), ("Direction", "double", "0.0%"),
                      ("DM p-value", "double", "0.0000"), ("Coverage", "double", "0.0%")]
    dataset("Skill", metric_columns, [
        [int(row["horizon"]), labels[row["method"]], *[number(row[key]) for key in (
            "RMSE ($)", "MAE ($)", "Out-of-sample R2 (returns)", "Directional accuracy", "dm_p_value", "interval_coverage")]]
        for row in metrics
    ])
    write(MODEL / "definition" / "database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
    write(MODEL / "definition" / "model.tmdl", "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-US\n\nref table Timeline\nref table Forecasts\nref table Skill\n")
    save(MODEL / "definition.pbism", "item/semanticModel/definitionProperties/1.0.0", version="4.2", settings={"qnaEnabled": False})
    overview, comparison = field_id("overview"), field_id("comparison")
    pages = REPORT / "definition" / "pages"
    save(pages / "pages.json", DEFINITION + "pagesMetadata/1.1.0", pageOrder=[overview, comparison], activePageName=overview)
    for page, title in ((overview, "Forecast and uncertainty"), (comparison, "Model comparison")):
        save(pages / page / "page.json", DEFINITION + "page/2.1.0", name=page, displayName=title, displayOption="FitToPage", width=1280, height=800)
    text_box(overview, "Header", "Microsoft | 63-business-day forecast", 32, 12, 1200, 66, 32)
    text_box(overview, "Snapshot", "MSFT adjusted close in USD · observations through 9 November 2026 · Yahoo Finance snapshot", 32, 78, 1200, 44, 17)
    data_visual(overview, "One year of history and the forecast range", "lineChart", "Timeline", overview_columns, (32, 126, 1216, 397), ["Date"])
    data_visual(overview, "Daily forecast and uncertainty bounds", "tableEx", "Forecasts", ["Date", "Gradient boosting", "Lower bound", "Upper bound"], (32, 543, 1216, 231), ["Date"])
    text_box(comparison, "Header", "How the MSFT forecasts compare", 32, 12, 1200, 66, 32)
    text_box(comparison, "Guide", "Projected closes above. Historical walk-forward errors at 1, 5, 21 and 63 sessions below.", 32, 78, 1200, 44, 17)
    data_visual(comparison, "Projected closing price by method", "lineChart", "Forecasts", comparison_columns, (32, 126, 1216, 337), ["Date"])
    data_visual(comparison, "Walk-forward error and interval coverage", "tableEx", "Skill", [name for name, _, _ in metric_columns], (32, 485, 1216, 287), ["Horizon", "Method"])


if __name__ == "__main__":
    main()
