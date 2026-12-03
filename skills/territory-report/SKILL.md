---
name: territory-report
description: "Analyze Jane Peacock’s book of business from the live Chinook database and save a grounded Markdown territory report plus a chart."
---

# Territory Report Playbook

Jane's territory is exactly `Customer.SupportRepId = 3`.

## Required metrics

Ask `chinook-analyst` for SQL-grounded values:

1. customer count and countries represented;
2. lifetime invoice count and revenue;
3. current 12-month revenue versus the preceding 12 months, using the latest InvoiceDate in the
   database as the report anchor (the sample dataset is historical);
4. top five customers by lifetime revenue;
5. top five genres by revenue for Jane's customers;
6. customers with no invoices, if any.

Require the analyst to return the exact anchor date, SQL queries, and compact result tables.

## Deliverables

1. Use `render_chart` to create `/outputs/territory_chart.png`, normally charting the top five
   customers or genres by revenue.
2. Write `/outputs/territory_report-YYYY-MM-DD.md` with an executive summary, metric table,
   period comparison, top customers, genre mix, risks/opportunities, methodology, and chart link.
3. Recommendations must be clearly identified as interpretations of the database results.
4. Do not claim real-time performance; state the maximum InvoiceDate used as the data cutoff.
