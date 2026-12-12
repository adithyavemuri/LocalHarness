"""Project setup contracts: working connections, preserved rules and real opt-outs."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import local_skills
from local_skills import connections, graphify_runtime
from local_skills.__main__ import main


class AgentSetupTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="agent project ")
        self.addCleanup(directory.cleanup)
        self.workspace = Path(directory.name)

    def run_cli(self, *arguments):
        with patch.object(sys, "argv", ["local_skills", "--workspace", str(self.workspace), *arguments]), \
             contextlib.redirect_stdout(io.StringIO()) as output, contextlib.redirect_stderr(io.StringIO()):
            main()
        return output.getvalue()

    def test_claude_default_setup_prepares_tools_for_this_workspace(self):
        with patch.object(graphify_runtime, "ensure") as ensure, \
             patch.object(graphify_runtime, "build") as build:
            self.run_cli("--client", "claude")
        ensure.assert_called_once_with(dry_run=False)
        build.assert_called_once_with(self.workspace, dry_run=False)
        config = json.loads((self.workspace / ".mcp.json").read_text())["mcpServers"]
        self.assertEqual(set(config), {"graphify", "context7"})
        self.assertEqual(config["graphify"]["args"], ["--graph", str(graphify_runtime.graph_path(self.workspace))])
        self.assertEqual(config["graphify"]["env"], {"GRAPHIFY_BACKEND": "none"})
        self.assertEqual(config["context7"]["type"], "http")
        self.assertIn("@.localharness/skills.md", (self.workspace / "CLAUDE.md").read_text())
        self.assertNotIn("enableAllProjectMcpServers", json.dumps(config))

    def test_dry_run_never_installs_runtime_builds_graph_or_writes_files(self):
        with patch.object(subprocess, "run") as run, patch("venv.EnvBuilder.create") as create:
            self.run_cli("--client", "claude", "--dry-run")
        run.assert_not_called()
        create.assert_not_called()
        self.assertEqual(list(self.workspace.iterdir()), [])

    def test_offline_default_client_never_bootstraps_tools_or_opencode(self):
        with patch.object(graphify_runtime, "ensure") as graphify, patch("opencode_client.ensure") as opencode:
            self.run_cli("--offline")
        graphify.assert_not_called()
        opencode.assert_not_called()
        self.assertFalse((self.workspace / "opencode.json").exists())
        self.assertFalse(graphify_runtime.graph_path(self.workspace).exists())

    def test_json_merge_keeps_other_servers_settings_and_private_headers(self):
        settings = {"custom": True, "mcpServers": {"other": {"command": "user-tool"},
                    "context7": {"type": "http", "url": connections.REMOTE_URLS["context7"],
                                 "headers": {"Authorization": "private-test-placeholder"}}}}
        (self.workspace / ".mcp.json").write_text(json.dumps(settings))
        local_skills.install(self.workspace, client="claude", tools=["graphify", "context7"])
        result = json.loads((self.workspace / ".mcp.json").read_text())
        self.assertTrue(result["custom"])
        self.assertEqual(result["mcpServers"]["other"], settings["mcpServers"]["other"])
        self.assertEqual(result["mcpServers"]["context7"], settings["mcpServers"]["context7"])

    def test_conflicting_server_fails_before_downloads_or_other_writes(self):
        (self.workspace / ".mcp.json").write_text('{"mcpServers":{"context7":{"url":"https://user.example"}}}')
        with patch.object(graphify_runtime, "ensure") as ensure, self.assertRaises(SystemExit) as stopped:
            self.run_cli("--client", "claude")
        self.assertEqual(stopped.exception.code, 1)
        ensure.assert_not_called()
        self.assertFalse((self.workspace / ".claude").exists())

    def test_update_backs_up_changed_bundled_files_and_preserves_instruction_text(self):
        local_skills.install(self.workspace, client="claude", skills=["karpathy-guidelines"])
        skill = self.workspace / ".claude/skills/karpathy-guidelines/SKILL.md"
        skill.write_text("User's edited older skill\n")
        instructions = self.workspace / "CLAUDE.md"
        instructions.write_text("User policy stays first.\n" + instructions.read_text())
        with self.assertRaisesRegex(ValueError, "Existing file differs"):
            local_skills.install(self.workspace, client="claude", skills=["karpathy-guidelines"])
        local_skills.install(self.workspace, client="claude", skills=["karpathy-guidelines"], update=True)
        self.assertEqual(skill.read_text(), local_skills.read_skill("karpathy-guidelines"))
        backups = list((self.workspace / ".localharness/backups").rglob("SKILL.md"))
        self.assertEqual([p.read_text() for p in backups], ["User's edited older skill\n"])
        self.assertTrue(instructions.read_text().startswith("User policy stays first.\n"))
        self.assertEqual(instructions.read_text().count("<!-- LocalHarness -->"), 1)

    def test_opt_out_removes_previous_skill_and_core_server_but_keeps_other_tools(self):
        local_skills.install(self.workspace, client="claude", tools=["graphify", "context7", "linear"])
        local_skills.install(self.workspace, client="claude", tools=["context7"], exclude_skills=["graphify"])
        self.assertFalse((self.workspace / ".claude/skills/graphify").exists())
        self.assertTrue((self.workspace / ".claude/skills/context7/SKILL.md").is_file())
        servers = json.loads((self.workspace / ".mcp.json").read_text())["mcpServers"]
        self.assertEqual(set(servers), {"context7", "linear"})
        self.assertTrue(list((self.workspace / ".localharness/backups").rglob("graphify/SKILL.md")))
        self.assertEqual(local_skills.install(self.workspace, client="claude", tools=["context7"],
                                             exclude_skills=["graphify"]), [])

    def test_opt_out_of_modified_skill_requires_backup_and_never_follows_symlinks(self):
        local_skills.install(self.workspace, client="generic", skills=["graphify", "context7"])
        skill = self.workspace / ".agents/skills/graphify/SKILL.md"
        skill.write_text("Edited skill\n")
        with self.assertRaisesRegex(ValueError, "Existing file differs"):
            local_skills.install(self.workspace, client="generic", exclude_skills=["graphify"])
        self.assertEqual(skill.read_text(), "Edited skill\n")
        skill.unlink()
        skill.symlink_to(self.workspace / "README.md")
        with self.assertRaisesRegex(ValueError, "symlink"):
            local_skills.install(self.workspace, client="generic", exclude_skills=["graphify"], update=True)

    def test_excluded_core_skills_never_trigger_runtime_setup_or_registration(self):
        with patch.object(graphify_runtime, "ensure") as ensure:
            self.run_cli("--client", "claude", "--exclude-skills", "graphify", "context7")
        ensure.assert_not_called()
        self.assertFalse((self.workspace / ".mcp.json").exists())
        self.assertFalse((self.workspace / ".claude/skills/graphify").exists())

    def test_opt_out_is_remembered_and_allowlist_can_reenable_a_skill(self):
        with patch.object(graphify_runtime, "ensure") as ensure, patch.object(graphify_runtime, "build"):
            self.run_cli("--client", "claude", "--exclude-skills", "graphify")
            self.run_cli("--client", "claude")
            ensure.assert_not_called()
            self.assertFalse((self.workspace / ".claude/skills/graphify").exists())
            self.run_cli("--client", "claude", "--skills", "graphify")
            ensure.assert_called_once_with(dry_run=False)
        self.assertTrue((self.workspace / ".claude/skills/graphify/SKILL.md").is_file())
        self.assertTrue((self.workspace / ".claude/skills/context7/SKILL.md").is_file())

    def test_graph_destination_conflict_fails_before_downloads(self):
        graph = graphify_runtime.graph_path(self.workspace)
        graph.parent.parent.mkdir()
        graph.parent.write_text("User file blocks the graph directory\n")
        with patch.object(graphify_runtime, "ensure") as ensure, self.assertRaises(SystemExit):
            self.run_cli("--client", "claude")
        ensure.assert_not_called()
        self.assertFalse((self.workspace / ".claude").exists())

    def test_managed_opencode_does_not_restore_opted_out_core_tools(self):
        import opencode_client
        local_skills.install(self.workspace, client="opencode", exclude_skills=["graphify", "context7"])
        with patch.object(opencode_client.shutil, "which", return_value="/tools/graphify-mcp"):
            graph = self.workspace / "graphify-out/graph.json"
            graph.parent.mkdir()
            graph.write_text("{}")
            config = opencode_client.configuration(self.workspace, "phi4-mini", "http://localhost:8080", {"phi4-mini": 8192})
        self.assertEqual(config["mcp"], {})

    def test_graph_build_clears_redirects_and_cloud_backend_settings(self):
        graph = graphify_runtime.graph_path(self.workspace)
        graph.parent.mkdir(parents=True)
        graph.write_text('{"nodes":[]}')
        with patch.dict("os.environ", {"GRAPHIFY_OUT": "/other/project", "GRAPHIFY_BACKEND": "gemini"}), \
             patch.object(subprocess, "run") as run, contextlib.redirect_stdout(io.StringIO()):
            graphify_runtime.build(self.workspace)
        kwargs = run.call_args.kwargs
        self.assertEqual(kwargs["cwd"], self.workspace)
        self.assertEqual(kwargs["env"]["GRAPHIFY_BACKEND"], "none")
        self.assertNotIn("GRAPHIFY_OUT", kwargs["env"])
        self.assertIn("--code-only", run.call_args.args[0])

    def test_new_skill_resources_keep_upstream_hashes_for_each_native_export(self):
        names = ["skill-creator", "untangle-codebase", "openworker-harness-builder"]
        for client in ("codex", "claude", "gemini"):
            with self.subTest(client=client):
                local_skills.install(self.workspace, client=client, skills=names)
                folder = self.workspace / (".claude/skills" if client == "claude" else ".agents/skills")
                for name in names:
                    manifest = json.loads((folder / name / "UPSTREAM.json").read_text())
                    for relative, spec in manifest["files"].items():
                        self.assertEqual(hashlib.sha256((folder / name / relative).read_bytes()).hexdigest(), spec["sha256"])

    def test_readme_introduction_lists_every_installable_skill_and_opt_out(self):
        readme = (Path(local_skills.__file__).resolve().parents[1] / "README.md").read_text()
        introduction = readme.split("## Optional local models")[0]
        for name in local_skills.skill_names():
            self.assertIn(f"`{name}`", introduction)
        self.assertIn("--exclude-skills", introduction)

    def test_prompt_export_carries_shared_policy_before_selected_skill(self):
        text = local_skills.instructions(["graphify"])
        self.assertIn("Project guidelines for agents and subagents", text)
        self.assertLess(text.index("Project guidelines for agents and subagents"), text.index("# Graphify with a local model"))


if __name__ == "__main__":
    unittest.main()
