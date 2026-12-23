import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from PIL import Image

BASE = Path(__file__).resolve().parents[1]
RUN = BASE / "scripts/manage_skills.py"
SKILLS = BASE / "skills"
RECEIPT = ".codex-optimization-install.json"


def snapshot(root):
    return {p.relative_to(root): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file()}


class PackTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="codex-pack-")
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name) / "项目 with spaces"
        self.project.mkdir()
        self.target = self.project / ".agents/skills"

    def command(self, action, exit_code=0):
        result = subprocess.run([sys.executable, str(RUN), action, "--project", str(self.project)],
                                capture_output=True, text=True, encoding="utf8",
                                env={**os.environ, "PYTHONUTF8": "1"})
        self.assertEqual(result.returncode, exit_code, result.stdout + result.stderr)
        return result

    def test_actual_install_and_uninstall_in_isolated_project(self):
        self.command("plan")
        self.assertFalse(self.target.exists())
        self.command("install")
        receipt = self.target / RECEIPT
        expected = {entry.parent.name for entry in SKILLS.glob("*/SKILL.md")}
        self.assertEqual(set(json.loads(receipt.read_text("utf8"))["files"]), expected)
        actual = snapshot(self.target)
        self.assertEqual({k: v for k, v in actual.items() if k != Path(receipt.name)}, snapshot(SKILLS))
        self.command("install", 1)
        self.assertEqual(actual, snapshot(self.target))
        outside = self.target / "unmanaged" / "SKILL.md"
        outside.parent.mkdir()
        outside.write_text("user data", encoding="utf8")
        self.command("uninstall")
        self.assertEqual(list(snapshot(self.target)), [Path("unmanaged/SKILL.md")])

    def test_conflict_does_not_create_any_part_of_pack(self):
        occupied = self.target / "csp-windows-workflow" / "SKILL.md"
        occupied.parent.mkdir(parents=True)
        occupied.write_text("user data", encoding="utf8")
        before = snapshot(self.target)
        self.command("plan", 1)
        self.command("install", 1)
        self.assertEqual(before, snapshot(self.target))

    def test_uninstall_preserves_changed_skills_and_other_entries(self):
        self.command("install")
        changed = self.target / "csp-plan-review" / "SKILL.md"
        changed.write_bytes(changed.read_bytes() + b"\nUser note\n")
        before = snapshot(self.target)
        self.command("uninstall", 1)
        self.assertEqual(before, snapshot(self.target))

    def test_verify_current_install_and_report_file_drift_without_changes(self):
        self.command("install")
        before = snapshot(self.target)
        result = self.command("verify")
        self.assertIn("Scope: project", result.stdout)
        # Windows may spell the temporary root as an 8.3 alias.
        expected_root = self.project.resolve(strict=True) / ".agents/skills"
        self.assertIn(f"Skills directory: {expected_root}", result.stdout)
        self.assertIn("Status: VERIFIED", result.stdout)
        self.assertEqual(before, snapshot(self.target))

        skill = self.target / "csp-visual-detail"
        (skill / "SKILL.md").write_text("local instructions", encoding="utf8")
        (skill / "scripts/crop_detail.py").unlink()
        (skill / "local.md").write_text("local notes", encoding="utf8")
        before = snapshot(self.target)
        result = self.command("verify", 2)
        self.assertIn("CHANGED csp-visual-detail/SKILL.md", result.stdout)
        self.assertIn("MISSING csp-visual-detail/scripts/crop_detail.py", result.stdout)
        self.assertIn("EXTRA csp-visual-detail/local.md", result.stdout)
        self.assertIn("Status: CONFLICT", result.stdout)
        self.assertEqual(before, snapshot(self.target))

    def test_verify_requires_receipt_even_for_matching_files(self):
        result = self.command("verify", 2)
        self.assertIn("Status: NOT_INSTALLED", result.stdout)
        self.assertFalse(self.target.exists())
        self.command("install")
        (self.target / RECEIPT).unlink()
        before = snapshot(self.target)
        result = self.command("verify", 2)
        self.assertIn("UNMANAGED csp-plan-review", result.stdout)
        self.assertIn("Status: CONFLICT", result.stdout)
        self.assertEqual(before, snapshot(self.target))

    def test_verify_distinguishes_older_receipt_from_current_release(self):
        self.command("install")
        receipt = self.target / RECEIPT
        entry = json.loads(receipt.read_text("utf8"))
        entry["version"] = "0.3.0"
        receipt.write_text(json.dumps(entry), encoding="utf8")
        before = snapshot(self.target)
        result = self.command("verify", 2)
        self.assertIn("Receipt version: 0.3.0", result.stdout)
        self.assertIn("Status: DIFFERENT_VERSION", result.stdout)
        self.assertEqual(before, snapshot(self.target))

    def test_verify_checks_only_the_selected_user_scope(self):
        self.command("install")
        fake_home = self.project / "separate user home"
        fake_home.mkdir()
        result = subprocess.run([sys.executable, str(RUN), "verify", "--user"],
                                capture_output=True, text=True, encoding="utf8",
                                env={**os.environ, "PYTHONUTF8": "1", "HOME": str(fake_home),
                                     "USERPROFILE": str(fake_home)})
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("Scope: user", result.stdout)
        expected_root = fake_home.resolve(strict=True) / ".agents/skills"
        self.assertIn(f"Skills directory: {expected_root}", result.stdout)
        self.assertIn("Status: NOT_INSTALLED", result.stdout)
        self.assertFalse((fake_home / ".agents").exists())

    def old_install(self, version="0.3.4"):
        self.command("install")
        marker = self.target / RECEIPT
        receipt = json.loads(marker.read_bytes())
        receipt["version"] = version
        omitted = ["csp-repair-contract", "csp-benign-request-triage"]
        if version != "0.3.4":
            omitted.append("csp-visual-parity")
        for name in omitted:
            shutil.rmtree(self.target / name)
            del receipt["files"][name]
        skill = self.target / "csp-learning-review"
        for rel in (
            "scripts/compare-probes.cjs",
            "scripts/replay-references.py",
            "scripts/harness-evolve.cjs",
            "scripts/replay-harness-evolve.py",
            "references/compare-probes.md",
            "references/harness-evolve.md",
        ):
            (skill / rel).unlink()
            del receipt["files"][skill.name][rel]
        (skill / "scripts").rmdir()
        (skill / "SKILL.md").write_bytes(b"old learning workflow")
        receipt["files"][skill.name]["SKILL.md"] = hashlib.sha256(b"old learning workflow").hexdigest()
        marker.write_text(json.dumps(receipt), encoding="utf8")
        return receipt

    def test_historical_receipt_membership_is_checked_before_upgrade_and_removal(self):
        for version in ("0.3.0", "0.3.3", "0.3.4"):
            with self.subTest(version=version):
                old = self.old_install(version)
                before = snapshot(self.target)
                self.assertIn("DIFFERENT_VERSION", self.command("verify", 2).stdout)
                self.assertIn("unrecognized", self.command("upgrade", 1).stderr.lower())
                self.assertEqual(before, snapshot(self.target))
                old["files"].pop("csp-api-contracts")
                marker = self.target / RECEIPT
                original = marker.read_bytes()
                marker.write_text(json.dumps(old), encoding="utf8")
                self.command("verify", 1)
                self.command("uninstall", 1)
                marker.write_bytes(original)
                self.assertEqual(before, snapshot(self.target))
                self.command("uninstall")
                self.assertFalse(snapshot(self.target))

    def test_upgrade_only_refreshes_the_installed_set_and_backs_up_before_changes(self):
        from scripts import manage_skills as manager
        old = self.old_install()
        before = snapshot(self.target)
        fingerprint = hashlib.sha256(json.dumps(old["files"], sort_keys=True).encode()).hexdigest()
        with patch.dict(manager.RELEASE_HASHES, {old["version"]: fingerprint}):
            manager.run("upgrade", self.target)
        backup, = self.target.parent.glob("csp-backup-*.zip")
        with zipfile.ZipFile(backup) as archive:
            saved = {Path(n): hashlib.sha256(archive.read(n)).hexdigest() for n in archive.namelist()}
            self.assertEqual(before, saved)
        self.assertIn("VERIFIED", self.command("verify").stdout)
        actual = json.loads((self.target / RECEIPT).read_bytes())
        self.assertEqual(set(actual["files"]), set(old["files"]))
        for name in actual["files"]:
            self.assertEqual(snapshot(self.target / name), snapshot(SKILLS / name))
        self.assertFalse((self.target / "csp-repair-contract").exists())
        self.assertFalse((self.target / "csp-benign-request-triage").exists())
        self.command("upgrade")
        self.assertEqual(list(self.target.parent.glob("csp-backup-*.zip")), [backup])
        self.command("uninstall")
        self.assertFalse(snapshot(self.target))

    def test_upgrade_refuses_local_edits_and_rolls_back_a_failed_receipt_write(self):
        from scripts import manage_skills as manager
        old = self.old_install()
        fingerprint = hashlib.sha256(json.dumps(old["files"], sort_keys=True).encode()).hexdigest()
        marker = self.target / RECEIPT
        edited = self.target / "csp-skill-adoption/SKILL.md"
        original = edited.read_bytes()
        edited.write_bytes(b"local version")
        before = snapshot(self.target)
        with patch.dict(manager.RELEASE_HASHES, {old["version"]: fingerprint}):
            with self.assertRaises(ValueError):
                manager.run("upgrade", self.target)
            self.assertEqual(before, snapshot(self.target))
            edited.write_bytes(original)
            before = snapshot(self.target)
            replace = Path.replace

            def fail_receipt(source, destination):
                if destination == marker:
                    raise PermissionError("fixture: receipt in use")
                return replace(source, destination)

            with patch.object(Path, "replace", fail_receipt), self.assertRaises(PermissionError):
                manager.run("upgrade", self.target)
            self.assertEqual(before, snapshot(self.target))
            self.assertFalse((self.target / "csp-learning-review/scripts").exists())
            manager.run("upgrade", self.target)
        self.command("verify")

    def test_upgrade_from_037_schema3_selection_preserves_33_skills_and_local_skills(self):
        from scripts import manage_skills as manager
        self.assertIn(
            "3f6cb8f6eec12bd4079eedf0ccaffcbde7bbf93870c32fbe6bd93e997e52f25b",
            manager.known_release_hashes("0.3.7"),
        )
        self.assertIn(
            "01f25fea19d14f87b0709911ad506de9caf99c2c279dd6197095b5f549ba3bd2",
            manager.known_release_hashes("0.3.7"),
        )

        # Simulate a 0.3.7 (be796a3) schema-3 installation retaining the 33-skill 0.3.4 selection.
        self.command("install")
        marker = self.target / RECEIPT
        receipt = json.loads(marker.read_bytes())
        receipt["schema"] = 3
        receipt["version"] = "0.3.7"
        receipt["selection"] = "0.3.4"
        for name in ("csp-repair-contract", "csp-benign-request-triage"):
            shutil.rmtree(self.target / name)
            del receipt["files"][name]
        skill = self.target / "csp-learning-review"
        for rel in (
            "scripts/harness-evolve.cjs",
            "scripts/replay-harness-evolve.py",
            "references/harness-evolve.md",
        ):
            (skill / rel).unlink()
            del receipt["files"][skill.name][rel]

        # Prefer exact be796a3 SKILL.md bytes when running inside a git checkout so the
        # unpatched production RELEASE_HASHES["0.3.7"] entry is exercised end-to-end via CLI.
        real_be796a3 = None
        if (BASE / ".git").exists():
            git_res = subprocess.run(
                ["git", "-C", str(BASE), "show", "be796a3:skills/csp-learning-review/SKILL.md"],
                capture_output=True,
            )
            if git_res.returncode == 0:
                real_be796a3 = git_res.stdout
        old_skill_bytes = real_be796a3 if real_be796a3 is not None else b"old 0.3.7 learning workflow"
        (skill / "SKILL.md").write_bytes(old_skill_bytes)
        receipt["files"][skill.name]["SKILL.md"] = hashlib.sha256(old_skill_bytes).hexdigest()
        marker.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf8")

        # Keep an unrelated local skill to confirm upgrade never touches unmanaged directories.
        local_skill = self.target / "my-local-skill" / "SKILL.md"
        local_skill.parent.mkdir()
        local_skill.write_text("---\nname: my-local-skill\n---\nLocal notes.\n", encoding="utf8")
        local_before = local_skill.read_bytes()
        managed_before = {
            k: v for k, v in snapshot(self.target).items() if k.parts[0] != "my-local-skill"
        }

        pre_verify = self.command("verify", 2)
        self.assertIn("Skills: 33 (selection from 0.3.4)", pre_verify.stdout)
        self.assertIn("Receipt version: 0.3.7", pre_verify.stdout)
        self.assertIn("Status: DIFFERENT_VERSION", pre_verify.stdout)

        if real_be796a3 is not None:
            digest = hashlib.sha256(json.dumps(receipt["files"], sort_keys=True).encode()).hexdigest()
            self.assertEqual(digest, "3f6cb8f6eec12bd4079eedf0ccaffcbde7bbf93870c32fbe6bd93e997e52f25b")
            up = self.command("upgrade")
            self.assertIn("Upgraded 33 managed skills to 0.3.8", up.stdout)
        else:
            fingerprint = hashlib.sha256(json.dumps(receipt["files"], sort_keys=True).encode()).hexdigest()
            with patch.dict(manager.RELEASE_HASHES, {"0.3.7": fingerprint}):
                manager.run("upgrade", self.target)

        backup, = self.target.parent.glob("csp-backup-*.zip")
        with zipfile.ZipFile(backup) as archive:
            saved = {Path(n): hashlib.sha256(archive.read(n)).hexdigest() for n in archive.namelist()}
            self.assertEqual(managed_before, saved)

        post_verify = self.command("verify")
        self.assertIn("Skills: 33 (selection from 0.3.4)", post_verify.stdout)
        self.assertIn("Receipt version: 0.3.8", post_verify.stdout)
        self.assertIn("Status: VERIFIED", post_verify.stdout)

        actual = json.loads(marker.read_bytes())
        self.assertEqual(actual["schema"], 3)
        self.assertEqual(actual["version"], "0.3.8")
        self.assertEqual(actual["selection"], "0.3.4")
        self.assertEqual(len(actual["files"]), 33)
        self.assertFalse((self.target / "csp-repair-contract").exists())
        self.assertFalse((self.target / "csp-benign-request-triage").exists())
        self.assertEqual(local_skill.read_bytes(), local_before)
        self.assertEqual(snapshot(self.target / "csp-learning-review"), snapshot(SKILLS / "csp-learning-review"))
        self.assertTrue((self.target / "csp-learning-review/scripts/harness-evolve.cjs").is_file())
        self.assertTrue((self.target / "csp-learning-review/scripts/replay-harness-evolve.py").is_file())
        self.assertTrue((self.target / "csp-learning-review/references/harness-evolve.md").is_file())

        repeat = self.command("upgrade")
        self.assertIn("Already current: 33 skills", repeat.stdout)
        self.assertEqual(list(self.target.parent.glob("csp-backup-*.zip")), [backup])

        if real_be796a3 is not None:
            # Also verify a full 35-skill schema-2 0.3.7 (be796a3) install upgrades cleanly.
            self.command("uninstall")
            self.command("install")
            full_receipt = json.loads(marker.read_bytes())
            full_receipt["version"] = "0.3.7"
            for rel in (
                "scripts/harness-evolve.cjs",
                "scripts/replay-harness-evolve.py",
                "references/harness-evolve.md",
            ):
                (skill / rel).unlink()
                del full_receipt["files"][skill.name][rel]
            (skill / "SKILL.md").write_bytes(real_be796a3)
            full_receipt["files"][skill.name]["SKILL.md"] = hashlib.sha256(real_be796a3).hexdigest()
            marker.write_text(json.dumps(full_receipt, indent=2) + "\n", encoding="utf8")
            full_up = self.command("upgrade")
            self.assertIn("Upgraded 35 managed skills to 0.3.8", full_up.stdout)
            self.assertIn("Status: VERIFIED", self.command("verify").stdout)

    def test_verify_rejects_matching_local_edits_to_receipt_and_release_file(self):
        self.command("install")
        receipt = self.target / RECEIPT
        entry = json.loads(receipt.read_text("utf8"))
        data = b"local instructions"
        (self.target / "csp-plan-review/SKILL.md").write_bytes(data)
        entry["files"]["csp-plan-review"]["SKILL.md"] = hashlib.sha256(data).hexdigest()
        receipt.write_text(json.dumps(entry), encoding="utf8")
        before = snapshot(self.target)
        result = self.command("verify", 2)
        self.assertIn("RECEIPT_MISMATCH csp-plan-review/SKILL.md", result.stdout)
        self.assertIn("Status: CONFLICT", result.stdout)
        self.assertEqual(before, snapshot(self.target))

    def test_verify_rejects_invalid_receipt_without_changes(self):
        self.command("install")
        receipt = self.target / RECEIPT
        entry = json.loads(receipt.read_text("utf8"))
        entry["files"]["csp-plan-review"]["../unmanaged"] = "b" * 64
        receipt.write_text(json.dumps(entry), encoding="utf8")
        before = snapshot(self.target)
        result = self.command("verify", 1)
        self.assertIn("Invalid receipt file path", result.stderr)
        self.assertEqual(before, snapshot(self.target))

    def test_verify_blocks_linked_skill_entries(self):
        self.command("install")
        outside = self.project / "outside.txt"
        outside.write_bytes(b"untouched")
        linked = self.target / "csp-plan-review/user-link.md"
        try:
            linked.symlink_to(outside)
        except OSError:
            self.skipTest("This environment cannot create symlinks")
        result = self.command("verify", 1)
        self.assertIn("BLOCKED csp-plan-review/user-link.md", result.stdout)
        self.assertIn("Status: BLOCKED", result.stdout)
        self.assertEqual(outside.read_bytes(), b"untouched")
        self.assertTrue(linked.is_symlink())

    def test_pack_links_and_entry_names(self):
        auditor = SKILLS / "csp-skill-adoption/scripts/audit_references.py"
        skills = sorted(SKILLS.iterdir())
        declared = set(json.loads((BASE / "inventory.json").read_text("utf8"))["skills"])
        self.assertEqual({folder.name for folder in skills}, declared)
        for folder in skills:
            body = (folder / "SKILL.md").read_text("utf8").splitlines()
            self.assertEqual(body[:2], ["---", f"name: {folder.name}"])
            self.assertTrue(any(line.startswith("description: ") for line in body[2:5]))
        completed = subprocess.run([sys.executable, "-X", "utf8", str(auditor), *map(str, skills)],
                                   capture_output=True, encoding="utf8")
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)

    def test_installed_visual_script_preserves_pixels_and_rejects_overwrite(self):
        self.command("install")
        script = self.target / "csp-visual-detail/scripts/crop_detail.py"
        src, dst = self.project / "样本.png", self.project / "裁切.png"
        with Image.new("RGBA", (2, 2)) as image:
            image.putpixel((1, 0), (19, 79, 27, 180))
            image.save(src)
        args = [sys.executable, str(script), str(src), str(dst), "--box", "1", "0", "2", "1", "--scale", "3"]
        self.assertEqual(subprocess.run(args, capture_output=True).returncode, 0)
        with Image.open(dst) as image:
            self.assertEqual(image.size, (3, 3))
            self.assertEqual(image.getpixel((2, 2)), (19, 79, 27, 180))
        frozen = dst.read_bytes()
        self.assertEqual(subprocess.run(args, capture_output=True).returncode, 1)
        self.assertEqual(dst.read_bytes(), frozen)


if __name__ == "__main__":
    unittest.main()
