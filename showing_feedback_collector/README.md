# Showing Feedback Collector

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

An hour after each showing it emails the buyer's agent a two-minute feedback form, pre-filled with the address. When feedback comes back, Claude summarises it, it's logged per listing, the seller gets a short update, and a very interested buyer pings the listing agent in Slack.

Built for listing agents who promise sellers feedback after every showing and spend evenings chasing other agents for it.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. Two triggers share one flow: **Hourly 9-8** (Schedule) and **Showing Feedback Form** (Form). Both go to **Feedback Settings** (Set), and **Which Trigger?** (Switch) routes them.
2. Asking: **Get Recent Showings** (Google Calendar, showings that ended 1-2 hours ago) → **Pick Buyer Agents** (Code: guest email and address) → **Ask Agent for Feedback** (Gmail with a pre-filled form link).
3. Answers: **Summarise Feedback** (Basic LLM Chain with **Claude Model** and **Feedback Schema**) → **Find Listing** (Google Sheets) → **Log Feedback** (Google Sheets).
4. **Seller on File?** (If) → **Update Seller** (Gmail). **Hot Buyer?** (If) → **Alert Listing Agent** (Slack).

**Listings tab columns:** `address`, `sellerName`, `sellerEmail`, `listingAgent`. Showing events need the address as the event location and the buyer agent as a guest.

## Setup (about 15 minutes)

1. **Feedback Settings** — set the showings calendar ID, sheet ID, Slack channel and the form's production URL as the feedback link.
2. **Google Calendar** — connect an account on **Get Recent Showings**.
3. **Gmail** — connect an account on **Ask Agent for Feedback** and **Update Seller**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Google Sheets** and **Slack** — connect accounts on **Find Listing**, **Log Feedback** and **Alert Listing Agent**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Pre-filled link.** The buyer agent doesn't retype the address or their email, which is why they actually answer.
- **Neutral words for sellers.** Claude rewrites blunt comments into something a seller can read, without changing what was said.
- **A feedback log per listing** gives you the pattern for the price-reduction conversation.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
