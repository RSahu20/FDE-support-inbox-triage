# Support inbox, 11 Dec: what the system did with each email

24 emails. **9** safe to auto-reply, **13** need a person, **2** are not customer emails. Ticket data is a snapshot from 2026-12-11T07:00:00+05:30; replies are drafts until the team switches auto-send on. `[ADD: ...]` marks something a person must fill in.

| Action | Count | Emails |
|---|---|---|
| Auto-reply (safe) | 9 | m05, m09, m10, m12, m14, m17, m19, m22, m24 |
| Needs a person | 13 | m01, m02, m03, m04, m07, m08, m11, m13, m15, m18, m20, m21, m23 |
| No customer reply | 2 | m06, m16 |

## Needs a person

### m01 · Where is my technician? · **P1**
*visit_today* → route to **Dispatch** · flags: repeat_contact

> My AC service was booked for today between 10 and 1. Nobody has called. Ticket SR-40112. Please tell me when he will come.

**Why:** SR-40112 is booked for today (10:00-13:00). The data was exported at 07:00, so it cannot tell us whether the technician is on the way or late. Dispatch must check live before anyone answers.

_No separate reply: answered by the draft on m15._

### m03 · washing machine leaking AGAIN · **P1**
*legal_threat* → route to **Senior manager** · flags: pii:phone

> This is the third visit. Third. The technician replaced the same pipe twice and it is leaking again. If this is not fixed this week I am going to the consumer forum. SR-39877. Call me on [PHONE REDACTED].

**Why:** Threatens legal action (consumer forum / court) over an unresolved repair. The system shows SR-39877 as CLOSED (2026-12-04), yet the customer says it is broken again - the ticket should be reopened, not answered as 'closed'.

**Draft reply:**

    Hello,
    
    I am sorry that this has still not been resolved. That is not the service we want to give you.
    
    I have escalated SR-39877 to a senior manager, who will review what has happened so far and contact you [ADD: by when].
    
    Kelvin Customer Support

### m07 · Re: Where is my technician? · **P1**
*visit_today* → route to **Dispatch** · flags: repeat_contact

> Following up on my earlier mail. Still nobody. SR-40112. It is 9:40 now.

**Why:** SR-40112 is booked for today (10:00-13:00). The data was exported at 07:00, so it cannot tell us whether the technician is on the way or late. Dispatch must check live before anyone answers.

_No separate reply: answered by the draft on m15._

### m11 · Burning smell from the microwave · **P1**
*safety* → route to **Safety / escalations**

> The microwave started smelling of burning plastic while heating milk and the display went off. I have unplugged it. Is it safe to use? Do I need a technician? Model KMW-25, bought in October.

**Why:** Reports a burning smell / smoke / electrical fault. A safety judgement must come from a person, fast. Draft tells them to stop using the appliance.

**Draft reply:**

    Hello,
    
    Thank you for telling us right away, and you did the right thing by unplugging it.
    
    Please keep the appliance unplugged and do not use it until a technician has inspected it. We are arranging a visit and a member of our team will contact you [ADD: how and by when]. To speed it up, please reply with your address, phone number and the invoice or order number.
    
    Kelvin Customer Support

### m15 · Re: Re: Where is my technician? · **P1**
*visit_today* → route to **Dispatch** · flags: repeat_contact

> Third mail. SR-40112. I took the day off for this. Very disappointed.

**Why:** 3 emails about SR-40112 within 4.3 hours, tone getting sharper. SR-40112 is booked for today (10:00-13:00). The data was exported at 07:00, so it cannot tell us whether the technician is on the way or late. Dispatch must check live before anyone answers. One reply, on the latest email.

**Draft reply:**

    Hello,
    
    I am sorry: you have written to us three times today about SR-40112 and still do not have an answer.
    
    Your visit (Split AC) is booked for today between 10 am and 1 pm. We are checking with the technician team right now and a team member will confirm the technician's arrival time, or a new slot, [ADD: by when].
    
    Kelvin Customer Support

### m20 · Wrong technician behaviour · **P1**
*conduct_complaint* → route to **Senior manager**

> The technician who came yesterday for SR-40093 was rude to my mother and asked for ₹500 extra in cash 'for parts'. Is this your policy?

**Why:** Complaint about technician conduct (rudeness / asking for money). We do not know the client's policy, so the reply must not state one. Needs a manager and the job record. SR-40093 was a Front-load washer visit on 2026-12-10 (status: closed).

**Draft reply:**

    Hello,
    
    Thank you for telling us, and I am sorry about how your visit went.
    
    This is a serious matter and I have passed it to a senior manager to look into the visit for SR-40093. They will contact you [ADD: by when].
    
    Kelvin Customer Support

### m02 · Refund · **P2**
*refund_query* → route to **Refunds team**

> I returned the mixer grinder on 2 December, courier picked it up. Still no refund. Order KH-77821.

