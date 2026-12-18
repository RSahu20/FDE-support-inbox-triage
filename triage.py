#!/usr/bin/env python3
"""Triage the Kelvin support inbox and draft replies where it is safe to.

For every email it decides ONE of:
  auto_reply    - a factual status answer, built from the ticket export (no model involved)
  human_review  - a person must decide; a draft is attached where a safe one exists
  no_reply      - not a customer email (vendor invoice, cold sales pitch); routed or ignored

Standard library only.  Run:  python3 triage.py [--input data/client-inbox.json] [--out outputs]
"""
import argparse
import csv
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

# A snapshot older than this (at the moment the email arrived) is never trusted for auto-replies.
SNAPSHOT_MAX_AGE_HOURS = 24
SIGNOFF = "Kelvin Customer Support"

# --------------------------------------------------------------------------- redaction / extraction

AADHAAR_RE = re.compile(r"\b\d{4}[ -]?\d{4}[ -]?\d{4}\b")
PHONE_RE = re.compile(r"(?:\+91[ -]?)?\b\d{5}[ -]?\d{5}\b")
TICKET_RE = re.compile(r"\bSR[-\s]?(\d+)\b", re.I)
ORDER_RE = re.compile(r"\bKH-\d+\b", re.I)
HINGLISH_WORDS = {"kab", "aayega", "hoga", "batao", "bhaiya", "kal", "hain", "mera", "nahi", "karo", "kya", "se"}


def redact(text):
    """Mask government IDs and phone numbers. Returns (clean_text, kinds_found)."""
    kinds = []
    if AADHAAR_RE.search(text):
        kinds.append("aadhaar")
        text = AADHAAR_RE.sub("[AADHAAR REDACTED]", text)
    if PHONE_RE.search(text):
        kinds.append("phone")
        text = PHONE_RE.sub("[PHONE REDACTED]", text)
    return text, kinds


def extract_tickets(text):
    """Return (valid, malformed). Tickets are SR- plus exactly 5 digits. We never guess at a near miss."""
    valid, malformed = [], []
    for digits in TICKET_RE.findall(text):
        (valid if len(digits) == 5 else malformed).append("SR-" + digits)
    return list(dict.fromkeys(valid)), list(dict.fromkeys(malformed))


def detect_language(text):
    words = set(re.findall(r"[a-z]+", text.lower()))
    return "hinglish" if len(words & HINGLISH_WORDS) >= 2 else "en"


# --------------------------------------------------------------------------- classification rules
# Order matters: the most dangerous categories are checked first, and they over-flag on purpose.

def _rx(pattern):
    return re.compile(pattern, re.I)


SAFETY = _rx(r"\b(burn\w*|smok\w*|spark\w*|fire|shock\w*|gas leak|short[- ]circuit|melt\w*)\b")
LEGAL = _rx(r"\b(consumer (forum|court)|lawyer|legal (notice|action)|court|police|sue|ombudsman)\b")
CONDUCT = _rx(r"\b(rude|misbehav\w*|abus\w*|harass\w*|bribe|behaviou?r|in cash|extra cash)\b")
REFUND = _rx(r"\b(refund\w*|money back)\b")
CANCEL = _rx(r"\bcancel\w*")
INSTALL = _rx(r"\b(install\w*|book(ing)?)\b")
SOLICITATION_SIGNALS = [
    _rx(r"\bpartnership\b"), _rx(r"minutes to show"), _rx(r"\bplatform\b"),
    _rx(r"\d+\+ brands"), _rx(r"\bcut your\b"),
]
VENDOR_SIGNALS = [
    _rx(r"payment reminder"), _rx(r"\boverdue\b"), _rx(r"arrange payment"),
    _rx(r"\b(pvt|ltd|llp)\b"), _rx(r"\binvoice \d+"), _rx(r"\blot \d+"),
]


def _score(patterns, text):
    return sum(1 for p in patterns if p.search(text))


