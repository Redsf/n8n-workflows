"""Draw a workflow graph as a themed SVG flowchart, with no dependencies.

Editorial flowchart: pill = trigger, diamond or hexagon = decision, card = step.
AI sub-nodes (model, memory, tools) are listed inside the card they feed.
Workflows listed in diagram_stages.json also get numbered stage bands.
"""

from __future__ import annotations

import re
import textwrap
from collections import defaultdict
from math import fsum  # plain sum() of floats differs between Python versions
from xml.sax.saxutils import escape

SANS = "Geist,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'Geist Mono',ui-monospace,SFMono-Regular,Menlo,monospace"
SERIF = "'Instrument Serif','Iowan Old Style',Georgia,serif"

# Matched to GitHub's page colours; the SVG has no background of its own.
THEMES = {
    "dark": {"page": "#0d1117", "card": "#161b22", "rule": "#30363d", "ink": "#f0f6fc",
             "muted": "#9198a1", "line": "#6e7681", "accent": "#ff7b5c", "tint": "#2a1a18"},
    "light": {"page": "#ffffff", "card": "#f6f8fa", "rule": "#d1d9e0", "ink": "#1f2328",
              "muted": "#59636e", "line": "#818b98", "accent": "#bf4520", "tint": "#fcf1ec"},
}

CARD_W, GAP_X, GAP_Y, PAD = 248, 28, 56, 24
DIAMOND_W, DIAMOND_H = 216, 108
GUTTER = 168  # stage number column

# (substring of the node type, tag); first match wins.
TAGS = [
    ("errortrigger", "ERROR"), ("scheduletrigger", "SCHEDULE"), ("webhook", "WEBHOOK"),
    ("trigger", "TRIGGER"), ("vectorstore", "VECTORS"), ("agent", "AI"), ("chain", "AI"),
    ("classifier", "AI"), ("sentiment", "AI"), ("informationextractor", "AI"),
    ("openai", "AI"), ("gemini", "AI"), ("splitinbatches", "LOOP"), ("switch", "SWITCH"),
    ("merge", "MERGE"), ("filter", "FILTER"), ("wait", "WAIT"), ("httprequest", "HTTP"),
    ("code", "CODE"), ("gmail", "GMAIL"), ("slack", "SLACK"), ("telegram", "TELEGRAM"),
    ("whatsapp", "WHATSAPP"), ("twilio", "SMS"), ("sheets", "SHEETS"),
    ("airtable", "AIRTABLE"), ("postgres", "DATABASE"), ("supabase", "DATABASE"),
    ("notion", "NOTION"), ("drive", "DRIVE"), ("respondto", "REPLY"),
]

TYPE_NAMES = {
    "if": "if", "set": "edit fields", "code": "code", "noOp": "no operation",
    "httpRequest": "HTTP request", "lmChatGroq": "Groq model",
    "lmChatOpenAi": "OpenAI model", "lmChatGoogleGemini": "Gemini model",
    "memoryBufferWindow": "memory", "agent": "AI agent", "splitInBatches": "one item at a time",
    "gmail": "Gmail", "gmailTrigger": "Gmail trigger", "googleSheets": "Google Sheets",
    "googleDrive": "Google Drive", "slack": "Slack", "slackTrigger": "Slack trigger",
}


