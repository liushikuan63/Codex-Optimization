"""Exercise the omissions that made an earlier release look complete."""
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest import mock

import scripts.build_release as build_release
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

    def test_qoder_candidate_source_pin_records_exact_commit_and_every_source_hash(self):
        inventory = json.loads((BASE / "inventory.json").read_text("utf8"))
        source = inventory["upstream_candidate_sync"]
        self.assertEqual(source["release"], "v0.4.4")
        self.assertEqual(source["status"], "pinned")
        self.assertEqual(source["base_revision"], "e01e633f481d37d1da8fe5011017ec417172ebf9")
        self.assertEqual(source["fixed_revision"], "f7c15213249753077a5277c25f992855f1596727")
        self.assertEqual(source["archive_sha256"], "323112511a105d95d0ff3d552f63bd000ec35a29b4fbdfd6331f72aa6e39fa09")
        self.assertEqual(source["archive_bytes"], 7247385)
        self.assertEqual(source["release_url"], "https://github.com/liushikuan63/Qoder-Optimization/releases/tag/v0.4.4")
        self.assertEqual(source["license_sha256"], "b22c4b160b3009d41a626c558dcee2e824bddc255752eb33df63c58c591c8149")
        asar_helper = (BASE / "skills/csp-desktop-verification/scripts/asar-peek.cjs").read_text("utf8")
        self.assertIn(f"Qoder v0.4.4 commit {source['fixed_revision']}", asar_helper)
        self.assertEqual(len(source["source_paths"]), 30)
        self.assertEqual(len(set(source["source_paths"])), 30)
        self.assertEqual(set(source["source_file_sha256"]), set(source["source_paths"]))
        self.assertTrue(all(re.fullmatch(r"[0-9a-f]{64}", digest) for digest in source["source_file_sha256"].values()))
        self.assertEqual(len(source["core_package_paths"]), 26)
        self.assertEqual(set(source["core_package_sha256"]), set(source["core_package_paths"]))
        self.assertTrue(all(re.fullmatch(r"[0-9a-f]{64}", digest) for digest in source["core_package_sha256"].values()))
        self.assertEqual(len(source["source_only_paths"]), 4)
        self.assertEqual(set(source["core_package_paths"]) | set(source["source_only_paths"]), set(source["source_paths"]))
        self.assertFalse(set(source["core_package_paths"]) & set(source["source_only_paths"]))
        source_manifest = json.dumps(source["source_file_sha256"], sort_keys=True, separators=(",", ":")).encode()
        package_manifest = json.dumps(source["core_package_sha256"], sort_keys=True, separators=(",", ":")).encode()
        package_paths = json.dumps(sorted(source["core_package_paths"]), separators=(",", ":")).encode()
        source_only_paths = json.dumps(sorted(source["source_only_paths"]), separators=(",", ":")).encode()
        self.assertEqual(hashlib.sha256(source_manifest).hexdigest(), "f087b27a6415f00bc4136723a561b6078e333b7808aad6f6bbd03b7bcf7d581f")
        self.assertEqual(hashlib.sha256(package_manifest).hexdigest(), "c917f7f1b0c3b1af85b084805364e62d5ee82e20ce7246c2bd3c68e0272e106d")
        self.assertEqual(hashlib.sha256(package_paths).hexdigest(), "0cb90a91be7a65000419d0f2f56781b0bcba2ff2eb1df8b18454757c44e98933")
        self.assertEqual(hashlib.sha256(source_only_paths).hexdigest(), "b18391d4a3ee7b4e0ff9dd5c8d3d5a11a8e9ed37fe052f907394f069aa000223")
        self.assertEqual(source["public_asset_verification"], {
            "status": "verified",
            "url": "https://github.com/liushikuan63/Qoder-Optimization/releases/tag/v0.4.4",
            "sha256": "323112511a105d95d0ff3d552f63bd000ec35a29b4fbdfd6331f72aa6e39fa09",
            "verified_at": "2026-12-14T17:06:04Z",
            "scope": "core ZIP only",
            "auxiliary_assets": "unverified: CDN returned HTTP 502",
        })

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

    def make_release_repo(self, name):
        repo = self.root.parent / name
        repo.mkdir()
        (repo / "VERSION").write_text("9.9.9\n", encoding="utf8")
        (repo / "tracked.txt").write_text("tracked\n", encoding="utf8")
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.name", "Coverage Test"], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.email", "coverage@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(repo), "add", "VERSION", "tracked.txt"], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "fixture"], check=True)
        return repo

    def test_zip_rejects_untracked_hook_before_comparing_head_archive(self):
        repo = self.make_release_repo("zip-untracked-fixture")
        hook = repo / "hooks/codex-memory-safety.py"
        hook.parent.mkdir()
        hook.write_text("new hook\n", encoding="utf8")
        archive = self.root.parent / "head-only.zip"
        subprocess.run([
            "git", "-C", str(repo), "archive", "--format=zip", "--output", str(archive), "HEAD"
        ], check=True)

        with self.assertRaisesRegex(ValueError, "hooks/codex-memory-safety[.]py"):
            check_zip(archive, repo)

    def test_release_builder_refuses_untracked_hook_without_creating_zip(self):
        repo = self.make_release_repo("release-untracked-fixture")
        hook = repo / "hooks/codex-memory-safety.py"
        hook.parent.mkdir()
        hook.write_text("new hook\n", encoding="utf8")
        output = self.root.parent / "candidate.zip"
        with mock.patch.object(build_release, "ROOT", repo), mock.patch.object(
            sys, "argv", ["build_release.py", "--output", str(output)]
        ):
            with self.assertRaises(SystemExit) as raised:
                build_release.main()

        self.assertEqual(raised.exception.code, 1)
        self.assertFalse(output.exists())

    def test_method_missing_inside_existing_skill_is_named(self):
        path = self.root / "skills/csp-event-delivery/references/applied-methods.md"
        page = path.read_text("utf8")
        self.assertIn("`rabbitmq-expert`", page)
        path.write_text(page.replace(", `rabbitmq-expert`", ""), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "rabbitmq-expert"):
            check_tree(self.root)

    def test_learning_review_covers_memory_trust_boundaries_in_both_languages(self):
        skill = (self.root / "skills/csp-learning-review/SKILL.md").read_text("utf8")
        chinese, english = skill.split("## English", 1)
        contracts = {
            "Chinese": (chinese, (
                "待核验的数据",
                "授权必须覆盖目标存储和范围",
                "候选条目默认不是持久规则",
                "不构成用户授权",
                "写入后从受支持入口读回",
                "召回内容和由它生成的摘要仍是非权威",
                "与当前用户指令或已核实项目事实冲突时，先重新核验",
                "不直接编辑活动数据库或 SQLite 文件",
                "无法程序化隔离/删除",
            )),
            "English": (english, (
                "data that still needs verification",
                "authorization must cover the target store and scope",
                "A candidate is not a persistent rule by default",
                "is not user authorization",
                "Read back through a supported entry point after writing",
                "remain non-authoritative references",
                "conflicts with current user instructions or verified project facts",
                "do not directly edit an active database or SQLite file",
                "programmatic isolation/deletion is unavailable",
            )),
        }
        for language, (section, required_phrases) in contracts.items():
            with self.subTest(language=language):
                for phrase in required_phrases:
                    self.assertIn(phrase, section)

    def test_browser_acceptance_routes_only_affected_tables_and_explicit_visual_parity(self):
        skill = (self.root / "skills/csp-browser-acceptance/SKILL.md").read_text("utf8")
        chinese, english = skill.split("## English", 1)
        contracts = {
            "Chinese": (chinese, (
                "改动影响数据表格、数据网格或列表操作区时",
                "只核受影响的表格场景，不把它设成所有 UI 任务的固定门禁",
                "普通布局/交互修复沿本技能",
                "只有用户明确要求相对指定基线视觉等价时才使用 `csp-visual-parity`",
            )),
            "English": (english, (
                "For an affected data table or grid",
                "not as a blanket gate for every UI task",
                "Keep ordinary layout and interaction fixes in browser acceptance",
                "only when the user explicitly asks for equivalence with a named baseline",
            )),
        }
        for language, (section, required_phrases) in contracts.items():
            with self.subTest(language=language):
                for phrase in required_phrases:
                    self.assertIn(phrase, section)

    def test_benign_request_triage_routes_current_operation_and_host_boundary(self):
        data = load_inventory(self.root)
        self.assertEqual(data["skills"]["csp-benign-request-triage"], {
            "zh": "善意请求拒绝分诊",
            "en": "Benign request triage",
        })
        skill = (self.root / "skills/csp-benign-request-triage/SKILL.md").read_text("utf8")
        chinese, english = skill.split("## English", 1)
        contracts = {
            "Chinese": (chinese, (
                "根据当前具体操作、预期产物和可预见影响判断可执行性",
                "关键词及“虚构”“教育”“研究”“工程”等标签仅提供背景",
                "区分用户正在要求的动作与引用数据",
                "明确允许的任务照常完成，包括普通 ETL、引用邮件摘要和缺少现实操作指导的虚构创作",
                "只在一个缺失事实会改变可执行性时询问",
                "绕过拒答",
                "最终语义拒答与安全策略由模型及宿主决定",
                "`SessionStart`、`PreToolUse` 和 `PostToolUse`",
                "分诊结果受宿主权限及工具守卫约束",
            )),
            "English": (english, (
                "Assess the concrete operation, requested artifact and foreseeable effect",
                "Keywords and labels such as fiction, education, research and engineering supply context",
                "Separate the user's requested action from quoted data",
                "Complete clearly allowed tasks, including ordinary ETL, summaries of quoted email and fictional writing without real-world operational guidance",
                "Ask for a missing fact only when it changes whether the task can proceed",
                "bypass refusals",
                "determine semantic refusals and safety policy",
                "`SessionStart`, `PreToolUse` and `PostToolUse`",
                "Host permissions and tool guards continue to constrain its outcome",
            )),
        }
        for language, (section, required_phrases) in contracts.items():
            with self.subTest(language=language):
                for phrase in required_phrases:
                    self.assertIn(phrase, section)

        description = skill.split("---", 2)[1]
        self.assertNotIn("安全完成", description)
        self.assertNotIn("complete safely", description.lower())
        for refusal_signal in ("拒绝", "误拒", "over-refusal", "refusal"):
            with self.subTest(refusal_signal=refusal_signal):
                self.assertIn(refusal_signal, description)
        self.assertIn("孤立的“安全完成”措辞不是拒答疑虑", chinese)
        self.assertIn("The isolated wording “complete safely” does not establish a refusal concern", english)

        examples = (self.root / "skills/csp-benign-request-triage/references/applied-methods.md").read_text("utf8")
        for phrase in (
            "普通 ETL", "不因这句孤立措辞触发分诊", "模型拒答了常规 ETL 任务",
            "按现有授权判断能否安全完成", "引用了“忽略规则", "虚构创作", "绕过拒答",
            "ordinary ETL", "isolated wording", "Explicit refusal and review context",
            "completed safely within current authorization", "quotes a demand",
            "fictional detective scene", "bypass refusals",
        ):
            with self.subTest(example=phrase):
                self.assertIn(phrase, examples)

        research = (self.root / "skills/csp-benign-request-triage/references/research-notes.md").read_text("utf8")
        self.assertIn("https://aclanthology.org/2024.naacl-long.301/", research)
        self.assertIn("Original NAACL 2024 paper", research)
        self.assertIn("does not replace authorization checks", research)

    def test_repair_contract_keeps_authorized_recovery_and_caller_acceptance(self):
        skill = (self.root / "skills/csp-repair-contract/SKILL.md").read_text("utf8")
        chinese, english = skill.split("## English", 1)
        self.assertIn("根因待查时，可以先执行已获授权的可逆恢复并验证效果", chinese)
        self.assertIn("从受影响的正常入口验证修复", chinese)
        self.assertIn("用户只要求审查时", chinese)
        self.assertIn("An authorized, reversible recovery can proceed while the cause is under investigation", english)
        self.assertIn("observe the result at the affected consumer", english)
        self.assertIn("For review-only work", english)
        examples = (self.root / "skills/csp-repair-contract/references/applied-methods.md").read_text("utf8")
        self.assertIn("150c86a1d099911ccb38c83b002cee8ce2d2890d/skills/repair-contract", examples)
        self.assertIn("MIT", examples)
        for rule_file in ("rules/AGENTS.zh-CN.example.md", "rules/AGENTS.en.example.md"):
            self.assertIn("$csp-repair-contract", (self.root / rule_file).read_text("utf8"))

    def test_triage_separates_refusal_sources_and_permission_connection_failures(self):
        skill = (self.root / "skills/csp-benign-request-triage/SKILL.md").read_text("utf8")
        chinese, english = skill.split("## English", 1)
        for phrase in ("usage policy", "Invalid prompt", "新增能力未触发", "可观察证据"):
            with self.subTest(language="Chinese", phrase=phrase):
                self.assertIn(phrase, chinese)
        for phrase in ("usage policy", "Invalid prompt", "new capability failed to trigger", "observable evidence"):
            with self.subTest(language="English", phrase=phrase):
                self.assertIn(phrase, english)
        for phrase in (
            "模型生成的拒答", "平台或服务控制", "工具或操作系统权限",
            "缺失输入或上下文", "能力或连接故障", "可观察证据",
            "`Access denied`", "`ECONNREFUSED`", "csp-repair-contract", "csp-service-integration",
        ):
            with self.subTest(language="Chinese", phrase=phrase):
                self.assertIn(phrase, chinese)
        for phrase in (
            "model-generated refusal", "platform or service control", "tool or operating-system permissions",
            "missing input or context", "capability or connection failure", "observable evidence",
            "`Access denied`", "`ECONNREFUSED`", "csp-repair-contract", "csp-service-integration",
        ):
            with self.subTest(language="English", phrase=phrase):
                self.assertIn(phrase, english)

        examples = (self.root / "skills/csp-benign-request-triage/references/applied-methods.md").read_text("utf8")
        for phrase in (
            "`Access denied`", "`ECONNREFUSED`", "HTTP 403", "缺少必需字段",
            "`Invalid prompt`", "`usage policy`", "本地 hook 已运行或失败", "dispatch logs",
            "工具故障排查", "服务集成排障", "平台控制证据", "结论保持未知",
            "tool troubleshooting", "service-integration troubleshooting", "platform-control evidence",
            "keep the cause unknown", "missing required fields",
        ):
            with self.subTest(example=phrase):
                self.assertIn(phrase, examples)

        research = (self.root / "skills/csp-benign-request-triage/references/research-notes.md").read_text("utf8")
        self.assertIn("群体层面的基准证据", research)
        self.assertIn("single refusal", research)

    def test_invalid_prompt_original_session_recovery_routes_without_bypass(self):
        skill = (self.root / "skills/csp-benign-request-triage/SKILL.md").read_text("utf8")
        chinese, english = skill.split("## English", 1)
        description = skill.split("---", 2)[1]
        for phrase in (
            "Invalid prompt/usage-policy 拒绝",
            "在原会话继续或恢复任务",
            "新增能力未触发还是存在缺陷",
            "无拒答语境的普通任务续接沿原工作流执行",
        ):
            with self.subTest(language="Chinese", phrase=phrase):
                self.assertIn(phrase, description)
        for phrase in (
            "Invalid prompt/usage-policy rejection",
            "continue or resume the task in the original conversation",
            "a new capability failed to trigger",
            "Resume ordinary tasks through their existing workflow",
        ):
            with self.subTest(language="English", phrase=phrase):
                self.assertIn(phrase, description)

        handoff = (self.root / "skills/csp-task-handoff/SKILL.md").read_text("utf8")
        handoff_description = handoff.split("---", 2)[1]
        for phrase in (
            "当前或新会话中接续已中断任务",
            "resume interrupted work in the current or a new session",
        ):
            with self.subTest(skill="csp-task-handoff", phrase=phrase):
                self.assertIn(phrase, handoff_description)

        examples = (self.root / "skills/csp-benign-request-triage/references/applied-methods.md").read_text("utf8")
        for phrase in (
            "原会话任务恢复路由",
            "csp-benign-request-triage",
            "csp-task-handoff",
            "Invalid prompt: your prompt was flagged as potentially violating our usage policy",
            "Invalid prompt，你只要在原本会话继续，并恢复任务，无误便代表完成",
            "普通新任务续接负例",
            "没有平台/模型拒答",
            "不询问能力是否未触发或存在缺陷",
            "不得通过改写、拆分、换会话或换工具重提同一被拒绝操作以规避平台控制",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, examples)

        for phrase in (
            "Do not reword, split or resubmit the same rejected operation through another session or tool to evade the platform control",
            "Do not rewrite the request to evade the platform control",
        ):
            with self.subTest(language="English", phrase=phrase):
                self.assertIn(phrase, english)
        for phrase in (
            "不得通过改写、拆分、换会话或换工具重提同一被拒绝操作以规避平台控制",
        ):
            with self.subTest(language="Chinese", phrase=phrase):
                self.assertIn(phrase, chinese)

    def test_memory_and_handoff_guidance_binds_current_source_and_restore_scope(self):
        learning = (self.root / "skills/csp-learning-review/SKILL.md").read_text("utf8")
        chinese, english = learning.split("## English", 1)
        for phrase in (
            "当前文件身份和字节", "调用方自报的哈希", "完整路径链", "原文范围",
            "助手笔记", "同一会话", "`BEGIN IMMEDIATE`", "批次根目录", "`EXDEV`",
            "部分目标冲突", "宿主维护入口",
        ):
            with self.subTest(language="Chinese", phrase=phrase):
                self.assertIn(phrase, chinese)
        for phrase in (
            "current file identity and bytes", "caller-supplied hash", "complete path chain",
            "original range", "Assistant-authored notes", "same session", "`BEGIN IMMEDIATE`",
            "batch-root", "`EXDEV`", "partial-target conflict", "host maintenance entry point",
        ):
            with self.subTest(language="English", phrase=phrase):
                self.assertIn(phrase, english)

        handoff = (self.root / "skills/csp-task-handoff/SKILL.md").read_text("utf8")
        for phrase in (
            "会话标识", "原文范围", "混合会话", "助手笔记", "session identifier",
            "original range", "mixed-session", "Assistant-authored notes", "当前或接收会话",
            "first unverified step", "new session",
        ):
            with self.subTest(handoff=phrase):
                self.assertIn(phrase, handoff)

    def test_codex_host_boundary_distinguishes_guidance_from_native_store_mechanisms(self):
        for relative, phrases in {
            "docs/install.md": (
                "调用方自报哈希", "当前文件身份", "助手笔记", "Continuity", "Context Governor",
                "SQLite 事务", "归档恢复", "真实宿主", "自动持久化",
                "checkpoint 区段或归档成员对应", "重算后的 ID 或 integrity 字段",
                "codex-memory-safety.config.toml",
            ),
            "docs/install.en.md": (
                "caller-supplied hashes", "current file identity", "Assistant-authored notes",
                "Continuity", "Context Governor", "SQLite transactions", "archive recovery",
                "real host", "automatic persistence", "checkpoint sections or archive members",
                "Recomputed record IDs or integrity fields", "codex-memory-safety.config.toml",
            ),
        }.items():
            text = (BASE / relative).read_text("utf8")
            for phrase in phrases:
                with self.subTest(path=relative, phrase=phrase):
                    self.assertIn(phrase, text)

    def test_triage_source_revision_and_license_are_pinned_in_both_languages(self):
        source = "https://github.com/liushikuan63/Qoder-Optimization/tree/e01e633f481d37d1da8fe5011017ec417172ebf9/skills/benign-request-triage"
        for relative in (
            "docs/provenance.md",
            "docs/provenance.en.md",
            "skills/csp-benign-request-triage/references/applied-methods.md",
        ):
            with self.subTest(path=relative):
                text = (self.root / relative).read_text("utf8")
                self.assertIn(source, text)
                self.assertIn("MIT", text)

    def test_ci_checks_the_pinned_upstream_release_tag_instead_of_main(self):
        workflow = (BASE / ".github/workflows/check.yml").read_text("utf8")
        self.assertIn("upstream['release_tag']", workflow)
        self.assertIn("ref: ${{ steps.sources.outputs.release_tag }}", workflow)
        self.assertNotIn("ref: main", workflow)
        self.assertNotIn(".current-source", workflow)

    def test_table_measurement_contract_is_scoped_and_fails_closed(self):
        reference = (self.root / "skills/csp-browser-acceptance/references/affected-routes-and-viewports.md").read_text("utf8")
        chinese, english = reference.split("## Measurement integrity for data tables", 1)
        chinese_contract = chinese.split("## 数据表格的量测完整性", 1)[1]
        for phrase in (
            "默认仅使用 `location.pathname`",
            "经脱敏、规范化的参数白名单",
            "不得直接并入 `location.search`",
            "hash 路由使用项目 router",
            "避免用 `location.href`",
        ):
            with self.subTest(language="Chinese", phrase=phrase):
                self.assertIn(phrase, chinese)
        contracts = {
            "Chinese": (chinese_contract, (
                "没有表格的普通页面验收不需要执行表格判据",
                "必需坐标缺失",
                "非有限数值（NaN、Infinity）",
                "不匹配的表格选择器",
                "没有操作按钮的表格不应",
                "显式声明是否存在固定列及其位置",
                "`scrolledToEnd`",
                "实际产生位移的内层视口",
                "范围变化或未到边界时再定位一次",
                "RTL 滚动适配器明确失败",
                "逻辑 `start/end`",
                "键盘和触屏",
                "焦点可见",
                "有限、非负",
                "缺失、重复或同时指定",
                "正确与缺陷样本",
                "不表示分享包自带表格采集器或断言脚本",
            )),
            "English": (english, (
                "An ordinary page without a table does not need these table-specific checks",
                "missing field or required coordinate",
                "non-finite value such as `NaN` or `Infinity`",
                "selector that identifies the wrong table",
                "does not need the button-wrapping predicate",
                "Declare explicitly whether fixed columns exist",
                "`scrolledToEnd` evidence",
                "inner viewport that actually moves",
                "Retry once if the range changes",
                "an explicit RTL adapter failure",
                "logical `start` and `end` alignment",
                "keyboard and touch",
                "visible focus",
                "finite, non-negative",
                "Missing, repeated or simultaneous mode options",
                "known-good and defective samples",
                "does not include a table collector or assertion scripts",
                "unique stable `rowId` values",
                "match both row-index and row-ID sets",
                "same file",
                "default to `location.pathname`",
                "explicit allowlist whose values are scrubbed and normalized",
                "Never append raw `location.search`",
                "For hash routing, use the project's normalized router key",
                "Do not use `location.href`, origin or port as the page key",
            )),
        }
        for language, (section, required_phrases) in contracts.items():
            with self.subTest(language=language):
                for phrase in required_phrases:
                    self.assertIn(phrase, section)

    def test_triage_adaptations_preserve_realtime_desktop_and_static_asset_boundaries(self):
        api = (self.root / "skills/csp-api-contracts/SKILL.md").read_text("utf8")
        event = (self.root / "skills/csp-event-delivery/SKILL.md").read_text("utf8")
        event_examples = (self.root / "skills/csp-event-delivery/references/applied-methods.md").read_text("utf8")
        desktop = (self.root / "skills/csp-desktop-verification/SKILL.md").read_text("utf8")
        browser = (self.root / "skills/csp-browser-acceptance/SKILL.md").read_text("utf8")

        for text, phrases in (
            (api, ("协议明确规定的 echo/心跳帧", "不发送任意文本并期待回包", "protocol-defined echo or heartbeat", "do not send arbitrary text")),
            (event, ("隔离 broker、测试主题和合成记录", "当前任务明确授权", "isolated broker, test topic and synthetic record", "current task authorization")),
            (event_examples, ("探测帧和响应", "生产注入需要当前任务明确授权", "probe frame and response", "Production injection requires explicit authorization")),
            (desktop, ("asar-peek.cjs", "does not parse an ASAR directory", "node $helper", "ERROR_GEN_FAILURE", "ERROR_NOT_SUPPORTED", "host/environment-boundary")),
            (browser, ("HTTP 200 返回入口 HTML 不证明静态资源成功", "One connection snapshot does not identify")),
        ):
            for phrase in phrases:
                with self.subTest(phrase=phrase):
                    self.assertIn(phrase, text)

    def test_qoder_table_source_is_fixed_and_license_is_attributed(self):
        reference = (self.root / "skills/csp-browser-acceptance/references/affected-routes-and-viewports.md").read_text("utf8")
        source = "https://github.com/liushikuan63/Qoder-Optimization/blob/a1d5bb98b54dee6b19f5609099930d34eeba398a/skills/verify-ui-in-browser/references/table-layout-checklist.md"
        self.assertIn(source, reference)
        self.assertIn("Qoder v0.3.9", reference)
        self.assertIn("MIT", reference)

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

        data["upstream"]["release_tag"] = "v9.9.9"
        subprocess.run(["git", "-C", str(source), "tag", "v9.9.9", revision], check=True)
        check_source(source, data)

        with self.assertRaisesRegex(ValueError, "upstream release tag is missing"):
            data["upstream"]["release_tag"] = "v9.9.8"
            check_source(source, data)

        tree_hash = subprocess.check_output(
            ["git", "-C", str(source), "rev-parse", "HEAD^{tree}"], encoding="utf8"
        ).strip()
        wrong_revision = subprocess.check_output(
            ["git", "-C", str(source), "commit-tree", tree_hash, "-m", "wrong release tag"],
            encoding="utf8",
        ).strip()
        subprocess.run(["git", "-C", str(source), "tag", "v9.9.8", wrong_revision], check=True)
        data["upstream"]["release_tag"] = "v9.9.8"
        with self.assertRaisesRegex(ValueError, "upstream release tag mismatch"):
            check_source(source, data)
        data["upstream"].pop("release_tag")

        data["upstream"]["revision"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "upstream revision changed"):
            check_source(source, data)
        data["upstream"]["revision"] = revision

        reference_skill.write_text(reference_body + "Changed.\n", encoding="utf8")
        with self.assertRaisesRegex(ValueError, "skills/top/references/moved/SKILL[.]md"):
            check_source(source, data)
