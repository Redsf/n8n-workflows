# WooCommerce Product Finder Chat

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A personal-shopper chat for a WooCommerce store. It asks one clarifying question if it needs to, searches your live in-stock products, and recommends up to three with price, a reason it fits, and a link.

Built for gift and specialist shops whose customers know who they're buying for but not which product to pick.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Shopping Chat** (Chat Trigger, hosted) → **Shop Settings** (Set) holds the store name, currency and how many products to suggest.
2. **Shopping Assistant** (AI Agent with **Claude Model** and **Memory**) asks about recipient, use and budget if missing, then calls **Search Products** (WooCommerce tool: published, in-stock products only, with a max price when a budget was given). It retries with broader keywords if nothing matches.
3. It recommends at most three products the tool returned, never inventing products, prices, stock or discounts.

## Sample conversation

From a test run with three sample products:

> **Customer:** I need a birthday gift for my dad, he loves coffee, budget around 40 pounds
>
> **Assistant:** Here are two options within your budget: **Hand Grinder Pro, £38.00.** It's a ceramic burr grinder with 30 settings, so he can grind fresh beans just how he likes them... **Single Origin Taster Box, £24.00...** If he already has a grinder, the taster box is the safer pick. Does he grind his own beans?

## Setup (about 10 minutes)

1. **WooCommerce** — in WordPress go to *WooCommerce → Settings → Advanced → REST API*, create a *Read* key, and connect it on **Search Products**.
2. **Shop Settings** — set your store name, currency and the number of suggestions.
3. **Anthropic** — connect an account on **Claude Model**.
4. Activate and embed the chat URL from **Shopping Chat** on your shop.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Live catalogue, not a copy.** Products, prices and stock come straight from WooCommerce at the moment of the question.
- **In stock only.** Customers aren't sent to products they can't buy.
- **One question, then help.** It doesn't interrogate the customer before suggesting something.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Shopping Chat<br/><small>chatTrigger</small>"])
    N1["Shop Settings<br/><small>set</small>"]
    N2["Shopping Assistant<br/><small>agent</small>"]
    N3["Claude Model<br/><small>lmChatAnthropic</small>"]
    N4["Memory<br/><small>memoryBufferWindow</small>"]
    N5["Search Products<br/><small>wooCommerceTool</small>"]
    N0 --> N1
    N1 --> N2
    N3 -.languageModel.-> N2
    N5 -.tool.-> N2
    N4 -.memory.-> N2

    class N0 trigger
    class N3,N4,N5 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
