# AI Document & Invoice Extraction from Google Drive

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Watches a Google Drive folder, works out whether each new file is an invoice, a receipt or a purchase order, reads the matching fields with AI and writes one row to Google Sheets. Incomplete results go to a separate review tab.

Built for finance and back-office teams who receive documents by upload and want sheet-ready data without retyping it.

## What it does

1. **Google Drive Trigger** checks a folder every minute, and **One File at a Time** handles each new file on its own.
2. **Download File** fetches it, and **Check the File** accepts PDF, PNG, JPEG and WEBP up to 20 MB and prepares it for the AI.
3. **File OK?** sends anything else to **Say What Is Wrong**, a Slack note with the reason.
4. **Classify Document with AI** (HTTP Request to OpenAI, `gpt-5-mini`) looks at the document itself, and **Parse Classification** reads the answer.
5. **Build Extraction Prompt** picks the field list for an invoice, a receipt or a purchase order, and **Extract Data with AI** reads the document with it.
6. **Parse & Validate Extraction** checks for missing essentials and rates the result COMPLETE, PARTIAL or POOR. An unclear document type is never rated COMPLETE.
7. **Complete?** writes complete rows with **Save Extraction** to "Extractions" and everything else with **Flag for Review** to "Needs Review". Then the next file starts.

## Setup (about 15 minutes)

1. **Google Drive** — connect an account on **Google Drive Trigger** and **Download File**, and pick your folder.
2. **OpenAI** — select your OpenAI credential on **Classify Document with AI** and **Extract Data with AI**.
3. **Google Sheets** — connect an account and set your spreadsheet on **Save Extraction** and **Flag for Review**. Create the tabs "Extractions" and "Needs Review"; the columns are added from the field names.
4. **Slack** — connect an account on **Say What Is Wrong** and **Tell the Team** and pick a channel.

## Error handling

The two AI calls retry three times. An unreadable AI answer becomes a row in "Needs Review" instead of a failed run. **Error Trigger** → **Tell the Team** posts other failures to Slack.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart LR
    subgraph G0 ["Google Drive Trigger"]
        N0{{"Complete?<br/><small>if</small>"}}
        N1(["Google Drive Trigger<br/><small>googleDriveTrigger</small>"])
        N2["Download File<br/><small>googleDrive</small>"]
        N3["Check the File<br/><small>code</small>"]
        N4["Classify Document with AI<br/><small>httpRequest</small>"]
        N5["Parse Classification<br/><small>code</small>"]
        N6["Build Extraction Prompt<br/><small>code</small>"]
        N7["Extract Data with AI<br/><small>httpRequest</small>"]
        N8["Parse &amp; Validate Extraction<br/><small>code</small>"]
        N9["Save Extraction<br/><small>googleSheets</small>"]
        N10["Flag for Review<br/><small>googleSheets</small>"]
        N11["One File at a Time<br/><small>splitInBatches</small>"]
        N12{{"File OK?<br/><small>if</small>"}}
        N13["Say What Is Wrong<br/><small>slack</small>"]
    end
    subgraph G1 ["Error handling"]
        N14(["Error Trigger<br/><small>errorTrigger</small>"])
        N15["Tell the Team<br/><small>slack</small>"]
    end
    N0 -->|true| N9
    N0 -->|false| N10
    N1 --> N11
    N2 --> N3
    N3 --> N12
    N4 --> N5
    N5 --> N6
    N6 --> N7
    N7 --> N8
    N8 --> N0
    N9 --> N11
    N10 --> N11
    N11 -->|loop| N2
    N12 -->|true| N4
    N12 -->|false| N13
    N13 --> N11
    N14 --> N15

    class N1 trigger
    class N14 errorPath
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
