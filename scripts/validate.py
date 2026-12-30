#!/usr/bin/env python3
"""Validate skill frontmatter: every skills/*/SKILL.md needs name + description,
and the name must match its directory. No dependencies."""
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent
errors = []

skills = sorted(root.glob("skills/*/SKILL.md"))
expected = {"design-principles", "project-goals", "empirical-research", "paseo-flow"}
actual = {path.parent.name for path in skills}
if actual != expected:
    errors.append(f"Expected {sorted(expected)}, found {sorted(actual)}")

for skill_md in skills:
    text = skill_md.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        errors.append(f"{skill_md}: missing YAML frontmatter")
        continue
    front = match.group(1)
    name = re.search(r"^name:\s*(\S+)\s*$", front, re.MULTILINE)
    desc = re.search(r"^description:\s*(.+)$", front, re.MULTILINE)
    if not name:
        errors.append(f"{skill_md}: missing name")
    elif name.group(1) != skill_md.parent.name:
        errors.append(
            f"{skill_md}: name '{name.group(1)}' != directory '{skill_md.parent.name}'"
        )
    if not desc or len(desc.group(1).strip()) < 40:
        errors.append(f"{skill_md}: description missing or too short")
    if len(text) < 1000:
        errors.append(f"{skill_md}: suspiciously short ({len(text)} chars)")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print("All skills valid.")
