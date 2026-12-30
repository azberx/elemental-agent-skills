"""Offline tests for the manual skill. Never open an agent or edit real settings."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
FLOW = ROOT / "skills/paseo-flow"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(FLOW / "scripts"))
import route
import install


def lane(t=180, paths=(), locks=()):
    return {"seconds": t, "writes": list(paths), "resources": list(locks)}


def pair(first=None, second=None, **overrides):
    return dict({"lanes": [first or lane(), second or lane()], "overhead": 45,
                 "independent": True, "contracts_fixed": True, "busy": False}, **overrides)


class Routing(unittest.TestCase):
    current = dict(Id="a", Provider="codex", Model="gpt-6.3-astra", Thinking="ultra")

    def test_offline(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(subprocess, "run") as run:
            self.assertIsNone(route.identity())
            run.assert_not_called()
        self.assertEqual(route.route(None, pair())["split"], "solo")

    def test_inspect_caller_only(self):
        import json
        with patch.dict(os.environ, PASEO_AGENT_ID="a"), patch.object(route.shutil, "which", return_value=sys.executable), patch.object(subprocess, "run") as run:
            for changes in ({"Id":"different"}, {"Archived":True}, {"Status":"idle"}):
                run.return_value.stdout = json.dumps(dict(dict(self.current, Status="running"), **changes))
                self.assertIsNone(route.identity())
            run.reset_mock()
            run.return_value.stdout = json.dumps(dict(self.current, Status="running"))
            self.assertTrue(route.route(route.identity())["writer"])
            self.assertEqual(run.call_count, 1)
            self.assertEqual(run.call_args.args[0][1:], ["agent", "inspect", "a", "--json"])

    def test_wrong_pin(self):
        for changes in ({"Thinking":"xhigh"}, {"Thinking":None}, {"Model":"gpt-6.2-astra"},
                        {"Provider":"other"}, {"Model":None}):
            self.assertFalse(route.route(dict(self.current, **changes))["writer"])

    def test_no_recursion_or_duplicate_worker(self):
        row = dict(self.current, ParentAgentId="parent")
        self.assertEqual(route.route(row, pair())["split"], "no-recursion")
        self.assertEqual(route.decide(pair(busy=True)), "reuse")

    def test_short_and_unbalanced(self):
        self.assertEqual(route.decide(None), "solo")
        for case in (pair(lane(30),lane(30)), pair(lane(70),lane(600)),
                     pair(overhead=160), pair(lane(120,["a"]),lane(120,["b"]))):
            self.assertEqual(route.decide(case), "low-gain")

    def test_concurrent_reads_and_independent_writes(self):
        for case in (pair(), pair(lane(paths=["a"])),
                     pair(lane(paths=["a"]), lane(paths=["b"]))):
            self.assertEqual(route.decide(case), "parallel")

    def test_dependencies(self):
        for case in (pair(independent=False), pair(contracts_fixed=False)):
            self.assertEqual(route.decide(case), "sequence")
        for name in ("port:3000", "simulator", "cache", "lockfile"):
            self.assertEqual(route.decide(pair(lane(locks=[name]),lane(locks=[name]))), "shared-resource")
        for name in ("src", "SRC/a", "./src", "src\\a"):
            self.assertEqual(route.decide(pair(lane(paths=["src"]),lane(paths=[name]))), "shared-path")

    def test_unknown_means_solo(self):
        for case in ({}, pair(lane(paths=["a/../b"])), pair(lane(paths=["*"])),
                     pair(lane(float("nan"))), pair(overhead=-1)):
            self.assertEqual(route.decide(case), "insufficient-data")


class Deployment(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.base = self.home / ".agents"
        self.flow = self.base / "skills/paseo-flow"

    def run_installer(self, *flags):
        subprocess.run(["bash", str(ROOT/"scripts/install.sh"), "agents", *flags],
                       env=dict(os.environ, HOME=str(self.home)), check=True, capture_output=True)

    def test_manual_install_and_rollback(self):
        self.run_installer("--flow-only")
        self.assertEqual(list(self.home.iterdir()), [self.base])
        self.assertEqual(list(self.flow.parent.iterdir()), [self.flow])
        self.assertIn("allow_implicit_invocation: false", (self.flow/"agents/openai.yaml").read_text())
        self.assertEqual((self.flow/"scripts/route.py").read_bytes(), (FLOW/"scripts/route.py").read_bytes())
        old = self.flow/"SKILL.md"
        previous = old.read_bytes() + b"\nprior revision\n"
        old.write_bytes(previous)
        self.run_installer("--flow-only")
        self.assertEqual(old.read_bytes(), (FLOW/"SKILL.md").read_bytes())
        self.run_installer("--flow-only", "--rollback")
        self.assertEqual(old.read_bytes(), previous)

    def test_core_has_no_flow(self):
        self.run_installer("--core-only")
        self.assertEqual({p.name for p in self.flow.parent.iterdir()},set(install.CORE))
        self.run_installer()
        self.assertEqual(len(list(self.flow.parent.iterdir())),4)

    def test_failure_restores_the_whole_batch(self):
        self.run_installer()
        keep = self.base / "skills/design-principles/local.txt"
        keep.write_text("previous")
        original = Path.rename
        def fail_once(source, target):
            if source.name == "paseo-flow" and source.parent.name.startswith("tmp") and target == self.flow:
                raise OSError("simulated filesystem failure")
            return original(source, target)
        with patch.object(Path,"rename",fail_once), self.assertRaises(OSError):
            install.install(self.base,(*install.CORE,install.FLOW))
        self.assertEqual(keep.read_text(),"previous")
        self.assertTrue((self.flow/"SKILL.md").exists())

    def test_foreign_target_is_preserved(self):
        self.flow.mkdir(parents=True)
        (self.flow/"note").write_text("keep")
        with self.assertRaises(ValueError):
            install.install(self.base, (install.FLOW,))
        self.assertEqual((self.flow/"note").read_text(),"keep")


if __name__ == "__main__":
    unittest.main()
