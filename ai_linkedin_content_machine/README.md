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

## Error handling

The Quality Gate enforces a minimum 7/10 score plus three critical checks (word count, hashtag count, closing question) before a post is allowed to publish; anything that fails is rewritten by **Regenerate & Fix Post** and checked again, up to three times. There is no Error Trigger in this workflow. Import [Workflow Error Handler](../workflow_error_handler) and select it under *Workflow settings → Error workflow* to be told when a run fails.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0["Aggregate &amp; Rank Topics<br/><small>code</small>"]
    N1["Quality Gate Check<br/><small>code</small>"]
    N2{{"Quality Gate<br/><small>if</small>"}}
    N3["Regenerate &amp; Fix Post<br/><small>openAi</small>"]
    N4["Merge Post + Image<br/><small>code</small>"]
    N5["Post to LinkedIn<br/><small>linkedIn</small>"]
    N6["Log Success<br/><small>code</small>"]
    N7["Stop: Needs a Person<br/><small>code</small>"]
    N8(["When clicking ‘Execute workflow’<br/><small>manualTrigger</small>"])
    N9["Reddit<br/><small>apify</small>"]
    N10["TechCrunch<br/><small>rssFeedRead</small>"]
    N11["The Verge<br/><small>rssFeedRead</small>"]
    N12["Wired<br/><small>rssFeedRead</small>"]
    N13["Google_trends search<br/><small>serpApi</small>"]
    N14["Merge<br/><small>merge</small>"]
    N15["OpenAI Chat Model<br/><small>lmChatOpenAi</small>"]
    N16["Generate an image<br/><small>googleGemini</small>"]
    N17["Google Gemini Chat Model<br/><small>lmChatGoogleGemini</small>"]
    N18["Image generation<br/><small>agent</small>"]
    N19["For text content<br/><small>agent</small>"]
    N20{{"Tries Left?<br/><small>if</small>"}}
    N0 --> N19
    N1 --> N2
    N2 -->|true| N18
    N2 -->|false| N20
    N3 --> N1
    N4 --> N5
    N5 --> N6
    N8 --> N9
    N8 --> N10
    N8 --> N11
    N8 --> N12
    N8 --> N13
    N9 --> N14
    N10 --> N14
    N11 --> N14
    N12 --> N14
    N13 --> N14
    N14 --> N0
    N16 --> N4
    N18 --> N16
    N19 --> N1
    N20 -->|true| N3
    N20 -->|false| N7
    N15 -.languageModel.-> N19
    N17 -.languageModel.-> N18

    class N8 trigger
    class N15,N17 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
