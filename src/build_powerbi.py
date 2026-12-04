"""Generate the PBIP semantic model and enhanced report definitions."""
from pathlib import Path
import csv
import hashlib
import json
import uuid
from preprocessing import ROOT, DIMS, REGIONS

PBI = ROOT / "powerbi"
REPORT = PBI / "GamePulse.Report"
MODEL = PBI / "GamePulse.SemanticModel"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/"
FACT = "Fact_Game_Sales"
MILLIONS = '0.00" M"'
PARAMETERS = {
    "Unit_Volume": (0, 10000000, 25000, 500000),
    "Unit_Price": (5, 100, 5, 60),
    "Development_Budget": (0, 100000000, 500000, 10000000),
    "Marketing_Budget": (0, 50000000, 250000, 5000000),
    "Distribution_Fee": (0, 90, 5, 30),
}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def platform_metadata(folder, item_type):
    write(folder / ".platform", schema("gitIntegration/platformProperties/2.0.0",
          metadata=dict(type=item_type, displayName="GamePulse"),
          config=dict(version="2.0", logicalId=str(uuid.uuid5(uuid.NAMESPACE_URL, f"gamepulse/{item_type}")))))


def schema(path, **values):
    return {"$schema": SCHEMA + path + "/schema.json", **values}


def file_table(file):
    with file.open(encoding="utf-8", newline="") as handle:
        rows = csv.DictReader(handle)
        fields = rows.fieldnames
        samples = {column: set() for column in fields}
        for row in rows:
            for column, value in row.items():
                if value and len(samples[column]) < 50:
                    samples[column].add(value)
    columns = {}
    integer_fields = {"Release_Year", "Year", "Critic_Count", "User_Count", "Releases", "Test_Releases"}
    text_fields = {"Name", "Platform", "Genre", "Publisher", "Developer", "Rating", "Task", "Model", "Predicted",
                   "Sales_Tier", "Predicted_Sales_Tier", "Snapshot_Status", "Selected", "Segment", "Feature",
                   "LogisticRegression", "RandomForestClassifier", "GradientBoostingClassifier"}
    for field, values in samples.items():
        if field.endswith("_ID") or field in integer_fields:
            columns[field] = "int64"
        elif field in text_fields or (field == "Actual" and file.stem == "Confusion_Matrix"):
            columns[field] = "string"
        else:
            try:
                for value in values:
                    float(value)
                columns[field] = "double"
            except ValueError:
                columns[field] = "string"
    relative = file.relative_to(ROOT).as_posix()
    source = f'Csv.Document(File.Contents(ProjectRoot & "/{relative}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv])'
    return import_table(file.stem, columns, source, promote=True)


def import_table(name, columns, source, promote=False):
    types = {"int64": "Int64.Type", "string": "type text", "double": "type number"}
    transform = ", ".join('{"' + key + '", ' + types[kind] + "}" for key, kind in columns.items())
    lines = ["let", f"    Source = {source},"]
    if promote:
        lines.append("    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),")
    previous = "Headers" if promote else "Source"
    if promote:
        numeric = ", ".join(f'"{c}"' for c, t in columns.items() if t != "string")
        if numeric:
            lines.append(f'    Nulls = Table.ReplaceValue({previous}, "", null, Replacer.ReplaceValue, {{{numeric}}}),')
            previous = "Nulls"
    lines += [f'    Typed = Table.TransformColumnTypes({previous}, {{{transform}}}, "en-US")', "in", "    Typed"]
    return {"name": name,
            "columns": [dict(name=c, sourceColumn=c, dataType=t, summarizeBy="none",
                             **({"isHidden": True} if c.endswith("_ID") else {})) for c, t in columns.items()],
            "partitions": [dict(name=name, mode="import", source=dict(type="m", expression=lines))]}


def measure(name, expression, fmt=None):
    return dict(name=name, expression=expression, **({"formatString": fmt} if fmt else {}))


