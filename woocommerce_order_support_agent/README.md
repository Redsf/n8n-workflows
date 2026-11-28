# WooCommerce Order Support Agent

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Customers ask about their order on your store's chat widget or contact form. The workflow checks that the email they give matches the order, then either answers from the real order data (status, items, tracking) or hands refunds, complaints and changes to a person on Slack.

Built for WooCommerce stores that get the same "where's my order?" questions all day, and want them answered instantly without ever showing one customer another customer's order.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Order Help Request** (Webhook) receives `order_number`, `email` and `message`, and **Support Settings** (Set) holds your store name, support channel and standard replies.
2. **Normalize Request** (Set) cleans the fields. **Valid Request?** (If) needs all three, sending incomplete requests to **Ask for Missing Details** (400), which names exactly what's missing.
3. **Fetch Order** (WooCommerce, retries 3 times) loads the order; if it doesn't exist, **Order Not Found** replies.
4. **Build Order Facts** (Code) checks the email against the order's billing email and builds a short fact sheet (status, dates, items, total, shipping, tracking). Phone, address and payment details never reach the AI. **Email Matches Order?** (If) gives strangers the same reply as "not found" via **Cannot Verify Customer**.
5. **Sort the Question** (Text Classifier with **Claude Sorting Model**):
   - order status, delivery problem or other → **Write Answer with AI** (Basic LLM Chain with **Claude Answer Model**, facts only) → **Send Answer**
   - change or cancel, refund or complaint → **Hand to Support Team** (Slack) → **Confirm Handover**

## Sample request

```bash
curl -X POST https://YOUR-N8N/webhook/order-help \
  -H 'Content-Type: application/json' \
  -d '{"order_number": "1042", "email": "jane.doe@example.com", "message": "Has my order shipped yet?"}'
```

Sample reply (from a test run with sample order data):

```json
{ "reply": "Hi Jane! Yes, your order #1042 (1 x Wool Throw Blanket) has shipped. It went out on 2026-11-23 via Royal Mail Tracked 48, and your tracking number is RM123456789GB. I don't have a tracking link on file, but you can enter that number on the Royal Mail website to see where your parcel is." }
```

## Setup (about 15 minutes)

1. **Support Settings** — set your store name, Slack channel, follow-up promise and the not-found reply.
2. **WooCommerce** — in WordPress go to *WooCommerce → Settings → Advanced → REST API*, create a *Read* key, and connect it on **Fetch Order**.
3. **Anthropic** — connect an account on **Claude Sorting Model** and **Claude Answer Model**.
4. **Slack** — connect an account on **Hand to Support Team**.
5. **Tracking** — tracking numbers come from the WooCommerce Shipment Tracking extension (`_wc_shipment_tracking_items`). Without it, answers still cover status, items and dates.
6. Point your chat widget or contact form at the production webhook URL, then activate.
7. **Error handling:** import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Verify before answering.** The order is only used after the email matches, and failed checks get the same reply as "not found".
- **Facts in, answer out.** The AI gets a small fact sheet, not the raw order, and is told never to guess.
- **People handle money and complaints.** Refunds, changes and complaints always go to a human.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Order Help Request<br/><small>webhook</small>"])
    N1["Support Settings<br/><small>set</small>"]
    N2["Normalize Request<br/><small>set</small>"]
    N3{{"Valid Request?<br/><small>if</small>"}}
    N4["Fetch Order<br/><small>wooCommerce</small>"]
    N5["Build Order Facts<br/><small>code</small>"]
    N6{{"Email Matches Order?<br/><small>if</small>"}}
    N7{{"Sort the Question<br/><small>textClassifier</small>"}}
    N8["Claude Sorting Model<br/><small>lmChatAnthropic</small>"]
    N9(["Cannot Verify Customer<br/><small>respondToWebhook</small>"])
    N10(["Ask for Missing Details<br/><small>respondToWebhook</small>"])
    N11(["Order Not Found<br/><small>respondToWebhook</small>"])
    N12["Write Answer with AI<br/><small>chainLlm</small>"]
    N13["Claude Answer Model<br/><small>lmChatAnthropic</small>"]
    N14["Hand to Support Team<br/><small>slack</small>"]
    N15(["Confirm Handover<br/><small>respondToWebhook</small>"])
    N16(["Send Answer<br/><small>respondToWebhook</small>"])
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 -->|true| N4
    N3 -->|false| N10
    N4 -->|success| N5
    N4 -->|error| N11
    N5 --> N6
    N6 -->|true| N7
    N6 -->|false| N9
    N7 -->|order_status| N12
    N7 -->|delivery_problem| N12
    N7 -->|change_or_cancel| N14
    N7 -->|refund_or_complaint| N14
    N7 -->|other| N12
    N12 --> N16
    N14 --> N15
    N8 -.languageModel.-> N7
    N13 -.languageModel.-> N12

    class N0,N9,N10,N11,N15,N16 trigger
    class N8,N13 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
