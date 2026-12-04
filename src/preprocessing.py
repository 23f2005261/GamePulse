"""Prepare the canonical release fact, dimensions, regional fact, and separate console snapshots."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
OUT = ROOT / "data/processed"
REGIONS = dict(NA_Sales="North America", EU_Sales="Europe", JP_Sales="Japan", Other_Sales="Other")
SALES = [*REGIONS, "Global_Sales"]
DIMS = {"Game": "Name", "Platform": "Platform", "Publisher": "Publisher", "Genre": "Genre",
        "Year": "Release_Year", "Developer": "Developer", "Rating": "Rating"}


def read(name):
    for encoding in ("utf-8-sig", "cp1252", "latin1"):
        try:
            return pd.read_csv(RAW / name, encoding=encoding)
        except UnicodeDecodeError:
            continue


def save(table, frame):
    frame.to_csv(OUT / f"{table}.csv", index=False, float_format="%.8f")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    source = read("Video_Games_Sales_as_at_22_Dec_2016.csv")
    quality = {"source_rows": len(source), "source_missing": source.isna().sum().to_dict()}
    frame = source.dropna(subset=["Name", "Platform"]).copy()
    frame.rename(columns={"Year_of_Release": "Release_Year"}, inplace=True)
    for column in set(DIMS.values()) - {"Release_Year"}:
        values = frame[column].astype("string").str.normalize("NFKC").str.strip().str.replace(r"\s+", " ", regex=True)
        canonical = values.dropna().drop_duplicates().groupby(values.dropna().drop_duplicates().str.casefold()).first()
        frame[column] = values.str.casefold().map(canonical).fillna("Unknown")
    frame["Release_Year"] = frame.Release_Year.astype("Int64")
    quality["tbd_user_scores"] = int(frame.User_Score.eq("tbd").sum())
    for column, maximum in (("Critic_Score", 100), ("User_Score", 10), ("Critic_Count", float("inf")), ("User_Count", float("inf"))):
        scores = pd.to_numeric(frame[column], errors="coerce")
        frame[column] = scores.where(scores.between(0, maximum))
    valid_sales = frame[SALES].notna().all(axis=1) & frame[SALES].ge(0).all(axis=1)
    quality["invalid_sales_rows"] = int((~valid_sales).sum())
    frame = frame.loc[valid_sales].copy()
    keys = ["Name", "Platform", "Release_Year"]
    duplicate = frame.duplicated(keys, keep=False)
    frame.loc[duplicate].to_csv(OUT / "Duplicate_candidates.csv", index=False)
    # Prefer the most complete review metadata, then the first source row on ties.
    frame = (frame.assign(review_fields=frame[["User_Score", "Critic_Score"]].notna().sum(axis=1))
             .sort_values("review_fields", ascending=False, kind="stable").drop_duplicates(keys)
             .sort_index().drop(columns="review_fields").reset_index(drop=True))
    quality["duplicate_rows_removed"] = int(valid_sales.sum() - len(frame))
    frame.insert(0, "Sales_ID", range(1, len(frame) + 1))
    frame["Regional_Difference"] = (frame.Global_Sales - frame[list(REGIONS)].sum(axis=1)).round(2)
    quality.update(clean_rows=len(frame), unknown_years=int(frame.Release_Year.isna().sum()),
                   releases_after_snapshot_year=int(frame.Release_Year.gt(2016).sum()),
                   discrepancies_over_002m=int(frame.Regional_Difference.abs().gt(.02).sum()),
                   iqr_high_sales_fence_m=float(frame.Global_Sales.quantile(.75) + 1.5 *
                                                (frame.Global_Sales.quantile(.75) - frame.Global_Sales.quantile(.25))))
    save("Release_Detail", frame)
    fact = frame[["Sales_ID", *SALES, "Critic_Score", "User_Score", "Critic_Count", "User_Count", "Regional_Difference"]].copy()
    for table, label in DIMS.items():
        missing = 0 if table == "Year" else "Unknown"
        values = frame[label].fillna(missing)
        dim = pd.DataFrame({label: sorted(values.unique())})
        key = f"{table}_ID"
        dim.insert(0, key, range(1, len(dim) + 1))
        fact[key] = values.map(dim.set_index(label)[key])
        save(f"Dim_{table}", dim)
    save("Fact_Game_Sales", fact)
    snapshot_columns = {"Game": "Name", "Year": "Release_Year", "North America": "NA_Sales",
                        "Europe": "EU_Sales", "Japan": "JP_Sales", "Rest of World": "Other_Sales",
                        "Global": "Global_Sales"}
    snapshots = []
    for name, platform in (("PS4_GamesSales.csv", "PS4"), ("XboxOne_GameSales.csv", "XOne")):
        snapshot = read(name).rename(columns=snapshot_columns).drop(columns="Pos", errors="ignore")
        snapshot["Platform"] = platform
        snapshot["Release_Year"] = snapshot.Release_Year.astype("Int64")
        snapshots.append(snapshot)
    console = pd.concat(snapshots, ignore_index=True)
    for item in (frame, console):
        item["Match_Title"] = item.Name.str.normalize("NFKC").str.strip().str.casefold()
        item["Match_Year"] = item.Release_Year.fillna(0)
    compare = console.merge(frame[["Match_Title", "Match_Year", "Platform", "Global_Sales"]],
                            on=["Match_Title", "Match_Year", "Platform"], how="left", suffixes=("", "_2016"))
    compare["Snapshot_Status"] = compare.Global_Sales_2016.notna().map({True: "Matched to 2016 source", False: "No exact match"})
    save("Console_Snapshots", compare.drop(columns=["Match_Title", "Match_Year"]))
    quality["console_snapshot_rows"] = len(compare)
    quality["console_exact_matches"] = int(compare.Global_Sales_2016.notna().sum())
    (OUT / "quality.json").write_text(json.dumps(quality, indent=2), encoding="utf-8")
    print(json.dumps(quality, indent=2))


if __name__ == "__main__":
    main()
