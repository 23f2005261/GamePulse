let
    Source = Table.Unpivot(Table.SelectColumns(Fact_Game_Sales, {"Sales_ID", "Game_ID", "Platform_ID", "Publisher_ID", "Genre_ID", "Year_ID", "Developer_ID", "Rating_ID", "NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"}), {"NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"}, "Region_Key", "Regional_Sales"),
    Typed = Table.TransformColumnTypes(Source, {{"Sales_ID", Int64.Type}, {"Game_ID", Int64.Type}, {"Platform_ID", Int64.Type}, {"Publisher_ID", Int64.Type}, {"Genre_ID", Int64.Type}, {"Year_ID", Int64.Type}, {"Developer_ID", Int64.Type}, {"Rating_ID", Int64.Type}, {"Region_Key", type text}, {"Regional_Sales", type number}}, "en-US")
in
    Typed
