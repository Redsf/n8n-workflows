# Service Renewal and Upsell Reminders

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every weekday it works out which customers have a service coming due from their last service date and interval. Claude writes a short reminder that can carry one optional upsell, it goes out by email and SMS, and the row is stamped so nobody is reminded twice for the same date.

Built for businesses with repeat services on a cycle: HVAC tune-ups, pest control, pool care, car servicing, window cleaning, annual inspections.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Weekdays 9 AM** (Schedule) → **Reminder Settings** (Set) holds the sheet, booking link, SMS number and how many days ahead to remind.
2. **Read Service Records** (Google Sheets) → **Find Services Coming Due** (Code) adds the interval to the last service date and keeps rows due within the window that aren't booked or already reminded.
3. **Write Reminder** (Basic LLM Chain with **Claude Model** and **Reminder Schema**) writes the email and SMS, with the upsell as an optional extra.
4. **Email Reminder** (Gmail) → **Has Phone?** (If) → **Text Reminder** (Twilio) → **Mark Reminded** (Google Sheets) records which due date was covered.

**Services tab columns:** `name`, `email`, `phone`, `service`, `lastServiceDate`, `intervalMonths`, `upsellOffer`, `notes`, `nextBooked`, `remindedFor`, `remindedOn`.

## Setup (about 10 minutes)

1. **Reminder Settings** — set the sheet ID, booking link, Twilio number and days before.
2. **Google Sheets** — connect an account on **Read Service Records** and **Mark Reminded**.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Gmail** — connect an account on **Email Reminder**.
5. **Twilio** — connect an account on **Text Reminder**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **One reminder per due date.** `remindedFor` holds the date covered, so daily runs never double-send.
- **Upsells are per customer.** The offer lives on the row, so you can try different add-ons without editing the workflow.
- **Booked customers are left alone.** Anything in `nextBooked` stops the reminder.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
