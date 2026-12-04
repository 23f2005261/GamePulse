# Data dictionary

| Table or field | Definition |
|---|---|
| Sales_ID | Integer row key scoped to a generated dataset version. |
| Dim_Game.Name | Normalized display title. Exact titles group together across platforms. Same-name titles can share a dimension value. |
| Dim_Platform.Platform | Platform code from the canonical file. NS-era or recent generation coverage should be assessed from the source. PS4 and XOne are the separate snapshot platform codes. |
| Dim_Year.Release_Year | Source release year as an integer. Zero represents an unknown year. Cohort trend measures exclude that bucket. |
| Dim_Genre, Dim_Publisher, Dim_Developer, Dim_Rating | Normalized source labels and surrogate keys. Missing labels use Unknown. Rating is the source ESRB label. |
| Global_Sales | Source-estimated global sales in millions of units. |
| NA_Sales, EU_Sales, JP_Sales, Other_Sales | Source-estimated regional sales in millions of units. |
| Region_Key, Region, Regional_Sales | Source regional column, readable region label and numeric sales after unpivot. |
| Regional_Difference | Global sales minus the recorded regional sum, rounded to the nearest 0.01 million. |
| Critic_Score, User_Score | Source review scores, on 0–100 and 0–10 scales respectively. Missing and invalid values are blank. |
| Critic_Count, User_Count | Number of reviews in the source for a release. |
| Console_Snapshots | PS4 and Xbox One supplied records with any corresponding exact-match 2016 sales value. |
| Predictions | Held-out release estimates and model classifications, alongside supplied actual values. |
| Model_Evaluation | Candidate performance, selection score and validation-selected flag. |
| Confusion_Matrix | Actual/predicted tier counts by classifier. |
| Feature_Importance | Marginal held-out permutation importance, measured using negative MAE or macro F1 by task. |
| Segments | Five descriptive clusters with release count, average global sales and average regional unit mix. |
| Cohort_Backtest, Cohort_Forecast | Rolling-origin predictions and a 2016 historical replay estimate in million units. |
| Unit_Volume, Unit_Price, Development_Budget, Marketing_Budget, Distribution_Fee | Discrete scenario selections. Price and costs are USD. Fee values are percentage points. |
