---
name: empirical-research
description: Test a disputed claim or an uncertain proposal against project principles and goals before committing to it. Use for competing approaches, costly or irreversible decisions, and explicit evaluations. Skip routine implementation with a known fix.
---

# Empirical Research

**Find the cheapest check that could prove the idea wrong and run it first.**
If the fix is known and reversible, implement and check it directly, even
across several files. Skip the research workflow unless asked to evaluate it.

## Inputs

Before researching, load the project's `PRINCIPLES.md` and `GOALS.md`
(see the `design-principles` and `project-goals` skills). If they don't
exist, report the missing input and any facts you can establish. Give a
summary only. The verdict and note requirements below apply to research
with both inputs. Ordinary work can continue without bootstrapping a project.

Check related decisions in `docs/research/` or `research/` first. Reuse a
result when its assumptions, inputs and thresholds still hold. To gather
just the relevant rules, metrics and prior decision paths for another agent,
run `python3 scripts/elemental.py brief <project dir> P2 G1` from this
installed skill, substituting the IDs that apply. Reading the files works too.

## Match the work to the risk

- **Small proposal.** One decisive check and a paragraph suffice.
- **Uncertain outcome.** One agent can plan and run the cheapest test.
  Record the decision once. An existing spec can link to that note.
- **Independent parts.** When delegation is available and authorized, split
  only work that benefits from parallelism. Give each writer exclusive paths,
  the applicable P/G IDs, the check to run and the evidence to return. One
  owner combines the results and records the verdict. Workers stay in scope
  and return findings directly without starting another round of delegation.

On Paseo, use `list_profiles` before delegating. Match the work to the
configured profiles, e.g. Planning for read-only diagnosis and Execution
for a spike. Pass the selected profile settings to `create_agent`. Keep
the work local when one agent suffices. Follow project and host rules
for required approvals and verification.

## Review a decision only when it matters

Default to self-checks. Request one focused, read-only second opinion when
the user asks, **before** a hard-to-reverse commitment (e.g. changing a
public data format), or **at acceptance** if conflicting evidence could
change the verdict. Pick the point where the answer changes the next action.
Use an existing host or human review when it answers the question. Reopen
it only if new evidence changes the decision.

Give the reviewer the question, relevant rule or threshold and raw evidence.
On Paseo use Reviewer for a proposal or Verifier for disputed results.
Prefer a different model from the author when available. If independent
review is unavailable, say so and keep any required review open. A second
opinion cannot grant permission to act or to change project principles
and goals.

Only a concrete violation or missing decisive evidence blocks acceptance.
Keep suggestions optional. After two unsuccessful fixes to the same blocker,
stop retrying and revisit the assumption with the evidence collected.

## Research procedure

### 1. Restate the ask as a falsifiable claim

Turn "we should add X" into "Adding X will improve <goal metric> by <amount>
without breaking <guardrail>, and is consistent with <principles>."

If the proposer cannot say what would change and how we'd know, that is the
first finding. Help them sharpen it before spending anything.

### 2. Check against principles (desk check, minutes)

- Which principles does this ask touch? Does it violate any outright?
- A clear principle violation is a fast **reject** or **adapt** — no
  experiment needed. Record which principle decided it.
- If it exposes a gap or conflict in the principles, note that; it may be
  the principles that need to change, with this as evidence.

### 3. Check against goals (desk check, minutes)

- Which goal metric should move, by how much, measured how?
- What is the current baseline? If unknown, measuring the baseline is step
  one of the experiment.
- Which guardrails are at risk?

### 4. Design the cheapest falsifying check

Pick the lowest rung that can actually discriminate:

1. **Look it up** — docs, prior art, existing data, logs, analytics. Many
   asks die here, cheaply and correctly.
2. **Measure what exists** — run the benchmark/eval/query on the current
   system. Establishes the baseline and often the answer.
3. **Spike / prototype** — throwaway code in a branch or scratch dir that
   tests the riskiest assumption only. Timebox it; write the timebox down.
