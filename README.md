# Support inbox triage and safe auto-replies

A client (Kelvin Home Appliances, an invented company) asked for AI to **reply automatically to every email** in their support inbox, live by Monday. They sent one day of the inbox (24 emails) and an export of their service tickets.

This repo is the first thing I'd put in front of their team. It reads each email and decides one of three things, with a reason, and drafts a reply wherever a safe one exists:

| Decision | Count | What it means |
|---|---|---|
| **Auto-reply** | 9 | A plain status question the ticket data can answer exactly. Safe to send without a person. |
| **Needs a person** | 13 | Safety, legal, conduct, ID documents, refunds, cancellations, unclear cases. Sent to the right team with a priority and a draft. |
| **No reply** | 2 | Not customers: a supplier's invoice reminder (→ Accounts) and a sales pitch. |

**The short version:** about a third of this inbox can be answered automatically, and the rest shouldn't be. The note to the client explains why and what I'd do instead.

| Read this | |
|---|---|
| [`CLIENT_NOTE.md`](CLIENT_NOTE.md) | The note I'd send the client: what I built, what's next, what I'd push back on |
| [`outputs/review.md`](outputs/review.md) | Every one of the 24 emails: decision, reason, drafted reply |
| **Live page** | `https://<your-username>.github.io/<repo-name>/` (same results, filterable; see [Putting it live](#putting-it-live)) |

---

## Run it

```bash
python3 triage.py          # reads data/client-inbox.json, writes outputs/
python3 -m unittest -v     # 17 tests
python3 build_page.py      # optional: rebuilds docs/index.html from the results
```

Python 3.9+. **Standard library only**: no install step, no API key, no network, no model call.

`triage.py` writes `outputs/results.json` (full detail), `results.csv` (one line per email) and `review.md` (human-readable).

---

## What the output looks like

**An email it answers on its own** (m05, "Status of my service request: SR-40087"):

> Hello,
>
> Thank you for writing to Kelvin Home Appliances.
>
> Our records show that service request SR-40087 (Split AC) is scheduled for Saturday, 12 December, between 2 pm and 5 pm.
>
> If that time does not work for you, just reply to this email and our team will help.
>
> Kelvin Customer Support

The date, slot and product are copied from the ticket export into a template. A model never writes them, so it can't invent a date.

**An email it refuses to answer on its own** (m11, "Burning smell from the microwave"):

> **P1 · Safety → route to Safety / escalations.** A safety judgement must come from a person, fast. Draft tells them to stop using the appliance.

**Three emails about one ticket** (m01, m07, m15, "Where is my technician?") become one P1 case with one reply, on the latest email. The customer isn't sent three separate answers.

---

## How it works

```
email
  │
  ├─ redact PII (Aadhaar, phone) ───────────────► masked in every output
  │
  ├─ hard rules, checked first, over-flag on purpose
  │     safety · legal threat · conduct complaint · ID document ──► person, P1/P2
  │
  ├─ not a customer?  sales pitch · supplier invoice ───────────────► no reply
  │
  ├─ needs data we don't have?  refund · cancellation ──────────────► person
  │
  └─ ticket status question
        ├─ bad ticket number (SR-4011)? ─────────► ask the customer, never guess
        ├─ ticket not in export? ────────────────► person
        ├─ visit is today? data older than 24h? ─► person
        ├─ closed · unassigned · awaiting documents ─► person
        └─ scheduled in the future, or waiting for a part ─► AUTO-REPLY from a template
```

### The decisions that matter

1. **Facts never come from a model.** Anything a customer could act on (date, time, product, ticket) is filled in by code from the export.
2. **The dangerous categories are checked first.** A burning appliance, a legal threat, an allegation of a technician asking for cash, and a customer emailing their Aadhaar number are never auto-answered. The rules would rather wrongly send a routine email to a person than the reverse.
3. **A ticket number must be `SR-` plus exactly 5 digits.** `SR-4011` is not quietly matched to `SR-40112`. The customer is asked to confirm.
4. **A ticket that isn't in the export goes to a person.** The export might be incomplete, so we never tell a customer their ticket "doesn't exist".
5. **Visits happening today are never answered from the morning export.** It was taken at 07:00 and mail arrives until 16:40, so it can't tell us whether a technician is late or on the way.
6. **Stale data blocks auto-reply.** If the export is more than 24 hours old when an email arrives, nothing is answered automatically.
7. **Replies match the customer's language.** Customers who wrote in Roman-script Hindi get a Hindi reply where a template exists (m04, m24). These need a native speaker's review before go-live.
8. **Drafts with open questions contain `[ADD: ...]`.** For example "[ADD: by when]". A test checks that an auto-reply never contains one.

---

## Results for the sample inbox

| Email | Decision | Why |
|---|---|---|
| m05 m09 m12 m17 m19 m22 m24 | Auto-reply | Ticket scheduled for a future date: exact answer from the export |
| m10 | Auto-reply | Ticket waiting for a part, no date. Says exactly that. |
| m14 | Auto-reply | "SR-4011" isn't a valid number: asks the customer to check it |
| m11 | Person, P1 | Burning smell from a microwave |
| m03 | Person, P1 | Consumer-forum threat. The ticket shows *closed* yet the customer says it's leaking again. |
| m20 | Person, P1 | Technician allegedly rude and asked for ₹500 cash |
| m01 m07 m15 | Person, P1 | Same customer, three emails, "nobody came" on a visit booked for today |
| m08 | Person, P2 | Aadhaar number in the email (masked here; the mailbox copy should be deleted) |
| m04 | Person, P2 | Ticket has no technician assigned yet; customer has waited since yesterday |
| m13 | Person, P2 | Cancel request for tomorrow's visit; sender can't be verified |
| m02 m18 | Person, P2 | Refunds: no order or payment data to check |
| m21 | Person, P3 | `SR-40160` isn't in the export |
| m23 | Person, P3 | Geyser installation (bought on Amazon): no installation policy provided |
| m06 | No reply | Supplier's invoice reminder: belongs to Accounts |
| m16 | No reply | Cold sales pitch |

---

## Tests

`test_triage.py` covers what I'd least want to get wrong, which is **what is allowed to go out without a person**:

- Safety, legal, conduct and ID-document emails are never auto-replied.
- A near-miss ticket number is never guessed.
- The Aadhaar number and phone numbers never appear in any output.
- Same-day visits and stale data never get an automatic answer.
- Dates, slots and products in replies match the export exactly.
- Repeat emails about one ticket become one reply.
- All 24 decisions match **labels I wrote by hand** from reading the emails, not copied from the program's output.

I also checked the tests can fail: I switched off the safety rule, then loosened ticket matching, and the suite caught both.

---

## What I pushed back on (details in the client note)

- **"Reply to every email."** 15 of the 24 shouldn't get an automatic reply: 13 need a person, and 2 aren't customers.
- **"Just send it all to the model."** Aadhaar and phone numbers shouldn't leave the client's systems, and a model shouldn't be the source of ticket facts. This version sends nothing to a model.
- **"Live by Monday."** What's realistic is Monday in *draft mode*, with the team approving each reply. Categories switch to automatic as the team learns to trust them.
- **The data has gaps:** no sender addresses (so no way to verify who is asking), a 07:00 ticket snapshot, no refund or order data, no policies. Also the sample day has 24 emails (about 170 a week), not the 1,800 the client mentioned. That needs confirming.

---

## Limitations

- **Rules, not a model.** Classification is keywords and thresholds. It is explainable and testable but brittle, and it is tuned to 24 emails, so it will mis-sort emails phrased differently.
- **24 emails is a tiny sample.** "About a third auto-replied" is a hint, not a forecast.
- Not built: live ticket lookup, sending mail, a review screen with approve/edit.
- The page in `docs/` shows results that were computed in advance. It doesn't run the classifier in the browser.

## Stretch: running it on 1,800 emails a week

- **Speed:** no issue. It runs in milliseconds on a laptop, and 1,800 a week is about 260 a day.
- **Cost:** $0 today because no model is used. If a model were added for classification or phrasing, with each call carrying one email plus *one* ticket row, I'd budget about 1.5k tokens per email, so roughly 2.7M tokens a week. At an assumed $1–5 per million tokens that is about **$3–15 a week**. The price is an assumption; check the current price list. The people cost is far larger.
- **What would have to be built:** read and send mail through the mail provider's API, look tickets up live instead of from an export, and run as a small scheduled job.

## Stretch: how the team would review and trust it

1. **Week 1, draft mode only.** Every reply, including the safe 9, is a draft. The team approves, edits or rejects with a reason.
2. **Measure by category.** Track the approve-without-edit rate and the kinds of edit. Switch a category to automatic only after a week at a very high clean-approval rate. Status questions go first.
3. **Audit a sample.** A person reads a random 5% of auto-sent replies each week, plus every reply a customer answered with "that's wrong".
4. **A kill switch per category**, and every decision logged with its reason (as in `review.md`).

## The one thing I'd change

I'd replace the keyword classifier with a model classifier that runs *behind* the same hard rules and guardrails. The model could only send more emails to a person; it could never loosen a rule. I'd test it on a week of the client's real mail, labelled by their team, and capture those labels as a side effect of the team approving drafts.

---

## Putting it live

`docs/index.html` is a single self-contained page: the 24 emails, filterable by decision, with reasons and draft replies. It needs no server.

**GitHub Pages:**

1. Push this repo to GitHub.
2. Settings → Pages → *Build and deployment* → Source: **Deploy from a branch**.
3. Branch: `main`, folder: `/docs` → Save.
4. After about a minute the page is at `https://<your-username>.github.io/<repo-name>/`. Put that link at the top of this README.

**Cloudflare Pages / Netlify:** upload or connect the `docs/` folder; no build step is needed.

After changing the rules: `python3 triage.py && python3 build_page.py`, then push again.

## Repo layout

```
CLIENT_NOTE.md          note to the client
triage.py               classifier, guardrails, reply templates, output writers
test_triage.py          17 tests
build_page.py           builds docs/index.html from outputs/results.json
data/client-inbox.json  the client's invented sample (inbox + ticket export)
outputs/                results.json, results.csv, review.md (regenerate with triage.py)
docs/index.html         the live page
```

All names, numbers and tickets in the data are invented. No secrets or API keys are used or stored in this repo.