def measures():
    definitions = {
        "Global Sales": (f"SUM({FACT}[Global_Sales])", MILLIONS),
        "Cohort Sales": ("CALCULATE([Global Sales], KEEPFILTERS(Dim_Year[Release_Year] > 0 && Dim_Year[Release_Year] <= 2016))", MILLIONS),
        "Regional Sales": ("SUM(Fact_Region_Sales[Regional_Sales])", MILLIONS),
        "Regional Cohort Sales": ("CALCULATE([Regional Sales], KEEPFILTERS(Dim_Year[Release_Year] > 0 && Dim_Year[Release_Year] <= 2016))", MILLIONS),
        "Unique Games": (f"DISTINCTCOUNT({FACT}[Game_ID])", "#,0"),
        "Releases": (f"COUNTROWS({FACT})", "#,0"),
        "Publishers": (f'CALCULATE(DISTINCTCOUNT({FACT}[Publisher_ID]), KEEPFILTERS(Dim_Publisher[Publisher] <> "Unknown"))', "#,0"),
        "Platforms": (f"DISTINCTCOUNT({FACT}[Platform_ID])", "#,0"),
        "Average Sales": ("DIVIDE([Global Sales], [Releases])", MILLIONS),
        "Median Sales": (f"MEDIAN({FACT}[Global_Sales])", MILLIONS),
        "Critic Average": (f"AVERAGE({FACT}[Critic_Score])", "0.0"),
        "User Average": (f"AVERAGE({FACT}[User_Score])", "0.0"),
        "Review Coverage": (f"DIVIDE(COUNT({FACT}[Critic_Score]), [Releases])", "0.0%"),
        "Score Gap": (f"AVERAGEX(FILTER({FACT}, NOT ISBLANK({FACT}[Critic_Score]) && NOT ISBLANK({FACT}[User_Score])), {FACT}[Critic_Score] - 10 * {FACT}[User_Score])", "0.0"),
        "Bestseller Share": (f"DIVIDE(CALCULATE([Releases], KEEPFILTERS({FACT}[Global_Sales] >= 1)), [Releases])", "0.0%"),
        "Previous Year Sales": ("VAR Y = SELECTEDVALUE(Dim_Year[Release_Year]) RETURN IF(Y > 1980 && Y <= 2016, CALCULATE([Global Sales], REMOVEFILTERS(Dim_Year), Dim_Year[Release_Year] = Y - 1))", MILLIONS),
        "Cohort YoY": ("VAR Prev = [Previous Year Sales] RETURN DIVIDE([Cohort Sales] - Prev, Prev)", "0.0%"),
        "Cumulative Sales": ("VAR Y = MAX(Dim_Year[Release_Year]) RETURN IF(Y > 0 && Y <= 2016, CALCULATE([Global Sales], FILTER(ALLSELECTED(Dim_Year[Release_Year]), Dim_Year[Release_Year] > 0 && Dim_Year[Release_Year] <= Y)))", MILLIONS),
        "Regional Share": ("DIVIDE([Regional Sales], CALCULATE([Regional Sales], ALLSELECTED(Dim_Region[Region])))", "0.0%"),
        "Publisher Concentration": ("VAR P = ADDCOLUMNS(ALLSELECTED(Dim_Publisher[Publisher]), \"@Share\", DIVIDE([Global Sales], CALCULATE([Global Sales], ALLSELECTED(Dim_Publisher[Publisher])))) RETURN SUMX(P, POWER([@Share], 2))", "0.000"),
        "Publisher Pareto": ("VAR S = [Global Sales] VAR P = FILTER(ADDCOLUMNS(ALLSELECTED(Dim_Publisher[Publisher]), \"@Sales\", [Global Sales]), [@Sales] >= S) RETURN IF(ISINSCOPE(Dim_Publisher[Publisher]), DIVIDE(SUMX(P, [@Sales]), CALCULATE([Global Sales], ALLSELECTED(Dim_Publisher[Publisher]))))", "0.0%"),
        "Top 10 Game Sales": ("VAR Games = TOPN(10, ADDCOLUMNS(ALLSELECTED(Dim_Game[Name]), \"@Sales\", [Global Sales]), [@Sales], DESC, Dim_Game[Name], ASC) RETURN CALCULATE([Global Sales], KEEPFILTERS(Games))", MILLIONS),
        "Publisher Top Game Share": ("DIVIDE(MAXX(VALUES(Dim_Game[Name]), [Global Sales]), [Global Sales])", "0.0%"),
        "Snapshot Sales": ("SUM(Console_Snapshots[Global_Sales])", MILLIONS),
        "Matched Snapshot Sales": ("CALCULATE([Snapshot Sales], Console_Snapshots[Snapshot_Status] = \"Matched to 2016 source\")", MILLIONS),
        "Matched 2016 Sales": ("SUM(Console_Snapshots[Global_Sales_2016])", MILLIONS),
        "Segment Releases": ("SUM(Segments[Releases])", "#,0"),
        "Actual Cohort Sales": ("SUM(Cohort_Backtest[Actual])", MILLIONS),
        "Naive Backtest": ("SUM(Cohort_Backtest[Naive])", MILLIONS),
        "Trend Backtest": ("SUM(Cohort_Backtest[Rolling_Trend])", MILLIONS),
        "Release Cohort Forecast": ("SUM(Cohort_Forecast[Estimated_Cohort_Sales])", MILLIONS),
        "Confusion Releases": ("SUM(Confusion_Matrix[Releases])", "#,0"),
    }
    for dim, column in {"Game": "Name", "Publisher": "Publisher", "Genre": "Genre", "Platform": "Platform"}.items():
        field = f"Dim_{dim}[{column}]"
        definitions[f"{dim} Rank"] = (f"IF(ISINSCOPE({field}) && NOT ISBLANK([Global Sales]), RANKX(ALLSELECTED({field}), ROUND([Global Sales], 6), , DESC, DENSE))", "0")
        definitions[f"{dim} Share"] = (f"DIVIDE([Global Sales], CALCULATE([Global Sales], ALLSELECTED({field})))", "0.0%")
        definitions[f"Leading {dim}"] = (f'CONCATENATEX(TOPN(1, FILTER(VALUES({field}), NOT ISBLANK([Global Sales])), [Global Sales], DESC, {field}, ASC), {field})', None)
    definitions["Leading Region"] = ('CONCATENATEX(TOPN(1, VALUES(Dim_Region[Region]), [Regional Sales], DESC, Dim_Region[Region], ASC), Dim_Region[Region])', None)
    for column, region in REGIONS.items():
        definitions[f"{region} Sales"] = (f"SUM({FACT}[{column}])", MILLIONS)
    for column, label in [("Critic_Score", "Critic"), ("User_Score", "User")]:
        definitions[f"{label} Sales Correlation"] = (
            f"VAR T = FILTER({FACT}, NOT ISBLANK({FACT}[{column}])) "
            f"VAR X = AVERAGEX(T, {FACT}[{column}]) VAR Y = AVERAGEX(T, {FACT}[Global_Sales]) "
            f"RETURN DIVIDE(SUMX(T, ({FACT}[{column}] - X) * ({FACT}[Global_Sales] - Y)), "
            f"SQRT(SUMX(T, POWER({FACT}[{column}] - X, 2)) * SUMX(T, POWER({FACT}[Global_Sales] - Y, 2))))", "0.000")
    for param, (_, _, _, default) in PARAMETERS.items():
        definitions[param.replace("_", " ")] = (f"SELECTEDVALUE({param}[Value], {default})", "#,0")
    definitions.update({
        "Estimated Gross": ("[Unit Volume] * [Unit Price]", "$#,0"),
        "Estimated Net": ("[Estimated Gross] * (1 - DIVIDE([Distribution Fee], 100))", "$#,0"),
        "Estimated Profit": ("[Estimated Net] - [Development Budget] - [Marketing Budget]", "$#,0;($#,0)"),
        "Break-even Units": ("ROUNDUP(DIVIDE([Development Budget] + [Marketing Budget], [Unit Price] * (1 - DIVIDE([Distribution Fee], 100))), 0)", "#,0"),
        "ROI": ("DIVIDE([Estimated Profit], [Development Budget] + [Marketing Budget])", "0.0%"),
        "Worst Case Profit": ("[Estimated Net] * 0.75 - [Development Budget] - [Marketing Budget]", "$#,0;($#,0)"),
        "Best Case Profit": ("[Estimated Net] * 1.25 - [Development Budget] - [Marketing Budget]", "$#,0;($#,0)"),
    })
    return [measure(k, *v) for k, v in definitions.items()]