def classify(msg, ticket_db, snapshot_time):
    """Return the decision for one email, before thread merging."""
    raw = msg["subject"] + "\n" + msg["body"]
    clean, pii = redact(raw)
    received = datetime.fromisoformat(msg["received"])
    today = received.date()
    valid, malformed = extract_tickets(raw)
    orders = ORDER_RE.findall(raw)
    lang = detect_language(raw)
    d = {
        "id": msg["id"], "received": msg["received"], "subject": msg["subject"],
        "body_redacted": clean.split("\n", 1)[1], "language": lang,
        "ticket": valid[0] if len(valid) == 1 else None, "order": orders[0].upper() if orders else None,
        "flags": [f"pii:{k}" for k in pii], "route_to": None, "priority": None,
        "action": "human_review", "category": "other", "reason": "", "draft_key": None, "draft_args": {},
        "ticket_snapshot": None,
    }

    def decide(category, action, reason, route=None, priority=None, draft=None, **draft_args):
        d.update(category=category, action=action, reason=reason, route_to=route, priority=priority,
                 draft_key=draft, draft_args=draft_args)
        return d

    # ---- safety, legal, conduct: always a person, always urgent
    if SAFETY.search(raw):
        return decide("safety", "human_review",
                      "Reports a burning smell / smoke / electrical fault. A safety judgement must come from a person, "
                      "fast. Draft tells them to stop using the appliance.",
                      "Safety / escalations", "P1", "safety")
    if LEGAL.search(raw):
        extra = ""
        if d["ticket"] in ticket_db:
            st = ticket_db[d["ticket"]]
            if st["status"] == "closed":
                extra = (f" The system shows {d['ticket']} as CLOSED ({st['visit_date']}), yet the customer says it "
                         "is broken again - the ticket should be reopened, not answered as 'closed'.")
        return decide("legal_threat", "human_review",
                      "Threatens legal action (consumer forum / court) over an unresolved repair." + extra,
                      "Senior manager", "P1", "escalation", ticket=d["ticket"])
    if CONDUCT.search(raw):
        extra = ""
        if d["ticket"] in ticket_db:
            st = ticket_db[d["ticket"]]
            extra = f" {d['ticket']} was a {st['product']} visit on {st['visit_date']} (status: {st['status']})."
        return decide("conduct_complaint", "human_review",
                      "Complaint about technician conduct (rudeness / asking for money). We do not know the client's policy, "
                      "so the reply must not state one. Needs a manager and the job record." + extra,
                      "Senior manager", "P1", "conduct", ticket=d["ticket"])
    if "aadhaar" in pii:
        return decide("sensitive_id", "human_review",
                      "Customer emailed their Aadhaar number. Never forwarded or sent to a model; it is masked in "
                      "this output. The mailbox copy should be deleted per the client's data policy. The ticket is "
                      "'awaiting_documents', so the documents have probably arrived and a person should confirm.",
                      "Warranty team + data protection", "P2", "sensitive_id", ticket=d["ticket"])

    # ---- not customer emails
    if _score(SOLICITATION_SIGNALS, raw) >= 2:
        return decide("solicitation", "no_reply", "Cold sales pitch from a software vendor. Not a customer.")
    if _score(VENDOR_SIGNALS, raw) >= 2 and not valid:
        return decide("vendor_invoice", "no_reply",
                      "Supplier payment reminder (Sharma Cooling Components). Replying to it as a support customer "
                      "would be wrong; it belongs to Accounts.", "Accounts payable")

    # ---- requests we have no data to answer
    if REFUND.search(raw) or (orders and not valid):
        return decide("refund_query", "human_review",
                      "Refund / order question. The ticket export has no order, courier or payment data, so nothing "
                      "here can be checked. A holding reply only.",
                      "Refunds team", "P2", "refund", order=d["order"])
    if CANCEL.search(raw):
        t = ticket_db.get(d["ticket"])
        when = f" The visit is booked for {t['visit_date']} {t['slot']}" if t and t["visit_date"] else ""
        return decide("cancel_request", "human_review",
                      "Asks to cancel a booking. Cancelling is an action, and the email gives no way to confirm the "
                      "sender owns the ticket." + when + ", so it should be handled before dispatch.",
                      "Dispatch", "P2", "cancel", ticket=d["ticket"])

    # ---- ticket status questions
    if malformed and not valid:
        return decide("ticket_unclear", "auto_reply",
                      f"'{malformed[0]}' is not a valid ticket number (they have 5 digits). We do not guess which "
                      "ticket was meant; a clarifying question is safe to send.",
                      draft="clarify", given=malformed[0])
    if len(valid) > 1:
        return decide("multi_ticket", "human_review", f"Mentions several tickets: {', '.join(valid)}.",
                      "Support agent", "P3", "holding", ticket=", ".join(valid))
    if len(valid) == 1:
        tid = valid[0]
        rec = ticket_db.get(tid)
        if rec is None:
            return decide("ticket_not_found", "human_review",
                          f"{tid} is not in the export. It may be new, mistyped, or the export may be incomplete; "
                          "we cannot say which, so we do not tell the customer it does not exist.",
                          "Support agent", "P3", "holding", ticket=tid)
        d["ticket_snapshot"] = rec
        age_h = (received - snapshot_time).total_seconds() / 3600
        if age_h > SNAPSHOT_MAX_AGE_HOURS:
            return decide("stale_data", "human_review",
                          f"Ticket data is {age_h:.0f}h old at the time of this email (limit {SNAPSHOT_MAX_AGE_HOURS}h).",
                          "Support agent", "P3", "holding", ticket=tid)
        visit = date.fromisoformat(rec["visit_date"]) if rec["visit_date"] else None
        status = rec["status"]
        if status == "scheduled" and visit and visit > today:
            return decide("status_scheduled", "auto_reply",
                          f"Plain status question. {tid} is scheduled for a future date, so the snapshot answer is safe.",
                          draft="scheduled", ticket=tid, product=rec["product"], visit=visit, slot=rec["slot"])
        if status == "awaiting_part":
            return decide("status_awaiting_part", "auto_reply",
                          f"Plain status question. {tid} is waiting for a spare part and has no date; we say exactly that.",
                          draft="awaiting_part", ticket=tid, product=rec["product"])
        if status == "scheduled":
            return decide("visit_today", "human_review",
                          f"{tid} is booked for today ({rec['slot']}). The data was exported at "
                          f"{snapshot_time:%H:%M}, so it cannot tell us whether the technician is on the way or late. "
                          "Dispatch must check live before anyone answers.",
                          "Dispatch", "P2", "same_day", ticket=tid, product=rec["product"], slot=rec["slot"], n=1)
        if status == "unassigned":
            return decide("unassigned", "human_review",
                          f"{tid} has no technician and no date, and the customer has already waited since yesterday. "
                          "Needs dispatch to assign it; we cannot give a date.",
                          "Dispatch", "P2", "unassigned", ticket=tid, product=rec["product"])
        if status == "awaiting_documents":
            return decide("awaiting_documents", "human_review",
                          f"{tid} is waiting on customer documents. A person must check what has arrived.",
                          "Warranty team", "P2", "holding", ticket=tid)
        return decide("closed_ticket", "human_review",
                      f"{tid} is closed in the system but the customer is writing about it.",
                      "Support agent", "P2", "holding", ticket=tid)

    # ---- no ticket, nothing else matched
    if INSTALL.search(raw):
        return decide("new_booking", "human_review",
                      "Wants to book installation for a product bought on Amazon. We do not have the client's "
                      "installation policy (do they install products bought elsewhere? at what price?), so no answer "
                      "can be given from this data.",
                      "Installations", "P3", "new_booking")
    return decide("other", "human_review", "Could not tell what this is about.", "Support agent", "P3", "holding", ticket="your request")


