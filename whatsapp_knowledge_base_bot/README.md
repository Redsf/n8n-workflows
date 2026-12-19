# WhatsApp Knowledge Base Bot

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Drop a document into a Google Drive folder and the bot learns it. Customers then ask questions on WhatsApp and a Claude agent answers only from those documents.

Built for businesses whose answers live in policy docs, price lists and guides, and who want WhatsApp replies that stay accurate when those docs change.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. Two triggers, **New Knowledge Doc** (Google Drive Trigger, file created in a folder) and **New WhatsApp Message** (WhatsApp Trigger), both feed **Bot Settings** (Set). It holds the business name, WhatsApp phone number ID and Qdrant collection, and sets `entry`.
2. **Route by Entry** (Switch):
   - **Learn new doc:** **Download Doc** (Google Drive) → **Add to Qdrant** (Qdrant Vector Store, insert) with **Doc Loader**, **Split into Chunks** and **Embeddings (Learning)**.
   - **Answer customer:** **Text Messages Only** (Filter) → **Skip Repeat Message** (Remove Duplicates, for messages WhatsApp delivers twice) → **Knowledge Bot** (AI Agent with **Claude Model**, **Chat Memory** per phone number and **Search Knowledge Base**, a Qdrant retrieve tool) → **Send WhatsApp Reply**.
3. The agent answers only from what the search returns and offers to pass anything else to the team.

## Sample result

From a test run, after indexing a sample returns policy. Message: "Can I return something I bought 40 days ago?"

> Thanks for asking! Our full-refund returns window is 30 days from delivery for unused items, so 40 days is past that. After 30 days we can sometimes offer store credit, but that's at our discretion. If you'd like, send me your order details and I'll pass it to the team to review.

## Setup (about 20 minutes)

1. **Google Drive** — connect an account on **New Knowledge Doc** and **Download Doc**, and pick the folder to watch.
2. **WhatsApp Business Cloud** — connect a WhatsApp Trigger credential on **New WhatsApp Message** and an API credential on **Send WhatsApp Reply**.
3. **Bot Settings** — set your business name, WhatsApp phone number ID and Qdrant collection name.
4. **Qdrant** — connect an account on **Add to Qdrant** and **Search Knowledge Base**.
5. **Embeddings** — connect OpenAI on **Embeddings (Learning)** and **Embeddings (Search)** (both must use the same model).
6. **Anthropic** — connect an account on **Claude Model**.
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **One workflow, two jobs.** Learning and answering share one Settings node, so the collection name can't drift between them.
- **Drive is the admin panel.** Updating the bot means adding a file, no workflow edits.
- **Honest fallback.** If the documents don't cover a question, the bot says it will pass it to the team instead of guessing.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