def model():
    files = [*(ROOT / "data/processed").glob("Dim_*.csv"), *(ROOT / "data/predictions").glob("*.csv"),
             *(ROOT / "data/processed" / name for name in (FACT + ".csv", "Console_Snapshots.csv"))]
    tables = {file.stem: file_table(file) for file in sorted(files)}
    fact = tables[FACT]
    fact["measures"] = measures()
    region_labels = ", ".join(f'{{"{r}", "{c}"}}' for c, r in REGIONS.items())
    tables["Dim_Region"] = import_table("Dim_Region", {"Region": "string", "Region_Key": "string"},
                                        '#table({"Region", "Region_Key"}, {' + region_labels + "})")
    region_columns = {f"{dim}_ID": "int64" for dim in DIMS}
    source = ('Table.Unpivot(Table.SelectColumns(Fact_Game_Sales, {'
              + ", ".join(f'"{c}"' for c in ["Sales_ID", *region_columns, *REGIONS])
              + '}), {' + ", ".join(f'"{c}"' for c in REGIONS) + '}, "Region_Key", "Regional_Sales")')
    tables["Fact_Region_Sales"] = import_table("Fact_Region_Sales", {"Sales_ID": "int64", **region_columns,
                                                "Region_Key": "string", "Regional_Sales": "double"}, source)
    for name, (start, end, step, _) in PARAMETERS.items():
        tables[name] = import_table(name, {"Value": "int64"}, f'Table.FromColumns({{List.Numbers({start}, {(end-start)//step+1}, {step})}}, {{"Value"}})')
    relationships = []
    for fact_name in (FACT, "Fact_Region_Sales"):
        for dim in DIMS:
            key = f"{dim}_ID"
            relationships.append(dict(name=f"{fact_name}_{dim}", fromTable=fact_name, fromColumn=key,
                                      toTable=f"Dim_{dim}", toColumn=key))
    relationships.append(dict(name="Regional_key", fromTable="Fact_Region_Sales", fromColumn="Region_Key",
                              toTable="Dim_Region", toColumn="Region_Key"))
    path = ROOT.as_posix()
    expression = f'"{path}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
    write(MODEL / "definition.pbism", {"version": "4.0", "settings": {}})
    platform_metadata(MODEL, "SemanticModel")
    write(MODEL / "model.bim", dict(name="GamePulse", compatibilityLevel=1601,
          model=dict(culture="en-US", sourceQueryCulture="en-US", defaultPowerBIDataSourceVersion="powerBI_V3",
                     discourageImplicitMeasures=True, tables=list(tables.values()), relationships=relationships,
                     expressions=[dict(name="ProjectRoot", kind="m", expression=expression)],
                     annotations=[dict(name="PBI_QueryOrder", value=json.dumps(["ProjectRoot", *tables]))])))
    query_dir = PBI / "power_query"
    query_dir.mkdir(exist_ok=True)
    for name, table in tables.items():
        (query_dir / f"{name}.m").write_text("\n".join(table["partitions"][0]["source"]["expression"]) + "\n", encoding="utf-8")
    (PBI / "dax_measures.md").write_text("# GamePulse DAX measures\n\nAll historical sales measures use millions of recorded units.\n\n"
        + "\n".join(f'## {m["name"]}\n\n```dax\n{m["name"]} = {m["expression"]}\n```\n' for m in fact["measures"]), encoding="utf-8")
    return tables