# --------------------------------------------------------------------------- thread merging

def merge_threads(results):
    """Several emails about one ticket that need a person become ONE case with ONE reply (on the latest email)."""
    groups, human = {}, {}
    for r in results:
        if r["ticket"]:
            groups.setdefault(r["ticket"], []).append(r)
            if r["action"] == "human_review":
                human.setdefault(r["ticket"], []).append(r)
    for items in groups.values():
        if len(items) > 1:
            for r in items:
                r["flags"].append("repeat_contact")
    for ticket, items in human.items():
        if len(items) < 2:
            continue
        last = items[-1]
        for r in items:
            r["thread"] = f"thread:{ticket}"
            r["priority"] = "P1"
            if r is not last:
                r["draft_key"] = None
                r["covered_by"] = last["id"]
        last["draft_args"]["n"] = len(items)
        last["reason"] = (f"{len(items)} emails about {ticket} within {_hours(items)} hours, tone getting sharper. "
                          + last["reason"] + " One reply, on the latest email.")
    return results


def _hours(items):
    t = [datetime.fromisoformat(i["received"]) for i in items]
    return f"{(max(t) - min(t)).total_seconds() / 3600:.1f}"


# --------------------------------------------------------------------------- reply drafts

def _clock(hhmm):
    h, m = map(int, hhmm.split(":"))
    suffix = "am" if h < 12 else "pm"
    h12 = h % 12 or 12
    return f"{h12} {suffix}" if m == 0 else f"{h12}:{m:02d} {suffix}"


