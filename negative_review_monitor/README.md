# Negative Review Monitor

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Polls a review feed every 6 hours, isolates the low-rated reviews, and posts each one straight to a Slack channel so a manager can respond before it turns into a bigger problem.

Built for restaurants, cafes and hospitality venues that want a fast heads-up on bad reviews without checking every platform by hand.

## What it does

1. **Every 6 Hours** (Schedule Trigger) polls on a fixed interval.
2. **Fetch Latest Reviews** calls the review source API and returns the most recent reviews.
3. **Filter Negative Reviews** (Code node) keeps only reviews rated 3 stars or lower.
4. **Any Negative Reviews** (IF) checks whether anything survived the filter; if the list is empty the run stops here.
5. **Alert Manager** posts each flagged review — rating, author and text — to a Slack channel.

## Setup (about 10 minutes)

1. **HTTP Request** — set your actual review source endpoint in place of the placeholder `https://YOUR_REVIEW_API/reviews` in **Fetch Latest Reviews**, and add authentication if the API requires it.
2. **Slack** — the OAuth2 credential is already wired on **Alert Manager** (channel "review-alerts"); confirm it points at your workspace and the manager/team channel you actually want alerts in.
3. Adjust the rating cutoff (currently `<= 3`) in **Filter Negative Reviews** if you only want to flag 1 and 2 star reviews.
4. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Error handling

- **Fetch Latest Reviews** tries up to three times.
- If one Slack alert fails, the others still go out. **Report Failed Alerts** then marks the run as failed and your error workflow gets the text of the reviews you missed.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
