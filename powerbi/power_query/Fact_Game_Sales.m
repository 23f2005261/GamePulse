let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/processed/Fact_Game_Sales.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Sales_ID", "NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales", "Global_Sales", "Critic_Score", "User_Score", "Critic_Count", "User_Count", "Regional_Difference", "Game_ID", "Platform_ID", "Publisher_ID", "Genre_ID", "Year_ID", "Developer_ID", "Rating_ID"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Sales_ID", Int64.Type}, {"NA_Sales", type number}, {"EU_Sales", type number}, {"JP_Sales", type number}, {"Other_Sales", type number}, {"Global_Sales", type number}, {"Critic_Score", type number}, {"User_Score", type number}, {"Critic_Count", Int64.Type}, {"User_Count", Int64.Type}, {"Regional_Difference", type number}, {"Game_ID", Int64.Type}, {"Platform_ID", Int64.Type}, {"Publisher_ID", Int64.Type}, {"Genre_ID", Int64.Type}, {"Year_ID", Int64.Type}, {"Developer_ID", Int64.Type}, {"Rating_ID", Int64.Type}}, "en-US")
in
    Typed
