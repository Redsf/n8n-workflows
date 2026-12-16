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
7. **Analyze Pricing Gap** (Code) parses the shopping results, computes the lowest and average competitor price, calculates the percentage gap against `yourPrice`, classifies severity (`ok` / `warning` at ±10% / `critical` at ±20%), and suggests a price 3% below the lowest competitor.
8. **Save Result to Memory** (Code) appends each product's analysis to workflow static data so results accumulate across the loop.
9. **Log to Price History Sheet** (Google Sheets append) records every analyzed product — including ones marked "ok" — to a historical pricing log.
10. **Price Far Off?** sends products with `severity != "ok"` to the alert; all others go straight to the next product.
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

## Error handling

There is no dedicated error-handling branch (no Error Trigger or retry/notify-on-failure logic) in this workflow — a failed HTTP call to SearchAPI or a malformed sheet row will fail the run rather than degrade gracefully. Consider adding continue-on-fail to **Search Google Shopping Prices** so one bad product doesn't stop the whole batch.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0["Clear Memory and Normalize Columns<br/><small>code</small>"]
    N1["Loop Through Each Product<br/><small>splitInBatches</small>"]
    N2["Prepare Search Query<br/><small>code</small>"]
    N3["Search Google Shopping Prices<br/><small>httpRequest</small>"]
    N4["Analyze Pricing Gap<br/><small>code</small>"]
    N5["Save Result to Memory<br/><small>code</small>"]
    N6["Send Slack Pricing Alert<br/><small>slack</small>"]
    N7["Continue to Next Product<br/><small>noOp</small>"]
    N8["Build Daily Summary Report<br/><small>code</small>"]
    N9["Email Daily Report<br/><small>gmail</small>"]
    N10["Get Products<br/><small>googleSheets</small>"]
    N11["Post Daily Summary<br/><small>slack</small>"]
    N12["Log to Price History Sheet<br/><small>googleSheets</small>"]
    N13(["Schedule Trigger<br/><small>scheduleTrigger</small>"])
    N14{{"Price Far Off?<br/><small>if</small>"}}
    N0 --> N1
    N1 -->|done| N8
    N1 -->|loop| N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N12
    N6 --> N7
    N7 --> N1
    N8 --> N9
    N8 --> N11
    N10 --> N0
    N12 --> N14
    N13 --> N10
    N14 -->|true| N6
    N14 -->|false| N7

    class N13 trigger
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
