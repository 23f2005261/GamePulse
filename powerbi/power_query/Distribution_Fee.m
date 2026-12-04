let
    Source = Table.FromColumns({List.Numbers(0, 19, 5)}, {"Value"}),
    Typed = Table.TransformColumnTypes(Source, {{"Value", Int64.Type}}, "en-US")
in
    Typed
