# When should a second agent review a decision?

- **Date:** 2026-12-30
- **Verdict:** adapt

Keep a second opinion for a hard-to-reverse choice or evidence that could
change acceptance. A routine fix gets its regression check. Reuse a review
that already answers the question.

## Evidence

In the photo backup example, a synthetic test reported 99.95% successful
restores and a 9 s median against a 5 s limit. The original strict checker
accepted the note marked adopt, just as it accepted a 4 s median. It can
validate structure, but the implementer needs the actual limit to judge
the result. A clear breach already decides the case. A second opinion
helps when two measurements disagree about the breach.

P1 and P4 keep coordination inside the existing skills with no runtime
dependency. Following P2, the read-only brief selects existing decisions
by ID. In the original checker a valid ID could hide an unknown one embedded
in Chinese text. The regression is covered by `python3 scripts/test_elemental.py`.

For G3, `python3 tools/elemental.py audit .` counted three skills and
412 lines at `0f5c49a`, then three skills and 457 lines after the change.
These checks establish scope and document behavior. The effect on actual
review time and decision quality remains unmeasured.