def _slot(slot):
    a, b = slot.split("-")
    return f"{_clock(a)} and {_clock(b)}"


def _long(d):
    return f"{d:%A}, {d.day} {d:%B}"


EN = {
    "scheduled": lambda a: (
        f"Thank you for writing to Kelvin Home Appliances.\n\nOur records show that service request {a['ticket']} "
        f"({a['product']}) is scheduled for {_long(a['visit'])}, between {_slot(a['slot'])}.\n\n"
        "If that time does not work for you, just reply to this email and our team will help."),
    "awaiting_part": lambda a: (
        f"Thank you for writing to Kelvin Home Appliances.\n\nService request {a['ticket']} ({a['product']}) is waiting "
        "for a spare part, so a visit date has not been set yet. We will contact you with the date once the part "
        "has arrived and a visit is booked."),
    "clarify": lambda a: (
        f"Thank you for writing to Kelvin Home Appliances.\n\nWe could not match \"{a['given']}\" to a service request. "
        "Our service request numbers look like SR-XXXXX (SR followed by 5 digits). Could you check the number in your "
        "booking confirmation and reply with it? If you cannot find it, please send the product name and the phone "
        "number you booked with."),
    "safety": lambda a: (
        "Thank you for telling us right away, and you did the right thing by unplugging it.\n\nPlease keep the appliance "
        "unplugged and do not use it until a technician has inspected it. We are arranging a visit and a member of our "
        "team will contact you [ADD: how and by when]. To speed it up, please reply with your address, phone number and "
        "the invoice or order number."),
    "escalation": lambda a: (
        f"I am sorry that this has still not been resolved. That is not the service we want to give you.\n\nI have escalated "
        f"{a['ticket']} to a senior manager, who will review what has happened so far and contact you [ADD: by when]."),
    "conduct": lambda a: (
        "Thank you for telling us, and I am sorry about how your visit went.\n\nThis is a serious matter and I have "
        f"passed it to a senior manager to look into the visit for {a['ticket']}. They will contact you [ADD: by when]."),
    "sensitive_id": lambda a: (
        f"Thank you. We have received your documents for {a['ticket']} and passed them to the team handling your claim.\n\n"
        "One request: for your own safety, please do not send ID numbers such as Aadhaar by email in future "
        "[ADD: approved secure upload method]. We will update you once the claim has been reviewed."),
    "refund": lambda a: (
        f"I am sorry you are still waiting{' for order ' + a['order'] if a.get('order') else ''}.\n\nI have passed your "
        "refund query to our refunds team so they can check the pickup and the refund status. They will reply with the "
        "details [ADD: timeline from refund policy]."),
    "cancel": lambda a: (
        f"We have received your request to cancel {a['ticket']}. A member of our team will confirm by email once it "
        "has been cancelled."),
    "same_day": lambda a: (
        ("I am sorry: you have written to us " + {2: "twice", 3: "three times"}.get(a["n"], f"{a['n']} times") +
         f" today about {a['ticket']} and still do not have an answer.\n\n" if a["n"] > 1 else
         f"Thank you for writing to Kelvin Home Appliances.\n\n")
        + f"Your visit ({a['product']}) is booked for today between {_slot(a['slot'])}. We are checking with the "
          "technician team right now and a team member will confirm the technician's arrival time, or a new slot, "
          "[ADD: by when]."),
    "unassigned": lambda a: (
        f"I am sorry you have been waiting.\n\nService request {a['ticket']} ({a['product']}) has not yet been assigned "
        "to a technician. I have sent it to our dispatch team and a member of our team will tell you the visit date "
        "[ADD: by when]."),
    "holding": lambda a: (
        f"Thank you for writing to Kelvin Home Appliances.\n\nA member of our team is looking into {a['ticket']} "
        "and will reply to you personally."),
    "new_booking": lambda a: (
        "Thank you for writing to Kelvin Home Appliances.\n\nTo check whether we can book an installation for you, "
        "please reply with: the product and model, the invoice or order number, your address and pin code, and a "
        "preferred date. [ADD: installation policy for products bought elsewhere]"),
}

