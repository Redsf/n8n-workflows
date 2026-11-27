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
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **One platform.** Storage, vectors and auth all stay in your Supabase project.
- **Indexing is automatic.** Upload a file; it's searchable a minute later.
- **Answers name their source.** Every reply ends with the file it came from.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["New File in Storage<br/><small>webhook</small>"])
    N1["Docs Settings<br/><small>set</small>"]
    N2(["Team Docs Chat<br/><small>chatTrigger</small>"])
    N3{{"Route by Entry<br/><small>switch</small>"}}
    N4{{"Supported File Type<br/><small>filter</small>"}}
    N5["Download from Storage<br/><small>httpRequest</small>"]
    N6["Index in Supabase<br/><small>vectorStoreSupabase</small>"]
    N7["Embeddings (Indexing)<br/><small>embeddingsOpenAi</small>"]
    N8["File Loader<br/><small>documentDefaultDataLoader</small>"]
    N9["Split into Chunks<br/><small>textSplitterRecursiveCharacterTextSplitter</small>"]
    N10["Docs Agent<br/><small>agent</small>"]
    N11["Claude Model<br/><small>lmChatAnthropic</small>"]
    N12["Chat Memory<br/><small>memoryBufferWindow</small>"]
    N13["Search Team Docs<br/><small>vectorStoreSupabase</small>"]
    N14["Embeddings (Search)<br/><small>embeddingsOpenAi</small>"]
    N0 --> N1
    N1 --> N3
    N2 --> N1
    N3 -->|Index new file| N4
    N3 -->|Answer question| N10
    N4 --> N5
    N5 --> N6
    N7 -.embedding.-> N6
    N8 -.document.-> N6
    N9 -.textSplitter.-> N8
    N11 -.languageModel.-> N10
    N12 -.memory.-> N10
    N13 -.tool.-> N10
    N14 -.embedding.-> N13

    class N0,N2 trigger
    class N7,N8,N9,N11,N12,N13,N14 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
