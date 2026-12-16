# Insurance Quote Comparison Sheet

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A prospect fills in a quote form. Claude ranks your carriers against your own appetite sheet (coverage, states, industries, exclusions), a new comparison spreadsheet is created with one row per carrier and the questions to ask, the prospect is saved in HubSpot, and the agent gets the link in Slack.

Built for independent agencies where every new commercial quote starts with someone flipping through carrier appetite guides.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Quote Request Form** (Form) collects business, coverage, state, revenue and employees, then **Quote Settings** (Set) holds the appetite sheet and Slack channel.
2. **Read Carrier Appetite** (Google Sheets) loads your carrier rows. **Rank Carriers** (Basic LLM Chain with **Claude Model** and **Carrier Schema**) shortlists 3-5 carriers using only those rows.
3. **Create Comparison Sheet** (Google Sheets) makes a new spreadsheet, **Comparison Rows** (Code) builds one row per carrier with empty premium and deductible columns, and **Write Comparison Rows** (Google Sheets) fills it.
4. **Save Prospect to HubSpot** (HubSpot) and **Notify Agent** (Slack) with the summary, sheet link and phone number.

**Carriers tab columns:** `carrier`, `lines`, `states`, `industries`, `excluded`, `minPremium`, `notes`.

## Setup (about 15 minutes)

1. **Quote Settings** — set the appetite sheet ID and Slack channel.
2. **Google Sheets** — connect an account on **Read Carrier Appetite**, **Create Comparison Sheet** and **Write Comparison Rows**.
3. **Anthropic** — connect an account on **Claude Model**.
4. **HubSpot** — connect a private app token on **Save Prospect to HubSpot**.
5. **Slack** — connect an account on **Notify Agent**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **No invented prices.** Claude shortlists and explains; premiums come from the carriers and are typed into the sheet.
- **Your appetite sheet is the source.** Claude can only pick carriers that are on it, for reasons that are on it.
- **One sheet per prospect.** The agent gets a working document, not a chat message, to fill in as quotes return.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Quote Request Form<br/><small>formTrigger</small>"])
    N1["Quote Settings<br/><small>set</small>"]
    N2["Read Carrier Appetite<br/><small>googleSheets</small>"]
    N3["Rank Carriers<br/><small>chainLlm</small>"]
    N4["Claude Model<br/><small>lmChatAnthropic</small>"]
    N5["Carrier Schema<br/><small>outputParserStructured</small>"]
    N6["Create Comparison Sheet<br/><small>googleSheets</small>"]
    N7["Comparison Rows<br/><small>code</small>"]
    N8["Write Comparison Rows<br/><small>googleSheets</small>"]
    N9["Save Prospect to HubSpot<br/><small>hubspot</small>"]
    N10["Notify Agent<br/><small>slack</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N6
    N6 --> N7
    N7 --> N8
    N8 --> N9
    N9 --> N10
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
