---
name: project-goals
description: Define and maintain how a project's success is measured — overall and per subsystem — as concrete metrics with baselines, targets, and guardrails. Use when starting a project, when "is this good enough?" has no answer, before optimizing anything, or when a change needs a success criterion to be judged against.
---

# Project Goals

Principles say how to decide. Goals say whether it worked. A goal without a
measurement is a wish; a measurement without a baseline is a number looking
for meaning.

Every goal needs a **metric, baseline, target, guardrail and measurement
method**. Use the same criteria from the first experiment through delivery.

## Where goals live

One canonical file, mirroring where principles live:

1. `GOALS.md` at the repo root
2. `docs/GOALS.md`

Structure it in two layers:

- **Project goals** — the 3–5 outcomes the whole project exists for. Head
  each one `### G<n> — Name`. An ID never changes and is never reused;
  research notes cite goals by ID and the checker rejects unknown IDs.
- **Subsystem goals** — for each major subsystem, the metrics it owns. A
  subsystem goal must trace up to a project goal; if it doesn't, either the
  subsystem is unimportant or the project goals are incomplete.

Use `templates/GOALS.md` as the starting shape.

## Defining goals

1. **Start from the user outcome, not the implementation.** "Restore a photo
   in under 5 seconds" is a goal. "Use Redis" is a decision. Decisions get
   judged by goals, never the reverse.
2. **Make every goal measurable by an agent.** Prefer metrics an agent can
   check itself: test suites, benchmarks, eval sets, logs, analytics queries,
   build times, bundle sizes. A goal only a human can eyeball will not be
   checked at 2 a.m. by an autonomous run.
3. **Record the baseline honestly.** Measure before setting the target. A
   target set against an imagined baseline produces fake progress.
4. **Set targets with a date or a milestone.** "p95 latency < 200ms" is a
   standard; "p95 latency < 200ms by the v1 launch" is a goal. Standards are
   fine too — label them as such.
5. **Pair every target with a guardrail.** The metric that must not get worse
   while chasing this one: accuracy vs. latency, conversion vs. refund rate,
   speed of shipping vs. escaped defects. Unguarded metrics get gamed, by
   humans and agents alike. "None" is not a guardrail; the checker treats
   `none`, `N/A`, `TBD` and `...` in any field as missing.
6. **Name the measurement method.** Exact command, query, or dashboard. "Check
   performance" is not a method; "`npm run bench` on the fixture corpus" is.

## Using goals to judge work

- For routine fixes, run the relevant regression check. Reserve measurement
  plans for changes that claim a measurable improvement.
- Before implementing an improvement, agree on the goal ID, target, guardrail
  limits, method and test budget. Put them in the existing task or spec.
  Anyone taking over uses those same criteria.
- Compare before and after on equivalent inputs. Keep the command, revision
  and results together. Reuse valid evidence for an unchanged candidate.
  For parallel work, check the integrated result against the original goal.
- Check the actual numbers even if `elemental.py check` passes. A missed
  guardrail blocks acceptance. A missing reading leaves the claim unverified.
  For example, a 9 s median exceeds a 5 s limit even with a 99.95% restore
  success rate. Report the gap without moving the threshold.
- When goals conflict, the ordering in `GOALS.md` is the priority. Flag
  recurring conflicts for revision, same as principles.

## Maintaining goals

- **Review on a cadence** (per release or monthly): baselines move; a target
  met long ago should be raised, retired, or converted to a standard.
- **Retire achieved goals visibly.** Move them to a "met" section with the
  date and final number. Quietly deleting them erases the evidence that the
  system works.
- **New subsystem = new goals section** before or alongside its first code,
  not after it becomes load-bearing.
- **Human approves changes** to project-level goals. Subsystem targets within
  an agreed project goal can be tuned by the agent with the change logged.

## Anti-patterns

- **Vanity metrics:** stars, lines of code, test count without coverage of
  what matters. If the number going up doesn't mean users are better off,
  it is not a goal.
- **Metric without method:** nobody can reproduce the number, so nobody
  trusts it, so it decides nothing.
- **All targets, no guardrails:** the fastest way to optimize a project into
  a wall.
- **Goals as documentation theater:** written once at kickoff, never read
  again. If `empirical-research` verdicts don't cite goals, the goals file
  is dead — fix the loop, not the file.

## The checker

`install.sh` puts a copy of the checker next to this file, at
`scripts/elemental.py`. Run it with the project directory as the argument:

```bash
python3 <this skill's directory>/scripts/elemental.py check <project dir>
```

It exits non-zero on structural errors. If the file is missing (the skill
was copied by hand), say so in your reply and carry on; do not claim the
check passed.

## Checklist when defining or measuring goals

- [ ] Loaded GOALS.md (or confirmed it doesn't exist yet)
- [ ] Stated which goal(s) this work serves, or labeled it honestly as serving none
- [ ] Baseline measured (not imagined) before setting or judging a target
- [ ] Guardrail named alongside every target metric
- [ ] Measurement method is an exact command/query/dashboard
- [ ] Ran `scripts/elemental.py check`; no missing fields, no stale baselines
      (or said the checker is missing)

## Required output

For a measured change, report before/after numbers from the named method, guardrail
included: "restore p95 8.1s → 3.4s (guardrail: success rate 99.2% → 99.3%)".
"Should be faster" or a target metric with no guardrail reading is not a
result and must not be presented as one. Name the goal by ID (`G2`).
For a routine fix, the check and its outcome suffice.
