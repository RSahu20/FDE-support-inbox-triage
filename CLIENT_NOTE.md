**Subject: Support auto-replies: a first version, and what I'd change about Monday**

Hi,

I went through the 11 December inbox and the ticket export and built a first version. In short: it can safely answer **about a third** of your email on its own. I don't think it should answer the rest, and I'd rather show you why than promise "every email" by Monday.

**What I built**
It sorts each email into one of three groups. All 24, with the reason and drafted reply, are in `outputs/review.md`.

- **9 answered automatically.** "When is my technician coming?" questions. The date and time slot come straight from your ticket data, not from an AI's guess, so it can't make one up. If a ticket number is mistyped (SR-4011), it asks the customer rather than guessing which ticket they meant.
- **13 drafted for your team to check.** Each has a priority, an owner and a draft. Three emails about one ticket become one case with one reply.
- **2 need no reply.** A supplier's payment reminder (this is for Accounts) and a sales pitch.

**What I'd push back on**
1. **"Reply to every email."** The inbox has a customer saying their microwave smelled of burning plastic, someone threatening the consumer forum after a third failed visit, someone saying a technician asked for ₹500 cash, and someone who emailed their Aadhaar number. A wrong automatic answer to any of these costs far more than it saves. They go to a person, marked urgent.
2. **"Send everything to the model."** I wouldn't. Aadhaar and phone numbers shouldn't leave your systems, and a model shouldn't be the source of truth for ticket facts. This version sends nothing to a model.
3. **"Live by Monday."** Realistic is Monday in *draft mode*: your team approves or edits every reply with a click. When they trust a category (status questions first), we switch it to automatic.

**What I need from you**
- **Live ticket access.** The export is a 7:00 am snapshot, but mail arrived until 4:40 pm. One customer wrote three times that no technician came; the export can't say whether one was on the way.
- **Sender addresses.** The sample has none. Without them, anyone with a ticket number could ask for a status or cancel someone's visit.
- **Order and refund data, and your policies** on refund timelines, installing products bought elsewhere, and technician conduct. Two refund emails had nothing to check against.
- **A volume check.** The sample day has 24 emails, which is about 170 a week, not 1,800. Is it a slice of the day, or is real volume much lower? It changes the staffing and cost picture.

**Next**
Live ticket lookup, a simple review screen with a weekly accuracy check, a native speaker's check of the Hindi replies, then a full week of your mail in draft mode before anything sends unreviewed.

One caveat: my sorting rules are deliberately over-cautious. Expect it to send some routine emails to a person by mistake. I chose that over the opposite mistake.

Thanks,
[Your name]
