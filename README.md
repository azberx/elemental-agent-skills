# Elemental Agent Skills

**Three everyday skills and one explicit Paseo command.** This fork of
[Elemental Agent Skills](https://github.com/frankchu91/elemental-agent-skills)
keeps the original research workflow independent of the model and host.

## 中文速览

在 Paseo 里用 Codex 时，点名 `$paseo-flow` 才启动本次编排。日常对话、小改和普通研究
都不自动触发。下一项任务想继续用，再点一次。无需安装插件、修改项目指令或开启额外的后台服务。

```text
$paseo-flow 修复导入时的重复记录，补一条回归测试。
$paseo-flow 分析启动耗时，同时评估缓存方案。只有能节省时间才并发。
```

在这个模式下，分析可以使用任意合适的模型。写代码固定使用 Codex 的
`gpt-6.3-astra` 和 `ultra` 推理档。身份不符时复用合适的编码会话或按需交接。
无法使用指定模型时说明原因，保留能继续做的只读分析。没有 Paseo 时照常使用前三项。

| Skill | Question it answers | Artifact it maintains |
|---|---|---|
| [`/design-principles`](skills/design-principles/SKILL.md) | How do we decide when tradeoffs conflict? | `PRINCIPLES.md` |
| [`/project-goals`](skills/project-goals/SKILL.md) | How do we know it's working — overall and per subsystem? | `GOALS.md` |
| [`/empirical-research`](skills/empirical-research/SKILL.md) | Should we do this new thing? Prove it, cheaply. | `docs/research/*.md` verdicts |
| [`$paseo-flow`](skills/paseo-flow/SKILL.md) | Who writes code for this task, and is a helper worthwhile? | One task only, no persistent policy |

## The research loop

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

## Manual Paseo coordination

Only an explicit `$paseo-flow` request activates this skill in Codex. Its
[invocation policy](skills/paseo-flow/agents/openai.yaml) disables implicit
activation. Other clients may interpret skill metadata differently. The
skill also checks for an explicit request and a live Paseo session.

A matching writer handles small changes directly. If the caller is a
different model, use one verified writer for the coding portion. The
[helper](skills/paseo-flow/scripts/route.py) inspects the current session.
It never ranks models, creates agents, edits files or enforces a sandbox.
The instructions guide the coordinator. Ultra can delegate internally,
so account for existing helpers before adding another one.

| Work | Default |
|---|---|
| Single task, unknown cost, overlapping writes, unsettled contract or shared resources | Stay serial |
| Two independent reads, or a read alongside a write | Consider one helper if each task needs at least 60 seconds and estimated savings reach 25% |
| Two independent writers | Require at least 150 seconds each and 30% estimated savings |
| Review | Only on request, at a hard-to-reverse decision or when evidence conflicts |

Estimated savings are the shorter task's duration minus startup, context and
integration overhead (at least 30 seconds), divided by serial time. These
thresholds are initial estimates. Compare actual elapsed time, token use,
first-pass integration and rework before tuning them. Keep required checks.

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

## Install and update

Use a local clone and Python 3.9+. Choose one install command per machine.
Use `agents` for the user-level `~/.agents/skills` directory across projects.
The other targets are `codex` and `claude`.

```bash
git clone https://github.com/azberx/elemental-agent-skills.git
cd elemental-agent-skills

# All four
bash scripts/install.sh agents

# Or add just the explicit command to an existing setup
bash scripts/install.sh agents --flow-only

# Or install only the three ordinary skills in a single project
bash scripts/install.sh agents --core-only --project /path/to/project
```

Update with `git pull --ff-only` and repeat the original install command.
Append `--rollback` to restore the previous copies for the same selection.
If only the original three have previous copies, use `--core-only --rollback`.
The installer stages files before switching, retains one previous version
beside the skills directory and leaves other skills alone. Only install
into directories you manage. No automatic updates or project-wide rules.
Start a fresh session to discover changes.

## Getting started in a project

1. `/design-principles` — the agent reads your project, interviews you on
   tradeoffs (not values), and drafts 5–9 principles for your sign-off →
   `PRINCIPLES.md`.
2. `/project-goals` — define 3–5 project goals with baselines measured, not
   imagined, plus subsystem goals that trace up to them → `GOALS.md`.
3. `/empirical-research` — evaluate uncertain proposals against both files.
   Record each decision as adopt, adapt, reject or ask.

## How the research checks work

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
replacement of it, and contains none of its code. The three original skills remain the core. This fork adds a separate
manual Paseo workflow. If you want the full methodology, use pstack; if you
want the smallest loop that still checks itself, start here. Not affiliated
with poteto.

## License

MIT — see [LICENSE](LICENSE).
