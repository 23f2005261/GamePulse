let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/processed/Dim_Year.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Year_ID", "Release_Year"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Year_ID", Int64.Type}, {"Release_Year", Int64.Type}}, "en-US")
in
    Typed
