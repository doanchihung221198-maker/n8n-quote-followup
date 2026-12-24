# Stop quote follow-ups after a customer replies

**Doan Chi Hung · n8n integration lab · AI-assisted · Synthetic data**

A reminder can become inappropriate between scheduling and delivery. In this local demo each quote has one key. A reply, acceptance, decline, unsubscribe or booking stops follow-up for that key and removes a pending draft. The demo never sends a message.

## Three outcomes

| Quote | Events in simulated minutes | Final result |
|---|---|---|
| Q2 | Open at 0, reply at 90, check at 1440 | No draft |
| Q1 | Open at 0, draft at 1440, reply at 1442 | Pending draft removed |
| Q8 | Open at 0, check at 1440, no reply | One draft for review |

The due time is 1,440 simulated minutes after opening. A repeated check cannot create a second draft. A stop recorded before an open blocks the late open. A check without a known quote goes to review.

**33 of 33 checks passed.** The only remaining draft belonged to Q8. The event log includes late replies, duplicate opens, bookings before and after the due time and an unsupported event.

## What the test covers

The n8n webhook accepts explicit events. The Code node validates the quote ID, event and simulated time. An HTTP Request node calls a local Python service. SQLite stores state and drafts across service restarts. No live mailbox, reply classifier or scheduler is connected. A quote-level unsubscribe in this demo does not implement global contact suppression.

## Before live use

Agree on thread matching, automatic replies, time zone and consent rules. Check contact-wide suppression and the latest reply immediately before dispatch. Hold unmatched threads for review. Test concurrent updates and delayed events in staging. To roll back, pause dispatch, quarantine queued drafts, restore the previous workflow and review each pending quote.

## Reproduce locally

Use an isolated, disposable local environment with Bash, Python 3, curl and the n8n CLI on PATH. The recorded run used n8n 2.50.19. Keep ports 18019, 18819 and 18919 free. Run one lab at a time. Do not use a production n8n database or credentials.

```bash
bash start.sh
```

The script imports and activates the sample inside a temporary local n8n instance, runs the checks, rewrites the proof files and removes the temporary instance. Only loopback endpoints are used for the workflow. The simulation processes requests sequentially.

[Workflow](workflows/02.json) · [Test inputs](cases.json) · [Full observations](proof/results.json) · [Final records](proof/records.json) · [Simulator](mock.py)

<details>
<summary>All 33 checks</summary>

| Case | Expected | Observed |
|---|---|---|
| Q1 / open at 0 | SCHEDULE | SCHEDULE |
| Q1 / open at 1 | DUPLICATE | DUPLICATE |
| Q1 / tick at 1439 | WAIT | WAIT |
| Q1 / tick at 1440 | DRAFT | DRAFT |
| Q1 / tick at 1441 | DUPLICATE | DUPLICATE |
| Q1 / reply at 1442 | STOP | STOP |
| Q1 / tick at 2900 | BLOCKED | BLOCKED |
| Q2 / open at 0 | SCHEDULE | SCHEDULE |
| Q2 / reply at 90 | STOP | STOP |
| Q2 / tick at 1440 | BLOCKED | BLOCKED |
| Q3 / open at 0 | SCHEDULE | SCHEDULE |
| Q3 / accepted at 90 | STOP | STOP |
| Q3 / tick at 1440 | BLOCKED | BLOCKED |
| Q4 / open at 0 | SCHEDULE | SCHEDULE |
| Q4 / declined at 90 | STOP | STOP |
| Q4 / tick at 1440 | BLOCKED | BLOCKED |
| Q5 / open at 0 | SCHEDULE | SCHEDULE |
| Q5 / unsubscribe at 90 | STOP | STOP |
| Q5 / tick at 1440 | BLOCKED | BLOCKED |
| Q6 / reply at 1 | STOP | STOP |
| Q6 / open at 3 | BLOCKED | BLOCKED |
| Q7 / tick at 2 | REVIEW | REVIEW |
| Q7 / unknown at 2 | REJECT | REJECT |
| Q8 / open at 0 | SCHEDULE | SCHEDULE |
| Q8 / tick at 1440 | DRAFT | DRAFT |
| Q9 / open at 0 | SCHEDULE | SCHEDULE |
| Q9 / booked at 5 | STOP | STOP |
| Q9 / tick at 1440 | BLOCKED | BLOCKED |
| Q9 / open at 1441 | BLOCKED | BLOCKED |
| Q10 / open at 0 | SCHEDULE | SCHEDULE |
| Q10 / tick at 1440 | DRAFT | DRAFT |
| Q10 / booked at 1441 | STOP | STOP |
| Q10 / tick at 1500 | BLOCKED | BLOCKED |

</details>
