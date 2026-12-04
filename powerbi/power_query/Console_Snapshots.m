let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/processed/Console_Snapshots.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Release_Year", "NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales", "Global_Sales", "Global_Sales_2016"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Name", type text}, {"Release_Year", Int64.Type}, {"Genre", type text}, {"Publisher", type text}, {"NA_Sales", type number}, {"EU_Sales", type number}, {"JP_Sales", type number}, {"Other_Sales", type number}, {"Global_Sales", type number}, {"Platform", type text}, {"Global_Sales_2016", type number}, {"Snapshot_Status", type text}}, "en-US")
in
    Typed
