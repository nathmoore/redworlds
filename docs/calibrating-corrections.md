# Calibrating corrections

How to turn a correction into a rule without overshooting. `AGENTS.md` carries the short
version; this page has the reasoning, the worked examples and the revision history.

Read it when a conversation has produced something a future session will re-read: a line in
`AGENTS.md`, a convention in a README, an entry in `docs/design/assumptions.md`, a rule in a
plan's header.

## Why this needs a page

Working with an assistant, a correction tends to be applied harder and wider than it was
meant. Told that a document over-explains, the assistant shortens every document. Told that
a claim was too confident, it hedges every claim. The fix for one mistake becomes the next
mistake, and because the rule now sits in writing, each later session repeats it.

The rule that gets written should be the durable thing the exchange taught, at the weight
and reach it really has. The correction was only the occasion.

## The rules

Numbered so they can be cited and revised one at a time. In priority order.

**1. State what to aim for, at its real weight.** Write the rule as if teaching it fresh.
Lead with what to do. If a "not X, but Y" shape helps, keep X to a clause so Y carries. Size
the rule to how much rests on it, not to how sharp the correction felt.

**2. Write the general lesson, which is often not the mirror image of the mistake.** "That
was too long, so: be short" is the mirror image. Ask what the exchange showed about the
work, and write that. It usually points somewhere more general than the thing corrected.

**3. Give the rule its scope.** Say which documents, code or situations it covers, and name
the nearest thing it does not cover. A rule with no stated scope gets applied everywhere.
Most of this repo's writing falls into three kinds with different needs:

| Kind | Examples | What it is for |
|---|---|---|
| Reader-facing | `docs/design/`, `README.md`, `docs/ai-guide.md` | A settled account for someone who was not there. Measured, no more emphasis than the content carries |
| Workings | `docs/plans/`, the open questions in `docs/backlog.md` | Thinking in progress. Keeps what was expected, what was found and what changed, in the order it happened |
| Rules | `AGENTS.md`, conventions in a README | What to do, stated once, with its reason |

**4. Make the rule able to stand alone, and give it a way to return "leave it as it is".**
A reader should not need the original conversation to apply it. Where it cannot fully stand
alone, do one of three things: make the call in the document and put the reasoning in the
commit body; cross-reference where the reasoning lives; or add one clause saying why the
point arose. Prefer a test over a one-way instruction. "Would a reader who was not there
miss this?" can answer no. "Always cut" cannot.

**5. Write reader-facing documents for someone who was not in the room.** State facts in
their settled form. Leave out the document justifying its own choices ("brevity is right
here") and narrating how it was made ("as confirmed", "now resolved", who remembered what).
Keep provenance the reader acts on: a confidence flag, a source to re-check, an open
question with an owner. Where a settled statement might look overstated and get flattened
by a later edit, one clause saying why it carries that weight is enough. This rule is for
reader-facing documents. Workings keep their history: see rule 3.

**6. Rules live in the repository.** A working rule goes where every contributor and every
tool will meet it: `AGENTS.md`, or a page it points to. An assistant's private memory or a
tool-specific settings file is not a home for one. The maintainer cannot review it there,
other tools never see it, and two copies drift apart. A tool's memory may hold a pointer to
the rule and nothing more.

## Revising a rule

This guidance is expected to be wrong in places, and the fix is the same as for any other
rule here.

- When a rule over- or under-shoots, **sharpen that rule** in place. Do not add a caveat
  beside it or a new rule that contradicts it.
- Add a **worked example** below, dated: what was written, what was wrong with it, which
  rule failed, what changed.
- Add a line to **Revisions**.
- If the short version in `AGENTS.md` no longer matches, change it in the same commit.

## Worked examples

### Plans kept too short (2026-11-14)

*What happened.* An assistant was asked to follow guidance about not over-correcting and not
over-emphasising. Over three sessions on plan 03 it applied that as "keep documents short
and consolidated" to every document, plans included. Each session rewrote the plan's handoff
and results into a tidy current state. The plan lost what a sprint plan is for: the record
of what each session expected, what surprised it and why the order of work changed. A
second note about how plans should be written was then saved only in the assistant's own
memory, where the maintainer could not see or adjust it.

*Which rules failed.* The request was about reader-facing design documents, and nothing
written down said so. A rule with no scope was applied everywhere (now rule 3). The follow-up
lived outside the repository (now rule 6).

*What changed.* Rules 3 and 6 were added. `docs/plans/README.md` gained "A plan is
workings", which says plans keep their history and add to it. The mirror-image rule, "plans
should be long", was not written: length is not the point. The test is whether a later
session can see how the thinking got to where it is.

### A plan too long to read (2026-11-15)

*What happened.* The rule written the day before said a plan keeps its history and is
added to, not condensed. Plan 03 then grew from 813 lines to 2,053 in one session: three
handoffs, some thirty research results, two lists of questions. A session asked to continue it
could not take it in at one read, and the maintainer could not find which decisions were
his to make.

*Which rule failed.* Rule 3 again, from the other side. "Plans keep their history" said
what to keep and not where, so it was applied as "everything in one file". The mirror
image, "keep plans short", was the mistake of the first example and was not written.

*What changed.* `docs/plans/README.md`, "A plan is workings", gained a paragraph: when a
plan outgrows one read, its record moves into companion files beside it, as written. The
test now has two halves, and either can fail: a session can read the plan file once and
know what to do next, and it can still find how the thinking got there. Plan 03 was split
that way, with no section rewritten.

## Revisions

- **2026-11-15.** Second worked example. No rule on this page changed; the scope of "plans
  keep their history" was sharpened in `docs/plans/README.md` and in the short version in
  `AGENTS.md`.
- **2026-11-14.** Page created. Rules 1, 2, 4 and 5 restate working guidance the maintainer
  developed on another project. Rule 3 (scope) and rule 6 (rules live in the repository)
  are new here, from the worked example above.
