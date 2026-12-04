let
    Source = Table.FromColumns({List.Numbers(0, 401, 25000)}, {"Value"}),
    Typed = Table.TransformColumnTypes(Source, {{"Value", Int64.Type}}, "en-US")
in
    Typed
