# Order & Fulfillment Sync Automation

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every new Shopify order flows straight through to a courier's booking API, writes the resulting tracking number back onto the order, and messages the customer over email and WhatsApp. A second, independent loop polls the courier every 30 minutes and notifies customers whenever their shipment's delivery stage changes. Booking failures and stuck shipments route to an ops channel in Slack.

Built for ecommerce operations teams that want shipping bookings and delivery updates handled automatically instead of by manual order entry.

## What it does

This workflow has two independent triggers.

**Order booking path:**
1. **New Order Placed** (Shopify Trigger, `orders/create`) fires for every new order.
2. **Book Courier** posts the order ID, shipping address and customer name to the courier's booking endpoint.
3. **Booking Success?** (IF) checks whether a `tracking_number` came back.
   - On success, **Update Order Tracking** writes the tracking number back onto the Shopify order as a tag and keeps the existing tags. **Save Shipment** adds the shipment to Postgres, so the polling path can follow it. Then **Notify Customer (Email)** and **Notify Customer (WhatsApp)** both send the tracking details in parallel.
   - On failure, **Flag Ops (Booking Failed)** posts the order number and shipping address to an ops Slack channel for manual follow-up.

**Delivery polling path:**
1. **Poll Delivery Status** (Schedule Trigger, every 30 minutes) starts the loop.
2. **Get In-Transit Orders** queries a Postgres `shipments` table for every order where `delivered = false`.
3. **Check Each Shipment** (Split In Batches) processes one shipment at a time.
4. **Get Courier Status** calls the courier API for the current delivery stage of that shipment.
5. **Stage Changed?** (IF) compares the fresh stage against the `last_stage` stored in Postgres.
   - If changed, **Notify Stage Update** messages the customer over WhatsApp, then **Update Shipment Record** writes the new stage (and delivered flag) back to Postgres before looping to the next shipment.
   - If unchanged, the loop moves directly to the next shipment.

## Setup (about 20 minutes)

1. **Shopify Admin API** — connect your credential on the **New Order Placed** trigger.
2. **Shopify Admin Header Auth** — add a header-auth credential on **Update Order Tracking** and replace `YOUR_STORE` in the URL.
3. **Courier API** — add a header-auth credential on **Book Courier** and **Get Courier Status**, pointing at your courier's real API base URL in place of `https://api.yourcourier.com`.
4. **Gmail** — connect an account on **Notify Customer (Email)**.
5. **WhatsApp Business Cloud** — connect your credential on **Notify Customer (WhatsApp)** and **Notify Stage Update**, and replace `REPLACE_WITH_PHONE_NUMBER_ID` with your WhatsApp phone number ID. Both messages use WhatsApp templates that you create and get approved first.
6. **Postgres** — connect your database on **Get In-Transit Orders**, **Save Shipment** and **Update Shipment Record**; they expect a `shipments` table with `order_id`, `tracking_number`, `last_stage`, `delivered` and `phone` columns.
7. **Slack** — connect an account on **Flag Ops (Booking Failed)**, **Flag Ops (Update Not Sent)** and **Notify Ops (Error)**, and replace `REPLACE_WITH_CHANNEL_ID` with your ops-fulfillment channel.

## Error handling

- **Skip Repeat Order** (Remove Duplicates) stops a second courier booking if Shopify sends the same order twice.
- **Book Courier** tries up to 3 times and sends the order ID as an `Idempotency-Key`, so a courier that supports it will not book twice. Check that yours does, or turn the retry off. If booking fails, **Flag Ops (Booking Failed)** posts the order to Slack.
- A failed email or WhatsApp message never blocks the other one. **Report Failed Messages** then marks the run as failed. Customers without a phone number skip WhatsApp.
- In the delivery check, a failed update goes to **Flag Ops (Update Not Sent)** and the next shipment is still checked.
- Any other failure reaches Slack through the **Error Trigger** and **Notify Ops (Error)**.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
