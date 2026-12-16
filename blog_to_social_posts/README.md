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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
