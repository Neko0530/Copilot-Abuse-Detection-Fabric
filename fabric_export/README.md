# Fabric export

These are the files exactly as they exist in my Microsoft Fabric workspace (Bank Marketing), downloaded on 10 Dec 2026.

| File | What it is |
|---|---|
| `nb_copilot_abuse_simple.ipynb` | The final beginner notebook (download, load, simulate, Spark SQL detection). The `code/` folder has the same steps as separate files. |
| `nb_copilot_abuse_load.ipynb` | My first, more advanced version, kept for reference. It was replaced by the simple one. |
| `Copilot_Abuse_Detection_Dashboard.pbix` | The 3-page Power BI report (Overview, Investigation, Account Detail). |

The `.pbix` file is a **live-connected** copy downloaded from the Power BI service. It holds the report pages and visuals but no data: it connects to the published semantic model, so it opens in Power BI Desktop only for someone signed in with access to that Fabric workspace. Fabric does not allow an offline copy with data for Direct Lake models. The model itself is in `code/model.tmdl`.