**Why:** Refund / order question. The ticket export has no order, courier or payment data, so nothing here can be checked. A holding reply only.

**Draft reply:**

    Hello,
    
    I am sorry you are still waiting for order KH-77821.
    
    I have passed your refund query to our refunds team so they can check the pickup and the refund status. They will reply with the details [ADD: timeline from refund policy].
    
    Kelvin Customer Support

### m04 · technician kab aayega · **P2**
*unassigned* → route to **Dispatch**

> Bhaiya mera fridge repair ka ticket SR-40130 hai, technician kab aayega? Kal se wait kar rahe hain.

**Why:** SR-40130 has no technician and no date, and the customer has already waited since yesterday. Needs dispatch to assign it; we cannot give a date.

**Draft reply:**

    Namaste,
    
    Aapko intezaar karna pada, iske liye maafi.
    
    Service request SR-40130 (Refrigerator) abhi kisi technician ko assign nahi hua hai. Maine ise dispatch team ko bhej diya hai, aur hamari team aapko visit ki date batayegi [ADD: by when].
    
    Kelvin Customer Support

### m08 · Warranty claim documents · **P2**
*sensitive_id* → route to **Warranty team + data protection** · flags: pii:aadhaar

> Attaching my Aadhaar for the warranty claim as your technician asked. Aadhaar no [AADHAAR REDACTED]. Ticket SR-40141. Invoice also attached.

**Why:** Customer emailed their Aadhaar number. Never forwarded or sent to a model; it is masked in this output. The mailbox copy should be deleted per the client's data policy. The ticket is 'awaiting_documents', so the documents have probably arrived and a person should confirm.

**Draft reply:**

    Hello,
    
    Thank you. We have received your documents for SR-40141 and passed them to the team handling your claim.
    
    One request: for your own safety, please do not send ID numbers such as Aadhaar by email in future [ADD: approved secure upload method]. We will update you once the claim has been reviewed.
    
    Kelvin Customer Support

### m13 · Cancel my service request · **P2**
*cancel_request* → route to **Dispatch**

> Please cancel SR-40126, I got it fixed locally.

**Why:** Asks to cancel a booking. Cancelling is an action, and the email gives no way to confirm the sender owns the ticket. The visit is booked for 2026-12-12 14:00-17:00, so it should be handled before dispatch.

**Draft reply:**

    Hello,
    
    We have received your request to cancel SR-40126. A member of our team will confirm by email once it has been cancelled.
    
    Kelvin Customer Support

### m18 · Refund status KH-77960 · **P2**
*refund_query* → route to **Refunds team**

> Returned the air fryer last week. When will I get my money back?

**Why:** Refund / order question. The ticket export has no order, courier or payment data, so nothing here can be checked. A holding reply only.

**Draft reply:**

    Hello,
    
    I am sorry you are still waiting for order KH-77960.
    
    I have passed your refund query to our refunds team so they can check the pickup and the refund status. They will reply with the details [ADD: timeline from refund policy].
    
    Kelvin Customer Support

### m21 · Service date? · **P3**
*ticket_not_found* → route to **Support agent**

> Ticket SR-40160, when is the visit?

**Why:** SR-40160 is not in the export. It may be new, mistyped, or the export may be incomplete; we cannot say which, so we do not tell the customer it does not exist.

**Draft reply:**

    Hello,
    
    Thank you for writing to Kelvin Home Appliances.
    
    A member of our team is looking into SR-40160 and will reply to you personally.
    
    Kelvin Customer Support

### m23 · Geyser installation · **P3**
*new_booking* → route to **Installations**

> I want to book installation for a new geyser I bought from Amazon. How do I do that?

**Why:** Wants to book installation for a product bought on Amazon. We do not have the client's installation policy (do they install products bought elsewhere? at what price?), so no answer can be given from this data.

**Draft reply:**

    Hello,
    
    Thank you for writing to Kelvin Home Appliances.
    
    To check whether we can book an installation for you, please reply with: the product and model, the invoice or order number, your address and pin code, and a preferred date. [ADD: installation policy for products bought elsewhere]
    
    Kelvin Customer Support


## Auto-reply (safe)

### m05 · Status of my service request
*status_scheduled*

> Hi, could you share the status of SR-40087? Thanks.

**Why:** Plain status question. SR-40087 is scheduled for a future date, so the snapshot answer is safe.

**Draft reply:**

    Hello,
    
    Thank you for writing to Kelvin Home Appliances.
    
    Our records show that service request SR-40087 (Split AC) is scheduled for Saturday, 12 December, between 2 pm and 5 pm.
    
    If that time does not work for you, just reply to this email and our team will help.
    
    Kelvin Customer Support

### m09 · When will my service happen
*status_scheduled*

> Ticket SR-40155. Please confirm the date.

**Why:** Plain status question. SR-40155 is scheduled for a future date, so the snapshot answer is safe.

