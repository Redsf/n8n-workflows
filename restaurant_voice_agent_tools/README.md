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
   - *Book a table:* **Create Booking** (Google Calendar) → **Confirm Booking**.
   - *Unknown tool:* a polite 400.

## Sample request

```bash
curl -X POST https://YOUR-N8N/webhook/restaurant-voice-tools \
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
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **The calendar is the source of truth.** Capacity is counted from real bookings, so the agent can't overbook.
- **Speakable replies.** Short sentences with times in the restaurant's own timezone.
- **Large groups go to a person.** Parties above the limit are asked to email.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Voice Agent Tool Call<br/><small>webhook</small>"])
    N1["Restaurant Settings<br/><small>set</small>"]
    N2{{"Route by Tool<br/><small>switch</small>"}}
    N3["Read Menu<br/><small>googleSheets</small>"]
    N4["Match Dishes<br/><small>code</small>"]
    N5(["Answer Menu Question<br/><small>respondToWebhook</small>"])
    N6["Work Out Time Window<br/><small>set</small>"]
    N7["Get Overlapping Bookings<br/><small>googleCalendar</small>"]
    N8["Check Capacity<br/><small>code</small>"]
    N9(["Answer Availability<br/><small>respondToWebhook</small>"])
    N10["Create Booking<br/><small>googleCalendar</small>"]
    N11(["Confirm Booking<br/><small>respondToWebhook</small>"])
    N12(["Unknown Tool<br/><small>respondToWebhook</small>"])
    N0 --> N1
    N1 --> N2
    N2 -->|Menu question| N3
    N2 -->|Check a time| N6
    N2 -->|Book a table| N10
    N2 -->|fallback| N12
    N3 --> N4
    N4 --> N5
    N6 --> N7
    N7 --> N8
    N8 --> N9
    N10 --> N11

    class N0,N5,N9,N11,N12 trigger
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
