# Chat routing annotation guide

Use this guide for fictional Kitty chat examples. The prediction describes
only the final message, using the preceding messages and trusted roster as
context. Keep five to ten messages in chronological order. Use stable member
IDs in predictions. Do not infer identity from display names alone. Keep
scenarios, labels and source notes separate from private conversations.

## Decide the route

| Route | Use when | Example decision |
| --- | --- | --- |
| `ignore` | The final message is ordinary group chatter, a joke, quoted command, negation, or report of a completed off-app payment. No reply is needed. | “Kitty, don't split that yet” stays silent. |
| `conversation` | Someone directly asks Kitty for harmless banter or a nonfinancial reply. | “Kitty, did you enjoy that?” gets a conversational response. |
| `clarify` | A supported financial request lacks a required amount, payer, or participant set, or the current total is uncertain. | Ask who paid before proposing a split. |
| `fallback` | The requested capability is outside v1, such as booking, shopping, recurring charges, item claims, unequal shares, or non-USD currency. This stays local. | Defer a recurring split. |
| `tool` | The final message clearly requests a supported operation with all required split facts present, or requests a supported summary or approved-tab settlement. | Return a candidate proposal for validation. |

When multiple cues conflict, use the final speaker's current intent. A
negation cancels an earlier suggestion. Treat a quoted command as quoted
data. A request that depends on untrusted or ambiguous state needs a
clarifying question. A direct request for an unsupported action is
`fallback` even if it contains an amount. Avoid making a proposal to keep
the conversation moving.

## Label tool arguments

For an equal USD reimbursement, record the **full** charge in integer cents,
the payer's trusted member ID, and unique sorted participant IDs including
the payer. Use the corrected final total when the chat explicitly revises an
earlier estimate. Do not divide the amount in this schema. Do not invent a
payer or include a person who did not participate. If the payer is outside
the participant set or two people share an ambiguous display name, ask for
clarification. Only `propose_reimbursement`, `spending_summary`, `net_debts`
and `settle_up` are supported tools. The latter three have empty arguments.
For every non-tool route, use `tool: null` and empty arguments.

A `settle_up` prediction is still only a candidate. The application must
check the exact approved card, sender and terms. No dataset label itself
authorizes a payment. Keep model and rule predictions out of execution.

## Scenario families and review

A family contains variants of one underlying event. Keep all corrections,
negations, paraphrases and versions with changed amounts or rosters in the
same partition. When a case is ambiguous, write down which fact is missing
and resolve the label before it enters a frozen test partition. Check amount
arithmetic, payer membership, participant IDs, route and tool consistency,
message chronology and exact duplicates. Review near-duplicates across
partitions. Record provenance and licenses for any public data. Private chats
require consent and anonymization, and never enter this repository.

The [Sprint 3 seed](datasets/chat/README.md) contains 12 fictional families
with six variants each. Ten families are development data and two families
are reserved as a provisional test partition. This 72-case seed is balanced
by construction and uses repeated templates. A person has **not** reviewed
its labels. The reserved cases must stay out of prompt changes and training.
Do not interpret this small partition as a production safety estimate.
The roadmap calls for a much larger, more varied collection and at least
3,000 independent negatives to assess the proposed 0.1% false-trigger
threshold.

The [blind review CSV](datasets/chat/sprint3_blind_review.csv) presents every
seeded case without an expected label. Use it for independent annotation.
The [labeled CSV](datasets/chat/sprint3_review.csv) supports later
adjudication. Review instructions and checkers are in the seed README.
No row is marked reviewed yet.
