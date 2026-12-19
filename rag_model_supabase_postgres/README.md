# Telegram RAG Assistant with Supabase & Postgres Memory

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A Telegram bot that answers user questions by retrieving relevant chunks from a Supabase vector store, while keeping full conversational context in Postgres — combined with the same Google Drive auto-ingestion pipeline used to populate that knowledge base.

Built for teams that want a Telegram-based internal assistant grounded in their own documents, with persistent per-user conversation memory rather than a stateless chatbot.

## What it does

**Ingestion path**
1. **Google Drive Trigger** polls a specific Drive folder every minute for newly created files.
2. **Download File** pulls the new file's binary content.
3. **Store in Supabase** (insert mode) chunks and embeds the document, using **Default Data Loader** to parse the binary and **Embeddings OpenAI** to generate embeddings, writing vectors into the Supabase `documents` table.

**Chat path**
4. **Telegram Trigger** fires on new incoming Telegram messages. **Skip Repeat Message** (Remove Duplicates) drops a message that Telegram delivers twice.
5. **AI Agent** answers the user's message, instructed to search the knowledge base first for factual questions, maintain conversational continuity, keep replies Telegram-friendly, and explicitly say "I don't have enough information on that" rather than hallucinate. It uses **OpenAI Chat Model** (`gpt-5-mini`) for reasoning, **Postgres Chat Memory** (keyed by Telegram chat ID) for persistent conversation history, and the **Search Documents** tool (retrieve-as-tool mode, top 5 matches, backed by **Embeddings OpenAI1**) to search the same `documents` table.
6. **Send Answer** replies to the user in the originating Telegram chat with the agent's output.

## Setup (about 20 minutes)

1. **Google Drive** — connect your OAuth2 account in **Google Drive Trigger** and **Download File**. Replace the watched folder ID (`REPLACE_WITH_FOLDER_ID`) with your own document drop folder.
2. **Supabase** — connect your Supabase API credentials in **Store in Supabase** and **Search Documents** (both use a `documents` table configured for vector search).
3. **Postgres** — connect your Postgres credentials in **Postgres Chat Memory** for persistent, per-chat conversation history.
4. **OpenAI** — add your API key in **Embeddings OpenAI**, **Embeddings OpenAI1**, and **OpenAI Chat Model** (chat model is `gpt-5-mini`).
5. **Telegram** — connect your Telegram bot API credentials in **Telegram Trigger** and **Send Answer**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Error handling

- **Download File** tries up to three times. A failed step stops the run and your error workflow tells you which step it was and why.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
