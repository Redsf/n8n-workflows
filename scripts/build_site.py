#!/usr/bin/env python3
"""Build the static workflow gallery into _site/.

Reads the category tables in README.md for titles and summaries, and each
workflow's JSON for the apps it uses. Cards are rendered into the HTML so the
page works without JavaScript and every workflow is indexable; site/app.js only
adds search, filtering and the copy button.

Usage: python scripts/build_site.py [--out _site] [--base-url URL]
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_SRC = ROOT / "site"
REPO_URL = "https://github.com/Redsf/n8n-workflows"
THUMB_WIDTH = 760

# Node types that are plumbing rather than an app a reader would search for.
CORE_NODES = {
    "aggregate", "code", "crypto", "errorTrigger", "extractFromFile", "filter",
    "formTrigger", "html", "httpRequest", "if", "limit", "manualTrigger",
    "markdown", "merge", "noOp", "respondToWebhook", "scheduleTrigger", "set",
    "sort", "splitInBatches", "splitOut", "stickyNote", "switch", "wait",
    "webhook", "chatTrigger", "chainLlm", "agent", "outputParserStructured",
    "documentDefaultDataLoader", "memoryBufferWindow", "textClassifier",
    "textSplitterRecursiveCharacterTextSplitter",
}

APP_NAMES = {
    "lmChatAnthropic": "Claude", "lmChatOpenAi": "OpenAI", "openAi": "OpenAI",
    "embeddingsOpenAi": "OpenAI", "lmChatGroq": "Groq", "googleGemini": "Gemini",
    "lmChatGoogleGemini": "Gemini", "vectorStorePinecone": "Pinecone",
    "vectorStoreQdrant": "Qdrant", "vectorStoreSupabase": "Supabase",
    "memoryPostgresChat": "Postgres", "postgres": "Postgres",
    "gmail": "Gmail", "googleSheets": "Google Sheets", "googleDrive": "Google Drive",
    "googleDocs": "Google Docs", "googleCalendar": "Google Calendar",
    "slack": "Slack", "hubspot": "HubSpot", "twilio": "Twilio",
    "whatsApp": "WhatsApp", "telegram": "Telegram", "quickbooks": "QuickBooks",
    "clickUp": "ClickUp", "airtable": "Airtable", "notion": "Notion",
    "rssFeedRead": "RSS", "erpNext": "ERPNext", "linkedIn": "LinkedIn",
    "twitter": "X", "shopify": "Shopify", "wooCommerce": "WooCommerce",
    "zendesk": "Zendesk", "mondayCom": "monday.com", "bambooHr": "BambooHR",
    "microsoftOutlook": "Outlook", "apify": "Apify", "cradlAi": "Cradl AI",
    "serpApi": "SerpAPI",
}

ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*\[([^\]]+)\]\(([^)/]+)/?\)\s*\|\s*(.+?)\s*\|\s*$")


def app_key(node_type: str) -> str:
    """'n8n-nodes-base.gmailTrigger' -> 'gmail'."""
    name = node_type.rsplit(".", 1)[-1]
    return re.sub(r"(Trigger|Tool)$", "", name)


def apps_for(workflow: dict) -> list[str]:
    seen: list[str] = []
    for node in workflow.get("nodes", []):
        key = app_key(node["type"])
        if key in CORE_NODES or node["type"].endswith(".stickyNote"):
            continue
        name = APP_NAMES.get(key)
        if name and name not in seen:
            seen.append(name)
    return seen


def parse_readme() -> list[dict]:
    items, category = [], None
    for line in (ROOT / "README.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("### "):
            category = line[4:].strip()
        elif line.startswith("## "):
            category = None
        elif category and (m := ROW.match(line)):
            num, title, folder, summary = m.groups()
            items.append({"num": int(num), "title": title, "folder": folder,
                          "summary": summary, "category": category})
    return items


def load_workflow(folder: str) -> tuple[Path, dict]:
    files = sorted((ROOT / folder).glob("*.json"))
    if len(files) != 1:
        raise SystemExit(f"{folder}: expected one workflow JSON, found {len(files)}")
    return files[0], json.loads(files[0].read_text(encoding="utf-8"))


def make_thumb(src: Path, dest: Path) -> str:
    """WebP thumbnail when Pillow is available, otherwise the original PNG."""
    try:
        from PIL import Image
    except ImportError:
        out = dest.with_suffix(".png")
        shutil.copyfile(src, out)
        return out.name
    out = dest.with_suffix(".webp")
    with Image.open(src) as img:
        img = img.convert("RGB")
        if img.width > THUMB_WIDTH:
            img = img.resize((THUMB_WIDTH, round(img.height * THUMB_WIDTH / img.width)), Image.LANCZOS)
        img.save(out, "WEBP", quality=82, method=6)
    return out.name


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def card_html(item: dict) -> str:
    e = html.escape
    apps = item["apps"]
    chips = "".join(f'<li>{e(a)}</li>' for a in apps[:5])
    if len(apps) > 5:
        chips += f'<li class="more">+{len(apps) - 5}</li>'
    search = " ".join([item["title"], item["summary"], item["category"], *apps]).lower()
    return f"""
