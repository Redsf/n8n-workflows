# Weekly Client Status Update

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every Friday it reads what changed in ClickUp this week, groups the tasks by client, and has Claude write each client a short status email: done, next, and anything waiting on them. The send is logged on the client's row.

Built for agencies, bookkeepers and consultants who promise clients a weekly update and end up writing it from memory on Friday night.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Fridays 3 PM** (Schedule) → **Status Settings** (Set) holds the sheet, the ClickUp team, space and list, and the sender name.
2. **Read Active Clients** (Google Sheets) reads clients with status `active`, then **Get Tasks This Week** (ClickUp) pulls every task updated in the last 7 days, once.
3. **Group Tasks by Client** (Code) matches tasks to clients by tag and splits them into done, next, overdue and waiting on the client. Clients with no activity are skipped.
4. **Write Status Update** (Basic LLM Chain with **Claude Model** and **Update Schema**) writes the subject and body only from those lists.
5. **Email Client Update** (Gmail) sends it and **Log Update Sent** (Google Sheets) stamps the date on the client row.

**Clients tab columns:** `client`, `contactName`, `email`, `clientTag` (the ClickUp tag on that client's tasks), `status`, `lastUpdateSent`.

## Setup (about 10 minutes)

1. **Status Settings** — set the sheet ID, ClickUp team, space and list IDs, and your business and sender name.
2. **ClickUp** — connect an account on **Get Tasks This Week**, and tag each task with its client's tag.
3. **Google Sheets** — connect an account on **Read Active Clients** and **Log Update Sent**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Gmail** — connect an account on **Email Client Update**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Facts from ClickUp, words from Claude.** The email can only mention tasks that are in the lists, so nothing is made up.
- **One ClickUp call per run.** Tasks are fetched once and grouped in code, so 30 clients cost the same as 3.
- **Quiet weeks stay quiet.** A client with no task activity gets no email instead of an empty update.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Fridays 3 PM<br/><small>scheduleTrigger</small>"])
    N1["Status Settings<br/><small>set</small>"]
    N2["Read Active Clients<br/><small>googleSheets</small>"]
    N3["Get Tasks This Week<br/><small>clickUp</small>"]
    N4["Group Tasks by Client<br/><small>code</small>"]
    N5["Write Status Update<br/><small>chainLlm</small>"]
    N6["Claude Model<br/><small>lmChatAnthropic</small>"]
    N7["Update Schema<br/><small>outputParserStructured</small>"]
    N8["Email Client Update<br/><small>gmail</small>"]
    N9["Log Update Sent<br/><small>googleSheets</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N8
    N8 --> N9
    N6 -.languageModel.-> N5
    N7 -.outputParser.-> N5

    class N0 trigger
    class N6,N7 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
