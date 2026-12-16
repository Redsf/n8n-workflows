# NPS Survey with Detractor Alerts

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Seven days after each job it emails a one-question NPS survey. When an answer comes in, Claude tags the comment's theme; unhappy customers (0-6) go straight to the owner in Slack with a HubSpot call-back task, happy ones (9-10) are asked for a Google review, and every answer is logged.

Built for service businesses that want to hear about a bad experience before it turns into a 1-star review. Pairs with [Review Request After Job](../review_request_after_job).

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. Two triggers share one flow: **Daily 10 AM** (Schedule) and **NPS Survey** (Form). Both go to **Survey Settings** (Set), which holds the sheet, links, channel and the days-after-job delay, then **Which Trigger?** (Switch) routes them.
2. Sending: **Read Completed Jobs** (Google Sheets) → **Pick Customers to Survey** (Code: exactly N days after the job, not surveyed in 90 days) → **Email Survey Link** (Gmail) → **Mark Surveyed** (Google Sheets).
3. Answers: **Normalize Answer** (Set) clamps the score to 0-10 → **Read the Comment** (Basic LLM Chain with **Claude Model** and **Comment Schema**) names the theme and category.
4. **Score Band** (Switch):
   - Detractor (0-6): **Alert Owner** (Slack) and **Create Call-Back Task** (HubSpot).
   - Promoter (9-10): **Ask for Review** (Gmail).
   - Passives (7-8) go nowhere but the log.
5. **Log Response** (Google Sheets) records every answer with its theme, so you can count complaints by type.

**Customers tab columns:** `name`, `email`, `jobDate`, `surveyedOn`. **Responses tab:** `receivedAt`, `email`, `score`, `theme`, `category`, `comment`.

## Setup (about 10 minutes)

1. **Survey Settings** — set the sheet ID, Slack channel, your Google review link, the days after a job, and the survey link (the form's production URL).
2. **Google Sheets** — connect an account on **Read Completed Jobs**, **Mark Surveyed** and **Log Response**.
3. **Gmail** — connect an account on **Email Survey Link** and **Ask for Review**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Slack** and **HubSpot** — connect accounts on **Alert Owner** and **Create Call-Back Task**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **The score decides, not the AI.** Claude only labels the comment; routing uses the number the customer chose.
- **Only happy customers are asked for reviews.** Unhappy ones get a call from the owner first.
- **Small model, small prompt.** Tagging a comment is a Haiku-sized job, so each answer costs a fraction of a cent.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Daily 10 AM<br/><small>scheduleTrigger</small>"])
    N1(["NPS Survey<br/><small>formTrigger</small>"])
    N2["Survey Settings<br/><small>set</small>"]
    N3{{"Which Trigger?<br/><small>switch</small>"}}
    N4["Read Completed Jobs<br/><small>googleSheets</small>"]
    N5["Pick Customers to Survey<br/><small>code</small>"]
    N6["Email Survey Link<br/><small>gmail</small>"]
    N7["Mark Surveyed<br/><small>googleSheets</small>"]
    N8["Normalize Answer<br/><small>set</small>"]
    N9["Read the Comment<br/><small>chainLlm</small>"]
    N10["Claude Model<br/><small>lmChatAnthropic</small>"]
    N11["Comment Schema<br/><small>outputParserStructured</small>"]
    N12{{"Score Band<br/><small>switch</small>"}}
    N13["Alert Owner<br/><small>slack</small>"]
    N14["Create Call-Back Task<br/><small>hubspot</small>"]
    N15["Ask for Review<br/><small>gmail</small>"]
    N16["Log Response<br/><small>googleSheets</small>"]
    N0 --> N2
    N1 --> N2
    N2 --> N3
    N3 -->|send surveys| N4
    N3 -->|answer received| N8
    N4 --> N5
    N5 --> N6
    N6 --> N7
    N8 --> N9
    N9 --> N12
    N12 -->|detractor| N13
    N12 -->|promoter| N15
    N12 -->|fallback| N16
    N13 --> N14
    N14 --> N16
    N15 --> N16
    N10 -.languageModel.-> N9
    N11 -.outputParser.-> N9

    class N0,N1 trigger
    class N10,N11 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
