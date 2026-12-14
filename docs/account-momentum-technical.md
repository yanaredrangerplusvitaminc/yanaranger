# EMEA Account Momentum: technical document

Board: https://claude.ai/artifact/Tg6SGAYNzMe5RRfr5KXAig (page version 39, 14 Dec 2026)
Owner: Yana. This file holds schema and process only. Account data lives in the board's database, not in git.

## 1. What the page is

One account-centred dataset, read by every view on the page.

- Accounts tab: rail, filters, "This week, by next touch" queue, nurture list, then either stage lanes or the compact table.
- Forum, 9 Dec tab: the `event` collection.
- Sari and Yana tab: the `discuss` collection. "Open card" links resolve against `accounts`.
- Owner views are filters on the same rows (Owner: Next touch or CRM record, then a person). There is no second copy of the data.

Runtime: vanilla JS, `window.claude.use("db")`, live `onSnapshot` on `accounts`, `event`, `discuss`. Writes from the page: stage, parked reason, next date, date label, priority (`accounts`); status (`event`); status, when, answer (`discuss`).

## 2. Account schema (`accounts/<id>`, schema `am-2`)

New fields sit beside the legacy fields. Legacy fields (`lane`, `status`, `next`, `due`, `owner`, `journey`, `contacts`, `notes`, links) are kept and never deleted.

| Field | Type | Meaning |
|---|---|---|
| `stage` | new, followup, qualified, scoping, contracting, parked, closed | Documented internal stage. Drives the lanes. |
| `park` | {reason, review?, trigger?} | Only when parked. reason: Waiting on buyer, Nurture, Contributor, Paused. review is a date; trigger is the event that reopens it. |
| `outcome` | string | Only when closed, e.g. Won, Disqualified. |
| `crm_stage` | string | Original Monaco stage, as recorded. Never rewritten to match `stage`. |
| `crm_owner` | string | Monaco record owner. |
| `touch_owner` | string | Who makes the next touch. Can differ from `crm_owner`. |
| `deals` | [{crm, id, name, url, stage, stage_key, owner, note}] | Linked commercial threads under this account. |
| `threads` | [{name, owner, note}] | Separate commercial threads with no CRM deal of their own (e.g. two buyer contacts at one account). Shown under Linked deals. |
| `source_tags` | [Forum, ADIPEC, WETEX] | How the account came in. Filterable. |
| `rel_tags` | [Forum Contributor, Partner] | Relationship, independent of commercial stage. |
| `contributor_note` | string | Why the contributor tag applies. |
| `last_touch` | {date, context, source} | Last verified human touch. source is a link or a named record. |
| `next_action` | {what, owner, date?, date_label?, trigger?, kind?, verified?} | kind "internal" keeps it out of the buyer queue. |
| `date_label` | buyer-confirmed, internal plan, estimate | Confidence of `next_action.date`. |
| `booked` | {date, time, what, owed?, status?, label} | Booked session. Enters the queue only when `owed` is set. |
| `discrepancy` | string | Shown as "Check:". Board and CRM disagree, or a fact is unresolved. |
| `review_flag` | string | Not reconciled on 14 Dec. Row stays in its lane, labelled Needs review, and stays out of the queue. |
| `merged_into` | doc id | Duplicate account. Hidden from every view. |
| `collab` | string | Internal Collaborator on the account. Not a buyer, never on a buyer call list or in forecast. |
| `display_name`, `phone` | string | Optional. `phone` is "Name: number, source"; the number shows in the call queue for buyer touches. |
| `reconciled` | date | Date the row was verified against sources. |
| `next_action_superseded` | object | The previous `next_action`, kept when a reconciliation replaced it. |
| `next_action_lapsed` | object | The plan that lapsed when a cold lead moved to the January round. Shown for context only. |
| `checked_note` | string | Result of a source check with no new evidence (formerly written to `review_flag`). Informational; does not hide the row. |
| `audited` | date | Date of the deal audit that cleared stale dates and flags. |
| `schema`, `updatedAt` | string | Version marker and last write. |

## 2b. Forum guest schema (`event/<id>`)

One row per person invited to the 9 Dec forum, whether or not they replied or came.

| Field | Type | Meaning |
|---|---|---|
| `status` | Attended, Confirmed, did not attend, Replied: interested, Replied: next time, Invited, no reply, Declined, Invite bounced, Internal / host | The dropdown on the Forum tab. Legacy values map on read (Cannot attend to Replied: next time, Interested/Tentative to Replied: interested). |
| `invited_by` | Yana, Sari, Via Teleb, Via contact | Who sent the invitation. `invited_note` keeps the full wording. |
| `channel_type` | Email, LinkedIn, Phone, Via contact, Not recorded | How it was sent. `channel_detail` keeps the full wording. |
| `invited_at`, `replied_at` | date | When the invite went and when the person answered. |
| `reply` | string | What they said, in short. |
| `priority` | High, Medium, Low, None | Follow-up priority. Default from status: Attended and interested High, confirmed-absent and next time Medium, no reply Low, declined/bounced/internal None. |
| `sources` | [string] | Gmail thread, Confluence page, Granola note or Slack message behind the row. |
| `name`, `title`, `company`, `email`, `owner`, `next`, `notes` | string | Person and follow-up. |

## 3. Display rules

