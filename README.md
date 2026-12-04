# GamePulse

**Global Video Game Sales & Market Intelligence** is a Power BI portfolio project built from three supplied historical data exports. The report covers market, platform, genre and publisher performance, game comparisons, review associations, model evaluation and hypothetical launch economics.

## Open the report

Open [GamePulse.pbip](powerbi/GamePulse.pbip) in Power BI Desktop, then select **Refresh**. See the [setup guide](docs/powerbi_setup.md) for moving the project, refreshing file sources and checking the results.

The generated PBIP and PBIR definitions were checked against Microsoft’s public schemas and their field bindings were checked against the model. Desktop rendering, refresh and interaction testing require Power BI Desktop.

## Reproduce the project

The three original CSVs are in `data/raw`. Python writes the cleaned releases, dimensions, source audit and console comparison to `data/processed`. Model evaluation and held-out predictions are under `data/predictions`.

```powershell
python -m pip install -r requirements.txt
python src/preprocessing.py
python src/train_models.py
python src/build_powerbi.py
python src/validate_project.py
python src/query_sql.py
```

Use `python src/validate_project.py --schemas` for online validation against Microsoft’s PBIP and PBIR schemas. Run the notebooks in numerical order to review the intermediate results, or rebuild and execute them with `python src/build_notebooks.py --execute`. To score a new CSV, supply `Platform,Genre,Publisher,Release_Year` and execute `python src/generate_predictions.py candidates.csv estimates.csv`.

## Documentation

- [Findings and model results](docs/business_insights.md)
- [Architecture and provenance](docs/architecture.md)
- [Data dictionary](docs/data_dictionary.md)
- [Data model and relationships](docs/data_model.md)
- [Report layout and controls](powerbi/report_layout.md)
- [DAX measures](powerbi/dax_measures.md)

## Portfolio description

Built a 10-page Power BI market intelligence report on 16,716 historical video game releases. Modeled release and regional sales in a shared-dimension star schema, created DAX measures for market share and publisher concentration, compared chronologically validated scikit-learn models, and designed a parameter-driven launch simulator.
