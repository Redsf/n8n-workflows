# Finance Docs Q&A in Slack

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Invoices and statements emailed to a finance inbox are indexed automatically. Anyone in the finance Slack channel can then type `/finance` and a question, and Claude answers from those documents.

Built for finance teams who keep searching their inbox for "what did we pay this supplier last month?"

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. Two triggers, **New Finance Email** (Gmail Trigger, with attachments) and **Slack /finance Command** (Webhook), both feed **Finance Settings** (Set). It holds the Qdrant collection and allowed channel, and sets `entry`.
2. **Route by Entry** (Switch):
   - **Store documents:** **Store in Qdrant** (Qdrant Vector Store, insert) with **Attachment Loader**, **Split into Chunks** and **Embeddings (Storing)**.
   - **Answer question:** **Finance Channel Only** (Filter) → **Tell Slack We Are On It** (Respond to Webhook) → **Search Finance Docs** (Qdrant, top matches) → **Gather Passages** (Aggregate) → **Answer from Documents** (Basic LLM Chain with **Claude Model**) → **Post Answer in Slack**.
3. The chain gets today's date, so it can work out what is overdue, and it says when a figure isn't in the documents.

## Sample result

From a test run with two sample Northwind Supplies invoices indexed. Question: "How much did we pay Northwind Supplies in October and is anything overdue?"

```
*October payments to Northwind Supplies Ltd*
• Invoice NW-2291 (GBP 1,240.00, dated 3 Oct 2026) shows "Paid 15 Oct 2026". This is the only October payment in the passages.
• Invoice NW-2310 (GBP 860.50, dated 24 Oct 2026) shows no payment.
*Overdue?*
• Probably yes, for NW-2310. Its terms are "30 days", so I calculated a due date of 23 Nov 2026. As of today (2026-11-27), that's 4 days past due.
```

## Setup (about 20 minutes)

1. **Gmail** — connect an account on **New Finance Email** and label finance emails `finance` (the trigger picks up PDF attachments with that label).
2. **Slack** — create a `/finance` slash command whose Request URL is the **Slack /finance Command** webhook URL; connect an account on **Post Answer in Slack**.
3. **Finance Settings** — set the Qdrant collection and the channel allowed to ask.
4. **Qdrant** — connect an account on **Store in Qdrant** and **Search Finance Docs**.
5. **Embeddings** — connect OpenAI on **Embeddings (Storing)** and **Embeddings (Search)**.
6. **Anthropic** — connect an account on **Claude Model**.
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Replies inside 3 seconds.** Slack gets an instant acknowledgement; the answer follows as a message.
- **Channel-locked.** Only the finance channel can query finance documents.
- **Careful with money.** Answers quote the documents, show the date maths, and ask you to check when a payment might be recorded elsewhere.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["New Finance Email<br/><small>gmailTrigger</small>"])
    N1["Finance Settings<br/><small>set</small>"]
    N2(["Slack /finance Command<br/><small>webhook</small>"])
    N3{{"Route by Entry<br/><small>switch</small>"}}
    N4["Store in Qdrant<br/><small>vectorStoreQdrant</small>"]
    N5["Embeddings (Storing)<br/><small>embeddingsOpenAi</small>"]
    N6["Attachment Loader<br/><small>documentDefaultDataLoader</small>"]
    N7["Split into Chunks<br/><small>textSplitterRecursiveCharacterTextSplitter</small>"]
    N8{{"Finance Channel Only<br/><small>filter</small>"}}
    N9(["Tell Slack We Are On It<br/><small>respondToWebhook</small>"])
    N10["Search Finance Docs<br/><small>vectorStoreQdrant</small>"]
    N11["Embeddings (Search)<br/><small>embeddingsOpenAi</small>"]
    N12["Gather Passages<br/><small>aggregate</small>"]
    N13["Answer from Documents<br/><small>chainLlm</small>"]
    N14["Claude Model<br/><small>lmChatAnthropic</small>"]
    N15["Post Answer in Slack<br/><small>slack</small>"]
    N0 --> N1
    N1 --> N3
    N2 --> N1
    N3 -->|Store documents| N4
    N3 -->|Answer question| N8
    N8 --> N9
    N9 --> N10
    N10 --> N12
    N12 --> N13
    N13 --> N15
    N5 -.embedding.-> N4
    N6 -.document.-> N4
    N7 -.textSplitter.-> N6
    N11 -.embedding.-> N10
    N14 -.languageModel.-> N13

    class N0,N2,N9 trigger
    class N5,N6,N7,N11,N14 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
