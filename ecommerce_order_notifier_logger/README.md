# Ecommerce Order Notifier and Logger

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Receives every new store order through a webhook, logs it to a Google Sheet for reporting, and alerts the right Slack channel depending on order value.

Built for small online store owners and ecommerce operations teams who want every order tracked and high-value orders flagged for priority attention, without checking the storefront dashboard manually.

## What it does

1. **New Order Received** is a webhook that accepts the order payload from your store's order-created event.
2. **Format Order Data** maps the raw webhook body into clean fields: `order_id`, `customer`, `email`, `total`, and `items`. **Valid Order?** answers with a 400 when the order ID or total is missing.
3. **Log Order to Sheet** saves the order as a row in a Google Sheet. It matches on the order ID, so an order that arrives twice updates its row instead of adding a second one.
4. **Is High Value Order** checks whether the order total is greater than 200.
   - If true, **Notify VIP Channel** posts a priority alert to Slack with the customer, total, and order id.
   - If false, **Notify Orders Channel** posts a standard new-order message to Slack.
5. **Respond to Store** returns a JSON confirmation (`status: received`, plus the order id) back to the calling store.

## Sample request

Send a POST to the webhook with your `X-Webhook-Key` header and a body like this:

```json
{
  "order_id": "ORD-10432",
  "customer_name": "Jane Doe",
  "email": "jane@example.com",
  "total": 249.99,
  "items": "1x Wool Coat, 1x Scarf"
}
```

## Setup (about 10 minutes)

1. **Webhook**: point your store's order-created event to the *New Order Received* URL (path `new-order`, method POST).
2. **Google Sheets**: connect your account in *Log Order to Sheet* and replace the placeholder spreadsheet id with your own "Orders" sheet, using an `Order ID` column.
3. **Slack**: connect Slack OAuth2 in *Notify VIP Channel* (channel "vip-orders") and *Notify Orders Channel* (channel "new-orders"), and update both channel ids to your actual workspace channels.
4. Adjust the 200 threshold in *Is High Value Order* to match your average order value.
5. **Webhook key** — on **New Order Received**, create a *Header Auth* credential: name `X-Webhook-Key`, value a long random text. Send it as a header from the tool that calls this webhook. If your tool cannot send headers, switch the node to *Basic Auth* and put the login in the address: `https://user:password@YOUR-N8N/webhook/...`. Calls without the key are refused.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Error handling

- **Log Order to Sheet** tries up to three times. A failed step stops the run and your error workflow tells you which step it was and why.
- When a step fails, the store gets an error instead of `received`, so it can send the order again. The sheet still has one row per order, but the Slack message can appear twice.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
