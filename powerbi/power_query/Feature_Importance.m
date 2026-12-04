let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/predictions/Feature_Importance.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Importance"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Model", type text}, {"Feature", type text}, {"Importance", type number}}, "en-US")
in
    Typed
