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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
