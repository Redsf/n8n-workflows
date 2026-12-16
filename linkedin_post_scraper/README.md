# LinkedIn AI-News Scraper & Rewriter

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A content-sourcing pipeline that scrapes recent posts from a given LinkedIn profile, uses an LLM to filter for genuinely newsworthy AI content, rewrites the approved posts in a natural, non-robotic voice, and logs the results to a spreadsheet for reuse.

Built for content marketers, ghostwriters, or social media teams who track a curated list of LinkedIn creators for AI news and want a ready-to-post, de-hyped rewrite of anything worth resharing — without manually reading every post.

## What it does

1. **On form submission** takes a LinkedIn profile URL and a batch size (how many recent posts to scrape) from a simple intake form.
2. **Run an Actor and get dataset** calls the Apify `linkedin-post` actor with the submitted URL and limit, deep-scraping that profile's recent posts (text, comments, engagement metadata) into a dataset.
3. **Loop Over Items** processes the scraped posts in batches of 5, feeding one post at a time into the filtering step and looping until the dataset is exhausted.
4. **Is It Real AI News?** (AI Agent) evaluates each post's text against a detailed relevance rubric — genuine AI news, tools, workflows, or agent developments are approved; generic motivational content, pure self-promotion, or recycled old news is rejected. It returns a strict `{"verdict": "relevant" | "not_relevant"}` JSON object, validated by the **Structured Output Parser**, running on **Groq Chat Model** (`openai/gpt-oss-120b`).
5. **Relevant?** checks the verdict. Posts marked `relevant` continue to the rewrite; rejected posts go straight back to **Loop Over Items**, so the batch always runs to the end.
6. **Rewrite post** (AI Agent) takes the approved post's original text and rewrites it into a polished, conversational LinkedIn post — stripping corporate jargon, hype, and engagement-bait, restructuring around a strong hook/body/takeaway, and keeping it to roughly 100-250 words. Runs on **OpenAI Chat Model** (`gpt-5-mini`).
7. **Append row in sheet** logs the author, date, original post text, and rewritten post to a Google Sheet.
8. The rewritten output is also fed back into **Loop Over Items** to continue processing the remaining batch.

## Sample request

Send a form submission (or POST to the underlying form-trigger webhook) with:

```json
{
  "URL-1": "https://www.linkedin.com/in/example-creator/",
  "Post scrape each time ": 10
}
```

## Setup (about 20 minutes)

1. **Apify** — connect your Apify OAuth2 account in **Run an Actor and get dataset**. The actor is pinned to `Wpp1BZ6yGWjySadk3` (`supreme_coder/linkedin-post`, a cookie-less LinkedIn post scraper billed around $1 per 1,000 results) — confirm you still want this actor and have credits before running.
2. **Groq** — add your API key in **Groq Chat Model** (model `openai/gpt-oss-120b`), used for the relevance filter.
3. **OpenAI** — add your API key in **OpenAI Chat Model** (model `gpt-5-mini`), used for the rewrite step.
4. **Google Sheets** — connect your OAuth2 account in **Append row in sheet**, and replace the hardcoded spreadsheet ID (`REPLACE_WITH_SPREADSHEET_ID`) with your own tracking sheet. It needs the columns `Author`, `date`, `original post` and `Rewrite post ` (note the trailing space). `Author` and `date` read the actor's `authorName` and `postedAtISO` fields and stay blank if your actor version names them differently.

## Error handling

No dedicated error-handling nodes are present. A failed Apify run, LLM call, or sheet write will fail the execution with no retry or alerting.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["On form submission<br/><small>formTrigger</small>"])
    N1["Run an Actor and get dataset<br/><small>apify</small>"]
    N2["Loop Over Items<br/><small>splitInBatches</small>"]
    N3["Groq Chat Model<br/><small>lmChatGroq</small>"]
    N4["Is It Real AI News?<br/><small>agent</small>"]
    N5["Structured Output Parser<br/><small>outputParserStructured</small>"]
    N6{{"Relevant?<br/><small>if</small>"}}
    N7["OpenAI Chat Model<br/><small>lmChatOpenAi</small>"]
    N8["Append row in sheet<br/><small>googleSheets</small>"]
    N9["Rewrite post<br/><small>agent</small>"]
    N0 --> N1
    N2 -->|loop| N4
    N1 --> N2
    N4 --> N6
    N6 -->|true| N9
    N6 -->|false| N2
    N9 --> N8
    N8 --> N2
    N3 -.languageModel.-> N4
    N5 -.outputParser.-> N4
    N7 -.languageModel.-> N9

    class N0 trigger
    class N3,N5,N7 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
