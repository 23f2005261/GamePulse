# GamePulse DAX measures

All historical sales measures use millions of recorded units.

## Global Sales

```dax
Global Sales = SUM(Fact_Game_Sales[Global_Sales])
```

## Cohort Sales

```dax
Cohort Sales = CALCULATE([Global Sales], KEEPFILTERS(Dim_Year[Release_Year] > 0 && Dim_Year[Release_Year] <= 2016))
```

## Regional Sales

```dax
Regional Sales = SUM(Fact_Region_Sales[Regional_Sales])
```

## Regional Cohort Sales

```dax
Regional Cohort Sales = CALCULATE([Regional Sales], KEEPFILTERS(Dim_Year[Release_Year] > 0 && Dim_Year[Release_Year] <= 2016))
```

## Unique Games

```dax
Unique Games = DISTINCTCOUNT(Fact_Game_Sales[Game_ID])
```

## Releases

```dax
Releases = COUNTROWS(Fact_Game_Sales)
```

## Publishers

```dax
Publishers = CALCULATE(DISTINCTCOUNT(Fact_Game_Sales[Publisher_ID]), KEEPFILTERS(Dim_Publisher[Publisher] <> "Unknown"))
```

## Platforms

```dax
Platforms = DISTINCTCOUNT(Fact_Game_Sales[Platform_ID])
```

## Average Sales

```dax
Average Sales = DIVIDE([Global Sales], [Releases])
```

## Median Sales

```dax
Median Sales = MEDIAN(Fact_Game_Sales[Global_Sales])
```

## Critic Average

```dax
Critic Average = AVERAGE(Fact_Game_Sales[Critic_Score])
```

## User Average

```dax
User Average = AVERAGE(Fact_Game_Sales[User_Score])
```

## Review Coverage

```dax
Review Coverage = DIVIDE(COUNT(Fact_Game_Sales[Critic_Score]), [Releases])
```

## Score Gap

```dax
Score Gap = AVERAGEX(FILTER(Fact_Game_Sales, NOT ISBLANK(Fact_Game_Sales[Critic_Score]) && NOT ISBLANK(Fact_Game_Sales[User_Score])), Fact_Game_Sales[Critic_Score] - 10 * Fact_Game_Sales[User_Score])
```

## Bestseller Share

```dax
Bestseller Share = DIVIDE(CALCULATE([Releases], KEEPFILTERS(Fact_Game_Sales[Global_Sales] >= 1)), [Releases])
```

## Previous Year Sales

```dax
Previous Year Sales = VAR Y = SELECTEDVALUE(Dim_Year[Release_Year]) RETURN IF(Y > 1980 && Y <= 2016, CALCULATE([Global Sales], REMOVEFILTERS(Dim_Year), Dim_Year[Release_Year] = Y - 1))
```

## Cohort YoY

```dax
Cohort YoY = VAR Prev = [Previous Year Sales] RETURN DIVIDE([Cohort Sales] - Prev, Prev)
```

## Cumulative Sales

```dax
Cumulative Sales = VAR Y = MAX(Dim_Year[Release_Year]) RETURN IF(Y > 0 && Y <= 2016, CALCULATE([Global Sales], FILTER(ALLSELECTED(Dim_Year[Release_Year]), Dim_Year[Release_Year] > 0 && Dim_Year[Release_Year] <= Y)))
```

## Regional Share

```dax
Regional Share = DIVIDE([Regional Sales], CALCULATE([Regional Sales], ALLSELECTED(Dim_Region[Region])))
```

## Publisher Concentration

```dax
Publisher Concentration = VAR P = ADDCOLUMNS(ALLSELECTED(Dim_Publisher[Publisher]), "@Share", DIVIDE([Global Sales], CALCULATE([Global Sales], ALLSELECTED(Dim_Publisher[Publisher])))) RETURN SUMX(P, POWER([@Share], 2))
```

## Publisher Pareto

```dax
Publisher Pareto = VAR S = [Global Sales] VAR P = FILTER(ADDCOLUMNS(ALLSELECTED(Dim_Publisher[Publisher]), "@Sales", [Global Sales]), [@Sales] >= S) RETURN IF(ISINSCOPE(Dim_Publisher[Publisher]), DIVIDE(SUMX(P, [@Sales]), CALCULATE([Global Sales], ALLSELECTED(Dim_Publisher[Publisher]))))
```

