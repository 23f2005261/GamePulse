"""Validate source totals, model joins, report references, and optionally Microsoft JSON schemas."""
import argparse
from functools import lru_cache
import json
import re
from urllib.parse import urlparse
from urllib.request import urlopen
import pandas as pd
from preprocessing import ROOT, DIMS, REGIONS, OUT, read


@lru_cache
def retrieve_schema(url):
    from referencing import Resource
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != "developer.microsoft.com":
        raise ValueError(f"Unexpected schema host: {url}")
    with urlopen(url, timeout=20) as response:
        return Resource.from_contents(json.load(response))


def validate_schemas(files):
    from jsonschema import Draft7Validator
    from referencing import Registry
    registry = Registry(retrieve=retrieve_schema)
    for file in files:
        item = json.loads(file.read_text(encoding="utf-8"))
        if "$schema" in item:
            schema = retrieve_schema(item["$schema"]).contents
            Draft7Validator(schema, registry=registry).validate(item)
    print("Microsoft PBIP and PBIR schema checks passed.")


def validate_data():
    data = pd.read_csv(OUT / "Release_Detail.csv")
    fact = pd.read_csv(OUT / "Fact_Game_Sales.csv")
    quality = json.loads((OUT / "quality.json").read_text())
    source = read("Video_Games_Sales_as_at_22_Dec_2016.csv")
    rejected = int(source.Name.isna().sum()) + quality["duplicate_rows_removed"] + quality["invalid_sales_rows"]
    assert len(fact) == len(data) == len(source) - rejected == quality["clean_rows"]
    assert fact.Sales_ID.is_unique and data.Sales_ID.is_unique
    assert not data.duplicated(["Name", "Platform", "Release_Year"]).any()
    assert fact.Global_Sales.equals(data.Global_Sales)
    assert fact.Regional_Difference.sub(fact.Global_Sales - fact[list(REGIONS)].sum(axis=1)).abs().max() < 1e-8
    for table, label in DIMS.items():
        dim = pd.read_csv(OUT / f"Dim_{table}.csv")
        key = f"{table}_ID"
        assert dim[key].is_unique and dim[label].is_unique
        restored = fact[key].map(dim.set_index(key)[label])
        expected = data[label].fillna(0 if table == "Year" else "Unknown")
        assert restored.eq(expected).all(), table
    snapshots = pd.read_csv(OUT / "Console_Snapshots.csv")
    assert len(snapshots) == len(read("PS4_GamesSales.csv")) + len(read("XboxOne_GameSales.csv"))
    assert snapshots.Global_Sales_2016.notna().sum() == quality["console_exact_matches"]
    predictions = pd.read_csv(ROOT / "data/predictions/Predictions.csv")
    assert predictions.Sales_ID.is_unique and predictions.Release_Year.between(2014, 2016).all()
    assert predictions.Sales_ID.isin(fact.Sales_ID).all() and predictions.Predicted_Global_Sales.ge(0).all()
    confusion = pd.read_csv(ROOT / "data/predictions/Confusion_Matrix.csv")
    assert confusion.groupby("Model").Releases.sum().eq(len(predictions)).all()
    print(f"Data checks passed: {len(fact):,} releases, {fact.Global_Sales.sum():,.2f} million global units.")


def validate_structure():
    pbi = ROOT / "powerbi"
    shortcut = json.loads((pbi / "GamePulse.pbip").read_text())
    report = pbi / shortcut["artifacts"][0]["report"]["path"]
    reference = json.loads((report / "definition.pbir").read_text())
    model = report / reference["datasetReference"]["byPath"]["path"]
    bim = json.loads((model / "model.bim").read_text(encoding="utf-8"))["model"]
    tables = {table["name"]: table for table in bim["tables"]}
    columns = {name: {c["name"]: c for c in table["columns"]} for name, table in tables.items()}
    for relationship in bim["relationships"]:
        left = columns[relationship["fromTable"]][relationship["fromColumn"]]
        right = columns[relationship["toTable"]][relationship["toColumn"]]
        assert left["dataType"] == right["dataType"]
    for table in tables.values():
        expression = "\n".join(table["partitions"][0]["source"]["expression"])
        for path in re.findall(r'ProjectRoot & "/([^"]+)"', expression):
            assert (ROOT / path).is_file(), path
    base = report / "definition/pages"
    pages = json.loads((base / "pages.json").read_text())
    assert set(pages["pageOrder"]) == {p.parent.name for p in base.glob("*/page.json")}
    assert pages["activePageName"] in pages["pageOrder"]
    for page in pages["pageOrder"]:
        config = json.loads((base / page / "page.json").read_text(encoding="utf-8"))
        assert config["name"] == page
        for path in (base / page).glob("visuals/*/visual.json"):
            visual = json.loads(path.read_text(encoding="utf-8"))
            assert visual["name"] == path.parent.name
            pos = visual["position"]
            assert 0 <= pos["x"] < pos["x"] + pos["width"] <= config["width"]
            assert 0 <= pos["y"] < pos["y"] + pos["height"] <= config["height"]
            for role in visual["visual"].get("query", {}).get("queryState", {}).values():
                for projection in role["projections"]:
                    kind, binding = next(iter(projection["field"].items()))
                    entity = binding["Expression"]["SourceRef"]["Entity"]
                    names = columns[entity] if kind == "Column" else {m["name"] for m in tables[entity]["measures"]}
                    assert binding["Property"] in names, (path, binding)
    print("Model joins, source paths, report page references, bindings, and visual bounds checked.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schemas", action="store_true", help="Fetch official Microsoft schemas via HTTPS.")
    args = parser.parse_args()
    validate_data()
    validate_structure()
    if args.schemas:
        pbi = ROOT / "powerbi"
        report = pbi / "GamePulse.Report"
        validate_schemas([pbi / "GamePulse.pbip", report / ".platform", report / "definition.pbir",
                          pbi / "GamePulse.SemanticModel/.platform", *report.glob("definition/**/*.json")])
