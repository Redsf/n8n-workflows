# Annual Client Review Scheduler

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every Monday it finds clients whose annual review is coming due, skips anyone already booked on the calendar, emails the rest their advisor's booking link, creates a HubSpot follow-up task, and writes a dated line to a review log you can show an examiner.

Built for RIAs and financial advisors who must offer every client a periodic review and prove they did.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Mondays 9 AM** (Schedule) → **Review Settings** (Set) holds the sheet, calendar, months between reviews and how far ahead to invite.
2. **Get Booked Reviews** (Google Calendar) loads review meetings in the next 90 days, and **Read Client List** (Google Sheets) loads clients.
3. **Find Reviews Due** (Code) keeps clients due within the window, not already booked, and not invited in the last 21 days, and counts the attempt.
4. **Email Review Invite** (Gmail) → **Create Advisor Follow-Up** (HubSpot task in 7 days) → **Log Compliance Record** (Google Sheets) → **Update Client Row** (Google Sheets).

**Clients tab columns:** `client`, `email`, `advisor`, `advisorEmail`, `bookingLink`, `lastReview`, `invitedOn`, `inviteAttempts`.

## Setup (about 10 minutes)

1. **Review Settings** — set the sheet ID, calendar ID, the keyword your review meetings use, months between reviews and invite lead days.
2. **Google Calendar** — connect an account on **Get Booked Reviews**.
3. **Google Sheets** — connect an account on **Read Client List**, **Log Compliance Record** and **Update Client Row**.
4. **Gmail** — connect an account on **Email Review Invite**.
5. **HubSpot** — connect a private app token on **Create Advisor Follow-Up**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **An append-only log.** Every invite adds a dated row, so you have a record of each offer even if the client never books.
- **The calendar is checked first.** Clients who booked through another channel aren't chased.
- **Follow-ups escalate to a person.** After the email, the advisor gets a call task instead of endless automated nudges.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
