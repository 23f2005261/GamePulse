# Data model

```mermaid
flowchart LR
    Game[Dim_Game] --> Sales[Fact_Game_Sales]
    Platform[Dim_Platform] --> Sales
    Publisher[Dim_Publisher] --> Sales
    Genre[Dim_Genre] --> Sales
    Year[Dim_Year] --> Sales
    Developer[Dim_Developer] --> Sales
    Rating[Dim_Rating] --> Sales
    Game --> Regional[Fact_Region_Sales]
    Platform --> Regional
    Publisher --> Regional
    Genre --> Regional
    Year --> Regional
    Developer --> Regional
    Rating --> Regional
    Region[Dim_Region] --> Regional
```

Each relationship is one-to-many from dimension to fact, with single-direction filtering. The release fact has one row per normalized title, platform and release year. The regional fact has four rows per release after Power Query unpivots regional values. Both facts share the same descriptive dimension keys. Region filters apply to the regional fact.

The console comparison, model artifacts and five simulator inputs are disconnected. The simulator's historical comparison uses the main dimensions and regional measures. Scenario calculations use the five explicit assumptions. A shared `Sales_ID` identifies releases in supporting tables.
