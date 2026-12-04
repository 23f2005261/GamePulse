"""Train release-cohort benchmarks and export held-out evidence for Power BI."""
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, GradientBoostingRegressor, RandomForestClassifier, RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, mean_absolute_error, precision_recall_fscore_support,
                             r2_score, root_mean_squared_error)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/predictions"
FEATURES = ["Platform", "Genre", "Publisher", "Release_Year"]
CLASSES = ["Low", "Medium", "High"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    models = ROOT / "models"
    models.mkdir(exist_ok=True)
    data = pd.read_csv(ROOT / "data/processed/Release_Detail.csv")
    holdout = data[data.Release_Year.between(2014, 2016)].copy()
    development = data[data.Release_Year.between(1980, 2013) & ~data.Name.isin(holdout.Name)].copy()
    validation = development[development.Release_Year.between(2011, 2013)].copy()
    training = development[(development.Release_Year < 2011) & ~development.Name.isin(validation.Name)].copy()
    assert not set(training.Name) & set(validation.Name)
    assert not set(development.Name) & set(holdout.Name)
    for frame in (data, holdout, development, validation, training):
        frame.loc[:, "Sales_Tier"] = pd.cut(frame.Global_Sales, [-np.inf, .1, 1, np.inf],
                                           right=False, labels=CLASSES).astype(str)
    regressors = [LinearRegression(), RandomForestRegressor(n_estimators=100, min_samples_leaf=8, random_state=42, n_jobs=1),
                  GradientBoostingRegressor(random_state=42)]
    classifiers = [LogisticRegression(max_iter=500), RandomForestClassifier(n_estimators=100, min_samples_leaf=8,
                   random_state=42, n_jobs=1), GradientBoostingClassifier(random_state=42)]
    scores, confusion, importance = [], [], []
    predictions = holdout[["Sales_ID", "Name", "Release_Year", "Global_Sales", "Sales_Tier"]].copy()
    for task, target, candidates in (("Regression", "Global_Sales", regressors),
                                      ("Classification", "Sales_Tier", classifiers)):
        for estimator in candidates:
            name = type(estimator).__name__
            prep = ColumnTransformer([("categories", OneHotEncoder(handle_unknown="ignore"), FEATURES[:3]),
                                      ("year", StandardScaler(), FEATURES[3:])])
            pipeline = make_pipeline(prep, estimator)
            pipeline.fit(training[FEATURES], training[target])
            val = pipeline.predict(validation[FEATURES])
            selection_score = (mean_absolute_error(validation[target], val.clip(0)) if task == "Regression" else
                               -precision_recall_fscore_support(validation[target], val, average="macro", zero_division=0)[2])
            pipeline.fit(development[FEATURES], development[target])
            predicted = pipeline.predict(holdout[FEATURES])
            row = dict(Task=task, Model=name, Selection_Loss=selection_score, Test_Releases=len(holdout))
            if task == "Regression":
                predicted = predicted.clip(0)
                row.update(MAE=mean_absolute_error(holdout[target], predicted),
                           RMSE=root_mean_squared_error(holdout[target], predicted),
                           R2=r2_score(holdout[target], predicted))
            else:
                precision, recall, f1, _ = precision_recall_fscore_support(holdout[target], predicted, labels=CLASSES,
                                                                          average="macro", zero_division=0)
                row.update(Accuracy=accuracy_score(holdout[target], predicted), Precision=precision, Recall=recall, F1=f1)
                matrix = confusion_matrix(holdout[target], predicted, labels=CLASSES)
                confusion.extend(dict(Model=name, Actual=a, Predicted=b, Releases=int(matrix[i, j]))
                                 for i, a in enumerate(CLASSES) for j, b in enumerate(CLASSES))
            predictions[name] = predicted
            scores.append(row)
            result = permutation_importance(pipeline, holdout[FEATURES], holdout[target], n_repeats=3, random_state=42,
                                            scoring="neg_mean_absolute_error" if task == "Regression" else "f1_macro")
            importance.extend(dict(Model=name, Feature=f, Importance=v) for f, v in zip(FEATURES, result.importances_mean))
            joblib.dump(pipeline, models / f"{name}.joblib", compress=3)
    scores = pd.DataFrame(scores)
    winners = scores.loc[scores.groupby("Task").Selection_Loss.idxmin(), ["Task", "Model"]].set_index("Task").Model
    scores["Selected"] = np.where(scores.Model.eq(scores.Task.map(winners)), "Yes", "No")
    predictions["Predicted_Global_Sales"] = predictions[winners["Regression"]]
    predictions["Predicted_Sales_Tier"] = predictions[winners["Classification"]]
    regional = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]
    positive = data.loc[data[regional].sum(axis=1).gt(0)].copy()
    mix = positive[regional].div(positive[regional].sum(axis=1), axis=0)
    x = mix.assign(Log_Sales=np.log1p(positive.Global_Sales))
    clustering = make_pipeline(StandardScaler(), KMeans(n_clusters=5, n_init=20, random_state=42))
    positive["Segment"] = [f"Segment {n + 1}" for n in clustering.fit_predict(x)]
    segments = (positive.groupby("Segment").agg(Releases=("Sales_ID", "size"), Average_Global_Sales=("Global_Sales", "mean"))
                .join(mix.groupby(positive.Segment).mean()).reset_index())
    joblib.dump(clustering, models / "KMeans.joblib", compress=3)
    cohorts = data[data.Release_Year.between(1980, 2015)].groupby("Release_Year").Global_Sales.sum()
    series = []
    for year in range(2000, 2016):
        observed = cohorts.loc[:year-1]
        trend = LinearRegression().fit(np.array(observed.index[-5:]).reshape(-1, 1), observed.iloc[-5:])
        series.append(dict(Year=year, Actual=cohorts[year], Naive=observed.iloc[-1],
                           Rolling_Trend=max(0, trend.predict([[year]])[0])))
    forecasts = pd.DataFrame(series)
    errors = {c: mean_absolute_error(forecasts.Actual, forecasts[c]) for c in ["Naive", "Rolling_Trend"]}
    best_method = min(errors, key=errors.get)
    trend = LinearRegression().fit(np.array(cohorts.index[-5:]).reshape(-1, 1), cohorts.iloc[-5:])
    estimate = cohorts.iloc[-1] if best_method == "Naive" else max(0, trend.predict([[2016]])[0])
    replay = pd.DataFrame([dict(Year=2016, Method=best_method, Estimated_Cohort_Sales=estimate)])
    for name, frame in {"Model_Evaluation": scores, "Confusion_Matrix": pd.DataFrame(confusion),
                        "Feature_Importance": pd.DataFrame(importance), "Predictions": predictions,
                        "Segments": segments, "Cohort_Backtest": forecasts, "Cohort_Forecast": replay}.items():
        frame.to_csv(OUT / f"{name}.csv", index=False, float_format="%.8f")
    metrics = {"training_rows": len(training), "validation_rows": len(validation), "test_rows": len(holdout),
               "backtest_mae_m": errors}
    (OUT / "run.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(scores.to_string(index=False))
    print(metrics)


if __name__ == "__main__":
    main()
