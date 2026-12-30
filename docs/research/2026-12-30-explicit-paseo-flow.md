# Should orchestration run on every Paseo session?

- **Date:** 2026-12-30
- **Verdict:** adapt

The owner wants to decide per task. Under P1, a separate command keeps
model choices out of the three portable skills. The earlier research skill
included delegation instructions even for users who only wanted to
evaluate an idea. The fourth skill now owns those instructions.

For G3, the four skills total 523 lines as measured with
`python3 tools/elemental.py audit .`. The optional helper uses the Python
standard library and the existing Paseo CLI. It does not fetch model lists.

For G2, a loopback-only Codex CLI 0.180.0 test used the same small repair
request twice, once with the explicit skill name. Only the explicit
request included the workflow body in the outgoing input. The local test
endpoint stopped both requests before inference. This tests selection,
leaving agent compliance and real speed gains unmeasured.

Run `python3 scripts/test_flow.py` for offline tests covering the writer
pin, conflicting assignments, short tasks and reversible installation.
