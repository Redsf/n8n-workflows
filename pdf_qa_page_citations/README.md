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

```mermaid
flowchart TD
    N0(["New PDF in Library Folder<br/><small>googleDriveTrigger</small>"])
    N1["Library Settings<br/><small>set</small>"]
    N2(["Ask the Library<br/><small>chatTrigger</small>"])
    N3{{"Route by Entry<br/><small>switch</small>"}}
    N4["Download PDF<br/><small>googleDrive</small>"]
    N5["Read PDF Pages<br/><small>extractFromFile</small>"]
    N6["One Item per Page<br/><small>code</small>"]
    N7["Index Pages in Pinecone<br/><small>vectorStorePinecone</small>"]
    N8["Embeddings (Indexing)<br/><small>embeddingsOpenAi</small>"]
    N9["Page Loader<br/><small>documentDefaultDataLoader</small>"]
    N10["Split Long Pages<br/><small>textSplitterRecursiveCharacterTextSplitter</small>"]
    N11["Search Relevant Pages<br/><small>vectorStorePinecone</small>"]
    N12["Embeddings (Search)<br/><small>embeddingsOpenAi</small>"]
    N13["Number the Sources<br/><small>code</small>"]
    N14["Answer with Citations<br/><small>chainLlm</small>"]
    N15["Claude Model<br/><small>lmChatAnthropic</small>"]
    N16["Add Source List<br/><small>set</small>"]
    N0 --> N1
    N1 --> N3
    N2 --> N1
    N3 -->|Index new PDF| N4
    N3 -->|Answer question| N11
    N4 --> N5
    N5 --> N6
    N6 --> N7
    N11 --> N13
    N13 --> N14
    N14 --> N16
    N8 -.embedding.-> N7
    N9 -.document.-> N7
    N10 -.textSplitter.-> N9
    N12 -.embedding.-> N11
    N15 -.languageModel.-> N14

    class N0,N2 trigger
    class N8,N9,N10,N12,N15 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
