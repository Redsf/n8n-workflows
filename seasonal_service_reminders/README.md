# Seasonal Service Reminders

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every Monday it works out the current season from your season table, picks the seasonal services that match what each past customer bought, and Claude writes a short reminder sent by email and SMS. Each customer hears from you once per season, with a weekly cap so the crew isn't flooded.

Built for landscaping, HVAC, gutter, pest and pool businesses whose quiet months are fixed by remembering to call last year's customers.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Mondays 9 AM** (Schedule) → **Season Settings** (Set) holds the season table (months and services), booking link, SMS number and weekly cap.
2. **Read Customers** (Google Sheets) → **Pick Seasonal Offers** (Code) finds the season, matches services to each customer's past work, and skips opt-outs and anyone already reminded this season.
3. **Write Seasonal Reminder** (Basic LLM Chain with **Claude Model** and **Reminder Schema**) writes the email and SMS.
4. **Email Reminder** (Gmail) → **Has Phone?** (If) → **Text Reminder** (Twilio) → **Mark Season Reminded** (Google Sheets) stores e.g. `fall-2026`.

**Customers tab columns:** `name`, `email`, `phone`, `city`, `pastServices`, `optOut`, `seasonReminded`.

## Setup (about 10 minutes)

1. **Season Settings** — edit the season table to your services and months, then set the sheet ID, booking link, Twilio number and weekly cap.
2. **Google Sheets** — connect an account on **Read Customers** and **Mark Season Reminded**.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Gmail** and **Twilio** — connect accounts on **Email Reminder** and **Text Reminder**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Seasons are data.** Change months or services in one text field, no workflow edits.
- **Relevant offers first.** A customer who had gutters cleaned gets the gutter reminder, not a random list.
- **A weekly cap** spreads the bookings so a big list doesn't swamp the schedule in one day.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
