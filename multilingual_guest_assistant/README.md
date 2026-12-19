# Multilingual AI Hotel Guest Assistant

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

An AI guest assistant that answers WhatsApp and Viber messages in the guest's own language (Greek, English, Bulgarian and more), grounds answers in a hotel knowledge base, escalates sensitive requests to the front desk, and logs every exchange to Google Sheets.

Built for hospitality teams running hotels and vacation rentals that want 24/7 guest support without adding headcount.

## What it does

1. **Inbound Message Webhook** receives messages from the WhatsApp or Viber gateway.
2. **Normalize Payload** flattens the raw body into a clean shape (guest id, channel, sender, message).
3. **Guest Assistant Agent** detects the language, answers from the hotel knowledge base, and decides when to escalate.
4. **OpenAI Model** powers the agent, with **Guest Conversation Memory** keeping per guest context and a **Reply Structure Parser** forcing clean JSON output.
5. **Needs Human?** routes escalations. **Notify Front Desk** posts them to Slack.
6. **Route By Channel** sends the reply back through WhatsApp or Viber, each with retries.
7. **Log Conversation** appends every exchange to Google Sheets.
8. **Error Trigger** plus **Alert Engineering** catch any failure and alert the team.

## Sample request

Send a POST to the webhook with your `X-Webhook-Key` header and a body like this:

```json
{
  "channel": "whatsapp",
  "from": "+306900000000",
  "profile_name": "Maria",
  "text": "Τι ώρα είναι το check in;"
}
```

The assistant detects Greek and replies in Greek, then logs the exchange.

## Setup (about 15 minutes)

1. **OpenAI** add your key in the OpenAI Model node.
2. **WhatsApp Cloud API** add header auth in Send WhatsApp Reply and set your phone id in the URL.
3. **Viber** add your bot token in Send Viber Reply.
4. **Slack** connect your account in Notify Front Desk and Alert Engineering.
5. **Google Sheets** connect in Log Conversation and set your sheet id with a tab named Conversations.
6. **Webhook key** — on **Inbound Message Webhook**, create a *Header Auth* credential: name `X-Webhook-Key`, value a long random text. Send it as a header from the gateway that forwards your WhatsApp and Viber messages. If your tool cannot send headers, switch the node to *Basic Auth* and put the login in the address: `https://user:password@YOUR-N8N/webhook/...`. Calls without the key are refused.

Point your WhatsApp and Viber webhooks at the production URL of the Inbound Message Webhook. The payload should include channel, from and text, plus message_id so a message sent twice is only answered once.

## Error handling

- Send steps try up to three times. If a reply still cannot be delivered, the conversation is logged, the caller gets the status `failed`, and **Report Failed Reply** marks the run as failed.
- A message with a `message_id` that was already handled gets the status `duplicate` and is not answered again.
- A dedicated **Error Trigger** posts the failing step and message to an alerts channel.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
