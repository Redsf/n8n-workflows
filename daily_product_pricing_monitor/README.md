# Daily Product Pricing Monitor

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A scheduled competitive-pricing watchdog that reads a product catalog from Google Sheets, looks up live competitor prices for each item via Google Shopping, flags products that are priced too high or too low against the market, and sends a daily summary report by Slack and email.

Built for e-commerce and retail teams who need to catch pricing drift against competitors every morning without manually shopping around for every SKU.

## What it does

1. **Schedule Trigger** runs daily at 8 AM.
2. **Get Products** (Google Sheets) reads the full product catalog.
3. **Clear Memory and Normalize Columns** (Code) resets the workflow's accumulated pricing results and normalizes inconsistent column names (`product_name`/`Product Name`/`name`, etc.) into a consistent shape: `productName`, `yourPrice`, `sku`, `category`, `brand`.
4. **Loop Through Each Product** (Split In Batches) processes the catalog one product at a time, looping back after each product is logged, and routing to the summary step once the batch is exhausted.
5. **Prepare Search Query** (Code) builds a search string from brand, product name and SKU.
6. **Search Google Shopping Prices** (HTTP Request to SearchAPI.io's `google_shopping` engine) fetches live competitor listings for that query.
7. **Analyze Pricing Gap** (Code) parses the shopping results, computes the lowest and average competitor price, calculates the percentage gap against `yourPrice`, classifies severity (`ok` / `warning` at ±10% / `critical` at ±20%, or `no data` when no price was found), and suggests a price 3% below the lowest competitor.
8. **Save Result to Memory** (Code) appends each product's analysis to workflow static data so results accumulate across the loop.
9. **Log to Price History Sheet** (Google Sheets append) records every analyzed product — including ones marked "ok" — to a historical pricing log.
10. **Price Far Off?** sends products marked `warning` or `critical` to the alert; all others go straight to the next product.
11. **Send Slack Pricing Alert** posts a per-product alert (your price, lowest competitor, gap %, suggested price) to a Slack channel.
12. **Continue to Next Product** (NoOp) loops back to **Loop Through Each Product** for the next item.
13. Once all products are processed, **Build Daily Summary Report** (Code) reads the full accumulated results from static data and builds both an HTML report table (color-coded by severity) and a condensed Slack summary message.
14. **Email Daily Report** (Gmail) sends the HTML report.
15. **Post Daily Summary** (Slack) posts the condensed summary to a general channel.

## Setup (about 15 minutes)

1. **Google Sheets** — connect Google Sheets OAuth2 in **Get Products** (catalog, ID `REPLACE_WITH_SPREADSHEET_ID`) and **Log to Price History Sheet** (history log, ID `REPLACE_WITH_SPREADSHEET_ID`). Replace both spreadsheet IDs with your own sheets.
2. **SearchAPI.io** — create a Query Auth credential named `api_key` with your key and select it on **Search Google Shopping Prices**.
3. **Slack** — connect Slack OAuth2 in **Send Slack Pricing Alert** (channel `pricing-alerts`, ID `REPLACE_WITH_SLACK_CHANNEL_ID`) and **Post Daily Summary** (channel `all-general-all-department`, ID `REPLACE_WITH_SLACK_CHANNEL_ID`). Update both channel IDs to your own workspace.
4. **Gmail** — connect Gmail OAuth2 in **Email Daily Report** and replace the hardcoded recipient `alerts@example.com` with your real distribution address.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Error handling

- **Search Google Shopping Prices** tries up to three times. If it still fails, or finds no prices, the product is marked **No data** in the report instead of **OK**, and the next product is still checked.
- Any other failure stops the run and your error workflow tells you.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
