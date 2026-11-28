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
   - **Answer customer:** **Text Messages Only** (Filter) → **Knowledge Bot** (AI Agent with **Claude Model**, **Chat Memory** per phone number and **Search Knowledge Base**, a Qdrant retrieve tool) → **Send WhatsApp Reply**.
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

```mermaid
flowchart TD
    N0(["New Knowledge Doc<br/><small>googleDriveTrigger</small>"])
    N1["Bot Settings<br/><small>set</small>"]
    N2(["New WhatsApp Message<br/><small>whatsAppTrigger</small>"])
    N3{{"Route by Entry<br/><small>switch</small>"}}
    N4["Download Doc<br/><small>googleDrive</small>"]
    N5["Add to Qdrant<br/><small>vectorStoreQdrant</small>"]
    N6["Embeddings (Learning)<br/><small>embeddingsOpenAi</small>"]
    N7["Doc Loader<br/><small>documentDefaultDataLoader</small>"]
    N8["Split into Chunks<br/><small>textSplitterRecursiveCharacterTextSplitter</small>"]
    N9{{"Text Messages Only<br/><small>filter</small>"}}
    N10["Knowledge Bot<br/><small>agent</small>"]
    N11["Claude Model<br/><small>lmChatAnthropic</small>"]
    N12["Chat Memory<br/><small>memoryBufferWindow</small>"]
    N13["Search Knowledge Base<br/><small>vectorStoreQdrant</small>"]
    N14["Embeddings (Search)<br/><small>embeddingsOpenAi</small>"]
    N15["Send WhatsApp Reply<br/><small>whatsApp</small>"]
    N0 --> N1
    N1 --> N3
    N2 --> N1
    N3 -->|Learn new doc| N4
    N3 -->|Answer customer| N9
    N4 --> N5
    N9 --> N10
    N10 --> N15
    N6 -.embedding.-> N5
    N7 -.document.-> N5
    N8 -.textSplitter.-> N7
    N11 -.languageModel.-> N10
    N12 -.memory.-> N10
    N13 -.tool.-> N10
    N14 -.embedding.-> N13

    class N0,N2 trigger
    class N6,N7,N8,N11,N12,N13,N14 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
