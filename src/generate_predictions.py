"""Score a CSV of candidate releases using the validation-selected GamePulse models."""
import argparse
from pathlib import Path
import joblib
import pandas as pd
from train_models import FEATURES, OUT, ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV with " + ", ".join(FEATURES))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    candidates = pd.read_csv(args.input)
    features = candidates[FEATURES].copy()
    if features.isna().any().any():
        raise ValueError("All four model inputs must be supplied for every candidate.")
    features["Release_Year"] = pd.to_numeric(features["Release_Year"], errors="raise")
    evaluation = pd.read_csv(OUT / "Model_Evaluation.csv")
    chosen = evaluation[evaluation.Selected.eq("Yes")].set_index("Task").Model
    for task, output in (("Regression", "Predicted_Global_Sales"), ("Classification", "Predicted_Sales_Tier")):
        model = joblib.load(ROOT / "models" / (chosen[task] + ".joblib"))
        predictions = model.predict(features)
        candidates[output] = predictions.clip(0) if task == "Regression" else predictions
    candidates.to_csv(args.output, index=False)


if __name__ == "__main__":
    main()