<article class="card" data-cat="{slug(item['category'])}" data-search="{e(search)}">
  <a class="shot" href="{REPO_URL}/tree/main/{item['folder']}" aria-label="Open {e(item['title'])} on GitHub">
    <img src="thumbs/{item['thumb']}" alt="n8n canvas of {e(item['title'])}" loading="lazy" decoding="async" width="{THUMB_WIDTH}" height="{item['thumb_h']}">
  </a>
  <div class="body">
    <p class="meta"><span>#{item['num']:03d}</span><span>{item['nodes']} nodes</span></p>
    <h3>{e(item['title'])}</h3>
    <p class="summary">{e(item['summary'])}</p>
    <ul class="apps" aria-label="Apps used">{chips}</ul>
    <div class="actions">
      <button class="copy" type="button" data-src="wf/{item['folder']}.json">
        <span class="material-symbols-rounded" aria-hidden="true">content_copy</span><span class="label">Copy workflow</span>
      </button>
      <a class="icon-btn" href="wf/{item['folder']}.json" download="{item['folder']}.json" aria-label="Download {e(item['title'])} JSON">
        <span class="material-symbols-rounded" aria-hidden="true">download</span>
      </a>
      <a class="icon-btn" href="{REPO_URL}/tree/main/{item['folder']}" aria-label="Read the {e(item['title'])} guide on GitHub">
        <span class="material-symbols-rounded" aria-hidden="true">menu_book</span>
      </a>
    </div>
  </div>
</article>"""


def build(out: Path, base_url: str) -> None:
    if out.exists():
        shutil.rmtree(out)
    (out / "thumbs").mkdir(parents=True)
    (out / "wf").mkdir()

    items = parse_readme()
    if not items:
        raise SystemExit("No workflows found in README.md tables")
    all_apps: set[str] = set()
    for item in items:
        path, wf = load_workflow(item["folder"])
        shutil.copyfile(path, out / "wf" / f"{item['folder']}.json")
        item["apps"] = apps_for(wf)
        item["nodes"] = sum(1 for n in wf["nodes"] if not n["type"].endswith(".stickyNote"))
        all_apps.update(item["apps"])
        item["thumb"] = make_thumb(ROOT / item["folder"] / "canvas.png", out / "thumbs" / item["folder"])
        try:
            from PIL import Image
            with Image.open(out / "thumbs" / item["thumb"]) as t:
                item["thumb_h"] = t.height
        except ImportError:
            item["thumb_h"] = round(THUMB_WIDTH * 0.42)

    categories: dict[str, int] = {}
    for item in items:
        categories[item["category"]] = categories.get(item["category"], 0) + 1
    chips = "".join(
        f'<button type="button" class="chip" data-cat="{slug(c)}" aria-pressed="false">{html.escape(c)}<span>{n}</span></button>'
        for c, n in categories.items())

    page = (SITE_SRC / "index.html").read_text(encoding="utf-8")
    replacements = {
        "{{COUNT}}": str(len(items)),
        "{{APP_COUNT}}": str(len(all_apps)),
        "{{CAT_COUNT}}": str(len(categories)),
        "{{CHIPS}}": chips,
        "{{CARDS}}": "".join(card_html(i) for i in sorted(items, key=lambda i: i["num"])),
        "{{BASE_URL}}": base_url.rstrip("/"),
        "{{LOGO}}": (SITE_SRC / "brand" / "logo-inline.svg").read_text(encoding="utf-8"),
    }
    for key, value in replacements.items():
        page = page.replace(key, value)
    (out / "index.html").write_text(page, encoding="utf-8")
    for name in ("styles.css", "app.js"):
        shutil.copyfile(SITE_SRC / name, out / name)
    shutil.copyfile(ROOT / "assets" / "portfolio-hero.png", out / "og.png")
    shutil.copytree(SITE_SRC / "share", out / "share")
    shutil.copytree(SITE_SRC / "brand", out / "brand")
    (out / ".nojekyll").touch()
    print(f"Built {len(items)} workflows, {len(all_apps)} apps, {len(categories)} categories -> {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default="_site", type=Path)
    parser.add_argument("--base-url", default="https://redsf.github.io/n8n-workflows")
    args = parser.parse_args()
    build(args.out if args.out.is_absolute() else ROOT / args.out, args.base_url)
