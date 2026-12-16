# Website Chat Assistant with Lead Capture

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A chat widget for your website that answers visitors in your brand voice using only what your company guide says, and turns anyone who wants a quote, booking or call back into a lead in Google Sheets plus a Slack ping for sales.

Built for small service businesses that get the same questions about prices and hours, and lose leads when nobody replies after hours.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Website Chat** (Chat Trigger, hosted) opens a public chat page you can link or embed, and **Chat Settings** (Set) holds your business name, guide link, leads sheet and sales channel.
2. **Brand Assistant** (AI Agent with **Claude Model** and **Visitor Memory**) answers each message. Before any factual answer it calls **Read Company Guide** (Google Docs) and uses only what the guide says; if the guide doesn't cover it, it says so and offers a follow-up.
3. When a visitor wants a quote, booking or call back, the agent collects name, email and need, then calls **Save Lead** (Google Sheets) and **Notify Sales Team** (Slack).

## Sample conversation

From a test run with a sample cleaning-company guide:

> **Visitor:** How much is a deep clean for a 2-bedroom flat, and are you open Saturdays?
>
> **Assistant:** A deep clean for a 2-bed flat is £160. We're open Saturdays from 9am to 2pm. Want me to help you book one?

## Setup (about 10 minutes)

1. **Chat Settings** — set your business name, the Google Doc URL of your company guide (services, prices, hours, policies, brand voice), the leads sheet ID and the Slack channel.
2. **Google Sheets** — give the leads sheet a `Website Leads` tab with `Name, Email, Need, Chat ID, Received At`.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Google Docs**, **Google Sheets** and **Slack** — connect accounts on **Read Company Guide**, **Save Lead** and **Notify Sales Team**.
5. Activate, open the chat URL from **Website Chat**, and embed it on your site.
6. **Error handling:** import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **One source of truth.** Facts come from one Google Doc you can edit any time, never from the model's memory.
- **No made-up prices or promises.** If the guide doesn't say it, the assistant won't either.
- **Asks only what it needs.** Name, email and need: no phone, payment details or passwords.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
