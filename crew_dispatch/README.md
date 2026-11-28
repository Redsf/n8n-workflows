# Job Scheduling and Crew Dispatch

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every evening it reads tomorrow's jobs from the jobs calendar, emails each customer their arrival window, texts each crew lead their run sheet in time order with map links, and posts the dispatch board to Slack.

Built for landscaping, cleaning, HVAC and other field-service teams where the owner texts every crew by hand at 9 pm.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Daily 5 PM** (Schedule, Sun-Fri) → **Dispatch Settings** (Set) holds the jobs calendar, crew sheet, SMS number and arrival window length.
2. **Get Tomorrow's Jobs** (Google Calendar) and **Read Crew Roster** (Google Sheets).
3. **Build Job List** (Code) reads crew, customer, email, phone and notes from each event's description and builds the arrival window and a Google Maps link.
4. **Post Dispatch Board** (Slack) posts every crew's jobs once.
5. **Build Messages** (Code) makes one item per customer with an email and one run sheet per crew lead with a phone, in time order. **Route Message** (Switch) sends them to **Email Arrival Window** (Gmail) or **Text Crew Lead** (Twilio).

**Event description format:**

```
Crew: A
Customer: Chris Patel
Email: chris@example.com
Phone: (619) 555-0188
Notes: Gate code 4411
```

**Crews tab columns:** `crew`, `leadName`, `leadPhone`.

## Setup (about 10 minutes)

1. **Dispatch Settings** — set the jobs calendar ID, crew sheet ID, Twilio number, Slack channel and arrival window hours.
2. **Google Calendar** — connect an account on **Get Tomorrow's Jobs**.
3. **Google Sheets** — connect an account on **Read Crew Roster**.
4. **Gmail** — connect an account on **Email Arrival Window**.
5. **Twilio** and **Slack** — connect accounts on **Text Crew Lead** and **Post Dispatch Board**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **The calendar stays the schedule.** Nobody learns a new tool; the office keeps booking jobs in Google Calendar.
- **One text per crew, not per job.** Leads get a single run sheet in order, with map links they can tap.
- **The board posts first**, so the office sees tomorrow's plan even if a text fails.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Daily 5 PM<br/><small>scheduleTrigger</small>"])
    N1["Dispatch Settings<br/><small>set</small>"]
    N2["Get Tomorrow's Jobs<br/><small>googleCalendar</small>"]
    N3["Read Crew Roster<br/><small>googleSheets</small>"]
    N4["Build Job List<br/><small>code</small>"]
    N5["Post Dispatch Board<br/><small>slack</small>"]
    N6["Build Messages<br/><small>code</small>"]
    N7{{"Route Message<br/><small>switch</small>"}}
    N8["Email Arrival Window<br/><small>gmail</small>"]
    N9["Text Crew Lead<br/><small>twilio</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N6
    N6 --> N7
    N7 -->|customer| N8
    N7 -->|crew| N9

    class N0 trigger
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
