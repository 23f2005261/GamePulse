let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/predictions/Segments.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Releases", "Average_Global_Sales", "NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Segment", type text}, {"Releases", Int64.Type}, {"Average_Global_Sales", type number}, {"NA_Sales", type number}, {"EU_Sales", type number}, {"JP_Sales", type number}, {"Other_Sales", type number}}, "en-US")
in
    Typed
