"""在隔离目录中实跑工程初始化、结构检查和 make check。"""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills/eng-evolve"
INIT = SKILL / "scripts/init_project.py"
CHECK = SKILL / "templates/check_eng_structure.py"


class Engineering(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "示例 工程"
        self.init()

    def cli(self, *args, failure=None):
        result = subprocess.run(args, capture_output=True, text=True)
        output = result.stdout + result.stderr
        if failure:
            self.assertNotEqual(result.returncode, 0, output)
            self.assertIn(failure, output)
        else:
            self.assertEqual(result.returncode, 0, output)
        return output

    def init(self, *args, **kwargs):
        return self.cli(sys.executable, INIT, "--dir", self.root, *args, **kwargs)

    def check(self, failure=None):
        self.cli("make", "-C", self.root, "check", failure=failure)

    def test_minimal_and_repeatable(self):
        self.assertEqual({p.name for p in self.root.iterdir()}, {
            "AGENTS.md", "PREFERENCES.md", "Makefile", "tests", "scripts", ".local", ".gitignore"})
        self.assertEqual({p.name for p in (self.root / "tests").iterdir()}, {
            "scenarios", "regressions", "guardrails"})
        agents = self.root / "AGENTS.md"
        self.assertIn(self.root.name, agents.read_text(encoding="utf-8"))
        agents.write_bytes(b"custom")
        self.init("--name", "另一个名字")
        self.assertEqual(agents.read_bytes(), b"custom")
        self.check("红灯权限")
        self.init("--force", "--name", "指定名称")
        self.assertIn("指定名称", agents.read_text(encoding="utf-8"))
        self.check()

    def test_project_instructions_are_standalone(self):
        templates = (p for p in (SKILL / "templates").rglob("*") if p.is_file())
        for path in [self.root / "AGENTS.md", *templates]:
            with self.subTest(path=path):
                self.assertNotRegex(path.read_bytes(), rb"(?i)eng-(shape|verify|evolve)")

    def test_combined_preference_limit(self):
        prefs = self.root / "PREFERENCES.md"
        lines = "".join(f"{i}. 规则\n" for i in range(1, 16))
        prefs.write_text(f"## 项目宪法\n{lines}\n## 跨功能选择\n{lines}", encoding="utf-8")
        self.check()
        with prefs.open("a", encoding="utf-8") as stream:
            stream.write("16. 再加一条\n")
        self.check("31 条")

    def test_preference_list_styles(self):
        for marker in ("- P{}", "- C{}", "- {}.", "-", "*", "+", "{}.", "{})"):
            with self.subTest(marker=marker):
                rules = [f"{marker.format(i)} 规则\n" for i in range(1, 32)]
                rules.insert(15, "## 跨功能选择\n")
                (self.root / "PREFERENCES.md").write_text("## 项目宪法\n" + "".join(rules), encoding="utf-8")
                self.check("31 条")

    def test_compact_numbers_and_inline_comment_literals(self):
        prefs = self.root / "PREFERENCES.md"
        for separator, first in ((".", "规则"), ("、", "规则"), (". ", "`<!--`"), (". ", "保留 `` ` <!-- ``")):
            with self.subTest(separator=separator, first=first):
                lines = [f"1{separator}{first}"] + [f"{i}{separator}规则" for i in range(2, 32)]
                prefs.write_text("## 项目宪法\n" + "\n".join(lines), encoding="utf-8")
                self.check("31 条")

    def test_only_visible_preferences_count(self):
        prefs = self.root / "PREFERENCES.md"
        examples = """## 项目宪法
说明文字和标题不是规则。
3.14 是版本号。
1.5
```行内代码```
- - -
<!-- 1. 示例 -->
<!--
~~~
1. 示例
-->
````md
```
1. 示例
<!--
````
~~~md
1. 示例
- 示例
~~~
## 跨功能选择
"""
        prefs.write_text(examples + "1. 真实规则\n" * 30, encoding="utf-8")
        self.check()
        with prefs.open("a", encoding="utf-8") as stream:
            stream.write("- <!-- 注解 --> 再加一条\n")
        self.check("31 条")

    def test_red_light_requires_a_visible_rule(self):
        agents = self.root / "AGENTS.md"
        text = agents.read_text(encoding="utf-8")
        intro = text.split("| 删除或迁移线上数据")[0]
        tail = "\n## 交付与纠错\n- 其他条目\n"
        with self.subTest(case="只剩说明文字"):
            agents.write_text(intro.split("| 事项")[0] + tail, encoding="utf-8")
            self.check("红灯权限")
        for empty in ("", "| | |", "- <!-- 条款 -->", "~~~\n- 示例\n~~~", "<!--\n| 发布 | 先确认 |\n-->"):
            with self.subTest(empty=empty):
                agents.write_text(intro + empty + tail, encoding="utf-8")
                self.check("红灯权限")
        for rule in ("- 发布前先确认", "事项 | 要求\n:--- | ---:\n发布 | 先确认"):
            agents.write_text("## 红灯权限\n" + rule + tail, encoding="utf-8")
            self.check()

    def test_ops_requires_visible_sections(self):
        ops = self.root / "OPS.md"
        for label in ("停机", "回滚", "数据补救"):
            others = "".join(f"## {s}\n实际操作\n" for s in ("停机", "回滚", "数据补救") if s != label)
            for hidden in (f"<!--\n## {label}\n操作\n-->", f"## {label}\n<!-- 操作 -->", f"## {label}\n```\n操作\n```"):
                with self.subTest(hidden=hidden):
                    ops.write_text(hidden + "\n" + others, encoding="utf-8")
                    self.check(label)

    def test_empty_steps_and_checkboxes(self):
        agents = self.root / "AGENTS.md"
        ops = self.root / "OPS.md"
        for step in ("1. ", "1. <!-- 待补步骤 -->", "1) [x]", "* [X]"):
            with self.subTest(step=step):
                ops.write_text(f"## 停机\n暂停写入\n## 回滚\n{step}\n## 数据补救\n恢复备份\n", encoding="utf-8")
                self.check("回滚")
        ops.unlink()
        for rule in ("- [ ] ", "+ [x]", "1. [X] <!-- 说明 -->"):
            with self.subTest(rule=rule):
                agents.write_text("## 红灯权限\n" + rule, encoding="utf-8")
                self.check("红灯权限")
        agents.write_text("## 红灯权限\n- [ ] 发布需审批", encoding="utf-8")
        self.check()

    def test_document_byte_limits(self):
        self.init("--with-map", "--with-ops")
        for name, kib in (("MAP.md", 10), ("OPS.md", 6), ("AGENTS.md", 6)):
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_bytes()
                padded = original.ljust(kib * 1024, b"x")
                path.write_bytes(padded)
                self.check()
                path.write_bytes(padded + b"x")
                self.check(f"{name} 超过 {kib} KiB")
                path.write_bytes(original)

    def test_preserved_makefile_migration_hint(self):
        makefile = self.root / "Makefile"
        hint = "python3 scripts/check/check_eng_structure.py --dir ."
        self.assertNotIn("迁移提示", self.init())
        for original in (b"check:\n\t@echo old\n", b"# check_eng_structure.py\ncheck:\n\t@echo old\n"):
            makefile.write_bytes(original)
            output = self.init()
            self.assertEqual(makefile.read_bytes(), original)
            self.assertIn(hint, output)
            self.assertIn("check 目标", output)

    def test_incremental_ignore(self):
        ignore = self.root / ".gitignore"
        for original in (b"build/", b".local/\r\n!.local/"):
            ignore.write_bytes(original)
            self.check(".local/")
            self.init()
            updated = ignore.read_bytes()
            self.assertTrue(updated.startswith(original))
            self.check()
            self.init()
            self.assertEqual(ignore.read_bytes(), updated)

    def test_optional_docs_and_direct_cli(self):
        self.init("--with-map", "--with-ops")
        self.cli(sys.executable, CHECK, "--dir", self.root)
        ops = self.root / "OPS.md"
        ops.write_text(ops.read_text(encoding="utf-8").replace("## 回滚", "## 其他"), encoding="utf-8")
        self.check("回滚")
        (self.root / "MAP.md").write_text("入口\n" * 161, encoding="utf-8")
        self.cli(sys.executable, CHECK, "--dir", self.root, failure="160")

    def test_force_never_writes_through_symlink(self):
        target = self.root / "PREFERENCES.md"
        target.write_bytes(b"custom")
        (self.root / "OPS.md").symlink_to(target)
        self.init("--with-ops", "--force", failure="OPS.md")
        self.assertEqual(target.read_bytes(), b"custom")