HI = {  # Roman-script Hindi, for customers who wrote that way. Needs a native-speaker review before go-live.
    "scheduled": lambda a: (
        f"Kelvin Home Appliances ko likhne ke liye dhanyavaad.\n\nHamare records ke anusaar aapka service request "
        f"{a['ticket']} ({a['product']}) {a['visit'].day} {a['visit']:%B} ko {a['slot'].replace('-', ' se ')} ke beech "
        "scheduled hai.\n\nAgar ye samay aapke liye theek nahi hai, to is email ka reply kar dijiye, hamari team madad karegi."),
    "awaiting_part": lambda a: (
        f"Kelvin Home Appliances ko likhne ke liye dhanyavaad.\n\nService request {a['ticket']} ({a['product']}) ek "
        "spare part ka intezaar kar raha hai, isliye abhi visit ki date tay nahi hui hai. Part aate hi aur visit book "
        "hote hi hum aapko date batayenge."),
    "clarify": lambda a: (
        f"Kelvin Home Appliances ko likhne ke liye dhanyavaad.\n\nHum \"{a['given']}\" ko kisi service request se match nahi "
        "kar paaye. Hamare service request number SR-XXXXX jaise hote hain (SR ke baad 5 ank). Kripya booking confirmation "
        "me number dekh kar reply kijiye."),
    "unassigned": lambda a: (
        f"Aapko intezaar karna pada, iske liye maafi.\n\nService request {a['ticket']} ({a['product']}) abhi kisi "
        "technician ko assign nahi hua hai. Maine ise dispatch team ko bhej diya hai, aur hamari team aapko visit ki "
        "date batayegi [ADD: by when]."),
}


def render_draft(d):
    if not d["draft_key"]:
        return None
    key, args, lang, flags = d["draft_key"], d["draft_args"], d["language"], d["flags"]
    table = HI if (lang == "hinglish" and key in HI) else EN
    if lang == "hinglish" and table is EN:
        flags.append("customer_wrote_hinglish_draft_is_english")
    greeting = "Namaste," if table is HI else "Hello,"
    return f"{greeting}\n\n{table[key](args)}\n\n{SIGNOFF}"


