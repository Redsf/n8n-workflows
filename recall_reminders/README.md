# Recall Reminders for Checkups

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every weekday it works out each patient's recall date from their last visit. Two weeks before, they get an email with your booking link; a week after with no booking, a text; a month after, their name goes on the front desk call list. Booked patients drop out automatically.

Built for dental, optometry and vet practices where a quarter of patients drift off the 6-month recall schedule without anyone noticing.

> **Privacy:** messages say only 'checkup' and your practice name, no clinical details. Keep the sheet restricted to staff and under a BAA if you are a HIPAA covered entity.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Weekdays 10 AM** (Schedule) → **Recall Settings** (Set) holds the sheet, booking link, practice phone, SMS number and channel.
2. **Read Patient Recalls** (Google Sheets) → **Find Due Recalls** (Code) adds the recall months to the last visit and picks the next step for each patient who isn't booked.
3. **Route by Step** (Switch):
   - Step 1: **Email Recall** (Gmail).
   - Step 2: **Text Recall** (Twilio).
   - Step 3, or no email or phone: **Add to Call List** (Slack).
4. **Save Recall Step** (Google Sheets) records how far each patient has got.

**Recalls tab columns:** `name`, `email`, `phone`, `lastVisit`, `recallMonths`, `recallType`, `nextBooked`, `optOut`, `recallStep`, `lastRecallOn`. Clear `recallStep` and update `lastVisit` after each visit.

## Setup (about 10 minutes)

1. **Recall Settings** — set the sheet ID, booking link, practice phone, Twilio number and Slack channel.
2. **Google Sheets** — connect an account on **Read Patient Recalls** and **Save Recall Step**.
3. **Gmail** and **Twilio** — connect accounts on **Email Recall** and **Text Recall**.
4. **Slack** — connect an account on **Add to Call List**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Three gentle steps, then a person.** Email, text, then a phone call, which is how front desks already work.
- **Missing contact details fall through to the call list** instead of failing.
- **No AI here on purpose.** Short, fixed messages are safer for patient contact and cost nothing per send.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
