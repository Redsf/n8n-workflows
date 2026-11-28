# Instagram Content Planner

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every Monday morning this workflow reads the feeds your niche talks about, picks the week's live topics, and has Claude plan five Instagram posts with captions, hashtags and a photo or reel idea. The plan lands in a Google Sheets content calendar as drafts, and the team gets a Slack summary.

Built for small brands and social media managers who want a week of on-trend post ideas ready before Monday's standup, without anything going live unchecked.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Every Monday 8am** (Schedule) → **Content Settings** (Set) holds the brand, niche, voice, posts per week, feed list, calendar sheet and Slack channel.
2. **One Item per Feed** (Split Out) → **Read Trend Feed** (RSS Read; a broken feed is skipped, not fatal).
3. **Rank This Week's Topics** (Code) keeps the last 7 days, removes duplicates and passes up to 20 topics on.
4. **Plan Posts with AI** (Basic LLM Chain with **Claude Model** and **Post Plan Schema**) plans one post per day: format, topic, caption, hashtags, visual idea and source link. It is told never to copy a source or claim facts the topics don't support.
5. **One Item per Post** (Split Out) → **Build Calendar Row** (Set) → **Add to Content Calendar** (Google Sheets, status *Draft*).
6. **Collect Planned Posts** (Aggregate) → **Share Plan with Team** (Slack).

## Sample output

From a test run with five sample coffee-niche headlines, one calendar row:

```json
{ "Day": "Tuesday", "Format": "Reel", "Topic": "Cold brew concentrate tasting sour",
  "Caption": "Cold brew concentrate tasting a bit sour? You're not alone... Change just one variable per batch and keep notes so you know what helped.\n\n#coldbrew #coldbrewconcentrate #homecoffee #coffeetips #brewathome",
  "Visual Idea": "Reel of a jar of cold brew being strained, with on-screen text listing the three variables to tweak one at a time.", "Status": "Draft" }
```

## Setup (about 10 minutes)

1. **Content Settings** — set your brand, niche, brand voice, posts per week, the RSS feeds to watch (subreddits, blogs, news), the calendar sheet ID and the Slack channel.
2. **Google Sheets** — give the sheet a `Calendar` tab with `Week Of, Day, Format, Topic, Caption, Visual Idea, Source, Status`.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Google Sheets** and **Slack** — connect accounts on **Add to Content Calendar** and **Share Plan with Team**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Drafts, not auto-posting.** A person approves every post in the sheet before it goes live.
- **Grounded in this week.** Ideas come from real feed items, each with its source link.
- **Feeds are settings.** Change niche by changing a list, not the workflow.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Every Monday 8am<br/><small>scheduleTrigger</small>"])
    N1["Content Settings<br/><small>set</small>"]
    N2["One Item per Feed<br/><small>splitOut</small>"]
    N3["Read Trend Feed<br/><small>rssFeedRead</small>"]
    N4["Rank This Week's Topics<br/><small>code</small>"]
    N5["Plan Posts with AI<br/><small>chainLlm</small>"]
    N6["Claude Model<br/><small>lmChatAnthropic</small>"]
    N7["Post Plan Schema<br/><small>outputParserStructured</small>"]
    N8["One Item per Post<br/><small>splitOut</small>"]
    N9["Build Calendar Row<br/><small>set</small>"]
    N10["Add to Content Calendar<br/><small>googleSheets</small>"]
    N11["Collect Planned Posts<br/><small>aggregate</small>"]
    N12["Share Plan with Team<br/><small>slack</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N8
    N8 --> N9
    N9 --> N10
    N10 --> N11
    N11 --> N12
    N6 -.languageModel.-> N5
    N7 -.outputParser.-> N5

    class N0 trigger
    class N6,N7 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
