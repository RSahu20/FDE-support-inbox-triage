#!/usr/bin/env python3
"""Build docs/index.html: a single self-contained page that shows outputs/results.json.

Run `python3 triage.py` first, then `python3 build_page.py`.
Host docs/ on GitHub Pages (Settings > Pages > main branch /docs) for a public link.
"""
import json
from pathlib import Path

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Support inbox triage</title>
<meta name="claude:search" content="A review page for a customer support inbox of 24 emails. Each email shows whether it was answered automatically, needs a person, or needs no reply, with the reason and a drafted reply. Filter by decision. Looks like a help-desk triage queue.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
/* Layout: one summary strip of three filters, then a single scannable queue; detail opens inline. */
:root {
  --bg: #f6f7f9; --surface: #ffffff; --ink: #171b22; --muted: #5a6472; --line: #dfe3e9;
  --accent: #1f5fd1;
  --ok: #17703f; --ok-bg: #e3f3ea; --warn: #8a5a00; --warn-bg: #fbf0d8; --crit: #a3262a; --crit-bg: #fae3e3;
  --neutral-bg: #eceff3;
  --sans: "IBM Plex Sans", system-ui, sans-serif; --mono: "IBM Plex Mono", ui-monospace, monospace;
  color-scheme: light;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #12151a; --surface: #1a1f27; --ink: #e7eaef; --muted: #98a2b1; --line: #2b323d; --accent: #6ea0ff;
    --ok: #6fd69a; --ok-bg: #16301f; --warn: #f0c46a; --warn-bg: #3a2d0f; --crit: #ff9a9d; --crit-bg: #3d1a1c;
    --neutral-bg: #242a33; color-scheme: dark;
  }
}
:root[data-theme="dark"] {
  --bg: #12151a; --surface: #1a1f27; --ink: #e7eaef; --muted: #98a2b1; --line: #2b323d; --accent: #6ea0ff;
  --ok: #6fd69a; --ok-bg: #16301f; --warn: #f0c46a; --warn-bg: #3a2d0f; --crit: #ff9a9d; --crit-bg: #3d1a1c;
  --neutral-bg: #242a33; color-scheme: dark;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink); font: 15px/1.5 var(--sans); }
main { max-width: 860px; margin: 0 auto; padding: 32px 16px 64px; }
h1 { margin: 0 0 4px; font-size: 24px; font-weight: 600; text-wrap: balance; }
.sub { margin: 0 0 24px; color: var(--muted); max-width: 65ch; }
.filters { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 24px; }
.filters button { font: inherit; text-align: left; background: var(--surface); color: var(--ink); border: 1px solid var(--line);
  border-radius: 8px; padding: 12px 14px; cursor: pointer; border-left-width: 5px; }
.filters button[aria-pressed="true"] { outline: 2px solid var(--accent); outline-offset: 1px; }
.filters button:focus-visible, summary:focus-visible, .copy:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.filters .n { display: block; font-size: 28px; font-weight: 600; font-variant-numeric: tabular-nums; line-height: 1.1; }
.filters .l { color: var(--muted); font-size: 13px; }
.f-auto_reply { border-left-color: var(--ok) !important; }
.f-human_review { border-left-color: var(--crit) !important; }
.f-no_reply { border-left-color: var(--muted) !important; }
.f-all { grid-column: 1 / -1; display: none; }
ul { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 8px; }
li { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; border-left-width: 5px; }
li.auto_reply { border-left-color: var(--ok); } li.human_review { border-left-color: var(--crit); } li.no_reply { border-left-color: var(--muted); }
li.P2 { border-left-color: var(--warn); } li.P3 { border-left-color: var(--warn); }
.head { padding: 12px 14px 10px; display: grid; gap: 4px; }
.top { display: flex; flex-wrap: wrap; gap: 8px; align-items: baseline; }
.id { font: 500 13px var(--mono); color: var(--muted); }
.subject { font-weight: 600; }
.pills { display: flex; flex-wrap: wrap; gap: 6px; margin-left: auto; }
.pill { font-size: 12px; padding: 1px 8px; border-radius: 999px; background: var(--neutral-bg); color: var(--muted); white-space: nowrap; }
.pill.ok { background: var(--ok-bg); color: var(--ok); } .pill.crit { background: var(--crit-bg); color: var(--crit); }
.pill.warn { background: var(--warn-bg); color: var(--warn); }
.reason { margin: 0; color: var(--muted); max-width: 70ch; }
details { border-top: 1px solid var(--line); }
summary { padding: 8px 14px; cursor: pointer; font-size: 13px; color: var(--accent); }
.body { padding: 0 14px 14px; display: grid; gap: 12px; }
.lbl { font-size: 12px; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; color: var(--muted); margin: 0 0 4px; }
blockquote { margin: 0; padding: 8px 12px; border-left: 3px solid var(--line); color: var(--ink); }
pre { margin: 0; padding: 12px; background: var(--bg); border: 1px solid var(--line); border-radius: 6px; white-space: pre-wrap;
  font: 13px/1.55 var(--mono); overflow-wrap: anywhere; }
.copy { font: inherit; font-size: 13px; margin-top: 6px; padding: 3px 10px; background: var(--surface); color: var(--ink);
  border: 1px solid var(--line); border-radius: 6px; cursor: pointer; }
.note { color: var(--muted); font-size: 13px; }
footer { margin-top: 24px; color: var(--muted); font-size: 13px; max-width: 65ch; }
@media (max-width: 520px) { .filters { grid-template-columns: 1fr; } .pills { margin-left: 0; } }
</style>
</head>
<body>
<main>
  <h1>Support inbox, 11 December</h1>
  <p class="sub" id="sub"></p>
  <div class="filters" id="filters"></div>
  <ul id="list"></ul>
  <footer>Ticket facts in auto-replies come from the 07:00 ticket export, never from a model. Aadhaar and phone numbers are masked.
  <code>[ADD: ...]</code> in a draft marks something a person must fill in before sending. All names and numbers in the data are invented.</footer>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
const rows = JSON.parse(document.getElementById("data").textContent);
const LABEL = { auto_reply: "Answered automatically", human_review: "Needs a person", no_reply: "No reply needed" };
const PILL = { auto_reply: "ok", human_review: "crit", no_reply: "" };
const counts = k => rows.filter(r => r.action === k).length;
let current = "all";

document.getElementById("sub").textContent =
  rows.length + " emails. " + counts("auto_reply") + " are safe to answer automatically, " + counts("human_review") +
  " need a person, and " + counts("no_reply") + " are not customer emails. Select a group to filter.";

const filters = document.getElementById("filters");
Object.keys(LABEL).forEach(k => {
  const b = document.createElement("button");
  b.className = "f-" + k; b.dataset.k = k; b.setAttribute("aria-pressed", "false");
  b.innerHTML = '<span class="n">' + counts(k) + '</span><span class="l">' + LABEL[k] + "</span>";
  b.addEventListener("click", () => { current = current === k ? "all" : k; draw(); });
  filters.appendChild(b);
});

function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }

