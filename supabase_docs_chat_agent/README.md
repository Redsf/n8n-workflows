# Supabase Docs Chat Agent

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Files uploaded to a Supabase Storage bucket are indexed automatically into Supabase pgvector. A team chat agent answers questions from them and names the files it used.

Built for teams already on Supabase who want an internal knowledge assistant without adding another vendor.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. Two entry points share one flow: **New File in Storage** (Webhook from a Supabase database webhook on `storage.objects`) and **Team Docs Chat** (Chat Trigger, available inside n8n). **Docs Settings** (Set) holds the project URL, bucket and table, and notes which entry started the run.
2. **Route by Entry** (Switch):
   - *Index new file:* **Supported File Type** (Filter: right bucket; PDF, TXT, MD, DOCX or CSV) → **Download from Storage** (HTTP Request with the Supabase credential) → **Index in Supabase** (with **Embeddings (Indexing)**, **File Loader** and **Split into Chunks**; file name stored as metadata).
   - *Answer question:* **Docs Agent** (AI Agent with **Claude Model**, **Chat Memory** and the **Search Team Docs** tool) answers only from the documents and names the file.

## Sample answer

From a test run with a sample finance policy:

> For expenses over £500: your line manager's approval in Expensify isn't enough. You also need sign-off from the finance director, before you buy, using the Purchase Request form. Upload your receipts within 14 days. (finance-policy.pdf)

## Setup (about 20 minutes)

1. **Supabase vector table** — run Supabase's LangChain setup SQL to create the `documents` table and `match_documents` function (pgvector, 1536 dimensions).
2. **Supabase webhook** — *Database → Webhooks → storage.objects → INSERT*, POST to this workflow's production URL.
3. **Docs Settings** — set your project URL and bucket name.
4. **Supabase** — connect a service-role credential on **Download from Storage**, **Index in Supabase** and **Search Team Docs**.
5. **Embeddings** — connect an OpenAI account on both embeddings nodes.
6. **Anthropic** — connect an account on **Claude Model**.
7. **Webhook key** — on **New File in Storage**, create a *Header Auth* credential: name `X-Webhook-Key`, value a long random text. In Supabase, add it under *HTTP Headers* of the database webhook. Calls without the key are refused.
8. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **One platform.** Storage, vectors and auth all stay in your Supabase project.
- **Indexing is automatic.** Upload a file; it's searchable a minute later.
- **Answers name their source.** Every reply ends with the file it came from.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