## Top 10 Game Sales

```dax
Top 10 Game Sales = VAR Games = TOPN(10, ADDCOLUMNS(ALLSELECTED(Dim_Game[Name]), "@Sales", [Global Sales]), [@Sales], DESC, Dim_Game[Name], ASC) RETURN CALCULATE([Global Sales], KEEPFILTERS(Games))
```

## Publisher Top Game Share

```dax
Publisher Top Game Share = DIVIDE(MAXX(VALUES(Dim_Game[Name]), [Global Sales]), [Global Sales])
```

## Snapshot Sales

```dax
Snapshot Sales = SUM(Console_Snapshots[Global_Sales])
```

## Matched Snapshot Sales

```dax
Matched Snapshot Sales = CALCULATE([Snapshot Sales], Console_Snapshots[Snapshot_Status] = "Matched to 2016 source")
```

## Matched 2016 Sales

```dax
Matched 2016 Sales = SUM(Console_Snapshots[Global_Sales_2016])
```

## Segment Releases

```dax
Segment Releases = SUM(Segments[Releases])
```

## Actual Cohort Sales

```dax
Actual Cohort Sales = SUM(Cohort_Backtest[Actual])
```

## Naive Backtest

```dax
Naive Backtest = SUM(Cohort_Backtest[Naive])
```

## Trend Backtest

```dax
Trend Backtest = SUM(Cohort_Backtest[Rolling_Trend])
```

## Release Cohort Forecast

```dax
Release Cohort Forecast = SUM(Cohort_Forecast[Estimated_Cohort_Sales])
```

## Confusion Releases

```dax
Confusion Releases = SUM(Confusion_Matrix[Releases])
```

## Game Rank

```dax
Game Rank = IF(ISINSCOPE(Dim_Game[Name]) && NOT ISBLANK([Global Sales]), RANKX(ALLSELECTED(Dim_Game[Name]), ROUND([Global Sales], 6), , DESC, DENSE))
```

## Game Share

```dax
Game Share = DIVIDE([Global Sales], CALCULATE([Global Sales], ALLSELECTED(Dim_Game[Name])))
```

## Leading Game

```dax
Leading Game = CONCATENATEX(TOPN(1, FILTER(VALUES(Dim_Game[Name]), NOT ISBLANK([Global Sales])), [Global Sales], DESC, Dim_Game[Name], ASC), Dim_Game[Name])
```

## Publisher Rank

```dax
Publisher Rank = IF(ISINSCOPE(Dim_Publisher[Publisher]) && NOT ISBLANK([Global Sales]), RANKX(ALLSELECTED(Dim_Publisher[Publisher]), ROUND([Global Sales], 6), , DESC, DENSE))
```

## Publisher Share

```dax
Publisher Share = DIVIDE([Global Sales], CALCULATE([Global Sales], ALLSELECTED(Dim_Publisher[Publisher])))
```

## Leading Publisher

```dax
Leading Publisher = CONCATENATEX(TOPN(1, FILTER(VALUES(Dim_Publisher[Publisher]), NOT ISBLANK([Global Sales])), [Global Sales], DESC, Dim_Publisher[Publisher], ASC), Dim_Publisher[Publisher])
```

## Genre Rank

```dax
Genre Rank = IF(ISINSCOPE(Dim_Genre[Genre]) && NOT ISBLANK([Global Sales]), RANKX(ALLSELECTED(Dim_Genre[Genre]), ROUND([Global Sales], 6), , DESC, DENSE))
```

## Genre Share

```dax
Genre Share = DIVIDE([Global Sales], CALCULATE([Global Sales], ALLSELECTED(Dim_Genre[Genre])))
```

## Leading Genre

```dax
Leading Genre = CONCATENATEX(TOPN(1, FILTER(VALUES(Dim_Genre[Genre]), NOT ISBLANK([Global Sales])), [Global Sales], DESC, Dim_Genre[Genre], ASC), Dim_Genre[Genre])
```

## Platform Rank

```dax
Platform Rank = IF(ISINSCOPE(Dim_Platform[Platform]) && NOT ISBLANK([Global Sales]), RANKX(ALLSELECTED(Dim_Platform[Platform]), ROUND([Global Sales], 6), , DESC, DENSE))
```

