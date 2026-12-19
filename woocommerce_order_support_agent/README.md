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
   - change or cancel, refund or complaint → **Skip Repeat Handover** (Remove Duplicates) → **First Time Today?** (If) → **Hand to Support Team** (Slack) → **Confirm Handover**. The same message sent twice on one day is confirmed again but posted to Slack once

## Sample request

```bash
curl -X POST https://YOUR-N8N/webhook/order-help \
  -H 'X-Webhook-Key: <your key>' \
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
7. **Webhook key** — on **Order Help Request**, create a *Header Auth* credential: name `X-Webhook-Key`, value a long random text. Send it as a header from your chat widget's server or form tool, never from code in the visitor's browser. If your tool cannot send headers, switch the node to *Basic Auth* and put the login in the address: `https://user:password@YOUR-N8N/webhook/...`. Calls without the key are refused.
8. **Error handling:** import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Verify before answering.** The order is only used after the email matches, and failed checks get the same reply as "not found".
- **Facts in, answer out.** The AI gets a small fact sheet, not the raw order, and is told never to guess.
- **People handle money and complaints.** Refunds, changes and complaints always go to a human.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
