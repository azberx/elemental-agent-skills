"""Install local copies on demand and retain the preceding version for rollback."""
import argparse
from pathlib import Path
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CORE = ("design-principles", "project-goals", "empirical-research")
FLOW = "paseo-flow"


def stage_skill(name, destination, previous, rollback):
    source = previous if rollback else ROOT / "skills" / name
    if not source.is_dir() or source.is_symlink() or any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError(f"Missing or linked skill source: {source}")
    shutil.copytree(source, destination, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    if f"name: {name}" not in (destination / "SKILL.md").read_text(encoding="utf-8").splitlines():
        raise ValueError(f"Wrong skill name in {source}")
    if name == FLOW:
        policy = (destination / "agents/openai.yaml").read_text(encoding="utf-8")
        if "  allow_implicit_invocation: false" not in policy.splitlines():
            raise ValueError("Paseo Flow requires explicit activation")
        script = destination / "scripts/route.py"
    else:
        script = destination / "scripts/elemental.py"
        if not rollback:
            script.parent.mkdir(exist_ok=True)
            shutil.copyfile(ROOT / "tools/elemental.py", script)
    compile(script.read_bytes(), str(script), "exec")


def install(base, names, rollback=False):
    skills = base / "skills"
    backup = base / ".elemental-previous"
    for folder in (skills, backup):
        if folder.is_symlink():
            raise ValueError(f"Refusing to modify a linked directory: {folder}")
        folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base) as temp:
        stage = Path(temp)
        for name in names:
            for path in (skills / name, backup / name):
                if path.is_symlink() or (path.exists() and not (path / "SKILL.md").is_file()):
                    raise ValueError(f"Refusing to replace {path}")
            stage_skill(name, stage / name, backup / name, rollback)

        # All inputs are ready. Reverse completed renames if a later one fails.
        changes = []
        try:
            for name in names:
                live, old = skills / name, backup / name
                for src, dst in ((old, stage / ("older-" + name)),
                                 (live, old), (stage / name, live)):
                    if src.exists():
                        src.rename(dst)
                        changes.append((dst, src))
        except BaseException:
            for src, dst in reversed(changes):
                src.rename(dst)
            raise
    print(f"{'Restored' if rollback else 'Installed'} {', '.join(names)} in {skills}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("target", choices=("agents", "codex", "claude"))
    parser.add_argument("--project", help="Existing project directory (default is your home)")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--flow-only", action="store_true", help="Only the manual Paseo skill")
    group.add_argument("--core-only", action="store_true", help="Only the three standalone skills")
    parser.add_argument("--rollback", action="store_true", help="Restore the previous selected copies")
    if sys.argv[1:2] == ["--project"]:
        parser.error("Specify the install target first")
    args = parser.parse_args()
    if args.project is not None and (not args.project or not Path(args.project).is_dir()):
        parser.error("--project needs an existing directory")
    base = Path(args.project) if args.project else Path.home()
    names = (FLOW,) if args.flow_only else CORE if args.core_only else (*CORE, FLOW)
    install(base / ("." + args.target), names, args.rollback)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, SyntaxError) as exc:
        raise SystemExit(str(exc))
