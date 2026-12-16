# LinkedIn Comment Responder

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A scheduled workflow that polls a specific LinkedIn post for new comments, drafts an AI reply to each one, posts the reply back to LinkedIn, and logs every exchange to Google Sheets.

Built for creators and thought leaders who post regularly on LinkedIn and want to keep engagement high by replying to every comment without manually checking the post throughout the day.

## What it does

1. **Schedule Trigger** runs every 15 minutes, and **Post Settings** (Set) holds the post, your LinkedIn ID and your voice.
2. **Fetch LinkedIn Comments** → **Split Comments** load the comments on that post.
3. **Only New Comments** (Code) remembers what was handled and skips your own comments, so nobody gets two replies.
4. **Extract Comment Data** → **AI Agent** (**Groq Chat Model**) writes a reply of one or two sentences. For complaints, spam or anything only you can know, it answers SKIP.
5. **Prepare Reply Data** → **Safe to Reply?** lets real replies through to **Post Reply to LinkedIn**.
6. **Log to Google Sheets** saves every comment, including the skipped ones for you to answer.

## Setup (about 15 minutes)

1. **LinkedIn** — connect LinkedIn OAuth2 on **Fetch LinkedIn Comments** and **Post Reply to LinkedIn**. Your LinkedIn app needs permission to read and write comments.
2. **Post Settings** — fill in the post ID, your person ID and your voice.
3. **Groq** — add your API key on **Groq Chat Model**.
4. **Google Sheets** — connect an account on **Log to Google Sheets** and pick your spreadsheet.
5. **Slack** — replace the placeholder webhook URL in **Slack Error Alert**.

## Error handling

**Error Trigger** → **Slack Error Alert** posts failures to Slack once the webhook URL is set.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
