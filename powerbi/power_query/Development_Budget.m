let
    Source = Table.FromColumns({List.Numbers(0, 201, 500000)}, {"Value"}),
    Typed = Table.TransformColumnTypes(Source, {{"Value", Int64.Type}}, "en-US")
in
    Typed
