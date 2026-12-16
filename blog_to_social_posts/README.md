# Blog Post to Social Posts

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

When your blog publishes a new post, Claude writes a LinkedIn post and an X post from the article in your voice. After a one-tap approval in Slack, both are published.

Built for founders and small marketing teams who write good articles and then forget to share them.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New Blog Post** (RSS Feed Trigger, hourly) → **Social Settings** (Set) holds the brand, voice, LinkedIn person ID and approval channel.
2. **Fetch Article** (HTTP Request) → **Extract Article Text** (HTML, `article` or `main`).
3. **Write Social Posts with AI** (Basic LLM Chain with **Claude Model** and **Social Posts Schema**): LinkedIn 80–150 words with a strong first line and one takeaway; X under 260 characters. Only claims made in the article.
4. **Approve Posts** (Slack, waits up to 2 days) → **Approved?** (If):
   - Yes: **Post to LinkedIn** → **Post to X**.
   - No: **Note Posts Skipped** (Slack).

## Sample output

From a test run with a short sample article:

> **X:** For two years our dashboard led with page views. They rose every month. Revenue didn't move. Now we track sign-ups, 7-day activation, and paid conversions. Activation: 21% → 34%. https://yourblog.com/vanity-metrics

## Setup (about 15 minutes)

1. **Social Settings** — set your blog's feed URL on **New Blog Post**, plus your brand, voice, LinkedIn person ID and Slack channel.
2. **LinkedIn** and **X** — connect accounts on **Post to LinkedIn** and **Post to X**.
3. **Slack** — connect an account on **Approve Posts** and **Note Posts Skipped**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Nothing posts without a tap.** A person approves every post.
- **No invented numbers.** Posts may only use figures that appear in the article.
- **Voice is a setting.** Change tone without touching the prompt.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["New Blog Post<br/><small>rssFeedReadTrigger</small>"])
    N1["Social Settings<br/><small>set</small>"]
    N2["Fetch Article<br/><small>httpRequest</small>"]
    N3["Extract Article Text<br/><small>html</small>"]
    N4["Write Social Posts with AI<br/><small>chainLlm</small>"]
    N5["Claude Model<br/><small>lmChatAnthropic</small>"]
    N6["Social Posts Schema<br/><small>outputParserStructured</small>"]
    N7["Approve Posts<br/><small>slack</small>"]
    N8{{"Approved?<br/><small>if</small>"}}
    N9["Post to LinkedIn<br/><small>linkedIn</small>"]
    N10["Post to X<br/><small>twitter</small>"]
    N11["Note Posts Skipped<br/><small>slack</small>"]
    N12["One Article at a Time<br/><small>splitInBatches</small>"]
    N0 --> N1
    N1 --> N12
    N2 --> N3
    N3 --> N4
    N4 --> N7
    N7 --> N8
    N8 -->|true| N9
    N8 -->|false| N11
    N9 --> N10
    N12 -->|loop| N2
    N10 --> N12
    N11 --> N12
    N5 -.languageModel.-> N4
    N6 -.outputParser.-> N4

    class N0 trigger
    class N5,N6 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
