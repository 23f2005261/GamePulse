let
    Source = #table({"Region", "Region_Key"}, {{"North America", "NA_Sales"}, {"Europe", "EU_Sales"}, {"Japan", "JP_Sales"}, {"Other", "Other_Sales"}}),
    Typed = Table.TransformColumnTypes(Source, {{"Region", type text}, {"Region_Key", type text}}, "en-US")
in
    Typed