def friendly_type(short: str) -> str:
    if short in TYPE_NAMES:
        return TYPE_NAMES[short]
    text = " ".join(re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", short).split()).lower()
    for wrong, right in (("open ai", "OpenAI"), ("http", "HTTP"), ("google", "Google")):
        text = text.replace(wrong, right)
    return text


def tag_of(short: str) -> str:
    low = short.lower()
    if low == "if":
        return "IF"
    for key, tag in TAGS:
        if key in low:
            return tag
    return "STEP"


def clip(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


class Card:
    def __init__(self, name: str, node: dict, rows: list, width: int = CARD_W):
        self.name = name
        self.short = node["type"].rsplit(".", 1)[-1]
        low = self.short.lower()
        self.disabled = bool(node.get("disabled"))
        chars = width // 8 - 2
        self.shape = "card"
        if "trigger" in low or low == "webhook":
            self.shape = "pill"
        elif low in ("if", "switch", "filter", "textclassifier", "sentimentanalysis"):
            self.shape = "hex"
        self.lines = textwrap.wrap(name, chars) or [name]
        if len(self.lines) > 2:
            self.lines = [self.lines[0], clip(" ".join(self.lines[1:]), chars)]
        short_lines = textwrap.wrap(name, 17)
        if low == "if" and len(short_lines) <= 2:
            self.shape, self.lines = "diamond", short_lines
        parts = [row_name for _, row_name, _ in rows]
        self.sub = textwrap.wrap(" · ".join(parts), chars + 2) if rows else [friendly_type(self.short)]
        if self.disabled:
            self.sub = [*self.sub, "switched off"]
        self.tag = tag_of(self.short)
        self.focal = self.shape == "diamond"
        if self.shape == "diamond":
            self.w, self.h = DIAMOND_W, DIAMOND_H
        else:
            self.w = width
            self.h = 34 + 17 * len(self.lines) + 14 * len(self.sub) + 8
        self.x = self.y = 0.0


class Group:
    """Many parallel end steps, shown as one grid so the diagram stays narrow."""

    COLS, GAP, INSET = 3, 12, 12

    def __init__(self, cards: list):
        self.cards = cards
        self.w = self.COLS * CARD_W + (self.COLS - 1) * self.GAP + 2 * self.INSET
        rows = [cards[i : i + self.COLS] for i in range(0, len(cards), self.COLS)]
        self.row_heights = [max(card.h for card in row) for row in rows]
        self.h = sum(self.row_heights) + self.GAP * (len(rows) - 1) + 2 * self.INSET
        self.x = self.y = 0.0

    def place(self) -> list:
        y = self.y + self.INSET
        for r, height in enumerate(self.row_heights):
            row = self.cards[r * self.COLS : (r + 1) * self.COLS]
            span = len(row) * CARD_W + (len(row) - 1) * self.GAP
            for i, card in enumerate(row):
                card.x = self.x - span / 2 + CARD_W / 2 + i * (CARD_W + self.GAP)
                card.y, card.h = y, height
            y += height + self.GAP
        return self.cards


def group_fan_outs(names, edges, cards, limit=4):
    """Fold `limit` or more unlabelled end steps of one node into a Group."""
    parents, has_child = defaultdict(list), {s for s, _, _ in edges}
    for s, t, label in edges:
        parents[t].append((s, label))
    ends = defaultdict(list)
    for n in names:
        if n not in has_child and len(parents[n]) == 1 and parents[n][0][1] is None:
            ends[parents[n][0][0]].append(n)
    for source, members in ends.items():
        if len(members) < limit:
            continue
        key = ("group", source)
        cards[key] = Group([cards.pop(m) for m in members])
        names = [n for n in names if n not in members] + [key]
        edges = [e for e in edges if e[1] not in members] + [(source, key, None)]
    return names, edges, cards


class Dummy:
    """Reserves a column for an edge that skips layers."""

    w, h = 8, 0

    def __init__(self):
        self.x = self.y = 0.0


def layout(names, edges, cards):
    """Layered layout. Returns (nodes by key, chains, back edges, width, height)."""
    out = defaultdict(list)
    for s, t, _ in edges:
        out[s].append(t)
    state, back = {}, set()

    def walk(v):
        state[v] = 1
        for w in out[v]:
            if state.get(w) == 1:
                back.add((v, w))
            elif w not in state:
                walk(w)
        state[v] = 2

    targets = {t for _, t, _ in edges}
    for v in [n for n in names if n not in targets] + names:
        if v not in state:
            walk(v)

    forward = [(s, t, l) for s, t, l in edges if (s, t) not in back]
    rank = {n: 0 for n in names}
    for _ in range(len(names)):
        for s, t, _l in forward:
            rank[t] = max(rank[t], rank[s] + 1)

    items = dict(cards)
    layers = defaultdict(list)
    for n in names:
        layers[rank[n]].append(n)
    chains, up, down = [], defaultdict(list), defaultdict(list)
    for i, (s, t, label) in enumerate(forward):
        chain = [s]
        for r in range(rank[s] + 1, rank[t]):
            key = ("dummy", i, r)
            items[key] = Dummy()
            layers[r].append(key)
            chain.append(key)
        chain.append(t)
        for a, b in zip(chain, chain[1:]):
            down[a].append(b)
            up[b].append(a)
        chains.append((chain, label))

    order = [layers[r] for r in sorted(layers)]
    for sweep in range(8):
        neighbours = up if sweep % 2 == 0 else down
        seq = order[1:] if sweep % 2 == 0 else order[-2::-1]
        position = {v: i - (len(l) - 1) / 2 for l in order for i, v in enumerate(l)}
        for layer in seq:
            layer.sort(key=lambda v: fsum(position[u] for u in neighbours[v]) / len(neighbours[v])
                       if neighbours[v] else position[v])
            for i, v in enumerate(layer):
                position[v] = i - (len(layer) - 1) / 2

    for layer in order:
        x = -(fsum(items[v].w for v in layer) + GAP_X * (len(layer) - 1)) / 2
        for v in layer:
            items[v].x = x + items[v].w / 2
            x += items[v].w + GAP_X
    # Pull each node toward its neighbours without changing order or overlapping.
    for sweep in range(12):
        neighbours = up if sweep % 2 == 0 else down
        for layer in (order if sweep % 2 == 0 else order[::-1]):
            want = [fsum(items[u].x for u in neighbours[v]) / len(neighbours[v])
                    if neighbours[v] else items[v].x for v in layer]
            left, right = list(want), list(want)
            for i in range(1, len(layer)):
                gap = (items[layer[i - 1]].w + items[layer[i]].w) / 2 + GAP_X
                left[i] = max(left[i], left[i - 1] + gap)
            for i in range(len(layer) - 2, -1, -1):
                gap = (items[layer[i + 1]].w + items[layer[i]].w) / 2 + GAP_X
                right[i] = min(right[i], right[i + 1] - gap)
            for v, a, b in zip(layer, left, right):
                items[v].x = (a + b) / 2

    y = 0
    for layer in order:
        tall = max(items[v].h for v in layer)
        for v in layer:
            items[v].y = y
            if isinstance(items[v], Dummy):
                items[v].h = tall
        y += tall + GAP_Y

    lo = min(i.x - i.w / 2 for i in items.values())
    for item in items.values():
        item.x -= lo
    width = max(i.x + i.w / 2 for i in items.values())
    loops = [(s, t, l) for s, t, l in edges if (s, t) in back]
    return items, chains, loops, width + 24 * len(loops), y - GAP_Y + (28 if loops else 0)


def rounded(points, radius=10) -> str:
    pts = [points[0]]
    for p in points[1:]:
        if abs(p[0] - pts[-1][0]) > 0.5 or abs(p[1] - pts[-1][1]) > 0.5:
            pts.append(p)
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(1, len(pts) - 1):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[i + 1]
        la, lc = abs(bx - ax) + abs(by - ay), abs(cx - bx) + abs(cy - by)
        r = min(radius, la / 2, lc / 2)
        d += (f"L{bx - (bx - ax) / la * r:.1f},{by - (by - ay) / la * r:.1f}"
              f"Q{bx:.1f},{by:.1f} {bx + (cx - bx) / lc * r:.1f},{by + (cy - by) / lc * r:.1f}")
    return d + f"L{pts[-1][0]:.1f},{pts[-1][1]:.1f}"


def text(x, y, value, colour, size=13, weight=400, family=SANS, anchor="middle", extra="") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{colour}" text-anchor="{anchor}" {extra}>'
            f"{escape(value)}</text>")


def draw_card(card: Card, c: dict) -> str:
    x, y, w, h = card.x - card.w / 2, card.y, card.w, card.h
    stroke = c["accent"] if card.focal else c["rule"]
    fill = c["tint"] if card.focal else c["card"]
    paint = f'fill="{fill}" stroke="{stroke}"'
    if card.tag == "ERROR":
        paint += ' stroke-dasharray="4 3"'
    out = [f'<g opacity="{0.45 if card.disabled else 1}">']
    if card.shape == "diamond":
        out.append(f'<path d="M{card.x},{y}L{x + w},{y + h / 2}L{card.x},{y + h}L{x},{y + h / 2}Z" {paint}/>')
        ty = y + h / 2 + 5 - 8 * (len(card.lines) - 1)
        for line in card.lines:
            out.append(text(card.x, ty, line, c["ink"], 13, 600))
            ty += 16
        return "".join(out) + "</g>"
    if card.shape == "hex":
        d = 16
        out.append(f'<path d="M{x + d},{y}H{x + w - d}L{x + w},{y + h / 2}L{x + w - d},{y + h}'
                   f'H{x + d}L{x},{y + h / 2}Z" {paint}/>')
    else:
        radius = min(h / 2, 34) if card.shape == "pill" else 6
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="{radius}" {paint}/>')
    # Small type tag, sat on the top edge so it never collides with the name.
    tw = len(card.tag) * 6.2 + 12
    out.append(f'<rect x="{card.x - tw / 2:.1f}" y="{y + 8:.1f}" width="{tw:.1f}" height="14" rx="2" '
               f'fill="none" stroke="{stroke}"/>')
    out.append(text(card.x, y + 18, card.tag, c["muted"], 8, 500, MONO, extra='letter-spacing="1"'))
    ty = y + 39
    for line in card.lines:
        out.append(text(card.x, ty, line, c["ink"], 13, 600))
        ty += 17
    for line in card.sub:
        out.append(text(card.x, ty - 1, line, c["muted"], 10, 400, MONO))
        ty += 14
    return "".join(out) + "</g>"


def draw_island(items, chains, loops, c) -> str:
    lines, labels = [], []
    exits = defaultdict(list)
    for number, (chain, _) in enumerate(chains):
        exits[chain[0]].append((items[chain[1]].x, number))

    def clear_row(source, to_x) -> bool:
        lo, hi = sorted((source.x, to_x))
        return not any(o is not source and abs(o.y - source.y) < 1 and not isinstance(o, Dummy)
                       and o.x + o.w / 2 > lo and o.x - o.w / 2 < hi for o in items.values())

    for number, (chain, label) in enumerate(chains):
        source, first = items[chain[0]], items[chain[1]]
        fan = sorted(exits[chain[0]])
        slot = [k for _, k in fan].index(number)
        sx = source.x + (slot - (len(fan) - 1) / 2) * min(34, (source.w - 60) / max(1, len(fan)))
        side_exit = False
        start = [(sx, source.y + source.h)]
        if getattr(source, "shape", "") == "diamond":
            sx = source.x
            start = [(sx, source.y + source.h)]
            side = first.x - source.x
            if abs(side) > source.w / 2 + 10 and clear_row(source, first.x):
                edge = source.x + (source.w / 2 if side > 0 else -source.w / 2)
                start = [(edge, source.y + source.h / 2), (first.x, source.y + source.h / 2)]
                side_exit = True
        elif getattr(source, "h", 0):
            row_bottom = max(o.y + o.h for o in items.values()
                             if abs(o.y - source.y) < 1 and not isinstance(o, Dummy))
            start.append((sx, row_bottom))
        pts = list(start)
        cx = pts[-1][0]
        for index, key in enumerate(chain[1:]):
            node = items[key]
            mid = node.y - GAP_Y / 2
            if not (index == 0 and side_exit):
                pts += [(cx, mid), (node.x, mid)]
            cx = node.x
            pts.append((cx, node.y + node.h) if isinstance(node, Dummy) else (cx, node.y - 2))
        hot = label in ("true", "yes")
        colour = c["accent"] if hot else c["line"]
        marker = "b" if hot else "a"
        lines.append(f'<path d="{rounded(pts)}" stroke="{colour}" marker-end="url(#{marker})"/>')
        if label:
            shown = {"true": "yes", "false": "no"}.get(label, label)
            labels.append((cx, items[chain[-1]].y - 15, shown, c["accent"] if hot else c["muted"]))

    right = max(i.x + i.w / 2 for i in items.values())
    for k, (s, t, label) in enumerate(loops):
        a, b = items[s], items[t]
        lane = right + 24 + 24 * k
        ay, by = a.y + a.h / 2, b.y + 20 + 8 * (k % 3)
        row_right = any(o is not a and abs(o.y - a.y) < 1 and o.x > a.x and not isinstance(o, Dummy)
                        for o in items.values())
        if row_right:
            drop = a.y + a.h + 14 + 4 * (k % 3)
            pts = [(a.x, a.y + a.h), (a.x, drop), (lane, drop), (lane, by)]
        else:
            pts = [(a.x + a.w / 2, ay), (lane, ay), (lane, by)]
        pts.append((b.x + b.w / 2 + 2, by))
        lines.append(f'<path d="{rounded(pts)}" stroke="{c["line"]}" stroke-dasharray="5 4" marker-end="url(#a)"/>')
        if label:
            shown = {"true": "yes", "false": "no"}.get(label, label)
            labels.append((lane, (ay + by) / 2, shown, c["muted"]))

    out = ['<g fill="none" stroke-width="1.25">', *lines, "</g>"]
    for item in items.values():
        if isinstance(item, Card):
            out.append(draw_card(item, c))
        elif isinstance(item, Group):
            out.append(f'<rect x="{item.x - item.w / 2:.1f}" y="{item.y:.1f}" width="{item.w}" '
                       f'height="{item.h}" rx="10" fill="none" stroke="{c["rule"]}" stroke-dasharray="4 4"/>')
            out += [draw_card(card, c) for card in item.place()]
    for x, y, label, colour in labels:
        label = clip(label.upper(), 22)
        w = len(label) * 6.4 + 12
        out.append(f'<rect x="{x - w / 2:.1f}" y="{y - 9:.1f}" width="{w:.1f}" height="18" rx="3" fill="{c["page"]}"/>')
        out.append(text(x, y + 3.5, label, colour, 9.5, 500, MONO, extra='letter-spacing="0.6"'))
    return "".join(out)


def stage_bands(stages, items, width, height, c) -> str:
    """Numbered rules down the left, each starting above the stage's first node."""
    cards = {}
    for item in items.values():
        if isinstance(item, Card):
            cards[item.name] = item
        elif isinstance(item, Group):
            cards.update({card.name: item for card in item.cards})
    tops = []
    for title, note, first in stages:
        if first not in cards:
            raise ValueError(f"stage {title!r}: no node {first!r} in the main flow")
        tops.append(max(cards[first].y - GAP_Y / 2 - 6, -6))
    if tops != sorted(set(tops)):
        raise ValueError(f"stages must go down the diagram: {[s[0] for s in stages]} at {tops}")
    out = []
    for number, ((title, note, _), top) in enumerate(zip(stages, tops), 1):
        out.append(f'<path d="M{-GUTTER},{top:.1f}H{width:.1f}" stroke="{c["rule"]}" fill="none"/>')
        out.append(text(-GUTTER, top + 42, f"{number:02d}", c["accent"], 34, 400, SERIF, "start"))
        out.append(text(-GUTTER, top + 64, title, c["ink"], 13, 600, SANS, "start"))
        for i, line in enumerate(textwrap.wrap(note, 22)[:2]):
            out.append(text(-GUTTER, top + 80 + 13 * i, line, c["muted"], 10, 400, MONO, "start"))
    return "".join(out)


def draw(nodes, main_edges, ai_edges, components, titles, theme: str, stages=None) -> str:
    c = THEMES[theme]
    by_name = {n["name"]: n for n in nodes}
    in_main = {v for s, t, _ in main_edges for v in (s, t)}
    children = defaultdict(list)
    for source, target, _ in ai_edges:
        children[target].append(source)
    nested = {s for s, _, _ in ai_edges if s not in in_main}

    def rows(name, depth, seen):
        found = []
        for child in children[name]:
            if child in seen:
                continue
            found.append((depth, child, by_name[child]["type"].rsplit(".", 1)[-1]))
            found += rows(child, depth + 1, seen | {child})
        return found

    islands = []
    for group, title in zip(components, titles):
        names = [n for n in group if n not in nested]
        if not names:
            continue
        edges = [(s, t, l) for s, t, l in main_edges if s in names and t in names]
        sources = {s for s, _, _ in edges}
        fan = defaultdict(int)
        for s, t, _ in edges:
            if t in sources:
                fan[s] += 1
        width = 188 if max(fan.values(), default=0) >= 4 else CARD_W
        cards = {n: Card(n, by_name[n], rows(n, 0, {n}), width) for n in names}
        islands.append((title, len(names), *layout(*group_fan_outs(names, edges, cards))))
    # Biggest flow first, error handling last.
    islands.sort(key=lambda i: (i[0] == "Error handling", -i[1]))

    staged = stages and islands
    boxed = len(islands) > 1
    blocks = []
    for index, (title, _, items, chains, loops, w, h) in enumerate(islands):
        body = draw_island(items, chains, loops, c)
        if staged and index == 0:
            body = stage_bands(stages, items, w, h, c) + body
            blocks.append((GUTTER + w, h + 12, f'<g transform="translate({GUTTER} 8)">{body}</g>', None))
            continue
        pad, head = (PAD, 28) if boxed else (0, 0)
        blocks.append((w + pad * 2, h + pad * 2 + head,
                       f'<g transform="translate({pad} {pad + head})">{body}</g>',
                       title if boxed else None))

    limit = max(max(b[0] for b in blocks), 820)
    packed, row = [], []
    for block in blocks:
        if row and (sum(b[0] + 20 for b in row) + block[0] > limit or (staged and len(packed) == 0)):
            packed.append(row)
            row = []
        row.append(block)
    packed.append(row)

    out, y = [], 4
    for row in packed:
        row_w = sum(b[0] for b in row) + 20 * (len(row) - 1)
        row_h = max(b[1] for b in row)
        x = (limit - row_w) / 2 + 4
        for w, _, body, title in row:
            if title:
                out.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{row_h}" rx="10" '
                           f'fill="none" stroke="{c["rule"]}"/>')
                out.append(text(x + 16, y + 24, clip(title, int(w / 7.5)), c["muted"], 12, 600, SANS, "start"))
            out.append(f'<g transform="translate({x:.1f} {y})">{body}</g>')
            x += w + 20
        y += row_h + 20

    width, height = int(limit) + 8, int(y - 20) + 4
    marker = lambda i, colour: (
        f'<marker id="{i}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" '
        f'markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0L8,4L0,8z" fill="{colour}"/></marker>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
        f'<defs>{marker("a", c["line"])}{marker("b", c["accent"])}</defs>{"".join(out)}</svg>\n'
    )
