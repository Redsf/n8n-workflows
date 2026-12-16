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

```mermaid
flowchart TD
    N0(["1st of Month 8 AM<br/><small>scheduleTrigger</small>"])
    N1["Close Settings<br/><small>set</small>"]
    N2["Read Bookkeeping Clients<br/><small>googleSheets</small>"]
    N3["Create Close Task<br/><small>clickUp</small>"]
    N4["Read Open Questions<br/><small>googleSheets</small>"]
    N5["Group Questions by Client<br/><small>code</small>"]
    N6["Write Client Questions<br/><small>chainLlm</small>"]
    N7["Claude Model<br/><small>lmChatAnthropic</small>"]
    N8["Questions Schema<br/><small>outputParserStructured</small>"]
    N9["Email Questions to Client<br/><small>gmail</small>"]
    N10["Log Close Started<br/><small>googleSheets</small>"]
    N11["Post Close Kickoff<br/><small>slack</small>"]
    N12["Clients with Questions<br/><small>code</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N10
    N10 --> N11
    N11 --> N12
    N12 --> N6
    N6 --> N9
    N7 -.languageModel.-> N6
    N8 -.outputParser.-> N6

    class N0 trigger
    class N7,N8 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
