let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/processed/Dim_Rating.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Rating_ID"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Rating_ID", Int64.Type}, {"Rating", type text}}, "en-US")
in
    Typed
