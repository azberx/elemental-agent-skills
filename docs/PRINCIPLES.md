# Design Principles — elemental-agent-skills

This repo uses its three core skills. These are our principles, in
priority order. When two conflict, the earlier one wins.

## P1 — Keep orchestration optional

**Rule:** When a workflow depends on a specific host, isolate it from the
three portable skills and require explicit invocation.
**Because:** People should be able to run an ordinary task without starting
a second agent or imposing a provider on the whole project.
**Example:** Only `$paseo-flow` requests a pinned code writer. A regular
research note works with any model.

## P2 — Hard checks over soft advice

**Rule:** When a rule can be checked by a script, we ship the script; prose
alone is the fallback, not the product.
**Because:** Agents skip prose under context pressure. A failing check does
not get skipped.
**Example:** "Every goal needs a guardrail" is enforced by
`tools/elemental.py check`, not just written in the project-goals skill.

## P3 — Dogfood or delete

**Rule:** When we recommend a practice we don't follow in this repo, we
either adopt it here or remove the recommendation.
**Because:** A methodology repo that doesn't run its own methodology is
marketing, and readers can tell.
**Example:** This file, `GOALS.md`, and `docs/research/` exist because the
skills say every project should have them.

## P4 — Zero dependencies, plain files

**Rule:** When a feature needs a package install, a server, or an account,
we find the plain-Markdown-plus-stdlib way or drop the feature.
**Because:** Install friction kills skill adoption; a skill you can't copy
into a repo in ten seconds won't be copied at all.
**Example:** The CLI is one Python file using only the standard library.

## P5 — Evidence before expansion

**Rule:** When adding content, we require a failure it prevents — observed
in real use or in an eval — not a hypothetical one.
**Because:** Skill files bloat with plausible-sounding advice until agents
stop reading them. Every line must earn its context.
**Example:** Checklist sections were added after seeing agents produce
research summaries with no verdict; a proposed glossary was cut for lack of
any observed need.

## Changelog

- 2026-12-28 — Initial set, written the day the repo was created.
- 2026-12-29 — Moved from the repo root to `docs/` (the root copy read as a
  template to new visitors) and given stable P<n> IDs. Rules unchanged.
- 2026-12-30 — Owner approved a fourth, explicitly invoked Paseo skill. The core stays portable.
