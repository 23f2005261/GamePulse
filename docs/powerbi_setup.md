# Power BI setup

1. Keep the `powerbi` and `data` folders under the same project root. Use a current version of [Power BI Desktop](https://www.microsoft.com/en-us/download/details.aspx?id=58494) with support for Power BI Projects and enhanced report format (PBIR). Enable those features under **File → Options and settings → Options → Preview features** if your version exposes them there.
2. Open `powerbi/GamePulse.pbip`. The shortcut loads the adjacent report and semantic model folders.
3. If the project moved, update **Home → Transform data → Edit parameters → ProjectRoot** to the full directory containing `data` and `powerbi`. Alternatively, run `python src/build_powerbi.py` from the moved source before opening Desktop. Regeneration replaces the definitions authored by the script.
4. Select **Refresh** and apply local-file permissions if prompted. The model reads the bundled CSVs and Power Query unpivots the regional fact.
5. On Executive Overview, verify **8,917.87 million** global units, **16,716 releases** and Wii Sports as the leading title. On Regional Intelligence verify **8,913.63 million** regional units. The two totals are preserved as reported.
6. Choose Japan in the region slicer and confirm that the regional visuals change. In Executive Overview, right-click a top title and choose **Drill through → Game Explorer**. Verify the title in the detail table and clear the drill-through filter to resume title comparisons.
7. Open Launch Strategy Simulator. Default assumptions give **$30 million gross**, **$21 million net**, **$6 million profit**, **357,143 break-even units** and **40% ROI**. Select another price and check that the revenue and break-even cards change.

Refresh, rendering and interactive behavior need a Desktop smoke test. The generated project has no cached dataset and needs its adjacent CSV files.
