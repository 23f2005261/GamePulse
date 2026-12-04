let
    Source = Table.FromColumns({List.Numbers(5, 20, 5)}, {"Value"}),
    Typed = Table.TransformColumnTypes(Source, {{"Value", Int64.Type}}, "en-US")
in
    Typed