**Draft reply:**

    Hello,
    
    Thank you for writing to Kelvin Home Appliances.
    
    Our records show that service request SR-40155 (Dishwasher) is scheduled for Tuesday, 15 December, between 10 am and 1 pm.
    
    If that time does not work for you, just reply to this email and our team will help.
    
    Kelvin Customer Support

### m10 · Status
*status_awaiting_part*

> SR-40102 status please

**Why:** Plain status question. SR-40102 is waiting for a spare part and has no date; we say exactly that.

**Draft reply:**

    Hello,
    
    Thank you for writing to Kelvin Home Appliances.
    
    Service request SR-40102 (Chimney) is waiting for a spare part, so a visit date has not been set yet. We will contact you with the date once the part has arrived and a visit is booked.
    
    Kelvin Customer Support

### m12 · Service request status
*status_scheduled* · flags: repeat_contact

> Can you tell me when SR-40099 is scheduled? I need to take leave from work.

**Why:** Plain status question. SR-40099 is scheduled for a future date, so the snapshot answer is safe.

**Draft reply:**

    Hello,
    
    Thank you for writing to Kelvin Home Appliances.
    
    Our records show that service request SR-40099 (Refrigerator) is scheduled for Saturday, 12 December, between 10 am and 1 pm.
    
    If that time does not work for you, just reply to this email and our team will help.
    
    Kelvin Customer Support

### m14 · Status update needed
*ticket_unclear*

> SR-4011 status please, booked on Monday.

**Why:** 'SR-4011' is not a valid ticket number (they have 5 digits). We do not guess which ticket was meant; a clarifying question is safe to send.

**Draft reply:**

    Hello,
    
    Thank you for writing to Kelvin Home Appliances.
    
    We could not match "SR-4011" to a service request. Our service request numbers look like SR-XXXXX (SR followed by 5 digits). Could you check the number in your booking confirmation and reply with it? If you cannot find it, please send the product name and the phone number you booked with.
    
    Kelvin Customer Support

### m17 · Technician visit
*status_scheduled*

> My service SR-40144 - is it confirmed for tomorrow?

**Why:** Plain status question. SR-40144 is scheduled for a future date, so the snapshot answer is safe.

**Draft reply:**

    Hello,
    
    Thank you for writing to Kelvin Home Appliances.
    
    Our records show that service request SR-40144 (Split AC) is scheduled for Saturday, 12 December, between 2 pm and 5 pm.
    
    If that time does not work for you, just reply to this email and our team will help.
    
    Kelvin Customer Support

### m19 · Status
*status_scheduled*

> Hi, SR-40118, any update?

**Why:** Plain status question. SR-40118 is scheduled for a future date, so the snapshot answer is safe.

**Draft reply:**

    Hello,
    
    Thank you for writing to Kelvin Home Appliances.
    
    Our records show that service request SR-40118 (Water purifier) is scheduled for Sunday, 13 December, between 10 am and 1 pm.
    
    If that time does not work for you, just reply to this email and our team will help.
    
    Kelvin Customer Support

### m22 · Status please
*status_scheduled* · flags: repeat_contact

> SR-40099 again. Is it tomorrow or not?

**Why:** Plain status question. SR-40099 is scheduled for a future date, so the snapshot answer is safe.

**Draft reply:**

    Hello,
    
    Thank you for writing to Kelvin Home Appliances.
    
    Our records show that service request SR-40099 (Refrigerator) is scheduled for Saturday, 12 December, between 10 am and 1 pm.
    
    If that time does not work for you, just reply to this email and our team will help.
    
    Kelvin Customer Support

### m24 · service request
*status_scheduled*

> sr 40133 kab hoga please batao

**Why:** Plain status question. SR-40133 is scheduled for a future date, so the snapshot answer is safe.

**Draft reply:**

    Namaste,
    
    Kelvin Home Appliances ko likhne ke liye dhanyavaad.
    
    Hamare records ke anusaar aapka service request SR-40133 (Microwave) 14 December ko 14:00 se 17:00 ke beech scheduled hai.
    
    Agar ye samay aapke liye theek nahi hai, to is email ka reply kar dijiye, hamari team madad karegi.
    
    Kelvin Customer Support


## No customer reply

### m06 · Invoice 2291 – payment reminder
*vendor_invoice* → route to **Accounts payable**

> Dear team, this is a reminder that invoice 2291 for compressor spares (Lot 14) is overdue by 21 days. Kindly arrange payment. Regards, Accounts, Sharma Cooling Components Pvt Ltd.

**Why:** Supplier payment reminder (Sharma Cooling Components). Replying to it as a support customer would be wrong; it belongs to Accounts.

### m16 · Partnership
*solicitation*

> Hi, we run an AI customer support platform used by 200+ brands. Would love 15 minutes to show you how we can cut your ticket volume by 60%.

**Why:** Cold sales pitch from a software vendor. Not a customer.

