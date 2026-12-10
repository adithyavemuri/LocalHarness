"""Offline exports and explicit RTK execution; no service credentials required."""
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
from local_skills import connections, rtk
from local_skills.__main__ import main
import run_server


class UniversalSkillsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.workspace = Path(temporary.name)

    def test_native_client_exports_keep_supporting_files_and_are_repeatable(self):
        for client in ("codex", "claude", "gemini"):
            with self.subTest(client=client):
                local_skills.install(self.workspace, client=client,
                                     skills=["shared-context", "ian-xiaohei-illustrations"])
                folder = self.workspace / (".claude/skills" if client == "claude" else ".agents/skills")
                self.assertTrue((folder / "shared-context/references/handover.md").is_file())
                self.assertTrue((folder / "ian-xiaohei-illustrations/LICENSE.txt").is_file())
                self.assertFalse((folder / "rtk").exists())
                self.assertEqual(local_skills.install(self.workspace, client=client,
                                                     skills=["shared-context", "ian-xiaohei-illustrations"]), [])
        self.assertFalse((self.workspace / "runtime").exists())
        self.assertFalse((self.workspace / ".opencode").exists())

    def test_mcp_exports_use_native_transports_without_approval_bypass(self):
        for client in local_skills.CLIENTS:
            with self.subTest(client=client):
                path, content = connections.configuration(client, ["linear", "playwright"])
                if client == "codex":
                    text = content.decode()
                    self.assertEqual(path, Path(".codex/config.toml"))
                    self.assertIn('[mcp_servers.linear]\nurl = "https://mcp.linear.app/mcp"', text)
                    self.assertIn('args = ["--yes", "@playwright/mcp@0.0.86"]', text)
                else:
                    config = json.loads(content)
                    servers = config["mcp" if client == "opencode" else "mcpServers"]
                    self.assertEqual(set(servers), {"linear", "playwright"})
                    url = "httpUrl" if client == "gemini" else "url"
                    self.assertEqual(servers["linear"][url], "https://mcp.linear.app/mcp")
                    self.assertNotIn("trust", servers["linear"])
                    self.assertNotIn("autoApprove", servers["linear"])
                    if client == "opencode":
                        self.assertEqual(servers["playwright"]["command"],
                                         ["npx", "--yes", connections.PLAYWRIGHT_PACKAGE])
                    else:
                        self.assertEqual(servers["playwright"]["command"], "npx")
                    if client in ("claude", "cline"):
                        self.assertEqual(servers["linear"]["type"],
                                         "http" if client == "claude" else "streamableHttp")

    def test_existing_native_settings_conflict_prevents_the_entire_install(self):
        for client, relative in (("codex", ".codex/config.toml"), ("claude", ".mcp.json"),
                                 ("gemini", ".gemini/settings.json"), ("opencode", "opencode.json")):
            with self.subTest(client=client), tempfile.TemporaryDirectory() as directory:
                workspace = Path(directory)
                destination = workspace / relative
                destination.parent.mkdir(exist_ok=True)
                destination.write_text("Existing settings\n")
                with self.assertRaisesRegex(ValueError, "Existing file differs"):
                    local_skills.install(workspace, client=client, tools=["linear"])
                self.assertEqual(destination.read_text(), "Existing settings\n")
                self.assertFalse((workspace / ".localharness").exists())
                self.assertFalse((workspace / ".agents").exists())

    def test_tool_settings_symlink_is_rejected_before_copying_skills(self):
        with tempfile.TemporaryDirectory() as outside:
            target = Path(outside) / "settings.json"
            target.write_text("Private settings\n")
            (self.workspace / ".gemini").mkdir()
            (self.workspace / ".gemini/settings.json").symlink_to(target)
            with self.assertRaisesRegex(ValueError, "symlink"):
                local_skills.install(self.workspace, client="gemini", tools=["linear"])
            self.assertEqual(target.read_text(), "Private settings\n")
            self.assertFalse((self.workspace / ".agents").exists())

    def test_unknown_selection_and_reviewer_do_not_write(self):
        for options in ({"skills": ["../escape"]}, {"skills": []},
                        {"tools": ["unknown"]}, {"reviewer": "unknown"}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                local_skills.install(self.workspace, **options)
            self.assertEqual(list(self.workspace.iterdir()), [])

    def test_selected_tools_and_reviewer_preview_never_start_opencode_or_contact_services(self):
        with patch.object(sys, "argv", ["local_skills", "--workspace", str(self.workspace),
                                       "--client", "codex", "--skills", "shared-context", "code-review",
                                       "--tools", "linear", "playwright", "--reviewer", "coderabbit",
                                       "--dry-run"]), patch("subprocess.run") as run, \
             patch("subprocess.call") as call, patch("opencode_client.ensure") as ensure, \
             contextlib.redirect_stdout(io.StringIO()):
            main()
        run.assert_not_called()
        call.assert_not_called()
        ensure.assert_not_called()
        self.assertEqual(list(self.workspace.iterdir()), [])

    def test_reviewer_conflict_prevents_other_writes(self):
        destination = self.workspace / ".coderabbit.yaml"
        destination.write_text("Existing reviewer rules\n")
        with self.assertRaisesRegex(ValueError, "Existing file differs"):
            local_skills.install(self.workspace, client="generic", reviewer="coderabbit")
        self.assertEqual(destination.read_text(), "Existing reviewer rules\n")
        self.assertFalse((self.workspace / ".agents").exists())

    def test_local_handover_fallback_is_ignored_by_git(self):
        local_skills.install(self.workspace, client="generic", skills=["shared-context"])
        subprocess.run(["git", "init", "-q", str(self.workspace)], check=True)
        handover = self.workspace / ".localharness/handovers/task.md"
        handover.parent.mkdir()
        handover.write_text("LOCAL ONLY / NOT SYNCED\n")
        result = subprocess.run(["git", "check-ignore", "-v", str(handover)],
                                cwd=self.workspace, capture_output=True, text=True, check=True)
        self.assertIn(".localharness/.gitignore", result.stdout)

    def test_model_launch_keeps_a_previously_selected_skill_subset(self):
        local_skills.install(self.workspace, client="opencode", skills=["karpathy-guidelines"])
        with patch.object(sys, "argv", ["run_server.py", "--client", "opencode", "--context", "4096",
                                       "--workspace", str(self.workspace), "--dry-run"]), \
             patch.object(run_server, "command", return_value=["fake-server"]), \
             contextlib.redirect_stdout(io.StringIO()):
            run_server.main()
        self.assertEqual(local_skills.installed_skill_names(self.workspace), ("karpathy-guidelines",))

    def test_mobbin_uses_its_official_endpoint_for_every_client(self):
        for client in local_skills.CLIENTS:
            with self.subTest(client=client):
                _, content = connections.configuration(client, ["mobbin"])
                if client == "codex":
                    self.assertIn('[mcp_servers.mobbin]\nurl = "https://api.mobbin.com/mcp"', content.decode())
                else:
                    config = json.loads(content)
                    servers = config["mcp" if client == "opencode" else "mcpServers"]
                    self.assertEqual(set(servers), {"mobbin"})
                    key = "httpUrl" if client == "gemini" else "url"
                    self.assertEqual(servers["mobbin"][key], "https://api.mobbin.com/mcp")
                    self.assertNotIn("trust", servers["mobbin"])
                    self.assertNotIn("autoApprove", servers["mobbin"])

    def test_ui_catalogs_and_search_work_after_each_client_export(self):
        for client in local_skills.CLIENTS:
            with self.subTest(client=client), tempfile.TemporaryDirectory(prefix="UI project ") as directory:
                workspace = Path(directory)
                local_skills.install(workspace, client=client, skills=["ui-ux-pro-max", "mobbin"])
                folder = workspace / (".claude/skills" if client == "claude" else ".agents/skills") / "ui-ux-pro-max"
                self.assertTrue((folder / "references/combined-ui.md").is_file())
                self.assertTrue((folder / "LICENSE.txt").is_file())
                manifest = json.loads((folder / "UPSTREAM.json").read_text())
                for name, spec in manifest["files"].items():
                    self.assertEqual(hashlib.sha256((folder / name).read_bytes()).hexdigest(), spec["sha256"])
                result = subprocess.run([sys.executable, str(folder / "scripts/search.py"),
                                         "keyboard focus", "--domain", "ux", "-n", "2", "--json"],
                                        cwd=workspace, text=True, capture_output=True, check=True)
                found = json.loads(result.stdout)
                self.assertEqual(found["domain"], "ux")
                self.assertGreater(found["count"], 0)
                self.assertTrue(any("focus" in row["Issue"].lower() for row in found["results"]))
                self.assertEqual(local_skills.install(workspace, client=client,
                                                     skills=["ui-ux-pro-max", "mobbin"]), [])

    def test_ui_generation_preserves_existing_design_decisions_and_tokens(self):
        local_skills.install(self.workspace, client="generic", skills=["ui-ux-pro-max"])
        script = self.workspace / ".agents/skills/ui-ux-pro-max/scripts/search.py"
        command = [sys.executable, str(script), "scientific operations dashboard", "--design-system",
                   "--tokens", "dtcg", "--persist", "-p", "Combined Workspace",
                   "--output-dir", str(self.workspace)]
        subprocess.run(command, cwd=self.workspace, capture_output=True, check=True)
        design = self.workspace / "design-system/combined-workspace"
        self.assertIn("color", json.loads((design / "tokens.json").read_text()))
        master = design / "MASTER.md"
        master.write_text("User-selected design decisions\n")
        tokens = design / "tokens.json"
        tokens.write_text('{"manual": "preserve these tokens"}\n')
        subprocess.run(command, cwd=self.workspace, capture_output=True, check=True)
        self.assertEqual(master.read_text(), "User-selected design decisions\n")
        self.assertEqual(json.loads(tokens.read_text()), {"manual": "preserve these tokens"})

    def test_generated_python_caches_are_not_exported_with_skill_scripts(self):
        with tempfile.TemporaryDirectory() as source:
            pack = Path(source)
            skill = pack / ".agents/skills/example"
            scripts = skill / "scripts"
            scripts.mkdir(parents=True)
            (skill / "SKILL.md").write_text("---\nname: example\ndescription: Example\n---\n")
            (scripts / "helper.py").write_text("print('example')\n")
            (scripts / "helper.pyc").write_bytes(b"bytecode")
            cache = scripts / "__pycache__"
            cache.mkdir()
            (cache / "helper.cpython-310.pyc").write_bytes(b"bytecode")
            with patch.object(local_skills, "PACK", pack), patch.object(local_skills, "SKILLS", skill.parent):
                local_skills.install(self.workspace, client="generic")
            exported = self.workspace / ".agents/skills/example/scripts"
            self.assertTrue((exported / "helper.py").is_file())
            self.assertFalse((exported / "helper.pyc").exists())
            self.assertFalse((exported / "__pycache__").exists())


class RtkTests(unittest.TestCase):
    def test_explicit_filter_keeps_argument_boundaries(self):
        with patch.object(rtk.shutil, "which", return_value="/tools/rtk"):
            self.assertEqual(rtk.command(["git", "diff", "--", "a b.py"]),
                             ["/tools/rtk", "git", "diff", "--", "a b.py"])

    def test_missing_rtk_does_not_silently_run_unfiltered(self):
        with patch.object(rtk.shutil, "which", return_value=None):
            with self.assertRaisesRegex(ValueError, "not installed"):
                rtk.command(["git", "status"])
            self.assertEqual(rtk.command(["git", "status"], raw=True), ["git", "status"])

    def test_unrecognized_commands_require_explicit_raw_mode(self):
        for arguments in (["wrf.exe"], ["git", "push"], ["git"], []):
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                rtk.command(arguments)

    def test_cli_preserves_raw_output_and_failure_exit_status(self):
        result = subprocess.run([sys.executable, "-m", "local_skills.rtk", "--raw", "--", sys.executable,
                                 "-c", "import sys; print('raw diagnostic'); sys.exit(7)"],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 7)
        self.assertEqual(result.stdout.strip(), "raw diagnostic")

    def test_filtered_execution_preserves_child_exit_status(self):
        with patch.object(rtk.shutil, "which", return_value="/tools/rtk"), \
             patch.object(rtk.subprocess, "call", return_value=3) as execute, \
             patch.object(sys, "argv", ["rtk", "--", "git", "status"]):
            self.assertEqual(rtk.main(), 3)
        execute.assert_called_once_with(["/tools/rtk", "git", "status"], cwd=None)

    def test_raw_execution_uses_the_requested_project_directory(self):
        with tempfile.TemporaryDirectory(prefix="rtk project ") as directory:
            result = subprocess.run([sys.executable, "-m", "local_skills.rtk", "--cwd", directory,
                                     "--raw", "--", sys.executable, "-c",
                                     "from pathlib import Path; print(Path.cwd())"],
                                    text=True, capture_output=True, check=True)
            self.assertEqual(Path(result.stdout.strip()), Path(directory).resolve())


if __name__ == "__main__":
    unittest.main()
