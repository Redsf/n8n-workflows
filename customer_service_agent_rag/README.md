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
4. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Error handling

- A failed step stops the run and your error workflow tells you which step it was and why.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