4. **Offline eval** — run the change against a fixed dataset/eval set and
   compare to baseline, including guardrail metrics.
5. **Shadow / canary** — run it for real on a slice, compare, roll back if
   guardrails move.
6. **Full build** — only after a cheaper rung has failed to kill it.

State in advance: what result would make you adopt, adapt, or reject.
Deciding the threshold after seeing the numbers is how confirmation bias
gets in.

### 5. Run it and record evidence

- Record the method exactly (command, dataset, commit, date) so anyone can
  reproduce the number.
- For an experiment, report guardrail metrics alongside the target metric.
- A broken guardrail rules out adoption. If a decisive measurement is
  missing, report the gap and the next check. Keep the result provisional
  until the evidence supports a verdict.
- Separate observation from interpretation: "p95 went 210ms → 160ms on the
  fixture corpus" is observation; "users will feel it's faster" is a claim
  that needs its own check.

### 6. Verdict

End a completed decision with exactly one verdict. The note's `**Verdict:**`
line holds that one word and nothing that names a second verdict: "reject
this, but adapt it to…" is an **adapt**.

- **Adopt** — evidence supports it; state the expected metric movement and
  how it will be verified after shipping.
- **Adapt** — the idea survives in modified form; state the modification and
  what evidence forced it.
- **Reject** — evidence or principles kill it; state the killing fact so the
  idea doesn't return next quarter without new evidence.
- **Ask** — the remaining unknown is a genuine human judgment call (taste,
  strategy, risk appetite), not a fact an agent can measure. Present the
  evidence and the specific question. Never use "ask" to dodge a measurable
  question.

### 7. Write it down

Save a short research note (use `templates/research-note.md`, or
`scripts/elemental.py research new "title" <project dir>` for one prefilled
with the project's principles and goals) where the project keeps them:
its existing `research/` or `docs/research/` directory, or `docs/research/`
if it has neither. Cite every principle and goal the verdict answers to by
ID (`P2`, `G1`), using IDs that existed before the task started. Keep the
reason alongside the decision so a future agent can tell what would change it.

If the research shows a principle or goal is wrong, propose the amendment
with the evidence attached. Do not edit those files unilaterally.

## Anti-patterns

- **Research as advocacy:** gathering only supporting evidence for a decision
  already made. If the verdict was fixed in advance, skip the theater.
- **Benchmarking the wrong thing:** a beautiful measurement of a metric no
  goal cares about.
- **Prototype that becomes production:** the spike was timeboxed and
  throwaway; if it wins, rebuild it properly under the principles.
- **No baseline, big claims:** "40% faster" than what, measured how?
- **Verdict without a note:** see step 7. Unrecorded research is a rumor.

## The checker

`install.sh` puts a copy of the checker next to this file, at
`scripts/elemental.py`. Run it with the project directory as the argument:

```bash
python3 <this skill's directory>/scripts/elemental.py check <project dir>
```

It exits non-zero on structural errors. If the file is missing (the skill
was copied by hand), say so in your reply and carry on; do not claim the
check passed.

## Checklist for a completed research decision

- [ ] Ask restated as a falsifiable claim (metric, amount, guardrail, principles)
- [ ] Principles desk-check done; violations named
- [ ] Goals desk-check done; baseline known or measuring it is step one
- [ ] Cheapest falsifying check chosen; adopt/reject thresholds set in advance
- [ ] Evidence includes the deciding rule or reproducible results with guardrails
- [ ] Exactly one verdict: adopt / adapt / reject / ask
- [ ] Research note written, citing P<n>/G<n> IDs
- [ ] Ran `scripts/elemental.py check`; no errors (or said the checker is missing)

## Required output

Lead with the verdict and link the evidence. “**Reject.** P2 forbids server
access to contents. Profiling attributes only 2.2 of 8 seconds to thumbnails.”
For an incomplete evaluation, say what is still unknown.
