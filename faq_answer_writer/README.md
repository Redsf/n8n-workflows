# FAQ Answer Writer

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every Monday, Claude answers each unanswered question in your FAQ sheet using only your knowledge doc, quotes the sentence it relied on, and marks anything it couldn't answer confidently for a person to review.

Built for teams that collect customer questions faster than they write help content.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Every Monday 9am** (Schedule) → **FAQ Settings** (Set) holds the FAQ sheet, knowledge doc, brand, confidence threshold and Slack channel.
2. **Load Knowledge Doc** (Google Docs) → **Load FAQ Sheet** (Google Sheets) → **Unanswered Only** (Filter).
3. **Write Answer with AI** (Basic LLM Chain with **Claude Model** and **Answer Schema**) writes a 2–4 sentence answer from the knowledge doc only, quotes its source, and gives a confidence score. If the doc doesn't cover it, the answer stays empty with a note explaining the gap.
4. **Mark Review Status** (Set): *Ready to publish* at or above the threshold, otherwise *Needs review*.
5. **Save Answer to Sheet** (Google Sheets, matched by question) → **Collect Results** → **Tell Content Reviewer** (Slack).

## Sample output

From a test run with a cleaning company's knowledge doc:

| Question | Status | Answer |
|---|---|---|
| Can I cancel my booking? | Ready to publish | Yes, you can cancel your booking. Cancellation is free up to 24 hours before your visit. If you cancel later than that, you will be charged 50% of the booking. |
| Do you clean offices in Liverpool? | Needs review | *(empty: the knowledge base only covers homes in Greater Manchester)* |

## Setup (about 10 minutes)

1. **FAQ Settings** — set the FAQ sheet ID, your knowledge doc URL, brand name, confidence threshold (default 0.75) and Slack channel.
2. **Google Sheets** — give the sheet an `FAQ` tab with `Question, Category, Answer, Source, Status, Note, Answered At`.
3. **Google Docs** and **Google Sheets** — connect accounts on **Load Knowledge Doc**, **Load FAQ Sheet** and **Save Answer to Sheet**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Slack** — connect an account on **Tell Content Reviewer**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **One source of truth.** Answers come only from your knowledge doc, with the exact sentence quoted.
- **Gaps are shown, not hidden.** Questions the doc can't answer stay empty with a note, so you know what to add.
- **Existing answers are left alone.** Only blank rows are filled.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
