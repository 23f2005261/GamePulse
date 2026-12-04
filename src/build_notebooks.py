"""Build five reproducible notebooks from the prepared GamePulse datasets."""
import argparse
import nbformat as nbf
from preprocessing import ROOT

PREFACE = """from pathlib import Path
import json
import pandas as pd
from IPython.display import display

root = Path.cwd()
if root.name == "notebooks":
    root = root.parent
processed = root / "data" / "processed"
predictions = root / "data" / "predictions"
"""

NOTEBOOKS = [
    ("01_data_cleaning", "Data cleaning",
     "Inspect source completeness, exact-duplicate candidates, and regional reconciliation. Run preprocessing first to recreate the audited data.",
     ["""quality = json.loads((processed / "quality.json").read_text())
display(pd.Series(quality["source_missing"], name="Missing rows").sort_values(ascending=False).to_frame())
display(pd.read_csv(processed / "Duplicate_candidates.csv"))""",
      """fact = pd.read_csv(processed / "Fact_Game_Sales.csv")
display(fact.Regional_Difference.round(2).value_counts().sort_index().rename("Releases").to_frame())
assert len(fact) == quality["clean_rows"]
assert fact.Sales_ID.is_unique
print(f'{quality["clean_rows"]:,} releases retained; {quality["unknown_years"]:,} have unknown years.')"""]),
    ("02_eda", "Historical market exploration",
     "Source sales are in millions of units. Cohort totals group cumulative sales by release year.",
     ["""import matplotlib.pyplot as plt

releases = pd.read_csv(processed / "Release_Detail.csv")
cohorts = releases[releases.Release_Year.between(1980, 2016)].groupby("Release_Year").Global_Sales.sum()
ax = cohorts.plot(color="#7548C8", figsize=(9, 3.2), title="Recorded global units by release cohort")
ax.set(xlabel="Release year", ylabel="Million units")
plt.show()""",
      """genre = releases.groupby("Genre").Global_Sales.agg(Sales="sum", Releases="size", Average="mean")
display(genre.sort_values("Sales", ascending=False).round(3))
display(releases[["Critic_Score", "User_Score", "Global_Sales"]].corr().round(3))"""]),
    ("03_sales_prediction", "Sales prediction",
     "Compare candidate regression models on the 2014–2016 title-separated holdout. Scripted training uses only platform, genre, publisher and release year.",
     ["""scores = pd.read_csv(predictions / "Model_Evaluation.csv")
display(scores.query("Task == 'Regression'")[["Model", "Selected", "MAE", "RMSE", "R2"]].round(3))
chosen = scores.query("Task == 'Regression' and Selected == 'Yes'").Model.iloc[0]
estimates = pd.read_csv(predictions / "Predictions.csv")
assert estimates.Release_Year.between(2014, 2016).all()""",
      """import matplotlib.pyplot as plt

ax = estimates.plot.scatter(x="Global_Sales", y="Predicted_Global_Sales", alpha=.3,
                            color="#7548C8", figsize=(7, 4), title=f"{chosen} held-out estimates")
ax.set(xlabel="Observed million units", ylabel="Estimated million units")
plt.show()
display(pd.read_csv(predictions / "Feature_Importance.csv").query("Model == @chosen").sort_values("Importance", ascending=False))"""]),
    ("04_bestseller_classification", "Sales tier classification",
     "Low sales are below 0.1 million units, medium spans 0.1 to under 1 million, and high starts at 1 million.",
     ["""scores = pd.read_csv(predictions / "Model_Evaluation.csv").query("Task == 'Classification'")
display(scores[["Model", "Selected", "Accuracy", "Precision", "Recall", "F1"]].round(3))
chosen = scores.query("Selected == 'Yes'").Model.iloc[0]
cm = pd.read_csv(predictions / "Confusion_Matrix.csv").query("Model == @chosen")
tiers = ["Low", "Medium", "High"]
display(cm.pivot(index="Actual", columns="Predicted", values="Releases").reindex(index=tiers, columns=tiers))
assert cm.Releases.sum() == scores.Test_Releases.iloc[0]"""]),
    ("05_market_segmentation", "Market segmentation and cohort backtest",
     "Clusters describe historical sales behavior. The rolling-origin exercise estimates cumulative release-cohort sales.",
     ["""import matplotlib.pyplot as plt

segments = pd.read_csv(predictions / "Segments.csv").set_index("Segment")
display(segments.round(3))
mix = segments[["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]]
ax = mix.plot.barh(stacked=True, figsize=(8, 3.5), title="Average regional mix by segment")
ax.set(xlabel="Fraction of recorded regional units")
plt.show()""",
      """backtest = pd.read_csv(predictions / "Cohort_Backtest.csv").set_index("Year")
ax = backtest.plot(figsize=(8, 3.5), title="Historical rolling-origin backtest")
ax.set(ylabel="Million units")
plt.show()
display(pd.read_csv(predictions / "Cohort_Forecast.csv"))"""]),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    folder = ROOT / "notebooks"
    folder.mkdir(exist_ok=True)
    for name, title, caption, cells in NOTEBOOKS:
        notebook = nbf.v4.new_notebook(
            cells=[nbf.v4.new_markdown_cell(f"# {title}\n\n{caption}"), nbf.v4.new_code_cell(PREFACE),
                   *(nbf.v4.new_code_cell(code) for code in cells)],
            metadata={"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}})
        if args.execute:
            from nbclient import NotebookClient
            NotebookClient(notebook, timeout=120, resources={"metadata": {"path": str(ROOT)}}).execute()
        nbf.validate(notebook)
        nbf.write(notebook, folder / (name + ".ipynb"))
        print(name)


if __name__ == "__main__":
    main()
