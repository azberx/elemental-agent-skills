# Elemental Agent Skills

**Three skills for deciding what to build, testing the idea and checking the result.**

This fork of [Elemental Agent Skills](https://github.com/frankchu91/elemental-agent-skills)
adds lightweight coordination inspired by Paseo. One agent handles routine work.
Bring in another perspective at a consequential decision. The same three
skills work without Paseo.

<details>
<summary>中文速览 · 什么时候需要第二个 Agent？</summary>

日常修复由当前 Agent 完成并自测。只有方案存在关键疑问时，才先用成本最低的实验验证。
改动难以回退，就在动手前复核一次。验收数据相互矛盾，就在决定是否通过时复核。
同一个问题已经解决，后续步骤无需重复评审。项目原有的强制检查仍然有效。

例如优化照片备份时，先用下方命令取出隐私原则、备份目标和相关历史记录。
可以让 Gemini 定位瓶颈，Codex 负责实现。把耗电量与备份速度一起交给验收方，
避免只看速度就认定优化成功。

```bash
python3 tools/elemental.py brief examples/photo-backup-app P2 G2
```

</details>

| Skill | Question it answers | Artifact it maintains |
|---|---|---|
| [`/design-principles`](skills/design-principles/SKILL.md) | How do we decide when tradeoffs conflict? | `PRINCIPLES.md` |
| [`/project-goals`](skills/project-goals/SKILL.md) | How do we know it's working — overall and per subsystem? | `GOALS.md` |
| [`/empirical-research`](skills/empirical-research/SKILL.md) | Should we do this new thing? Prove it, cheaply. | `docs/research/*.md` verdicts |

## The loop

```
        ┌──────────────────┐
        │ design-principles │  durable rules that pick a side
        └────────┬─────────┘
                 │ constrains
        ┌────────▼─────────┐
        │  project-goals    │  metric + baseline + target + guardrail
        └────────┬─────────┘
                 │ judged by
        ┌────────▼──────────┐
        │ empirical-research │  cheapest check that could prove it wrong
        └────────┬──────────┘
                 │ verdict: adopt / adapt / reject / ask
                 └─────► evidence feeds back into principles & goals
```

- **Principles** stop the agent re-asking the same class of question forever.
  Each one is a decision rule ("when X conflicts with Y, choose X, because
  Z"), not a value statement. If it never rules anything out, it's decoration.
- **Goals** make "done" and "better" measurable — by the agent itself, at
  2 a.m., without a human eyeballing it. Every target carries a guardrail so
  the metric can't be gamed.
- **Empirical research** tests uncertain proposals against the first two.
  Start with the cheapest decisive check. Keep the reason for each decision
  so the next agent can tell what evidence would change it.

## When to involve another agent

| Situation | What to do | Extra review |
|---|---|---|
| Known, reversible fix | Make the change and run the relevant check, even across several files. | None by default |
| A claim could change the plan | Test it cheaply. Save the result in one research note. | Only if the decision still depends on disputed evidence |
| Independent parts | Give each writer separate files and the same acceptance criteria. Check the combined result. | Parallelism alone adds no review |
| Hard-to-reverse choice | Identify the specific failure a reviewer could catch before committing. | One focused review at that decision |

For example, a typo in a restore dialog needs a direct check. Changing
the backup format needs a compatibility decision before writing new files.
Ask once whether older clients can still restore them. If the evidence
settles that question, keep the regression test and skip repeat reviews.

**On Paseo**, the coordinating agent reads `list_profiles` before delegating.
One possible setup uses Gemini for Planning and Codex for Execution. Choose
Reviewer for a risky proposal **or** Verifier for conflicting results.
The host supplies model IDs, permissions and required checks. These skills
do not install a plugin, start agents or override host policies.

**For a handoff**, include the scope, file ownership and expected evidence
in the task message. This read-only command prints the selected rules and
goals in project order, plus paths to related research.

```bash
python3 tools/elemental.py brief examples/photo-backup-app P2 G2
```

> Investigate metadata sync only. Keep photo contents on-device (P2).
> Compare 24-hour backup coverage and daily battery drain against G2
> using the same cohort. Return the query and both readings.

You can paste the output into the task or link the existing spec. The
command fails on missing or duplicate definitions. A related note is a
lead to check against current conditions.

## Install

Clone and copy the skills into your agent's skills directory:

```bash
git clone https://github.com/azberx/elemental-agent-skills.git
cd elemental-agent-skills

# Claude Code
bash scripts/install.sh claude        # → ~/.claude/skills/

# Codex
bash scripts/install.sh codex         # → ~/.codex/skills/

# Generic agentskills.io layout
bash scripts/install.sh agents        # → ~/.agents/skills/

# Or into a single project
bash scripts/install.sh claude --project /path/to/your/project
```

The script also copies the checker into each skill, at
`scripts/elemental.py`, so the agent can run it from wherever the skill
lives.

Or just point your agent at this repo and say:

> Install the three skills from https://github.com/azberx/elemental-agent-skills by running its scripts/install.sh

## Getting started in a project

1. `/design-principles` — the agent reads your project, interviews you on
   tradeoffs (not values), and drafts 5–9 principles for your sign-off →
   `PRINCIPLES.md`.
2. `/project-goals` — define 3–5 project goals with baselines measured, not
   imagined, plus subsystem goals that trace up to them → `GOALS.md`.
3. `/empirical-research` — evaluate uncertain proposals against both files.
   Record each decision as adopt, adapt, reject or ask.

## Why this isn't just three Markdown files

Advice in prose gets skipped under context pressure. So each skill is built
the way working agent methodology actually gets used:

- **A checklist** for each artifact. Use it when producing that artifact.
- **A required output format.** Design-principles tasks must end by naming
  the principle that changed a decision. Project-goals tasks must report
  before/after numbers with the guardrail for measured changes. Each completed
  research decision has one verdict with recorded evidence. If decisive
  evidence is missing, identify the gap before declaring a result.
- **Citations that get checked.** Every principle and goal carries a
  stable ID (`P1`, `G2`). Research verdicts cite the IDs they answer to,
  and the checker rejects unknown IDs. Use the version history to verify
  that the cited rules existed when the decision was made.
- **A hard-check layer.** [`tools/elemental.py`](tools/elemental.py) is one
  standard-library-only Python file that enforces the structural rules
  prose can't:

```bash
python3 tools/elemental.py init ~/my-project        # scaffold PRINCIPLES.md + GOALS.md
python3 tools/elemental.py check ~/my-project       # missing guardrail? placeholder? stale baseline?
python3 tools/elemental.py research new "Add X" ~/my-project   # note prefilled from your principles + goals
python3 tools/elemental.py audit ~/my-project       # one-screen loop health
```

`check` exits non-zero on errors, so it drops into CI or a pre-commit hook:
a goal with no guardrail, or with `Guardrail: none`, turns the build red.
This repo runs it on itself in [CI](.github/workflows/ci.yml), against its
own [`docs/PRINCIPLES.md`](docs/PRINCIPLES.md) and
[`docs/GOALS.md`](docs/GOALS.md). The CLI is optional — the skills work
without it — but rules that *can* be checked by a script should be.

Keep the template field names in English and start each value on the same
line as its label. The values and research titles can use Unicode. Each note
needs one `**Verdict:**` line with a single choice. Use `check --strict` to
fail on warnings too, including future or stale baselines and notes with
only metadata. Review the evidence separately to confirm that the numbers
actually meet the guardrails.

## Worked example

[`examples/photo-backup-app/`](examples/photo-backup-app/) shows the full
loop on a fictional project: its `PRINCIPLES.md`, its `GOALS.md`, and a
research note that rejects a plausible feature on principle grounds *and*
shows the measurement that redirected the work to the real bottleneck.
Run `python3 tools/elemental.py check examples/photo-backup-app --as-of 2026-02-01`
and `python3 scripts/test_elemental.py` to verify. The example is a snapshot
from early 2026; `--as-of` judges its baselines as of that date, and without
it `check` will tell you, correctly, that they are overdue for re-measuring.

## Design choices

- **Plain Markdown, no dependencies.** Skills are `SKILL.md` files with
  frontmatter, compatible with Claude Code, Codex, and other
  [agentskills.io](https://agentskills.io)-style loaders.
- **Artifacts over prompts.** The skills maintain files in *your* repo
  (`PRINCIPLES.md`, `GOALS.md`, research notes). The knowledge survives
  sessions, agents, and model swaps.
- **Autonomy with a hard edge.** Agents may propose principle/goal changes
  with evidence; humans approve them. That one gate is what makes the rest
  safe to automate.

## Inspiration

[@poteto](https://x.com/poteto) described using exactly these three skills
in a new project — durable principles for decisions, goals for measuring
success, empirical research for checking new asks against both — and
predicted that in 2027 these three elemental skills may be all an agent
needs to work autonomously. This repo is an original, open implementation of
that idea: the skills, the templates, and a worked example. The
checklist + required-output + hard-check structure follows the lesson of
her [pstack](https://github.com/cursor/plugins/tree/main/pstack):
methodology works when it produces checkable outputs, not when it is advice
the agent may recall.

To be explicit about the relationship: pstack is poteto's full stack
(dozens of skills and playbooks); this repo is not a fork, port, or
replacement of it, and contains none of its code. It implements only the
three elemental skills from her post, as a minimal core you can drop into
Claude Code or Codex. If you want the full methodology, use pstack; if you
want the smallest loop that still checks itself, start here. Not affiliated
with poteto.

## License

MIT — see [LICENSE](LICENSE).