- Queue ("This week, by next touch"): rows not closed, not merged, not `review_flag`, with `next_action.date` (or `park.review`) on or before this Friday; plus rows with `booked.owed`. Split into Buyer touches and Internal actions (`kind: "internal"`).
- Parked rows appear in the queue only when their task or review is due. In the lane they group by reason and show review date or trigger.
- Closed lane is collapsed unless the Closed filter is on or a search is active.
- No overdue counter. Rail counts: buyer touches this week, internal actions this week, booked with something owed, not yet reconciled, record differs from CRM.
- Legacy fallback: when `next_action` is missing the page reads `next`, `owner`, `due` and labels the date internal plan. Stage falls back to the legacy lane mapping in section 5.

## 4. Source precedence

When sources disagree, the higher one wins and the lower one becomes a `discrepancy`:

1. Verified deltas Yana or Sari state in the session (dated, e.g. 14 Dec).
2. Monaco live, read-only (opportunity stage, owner, notes, events).
3. Confluence recap pages, Granola notes and transcripts, Gmail Sent receipts.
4. Legacy board fields.

"Not found" is a valid value. When an outcome is not documented, the card says so and carries an internal action to capture it.

## 5. Mapping

Monaco stage to internal stage:

| Monaco | Internal |
|---|---|
| Potential Lead | followup |
| Meeting Booked, Lead Qualified | qualified |
| Technical Validation, Pilot Scoping, Pilot | scoping |
| Pricing Agreement, Purchasing Order | contracting |
| Nurture | parked (reason from the verified delta, else Nurture) |
| Closed Won, Closed Lost, Disqualified | closed (outcome set) |

Legacy board to internal stage (unreconciled rows): status done to closed; status nurture, hold or waiting to parked; lane To approach or Kyle intro to new; Follow-up owed, No reply, ADIPEC lead, Active to followup; Closing to contracting; Customer to closed; Nurture, On hold, Parked to parked. Parked rows derived this way get trigger "Needs review: carried over from the board status".

Where the verified stage differs from Monaco, both are kept: `stage` holds ours, `crm_stage` holds Monaco's, and an automatic `discrepancy` names the gap.

## 6. Duplicate accounts and separate commercial threads

- Duplicate account (same buyer entered twice, or a subsidiary that is the same buying centre): keep one card. The other gets `merged_into: <id>` and is hidden. Its deals move into the surviving card's `deals`. Nothing is deleted.
- Separate commercial threads at one buyer (expansion, a second business unit, a won record plus an open signature path, a regional office vs HQ): one card, several entries in `deals`, each with its own CRM stage and owner. The card's `stage` reflects the thread the next touch is about.
- Separate buying centres that act independently (different BUs with their own budget and contacts): separate cards, linked through notes. Do not merge.
- Two people at one account working different threads: one card; the discrepancy line names both threads until they are reconciled.

## 7. Refresh

1. Dump the database: ArtifactData `list` on `accounts`, `event`, `discuss` with `out_dir` (keeps each doc's version for pinned writes).
2. Read Monaco (read-only): `execute_sql` on `opportunity_lifecycle` for current stage, owner and notes of opportunities owned by Sari and Yana; `get_meeting` for event outcomes.
3. Read the week's Granola notes, the Confluence recap page and Gmail Sent receipts for the dates in scope.
4. Build patches (the 14 Dec build script lives in the session scratchpad, not in git): apply verified deltas, map stages, set `last_touch`, `next_action` with `date_label`, `discrepancy`; flag everything else with `review_flag`.
5. Write with ArtifactData `batch` (50 or fewer per batch), every entry pinned with `if_version`. Fields are only added or replaced; superseded text stays (e.g. `next_superseded`, the card's "Earlier next step").
6. Open the board and check: stage chips, owner (touch vs CRM), parked rows only in the queue when due, internal actions out of Buyer touches, no console errors.

Constraints: Monaco and HubSpot stay read-only from this process. No buyer outreach is sent from it. Kyle's North America records are not touched. Meeting figures are internal.

## 8. 14 Dec state

- 135 account docs (4 added: three contributors and one new lead), 52 event rows, 55 discuss rows.
- 43 rows marked reconciled on 14 Dec; 93 rows carry `review_flag` (92 not closed, the rail count); 1 merged.
- Monaco opportunities with no board card were left unmapped and listed for review.
- Page verified on 14 Dec against a local copy of the live data in Chromium: lanes and counts, stage and owner filters, parked grouping, queue split, table view and click-through, Forum and Sari tabs, phone width without horizontal scroll, no console errors.

## 9. 14 Dec evening update

Supersedes the counts in section 8 (kept for history).

- Deal audit: no account has a past `next_action.date`, `due` or `park.review`, and no `review_flag` remains. 43 cold leads with a lapsed plan carry a January round (week of 11 Jan, 14 Dec decision) and keep the old plan in `next_action_lapsed`. Closed rows carry no open action.
- Forum: 199 guest rows (52 updated, 147 added) from Gmail, Confluence plan and recap, Granola, Slack and the check-in sheet. 17 attended, 12 confirmed but absent, 7 interested, 5 next time, 141 no reply, 13 declined, 2 bounced, 2 internal.
- Page version 39: Forum tab with status, priority, invited-by and channel filters. Verified in Chromium against a local copy of the live data; no console errors.

Superseded: the earlier lane board (lanes by board status with an Overdue lane and a "Who" bar) was replaced on 14 Dec by this stage board. Its version remains in the artifact history.
