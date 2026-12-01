# Power BI report guide

Import `outputs/monthly_summary.csv`, `outputs/channel_summary.csv`, and `outputs/model_metrics.csv` as separate tables. The monthly and channel tables have different aggregation grains. Create cards for total transaction count and transaction value from one reporting table. Add a time-series chart using month and transaction count, a channel bar chart and model evaluation cards. Import confusion_matrix.csv for a matrix visual.

Example DAX measure: `Transactions = SUM(monthly_summary[transactions])`.

The CSVs and browser dashboard are included. Power BI Desktop setup and a PBIX workbook have not been verified.
