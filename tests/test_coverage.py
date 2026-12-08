"""Exercise the omissions that made an earlier release look complete."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import zipfile

from scripts.check_coverage import check_tree, check_zip, check_source, load_inventory

BASE = Path(__file__).resolve().parents[1]


class CoverageTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="pack-coverage-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "pack"
        self.root.mkdir()
        for name in ("skills", "rules", "docs"):
            shutil.copytree(BASE / name, self.root / name)
        shutil.copy2(BASE / "inventory.json", self.root / "inventory.json")

    def test_missing_skill_is_named(self):
        skill = "csp-api-contracts"
        shutil.rmtree(self.root / "skills" / skill)
        with self.assertRaisesRegex(ValueError, skill):
            check_tree(self.root)

    def test_missing_translated_rule_is_named(self):
        path = self.root / "rules/AGENTS.en.example.md"
        content = path.read_text("utf8")
        path.write_text(content.replace("## R13 ·", "## XXX ·", 1), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "R13"):
            check_tree(self.root)

    def test_guide_must_link_to_every_skill(self):
        guide = self.root / "docs/skills.en.md"
        body = guide.read_text("utf8")
        guide.write_text(body.replace("../skills/csp-ci-evidence/SKILL.md", "#missing"), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "csp-ci-evidence"):
            check_tree(self.root)

    def test_zip_missing_reference_is_named(self):
        repo = self.root.parent / "zip-source"
        repo.mkdir()
        ref = "skills/example/references/acceptance.md"
        (repo / ref).parent.mkdir(parents=True)
        (repo / ref).write_bytes(b"procedure\n")
        (repo / "inventory.json").write_bytes(b"{}\n")
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "add", "--", ref, "inventory.json"], check=True)
        archive = self.root.parent / "incomplete.zip"
        with zipfile.ZipFile(archive, "w") as zf:
            zf.write(repo / "inventory.json", "inventory.json")
        with self.assertRaisesRegex(ValueError, "acceptance[.]md"):
            check_zip(archive, repo)

    def test_method_missing_inside_existing_skill_is_named(self):
        path = self.root / "skills/csp-event-delivery/references/applied-methods.md"
        page = path.read_text("utf8")
        self.assertIn("`rabbitmq-expert`", page)
        path.write_text(page.replace(", `rabbitmq-expert`", ""), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "rabbitmq-expert"):
            check_tree(self.root)

    def test_reference_source_requires_a_worked_example(self):
        data = load_inventory(self.root)
        data.setdefault("upstream_reference_skills", {})["new-reference"] = {
            "source_path": "skills/parent/references/new-reference/SKILL.md",
            "kind": "adapted",
            "target": "csp-product-specs",
        }
        (self.root / "inventory.json").write_text(json.dumps(data), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "new-reference"):
            check_tree(self.root)

    def test_reference_source_path_is_validated(self):
        data = load_inventory(self.root)
        data.setdefault("upstream_reference_skills", {})["moved"] = {
            "source_path": "skills/parent/references/../moved/SKILL.md",
            "kind": "upstream-only",
            "reason_zh": "依赖上游宿主。",
            "reason_en": "It depends on the upstream host.",
        }
        (self.root / "inventory.json").write_text(json.dumps(data), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "invalid source_path"):
            check_tree(self.root)

    def test_source_hashes_cover_migrated_reference_skills(self):
        source = self.root.parent / "source-fixture"
        source.mkdir()
        top_skill = source / "skills/top/SKILL.md"
        reference_skill = source / "skills/top/references/moved/SKILL.md"
        rules = source / "rules.md"
        catalog = source / "catalog.json"
        top_skill.parent.mkdir(parents=True)
        reference_skill.parent.mkdir(parents=True)
        top_body = "---\nname: top\n---\nTop skill.\n"
        reference_body = "---\nname: moved\n---\nMoved skill.\n"
        rules_body = "## Section\nRule text.\n"
        top_skill.write_text(top_body, encoding="utf8")
        reference_skill.write_text(reference_body, encoding="utf8")
        rules.write_text(rules_body, encoding="utf8")
        catalog.write_text(json.dumps({"entries": [{"category": "skill", "name": "top"}]}), encoding="utf8")
        subprocess.run(["git", "init", "-q", str(source)], check=True)
        subprocess.run(["git", "-C", str(source), "config", "user.name", "Coverage Test"], check=True)
        subprocess.run(["git", "-C", str(source), "config", "user.email", "coverage@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(source), "add", "--", "skills", "rules.md", "catalog.json"], check=True)
        subprocess.run(["git", "-C", str(source), "commit", "-q", "-m", "fixture"], check=True)
        revision = subprocess.check_output(
            ["git", "-C", str(source), "rev-parse", "HEAD"], encoding="utf8"
        ).strip()
        tree = subprocess.check_output(
            ["git", "-C", str(source), "ls-tree", "HEAD:skills"], encoding="utf8"
        ).split()[2]

        def digest(body):
            return hashlib.sha256(body.replace("\r\n", "\n").encode("utf8")).hexdigest()

        data = {
            "upstream": {"revision": revision, "rules_file": "rules.md"},
            "upstream_skills": {"top": {"kind": "upstream-only", "reason_zh": "源技能。", "reason_en": "Source skill."}},
            "upstream_reference_skills": {
                "moved": {
                    "source_path": "skills/top/references/moved/SKILL.md",
                    "kind": "upstream-only",
                    "reason_zh": "源技能。",
                    "reason_en": "Source skill.",
                }
            },
            "upstream_skill_trees": {"top": tree},
            "upstream_hashes": {
                "skills/top/SKILL.md": digest(top_body),
                "skills/top/references/moved/SKILL.md": digest(reference_body),
                "rules.md": digest(rules_body),
            },
            "rule_sections": ["Section"],
        }
        check_source(source, data)

        data["upstream"]["revision"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "upstream revision changed"):
            check_source(source, data)
        data["upstream"]["revision"] = revision

        reference_skill.write_text(reference_body + "Changed.\n", encoding="utf8")
        with self.assertRaisesRegex(ValueError, "skills/top/references/moved/SKILL[.]md"):
            check_source(source, data)