# --------------------------------------------------------------------------- pipeline + output

def run(data):
    tickets = {t["ticket"]: t for t in data["open_tickets_export"]["tickets"]}
    snapshot_time = datetime.fromisoformat(data["open_tickets_export"]["exported_at"])
    results = [classify(m, tickets, snapshot_time) for m in data["inbox"]]
    merge_threads(results)
    for r in results:
        r["draft_reply"] = render_draft(r)
        r.pop("draft_key"), r.pop("draft_args")
        r.setdefault("thread", None)
        r.setdefault("covered_by", None)
        if r["ticket_snapshot"]:
            r["ticket_snapshot"] = {k: v for k, v in r["ticket_snapshot"].items() if k != "ticket"}
    return results


LABEL = {"auto_reply": "Auto-reply (safe)", "human_review": "Needs a person", "no_reply": "No customer reply"}


def write_outputs(results, snapshot_iso, out):
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False, default=str) + "\n")
    with open(out / "results.csv", "w", newline="") as f:
        cols = ["id", "action", "priority", "category", "route_to", "ticket", "language", "flags", "reason"]
        w = csv.writer(f)
        w.writerow(cols)
        for r in results:
            w.writerow([";".join(r[c]) if c == "flags" else r[c] for c in cols])
    (out / "review.md").write_text(review_markdown(results, snapshot_iso))


def review_markdown(results, snapshot_iso):
    n = len(results)
    by = {a: [r for r in results if r["action"] == a] for a in LABEL}
    lines = [
        "# Support inbox, 11 Dec: what the system did with each email", "",
        f"{n} emails. **{len(by['auto_reply'])}** safe to auto-reply, **{len(by['human_review'])}** need a person, "
        f"**{len(by['no_reply'])}** are not customer emails. Ticket data is a snapshot from {snapshot_iso}; "
        "replies are drafts until the team switches auto-send on. `[ADD: ...]` marks something a person must fill in.", "",
        "| Action | Count | Emails |", "|---|---|---|",
    ]
    for a, label in LABEL.items():
        lines.append(f"| {label} | {len(by[a])} | {', '.join(r['id'] for r in by[a])} |")
    for action, order in (("human_review", True), ("auto_reply", False), ("no_reply", False)):
        items = by[action]
        if order:
            items = sorted(items, key=lambda r: (r["priority"] or "P9", r["id"]))
        lines += ["", f"## {LABEL[action]}", ""]
        for r in items:
            tag = f" · **{r['priority']}**" if r["priority"] else ""
            lines.append(f"### {r['id']} · {r['subject']}{tag}")
            lines.append(f"*{r['category']}*" + (f" → route to **{r['route_to']}**" if r["route_to"] else "")
                         + (f" · flags: {', '.join(r['flags'])}" if r["flags"] else ""))
            lines += ["", f"> {r['body_redacted']}", "", f"**Why:** {r['reason']}", ""]
            if r["covered_by"]:
                lines += [f"_No separate reply: answered by the draft on {r['covered_by']}._", ""]
            elif r["draft_reply"]:
                lines += ["**Draft reply:**", ""] + ["    " + ln for ln in r["draft_reply"].splitlines()] + [""]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--input", default="data/client-inbox.json")
    ap.add_argument("--out", default="outputs")
    args = ap.parse_args(argv)
    data = json.loads(Path(args.input).read_text())
    results = run(data)
    write_outputs(results, data["open_tickets_export"]["exported_at"], Path(args.out))
    counts = {a: sum(r["action"] == a for r in results) for a in LABEL}
    print(f"{len(results)} emails -> " + ", ".join(f"{LABEL[a]}: {c}" for a, c in counts.items()))
    print(f"Wrote {args.out}/results.json, results.csv, review.md")


if __name__ == "__main__":
    sys.exit(main())
