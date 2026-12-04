let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/predictions/Model_Evaluation.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Selection_Loss", "Test_Releases", "MAE", "RMSE", "R2", "Accuracy", "Precision", "Recall", "F1"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Task", type text}, {"Model", type text}, {"Selection_Loss", type number}, {"Test_Releases", Int64.Type}, {"MAE", type number}, {"RMSE", type number}, {"R2", type number}, {"Accuracy", type number}, {"Precision", type number}, {"Recall", type number}, {"F1", type number}, {"Selected", type text}}, "en-US")
in
    Typed
