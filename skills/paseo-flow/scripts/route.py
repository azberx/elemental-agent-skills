#!/usr/bin/env python3
"""Read only the caller's Paseo identity and estimate the gain from two lanes."""
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unicodedata

WRITER = ("codex", "gpt-6.3-astra", "ultra")


def identity():
    caller = os.environ.get("PASEO_AGENT_ID")
    cli = shutil.which("paseo") or "/Applications/Paseo.app/Contents/Resources/bin/paseo"
    if not caller or caller.startswith("-") or not Path(cli).is_file():
        return None
    try:
        proc = subprocess.run([cli, "agent", "inspect", caller, "--json"],
                              capture_output=True, text=True, timeout=8, check=True)
        row = json.loads(proc.stdout)
        if (not isinstance(row, dict) or row.get("Id") != caller or row.get("Archived")
                or row.get("Status") != "running"):
            return None
        return row
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def names(values):
    if not isinstance(values, list):
        raise ValueError
    result = set()
    for value in values:
        name = unicodedata.normalize("NFC", value.strip().replace("\\", "/")).casefold()
        if name.startswith("./"):
            name = name[2:]
        if (not name or name.startswith("~") or any(c in name for c in "*?[]") or
                any(part in ("", ".", "..") for part in name.split("/"))):
            raise ValueError
        result.add(name)
    return result


def seconds(value):
    if type(value) not in (float, int) or not math.isfinite(value) or value < 0:
        raise ValueError
    return value


def decide(pair):
    """Admit one helper only if a useful independent second lane exists."""
    if pair is None:
        return "solo"
    try:
        if pair["busy"] is not False:
            return "reuse"
        if pair["independent"] is not True or pair["contracts_fixed"] is not True:
            return "sequence"
        a, b = pair["lanes"]
        left, right = names(a["writes"]), names(b["writes"])
        if any(x == y or x.startswith(y + "/") or y.startswith(x + "/")
               for x in left for y in right):
            return "shared-path"
        if names(a["resources"]) & names(b["resources"]):
            return "shared-resource"
        t1, t2 = seconds(a["seconds"]), seconds(b["seconds"])
        saved = min(t1, t2) - max(30, seconds(pair["overhead"]))
        threshold, fraction = (150, .30) if left and right else (60, .25)
        if min(t1, t2) < threshold or saved < fraction * (t1 + t2):
            return "low-gain"
        return "parallel"
    except (KeyError, TypeError, AttributeError, ValueError, OverflowError):
        return "insufficient-data"


def route(row, pair=None):
    if row is None:
        return {"session": "unverified", "writer": False, "split": "solo"}
    model = tuple(row.get(k) for k in ("Provider", "Model", "Thinking"))
    return {"session": row["Id"], "provider": model[0], "model": model[1],
            "effort": model[2], "writer": model == WRITER,
            "required": {"provider": "/".join(WRITER[:2]), "thinkingOptionId": WRITER[2]},
            "split": "no-recursion" if row.get("ParentAgentId") else decide(pair)}


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--pair"]):
        raise SystemExit("Usage: route.py [--pair < pair.json]")
    try:
        pair = json.load(sys.stdin) if sys.argv[1:] else None
    except ValueError:
        raise SystemExit("Invalid estimate. Keep the task solo.")
    print(json.dumps(route(identity(), pair)))
