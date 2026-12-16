# PDF Q&A with Page Citations

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Drop PDFs into a Google Drive folder and they are indexed page by page. A chat answers questions from them, cites every sentence like [2], and ends with a source list of file and page numbers so anyone can check the answer.

Built for teams with handbooks, contracts or manuals who need answers they can verify, not a chatbot's best guess.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. Two entry points share one flow: **New PDF in Library Folder** (Google Drive Trigger) and **Ask the Library** (Chat Trigger, hosted). **Library Settings** (Set) holds the Pinecone namespace and the number of sources per answer, and notes which entry started the run.
2. **Route by Entry** (Switch):
   - *Index new PDF:* **Download PDF** (Google Drive) → **Read PDF Pages** (Extract from File, one text per page) → **One Item per Page** (Code keeps file name and page number) → **Index Pages in Pinecone** (with **Embeddings (Indexing)**, **Page Loader** and **Split Long Pages**; page number stored as metadata).
   - *Answer question:* **Search Relevant Pages** (Pinecone, with **Embeddings (Search)**) → **Number the Sources** (Code removes duplicates and numbers each page) → **Answer with Citations** (Basic LLM Chain with **Claude Model**) → **Add Source List** (Set) lists only the sources actually cited.

## Sample answer

From a test run with two retrieved handbook pages (and one irrelevant page that was correctly ignored):

> Full-time employees, including new ones, receive 25 days of paid annual leave per year plus public holidays [1]. In the first year, leave is pro-rated based on the employee's start date [1].
>
> Unused days can carry over, up to 5 days into the next leave year [2]. Those days must be used by 31 March [2]. Any further unused days are lost [2].
>
> Sources:
> [1] Employee Handbook 2026.pdf, p. 12
> [2] Employee Handbook 2026.pdf, p. 13

## Setup (about 15 minutes)

1. **Pinecone** — create an index named `pdf-library` with 1536 dimensions (cosine) and connect an API key on both Pinecone nodes.
2. **Embeddings** — connect an OpenAI account on **Embeddings (Indexing)** and **Embeddings (Search)**.
3. **Google Drive** — connect an account and pick the folder to watch.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Library Settings** — change the namespace if you run several libraries in one index.
6. Activate, drop a PDF in the folder, then share the chat URL from **Ask the Library**.
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Every claim is checkable.** Page numbers travel with each chunk from indexing to answer.
- **Only cited sources are listed.** Retrieved-but-unused pages don't pad the source list.
- **Says when it doesn't know.** If the pages don't answer the question, the reply says so.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
