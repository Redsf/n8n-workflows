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
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Error handling

- The AI steps try up to three times, so one badly formed answer does not end the run. **Run an Actor and get dataset** has no automatic retry, because every Apify run costs money.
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
