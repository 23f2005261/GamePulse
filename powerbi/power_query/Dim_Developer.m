let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/processed/Dim_Developer.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Developer_ID"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Developer_ID", Int64.Type}, {"Developer", type text}}, "en-US")
in
    Typed
