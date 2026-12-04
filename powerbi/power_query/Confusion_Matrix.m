let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/predictions/Confusion_Matrix.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Releases"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Model", type text}, {"Actual", type text}, {"Predicted", type text}, {"Releases", Int64.Type}}, "en-US")
in
    Typed
