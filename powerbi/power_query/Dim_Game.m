let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/processed/Dim_Game.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Game_ID"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Game_ID", Int64.Type}, {"Name", type text}}, "en-US")
in
    Typed
