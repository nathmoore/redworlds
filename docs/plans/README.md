# Plans

Numbered implementation plans: scaffolding for a bounded piece of work, written so a session
can pick it up and act. **They are not a record of what is outstanding.**

| Plan | Status | Intent |
|---|---|---|
| [01 — Spike sprint](01-spike-sprint.md) | Closed 2026-09-22 | First numbers out of the real model, cheapest path first |
| [02 — Tape completion](02-tape-completion.md) | Closed 2026-09-22 | Nine tapes with real numbers and covers sized to the peg |
| [03 — Baseline walk](03-baseline-walk.md) | Open since 2026-11-11 | Walk the 2011 table to 2025, 2050 and 2100 on explicit, sourced structural assumptions |
| [04 — Power pathways](04-power-pathways.md) | Open, not started (2026-12-23) | Replace the one ceiling on solar and wind with storage, firm power and named pathways |

## The header

Every plan opens with four things, and the split between them is the point:

- **Designer intent** — Nathan's, one or two sentences. What he wanted out of it.
- **Success criteria** — the observable conditions that satisfy that intent.
- **Outcome** — met, partially met, or abandoned, once closed.
- **Added rigour (agent)** — structure, gates and checks an assistant added. These *serve* the
  intent; they do not extend it. An item here that stops serving the intent is dropped with a
  reason rather than carried as debt.

**Closure is a question about the intent, not a box count.** "Is the intent met?" has an
answer; "are all the boxes ticked?" does not, because an assistant can always add another box.
Nathan calls it. An assistant's job is to say, specifically, if the intent is *not* yet met —
not to defend the document's scope against him.

## A plan is workings

A plan records thinking in progress, so it keeps its history. Each session adds a dated
entry: what it set out to do, what it found, and what changed in the plan as a result.
Earlier results and ideas that were dropped stay where they are, marked as superseded, with
a pointer to what replaced them. A plan growing while it runs is normal.

The test for whether an entry is enough: could a later session see how the thinking got to
where it is, and why the order of work changed? The settled, measured account for a reader
who was not there belongs in `docs/design/`; a plan does not need to be that. See
[Calibrating corrections](../calibrating-corrections.md), rule 3.

**When a plan outgrows one read, its record moves beside it, whole.** The plan file is
what a session reads first, so it has to be readable in one go: the intent, where to
resume, the task list and the log of sessions. When it no longer is, the record moves
into companion files named after the plan: earlier handoffs, replaced lists and results in
`NN-history.md`, research in `NN-research.md`, the open questions and what is decided in
`NN-decisions.md`. Sections move as written, with a pointer left where each stood. Nothing
is condensed or deleted by the move, and later sessions still add their entries. The test
has two halves: can a session read the plan file once and know what to do next, and can it
still find how the thinking got there? A plan that passes as one file stays one file.
Plan 03 is the worked case.

## How a plan runs

**One task list, taken from the top.** The plan holds a single ordered list of tasks. A
session starts at the top and works down as far as it gets; no session is planned in
advance. The prompt can be as short as "continue plan 03".

**A task has a finish line.** One or two lines saying what done looks like, so a session
knows when to move to the next task and does not keep deepening the current one.

**A surprise becomes a task.** When work turns up something unexpected, the session writes
it into the list at the place its importance earns, says why in its dated entry, and
carries on with whatever is now at the top. It does not stop to re-plan, and it does not
follow the surprise just because it is fresh.

**The order follows the intent.** Tasks are ranked by how much they move the plan toward
its designer intent, and the list is re-ranked when evidence changes that. Tasks still
unranked or untouched when the intent is met are migrated or cut at closure; that is
expected.

**Open questions carry a default.** Each question for the designer is listed with the
default the work will proceed on, what would change if the answer were different, and how
hard it would be to undo. Work goes ahead on the default. A question is raised to stop work
only if it blocks the task at the top of the list and a wrong guess would be expensive to
reverse. The rest sit in the list; some will still be there when the plan closes, and that
is fine.

**A wide look before a long list.** For a plan the size of an epic, one early session
surveys everything the intent needs (every variable, every source, every blocker) before
the list is ordered, so depth goes where it matters and blockers surface early. After that
the list is the plan.

**For an epic, a rough whole before a deep part.** After the wide look, the first tasks
build every part in its crudest honest form, so there is an end-to-end result to measure.
Later tasks take depth to the parts that result shows matter. Each such round ends with
the same short report, so two rounds can be set side by side, and with a checkpoint where
the designer re-ranks what follows. In a rough round, a task that will not reach its
finish line in the session is cut down to the crudest form that runs and marked as a
placeholder, and what is missing becomes a later task; a deepening task that needs a
second session gets one. Rounds order the one list. They do not make a second list, and
the places a plan marks as sensible to stop are not a schedule: a session that gets
further carries on.

## Deferred topics

A closed plan keeps a short bulleted list of what it did not resolve, one line each, written
so a line can be pasted into a new conversation as a starting prompt. The backlog holds the
*authority* for those items; the plan holds the *situational memory* — what else was in play
when the question came up, and why it was parked. Both, because a backlog entry alone loses
the context that makes it easy to pick up again.

## How to read one

Check the **`Status:`** line first. A closed plan's unticked boxes are **history, not work** —
they record what the plan did not reach, not what anybody should do next. Do not try to finish
a closed plan and do not report its unticked boxes as open work.

What is actually outstanding lives in [`../backlog.md`](../backlog.md) (open modelling
questions) and in GitHub issues (tracked work). Settled decisions graduate into
[`../design/assumptions.md`](../design/assumptions.md); commit bodies carry the reasoning
trail.

## Why closed plans stay here

The sequencing in a plan dies when the work is done, but the *reasoning* — why a mechanism was
modelled this way, what was excluded and on what grounds — is the part worth keeping, and it is
hard to relocate without losing its context. So a plan is closed in place rather than deleted
or archived: the file and its published URL survive, and the header stops it reading as live
work. `AGENTS.md` § "Plans are closable" has the closing ritual.

## Opening a new one

Only when there is work that can actually start. A plan that lists blocked items is the
overhead this structure exists to avoid — if something is blocked on evidence or on a
decision, it belongs in the backlog until it is not.
