# Earnings Report Analyst

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Upload a company's quarterly or annual results PDF and get a one-page briefing: headline, key figures exactly as reported, guidance, highlights, the risks the company itself mentions, and management's tone. It is saved to Google Docs and emailed to you.

Built for analysts, founders and finance teams who read many earnings releases and want the facts in two minutes, without an AI making up numbers or giving stock tips.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Earnings Report Form** (n8n Form: PDF, company, email) → **Analyst Settings** (Set) holds the output folder and page limit.
2. **Read Report Text** (Extract from File).
3. **Analyse Results with AI** (Basic LLM Chain with **Claude Model** and **Briefing Schema**, temperature 0) uses only figures stated in the report, with units as written, and writes "not stated" instead of calculating or guessing. It never gives a buy or sell view.
4. **Build Briefing Text** (Code) lays out the page and always adds the "not investment advice" line.
5. **Create Briefing Doc** and **Fill Briefing Doc** (Google Docs) → **Email Briefing** (Gmail).

## Sample output

From a test run with a short sample results release, an excerpt:

```text
KEY FIGURES
• Revenue: $1.84 billion (up 14% year over year)
• GAAP operating margin: 11.2% (compared with 13.0% in the prior-year quarter)
• Free cash flow: $310 million

GUIDANCE
For fiscal 2026, management now expects revenue of $7.25 to $7.30 billion, raised from $7.15 to $7.25 billion.

RISKS MENTIONED
• Foreign exchange headwinds reduced revenue growth by about 1 point.
```

## Setup (about 10 minutes)

1. **Analyst Settings** — set the Google Drive folder for briefings.
2. **Google Docs** and **Gmail** — connect accounts on the three output nodes.
3. **Anthropic** — connect an account on **Claude Model**.
4. Activate and share the form URL from **Earnings Report Form**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **As reported, never derived.** The model may not compute figures the report doesn't give.
- **Risks from the source only.** No outside commentary.
- **Not advice, always.** The disclaimer is added in code, not left to the model.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Earnings Report Form<br/><small>formTrigger</small>"])
    N1["Analyst Settings<br/><small>set</small>"]
    N2["Read Report Text<br/><small>extractFromFile</small>"]
    N3["Analyse Results with AI<br/><small>chainLlm</small>"]
    N4["Claude Model<br/><small>lmChatAnthropic</small>"]
    N5["Briefing Schema<br/><small>outputParserStructured</small>"]
    N6["Build Briefing Text<br/><small>code</small>"]
    N7["Create Briefing Doc<br/><small>googleDocs</small>"]
    N8["Fill Briefing Doc<br/><small>googleDocs</small>"]
    N9["Email Briefing<br/><small>gmail</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N6
    N6 --> N7
    N7 --> N8
    N8 --> N9
    N4 -.languageModel.-> N3
    N5 -.outputParser.-> N3

    class N0 trigger
    class N4,N5 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