def field(table, name, kind="Column"):
    return {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}


def column(table, name):
    return (table, name, "Column")


def value(name):
    return (FACT, name, "Measure")


def literal(v):
    return {"expr": {"Literal": {"Value": v}}}


def report(tables):
    prefix = "item/report/definition/"
    platform_metadata(REPORT, "Report")
    write(PBI / "GamePulse.pbip", schema("pbip/pbipProperties/1.0.0", version="1.0",
                                          artifacts=[dict(report=dict(path=REPORT.name))], settings=dict(enableAutoRecovery=True)))
    write(REPORT / "definition.pbir", schema("item/report/definitionProperties/2.0.0", version="4.0",
                                             datasetReference=dict(byPath=dict(path="../" + MODEL.name))))
    definition = REPORT / "definition"
    write(definition / "version.json", schema(prefix + "versionMetadata/1.0.0", version="2.0.0"))
    theme = dict(name="GamePulse", dataColors=["#8B5CF6", "#22D3EE", "#22C55E", "#F59E0B", "#EC4899", "#3B82F6"],
                 background="#151B2B", foreground="#F8FAFC", tableAccent="#8B5CF6", good="#22C55E", bad="#EF4444",
                 textClasses={"label": {"fontFace": "Segoe UI", "color": "#94A3B8"},
                              "title": {"fontFace": "Segoe UI Semibold", "color": "#F8FAFC"}},
                 visualStyles={"page": {"*": {"background": [{"color": {"solid": {"color": "#0B0F19"}}, "transparency": 0}]}},
                               "*": {"*": {"background": [{"show": True, "color": {"solid": {"color": "#151B2B"}}, "transparency": 0}]}}})
    write(PBI / "theme.json", theme)
    write(REPORT / "StaticResources/RegisteredResources/GamePulse.json", {**theme, "name": "GamePulse.json"})
    write(definition / "report.json", schema(prefix + "report/3.0.0",
          themeCollection=dict(baseTheme=dict(name="CY24SU10", type="SharedResources",
                                               reportVersionAtImport=dict(visual="2.0.0", report="3.0.0", page="2.0.0")),
                               customTheme=dict(name="GamePulse.json", type="RegisteredResources",
                                                reportVersionAtImport=dict(visual="2.0.0", report="3.0.0", page="2.0.0"))),
          resourcePackages=[dict(name="SharedResources", type="SharedResources", items=[
              dict(name="CY24SU10", path="BaseThemes/CY24SU10.json", type="BaseTheme")]),
              dict(name="RegisteredResources", type="RegisteredResources", items=[
                  dict(name="GamePulse.json", path="GamePulse.json", type="CustomTheme")])]))
    pages = []
    page_names = []

    def page(title, subtitle, drillthrough=None):
        page_id = hashlib.sha1(title.encode()).hexdigest()[:20]
        pages.append(page_id)
        page_names.append(title)
        folder = definition / "pages" / page_id
        config = schema(prefix + "page/2.0.0", name=page_id, displayName=title,
                        width=1630, height=968, displayOption="FitToPage")
        if drillthrough:
            drill_field = field(*drillthrough)
            filter_id = "Filter" + page_id
            config["filterConfig"] = {"filters": [dict(name=filter_id, field=drill_field, type="Categorical", howCreated="Drillthrough")]}
            config["pageBinding"] = dict(name="GameDetailsBinding", type="Drillthrough", acceptsFilterContext="None",
                                         parameters=[dict(name="Param_" + filter_id, boundFilter=filter_id, fieldExpr=drill_field)])
        write(folder / "page.json", config)
        header_id = hashlib.sha1((title + " header").encode()).hexdigest()[:20]
        paragraphs = []
        for line, size, color in [(f"GamePulse  /  {title}", "24px", "#F8FAFC"), (subtitle, "14px", "#94A3B8")]:
            paragraphs.append(dict(textRuns=[dict(value=line, textStyle=dict(fontFamily="Segoe UI", fontSize=size, color=color))],
                                   horizontalTextAlignment="left"))
        write(folder / "visuals" / header_id / "visual.json", schema(prefix + "visualContainer/2.0.0", name=header_id,
              position=dict(x=210, y=18, width=1400, height=60, z=0, tabOrder=0),
              visual=dict(visualType="textbox", objects=dict(general=[dict(properties=dict(paragraphs=paragraphs))]),
                          visualContainerObjects=dict(background=[dict(properties=dict(show=literal("false")))]))))
        return folder

    def visual(folder, title, kind, area, roles, sort=None, objects=None):
        visual_id = hashlib.sha1(title.encode()).hexdigest()[:20]
        index = len(list(folder.glob("visuals/*/visual.json"))) + 1
        x, y, w, h = area
        query_state = {}
        for role, bindings in roles.items():
            projections = []
            for table, name, binding_type in bindings:
                assert name in {v["name"] for v in tables[table]["columns" if binding_type == "Column" else "measures"]}, (table, name)
                projections.append(dict(field=field(table, name, binding_type), queryRef=f"{table}.{name}", nativeQueryRef=name, active=True))
            query_state[role] = dict(projections=projections)
        query = dict(queryState=query_state)
        if sort:
            binding, direction = sort
            query["sortDefinition"] = dict(sort=[dict(field=field(*binding), direction=direction)])
        properties = dict(show=literal("true"), text=literal("'" + title.replace("'", "''") + "'"),
                          fontColor={"solid": {"color": literal("'#F8FAFC'")}}, fontSize=literal("13D"))
        padding = {side: literal("8D") for side in ("top", "bottom", "left", "right")}
        write(folder / "visuals" / visual_id / "visual.json", schema(prefix + "visualContainer/2.0.0",
            name=visual_id, position=dict(x=x + 190, y=y + 68, width=w, height=h, z=index * 1000, tabOrder=index * 1000),
            visual=dict(visualType=kind, query=query, drillFilterOtherVisuals=True,
                        visualContainerObjects=dict(title=[dict(properties=properties)], padding=[dict(properties=padding)]),
                        **({"objects": objects} if objects else {}))))

    def chart(folder, title, kind, area, category, *values, legend=None, ranked=False, secondary=None):
        roles = {"Category": [category], "Y": list(values)}
        if legend:
            roles["Series"] = [legend]
        if secondary:
            roles["Y2"] = [secondary]
        visual(folder, title, kind, area, roles, (values[0], "Descending") if ranked else None)

    def grid(folder, title, area, *bindings, sort=None):
        visual(folder, title, "tableEx", area, {"Values": bindings}, (sort, "Descending") if sort else None)

    def button(folder, label, y, order, action, target=None, active=False):
        visual_id = hashlib.sha1((folder.name + label).encode()).hexdigest()[:20]
        link = dict(show=literal("true"), type=literal(f"'{action}'"))
        if target:
            link["navigationSection"] = literal(f"'{target}'")
        def state(properties):
            return dict(properties=properties, selector=dict(id="default"))

        def color(hex_color):
            return {"solid": {"color": literal(f"'{hex_color}'")}}

        objects = {
            "text": [dict(properties=dict(show=literal("true"))),
                     state(dict(text=literal(f"'{label}'"), fontSize=literal("12D"),
                                fontColor=color("#F8FAFC"), horizontalAlignment=literal("'center'")))],
            "icon": [dict(properties=dict(show=literal("false")))],
            "fill": [dict(properties=dict(show=literal("true"))),
                     state(dict(fillColor=color("#5530A1" if active else "#151B2B")))],
            "outline": [dict(properties=dict(show=literal("false")))],
        }
        containers = {k: [dict(properties=dict(show=literal("false")))] for k in ("background", "border")}
        containers["visualLink"] = [dict(properties=link)]
        write(folder / "visuals" / visual_id / "visual.json", schema(prefix + "visualContainer/2.0.0",
              name=visual_id, position=dict(x=20, y=y, width=165, height=48, z=order, tabOrder=order),
              howCreated="InsertVisualButton", visual=dict(visualType="actionButton", objects=objects,
              visualContainerObjects=containers, drillFilterOtherVisuals=True)))

    def slicer(folder, title, area, binding, single=False, search=False):
        objects = {"data": [dict(properties={"mode": literal("'Basic'")})]}
        if single:
            objects["selection"] = [dict(properties={"singleSelect": literal("true")})]
        if search:
            objects["general"] = [dict(properties={"selfFilterEnabled": literal("true")})]
        visual(folder, title, "slicer", area, {"Values": [binding]}, objects=objects)

    def cards(folder, bindings, y=20):
        width = (1400 - (len(bindings) - 1) * 12) // len(bindings)
        for index, label in enumerate(bindings):
            visual(folder, label, "cardVisual", (20 + index * (width + 12), y, width, 100), {"Data": [value(label)]})

    def scatter(folder, title, area, detail, x, y, size=None):
        roles = {"Category": [detail], "X": [x], "Y": [y]}
        if size:
            roles["Size"] = [size]
        visual(folder, title, "scatterChart", area, roles)

    genre = column("Dim_Genre", "Genre")
    platform = column("Dim_Platform", "Platform")
    game = column("Dim_Game", "Name")
    publisher = column("Dim_Publisher", "Publisher")
    year = column("Dim_Year", "Release_Year")
    region = column("Dim_Region", "Region")
    developer = column("Dim_Developer", "Developer")
    global_sales = value("Global Sales")
    regional_sales = value("Regional Sales")
    p = page("Executive Overview", "Historical sales in millions of units. Cohorts group cumulative recorded sales by release year.")
    cards(p, ["Global Sales", "Unique Games", "Releases", "Publishers", "Platforms", "Average Sales"])
    cards(p, ["Leading Game", "Leading Genre", "Leading Platform", "Leading Region"], 132)
    chart(p, "Recorded sales by release cohort", "lineChart", (20,244,910,308), year, value("Cohort Sales"), secondary=value("Cohort YoY"))
    chart(p, "Top 10 games by global sales", "clusteredBarChart", (942,244,478,636), game, value("Top 10 Game Sales"), ranked=True)
    chart(p, "Global sales by genre", "clusteredBarChart", (20,564,448,316), genre, global_sales, ranked=True)
    chart(p, "Recorded sales by region", "clusteredBarChart", (480,564,450,316), region, regional_sales, ranked=True)

    p = page("Regional Intelligence", "North America, Europe, Japan and Other. Shares use the recorded regional total.")
    slicer(p, "Region", (20,20,220,210), region)
    chart(p, "Regional sales by release cohort", "lineChart", (252,20,1168,395), year, value("Regional Cohort Sales"), legend=region)
    chart(p, "Platform mix by region", "barChart", (20,427,690,453), platform, regional_sales, legend=region, ranked=True)
    visual(p, "Genre by region (million units)", "pivotTable", (722,427,698,453),
           dict(Rows=[genre], Columns=[region], Values=[regional_sales, value("Regional Share")]))
    grid(p, "Scope", (20,242,220,173), region, regional_sales)

    p = page("Platform Intelligence", "Select a platform to inspect its sales by release cohort and average sales per release.")
    slicer(p, "Platforms", (20,20,270,350), platform)
    chart(p, "Platform lifecycle by release cohort", "lineChart", (302,20,1118,350), year, value("Cohort Sales"), legend=platform)
    chart(p, "Platform sales", "clusteredBarChart", (20,382,620,498), platform, global_sales, ranked=True)
    grid(p, "Platform economics", (652,382,768,498), platform, global_sales, value("Platform Share"), value("Platform Rank"), value("Releases"), value("Average Sales"))

    p = page("Genre Intelligence", "Compare release volume with average sales per release. Bubble size represents total recorded sales.")
    scatter(p, "Release volume and average sales by genre", (20,20,680,420), genre, value("Releases"), value("Average Sales"), global_sales)
    chart(p, "Genre demand by cohort", "lineChart", (712,20,708,420), year, value("Cohort Sales"), legend=genre)
    grid(p, "Genre opportunity and competition", (20,452,1400,428), genre, global_sales, value("Genre Share"), value("Genre Rank"),
         value("Releases"), value("Average Sales"), value("Bestseller Share"))

    p = page("Publisher and Developer", "Sort the Pareto table by global sales to see how quickly recorded publisher shares accumulate.")
    cards(p, ["Publishers", "Publisher Concentration"])
    chart(p, "Publisher portfolio sales", "clusteredBarChart", (20,132,690,390), publisher, global_sales, ranked=True)
    grid(p, "Publisher share, Pareto and title dependency", (722,132,698,748), publisher, global_sales,
         value("Publisher Rank"), value("Publisher Share"), value("Publisher Pareto"), value("Publisher Top Game Share"), sort=global_sales)
    grid(p, "Developer performance", (20,534,690,346), developer, global_sales, value("Releases"), value("Average Sales"))

    p = page("Game Explorer", "Select one or more titles, or drill through from a title on the overview page.", drillthrough=game)
    slicer(p, "Game title", (20,20,270,390), game, search=True)
    slicer(p, "Platform", (20,422,270,458), platform)
    grid(p, "Game-platform comparison", (302,20,1118,510), game, platform, year, publisher, developer, genre,
         global_sales, value("Game Rank"), value("Genre Rank"), value("Platform Rank"), value("Critic Average"), value("User Average"), sort=global_sales)
    chart(p, "Regional sales by game", "barChart", (302,542,1118,338), game, regional_sales, legend=region, ranked=True)

    p = page("Ratings and Sales", "Score averages use available reviews. Correlations are calculated at release level and describe association.")
    cards(p, ["Critic Sales Correlation", "User Sales Correlation", "Review Coverage", "Score Gap"])
    scatter(p, "Critic score vs sales by title", (20,132,690,440), game, value("Critic Average"), global_sales, value("Releases"))
    scatter(p, "User score vs sales by title", (722,132,698,440), game, value("User Average"), global_sales, value("Releases"))
    grid(p, "Ratings and commercial outcomes by genre", (20,584,1400,296), genre,
         value("Critic Average"), value("User Average"), value("Review Coverage"), value("Score Gap"), global_sales)

    p = page("Predictive Analytics", "Held-out release estimates and historical cohort backtests. Sales errors are in millions of units.")
    ev = lambda key: column("Model_Evaluation", key)
    pred = lambda key: column("Predictions", key)
    cm = lambda key: column("Confusion_Matrix", key)
    grid(p, "Held-out model performance, 2014–2016", (20,20,1400,220), *(ev(k) for k in
         ["Task", "Model", "Selected", "Test_Releases", "MAE", "RMSE", "R2", "Accuracy", "Precision", "Recall", "F1"]))
    chart(p, "Chronological release-cohort backtest", "lineChart", (20,252,710,340),
          column("Cohort_Backtest", "Year"), value("Actual Cohort Sales"), value("Naive Backtest"), value("Trend Backtest"))
    visual(p, "Confusion matrix by classifier", "pivotTable", (742,252,678,340),
           dict(Rows=[cm("Model"), cm("Actual")], Columns=[cm("Predicted")], Values=[value("Confusion Releases")]))
    grid(p, "K-means segments and regional mix", (20,604,710,156), *(column("Segments", k) for k in
         ["Segment", "Releases", "Average_Global_Sales", *REGIONS]))
    grid(p, "Selected model outputs by release", (742,604,678,156), *(pred(k) for k in
         ["Name", "Release_Year", "Global_Sales", "Predicted_Global_Sales", "Sales_Tier", "Predicted_Sales_Tier"]))
    grid(p, "2016 historical forecast replay", (20,772,710,108),
         column("Cohort_Forecast", "Year"), column("Cohort_Forecast", "Method"), value("Release Cohort Forecast"))
    grid(p, "Held-out feature importance", (742,772,678,108),
         *(column("Feature_Importance", k) for k in ["Model", "Feature", "Importance"]))

    p = page("Launch Strategy Simulator", "Hypothetical USD scenarios. Best and worst cases vary volume by 25%. Market selections filter the historical chart.")
    for index, (name, label) in enumerate(zip(PARAMETERS, ["Assumed unit volume", "Selling price (USD)",
          "Development budget (USD)", "Marketing budget (USD)", "Distribution fee (%)"])):
        slicer(p, label, (20 + index * 282, 20, 270, 280), column(name, "Value"), single=True)
    cards(p, ["Estimated Gross", "Estimated Net", "Estimated Profit", "Break-even Units", "ROI"], 312)
    cards(p, ["Worst Case Profit", "Best Case Profit"], 424)
    for index, (title, binding) in enumerate([("Historical genre", genre), ("Historical platform", platform),
                                             ("Historical publisher", publisher), ("Target region context", region)]):
        slicer(p, title, (20 + index * 222, 536, 210, 344), binding)
    chart(p, "Historical context for selected market", "clusteredBarChart", (908,536,512,344), region, regional_sales)

    p = page("Console Source Comparison", "PS4 and Xbox One snapshots are compared independently of the main dataset and its totals.")
    snap = lambda key: column("Console_Snapshots", key)
    cards(p, ["Snapshot Sales", "Matched Snapshot Sales", "Matched 2016 Sales"])
    slicer(p, "Snapshot platform", (20,132,230,210), snap("Platform"))
    slicer(p, "Source match", (20,354,230,250), snap("Snapshot_Status"))
    chart(p, "Snapshot and 2016 sales for matched releases", "clusteredColumnChart", (262,132,1158,310),
          snap("Platform"), value("Matched Snapshot Sales"), value("Matched 2016 Sales"))
    grid(p, "Console records and exact title-platform-year matches", (262,454,1158,426),
         *(snap(k) for k in ["Name", "Platform", "Release_Year", "Snapshot_Status", "Global_Sales", "Global_Sales_2016"]))

    nav_labels = ["Overview", "Regions", "Platforms", "Genres", "Publishers", "Game Explorer", "Ratings",
                  "Predictive Models", "Launch Simulator", "Console Sources"]
    clearable = {"Regional Intelligence", "Platform Intelligence", "Game Explorer", "Launch Strategy Simulator", "Console Source Comparison"}
    for page_id, title in zip(pages, page_names):
        folder = definition / "pages" / page_id
        for index, (target_id, label) in enumerate(zip(pages, nav_labels)):
            button(folder, label, 88 + 56 * index, index + 1, "PageNavigation", target_id, target_id == page_id)
        if title in clearable:
            button(folder, "Clear slicers", 672, 11, "ClearAllSlicers")
        if title == "Game Explorer":
            button(folder, "Back", 728, 12, "Back")
    write(definition / "pages/pages.json", schema(prefix + "pagesMetadata/1.0.0", pageOrder=pages, activePageName=pages[0]))
    print(f"Built {len(tables)} model tables, {len(pages)} pages and {len(list(definition.glob('pages/*/visuals/*/visual.json')))} visuals")


if __name__ == "__main__":
    report(model())
