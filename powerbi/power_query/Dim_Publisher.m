let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/processed/Dim_Publisher.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Publisher_ID"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Publisher_ID", Int64.Type}, {"Publisher", type text}}, "en-US")
in
    Typed
