# Architecture and source provenance

GamePulse uses Power BI Desktop as its report environment. Python prepares a reproducible star schema and trains the offline models. Power Query imports the prepared CSVs and unpivots the four regional sales columns. DAX calculates interactive metrics and launch scenarios. SQLite independently recreates the core model for analytical queries.

| Supplied file | Role |
|---|---|
| Video_Games_Sales_as_at_22_Dec_2016.csv | Canonical historical release data. The date in the filename is the stated snapshot date. The Kaggle ratings dataset in the original brief is the public reference. The local copy has 16,719 rows. |
| PS4_GamesSales.csv | Separate PS4 snapshot with 1,034 records. Collection date and upstream provenance are unavailable in the supplied file. |
| XboxOne_GameSales.csv | Separate Xbox One snapshot with 613 records. Collection date and upstream provenance are unavailable in the supplied file. |

The pipeline retains the three source files byte-for-byte. The independent console files have 601 exact matches against the canonical fact using normalized title, platform and release year. Matching acknowledges overlap and preserves each figure for comparison. The unmatched records may reflect coverage differences, spelling, missing years or later releases. Console rows are excluded from headline totals.

The main file contains cumulative, rounded million-unit estimates grouped by release. Results describe the supplied historical coverage. Publisher normalization standardizes Unicode, whitespace and capitalization. Corporate parent mapping, franchise assignment, exclusivity, and verified console generations require additional reference data. The project leaves those attributes unassigned.

Quality outputs include raw missingness, discarded duplicate candidates, unknown years, score parsing and an IQR sales outlier threshold. High sales observations are retained. Four releases have years after the stated 2016 snapshot. Their source labels and sales remain in the release fact and totals, with cohort trend and model evaluations limited to 2016. The published global amount and component sum are both preserved.

[Public ratings dataset reference](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings)
