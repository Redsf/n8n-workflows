# Abandoned Cart Recovery Engine

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Fires the moment a Shopify checkout is abandoned, waits 15 minutes, checks whether the order completed, and if not sends a personalized recovery message over email and WhatsApp with a discount code.

Built for ecommerce brands running Shopify that want to win back abandoned checkouts without a marketer manually chasing every cart.

## What it does

1. **Checkout Abandoned** (Shopify Trigger, `checkouts/create`) fires as soon as a shopper starts checkout without completing it.
2. **Wait 15 Min** pauses the run to give the shopper a chance to finish on their own.
3. **Check Order Status** loads the orders placed since the checkout started.
4. **Order Completed?** looks for one with the same checkout token or email.
   - If yes, **Cart Converted** ends the run — no message is sent.
   - If no, **Build Recovery Message** assembles the customer's email, phone, a cart summary, a discount code (`COMEBACK10`), and the abandoned checkout URL.
5. **Has Email?** → **Send Recovery Email**, and **Has Phone?** → **Send Recovery WhatsApp** for shoppers who left a number and agreed to marketing messages.

## Setup (about 15 minutes)

1. **Shopify Admin API** — connect your credential on the **Checkout Abandoned** trigger (topic stays `checkouts/create`).
2. **Shopify Admin Header Auth** — add a header-auth credential on **Check Order Status**; replace `YOUR_STORE` in its URL.
3. **Gmail** — connect an account on **Send Recovery Email**.
4. **WhatsApp Business Cloud** — connect your credential on **Send Recovery WhatsApp** and replace the `REPLACE_WITH_PHONE_NUMBER_ID` placeholder with your WhatsApp phone number ID. WhatsApp only allows approved templates here: create one named `cart_reminder` with three values (cart, code, link).
5. **Slack** — connect an account on **Notify Ops** and replace `REPLACE_WITH_CHANNEL_ID` with your alerts channel.
6. Adjust the discount code and wait duration in **Build Recovery Message** / **Wait 15 Min** to match your offer.

## Error handling

- **Skip Repeat Checkout** (Remove Duplicates) stops a second reminder if Shopify sends the same checkout twice.
- **Check Order Status** tries up to 3 times, the email and WhatsApp steps up to 2 times.
- A failed email never blocks WhatsApp, or the other way round. **Report Failed Reminders** then marks the run as failed, and the **Error Trigger** posts it to Slack through **Notify Ops**.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
