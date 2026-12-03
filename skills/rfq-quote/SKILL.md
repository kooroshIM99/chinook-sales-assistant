---
name: rfq-quote
description: "Process an inbound request for quote (RFQ): read mail, identify or add the customer, resolve exact tracks and prices, calculate discounts, review the quote, draft a reply for approval, and log the result."
---

# RFQ Quote Playbook

Use this playbook whenever Jane asks to process a quote request from the inbox.

## Fixed commercial policy

Volume discount is based on the total number of track units in the request:

- fewer than 50 units: 0%
- 50 through 99 units: 5%
- 100 or more units: 10%

Apply the discount once to the exact subtotal. Round money to two decimal places using decimal-safe
integer-cent arithmetic in QuickJS. Chinook's currency for this lab is USD.

## Workflow

1. Use `inbox-manager` to list unread messages and read one RFQ. Ignore unrelated messages.
2. Extract sender email, requested track names, quantities, and any supplied customer details.
3. Ask `chinook-analyst` to find the customer by case-insensitive email and confirm SupportRepId.
4. If no customer exists, collect only the supplied facts and ask `chinook-analyst` to call
   `add_customer`. This will pause for Jane's approval. Never invent missing fields.
5. Ask `chinook-analyst` to resolve every requested track. Require TrackId, exact track name,
   artist, album, and current UnitPrice. Ambiguous or missing tracks require clarification; do not quote.
6. Call the QuickJS `eval` tool to calculate line totals, unit count, subtotal, discount rate,
   discount amount, and grand total. Use integer cents. Preserve both the input and result.
7. Compose a quote summary containing customer identity, line items, quantities, unit prices,
   subtotal, policy tier, discount, total, currency, and originating message ID.
8. Send that full summary to `quote-reviewer`. Resolve every issue it reports; recalculate if needed.
9. Ask `inbox-manager` to call `mail_create_draft` with a professional reply and `in_reply_to` set
   to the source message ID. The action pauses for approve/edit/reject.
   You must initiate this tool call; never substitute a prose statement that a draft needs approval.
10. Only after the draft tool confirms success, append one compact JSON object on one line to
    `/outputs/quotes-ledger.jsonl`. Include timestamp, message_id, customer_id, line items,
    subtotal, discount_rate, discount_amount, total, currency, reviewer outcome, and draft_id.
11. Report the saved draft ID and quoted total. Never say the email was sent.

## Draft format

- Thank the customer and restate the requested items.
- Show a plain-text line-item table or readable list.
- Show subtotal, discount rate and amount, and final total in USD.
- Mention that availability and pricing are represented by the current quote.
- Sign as `Jane Peacock | Chinook Sales Support`.
