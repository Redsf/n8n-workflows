# Airtable Rule-Driven Document Extractor

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Pulls data out of PDFs attached in Airtable and writes it into the same record. What gets extracted is decided by a **Field Rules** table: add a row with a field name, type and one-line instruction, and the next document fills that column. No workflow edits needed.

Built for operations teams that process invoices, contracts or forms in Airtable and keep needing "one more field".

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Document Marked Ready** (Airtable Trigger) picks up records where `Status = Ready` and a file is attached, and **Extractor Settings** (Set) holds the status names and a length cap.
2. **Download Attachment** (HTTP Request) → **Read Document Text** (Extract from File).
3. **Load Field Rules** (Airtable, run once) reads the active rules: `Field Name`, `Type` (text, number, date, checkbox) and `Instruction`. **Build Extraction Prompt** (Code) turns them into one prompt per document.
4. **Extract Fields with AI** (Basic LLM Chain with **Claude Model**, temperature 0) returns JSON with exactly those keys, using `null` when a value isn't in the document.
5. **Check Values** (Code) parses the JSON, converts each value to its type and lists anything not found. Complete records become *Extracted*; anything missing or unparseable becomes *Needs Review*, with a note saying what. **Write Back to Airtable** updates the record.

## Sample result

From a test run on a sample invoice with four rules (Invoice Number, Invoice Date, Total, PO Number):

```json
{ "Invoice Number": "INV-1187", "Invoice Date": "2026-11-14", "Total": 18,
  "Status": "Needs Review", "Extraction Notes": "Not found in document: PO Number" }
```

## Setup (about 15 minutes)

1. **Documents table** — fields `Name`, `File` (attachment), `Status` (Ready, Extracted, Needs Review), `Extraction Notes`, `Last Modified` (last modified time), plus one column per rule.
2. **Field Rules table** — `Field Name`, `Type`, `Instruction`, `Active` (checkbox). Field Name must match a Documents column exactly.
3. **Airtable** — connect a personal access token on the trigger, **Load Field Rules** and **Write Back to Airtable**, and replace the `appREPLACEBASE01` / `tbl…` IDs with yours.
4. **Extractor Settings** — change the status names if yours differ.
5. **Anthropic** — connect an account on **Claude Model**.
6. **Error handling:** import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Rules as data.** The people who know the documents control the fields.
- **Never guess.** Missing values stay empty and are flagged, so bad data doesn't slip in.
- **Types checked in code.** Dates, numbers and checkboxes are validated before writing.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Document Marked Ready<br/><small>airtableTrigger</small>"])
    N1["Extractor Settings<br/><small>set</small>"]
    N2["Download Attachment<br/><small>httpRequest</small>"]
    N3["Read Document Text<br/><small>extractFromFile</small>"]
    N4["Load Field Rules<br/><small>airtable</small>"]
    N5["Build Extraction Prompt<br/><small>code</small>"]
    N6["Extract Fields with AI<br/><small>chainLlm</small>"]
    N7["Claude Model<br/><small>lmChatAnthropic</small>"]
    N8["Check Values<br/><small>code</small>"]
    N9["Write Back to Airtable<br/><small>airtable</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N6
    N6 --> N8
    N8 --> N9
    N7 -.languageModel.-> N6

    class N0 trigger
    class N7 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
