# Monthly Bookkeeping Close

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

On the 1st of every month it opens a ClickUp close task with your checklist for every bookkeeping client, collects the questions your team logged during the month, and has Claude turn them into one plain-English email per client. The team gets a kickoff summary in Slack.

Built for bookkeeping firms where month-end close means 30 copy-pasted checklists and a dozen messy 'what was this charge?' emails.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **1st of Month 8 AM** (Schedule) → **Close Settings** (Set) holds the sheet, ClickUp list, due day, Slack channel and your checklist.
2. **Read Bookkeeping Clients** (Google Sheets) → **Create Close Task** (ClickUp) makes one task per client with the checklist as tick boxes and the due date.
3. **Read Open Questions** (Google Sheets) loads the month's raw questions once, then **Group Questions by Client** (Code) gives each client their list and task link.
4. **Log Close Started** (Google Sheets) records every client and **Post Close Kickoff** (Slack) posts one summary.
5. **Clients with Questions** (Code) keeps clients who have open questions → **Write Client Questions** (Basic LLM Chain with **Claude Model** and **Questions Schema**) → **Email Questions to Client** (Gmail).

**Clients tab:** `client`, `contactName`, `email`, `bookkeeper`, `status`. **Questions tab:** `client`, `date`, `amount`, `payee`, `note`, `status` (`open`).

## Setup (about 15 minutes)

1. **Close Settings** — set the sheet ID, ClickUp team, space and list IDs, due day, Slack channel, and edit the checklist lines.
2. **Google Sheets** — connect an account on **Read Bookkeeping Clients**, **Read Open Questions** and **Log Close Started**.
3. **ClickUp** — connect an account on **Create Close Task**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Gmail** and **Slack** — connect accounts on **Email Questions to Client** and **Post Close Kickoff**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **The checklist lives in Settings.** Change a step once and every client's next task has it.
- **One email per client, not per transaction.** All questions arrive together, numbered, so the client answers in one reply.
- **Claude rewrites, it doesn't decide.** The questions and amounts come from your team's notes; Claude only makes them readable.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
