# WooCommerce Order Support Agent

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Customers ask about their order on your store's chat widget or contact form. The workflow checks that the email they give matches the order, then either answers from the real order data (status, items, tracking) or hands refunds, complaints and changes to a person on Slack.

Built for WooCommerce stores that get the same "where's my order?" questions all day, and want them answered instantly without ever showing one customer another customer's order.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own WooCommerce, Slack, Google Sheets and Claude accounts.

## What it does

1. **Order Help Request** (Webhook) receives `order_number`, `email` and `message` from the store.
2. **Check Request** (Code node) cleans the input and lists anything missing. **Request Complete?** sends incomplete requests to **Ask for Missing Details**, which asks the customer for exactly what's missing.
3. **Fetch Order** (WooCommerce) loads the order, retrying up to 3 times. If it doesn't exist, **Order Not Found** replies.
4. **Match Customer** (Code node) compares the email with the order's billing email and builds a short fact sheet: status, dates, items, total, shipping method and tracking. Phone numbers, addresses and payment details are left out, so they never reach the AI.
5. **Email Matches Order?** stops anyone who isn't the buyer. **Cannot Verify Customer** gives the same reply as "not found", so nobody can test which order numbers exist.
6. **Sort the Question** (AI text classifier, Claude) puts the message in one of five groups:
   - *order status*, *delivery problem* or *other* → **Write Order Answer** (Claude) replies using only the fact sheet, and **Send Answer** returns it. If the facts don't answer the question, it says so instead of guessing.
   - *change or cancel* or *refund or complaint* → **Hand to Support Team** posts the case to Slack, and **Confirm Handover** tells the customer a person will email them within one business day.
7. **On Workflow Error** (Error Trigger) → **Describe Failure** (Code node) → **Alert Ops on Slack** and **Log Failure** (Google Sheets), so a failure never goes unnoticed.

## Sample request

```bash
curl -X POST https://YOUR-N8N/webhook/order-help \
  -H 'Content-Type: application/json' \
  -d '{"order_number": "1042", "email": "jane.doe@example.com", "message": "Has my order shipped yet?"}'
```

Sample reply (from a test run with sample order data):

```json
{ "reply": "Hi Jane, yes, your order #1042 has shipped. It went out with Royal Mail Tracked 48 on 2026-11-23, and your tracking number is RM123456789GB. You can follow it here: https://www.royalmail.com/track-your-item#/tracking-results/RM123456789GB. I don't have a confirmed delivery date in the order details, so the tracking link is the best place to see the latest status." }
```

## Setup (about 15 minutes)

1. **WooCommerce**: in WordPress go to **WooCommerce → Settings → Advanced → REST API**, create a key with *Read* access, and connect it on **Fetch Order**.
2. **Claude**: connect an Anthropic account on **Claude (Sorting)** and **Claude (Answer)**.
3. **Slack**: connect an account on **Hand to Support Team** and **Alert Ops on Slack**, and set your own channels (currently `customer-support` and `ops-alerts`).
4. **Google Sheets**: on **Log Failure**, replace `REPLACE_WITH_SPREADSHEET_ID` with a sheet that has an `Error Log` tab.
5. **Tracking**: tracking numbers come from the WooCommerce Shipment Tracking extension (`_wc_shipment_tracking_items`). Without it, answers still cover status, items and dates.
6. **Your store**: send the chat widget or contact form to the production webhook URL, then activate the workflow.

## Design choices

- **Verify before answering.** The order is only used after the email matches, and failed checks get the same reply as "not found".
- **Facts in, answer out.** The AI gets a small fact sheet, not the raw order, and is told never to guess.
- **People handle money and complaints.** Refunds, changes and complaints always go to a human; the AI never promises anything.
- **Errors in the same workflow.** Slack alert plus a log row on every failure.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart LR
    subgraph G0 ["Order Help Request / Cannot Verify Customer / Ask for Missing Details / Order Not Found / Confirm Handover / Send Answer"]
        N0(["Order Help Request<br/><small>webhook</small>"])
        N1["Check Request<br/><small>code</small>"]
        N2{{"Request Complete?<br/><small>if</small>"}}
        N3["Fetch Order<br/><small>wooCommerce</small>"]
        N4["Match Customer<br/><small>code</small>"]
        N5{{"Email Matches Order?<br/><small>if</small>"}}
        N6{{"Sort the Question<br/><small>textClassifier</small>"}}
        N7["Claude (Sorting)<br/><small>lmChatAnthropic</small>"]
        N8(["Cannot Verify Customer<br/><small>respondToWebhook</small>"])
        N9(["Ask for Missing Details<br/><small>respondToWebhook</small>"])
        N10(["Order Not Found<br/><small>respondToWebhook</small>"])
        N11["Write Order Answer<br/><small>chainLlm</small>"]
        N12["Claude (Answer)<br/><small>lmChatAnthropic</small>"]
        N13["Hand to Support Team<br/><small>slack</small>"]
        N14(["Confirm Handover<br/><small>respondToWebhook</small>"])
        N15(["Send Answer<br/><small>respondToWebhook</small>"])
    end
    subgraph G1 ["Error handling"]
        N16(["On Workflow Error<br/><small>errorTrigger</small>"])
        N17["Describe Failure<br/><small>code</small>"]
        N18["Alert Ops on Slack<br/><small>slack</small>"]
        N19["Log Failure<br/><small>googleSheets</small>"]
    end
    N0 --> N1
    N1 --> N2
    N2 -->|true| N3
    N2 -->|false| N9
    N3 -->|success| N4
    N3 -->|error| N10
    N4 --> N5
    N5 -->|true| N6
    N5 -->|false| N8
    N6 -->|order_status| N11
    N6 -->|delivery_problem| N11
    N6 -->|change_or_cancel| N13
    N6 -->|refund_or_complaint| N13
    N6 -->|other| N11
    N11 --> N15
    N13 --> N14
    N16 --> N17
    N17 --> N18
    N17 --> N19
    N7 -.languageModel.-> N6
    N12 -.languageModel.-> N11

    class N0,N8,N9,N10,N14,N15 trigger
    class N16 errorPath
    class N7,N12 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
