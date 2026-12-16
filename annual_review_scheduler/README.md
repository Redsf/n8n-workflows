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

```mermaid
flowchart TD
    N0(["Mondays 9 AM<br/><small>scheduleTrigger</small>"])
    N1["Review Settings<br/><small>set</small>"]
    N2["Get Booked Reviews<br/><small>googleCalendar</small>"]
    N3["Read Client List<br/><small>googleSheets</small>"]
    N4["Find Reviews Due<br/><small>code</small>"]
    N5["Email Review Invite<br/><small>gmail</small>"]
    N6["Create Advisor Follow-Up<br/><small>hubspot</small>"]
    N7["Log Compliance Record<br/><small>googleSheets</small>"]
    N8["Update Client Row<br/><small>googleSheets</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N6
    N6 --> N7
    N7 --> N8

    class N0 trigger
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