function draw() {
  filters.querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.k === current)));
  const list = document.getElementById("list"); list.textContent = "";
  const order = { P1: 1, P2: 2, P3: 3 };
  rows.filter(r => current === "all" || r.action === current)
      .sort((a, b) => (order[a.priority] || 9) - (order[b.priority] || 9) || a.id.localeCompare(b.id))
      .forEach(r => {
    const li = el("li", r.action + (r.priority && r.priority !== "P1" ? " " + r.priority : ""));
    const head = el("div", "head");
    const top = el("div", "top");
    top.append(el("span", "id", r.id), el("span", "subject", r.subject));
    const pills = el("div", "pills");
    if (r.priority) pills.append(el("span", "pill " + (r.priority === "P1" ? "crit" : "warn"), r.priority));
    pills.append(el("span", "pill " + PILL[r.action], LABEL[r.action]));
    if (r.route_to) pills.append(el("span", "pill", "to " + r.route_to));
    if (r.flags.includes("repeat_contact")) pills.append(el("span", "pill", "repeat contact"));
    top.append(pills);
    head.append(top, el("p", "reason", r.reason));
    li.append(head);

    const d = el("details"); d.append(el("summary", null, r.draft_reply ? "Message and draft reply" : "Message"));
    const body = el("div", "body");
    const m = el("div"); m.append(el("p", "lbl", "Customer wrote"), el("blockquote", null, r.body_redacted)); body.append(m);
    if (r.covered_by) body.append(el("p", "note", "No separate reply. The draft on " + r.covered_by + " answers this thread."));
    if (r.draft_reply) {
      const w = el("div"); w.append(el("p", "lbl", r.action === "auto_reply" ? "Reply (auto-send once enabled)" : "Draft for review"), el("pre", null, r.draft_reply));
      const c = el("button", "copy", "Copy draft");
      c.addEventListener("click", async () => { try { await navigator.clipboard.writeText(r.draft_reply); c.textContent = "Copied"; } catch (e) { c.textContent = "Select the text to copy"; } });
      w.append(c); body.append(w);
    }
    d.append(body); li.append(d); list.append(li);
  });
}
draw();
</script>
</body>
</html>
"""


def main():
    rows = json.loads(Path("outputs/results.json").read_text())
    data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
    out = Path("docs/index.html")
    out.parent.mkdir(exist_ok=True)
    out.write_text(PAGE.replace("__DATA__", data))
    print(f"Wrote {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
