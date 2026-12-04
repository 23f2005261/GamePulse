let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/predictions/Cohort_Forecast.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Year", "Estimated_Cohort_Sales"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Year", Int64.Type}, {"Method", type text}, {"Estimated_Cohort_Sales", type number}}, "en-US")
in
    Typed
