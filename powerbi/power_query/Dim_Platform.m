let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/processed/Dim_Platform.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Platform_ID"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Platform_ID", Int64.Type}, {"Platform", type text}}, "en-US")
in
    Typed
