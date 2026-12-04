let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/predictions/Cohort_Backtest.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Year", "Actual", "Naive", "Rolling_Trend"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Year", Int64.Type}, {"Actual", type number}, {"Naive", type number}, {"Rolling_Trend", type number}}, "en-US")
in
    Typed
