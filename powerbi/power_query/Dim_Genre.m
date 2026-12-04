let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/processed/Dim_Genre.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Genre_ID"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Genre_ID", Int64.Type}, {"Genre", type text}}, "en-US")
in
    Typed
