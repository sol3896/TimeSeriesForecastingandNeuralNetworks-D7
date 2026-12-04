# MSFT Power BI report

Open `MSFT.pbip` in Power BI Desktop. Keep the `.Report` and `.SemanticModel` folders beside the project file. The report has two pages covering the history and forecast range, and the comparison between methods and walk-forward errors. Select **Refresh** after opening a fresh checkout to load the embedded tables.

The [final D7 demo](https://drive.google.com/file/d/1rheODp1S7qk8JBJdqwbKl-cF-2ijC3UE/view?usp=drive_link) runs 2 minutes and 3 seconds and is available without signing in. Use this link for submission.

The semantic model embeds the CSV snapshot so it can open without a connection to the original machine. To update it, restart and run Notebook 7, close the project in Power BI Desktop, then run `python powerbi/build_report.py` from the repository root and reopen the project. Refresh in Power BI Desktop if the model still shows a cached snapshot.

The report uses historical adjusted closes in USD through 9 November 2026. The projection uses 63 business weekdays and pointwise 10th–90th percentile bounds.

The no-change benchmark had the lowest dollar RMSE at all four horizons. Direct ARX improved squared return error slightly at 5, 21, and 63 sessions, but none of those gains was statistically significant in the Diebold–Mariano tests. Gradient boosting’s nominal 80% range covered about 77% of next-day closes and 53% at 63 sessions. That coverage suggests the quarter-ahead range is too narrow for an 80% interpretation.
