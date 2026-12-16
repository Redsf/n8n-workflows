# Customer Service Agent with RAG

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Watches a Gmail inbox, answers customer questions from your own documents in Supabase, and leaves a finished reply as a draft in the same email thread.

Built for small support teams who want first replies grounded in their own policies, FAQs and product documents, with a person pressing Send.

## What it does

1. **Gmail Trigger** checks the inbox every minute.
2. **Skip Automated Mail** (Code) drops newsletters, receipts, bounces and automatic replies, and passes on the full message text and the sender's name.
3. **Find the Answer** (AI Agent, **OpenAI Chat Model**, `gpt-5-mini`) looks up the answer with **Search Your Documents**, a Supabase vector store tool on the `documents` table with **Embeddings OpenAI**. **Simple Memory** is keyed on the email thread.
4. **Write the Email** (AI Agent, **OpenAI Chat Model1**) turns that answer into a polite email without adding facts.
5. **Save as Draft** (Gmail) puts it as a draft in the same thread. Nothing is sent automatically.

## Setup (about 15 minutes)

1. **Gmail** — connect an account on **Gmail Trigger** and **Save as Draft**.
2. **OpenAI** — add your API key on both chat models and **Embeddings OpenAI**.
3. **Supabase** — connect your project on **Search Your Documents**. It needs a `documents` table filled with your content; [RAG Model with Supabase & Postgres](../rag_model_supabase_postgres) can fill it.

## Error handling

There is no Error Trigger in this workflow. Import [Workflow Error Handler](../workflow_error_handler) and select it under *Workflow settings → Error workflow* to be told when a run fails.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Gmail Trigger<br/><small>gmailTrigger</small>"])
    N1["Find the Answer<br/><small>agent</small>"]
    N2["OpenAI Chat Model<br/><small>lmChatOpenAi</small>"]
    N3["Simple Memory<br/><small>memoryBufferWindow</small>"]
    N4["Search Your Documents<br/><small>vectorStoreSupabase</small>"]
    N5["Embeddings OpenAI<br/><small>embeddingsOpenAi</small>"]
    N6["Write the Email<br/><small>agent</small>"]
    N7["OpenAI Chat Model1<br/><small>lmChatOpenAi</small>"]
    N8["Skip Automated Mail<br/><small>code</small>"]
    N9["Save as Draft<br/><small>gmail</small>"]
    N0 --> N8
    N1 --> N6
    N8 --> N1
    N6 --> N9
    N2 -.languageModel.-> N1
    N3 -.memory.-> N1
    N4 -.tool.-> N1
    N5 -.embedding.-> N4
    N7 -.languageModel.-> N6

    class N0 trigger
    class N2,N3,N4,N5,N7 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
