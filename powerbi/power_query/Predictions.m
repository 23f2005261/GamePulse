let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/predictions/Predictions.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Sales_ID", "Release_Year", "Global_Sales", "LinearRegression", "RandomForestRegressor", "GradientBoostingRegressor", "Predicted_Global_Sales"}),
    Typed = Table.TransformColumnTypes(Nulls, {{"Sales_ID", Int64.Type}, {"Name", type text}, {"Release_Year", Int64.Type}, {"Global_Sales", type number}, {"Sales_Tier", type text}, {"LinearRegression", type number}, {"RandomForestRegressor", type number}, {"GradientBoostingRegressor", type number}, {"LogisticRegression", type text}, {"RandomForestClassifier", type text}, {"GradientBoostingClassifier", type text}, {"Predicted_Global_Sales", type number}, {"Predicted_Sales_Tier", type text}}, "en-US")
in
    Typed
