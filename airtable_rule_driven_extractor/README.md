# Airtable Rule-Driven Document Extractor

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Pulls data out of PDFs attached in Airtable and writes it into the same record. What gets extracted is decided by a **Field Rules** table: add a row with a field name, type and one-line instruction, and the next document fills that column. No workflow edits needed.

Built for operations teams that process invoices, contracts or forms in Airtable and keep needing "one more field".

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Document Marked Ready** (Airtable Trigger) picks up records in your Documents table where `Status = Ready` and a file is attached.
2. **Download Attachment** (HTTP Request) → **Read Document Text** (Extract from File, PDF).
3. **Load Field Rules** (Airtable, run once) reads the active rows of the Field Rules table: `Field Name`, `Type` (text, number, date, checkbox), `Instruction`.
4. **Build Extraction Prompt** (Code) turns the rules into one prompt per document.
5. **Extract Fields** (Basic LLM Chain, **Claude (Extraction)**, temperature 0) returns JSON with exactly those keys, using `null` when a value isn't in the document.
6. **Check Values** (Code) parses the JSON, converts each value to its type and lists anything not found. Complete records become **Extracted**; anything missing or unparseable becomes **Needs Review**, with a note saying what.
7. **Write Back to Airtable** updates the record.
8. **On Workflow Error** → **Describe Failure** → **Alert Ops on Slack**.

## Sample result

From a test run on a sample invoice with four rules (Invoice Number, Invoice Date, Total, PO Number):

```json
{ "Invoice Number": "INV-1187", "Invoice Date": "2026-11-14", "Total": 18,
  "Status": "Needs Review", "Extraction Notes": "Not found in document: PO Number" }
```

## Setup (about 15 minutes)

1. **Documents table:** fields `Name`, `File` (attachment), `Status` (single select: Ready, Extracted, Needs Review), `Extraction Notes`, `Last Modified` (last modified time), plus one column per rule.
2. **Field Rules table:** `Field Name`, `Type`, `Instruction`, `Active` (checkbox). Field Name must match a Documents column exactly.
3. **Airtable:** a personal access token credential on the trigger and both Airtable nodes; set the base and table IDs.
4. **Claude:** connect an Anthropic account on **Claude (Extraction)**.

## Design choices

- **Rules as data.** The people who know the documents control the fields.
- **Never guess.** Missing values stay empty and are flagged, so bad data doesn't slip in.
- **Types checked in code.** Dates, numbers and checkboxes are validated before writing.
- **Errors in the same workflow.**

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart LR
    subgraph G0 ["Document Marked Ready"]
        N0(["Document Marked Ready<br/><small>airtableTrigger</small>"])
        N1["Download Attachment<br/><small>httpRequest</small>"]
        N2["Read Document Text<br/><small>extractFromFile</small>"]
        N3["Load Field Rules<br/><small>airtable</small>"]
        N4["Build Extraction Prompt<br/><small>code</small>"]
        N5["Extract Fields<br/><small>chainLlm</small>"]
        N6["Claude (Extraction)<br/><small>lmChatAnthropic</small>"]
        N7["Check Values<br/><small>code</small>"]
        N8["Write Back to Airtable<br/><small>airtable</small>"]
    end
    subgraph G1 ["Error handling"]
        N9(["On Workflow Error<br/><small>errorTrigger</small>"])
        N10["Describe Failure<br/><small>code</small>"]
        N11["Alert Ops on Slack<br/><small>slack</small>"]
    end
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N7
    N7 --> N8
    N9 --> N10
    N10 --> N11
    N6 -.languageModel.-> N5

    class N0 trigger
    class N9 errorPath
    class N6 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
