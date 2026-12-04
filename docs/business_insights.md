# Historical market findings

- Wii Sports leads the title ranking at **82.53 million** recorded units. Grand Theft Auto V follows at **56.57 million** across its recorded platforms.
- PS2 leads platforms at **1,255.64 million** units. PS2 releases from 2004 account for **211.78 million**. The Wii’s 2009 cohort accounts for **207.08 million**, its peak within the source.
- Action leads North America, Europe and Other. Role-Playing leads Japan at **355.46 million** units. North America is the largest recorded region at **4,400.84 million** units.
- Action has the most recorded sales among genres at **1,745.27 million** over **3,370 releases**. The Platform genre averages **0.933 million** units over **888 releases**, the highest genre average in the source.
- Nintendo accounts for **20.1%** of recorded global sales. Its largest title contributes **4.6%** of Nintendo’s recorded total. The ten largest publishers account for **70.2%** of recorded global units.
- The 2008 cohort includes **1,427 releases** and **671.79 million** cumulative recorded units, the highest cohort total. Later cohorts can have shorter observation windows.
- At release level, critic score has a Pearson correlation of **0.246** with recorded sales and user score **0.088**, using available pairs. These associations reflect the selected data and review coverage.

## Predictive evidence

Models use only platform, genre, publisher and release year. Regional sales and review data are excluded from predictive inputs. Selection uses a validation period of 2011–2013. Final training uses dates through 2013 and evaluation uses 1,689 releases from 2014–2016. Earlier rows sharing a title with the corresponding evaluation period are excluded.

| Selected benchmark | Held-out results |
|---|---|
| Linear regression | MAE 0.530 million, RMSE 0.994 million, R² 0.114 |
| Gradient boosting classifier | Accuracy 50.0%, macro F1 0.423 |

Selection used validation MAE for sales and validation macro F1 for classification. The held-out results are modest. The low tier is below 0.1 million units, medium is 0.1 to under 1 million, and high is 1 million or more. K-means describes past sales mixes using the four regional fractions and log-transformed global units.

For a 2000–2015 rolling-origin backtest, the previous-cohort baseline had lower MAE than a five-cohort trend, **63.12 million** versus **76.09 million**. The bundled forecast demonstrates a 2016 estimate using data through 2015. Annual transactions, commercial revenues and current market forecasts would require different data.
