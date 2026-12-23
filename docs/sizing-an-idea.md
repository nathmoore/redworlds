# Sizing an idea

Someone reads about an intervention — a new technology, a policy, a change in how people
live, a geoengineering proposal — and asks: *how would this run as a tape? How far could it
go? Could it solve the problem?* This page is how to answer that question here, whether you
are a contributor working it by hand or an AI assistant asked it in this repository.

It is the working method for a question that arrives from outside. It changes nothing in
the model. An answer is not a repo change; see [Where an answer goes](#where-an-answer-goes).

Read [`AGENTS.md`](https://github.com/nathmoore/redworlds/blob/main/AGENTS.md) first for the
rules that apply to all work here, and [Explore with an AI](ai-guide.md) for what an
assistant can answer from a read and what needs a run.

---

## What a good answer looks like

Eight parts, in this order. Each can be short. Skipping one is fine when it plainly does not
apply, but say so in a line rather than leaving it out silently.

1. **The mechanism, restated.** What physically changes in the world if this happens? Strip
   the framing: "a volcano destroyed methane" becomes "chlorine atoms made in sunlit aerosol
   oxidise methane in the air". Most confusion later traces back to an unstated mechanism.
2. **Can the table see it?** The five steps in [Explore with an AI](ai-guide.md#working-a-modelling-decision-with-an-assistant):
   is it a change to demand or to production recipes; which wing (BUILD moves money, SWAP
   keeps it, REDUCE removes it); which products, as checked labels; which region; what it
   leaves out. Three honest outcomes:
    - **Expressible** — it is a shock to `Y`, `A` or `S`, and the engine can size it.
    - **Partly expressible** — the table can price what deploying it costs and emits, but
      the effect itself sits outside the economy (carbon removed from the air, a change in
      atmospheric chemistry). Say which half is computed and which is an exogenous number
      put in by hand, and cite where that number comes from.
    - **Not expressible** — stop there. That is a result, not a failure
      ([`tape_records.md` §2](design/tape_records.md)).
3. **The theoretical maximum.** The ceiling, set the way
   [`tape_records.md` §4–6](design/tape_records.md) sets every ceiling: what physics allows
   with cost and acceptability set aside, as an intensity times an extent, in per-person
   units, with every ceiling stated rather than called "unlimited". Then in **bricks**: the
   ceiling's cumulative over 2050–2100 divided by the brick, read from the latest
   `data/exports/tape_table_*.json` (`brick_co2e_t`) rather than from memory. Say which
   existing ceilings it would compete with for the same constraint (§5, *Ceilings that
   share a constraint do not stack*).
4. **When.** Where the technology sits on its maturity curve, using the three dials of
   [How the walk models technology change](design/technology_change.md) — start, speed,
   ceiling — and which dial carries the uncertainty. Put the published views side by side:
   policy outlooks (the IEA's scenarios, and its Clean Energy Technology Guide for
   readiness levels), integrated models, the feasibility literature's record of how fast
   anything has scaled, and the delivery discount for planned projects. Where no source has
   been read, write "not researched" rather than describing a school's view from memory.
5. **How much luck it needs.** The spread, not the dice: low, central and high cases, each
   tied to a source or a stated assumption, and which assumption moves the answer most.
   Say plainly when even the **sign** is uncertain. How that spread becomes outcome odds is
   the game's business; how wide it is, and why, is this repo's.
6. **Which gases, and does the score see them?** The score is tonnes of CO₂e, and the
   temperature conversion beside it is defined on CO₂ alone
   ([`tape_records.md` §10](design/tape_records.md#the-golden-tape-under-scrutiny)).
   Short-lived gases such as methane warm through their rate, not their cumulative total,
   so a GWP100 figure is a conversion with a known distortion, not an equivalence. When an
   idea works mainly on a non-CO₂ gas, say how far the metric represents it.
7. **Against what already exists.** Set the result beside the solved tapes in
   [`tape_records.md` §7](design/tape_records.md), and beside the most direct way of getting
   the same effect (cutting an emission at source, against removing it afterwards).
   Magnitude is most legible as "about N copies of this tape" or "N bricks".
8. **What it does not capture.** The honest footnote, starting from
   [`assumptions.md` § Known limitations](design/assumptions.md#known-limitations) and adding
   whatever this idea brings: side effects outside the carbon account, interactions with
   other tapes, constant trade shares, no price channel.

---

## Label every number

Each figure in an answer carries where it came from:

| Label | Means | Example |
|---|---|---|
| **run** | Engine output, with the command or script that produced it and the cached world it ran on | "−8.85 Gt CO₂e a year, `apply_reduce` on the walked `baseline_2050_agg7`" |
| **source** | A published figure, cited in short form | "IEA Energy and AI 2025, Base Case" |
| **arithmetic** | Back-of-envelope from stated inputs, with the inputs shown | "900 t/day × 365 × 51 yr × GWP100 27" |
| **assumption** | A value chosen for the answer, with the reason | "300 g/kWh, the contract's 2050 grid anchor" |

An unlabelled number is the failure [Explore with an AI](ai-guide.md#where-assistants-reliably-go-wrong-here)
warns about: a figure generated rather than computed. Arithmetic is legitimate and often
enough; it is only a problem when it passes for a run.

**Running is usually cheap.** With a cached world in `data/worlds/`, a Y-side shock
(REDUCE, SWAP) solves in seconds and is exactly linear in its fraction, so one solve gives
the answer at every magnitude. Check the cache before building anything, and never rebuild
a baseline unprompted. Scratch scripts for an answer belong outside the repo, or in a
gitignored folder.

---

## When to ask, and what

Ask when the questioner's choice changes the answer by more than the uncertainty already in
it. The forks that usually matter:

- **Which region.** A ceiling and a per-head figure can differ tenfold between regions.
- **Which variant of the mechanism.** "Methane removal" by chlorine, by hydroxyl or by
  photocatalytic paint are three different ideas with three different side effects.
- **What counts as the effect.** CO₂e on GWP100, CO₂ only, or warming.
- **How big.** One cover, the full ceiling, or a figure they have in mind.

Ask with a default attached ("I'll size it for Europe and Central Asia unless you'd rather
another region") and carry on with the default rather than waiting, unless the next step is
expensive or the default would mislead.

---

## Questions that are not policies

Some questions are thought experiments rather than interventions anyone could choose: a
disaster, a population falling, a technology that only exists in fiction. They are often
asked in good faith, and the scale comparison can be illuminating. Answer them the same way,
sizing the change honestly against the same yardsticks, and say in the first lines that the
result is a comparison, not something to recommend. The model measures; it does not endorse.

---

## Where an answer goes

An answer to an outside question is a reply, not a contribution. Do not add the idea to
`data/tech_choices/options.toml`, the tape records or the design docs because someone asked
about it. If the answer turns up something the model should carry — a missing mechanism, a
ceiling that looks wrong, a source worth reading — record it as an open question in
[`backlog.md`](backlog.md) or an issue, per `AGENTS.md` § Modelling discipline. Sources are
cited and never copied in, per `AGENTS.md` § Sources.