## Platform Share

```dax
Platform Share = DIVIDE([Global Sales], CALCULATE([Global Sales], ALLSELECTED(Dim_Platform[Platform])))
```

## Leading Platform

```dax
Leading Platform = CONCATENATEX(TOPN(1, FILTER(VALUES(Dim_Platform[Platform]), NOT ISBLANK([Global Sales])), [Global Sales], DESC, Dim_Platform[Platform], ASC), Dim_Platform[Platform])
```

## Leading Region

```dax
Leading Region = CONCATENATEX(TOPN(1, VALUES(Dim_Region[Region]), [Regional Sales], DESC, Dim_Region[Region], ASC), Dim_Region[Region])
```

## North America Sales

```dax
North America Sales = SUM(Fact_Game_Sales[NA_Sales])
```

## Europe Sales

```dax
Europe Sales = SUM(Fact_Game_Sales[EU_Sales])
```

## Japan Sales

```dax
Japan Sales = SUM(Fact_Game_Sales[JP_Sales])
```

## Other Sales

```dax
Other Sales = SUM(Fact_Game_Sales[Other_Sales])
```

## Critic Sales Correlation

```dax
Critic Sales Correlation = VAR T = FILTER(Fact_Game_Sales, NOT ISBLANK(Fact_Game_Sales[Critic_Score])) VAR X = AVERAGEX(T, Fact_Game_Sales[Critic_Score]) VAR Y = AVERAGEX(T, Fact_Game_Sales[Global_Sales]) RETURN DIVIDE(SUMX(T, (Fact_Game_Sales[Critic_Score] - X) * (Fact_Game_Sales[Global_Sales] - Y)), SQRT(SUMX(T, POWER(Fact_Game_Sales[Critic_Score] - X, 2)) * SUMX(T, POWER(Fact_Game_Sales[Global_Sales] - Y, 2))))
```

## User Sales Correlation

```dax
User Sales Correlation = VAR T = FILTER(Fact_Game_Sales, NOT ISBLANK(Fact_Game_Sales[User_Score])) VAR X = AVERAGEX(T, Fact_Game_Sales[User_Score]) VAR Y = AVERAGEX(T, Fact_Game_Sales[Global_Sales]) RETURN DIVIDE(SUMX(T, (Fact_Game_Sales[User_Score] - X) * (Fact_Game_Sales[Global_Sales] - Y)), SQRT(SUMX(T, POWER(Fact_Game_Sales[User_Score] - X, 2)) * SUMX(T, POWER(Fact_Game_Sales[Global_Sales] - Y, 2))))
```

## Unit Volume

```dax
Unit Volume = SELECTEDVALUE(Unit_Volume[Value], 500000)
```

## Unit Price

```dax
Unit Price = SELECTEDVALUE(Unit_Price[Value], 60)
```

## Development Budget

```dax
Development Budget = SELECTEDVALUE(Development_Budget[Value], 10000000)
```

## Marketing Budget

```dax
Marketing Budget = SELECTEDVALUE(Marketing_Budget[Value], 5000000)
```

## Distribution Fee

```dax
Distribution Fee = SELECTEDVALUE(Distribution_Fee[Value], 30)
```

## Estimated Gross

```dax
Estimated Gross = [Unit Volume] * [Unit Price]
```

## Estimated Net

```dax
Estimated Net = [Estimated Gross] * (1 - DIVIDE([Distribution Fee], 100))
```

## Estimated Profit

```dax
Estimated Profit = [Estimated Net] - [Development Budget] - [Marketing Budget]
```

## Break-even Units

```dax
Break-even Units = ROUNDUP(DIVIDE([Development Budget] + [Marketing Budget], [Unit Price] * (1 - DIVIDE([Distribution Fee], 100))), 0)
```

## ROI

```dax
ROI = DIVIDE([Estimated Profit], [Development Budget] + [Marketing Budget])
```

## Worst Case Profit

```dax
Worst Case Profit = [Estimated Net] * 0.75 - [Development Budget] - [Marketing Budget]
```

## Best Case Profit

```dax
Best Case Profit = [Estimated Net] * 1.25 - [Development Budget] - [Marketing Budget]
```
