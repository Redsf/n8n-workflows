# AI LinkedIn Content Machine

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

An end-to-end content pipeline that researches trending AI and tech topics across Reddit, RSS news feeds and Google Trends, writes a fully-formatted LinkedIn post with a matching AI-generated image, runs the draft through an automated quality gate, and publishes it straight to LinkedIn.

Built for founders, consultants and thought leaders in the AI/tech space who want a steady stream of on-brand LinkedIn content without spending an hour a day writing and formatting posts.

## What it does

1. **When clicking 'Execute workflow'** starts the run manually and fans out to five research sources in parallel.
2. **Reddit** (Apify actor) scrapes hot posts from r/technology, r/artificial and r/MachineLearning.
3. **TechCrunch**, **The Verge** and **Wired** RSS nodes pull the latest articles from each outlet.
4. **Google_trends search** (SerpApi) fetches current search-interest data for AI/automation/n8n keywords.
5. **Merge** combines all five sources into one item.
6. **Aggregate & Rank Topics** (Code) normalizes every item, removes duplicates by title fingerprint, scores each topic for relevance using keyword weighting, recency and engagement, and picks the single top-ranked topic.
7. **For text content** (LangChain Agent, backed by **OpenAI Chat Model** on GPT-5-mini) writes the LinkedIn post — hook, body, closing question and hashtags — following a strict ghostwriting system prompt (no weak openers, no buzzwords, 150–300 words).
8. For a post that passes, **Image generation** (LangChain Agent, backed by **Google Gemini Chat Model**) and **Generate an image** (Gemini 2.5 Flash "Nano Banana" image model) produce a matching visual for the post.
9. **Quality Gate Check** (Code) runs the drafted post through 10 automated checks — word count, hook strength, hashtag count/placement, paragraph length, buzzword usage, closing question quality, character count — and computes a pass/fail verdict plus a fix list.
10. **Quality Gate** (IF) branches on `approved`. Failing posts go through **Tries Left?** to **Regenerate & Fix Post** (OpenAI `gpt-5-mini`), which rewrites the post from the list of problems and has it checked again. After three tries, **Stop: Needs a Person** ends the run and nothing is published.
11. **Merge Post + Image** (Code) combines the final post text with the generated image.
12. **Post to LinkedIn** publishes the post with the attached image to the configured LinkedIn person profile.
13. **Log Success** (Code) logs the published post ID, topic, source and stats to the execution log.

## Setup (about 20 minutes)

1. **Apify** — add your Apify OAuth2 credentials in the **Reddit** node (uses the "Reddit Posts Scraper" actor).
2. **SerpApi** — add your SerpApi key in **Google_trends search** for Google Trends data.
3. **OpenAI** — add your API key in **OpenAI Chat Model** (used by the post-writing agent, GPT-5-mini) and in **Regenerate & Fix Post** (`gpt-5-mini`).
4. **Google Gemini** — add your Google Gemini (PaLM) API key in **Google Gemini Chat Model** and **Generate an image** (Nano Banana image model).
5. **LinkedIn** — connect LinkedIn OAuth2 in **Post to LinkedIn** and replace `REPLACE_WITH_YOUR_PERSON_ID` with your own.
6. No webhook or external trigger is required — this workflow runs on demand or can be wired to a Schedule Trigger for daily automated posting.
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Error handling

- The Quality Gate enforces a minimum 7/10 score plus three critical checks (word count, hashtag count, closing question) before a post is published. Anything that fails is rewritten by **Regenerate & Fix Post** and checked again, up to three times.
- The news sources and the AI steps try up to three times. **Post to LinkedIn** has no automatic retry, so a slow answer can never publish the same post twice.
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
