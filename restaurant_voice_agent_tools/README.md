# Restaurant Voice Agent Tools

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

The backend for a restaurant phone assistant built with a voice platform such as ElevenLabs Conversational AI. When the caller asks about the menu, a time or a booking, the voice agent calls this webhook, which answers menu questions from a Google Sheet, checks table availability against a Google Calendar, and books tables, replying in short sentences the agent can say out loud.

Built for restaurants that miss calls at peak times and want a phone assistant that can't overbook.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Voice Agent Tool Call** (Webhook) receives `{ tool, params }` from the voice agent, and **Restaurant Settings** (Set) holds the menu sheet, bookings calendar, seats per slot, maximum party size, slot length and timezone.
2. **Route by Tool** (Switch):
   - *Menu question:* **Read Menu** (Google Sheets) → **Match Dishes** (Code filters by dietary need and keyword, max 5) → **Answer Menu Question**.
   - *Check a time:* **Work Out Time Window** (Set) → **Get Overlapping Bookings** (Google Calendar) → **Check Capacity** (Code adds up party sizes against seats) → **Answer Availability**.
   - *Book a table:* **Get Bookings at That Time** (Google Calendar) → **Find Same Booking** (Code) → **Already Booked?** (If) → **Create Booking** (Google Calendar) → **Confirm Booking**. If the voice agent sends the same booking twice, the caller hears the confirmation again and the calendar keeps one event.
   - *Unknown tool:* a polite 400.

## Sample request

```bash
curl -X POST https://YOUR-N8N/webhook/restaurant-voice-tools \
  -H 'X-Webhook-Key: <your key>' \
  -H 'Content-Type: application/json' \
  -d '{"tool": "availability", "params": {"datetime": "2026-12-05T19:30:00", "party_size": 4}}'
```

From a test run with 14 seats already booked out of 30:

```json
{ "available": true, "result": "Yes, a table for 4 is available Saturday 5 December at 7:30 PM." }
```

## Setup (about 20 minutes)

1. **Menu sheet** — a `Menu` tab with `Dish, Description, Price, Dietary, Available`.
2. **Bookings calendar** — a Google Calendar used only for table bookings.
3. **Restaurant Settings** — set the sheet and calendar IDs, seats per slot, max party size, slot length and your timezone.
4. **Google Sheets** and **Google Calendar** — connect accounts.
5. **Voice agent** — in your voice platform, add three server tools (`menu`, `availability`, `book`) that POST to this webhook with the parameters above.
6. **Webhook key** — on **Voice Agent Tool Call**, create a *Header Auth* credential: name `X-Webhook-Key`, value a long random text. Add it as a custom header on the three server tools in your voice platform. Calls without the key are refused.
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **The calendar is the source of truth.** Capacity is counted from real bookings, so the agent can't overbook.
- **Speakable replies.** Short sentences with times in the restaurant's own timezone.
- **Large groups go to a person.** Parties above the limit are asked to email.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
